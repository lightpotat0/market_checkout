
from dataclasses import dataclass, field
from decimal import Decimal


@dataclass
class ItemVenda:
    produto_id: int
    nome: str
    preco: Decimal
    quantidade: Decimal

    @property
    def subtotal(self) -> Decimal:
        return self.preco * self.quantidade


@dataclass
class Venda:
    cliente_id: int | None
    forma_pagamento: str
    itens: list[ItemVenda] = field(default_factory=list)

    @property
    def total(self) -> Decimal:
        return sum(
            (i.subtotal for i in self.itens),
            Decimal("0")
        )
