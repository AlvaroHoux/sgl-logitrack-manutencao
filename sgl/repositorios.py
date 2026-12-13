"""Camada de persistência com padrão Repository (Ticket #7)."""

import json
import sqlite3
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional

from sgl.modelos import PedidoEntrega, StatusEntrega


class RepositorioEntregas(ABC):
    """Contrato abstrato de persistência para pedidos de entrega."""

    @abstractmethod
    def salvar(self, pedido: PedidoEntrega) -> None:
        """Persiste um novo pedido de entrega."""

    @abstractmethod
    def buscar_por_id(self, id_pedido: str) -> Optional[PedidoEntrega]:
        """Busca um pedido pelo identificador ou retorna None se inexistente."""

    @abstractmethod
    def listar_todos(self) -> list[PedidoEntrega]:
        """Lista todos os pedidos persistidos em ordem de inserção."""

    @abstractmethod
    def atualizar(self, pedido: PedidoEntrega) -> bool:
        """Atualiza um pedido existente; retorna True se encontrado."""


class RepositorioEntregasSQLite(RepositorioEntregas):
    """Implementação de repositório persistente utilizando SQLite."""

    def __init__(self, caminho_db: str = "sgl_entregas.db") -> None:
        self.caminho_db = caminho_db
        self._conexao_memoria: Optional[sqlite3.Connection] = None
        if caminho_db == ":memory:":
            self._conexao_memoria = sqlite3.connect(":memory:")
        self._inicializar_esquema()

    def _conectar(self) -> sqlite3.Connection:
        if self._conexao_memoria is not None:
            return self._conexao_memoria
        return sqlite3.connect(self.caminho_db)

    def _fechar_se_necessario(self, conn: sqlite3.Connection) -> None:
        if self._conexao_memoria is None:
            conn.close()

    def _inicializar_esquema(self) -> None:
        conn = self._conectar()
        try:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS entregas (
                    id TEXT PRIMARY KEY,
                    cliente TEXT NOT NULL,
                    cpf TEXT NOT NULL,
                    email TEXT NOT NULL,
                    origem TEXT NOT NULL,
                    destino TEXT NOT NULL,
                    peso REAL NOT NULL,
                    distancia REAL NOT NULL,
                    modalidade TEXT NOT NULL,
                    valor_frete REAL NOT NULL,
                    imposto REAL NOT NULL,
                    seguro REAL NOT NULL,
                    desconto REAL NOT NULL,
                    total REAL NOT NULL,
                    status TEXT NOT NULL,
                    data_criacao TEXT NOT NULL
                )
                """
            )
            conn.commit()
        finally:
            self._fechar_se_necessario(conn)

    def _linha_para_pedido(self, linha: tuple) -> PedidoEntrega:
        return PedidoEntrega(
            id_pedido=linha[0],
            cliente_nome=linha[1],
            cliente_cpf=linha[2],
            cliente_email=linha[3],
            origem=linha[4],
            destino=linha[5],
            peso_kg=float(linha[6]),
            distancia_km=float(linha[7]),
            modalidade=linha[8],
            valor_frete=float(linha[9]),
            imposto=float(linha[10]),
            seguro=float(linha[11]),
            desconto=float(linha[12]),
            total=float(linha[13]),
            status=StatusEntrega(linha[14]),
            data_criacao=linha[15],
        )

    def salvar(self, pedido: PedidoEntrega) -> None:
        conn = self._conectar()
        try:
            conn.execute(
                """
                INSERT INTO entregas (
                    id, cliente, cpf, email, origem, destino, peso, distancia,
                    modalidade, valor_frete, imposto, seguro, desconto, total,
                    status, data_criacao
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    pedido.id_pedido,
                    pedido.cliente_nome,
                    pedido.cliente_cpf,
                    pedido.cliente_email,
                    pedido.origem,
                    pedido.destino,
                    pedido.peso_kg,
                    pedido.distancia_km,
                    pedido.modalidade,
                    pedido.valor_frete,
                    pedido.imposto,
                    pedido.seguro,
                    pedido.desconto,
                    pedido.total,
                    pedido.status.value,
                    pedido.data_criacao,
                ),
            )
            conn.commit()
        finally:
            self._fechar_se_necessario(conn)

    def buscar_por_id(self, id_pedido: str) -> Optional[PedidoEntrega]:
        conn = self._conectar()
        try:
            cursor = conn.execute(
                """
                SELECT id, cliente, cpf, email, origem, destino, peso, distancia,
                       modalidade, valor_frete, imposto, seguro, desconto, total,
                       status, data_criacao
                FROM entregas WHERE id = ?
                """,
                (id_pedido,),
            )
            linha = cursor.fetchone()
            return self._linha_para_pedido(linha) if linha else None
        finally:
            self._fechar_se_necessario(conn)

    def listar_todos(self) -> list[PedidoEntrega]:
        conn = self._conectar()
        try:
            cursor = conn.execute(
                """
                SELECT id, cliente, cpf, email, origem, destino, peso, distancia,
                       modalidade, valor_frete, imposto, seguro, desconto, total,
                       status, data_criacao
                FROM entregas ORDER BY rowid ASC
                """
            )
            return [self._linha_para_pedido(linha) for linha in cursor.fetchall()]
        finally:
            self._fechar_se_necessario(conn)

    def atualizar(self, pedido: PedidoEntrega) -> bool:
        conn = self._conectar()
        try:
            cursor = conn.execute(
                """
                UPDATE entregas
                SET status = ?, total = ?, desconto = ?
                WHERE id = ?
                """,
                (pedido.status.value, pedido.total, pedido.desconto, pedido.id_pedido),
            )
            conn.commit()
            return cursor.rowcount > 0
        finally:
            self._fechar_se_necessario(conn)


class RepositorioEntregasJSON(RepositorioEntregas):
    """Implementação alternativa de repositório persistente em arquivo JSON estruturado."""

    def __init__(self, caminho_arquivo: str = "sgl_entregas.json") -> None:
        self.caminho = Path(caminho_arquivo)
        if not self.caminho.exists():
            self._escrever_lista([])

    def _ler_lista(self) -> list[dict]:
        conteudo = self.caminho.read_text(encoding="utf-8").strip()
        if not conteudo:
            return []
        return json.loads(conteudo)

    def _escrever_lista(self, registros: list[dict]) -> None:
        self.caminho.write_text(
            json.dumps(registros, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def salvar(self, pedido: PedidoEntrega) -> None:
        registros = self._ler_lista()
        registros.append(pedido.to_dict())
        self._escrever_lista(registros)

    def buscar_por_id(self, id_pedido: str) -> Optional[PedidoEntrega]:
        for item in self._ler_lista():
            if item.get("id") == id_pedido:
                return PedidoEntrega.from_dict(item)
        return None

    def listar_todos(self) -> list[PedidoEntrega]:
        return [PedidoEntrega.from_dict(item) for item in self._ler_lista()]

    def atualizar(self, pedido: PedidoEntrega) -> bool:
        registros = self._ler_lista()
        for indice, item in enumerate(registros):
            if item.get("id") == pedido.id_pedido:
                registros[indice] = pedido.to_dict()
                self._escrever_lista(registros)
                return True
        return False
