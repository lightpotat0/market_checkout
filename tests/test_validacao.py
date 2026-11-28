import unittest
from datetime import datetime
from decimal import Decimal

from src.services.formatacao import data_br, moeda
from src.services.validacao import ler_decimal, ler_inteiro


class TestValidacao(unittest.TestCase):
    def test_decimal_formatos(self):
        self.assertEqual(ler_decimal("5,50", "x"), Decimal("5.50"))
        self.assertEqual(ler_decimal("1.234,56", "x"), Decimal("1234.56"))
        self.assertEqual(ler_decimal("5.5", "x"), Decimal("5.5"))

    def test_decimal_invalido(self):
        for ruim in ("abc", "", "-1", "NaN"):
            with self.assertRaises(ValueError):
                ler_decimal(ruim, "Preço")

    def test_inteiro(self):
        self.assertEqual(ler_inteiro(" 12 ", "q"), 12)
        for ruim in ("1,5", "x", "-3"):
            with self.assertRaises(ValueError):
                ler_inteiro(ruim, "Qtd")

    def test_formatacao(self):
        self.assertEqual(moeda(1234.5), "R$ 1.234,50")
        self.assertEqual(moeda(None), "R$ 0,00")
        self.assertEqual(data_br(datetime(2026, 11, 12, 8, 5)), "12/11/2026 08:05")


if __name__ == "__main__":
    unittest.main()
