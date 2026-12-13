"""Serviços de aplicação para cotação de fretes e gestão logística (SOLID/DRY)."""

import json

from sgl.calculadoras import (
    CalculadoraDesconto,
    CalculadoraImposto,
    CalculadoraSeguro,
)
from sgl.excecoes import (
    ErroValidacaoPedido,
    PedidoNaoEncontradoError,
    SGLError,
    TransicaoStatusInvalidaError,
)
from sgl.fretes import RegistroModalidadesFrete
from sgl.infraestrutura import (
    LoggerAuditoria,
    LoggerAuditoriaMemoria,
    NotificadorCliente,
    NotificadorEmailConsole,
)
from sgl.lgpd import mascarar_cpf, mascarar_email
from sgl.modelos import (
    TRANSICOES_VALIDAS,
    Carga,
    Cliente,
    Endereco,
    PedidoEntrega,
    ResultadoCotacao,
    StatusEntrega,
)
from sgl.repositorios import RepositorioEntregas


class ServicoCotacao:
    """Serviço compartilhado para cálculo e simulação rápida de cotações (DRY)."""

    def __init__(
        self,
        registro_modalidades: RegistroModalidadesFrete | None = None,
        calculadora_imposto: CalculadoraImposto | None = None,
    ) -> None:
        self._modalidades = registro_modalidades or RegistroModalidadesFrete()
        self._imposto = calculadora_imposto or CalculadoraImposto()

    def calcular_cotacao(
        self,
        peso_kg: float,
        distancia_km: float,
        estado_origem: str,
        estado_destino: str,
        modalidade: str,
    ) -> ResultadoCotacao:
        """Calcula frete, imposto e prazo estimado em dias úteis para uma rota."""
        if peso_kg <= 0 or distancia_km <= 0:
            raise ErroValidacaoPedido("Peso e distância devem ser maiores que zero.")

        estrategia = self._modalidades.obter(modalidade)
        valor_frete = estrategia.calcular(peso_kg, distancia_km)
        imposto = self._imposto.calcular(valor_frete, estado_origem, estado_destino)
        prazo = estrategia.estimar_prazo_dias_uteis(distancia_km)

        return ResultadoCotacao(
            modalidade=modalidade.strip().upper(),
            valor_frete=round(valor_frete, 2),
            imposto=round(imposto, 2),
            valor_total=round(valor_frete + imposto, 2),
            prazo_estimado_dias_uteis=prazo,
        )

    def simular_cotacao_rapida(
        self,
        peso_kg: float,
        distancia_km: float,
        estado_origem: str,
        estado_destino: str,
        modalidade: str,
    ) -> str:
        """Retorna cotação rápida com prazo em JSON padronizado (Ticket #6)."""
        try:
            cotacao = self.calcular_cotacao(
                peso_kg, distancia_km, estado_origem, estado_destino, modalidade
            )
            return cotacao.to_json()
        except SGLError as exc:
            return json.dumps(
                {"status": "erro", "mensagem": str(exc)},
                ensure_ascii=False,
            )


class ServicoGestaoLogistica:
    """Orquestrador enxuto do ciclo de vida de entregas com dependências injetadas (DIP)."""

    def __init__(
        self,
        repositorio: RepositorioEntregas,
        servico_cotacao: ServicoCotacao | None = None,
        calculadora_seguro: CalculadoraSeguro | None = None,
        calculadora_desconto: CalculadoraDesconto | None = None,
        logger: LoggerAuditoria | None = None,
        notificador: NotificadorCliente | None = None,
    ) -> None:
        self._repositorio = repositorio
        self._cotacao = self._resolver(servico_cotacao, ServicoCotacao)
        self._seguro = self._resolver(calculadora_seguro, CalculadoraSeguro)
        self._desconto = self._resolver(calculadora_desconto, CalculadoraDesconto)
        self._logger = self._resolver(logger, LoggerAuditoriaMemoria)
        self._notificador = self._resolver(notificador, NotificadorEmailConsole)

    @staticmethod
    def _resolver(instancia, fabrica):
        return instancia if instancia is not None else fabrica()

    @property
    def logger(self) -> LoggerAuditoria:
        """Expõe o logger de auditoria associado à instância."""
        return self._logger

    def processar_pedido(
        self,
        id_pedido: str,
        cliente: Cliente,
        origem: Endereco,
        destino: Endereco,
        carga: Carga,
        modalidade: str,
    ) -> PedidoEntrega:
        """Valida, precifica, persiste e notifica um novo pedido de entrega."""
        cpf_mascarado = mascarar_cpf(cliente.cpf)
        email_mascarado = mascarar_email(cliente.email)
        try:
            cotacao = self._cotacao.calcular_cotacao(
                carga.peso_kg,
                carga.distancia_km,
                origem.estado,
                destino.estado,
                modalidade,
            )
        except SGLError as exc:
            self._logger.registrar(
                "ERRO",
                f"Falha no pedido {id_pedido} (CPF {cpf_mascarado}): {exc}",
            )
            raise

        seguro = round(
            self._seguro.calcular(carga.valor_declarado, carga.tipo_carga), 2
        )
        subtotal = cotacao.valor_frete + cotacao.imposto + seguro
        desconto, total_final = self._desconto.calcular(subtotal, cliente.vip)

        pedido = PedidoEntrega(
            id_pedido=id_pedido,
            cliente_nome=cliente.nome,
            cliente_cpf=cliente.cpf,
            cliente_email=cliente.email,
            origem=origem.formatar(),
            destino=destino.formatar(),
            peso_kg=carga.peso_kg,
            distancia_km=carga.distancia_km,
            modalidade=cotacao.modalidade,
            valor_frete=cotacao.valor_frete,
            imposto=cotacao.imposto,
            seguro=seguro,
            desconto=desconto,
            total=total_final,
        )
        self._repositorio.salvar(pedido)
        self._logger.registrar(
            "INFO",
            f"Pedido {id_pedido} criado para {cliente.nome} "
            f"(CPF: {cpf_mascarado} | Email: {email_mascarado}). "
            f"Total: R$ {total_final:.2f}",
        )
        self._notificador.notificar_pedido_criado(cliente.email, id_pedido)
        return pedido

    def atualizar_status_entrega(
        self, id_pedido: str, novo_status: StatusEntrega | str
    ) -> PedidoEntrega:
        """Atualiza o status validando a máquina de estados (Ticket #1)."""
        pedido = self._repositorio.buscar_por_id(id_pedido)
        if pedido is None:
            raise PedidoNaoEncontradoError(f"Pedido {id_pedido} não encontrado.")

        destino_status = (
            novo_status
            if isinstance(novo_status, StatusEntrega)
            else StatusEntrega(novo_status)
        )
        permitidos = TRANSICOES_VALIDAS[pedido.status]
        if destino_status not in permitidos:
            raise TransicaoStatusInvalidaError(
                f"Transição inválida de {pedido.status.value} para {destino_status.value}."
            )

        pedido.status = destino_status
        self._repositorio.atualizar(pedido)
        cpf_mascarado = mascarar_cpf(pedido.cliente_cpf)
        self._logger.registrar(
            "STATUS",
            f"Pedido {id_pedido} (CPF {cpf_mascarado}) alterado para {destino_status.value}.",
        )
        return pedido

    def obter_total_faturado(self) -> float:
        """Calcula o faturamento acumulado considerando apenas pedidos não cancelados."""
        pedidos = self._repositorio.listar_todos()
        return round(
            sum(p.total for p in pedidos if p.status != StatusEntrega.CANCELADO),
            2,
        )
