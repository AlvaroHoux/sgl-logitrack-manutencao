"""Estratégias de cálculo de frete e registro extensível de modalidades (OCP)."""

import math
from abc import ABC, abstractmethod

from sgl.excecoes import LimiteModalidadeExcedidoError, ModalidadeInvalidaError


class CalculadoraFrete(ABC):
    """Interface base para estratégias de cálculo de frete por modalidade."""

    @abstractmethod
    def calcular(self, peso_kg: float, distancia_km: float) -> float:
        """Calcula o valor base do frete para peso e distância informados."""

    @abstractmethod
    def estimar_prazo_dias_uteis(self, distancia_km: float) -> int:
        """Estima o prazo de entrega em dias úteis para a distância informada."""


class FreteRodoviarioPadrao(CalculadoraFrete):
    """Modalidade rodoviária padrão com taxa adicional para cargas acima de 500 kg."""

    def calcular(self, peso_kg: float, distancia_km: float) -> float:
        valor = (peso_kg * 1.8) + (distancia_km * 0.95)
        if peso_kg > 500:
            valor += 120.0
        return valor

    def estimar_prazo_dias_uteis(self, distancia_km: float) -> int:
        return max(2, math.ceil(distancia_km / 350))


class FreteExpressoAereo(CalculadoraFrete):
    """Modalidade aérea expressa com taxa de despacho e adicional acima de 100 kg."""

    def calcular(self, peso_kg: float, distancia_km: float) -> float:
        valor = (peso_kg * 5.4) + (distancia_km * 2.10) + 85.0
        if peso_kg > 100:
            valor += 300.0
        return valor

    def estimar_prazo_dias_uteis(self, distancia_km: float) -> int:
        return max(1, math.ceil(distancia_km / 1000))


class FreteRefrigerado(CalculadoraFrete):
    """Modalidade refrigerada com adicional para trajetos superiores a 300 km."""

    def calcular(self, peso_kg: float, distancia_km: float) -> float:
        valor = (peso_kg * 3.2) + (distancia_km * 1.65)
        if distancia_km > 300:
            valor += 210.0
        return valor

    def estimar_prazo_dias_uteis(self, distancia_km: float) -> int:
        return max(1, math.ceil(distancia_km / 400))


class FreteCargaPerigosa(CalculadoraFrete):
    """Modalidade especializada para cargas perigosas com taxa fixa de segurança."""

    def calcular(self, peso_kg: float, distancia_km: float) -> float:
        return (peso_kg * 4.5) + (distancia_km * 2.50) + 400.0

    def estimar_prazo_dias_uteis(self, distancia_km: float) -> int:
        return max(3, math.ceil(distancia_km / 300))


class FreteDroneUrbano(CalculadoraFrete):
    """Modalidade urbana por drone (Ticket #5): limite de 15 kg e 30 km."""

    PESO_MAXIMO_KG = 15.0
    DISTANCIA_MAXIMA_KM = 30.0
    TARIFA_FIXA = 45.00
    TARIFA_POR_KM = 1.80

    def calcular(self, peso_kg: float, distancia_km: float) -> float:
        if peso_kg > self.PESO_MAXIMO_KG:
            raise LimiteModalidadeExcedidoError(
                f"DRONE_URBANO suporta no máximo {self.PESO_MAXIMO_KG} kg."
            )
        if distancia_km > self.DISTANCIA_MAXIMA_KM:
            raise LimiteModalidadeExcedidoError(
                f"DRONE_URBANO suporta no máximo {self.DISTANCIA_MAXIMA_KM} km."
            )
        return self.TARIFA_FIXA + (distancia_km * self.TARIFA_POR_KM)

    def estimar_prazo_dias_uteis(self, distancia_km: float) -> int:
        return 1


class RegistroModalidadesFrete:
    """Registro extensível de modalidades de frete (Open/Closed Principle)."""

    def __init__(self, incluir_padroes: bool = True) -> None:
        self._estrategias: dict[str, CalculadoraFrete] = {}
        if incluir_padroes:
            self._registrar_padroes()

    def _registrar_padroes(self) -> None:
        padroes: dict[str, CalculadoraFrete] = {
            "RODOVIARIO_PADRAO": FreteRodoviarioPadrao(),
            "EXPRESSO_AEREO": FreteExpressoAereo(),
            "REFRIGERADO": FreteRefrigerado(),
            "CARGA_PERIGOSA": FreteCargaPerigosa(),
            "DRONE_URBANO": FreteDroneUrbano(),
        }
        for nome, estrategia in padroes.items():
            self.registrar(nome, estrategia)

    def registrar(self, nome: str, estrategia: CalculadoraFrete) -> None:
        """Registra ou substitui uma estratégia de frete pelo nome normalizado."""
        chave = (nome or "").strip().upper()
        self._estrategias[chave] = estrategia

    def obter(self, nome: str) -> CalculadoraFrete:
        """Obtém a estratégia associada à modalidade ou lança ModalidadeInvalidaError."""
        chave = (nome or "").strip().upper()
        if chave not in self._estrategias:
            raise ModalidadeInvalidaError(f"Modalidade de frete inválida: {nome}")
        return self._estrategias[chave]

    def listar_modalidades(self) -> list[str]:
        """Retorna a lista ordenada de modalidades cadastradas."""
        return sorted(self._estrategias.keys())
