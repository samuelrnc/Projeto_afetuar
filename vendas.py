from decimal import Decimal

from crud import pertence
from db import cursor


def registrar(id_usuario, id_cliente, id_funcionario, itens):
    if not itens:
        raise ValueError("A venda precisa ter ao menos um item.")
    with cursor() as cur:
        if not pertence(cur, "cliente", id_cliente, id_usuario):
            raise ValueError("Cliente não encontrado.")
        if not pertence(cur, "funcionario", id_funcionario, id_usuario):
            raise ValueError("Funcionário não encontrado.")
        cur.execute(
            """INSERT INTO venda (id_cliente, id_funcionario, id_usuario)
               VALUES (%s, %s, %s) RETURNING id_venda""",
            (id_cliente, id_funcionario, id_usuario),
        )
        id_venda = cur.fetchone()[0]
        total = Decimal("0")
        for id_produto, quantidade in itens:
            cur.execute(
                """SELECT preco, qtd_estoque FROM produto
                   WHERE id_produto = %s AND id_usuario = %s FOR UPDATE""",
                (id_produto, id_usuario),
            )
            produto = cur.fetchone()
            if produto is None:
                raise ValueError(f"Produto {id_produto} não encontrado.")
            if produto[1] < quantidade:
                raise ValueError(f"Estoque insuficiente para o produto {id_produto}.")
            cur.execute(
                """INSERT INTO item_venda (id_venda, id_produto, quantidade, preco_unitario)
                   VALUES (%s, %s, %s, %s)""",
                (id_venda, id_produto, quantidade, produto[0]),
            )
            cur.execute(
                "UPDATE produto SET qtd_estoque = qtd_estoque - %s WHERE id_produto = %s",
                (quantidade, id_produto),
            )
            total += produto[0] * quantidade
        cur.execute("UPDATE venda SET valor_total = %s WHERE id_venda = %s", (total, id_venda))
        return id_venda


def listar(id_usuario):
    with cursor() as cur:
        cur.execute(
            """SELECT v.id_venda, v.data_venda, v.horario, c.nome, f.nome, v.valor_total
               FROM venda v
               INNER JOIN cliente c ON c.id_cliente = v.id_cliente
               INNER JOIN funcionario f ON f.id_funcionario = v.id_funcionario
               WHERE v.id_usuario = %s
               ORDER BY v.data_venda DESC, v.horario DESC""",
            (id_usuario,),
        )
        return cur.fetchall()


def itens(id_usuario, id_venda):
    with cursor() as cur:
        cur.execute(
            """SELECT p.nome, i.quantidade, i.preco_unitario, i.quantidade * i.preco_unitario
               FROM item_venda i
               INNER JOIN venda v ON v.id_venda = i.id_venda
               INNER JOIN produto p ON p.id_produto = i.id_produto
               WHERE i.id_venda = %s AND v.id_usuario = %s
               ORDER BY p.nome""",
            (id_venda, id_usuario),
        )
        return cur.fetchall()


def excluir(id_usuario, id_venda):
    with cursor() as cur:
        if not _da_venda(cur, id_venda, id_usuario):
            return False
        cur.execute(
            """UPDATE produto p SET qtd_estoque = p.qtd_estoque + i.quantidade
               FROM item_venda i
               WHERE i.id_produto = p.id_produto AND i.id_venda = %s""",
            (id_venda,),
        )
        cur.execute("DELETE FROM venda WHERE id_venda = %s", (id_venda,))
        return True


def _da_venda(cur, id_venda, id_usuario):
    cur.execute(
        "SELECT 1 FROM venda WHERE id_venda = %s AND id_usuario = %s",
        (id_venda, id_usuario),
    )
    return cur.fetchone() is not None
