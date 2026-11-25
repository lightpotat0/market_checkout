"""Conexão com o MySQL e funções básicas de consulta.

As regras importantes (baixa de estoque, soma no fiado, limite etc.) ficam
nos gatilhos do banco (database/schema.sql). Aqui só executamos o SQL e
traduzimos os erros para mensagens simples.
"""
import configparser
import os

import mysql.connector
from mysql.connector import Error

PASTA_RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ARQ_CONFIG = os.path.join(PASTA_RAIZ, "config.ini")


class ErroNegocio(Exception):
    """Erro com mensagem pronta para mostrar ao usuário."""


def configuracao():
    cp = configparser.ConfigParser()
    cp.read(ARQ_CONFIG, encoding="utf-8")
    s = cp["mysql"]
    return {
        "host": s.get("host", "localhost"),
        "port": s.getint("port", 3306),
        "user": s.get("user", "root"),
        "password": s.get("password", ""),
        "database": s.get("database", "mercado"),
    }


def conectar():
    return mysql.connector.connect(**configuracao(), charset="utf8mb4")


def mensagem_erro(e):
    if e.errno == 1644:  # SIGNAL dos gatilhos: a mensagem já está em português
        return e.msg
    if e.errno == 1451:
        return ("Não é possível excluir: este registro já foi usado em vendas "
                "ou pagamentos.")
    if e.errno == 1062:
        return "Já existe um registro com esse nome."
    if e.errno == 3819:
        return "Algum valor está fora do permitido (negativo ou inválido)."
    if e.errno in (2003, 2002, 1045, 1049):
        return ("Não foi possível conectar ao banco de dados. Verifique se o "
                "MySQL está ligado e se o arquivo config.ini está correto.\n\n"
                f"Detalhe: {e.msg}")
    return f"Erro no banco de dados: {e.msg}"


def consultar(sql, params=()):
    try:
        conn = conectar()
    except Error as e:
        raise ErroNegocio(mensagem_erro(e)) from e
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(sql, params)
        return cur.fetchall()
    except Error as e:
        raise ErroNegocio(mensagem_erro(e)) from e
    finally:
        conn.close()


def executar(sql, params=()):
    """Executa INSERT/UPDATE/DELETE e devolve o último id gerado."""
    try:
        conn = conectar()
    except Error as e:
        raise ErroNegocio(mensagem_erro(e)) from e
    try:
        cur = conn.cursor()
        cur.execute(sql, params)
        conn.commit()
        return cur.lastrowid
    except Error as e:
        conn.rollback()
        raise ErroNegocio(mensagem_erro(e)) from e
    finally:
        conn.close()


def testar():
    consultar("SELECT 1 AS ok")
    consultar("SELECT COUNT(*) AS n FROM produtos")


# Colunas acrescentadas depois da primeira versão do banco.
_COLUNAS_NOVAS = {
    "codigo_barras": "ALTER TABLE produtos "
                     "ADD COLUMN codigo_barras VARCHAR(20) NULL UNIQUE AFTER id",
    "marca": "ALTER TABLE produtos ADD COLUMN marca VARCHAR(100) NULL",
    "foto": "ALTER TABLE produtos ADD COLUMN foto VARCHAR(255) NULL",
}


def migrar():
    """Atualiza um banco criado numa versão antiga (idempotente).

    Só acrescenta o que falta; nunca apaga nem altera dados existentes.
    """
    existentes = {r["coluna"] for r in consultar(
        "SELECT COLUMN_NAME AS coluna FROM information_schema.COLUMNS "
        "WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'produtos'",
        (configuracao()["database"],))}
    for coluna, sql in _COLUNAS_NOVAS.items():
        if coluna not in existentes:
            executar(sql)
