"""Modelos de domínio e máquina de estados do Sistema de Gestão Logística."""

import json
from dataclasses import asdict, dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any


class StatusEntrega(str, Enum):
    """Estados válidos do ciclo de vida de uma entrega."""

    PENDENTE_COLETA = "PENDENTE_COLETA"
    EM_TRANSITO = "EM_TRANSITO"
    ENTREGUE = "ENTREGUE"
    CANCELADO = "CANCELADO"


TRANSICOES_VALIDAS: dict[StatusEntrega, set[StatusEntrega]] = {
    StatusEntrega.PENDENTE_COLETA: {StatusEntrega.EM_TRANSITO, StatusEntrega.CANCELADO},
    StatusEntrega.EM_TRANSITO: {StatusEntrega.ENTREGUE, StatusEntrega.CANCELADO},
    StatusEntrega.ENTREGUE: set(),
    StatusEntrega.CANCELADO: set(),
}


@dataclass(frozen=True)
class Endereco:
    """Objeto de valor para representar um endereço postal."""

    rua: str
    cidade: str
    estado: str
    cep: str

    def formatar(self) -> str:
        """Formata o endereço completo em uma única string padronizada."""
        return f"{self.rua}, {self.cidade}-{self.estado.strip().upper()} ({self.cep})"


@dataclass(frozen=True)
class Cliente:
    """Objeto de valor com dados cadastrais do cliente."""

    nome: str
    cpf: str
    email: str
    vip: bool = False


@dataclass(frozen=True)
class Carga:
    """Objeto de valor com características físicas e comerciais da carga."""

    peso_kg: float
    distancia_km: float
    tipo_carga: str
    valor_declarado: float


@dataclass
class PedidoEntrega:
    """Entidade principal que representa um pedido de entrega registrado no SGL."""

    id_pedido: str
    cliente_nome: str
    cliente_cpf: str
    cliente_email: str
    origem: str
    destino: str
    peso_kg: float
    distancia_km: float
    modalidade: str
    valor_frete: float
    imposto: float
    seguro: float
    desconto: float
    total: float
    status: StatusEntrega = StatusEntrega.PENDENTE_COLETA
    data_criacao: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> dict[str, Any]:
        """Serializa o pedido para dicionário compatível com JSON e persistência."""
        return {
            "id": self.id_pedido,
            "cliente": self.cliente_nome,
            "cpf": self.cliente_cpf,
            "email": self.cliente_email,
            "origem": self.origem,
            "destino": self.destino,
            "peso": self.peso_kg,
            "distancia": self.distancia_km,
            "modalidade": self.modalidade,
            "valor_frete": self.valor_frete,
            "imposto": self.imposto,
            "seguro": self.seguro,
            "desconto": self.desconto,
            "total": self.total,
            "status": self.status.value,
            "data_criacao": self.data_criacao,
        }

    @classmethod
    def from_dict(cls, dados: dict[str, Any]) -> "PedidoEntrega":
        """Reconstrói uma instância de PedidoEntrega a partir de um dicionário."""
        return cls(
            id_pedido=str(dados["id"]),
            cliente_nome=str(dados["cliente"]),
            cliente_cpf=str(dados["cpf"]),
            cliente_email=str(dados["email"]),
            origem=str(dados["origem"]),
            destino=str(dados["destino"]),
            peso_kg=float(dados["peso"]),
            distancia_km=float(dados["distancia"]),
            modalidade=str(dados["modalidade"]),
            valor_frete=float(dados["valor_frete"]),
            imposto=float(dados["imposto"]),
            seguro=float(dados["seguro"]),
            desconto=float(dados["desconto"]),
            total=float(dados["total"]),
            status=StatusEntrega(dados["status"]),
            data_criacao=str(dados["data_criacao"]),
        )


@dataclass(frozen=True)
class ResultadoCotacao:
    """Resultado padronizado de uma cotação rápida de frete."""

    modalidade: str
    valor_frete: float
    imposto: float
    valor_total: float
    prazo_estimado_dias_uteis: int
    status: str = "sucesso"

    def to_dict(self) -> dict[str, Any]:
        """Converte o resultado da cotação para dicionário."""
        return asdict(self)

    def to_json(self) -> str:
        """Serializa o resultado da cotação em formato JSON padronizado."""
        return json.dumps(self.to_dict(), ensure_ascii=False)
