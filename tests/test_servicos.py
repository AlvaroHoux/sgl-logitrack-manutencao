"""Testes integrados dos serviços de cotação e gestão logística (Tickets #1 a #8)."""

import json
import pytest

from sgl import criar_sistema_logistica
from sgl.excecoes import (
    ErroValidacaoPedido,
    LimiteModalidadeExcedidoError,
    PedidoNaoEncontradoError,
    TransicaoStatusInvalidaError,
)
from sgl.modelos import Carga, Cliente, Endereco, StatusEntrega
from sgl.repositorios import RepositorioEntregasSQLite
from sgl.servicos import ServicoCotacao, ServicoGestaoLogistica


@pytest.fixture
def sistema():
    repo = RepositorioEntregasSQLite(caminho_db=":memory:")
    cotacao = ServicoCotacao()
    servico = ServicoGestaoLogistica(repositorio=repo, servico_cotacao=cotacao)
    return servico, cotacao


def test_simular_cotacao_rapida_json_com_prazo_e_erros(sistema):
    _, cotacao = sistema
    dados = json.loads(
        cotacao.simular_cotacao_rapida(10.0, 20.0, "SP", "SP", "DRONE_URBANO")
    )
    assert dados["status"] == "sucesso"
    assert dados["modalidade"] == "DRONE_URBANO"
    assert dados["valor_frete"] == 81.0
    assert dados["imposto"] == 5.67
    assert dados["valor_total"] == 86.67
    assert dados["prazo_estimado_dias_uteis"] == 1

    erro_peso = json.loads(
        cotacao.simular_cotacao_rapida(0, 20.0, "SP", "SP", "RODOVIARIO_PADRAO")
    )
    assert erro_peso["status"] == "erro"

    erro_drone = json.loads(
        cotacao.simular_cotacao_rapida(20.0, 10.0, "SP", "SP", "DRONE_URBANO")
    )
    assert erro_drone["status"] == "erro"

    erro_mod = json.loads(
        cotacao.simular_cotacao_rapida(5.0, 10.0, "SP", "SP", "DESCONHECIDA")
    )
    assert erro_mod["status"] == "erro"


def test_processar_pedido_vip_piso_minimo_e_logs_lgpd(sistema):
    servico, cotacao = sistema
    origem = Endereco("Rua 1", "São Paulo", "SP", "01000-000")
    destino = Endereco("Rua 2", "São Paulo", "SP", "01001-000")
    cliente = Cliente("Carlos Lima", "123.456.789-00", "carlos.lima@mail.com", vip=True)
    carga = Carga(peso_kg=1.0, distancia_km=2.0, tipo_carga="GERAL", valor_declarado=100.0)

    pedido = servico.processar_pedido(
        "PED-VIP", cliente, origem, destino, carga, "RODOVIARIO_PADRAO"
    )
    assert pedido.total == 50.00
    assert servico.obter_total_faturado() == 50.00

    # Verifica DRY: valor_frete e imposto iguais aos de ServicoCotacao
    sim = cotacao.calcular_cotacao(1.0, 2.0, "SP", "SP", "RODOVIARIO_PADRAO")
    assert pedido.valor_frete == sim.valor_frete
    assert pedido.imposto == sim.imposto

    # Verifica LGPD nos logs (Ticket #3)
    logs_texto = "\n".join(servico.logger.obter_logs())
    assert "123.456.789-00" not in logs_texto
    assert "carlos.lima@mail.com" not in logs_texto
    assert "***.456.789-**" in logs_texto
    assert "ca***@mail.com" in logs_texto


def test_processar_pedido_invalido_loga_cpf_mascarado(sistema):
    servico, _ = sistema
    origem = Endereco("Rua 1", "São Paulo", "SP", "01000-000")
    destino = Endereco("Rua 2", "São Paulo", "SP", "01001-000")
    cliente = Cliente("Carlos Lima", "123.456.789-00", "carlos@mail.com", vip=False)

    with pytest.raises(ErroValidacaoPedido):
        servico.processar_pedido(
            "PED-ERR",
            cliente,
            origem,
            destino,
            Carga(peso_kg=-5.0, distancia_km=10.0, tipo_carga="GERAL", valor_declarado=100.0),
            "RODOVIARIO_PADRAO",
        )

    with pytest.raises(LimiteModalidadeExcedidoError):
        servico.processar_pedido(
            "PED-DRONE-ERR",
            cliente,
            origem,
            destino,
            Carga(peso_kg=16.0, distancia_km=10.0, tipo_carga="GERAL", valor_declarado=100.0),
            "DRONE_URBANO",
        )

    logs_texto = "\n".join(servico.logger.obter_logs())
    assert "123.456.789-00" not in logs_texto
    assert "***.456.789-**" in logs_texto


def test_ciclo_de_vida_bloqueia_cancelamento_apos_entrega_e_estorna_cancelamento_valido(sistema):
    servico, _ = sistema
    origem = Endereco("Rua 1", "São Paulo", "SP", "01000-000")
    destino = Endereco("Rua 2", "Rio de Janeiro", "RJ", "22000-000")
    cliente = Cliente("Marina", "987.654.321-11", "marina@mail.com", vip=False)
    carga = Carga(peso_kg=10.0, distancia_km=100.0, tipo_carga="GERAL", valor_declarado=500.0)

    p1 = servico.processar_pedido("PED-ENT", cliente, origem, destino, carga, "RODOVIARIO_PADRAO")
    p2 = servico.processar_pedido("PED-CAN", cliente, origem, destino, carga, "RODOVIARIO_PADRAO")
    faturamento_inicial = servico.obter_total_faturado()
    assert faturamento_inicial == pytest.approx(p1.total + p2.total)

    servico.atualizar_status_entrega("PED-ENT", StatusEntrega.EM_TRANSITO)
    servico.atualizar_status_entrega("PED-ENT", StatusEntrega.ENTREGUE)

    # Ticket #1: bloquear ENTREGUE -> CANCELADO sem alterar faturamento
    with pytest.raises(TransicaoStatusInvalidaError):
        servico.atualizar_status_entrega("PED-ENT", StatusEntrega.CANCELADO)
    assert servico.obter_total_faturado() == pytest.approx(faturamento_inicial)

    # Cancelamento válido a partir de PENDENTE_COLETA deve abater do total_faturado
    servico.atualizar_status_entrega("PED-CAN", "CANCELADO")
    assert servico.obter_total_faturado() == pytest.approx(p1.total)

    with pytest.raises(PedidoNaoEncontradoError):
        servico.atualizar_status_entrega("PED-404", StatusEntrega.CANCELADO)


def test_fabrica_criar_sistema_logistica():
    servico, cotacao, relatorio = criar_sistema_logistica(caminho_db=":memory:")
    dados = json.loads(cotacao.simular_cotacao_rapida(10, 20, "SP", "SP", "DRONE_URBANO"))
    assert dados["status"] == "sucesso"
    assert servico.obter_total_faturado() == 0.0
    assert "FATURAMENTO ACUMULADO: R$ 0.00" in relatorio.gerar_texto()
