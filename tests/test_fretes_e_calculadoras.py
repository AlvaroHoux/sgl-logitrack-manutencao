"""Testes das estratégias de frete (Ticket #4, #5, #6) e calculadoras (Ticket #2)."""

import pytest

from sgl.calculadoras import (
    CalculadoraDesconto,
    CalculadoraImposto,
    CalculadoraSeguro,
)
from sgl.excecoes import LimiteModalidadeExcedidoError, ModalidadeInvalidaError
from sgl.fretes import CalculadoraFrete, RegistroModalidadesFrete


def test_todas_modalidades_padrao_e_faixas_adicionais():
    registro = RegistroModalidadesFrete()
    assert set(registro.listar_modalidades()) == {
        "CARGA_PERIGOSA",
        "DRONE_URBANO",
        "EXPRESSO_AEREO",
        "REFRIGERADO",
        "RODOVIARIO_PADRAO",
    }

    rod = registro.obter("RODOVIARIO_PADRAO")
    assert rod.calcular(100, 200) == pytest.approx(370.0)
    assert rod.calcular(600, 100) == pytest.approx(600 * 1.8 + 95.0 + 120.0)
    assert rod.estimar_prazo_dias_uteis(700) == 2

    aer = registro.obter("EXPRESSO_AEREO")
    assert aer.calcular(50, 100) == pytest.approx(50 * 5.4 + 210.0 + 85.0)
    assert aer.calcular(150, 100) == pytest.approx(150 * 5.4 + 210.0 + 85.0 + 300.0)
    assert aer.estimar_prazo_dias_uteis(500) == 1

    ref = registro.obter("REFRIGERADO")
    assert ref.calcular(20, 100) == pytest.approx(20 * 3.2 + 165.0)
    assert ref.calcular(20, 400) == pytest.approx(20 * 3.2 + 400 * 1.65 + 210.0)
    assert ref.estimar_prazo_dias_uteis(800) == 2

    per = registro.obter("CARGA_PERIGOSA")
    assert per.calcular(10, 50) == pytest.approx(45.0 + 125.0 + 400.0)
    assert per.estimar_prazo_dias_uteis(900) == 3


def test_drone_urbano_valido_e_limites():
    drone = RegistroModalidadesFrete().obter("DRONE_URBANO")
    assert drone.calcular(15.0, 30.0) == pytest.approx(45.0 + 30.0 * 1.80)
    assert drone.estimar_prazo_dias_uteis(10.0) == 1

    with pytest.raises(LimiteModalidadeExcedidoError):
        drone.calcular(15.1, 10.0)

    with pytest.raises(LimiteModalidadeExcedidoError):
        drone.calcular(10.0, 30.1)


def test_registro_modalidade_extensivel_ocp_e_invalida():
    class FreteMaritimo(CalculadoraFrete):
        def calcular(self, peso_kg: float, distancia_km: float) -> float:
            return peso_kg * 0.5 + distancia_km * 0.3

        def estimar_prazo_dias_uteis(self, distancia_km: float) -> int:
            return 10

    registro = RegistroModalidadesFrete()
    registro.registrar("MARITIMO", FreteMaritimo())
    assert registro.obter("maritimo").calcular(100, 100) == pytest.approx(80.0)

    with pytest.raises(ModalidadeInvalidaError):
        registro.obter("TELETRANSPORTE")


def test_calculadora_imposto_aliquotas():
    calc = CalculadoraImposto()
    assert calc.calcular(100.0, "sp", "SP") == pytest.approx(7.0)
    assert calc.calcular(100.0, "SP", "RJ") == pytest.approx(12.0)
    assert calc.calcular(100.0, "SP", "BA") == pytest.approx(18.0)


def test_calculadora_seguro():
    calc = CalculadoraSeguro()
    assert calc.calcular(1000.0, "GERAL") == pytest.approx(25.0)
    assert calc.calcular(1000.0, "ELETRONICOS") == pytest.approx(37.5)
    assert calc.calcular(1000.0, "PERECIVEIS") == pytest.approx(32.5)


def test_calculadora_desconto_vip_e_piso_minimo():
    calc = CalculadoraDesconto()
    # Não VIP acima do piso
    assert calc.calcular(200.0, False) == (0.0, 200.0)
    # VIP <= 1000 (5%) acima do piso
    assert calc.calcular(200.0, True) == (10.0, 190.0)
    # VIP > 1000 (15%)
    assert calc.calcular(2000.0, True) == (300.0, 1700.0)
    # VIP com subtotal próximo de R$ 50,00 -> respeita piso mínimo (Ticket #2)
    desconto, total = calc.calcular(51.0, True)
    assert total == 50.00
    assert desconto == 1.00
    # Subtotal abaixo do piso mínimo
    assert calc.calcular(35.0, True) == (0.0, 50.00)
