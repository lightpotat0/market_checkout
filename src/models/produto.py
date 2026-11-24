from dataclasses import dataclass
from decimal import Decimal


@dataclass
class Produto:
    id: int | None
    nome: str
    preco: Decimal
    estoque: int = 0
    estoque_minimo: int = 0

    @property
    def estoque_baixo(self) -> bool:
        return self.estoque <= self.estoque_minimo

    @property
    def situacao(self) -> str:
        if self.estoque == 0:
            return "ZERADO"
        return "BAIXO" if self.estoque_baixo else "OK"
