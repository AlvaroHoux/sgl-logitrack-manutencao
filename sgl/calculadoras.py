"""Calculadoras de impostos, seguro de carga e descontos comerciais (SRP/DRY)."""

ESTADOS_SUL_SUDESTE = frozenset({"SP", "RJ", "MG", "PR", "SC", "RS"})


class CalculadoraImposto:
    """Calcula a alíquota de imposto estadual sobre o valor do frete."""

    ALIQUOTA_INTRAESTADUAL = 0.07
    ALIQUOTA_SUL_SUDESTE = 0.12
    ALIQUOTA_OUTROS_ESTADOS = 0.18

    def calcular(
        self, valor_frete: float, estado_origem: str, estado_destino: str
    ) -> float:
        """Retorna o valor do imposto com base nos estados de origem e destino."""
        origem = (estado_origem or "").strip().upper()
        destino = (estado_destino or "").strip().upper()
        if origem == destino:
            return valor_frete * self.ALIQUOTA_INTRAESTADUAL
        if destino in ESTADOS_SUL_SUDESTE:
            return valor_frete * self.ALIQUOTA_SUL_SUDESTE
        return valor_frete * self.ALIQUOTA_OUTROS_ESTADOS


class CalculadoraSeguro:
    """Calcula o valor do seguro da carga conforme tipo e valor declarado."""

    TAXA_BASE = 0.025
    MULTIPLICADORES: dict[str, float] = {
        "ELETRONICOS": 1.5,
        "PERECIVEIS": 1.3,
    }

    def calcular(self, valor_declarado: float, tipo_carga: str) -> float:
        """Retorna o valor do seguro considerando o fator de risco do tipo de carga."""
        tipo = (tipo_carga or "").strip().upper()
        multiplicador = self.MULTIPLICADORES.get(tipo, 1.0)
        return max(0.0, valor_declarado) * self.TAXA_BASE * multiplicador


class CalculadoraDesconto:
    """Calcula desconto VIP garantindo o piso mínimo operacional de R$ 50,00 (Ticket #2)."""

    PISO_MINIMO_OPERACIONAL = 50.00
    LIMITE_SUBTOTAL_VIP_ALTO = 1000.00
    PERCENTUAL_VIP_ALTO = 0.15
    PERCENTUAL_VIP_PADRAO = 0.05

    def calcular(self, subtotal: float, cliente_vip: bool) -> tuple[float, float]:
        """Retorna (desconto_aplicado, total_final) respeitando o piso operacional."""
        if subtotal < self.PISO_MINIMO_OPERACIONAL:
            return 0.0, round(self.PISO_MINIMO_OPERACIONAL, 2)

        desconto = 0.0
        if cliente_vip:
            taxa = (
                self.PERCENTUAL_VIP_ALTO
                if subtotal > self.LIMITE_SUBTOTAL_VIP_ALTO
                else self.PERCENTUAL_VIP_PADRAO
            )
            desconto = subtotal * taxa

        total_final = subtotal - desconto
        if total_final < self.PISO_MINIMO_OPERACIONAL:
            total_final = self.PISO_MINIMO_OPERACIONAL
            desconto = subtotal - self.PISO_MINIMO_OPERACIONAL

        return round(desconto, 2), round(total_final, 2)
