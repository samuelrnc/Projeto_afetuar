from psycopg2 import sql

from db import cursor

TABELAS = {
    "categoria": {"pk": "id_categoria", "campos": ["nome_categoria", "descricao"]},
    "fornecedor": {"pk": "id_fornecedor", "campos": ["nome_fantasia", "cnpj", "telefone"]},
    "cliente": {"pk": "id_cliente", "campos": ["nome", "telefone", "endereco", "email"]},
    "funcionario": {"pk": "id_funcionario", "campos": ["nome", "cargo", "telefone", "cpf"]},
}


def pertence(cur, tabela, id_registro, id_usuario):
    consulta = sql.SQL("SELECT 1 FROM {} WHERE {} = %s AND id_usuario = %s").format(
        sql.Identifier(tabela), sql.Identifier(TABELAS[tabela]["pk"])
    )
    cur.execute(consulta, (id_registro, id_usuario))
    return cur.fetchone() is not None


def criar(tabela, id_usuario, valores):
    colunas = TABELAS[tabela]["campos"] + ["id_usuario"]
    consulta = sql.SQL("INSERT INTO {} ({}) VALUES ({})").format(
        sql.Identifier(tabela),
        sql.SQL(", ").join(sql.Identifier(c) for c in colunas),
        sql.SQL(", ").join([sql.Placeholder()] * len(colunas)),
    )
    with cursor() as cur:
        cur.execute(consulta, list(valores) + [id_usuario])


def listar(tabela, id_usuario, busca=""):
    cfg = TABELAS[tabela]
    coluna_busca = cfg["campos"][0]
    consulta = sql.SQL(
        "SELECT {} FROM {} WHERE id_usuario = %s AND LOWER({}) LIKE LOWER(%s) ORDER BY {}"
    ).format(
        sql.SQL(", ").join(sql.Identifier(c) for c in [cfg["pk"]] + cfg["campos"]),
        sql.Identifier(tabela),
        sql.Identifier(coluna_busca),
        sql.Identifier(coluna_busca),
    )
    with cursor() as cur:
        cur.execute(consulta, (id_usuario, f"%{busca}%"))
        return cur.fetchall()


def atualizar(tabela, id_usuario, id_registro, valores):
    cfg = TABELAS[tabela]
    consulta = sql.SQL("UPDATE {} SET {} WHERE {} = %s AND id_usuario = %s").format(
        sql.Identifier(tabela),
        sql.SQL(", ").join(sql.SQL("{} = %s").format(sql.Identifier(c)) for c in cfg["campos"]),
        sql.Identifier(cfg["pk"]),
    )
    with cursor() as cur:
        cur.execute(consulta, list(valores) + [id_registro, id_usuario])
        return cur.rowcount > 0


def excluir(tabela, id_usuario, id_registro):
    consulta = sql.SQL("DELETE FROM {} WHERE {} = %s AND id_usuario = %s").format(
        sql.Identifier(tabela), sql.Identifier(TABELAS[tabela]["pk"])
    )
    with cursor() as cur:
        cur.execute(consulta, (id_registro, id_usuario))
        return cur.rowcount > 0
