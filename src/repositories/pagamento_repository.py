from src.repositories.conexao import consultar, executar


def listar(cliente_id):
    return consultar("SELECT data_hora, valor FROM pagamentos "
                     "WHERE cliente_id=%s ORDER BY data_hora DESC LIMIT 100",
                     (cliente_id,))


def registrar(cliente_id, valor):
    executar("INSERT INTO pagamentos (cliente_id, valor) VALUES (%s, %s)",
             (cliente_id, valor))
