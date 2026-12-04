
from decimal import Decimal

from mysql.connector import Error

from src.repositories.conexao import (
    ErroNegocio,
    conectar,
    mensagem_erro
)


def registrar(distribuidora_id, numero_nota, itens, observacoes=None):
    """Registra uma compra, atualiza o estoque e cria os lotes."""

    if not itens:
        raise ValueError("Adicione pelo menos um produto à compra.")

    try:
        conn = conectar()
    except Error as e:
        raise ErroNegocio(mensagem_erro(e)) from e

    try:
        cur = conn.cursor()

        total = Decimal("0")
        itens_processados = []
        estados_produtos = {}

        for item in itens:
            produto_id = int(item["produto_id"])
            quantidade = Decimal(str(item["quantidade"]))
            custo = Decimal(str(item["custo_unitario"]))

            if (
                produto_id <= 0
                or not quantidade.is_finite()
                or not custo.is_finite()
                or quantidade <= 0
                or custo < 0
            ):
                raise ValueError(
                    "Produto, quantidade ou custo unitário inválido."
                )

            if produto_id not in estados_produtos:
                cur.execute(
                    """
                    SELECT estoque, custo
                    FROM produtos
                    WHERE id = %s
                    FOR UPDATE
                    """,
                    (produto_id,)
                )

                produto = cur.fetchone()

                if produto is None:
                    raise ValueError(
                        f"Produto {produto_id} não encontrado."
                    )

                estados_produtos[produto_id] = {
                    "estoque": Decimal(str(produto[0])),
                    "custo": Decimal(str(produto[1]))
                }

            estado = estados_produtos[produto_id]

            estoque_atual = estado["estoque"]
            custo_atual = estado["custo"]

            subtotal = quantidade * custo
            novo_estoque = estoque_atual + quantidade

            novo_custo = (
                (estoque_atual * custo_atual) + subtotal
            ) / novo_estoque

            estado["estoque"] = novo_estoque
            estado["custo"] = novo_custo

            total += subtotal

            itens_processados.append({
                "produto_id": produto_id,
                "quantidade": quantidade,
                "custo": custo,
                "subtotal": subtotal,
                "validade": item.get("validade"),
                "codigo_lote": item.get("codigo_lote")
            })

        cur.execute(
            """
            INSERT INTO compras (
                distribuidora_id,
                numero_nota,
                observacoes,
                total
            )
            VALUES (%s, %s, %s, %s)
            """,
            (
                distribuidora_id,
                numero_nota,
                observacoes,
                total
            )
        )

        compra_id = cur.lastrowid

        for item in itens_processados:
            cur.execute(
                """
                INSERT INTO itens_compra (
                    compra_id,
                    produto_id,
                    codigo_lote,
                    quantidade,
                    quantidade_disponivel,
                    custo_unitario,
                    validade,
                    subtotal
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    compra_id,
                    item["produto_id"],
                    item["codigo_lote"],
                    item["quantidade"],
                    item["quantidade"],
                    item["custo"],
                    item["validade"],
                    item["subtotal"]
                )
            )

        for produto_id, estado in estados_produtos.items():
            cur.execute(
                """
                UPDATE produtos
                SET estoque = %s,
                    custo = %s
                WHERE id = %s
                """,
                (
                    estado["estoque"],
                    estado["custo"],
                    produto_id
                )
            )

        conn.commit()
        return compra_id

    except Error as e:
        conn.rollback()
        raise ErroNegocio(mensagem_erro(e)) from e

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def listar(limite=100):
    """Lista as compras mais recentes."""

    try:
        limite = int(limite)
        if limite <= 0:
            raise ValueError
    except (TypeError, ValueError):
        raise ValueError("O limite deve ser um número positivo.")

    try:
        conn = conectar()
    except Error as e:
        raise ErroNegocio(mensagem_erro(e)) from e

    try:
        cur = conn.cursor(dictionary=True)

        cur.execute(
            """
            SELECT
                c.id,
                c.numero_nota,
                c.data_compra,
                c.total,
                d.nome AS distribuidora
            FROM compras c
            LEFT JOIN distribuidoras d
                ON d.id = c.distribuidora_id
            ORDER BY c.data_compra DESC
            LIMIT %s
            """,
            (limite,)
        )

        return cur.fetchall()

    except Error as e:
        raise ErroNegocio(mensagem_erro(e)) from e

    finally:
        conn.close()


def buscar_por_id(compra_id):
    """Busca uma compra e seus respectivos produtos."""

    try:
        conn = conectar()
    except Error as e:
        raise ErroNegocio(mensagem_erro(e)) from e

    try:
        cur = conn.cursor(dictionary=True)

        cur.execute(
            """
            SELECT
                c.*,
                d.nome AS distribuidora
            FROM compras c
            LEFT JOIN distribuidoras d
                ON d.id = c.distribuidora_id
            WHERE c.id = %s
            """,
            (compra_id,)
        )

        compra = cur.fetchone()

        if compra is None:
            return None

        cur.execute(
            """
            SELECT
                ic.*,
                p.nome AS produto,
                p.unidade_medida
            FROM itens_compra ic
            INNER JOIN produtos p
                ON p.id = ic.produto_id
            WHERE ic.compra_id = %s
            ORDER BY p.nome
            """,
            (compra_id,)
        )

        compra["itens"] = cur.fetchall()

        return compra

    except Error as e:
        raise ErroNegocio(mensagem_erro(e)) from e

    finally:
        conn.close()



def lotes_por_produto(produto_id):
    """Lista somente os lotes não vencidos de um produto por validade."""

    try:
        conn = conectar()
    except Error as e:
        raise ErroNegocio(mensagem_erro(e)) from e

    try:
        cur = conn.cursor(dictionary=True)

        cur.execute(
            """
            SELECT
                id,
                compra_id,
                codigo_lote,
                quantidade,
                quantidade_disponivel,
                custo_unitario,
                validade
            FROM itens_compra
            WHERE produto_id = %s
              AND quantidade_disponivel > 0
              AND (validade IS NULL OR validade >= CURDATE())
            ORDER BY
                validade IS NULL,
                validade ASC,
                id ASC
            """,
            (produto_id,)
        )

        return cur.fetchall()

    except Error as e:
        raise ErroNegocio(mensagem_erro(e)) from e

    finally:
        conn.close()



def listar_lotes(situacao="todos", busca=""):
    """Lista lotes disponíveis e identifica sua situação de validade."""

    situacoes_validas = (
        "todos",
        "vencidos",
        "proximos",
        "validos",
        "sem_validade"
    )

    if situacao not in situacoes_validas:
        raise ValueError("Situação de validade inválida.")

    filtros = [
        "ic.quantidade_disponivel > 0",
        "(p.nome LIKE %s OR ic.codigo_lote LIKE %s)"
    ]

    parametros = [
        f"%{busca}%",
        f"%{busca}%"
    ]

    if situacao == "vencidos":
        filtros.append("ic.validade < CURDATE()")

    elif situacao == "proximos":
        filtros.append(
            """
            ic.validade >= CURDATE()
            AND ic.validade <= DATE_ADD(CURDATE(), INTERVAL 30 DAY)
            """
        )

    elif situacao == "validos":
        filtros.append(
            "ic.validade > DATE_ADD(CURDATE(), INTERVAL 30 DAY)"
        )

    elif situacao == "sem_validade":
        filtros.append("ic.validade IS NULL")

    sql = f"""
        SELECT
            ic.id AS lote_id,
            ic.produto_id,
            p.nome AS produto,
            p.unidade_medida,
            ic.codigo_lote,
            ic.quantidade,
            ic.quantidade_disponivel,
            ic.custo_unitario,
            ic.validade,
            CASE
                WHEN ic.validade IS NULL THEN 'SEM VALIDADE'
                WHEN ic.validade < CURDATE() THEN 'VENCIDO'
                WHEN ic.validade <= DATE_ADD(CURDATE(), INTERVAL 30 DAY)
                    THEN 'PRÓXIMO DO VENCIMENTO'
                ELSE 'DENTRO DA VALIDADE'
            END AS situacao
        FROM itens_compra ic
        INNER JOIN produtos p
            ON p.id = ic.produto_id
        WHERE {" AND ".join(filtros)}
        ORDER BY
            ic.validade IS NULL,
            ic.validade ASC,
            p.nome ASC
    """

    try:
        conn = conectar()
    except Error as e:
        raise ErroNegocio(mensagem_erro(e)) from e

    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(sql, parametros)
        return cur.fetchall()

    except Error as e:
        raise ErroNegocio(mensagem_erro(e)) from e

    finally:
        conn.close()
