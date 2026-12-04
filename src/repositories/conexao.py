
"""Conexão com o MySQL, migrações e funções básicas de consulta."""
import configparser
import os

import mysql.connector
from mysql.connector import Error

PASTA_RAIZ = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)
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
    return mysql.connector.connect(
        **configuracao(),
        charset="utf8mb4"
    )


def mensagem_erro(e):
    if e.errno == 1644:
        return e.msg

    if e.errno == 1451:
        return (
            "Não é possível excluir: este registro já foi usado "
            "em vendas ou pagamentos."
        )

    if e.errno == 1062:
        return "Já existe um registro com esse nome."

    if e.errno == 3819:
        return "Algum valor está fora do permitido (negativo ou inválido)."

    if e.errno in (2003, 2002, 1045, 1049):
        return (
            "Não foi possível conectar ao banco de dados. "
            "Verifique se o MySQL está ligado e se o arquivo "
            "config.ini está correto.\n\n"
            f"Detalhe: {e.msg}"
        )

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
    """Executa SQL e devolve o último ID gerado."""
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


_COLUNAS_NOVAS = {
    "codigo_barras": (
        "ALTER TABLE produtos "
        "ADD COLUMN codigo_barras VARCHAR(20) NULL UNIQUE AFTER id"
    ),
    "marca": (
        "ALTER TABLE produtos "
        "ADD COLUMN marca VARCHAR(100) NULL"
    ),
    "foto": (
        "ALTER TABLE produtos "
        "ADD COLUMN foto VARCHAR(255) NULL"
    ),
    "unidade_medida": (
        "ALTER TABLE produtos "
        "ADD COLUMN unidade_medida "
        "VARCHAR(5) NOT NULL DEFAULT 'UN'"
    ),
    "custo": (
        "ALTER TABLE produtos "
        "ADD COLUMN custo DECIMAL(10,2) NOT NULL DEFAULT 0"
    ),
}


def garantir_tabelas_compras_promocoes():
    """Cria as tabelas necessárias para compras, lotes e promoções."""

    executar("""
        CREATE TABLE IF NOT EXISTS distribuidoras (
            id INT AUTO_INCREMENT PRIMARY KEY,
            nome VARCHAR(150) NOT NULL,
            cnpj VARCHAR(18) NULL,
            telefone VARCHAR(20) NULL,
            email VARCHAR(150) NULL,
            endereco VARCHAR(255) NULL,
            observacoes TEXT NULL,
            ativo BOOLEAN NOT NULL DEFAULT TRUE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """)

    executar("""
        CREATE TABLE IF NOT EXISTS compras (
            id INT AUTO_INCREMENT PRIMARY KEY,
            distribuidora_id INT NULL,
            numero_nota VARCHAR(50) NULL,
            data_compra DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            observacoes TEXT NULL,
            total DECIMAL(10,2) NOT NULL DEFAULT 0,

            CONSTRAINT fk_compras_distribuidora
                FOREIGN KEY (distribuidora_id)
                REFERENCES distribuidoras(id)
                ON DELETE SET NULL
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """)

    executar("""
        CREATE TABLE IF NOT EXISTS itens_compra (
            id INT AUTO_INCREMENT PRIMARY KEY,
            compra_id INT NOT NULL,
            produto_id INT NOT NULL,
            codigo_lote VARCHAR(80) NULL,
            quantidade DECIMAL(12,3) NOT NULL,
            quantidade_disponivel DECIMAL(12,3) NOT NULL,
            custo_unitario DECIMAL(10,2) NOT NULL,
            validade DATE NULL,
            subtotal DECIMAL(10,2) NOT NULL,

            CONSTRAINT fk_itens_compra_compra
                FOREIGN KEY (compra_id)
                REFERENCES compras(id)
                ON DELETE CASCADE,

            CONSTRAINT fk_itens_compra_produto
                FOREIGN KEY (produto_id)
                REFERENCES produtos(id),

            INDEX idx_itens_compra_validade (validade),
            INDEX idx_itens_compra_produto (produto_id)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """)

    executar("""
        CREATE TABLE IF NOT EXISTS promocoes (
            id INT AUTO_INCREMENT PRIMARY KEY,
            produto_id INT NOT NULL,
            preco_promocional DECIMAL(10,2) NOT NULL,
            data_inicio DATETIME NOT NULL,
            data_fim DATETIME NOT NULL,
            ativo BOOLEAN NOT NULL DEFAULT TRUE,

            CONSTRAINT fk_promocoes_produto
                FOREIGN KEY (produto_id)
                REFERENCES produtos(id)
                ON DELETE CASCADE,

            INDEX idx_promocoes_periodo (
                produto_id,
                ativo,
                data_inicio,
                data_fim
            )
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """)


def garantir_custo_itens_venda():
    """Adiciona o custo histórico dos produtos vendidos."""

    colunas = {
        r["coluna"] for r in consultar(
            "SELECT COLUMN_NAME AS coluna "
            "FROM information_schema.COLUMNS "
            "WHERE TABLE_SCHEMA = %s "
            "AND TABLE_NAME = 'itens_venda'",
            (configuracao()["database"],)
        )
    }

    if "custo_unit" not in colunas:
        executar("""
            ALTER TABLE itens_venda
            ADD COLUMN custo_unit DECIMAL(10,2) NOT NULL DEFAULT 0
            AFTER preco_unit
        """)


