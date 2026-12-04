
from datetime import date
from decimal import Decimal, InvalidOperation

from src.repositories import compra_repository


def registrar(
    distribuidora_id,
    numero_nota,
    itens,
    observacoes=None
):
    """Valida e registra uma compra de produtos."""

    try:
        distribuidora_id = int(distribuidora_id)
    except (TypeError, ValueError):
        raise ValueError("Distribuidora inválida.")

    if distribuidora_id <= 0:
        raise ValueError("Selecione uma distribuidora válida.")

    numero_nota = (numero_nota or "").strip()

    if not numero_nota:
        raise ValueError("Informe o número da nota fiscal.")

    if not itens:
        raise ValueError("Adicione pelo menos um produto à compra.")

    itens_validos = []

    for item in itens:
        try:
            produto_id = int(item["produto_id"])
            quantidade = Decimal(str(item["quantidade"]))
            custo = Decimal(str(item["custo_unitario"]))
        except (KeyError, TypeError, ValueError, InvalidOperation):
            raise ValueError("Existem dados inválidos em um dos produtos.")

        if produto_id <= 0:
            raise ValueError("Produto inválido.")

        if not quantidade.is_finite() or quantidade <= 0:
            raise ValueError("A quantidade deve ser maior que zero.")

        if not custo.is_finite() or custo < 0:
            raise ValueError("O custo unitário não pode ser negativo.")

        validade = item.get("validade")

        if validade in ("", None):
            validade = None
        elif isinstance(validade, str):
            try:
                validade = date.fromisoformat(validade)
            except ValueError:
                raise ValueError(
                    f"Data de validade inválida para o produto {produto_id}."
                )

        if validade is not None and not isinstance(validade, date):
            raise ValueError("A validade deve ser uma data válida.")

        codigo_lote = (item.get("codigo_lote") or "").strip() or None

        if codigo_lote and len(codigo_lote) > 80:
            raise ValueError("O código do lote deve ter no máximo 80 caracteres.")

        itens_validos.append({
            "produto_id": produto_id,
            "quantidade": quantidade,
            "custo_unitario": custo,
            "validade": validade,
            "codigo_lote": codigo_lote
        })

    return compra_repository.registrar(
        distribuidora_id=distribuidora_id,
        numero_nota=numero_nota,
        itens=itens_validos,
        observacoes=observacoes
    )


def listar(limite=100):
    """Lista as compras registradas."""

    if not isinstance(limite, int) or limite <= 0:
        raise ValueError("O limite deve ser um número inteiro positivo.")

    return compra_repository.listar(limite)


def buscar_por_id(compra_id):
    """Busca os detalhes de uma compra."""

    if not isinstance(compra_id, int) or compra_id <= 0:
        raise ValueError("Identificador de compra inválido.")

    return compra_repository.buscar_por_id(compra_id)


def lotes_por_produto(produto_id):
    """Consulta os lotes disponíveis de um produto."""

    if not isinstance(produto_id, int) or produto_id <= 0:
        raise ValueError("Identificador de produto inválido.")

    return compra_repository.lotes_por_produto(produto_id)
