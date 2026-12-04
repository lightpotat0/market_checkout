
from src.repositories.conexao import consultar, executar


def listar(busca="", apenas_ativas=True):
    """Lista distribuidoras, permitindo pesquisar por nome ou CNPJ."""

    sql = """
        SELECT
            id,
            nome,
            cnpj,
            telefone,
            email,
            endereco,
            observacoes,
            ativo
        FROM distribuidoras
        WHERE (
            nome LIKE %s
            OR cnpj LIKE %s
        )
    """

    parametros = [f"%{busca}%", f"%{busca}%"]

    if apenas_ativas:
        sql += " AND ativo = TRUE"

    sql += " ORDER BY nome"

    return consultar(sql, tuple(parametros))


def buscar_por_id(distribuidora_id):
    """Busca uma distribuidora pelo identificador."""

    linhas = consultar(
        """
        SELECT *
        FROM distribuidoras
        WHERE id = %s
        """,
        (distribuidora_id,)
    )

    return linhas[0] if linhas else None


def salvar(
    nome,
    cnpj=None,
    telefone=None,
    email=None,
    endereco=None,
    observacoes=None,
    distribuidora_id=None
):
    """Cadastra uma nova distribuidora ou atualiza uma existente."""

    nome = nome.strip()

    if not nome:
        raise ValueError("Informe o nome da distribuidora.")

    cnpj = (cnpj or "").strip() or None
    telefone = (telefone or "").strip() or None
    email = (email or "").strip() or None
    endereco = (endereco or "").strip() or None
    observacoes = (observacoes or "").strip() or None

    if distribuidora_id is None:
        executar(
            """
            INSERT INTO distribuidoras (
                nome,
                cnpj,
                telefone,
                email,
                endereco,
                observacoes
            )
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (
                nome,
                cnpj,
                telefone,
                email,
                endereco,
                observacoes
            )
        )
    else:
        executar(
            """
            UPDATE distribuidoras
            SET
                nome = %s,
                cnpj = %s,
                telefone = %s,
                email = %s,
                endereco = %s,
                observacoes = %s
            WHERE id = %s
            """,
            (
                nome,
                cnpj,
                telefone,
                email,
                endereco,
                observacoes,
                distribuidora_id
            )
        )


def excluir(distribuidora_id):
    """Desativa uma distribuidora sem apagar seu histórico."""

    executar(
        """
        UPDATE distribuidoras
        SET ativo = FALSE
        WHERE id = %s
        """,
        (distribuidora_id,)
    )


def reativar(distribuidora_id):
    """Reativa uma distribuidora desativada."""

    executar(
        """
        UPDATE distribuidoras
        SET ativo = TRUE
        WHERE id = %s
        """,
        (distribuidora_id,)
    )