def migrar():
    """Atualiza o banco antigo sem apagar os dados existentes."""

    banco = configuracao()["database"]

    tabelas = {
        r["tabela"] for r in consultar(
            "SELECT TABLE_NAME AS tabela "
            "FROM information_schema.TABLES "
            "WHERE TABLE_SCHEMA = %s",
            (banco,)
        )
    }

    obrigatorias = {
        "produtos",
        "itens_venda",
        "vendas",
        "contas"
    }

    faltantes = obrigatorias - tabelas

    if faltantes:
        raise ErroNegocio(
            "Faltam tabelas no banco de dados: "
            + ", ".join(sorted(faltantes))
            + ". Execute database/schema.sql primeiro."
        )

    existentes = {
        r["coluna"] for r in consultar(
            "SELECT COLUMN_NAME AS coluna "
            "FROM information_schema.COLUMNS "
            "WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'produtos'",
            (banco,)
        )
    }

    for coluna, sql in _COLUNAS_NOVAS.items():
        if coluna not in existentes:
            executar(sql)

    tipos_produtos = {
        r["coluna"]: r["tipo"] for r in consultar(
            "SELECT COLUMN_NAME AS coluna, DATA_TYPE AS tipo "
            "FROM information_schema.COLUMNS "
            "WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'produtos'",
            (banco,)
        )
    }

    for coluna in ("estoque", "estoque_minimo"):
        if tipos_produtos.get(coluna) != "decimal":
            executar(
                f"ALTER TABLE produtos "
                f"MODIFY COLUMN {coluna} "
                "DECIMAL(12,3) NOT NULL DEFAULT 0"
            )

    tipos_itens = {
        r["coluna"]: r["tipo"] for r in consultar(
            "SELECT COLUMN_NAME AS coluna, DATA_TYPE AS tipo "
            "FROM information_schema.COLUMNS "
            "WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'itens_venda'",
            (banco,)
        )
    }

    if "quantidade" not in tipos_itens:
        raise ErroNegocio(
            "A coluna quantidade não existe na tabela itens_venda."
        )

    if tipos_itens["quantidade"] != "decimal":
        executar(
            "ALTER TABLE itens_venda "
            "MODIFY COLUMN quantidade "
            "DECIMAL(12,3) NOT NULL"
        )

    garantir_custo_itens_venda()
    garantir_tabelas_compras_promocoes()

    atualizar_formas_pagamento()
    atualizar_gatilhos_venda()


def atualizar_formas_pagamento():
    """Migra vendas antigas e habilita as novas formas de pagamento."""

    colunas = consultar(
        "SELECT COLUMN_NAME AS coluna "
        "FROM information_schema.COLUMNS "
        "WHERE TABLE_SCHEMA = %s "
        "AND TABLE_NAME = 'vendas' "
        "AND COLUMN_NAME = 'forma_pagamento'",
        (configuracao()["database"],)
    )

    if not colunas:
        raise ErroNegocio(
            "A coluna forma_pagamento não existe na tabela vendas."
        )

    executar("""
        ALTER TABLE vendas
        MODIFY COLUMN forma_pagamento
        ENUM('avista', 'dinheiro', 'cartao', 'pix', 'fiado')
        NOT NULL DEFAULT 'dinheiro'
    """)

    executar("""
        UPDATE vendas
        SET forma_pagamento = 'dinheiro'
        WHERE forma_pagamento = 'avista'
    """)

    executar("""
        ALTER TABLE vendas
        MODIFY COLUMN forma_pagamento
        ENUM('dinheiro', 'cartao', 'pix', 'fiado')
        NOT NULL DEFAULT 'dinheiro'
    """)


def atualizar_gatilhos_venda():
    """Atualiza os gatilhos de venda sem limitar o fiado."""

    executar("DROP TRIGGER IF EXISTS trg_item_antes")

    executar("""
        CREATE TRIGGER trg_item_antes
        BEFORE INSERT ON itens_venda
        FOR EACH ROW
        BEGIN
            DECLARE v_estoque DECIMAL(12,3);

            SELECT estoque
            INTO v_estoque
            FROM produtos
            WHERE id = NEW.produto_id;

            IF v_estoque IS NULL OR v_estoque < NEW.quantidade THEN
                SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT =
                    'Estoque insuficiente para o produto vendido.';
            END IF;
        END
    """)

    executar("DROP TRIGGER IF EXISTS trg_item_depois")

    executar("""
        CREATE TRIGGER trg_item_depois
        AFTER INSERT ON itens_venda
        FOR EACH ROW
        BEGIN
            DECLARE v_forma VARCHAR(20);
            DECLARE v_cliente INT;

            UPDATE produtos
            SET estoque = estoque - NEW.quantidade
            WHERE id = NEW.produto_id;

            UPDATE vendas
            SET total = total + (NEW.quantidade * NEW.preco_unit)
            WHERE id = NEW.venda_id;

            SELECT forma_pagamento, cliente_id
            INTO v_forma, v_cliente
            FROM vendas
            WHERE id = NEW.venda_id;

            IF v_forma = 'fiado' THEN
                UPDATE contas
                SET saldo_devedor = saldo_devedor +
                    (NEW.quantidade * NEW.preco_unit)
                WHERE cliente_id = v_cliente;
            END IF;
        END
    """)
