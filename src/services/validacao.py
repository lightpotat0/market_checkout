from decimal import Decimal, InvalidOperation


def ler_decimal(txt, campo):
    """Aceita 5,50 / 5.50 / 1.234,56. Não aceita negativo."""
    t = txt.strip()
    if "," in t:
        t = t.replace(".", "").replace(",", ".")
    try:
        v = Decimal(t)
    except InvalidOperation:
        raise ValueError(f"Valor inválido em \"{campo}\".")
    if not v.is_finite():
        raise ValueError(f"Valor inválido em \"{campo}\".")
    if v < 0:
        raise ValueError(f"\"{campo}\" não pode ser negativo.")
    return v


def ler_inteiro(txt, campo):
    try:
        v = int(txt.strip())
    except ValueError:
        raise ValueError(f"\"{campo}\" deve ser um número inteiro.")
    if v < 0:
        raise ValueError(f"\"{campo}\" não pode ser negativo.")
    return v
