from src.repositories.conexao import consultar


def vendas_por_dia(limite=90):
    return consultar(
        "SELECT DATE(data_hora) AS dia, COUNT(*) AS qtd, "
        "COALESCE(SUM(CASE WHEN forma_pagamento='avista' THEN total END),0) AS avista, "
        "COALESCE(SUM(CASE WHEN forma_pagamento='fiado' THEN total END),0) AS fiado, "
        "SUM(total) AS total FROM vendas "
        "GROUP BY DATE(data_hora) ORDER BY dia DESC LIMIT %s", (limite,))


def vendas_totais():
    return consultar(
        "SELECT "
        "COALESCE(SUM(CASE WHEN DATE(data_hora)=CURDATE() THEN total END),0) AS hoje, "
        "COALESCE(SUM(CASE WHEN YEAR(data_hora)=YEAR(CURDATE()) "
        "AND MONTH(data_hora)=MONTH(CURDATE()) THEN total END),0) AS mes, "
        "COALESCE(SUM(total),0) AS geral FROM vendas")[0]
