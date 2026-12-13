"""Demonstração executável do Sistema de Gestão Logística (SGL) refatorado."""

from sgl import (
    Carga,
    Cliente,
    Endereco,
    StatusEntrega,
    TransicaoStatusInvalidaError,
    criar_sistema_logistica,
)


def executar_demonstracao() -> None:
    """Executa um fluxo completo cobrindo os chamados #1 a #8."""
    servico, cotacao, relatorio = criar_sistema_logistica(caminho_db=":memory:")

    print("--- 1. Cotação Rápida JSON com Prazo (Ticket #5 e #6) ---")
    print(cotacao.simular_cotacao_rapida(5.0, 12.0, "SP", "SP", "DRONE_URBANO"))

    origem = Endereco("Av. Paulista, 1000", "São Paulo", "SP", "01310-100")
    destino_sp = Endereco("Rua Augusta, 500", "São Paulo", "SP", "01305-000")
    destino_rj = Endereco("Av. Atlântica, 200", "Rio de Janeiro", "RJ", "22010-000")

    cliente_vip = Cliente("Maria Silva", "123.456.789-00", "maria.silva@logitrack.com", vip=True)
    cliente_comum = Cliente("João Souza", "987.654.321-11", "joao@empresa.com", vip=False)

    print("\n--- 2. Pedido VIP com Piso Mínimo Operacional (Ticket #2) ---")
    p1 = servico.processar_pedido(
        "PED-001",
        cliente_vip,
        origem,
        destino_sp,
        Carga(peso_kg=2.0, distancia_km=5.0, tipo_carga="GERAL", valor_declarado=100.0),
        "RODOVIARIO_PADRAO",
    )
    print(f"Pedido {p1.id_pedido}: total R$ {p1.total:.2f} (piso mínimo aplicado)")

    print("\n--- 3. Pedido via DRONE_URBANO e Ciclo de Vida (Ticket #1 e #5) ---")
    p2 = servico.processar_pedido(
        "PED-002",
        cliente_comum,
        origem,
        destino_sp,
        Carga(peso_kg=4.0, distancia_km=10.0, tipo_carga="ELETRONICOS", valor_declarado=800.0),
        "DRONE_URBANO",
    )
    servico.atualizar_status_entrega(p2.id_pedido, StatusEntrega.EM_TRANSITO)
    servico.atualizar_status_entrega(p2.id_pedido, StatusEntrega.ENTREGUE)

    try:
        servico.atualizar_status_entrega(p2.id_pedido, StatusEntrega.CANCELADO)
    except TransicaoStatusInvalidaError as exc:
        print(f"Bloqueio esperado pós-entrega: {exc}")

    print("\n--- 4. Cancelamento válido com estorno de faturamento (Ticket #1) ---")
    p3 = servico.processar_pedido(
        "PED-003",
        cliente_vip,
        origem,
        destino_rj,
        Carga(peso_kg=50.0, distancia_km=430.0, tipo_carga="PERECIVEIS", valor_declarado=2000.0),
        "REFRIGERADO",
    )
    print(f"Faturamento antes do cancelamento: R$ {servico.obter_total_faturado():.2f}")
    servico.atualizar_status_entrega(p3.id_pedido, StatusEntrega.CANCELADO)
    print(f"Faturamento após cancelar PED-003: R$ {servico.obter_total_faturado():.2f}")

    print("\n--- 5. Relatório Financeiro e Logs LGPD (Ticket #3) ---")
    print(relatorio.gerar_texto())
    print("\nLogs de auditoria:")
    for log in servico.logger.obter_logs():
        print(f"  {log}")


if __name__ == "__main__":
    executar_demonstracao()
