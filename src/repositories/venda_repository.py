
from datetime import date
from decimal import Decimal

from mysql.connector import Error

from src.models.venda import Venda
from src.repositories.conexao import (
    ErroNegocio,
    conectar,
    consultar,
    mensagem_erro
)


def registrar(venda: Venda) -> int:
    """Registra uma venda e baixa os lotes pelo método FEFO."""

    if not venda.itens:
        raise ValueError("A venda precisa ter pelo menos um produto.")

    try:
        conn = conectar()
    except Error as e:
        raise ErroNegocio(mensagem_erro(e)) from e

    try:
        cur = conn.cursor()

        cur.execute(
            """
            INSERT INTO vendas (cliente_id, forma_pagamento)
            VALUES (%s, %s)
            """,
            (venda.cliente_id, venda.forma_pagamento)
        )

        venda_id = cur.lastrowid

        for item in venda.itens:
            quantidade = Decimal(str(item.quantidade))
            preco = Decimal(str(item.preco))

            if (
                not quantidade.is_finite()
                or quantidade <= 0
                or not preco.is_finite()
                or preco < 0
            ):
                raise ValueError(
                    f'Quantidade ou preço inválido para "{item.nome}".'
                )

            cur.execute(
                """
                SELECT estoque, custo
                FROM produtos
                WHERE id = %s
                FOR UPDATE
                """,
                (item.produto_id,)
            )

            produto = cur.fetchone()

            if produto is None:
                raise ErroNegocio(
                    f'O produto "{item.nome}" não foi encontrado.'
                )

            estoque = Decimal(str(produto[0]))
            custo_medio = Decimal(str(produto[1]))

            if estoque < quantidade:
                raise ErroNegocio(
                    f'Estoque insuficiente para "{item.nome}". '
                    f'Disponível: {estoque}.'
                )

            cur.execute(
                """
                SELECT
                    id,
                    quantidade_disponivel,
                    custo_unitario,
                    validade
                FROM itens_compra
                WHERE produto_id = %s
                  AND quantidade_disponivel > 0
                ORDER BY
                    validade IS NULL,
                    validade ASC,
                    id ASC
                FOR UPDATE
                """,
                (item.produto_id,)
            )

            lotes = cur.fetchall()

            quantidade_em_lotes = sum(
                (Decimal(str(lote[1])) for lote in lotes),
                Decimal("0")
            )

            if quantidade_em_lotes > estoque:
                raise ErroNegocio(
                    f'O estoque dos lotes do produto "{item.nome}" '
                    f'está inconsistente com o estoque geral. '
                    f'Atual: {estoque}; lotes: {quantidade_em_lotes}.'
                )

            restante = quantidade
            custo_total = Decimal("0")

            estoque_sem_lote = estoque - quantidade_em_lotes

            for lote in lotes:
                lote_id = lote[0]
                disponivel = Decimal(str(lote[1]))
                custo_lote = Decimal(str(lote[2]))
                validade = lote[3]

                if validade is not None and validade < date.today():
                    continue

                consumir = min(restante, disponivel)

                if consumir <= 0:
                    continue

                nova_quantidade = disponivel - consumir

                cur.execute(
                    """
                    UPDATE itens_compra
                    SET quantidade_disponivel = %s
                    WHERE id = %s
                    """,
                    (nova_quantidade, lote_id)
                )

                custo_total += consumir * custo_lote
                restante -= consumir

                if restante == 0:
                    break

            if restante > 0 and estoque_sem_lote > 0:
                consumir_sem_lote = min(
                    restante,
                    estoque_sem_lote
                )

                custo_total += consumir_sem_lote * custo_medio
                restante -= consumir_sem_lote

            if restante > 0:
                raise ErroNegocio(
                    f'Estoque insuficiente dentro da validade para '
                    f'"{item.nome}". Faltam {restante}.'
                )

            custo_unitario = custo_total / quantidade

            cur.execute(
                """
                INSERT INTO itens_venda (
                    venda_id,
                    produto_id,
                    quantidade,
                    preco_unit,
                    custo_unit
                )
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    venda_id,
                    item.produto_id,
                    quantidade,
                    preco,
                    custo_unitario
                )
            )

        conn.commit()
        return venda_id

    except Error as e:
        conn.rollback()
        raise ErroNegocio(mensagem_erro(e)) from e

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def buscar_detalhes(venda_id):
    """Retorna os dados da venda e todos os produtos vendidos."""

    try:
        venda_id = int(venda_id)

        if venda_id <= 0:
            raise ValueError

    except (TypeError, ValueError):
        raise ValueError("Número de venda inválido.")

    return consultar(
        """
        SELECT
            v.id AS venda_id,
            v.data_hora,
            v.forma_pagamento,
            v.total,

            COALESCE(c.nome, 'Consumidor não identificado')
                AS cliente,

            c.telefone,

            p.nome AS produto,
            p.unidade_medida,

            iv.quantidade,
            iv.preco_unit,

            (iv.quantidade * iv.preco_unit) AS subtotal

        FROM vendas v

        LEFT JOIN clientes c
            ON c.id = v.cliente_id

        INNER JOIN itens_venda iv
            ON iv.venda_id = v.id

        INNER JOIN produtos p
            ON p.id = iv.produto_id

        WHERE v.id = %s
        ORDER BY iv.id
        """,
        (venda_id,)
    )


def compras_fiado(cliente_id):
    """Lista as últimas vendas realizadas no fiado para um cliente."""

    return consultar(
        """
        SELECT data_hora, total
        FROM vendas
        WHERE cliente_id = %s
          AND forma_pagamento = 'fiado'
        ORDER BY data_hora DESC
        LIMIT 100
        """,
        (cliente_id,)
    )
