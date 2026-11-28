from src.models.produto import Produto
from src.repositories.conexao import consultar, executar


def listar(busca="", so_baixo=False) -> list[Produto]:
    """Busca pelo nome, marca ou código de barras."""
    sql = ("SELECT * FROM produtos "
           "WHERE (nome LIKE %s OR marca LIKE %s OR codigo_barras LIKE %s)")
    if so_baixo:
        sql += " AND estoque <= estoque_minimo"
    padrao = f"%{busca}%"
    linhas = consultar(sql + " ORDER BY nome", (padrao, padrao, padrao))
    return [Produto(**r) for r in linhas]


def buscar_por_codigo(codigo) -> Produto | None:
    """Procura pelo código de barras exato (usado pelo leitor)."""
    linhas = consultar("SELECT * FROM produtos WHERE codigo_barras = %s", (codigo,))
    return Produto(**linhas[0]) if linhas else None


def salvar(p: Produto):
    codigo = (p.codigo_barras or "").strip() or None   # vazio vira NULL
    marca = (p.marca or "").strip() or None
    if p.id is None:
        executar("INSERT INTO produtos (codigo_barras, nome, marca, foto, preco, "
                 "estoque, estoque_minimo) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                 (codigo, p.nome, marca, p.foto, p.preco, p.estoque,
                  p.estoque_minimo))
    else:
        executar("UPDATE produtos SET codigo_barras=%s, nome=%s, marca=%s, foto=%s, "
                 "preco=%s, estoque=%s, estoque_minimo=%s WHERE id=%s",
                 (codigo, p.nome, marca, p.foto, p.preco, p.estoque,
                  p.estoque_minimo, p.id))


def atualizar_foto(produto_id, foto):
    executar("UPDATE produtos SET foto=%s WHERE id=%s", (foto, produto_id))


def excluir(produto_id):
    executar("DELETE FROM produtos WHERE id=%s", (produto_id,))
