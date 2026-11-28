from decimal import Decimal


def moeda(valor):
    v = Decimal(valor or 0)
    s = f"{v:,.2f}"
    return "R$ " + s.replace(",", "X").replace(".", ",").replace("X", ".")


def data_br(d):
    return d.strftime("%d/%m/%Y %H:%M") if hasattr(d, "strftime") else str(d)
