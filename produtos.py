from crud import pertence
from db import cursor


def listar(id_usuario, busca=""):
    with cursor() as cur:
        cur.execute(
            """SELECT p.id_produto, p.nome, p.preco, p.qtd_estoque,
                      c.nome_categoria, f.nome_fantasia
               FROM produto p
               INNER JOIN categoria c ON c.id_categoria = p.id_categoria
               INNER JOIN fornecedor f ON f.id_fornecedor = p.id_fornecedor
               WHERE p.id_usuario = %s AND LOWER(p.nome) LIKE LOWER(%s)
               ORDER BY p.nome""",
            (id_usuario, f"%{busca}%"),
        )
        return cur.fetchall()


def vinculos_validos(cur, id_usuario, id_categoria, id_fornecedor):
    return pertence(cur, "categoria", id_categoria, id_usuario) and pertence(
        cur, "fornecedor", id_fornecedor, id_usuario
    )


def criar(id_usuario, nome, descricao, preco, estoque, id_categoria, id_fornecedor):
    with cursor() as cur:
        if not vinculos_validos(cur, id_usuario, id_categoria, id_fornecedor):
            return False
        cur.execute(
            """INSERT INTO produto
               (nome, descricao, preco, qtd_estoque, id_categoria, id_fornecedor, id_usuario)
               VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            (nome, descricao, preco, estoque, id_categoria, id_fornecedor, id_usuario),
        )
        return True


def atualizar(id_usuario, id_produto, nome, descricao, preco, estoque, id_categoria, id_fornecedor):
    with cursor() as cur:
        if not vinculos_validos(cur, id_usuario, id_categoria, id_fornecedor):
            return False
        cur.execute(
            """UPDATE produto
               SET nome = %s, descricao = %s, preco = %s, qtd_estoque = %s,
                   id_categoria = %s, id_fornecedor = %s
               WHERE id_produto = %s AND id_usuario = %s""",
            (nome, descricao, preco, estoque, id_categoria, id_fornecedor, id_produto, id_usuario),
        )
        return cur.rowcount > 0


def excluir(id_usuario, id_produto):
    with cursor() as cur:
        cur.execute(
            "DELETE FROM produto WHERE id_produto = %s AND id_usuario = %s",
            (id_produto, id_usuario),
        )
        return cur.rowcount > 0
