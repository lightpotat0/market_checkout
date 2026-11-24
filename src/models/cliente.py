from dataclasses import dataclass
from decimal import Decimal


@dataclass
class Cliente:
    id: int | None
    nome: str
    telefone: str | None = ""
    limite_fiado: Decimal = Decimal("0")
    saldo_devedor: Decimal = Decimal("0")

    @property
    def disponivel(self) -> Decimal:
        """Quanto ainda pode comprar no fiado."""
        return self.limite_fiado - self.saldo_devedor
