"""Testes de geração de relatórios financeiros e conformidade LGPD (Ticket #3)."""

import json

from sgl.modelos import Carga, Cliente, Endereco, StatusEntrega
from sgl.relatorios import GeradorRelatorioFinanceiro
from sgl.repositorios import RepositorioEntregasSQLite
from sgl.servicos import ServicoGestaoLogistica


def test_relatorio_financeiro_mascara_dados_e_exclui_cancelados():
    repo = RepositorioEntregasSQLite(caminho_db=":memory:")
    servico = ServicoGestaoLogistica(repositorio=repo)
    relatorio = GeradorRelatorioFinanceiro(repositorio=repo)

    origem = Endereco("Rua A", "São Paulo", "SP", "01000-000")
    destino = Endereco("Rua B", "Curitiba", "PR", "80000-000")
    cliente = Cliente("Beatriz Rocha", "321.654.987-01", "beatriz@empresa.com", vip=False)
    carga = Carga(
        peso_kg=20.0, distancia_km=400.0, tipo_carga="ELETRONICOS", valor_declarado=1000.0
    )

    p1 = servico.processar_pedido("REL-1", cliente, origem, destino, carga, "RODOVIARIO_PADRAO")
    servico.processar_pedido("REL-2", cliente, origem, destino, carga, "RODOVIARIO_PADRAO")
    servico.atualizar_status_entrega("REL-2", StatusEntrega.CANCELADO)

    texto = relatorio.gerar_texto()
    assert "321.654.987-01" not in texto
    assert "***.654.987-**" in texto
    assert f"FATURAMENTO ACUMULADO: R$ {p1.total:.2f}" in texto

    dados_json = json.loads(relatorio.exportar_json())
    assert len(dados_json) == 2
    assert dados_json[0]["cpf"] == "***.654.987-**"
    assert dados_json[0]["email"] == "be***@empresa.com"
