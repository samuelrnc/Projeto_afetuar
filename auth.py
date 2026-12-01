import bcrypt

from db import cursor


def cadastrar_usuario(nome, email, senha):
    senha_hash = bcrypt.hashpw(senha.encode(), bcrypt.gensalt()).decode()
    with cursor() as cur:
        cur.execute(
            "INSERT INTO usuario (nome, email, senha_hash) VALUES (%s, %s, %s)",
            (nome, email.strip().lower(), senha_hash),
        )


def login(email, senha):
    with cursor() as cur:
        cur.execute(
            "SELECT id_usuario, senha_hash FROM usuario WHERE email = %s",
            (email.strip().lower(),),
        )
        linha = cur.fetchone()
    if linha and bcrypt.checkpw(senha.encode(), linha[1].encode()):
        return linha[0]
    return None
