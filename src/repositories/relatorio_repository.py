
from src.repositories.conexao import consultar


def validar_limite(limite, padrao):
    try:
        limite = int(limite)
        if limite <= 0:
            raise ValueError
        return limite
    except (TypeError, ValueError):
        raise ValueError("O limite deve ser um número positivo.")


def vendas_por_dia(limite=90):
    """Retorna vendas diárias separadas por forma de pagamento."""

    limite = validar_limite(limite, 90)

    return consultar(
        """
        SELECT
            DATE(data_hora) AS dia,
            COUNT(*) AS qtd,

            COALESCE(SUM(
                CASE WHEN forma_pagamento = 'dinheiro'
                THEN total ELSE 0 END
            ), 0) AS dinheiro,

            COALESCE(SUM(
                CASE WHEN forma_pagamento = 'cartao'
                THEN total ELSE 0 END
            ), 0) AS cartao,

            COALESCE(SUM(
                CASE WHEN forma_pagamento = 'pix'
                THEN total ELSE 0 END
            ), 0) AS pix,

            COALESCE(SUM(
                CASE WHEN forma_pagamento = 'fiado'
                THEN total ELSE 0 END
            ), 0) AS fiado,

            COALESCE(SUM(total), 0) AS total

        FROM vendas
        GROUP BY DATE(data_hora)
        ORDER BY dia DESC
        LIMIT %s
        """,
        (limite,)
    )


def vendas_totais():
    """Retorna o faturamento de hoje, do mês e geral."""

    linhas = consultar(
        """
        SELECT
            COALESCE(SUM(
                CASE
                    WHEN DATE(data_hora) = CURDATE()
                    THEN total ELSE 0
                END
            ), 0) AS hoje,

            COALESCE(SUM(
                CASE
                    WHEN YEAR(data_hora) = YEAR(CURDATE())
                    AND MONTH(data_hora) = MONTH(CURDATE())
                    THEN total ELSE 0
                END
            ), 0) AS mes,

            COALESCE(SUM(total), 0) AS geral

        FROM vendas
        """
    )

    return linhas[0]


def lucro_por_dia(limite=90):
    """Calcula faturamento, custo e lucro agrupados por dia."""

    limite = validar_limite(limite, 90)

    return consultar(
        """
        SELECT
            DATE(v.data_hora) AS dia,
            COUNT(DISTINCT v.id) AS qtd,

            COALESCE(SUM(
                iv.quantidade * iv.preco_unit
            ), 0) AS faturamento,

            COALESCE(SUM(
                iv.quantidade * iv.custo_unit
            ), 0) AS custo,

            COALESCE(SUM(
                iv.quantidade * (iv.preco_unit - iv.custo_unit)
            ), 0) AS lucro

        FROM vendas v
        LEFT JOIN itens_venda iv
            ON iv.venda_id = v.id

        GROUP BY DATE(v.data_hora)
        ORDER BY dia DESC
        LIMIT %s
        """,
        (limite,)
    )


def lucro_por_mes(limite=24):
    """Calcula faturamento, custo e lucro agrupados por mês."""

    limite = validar_limite(limite, 24)

    return consultar(
        """
        SELECT
            DATE_SUB(
                DATE(v.data_hora),
                INTERVAL DAYOFMONTH(v.data_hora) - 1 DAY
            ) AS mes,

            COUNT(DISTINCT v.id) AS qtd,

            COALESCE(SUM(
                iv.quantidade * iv.preco_unit
            ), 0) AS faturamento,

            COALESCE(SUM(
                iv.quantidade * iv.custo_unit
            ), 0) AS custo,

            COALESCE(SUM(
                iv.quantidade * (iv.preco_unit - iv.custo_unit)
            ), 0) AS lucro

        FROM vendas v
        LEFT JOIN itens_venda iv
            ON iv.venda_id = v.id

        GROUP BY DATE_SUB(
            DATE(v.data_hora),
            INTERVAL DAYOFMONTH(v.data_hora) - 1 DAY
        )

        ORDER BY mes DESC
        LIMIT %s
        """,
        (limite,)
    )


def produtos_mais_vendidos(limite=50):
    """Lista os produtos mais vendidos e seus resultados financeiros."""

    limite = validar_limite(limite, 50)

    return consultar(
        """
        SELECT
            p.nome,
            p.unidade_medida,

            COALESCE(SUM(iv.quantidade), 0) AS quantidade,

            COALESCE(SUM(
                iv.quantidade * iv.preco_unit
            ), 0) AS faturamento,

            COALESCE(SUM(
                iv.quantidade * iv.custo_unit
            ), 0) AS custo,

            COALESCE(SUM(
                iv.quantidade * (iv.preco_unit - iv.custo_unit)
            ), 0) AS lucro

        FROM itens_venda iv

        INNER JOIN produtos p
            ON p.id = iv.produto_id

        GROUP BY p.id, p.nome, p.unidade_medida
        ORDER BY quantidade DESC
        LIMIT %s
        """,
        (limite,)
    )
