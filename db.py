import os
from contextlib import contextmanager
from pathlib import Path

import psycopg2
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env", override=True)


@contextmanager
def cursor():
    if not os.getenv("DB_PASSWORD"):
        raise ValueError("DB_PASSWORD não encontrada. Confira o .env ao lado do db.py.")
    con = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
    )
    try:
        with con:
            with con.cursor() as cur:
                yield cur
    finally:
        con.close()