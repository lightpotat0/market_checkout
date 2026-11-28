"""Regras da tela de venda: carrinho e finalização."""
from decimal import Decimal

from src.models.produto import Produto
from src.models.venda import ItemVenda, Venda
from src.repositories import venda_repository


class Carrinho:
    def __init__(self):
        self.itens: list[ItemVenda] = []

    @property
    def total(self) -> Decimal:
        return sum((i.subtotal for i in self.itens), Decimal("0"))

    def adicionar(self, produto: Produto, quantidade: int):
        if quantidade <= 0:
            raise ValueError("A quantidade deve ser maior que zero.")
        item = next((i for i in self.itens if i.produto_id == produto.id), None)
        ja_no_carrinho = item.quantidade if item else 0
        if ja_no_carrinho + quantidade > produto.estoque:
            raise ValueError(f'Estoque insuficiente para "{produto.nome}". '
                             f'Disponível: {produto.estoque}.')
        if item:
            item.quantidade += quantidade
        else:
            self.itens.append(ItemVenda(produto.id, produto.nome,
                                        produto.preco, quantidade))

    def remover(self, indice: int):
        del self.itens[indice]

    def limpar(self):
        self.itens.clear()


def finalizar(carrinho: Carrinho, cliente_id, forma: str) -> int:
    if not carrinho.itens:
        raise ValueError("Adicione ao menos um produto à venda.")
    if forma not in ("avista", "fiado"):
        raise ValueError("Forma de pagamento inválida.")
    if forma == "fiado" and cliente_id is None:
        raise ValueError("Escolha o cliente para vender no fiado.")
    venda = Venda(cliente_id, forma, list(carrinho.itens))
    return venda_repository.registrar(venda)
