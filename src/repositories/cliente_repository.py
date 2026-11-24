from src.models.cliente import Cliente
from src.repositories.conexao import consultar, executar


def listar(busca="", so_devedores=False) -> list[Cliente]:
    sql = ("SELECT cl.id, cl.nome, cl.telefone, cl.limite_fiado, c.saldo_devedor "
           "FROM clientes cl JOIN contas c ON c.cliente_id = cl.id "
           "WHERE cl.nome LIKE %s")
    if so_devedores:
        sql += " AND c.saldo_devedor > 0"
    return [Cliente(**r) for r in consultar(sql + " ORDER BY cl.nome", (f"%{busca}%",))]


def salvar(c: Cliente):
    if c.id is None:
        executar("INSERT INTO clientes (nome, telefone, limite_fiado) "
                 "VALUES (%s, %s, %s)", (c.nome, c.telefone, c.limite_fiado))
    else:
        executar("UPDATE clientes SET nome=%s, telefone=%s, limite_fiado=%s "
                 "WHERE id=%s", (c.nome, c.telefone, c.limite_fiado, c.id))


def excluir(cliente_id):
    executar("DELETE FROM clientes WHERE id=%s", (cliente_id,))


def definir_saldo_inicial(nome, saldo):
    """Usado na importação: quanto o cliente já devia antes do sistema."""
    executar("UPDATE contas SET saldo_devedor=%s WHERE cliente_id="
             "(SELECT MAX(id) FROM clientes WHERE nome=%s)", (saldo, nome))
