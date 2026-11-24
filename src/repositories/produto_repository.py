from src.models.produto import Produto
from src.repositories.conexao import consultar, executar


def listar(busca="", so_baixo=False) -> list[Produto]:
    sql = "SELECT * FROM produtos WHERE nome LIKE %s"
    if so_baixo:
        sql += " AND estoque <= estoque_minimo"
    return [Produto(**r) for r in consultar(sql + " ORDER BY nome", (f"%{busca}%",))]


def salvar(p: Produto):
    if p.id is None:
        executar("INSERT INTO produtos (nome, preco, estoque, estoque_minimo) "
                 "VALUES (%s, %s, %s, %s)",
                 (p.nome, p.preco, p.estoque, p.estoque_minimo))
    else:
        executar("UPDATE produtos SET nome=%s, preco=%s, estoque=%s, "
                 "estoque_minimo=%s WHERE id=%s",
                 (p.nome, p.preco, p.estoque, p.estoque_minimo, p.id))


def excluir(produto_id):
    executar("DELETE FROM produtos WHERE id=%s", (produto_id,))
