
from src.models.produto import Produto
from src.repositories.conexao import consultar, executar


def listar(busca="", so_baixo=False) -> list[Produto]:
    """Busca pelo nome, marca ou código de barras."""
    sql = (
        "SELECT * FROM produtos "
        "WHERE (nome LIKE %s OR marca LIKE %s OR codigo_barras LIKE %s)"
    )

    if so_baixo:
        sql += " AND estoque <= estoque_minimo"

    padrao = f"%{busca}%"

    linhas = consultar(
        sql + " ORDER BY nome",
        (padrao, padrao, padrao)
    )

    return [Produto(**r) for r in linhas]


def buscar_por_codigo(codigo) -> Produto | None:
    """Procura pelo código de barras exato."""
    linhas = consultar(
        "SELECT * FROM produtos WHERE codigo_barras = %s",
        (codigo,)
    )

    return Produto(**linhas[0]) if linhas else None


def buscar_por_id(produto_id) -> Produto | None:
    """Busca um produto pelo identificador."""
    linhas = consultar(
        "SELECT * FROM produtos WHERE id = %s",
        (produto_id,)
    )

    return Produto(**linhas[0]) if linhas else None


def preco_vigente(produto_id):
    """Retorna o menor preço promocional vigente ou o preço normal."""
    linhas = consultar("""
        SELECT
            p.preco,
            (
                SELECT MIN(pr.preco_promocional)
                FROM promocoes pr
                WHERE pr.produto_id = p.id
                  AND pr.ativo = TRUE
                  AND NOW() BETWEEN pr.data_inicio AND pr.data_fim
            ) AS preco_promocional
        FROM produtos p
        WHERE p.id = %s
    """, (produto_id,))

    if not linhas:
        return None

    promocional = linhas[0]["preco_promocional"]

    return promocional if promocional is not None else linhas[0]["preco"]


def salvar(p: Produto):
    codigo = (p.codigo_barras or "").strip() or None
    marca = (p.marca or "").strip() or None

    if p.id is None:
        executar(
            "INSERT INTO produtos "
            "(codigo_barras, nome, marca, foto, preco, estoque, "
            "estoque_minimo, unidade_medida, custo) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (
                codigo, p.nome, marca, p.foto, p.preco,
                p.estoque, p.estoque_minimo,
                p.unidade_medida, p.custo
            )
        )
    else:
        executar(
            "UPDATE produtos SET "
            "codigo_barras=%s, nome=%s, marca=%s, foto=%s, "
            "preco=%s, estoque=%s, estoque_minimo=%s, "
            "unidade_medida=%s, custo=%s WHERE id=%s",
            (
                codigo, p.nome, marca, p.foto, p.preco,
                p.estoque, p.estoque_minimo,
                p.unidade_medida, p.custo, p.id
            )
        )


def atualizar_foto(produto_id, foto):
    executar(
        "UPDATE produtos SET foto=%s WHERE id=%s",
        (foto, produto_id)
    )


def excluir(produto_id):
    executar(
        "DELETE FROM produtos WHERE id=%s",
        (produto_id,)
    )
