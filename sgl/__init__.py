"""Pacote SGL (Sistema de Gestão Logística) refatorado segundo princípios SOLID."""

from sgl.calculadoras import (
    CalculadoraDesconto,
    CalculadoraImposto,
    CalculadoraSeguro,
)
from sgl.excecoes import (
    ErroValidacaoPedido,
    LimiteModalidadeExcedidoError,
    ModalidadeInvalidaError,
    PedidoNaoEncontradoError,
    SGLError,
    TransicaoStatusInvalidaError,
)
from sgl.fretes import (
    CalculadoraFrete,
    FreteCargaPerigosa,
    FreteDroneUrbano,
    FreteExpressoAereo,
    FreteRefrigerado,
    FreteRodoviarioPadrao,
    RegistroModalidadesFrete,
)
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
from sgl.relatorios import GeradorRelatorioFinanceiro
from sgl.repositorios import (
    RepositorioEntregas,
    RepositorioEntregasJSON,
    RepositorioEntregasSQLite,
)
from sgl.servicos import ServicoCotacao, ServicoGestaoLogistica


def criar_sistema_logistica(
    caminho_db: str = "sgl_entregas.db",
) -> tuple[ServicoGestaoLogistica, ServicoCotacao, GeradorRelatorioFinanceiro]:
    """Fábrica padrão que compõe os serviços do SGL com persistência SQLite."""
    repositorio = RepositorioEntregasSQLite(caminho_db=caminho_db)
    cotacao = ServicoCotacao()
    servico = ServicoGestaoLogistica(repositorio=repositorio, servico_cotacao=cotacao)
    relatorio = GeradorRelatorioFinanceiro(repositorio=repositorio)
    return servico, cotacao, relatorio


__all__ = [
    "CalculadoraDesconto",
    "CalculadoraFrete",
    "CalculadoraImposto",
    "CalculadoraSeguro",
    "Carga",
    "Cliente",
    "Endereco",
    "ErroValidacaoPedido",
    "FreteCargaPerigosa",
    "FreteDroneUrbano",
    "FreteExpressoAereo",
    "FreteRefrigerado",
    "FreteRodoviarioPadrao",
    "GeradorRelatorioFinanceiro",
    "LimiteModalidadeExcedidoError",
    "LoggerAuditoria",
    "LoggerAuditoriaMemoria",
    "ModalidadeInvalidaError",
    "NotificadorCliente",
    "NotificadorEmailConsole",
    "PedidoEntrega",
    "PedidoNaoEncontradoError",
    "RegistroModalidadesFrete",
    "RepositorioEntregas",
    "RepositorioEntregasJSON",
    "RepositorioEntregasSQLite",
    "ResultadoCotacao",
    "SGLError",
    "ServicoCotacao",
    "ServicoGestaoLogistica",
    "StatusEntrega",
    "TRANSICOES_VALIDAS",
    "TransicaoStatusInvalidaError",
    "criar_sistema_logistica",
    "mascarar_cpf",
    "mascarar_email",
]
