
from dataclasses import dataclass
from decimal import Decimal


@dataclass
class Produto:
    id: int | None
    nome: str
    preco: Decimal
    estoque: Decimal = Decimal("0")
    estoque_minimo: Decimal = Decimal("0")
    codigo_barras: str | None = None
    marca: str | None = None
    foto: str | None = None
    unidade_medida: str = "UN"
    custo: Decimal = Decimal("0")

    @property
    def estoque_baixo(self) -> bool:
        return self.estoque <= self.estoque_minimo

    @property
    def situacao(self) -> str:
        if self.estoque == 0:
            return "ZERADO"
        return "BAIXO" if self.estoque_baixo else "OK"

    @property
    def valor_em_estoque(self) -> Decimal:
        return self.preco * self.estoque

    @property
    def custo_em_estoque(self) -> Decimal:
        return self.custo * self.estoque
