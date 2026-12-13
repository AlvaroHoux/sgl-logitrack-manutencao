"""Testes da camada de persistência Repository (SQLite e JSON) — Ticket #7."""

from sgl.modelos import PedidoEntrega, StatusEntrega
from sgl.repositorios import RepositorioEntregasJSON, RepositorioEntregasSQLite


def _criar_pedido_exemplo(id_pedido: str = "PED-100") -> PedidoEntrega:
    return PedidoEntrega(
        id_pedido=id_pedido,
        cliente_nome="Ana Costa",
        cliente_cpf="111.222.333-44",
        cliente_email="ana@teste.com",
        origem="Rua A, São Paulo-SP (01000-000)",
        destino="Rua B, Campinas-SP (13000-000)",
        peso_kg=10.0,
        distancia_km=100.0,
        modalidade="RODOVIARIO_PADRAO",
        valor_frete=113.0,
        imposto=7.91,
        seguro=5.0,
        desconto=0.0,
        total=125.91,
    )


def test_repositorio_sqlite_persiste_entre_instancias(tmp_path):
    db_file = str(tmp_path / "entregas.db")
    repo1 = RepositorioEntregasSQLite(caminho_db=db_file)
    pedido = _criar_pedido_exemplo("PED-SQL-1")
    repo1.salvar(pedido)

    # Nova instância simulando reinício de container
    repo2 = RepositorioEntregasSQLite(caminho_db=db_file)
    recuperado = repo2.buscar_por_id("PED-SQL-1")
    assert recuperado is not None
    assert recuperado.cliente_nome == "Ana Costa"
    assert recuperado.status == StatusEntrega.PENDENTE_COLETA

    recuperado.status = StatusEntrega.EM_TRANSITO
    assert repo2.atualizar(recuperado) is True
    assert repo2.buscar_por_id("PED-SQL-1").status == StatusEntrega.EM_TRANSITO
    assert len(repo2.listar_todos()) == 1
    assert repo2.buscar_por_id("INEXISTENTE") is None


def test_repositorio_json_persiste_entre_instancias(tmp_path):
    json_file = str(tmp_path / "entregas.json")
    repo1 = RepositorioEntregasJSON(caminho_arquivo=json_file)
    pedido = _criar_pedido_exemplo("PED-JSON-1")
    repo1.salvar(pedido)

    repo2 = RepositorioEntregasJSON(caminho_arquivo=json_file)
    recuperado = repo2.buscar_por_id("PED-JSON-1")
    assert recuperado is not None
    assert recuperado.total == 125.91

    recuperado.status = StatusEntrega.ENTREGUE
    assert repo2.atualizar(recuperado) is True
    assert repo2.listar_todos()[0].status == StatusEntrega.ENTREGUE

    nao_existe = _criar_pedido_exemplo("PED-NAO-EXISTE")
    assert repo2.atualizar(nao_existe) is False
    assert repo2.buscar_por_id("PED-NAO-EXISTE") is None
