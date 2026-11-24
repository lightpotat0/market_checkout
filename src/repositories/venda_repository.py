from mysql.connector import Error

from src.models.venda import Venda
from src.repositories.conexao import (ErroNegocio, conectar, consultar,
                                      mensagem_erro)


def registrar(venda: Venda) -> int:
    """Grava a venda e seus itens numa única transação.

    Se algum item der erro (estoque insuficiente, limite de fiado), a venda
    inteira é cancelada. Os gatilhos do banco cuidam do estoque e da conta.
    """
    try:
        conn = conectar()
    except Error as e:
        raise ErroNegocio(mensagem_erro(e)) from e
    try:
        cur = conn.cursor()
        cur.execute("INSERT INTO vendas (cliente_id, forma_pagamento) "
                    "VALUES (%s, %s)", (venda.cliente_id, venda.forma_pagamento))
        venda_id = cur.lastrowid
        for i in venda.itens:
            cur.execute("INSERT INTO itens_venda "
                        "(venda_id, produto_id, quantidade, preco_unit) "
                        "VALUES (%s, %s, %s, %s)",
                        (venda_id, i.produto_id, i.quantidade, i.preco))
        conn.commit()
        return venda_id
    except Error as e:
        conn.rollback()
        raise ErroNegocio(mensagem_erro(e)) from e
    finally:
        conn.close()


def compras_fiado(cliente_id):
    return consultar("SELECT data_hora, total FROM vendas "
                     "WHERE cliente_id=%s AND forma_pagamento='fiado' "
                     "ORDER BY data_hora DESC LIMIT 100", (cliente_id,))
