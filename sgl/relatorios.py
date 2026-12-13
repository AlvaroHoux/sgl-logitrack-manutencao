"""Geração de relatórios financeiros e exportação em conformidade com a LGPD (SRP/Ticket #3)."""

import json

from sgl.lgpd import mascarar_cpf, mascarar_email
from sgl.modelos import PedidoEntrega, StatusEntrega
from sgl.repositorios import RepositorioEntregas


class GeradorRelatorioFinanceiro:
    """Responsável exclusivamente por formatação e exportação de relatórios."""

    def __init__(self, repositorio: RepositorioEntregas) -> None:
        self._repositorio = repositorio

    def _calcular_faturamento_ativo(self, pedidos: list[PedidoEntrega]) -> float:
        return round(
            sum(p.total for p in pedidos if p.status != StatusEntrega.CANCELADO),
            2,
        )

    def gerar_texto(self) -> str:
        """Gera relatório financeiro textual com CPFs mascarados pela LGPD."""
        pedidos = self._repositorio.listar_todos()
        linhas = ["=== RELATÓRIO FINANCEIRO SGL ==="]
        for pedido in pedidos:
            cpf_seguro = mascarar_cpf(pedido.cliente_cpf)
            linhas.append(
                f"ID: {pedido.id_pedido} | Cliente: {pedido.cliente_nome} ({cpf_seguro}) | "
                f"Status: {pedido.status.value} | Total: R$ {pedido.total:.2f}"
            )
        faturamento = self._calcular_faturamento_ativo(pedidos)
        linhas.append(f"FATURAMENTO ACUMULADO: R$ {faturamento:.2f}")
        return "\n".join(linhas)

    def exportar_json(self, mascarar_dados_sensiveis: bool = True) -> str:
        """Exporta pedidos em JSON, mascarando CPF e e-mail por padrão."""
        registros = []
        for pedido in self._repositorio.listar_todos():
            item = pedido.to_dict()
            if mascarar_dados_sensiveis:
                item["cpf"] = mascarar_cpf(pedido.cliente_cpf)
                item["email"] = mascarar_email(pedido.cliente_email)
            registros.append(item)
        return json.dumps(registros, indent=2, ensure_ascii=False)
