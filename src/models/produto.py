from dataclasses import dataclass
from decimal import Decimal


@dataclass
class Produto:
    id: int | None
    nome: str
    preco: Decimal
    estoque: int = 0
    estoque_minimo: int = 0
    codigo_barras: str | None = None
    marca: str | None = None
    foto: str | None = None      # nome do arquivo dentro da pasta fotos/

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
