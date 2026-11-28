import unittest
from decimal import Decimal
from unittest import mock

from src.models.produto import Produto
from src.services import venda_service
from src.services.venda_service import Carrinho


def arroz(estoque=10):
    return Produto(1, "Arroz 1kg", Decimal("5.50"), estoque, 3)


class TestCarrinho(unittest.TestCase):
    def test_soma_total_e_junta_mesmo_produto(self):
        c = Carrinho()
        c.adicionar(arroz(), 2)
        c.adicionar(arroz(), 1)
        self.assertEqual(len(c.itens), 1)
        self.assertEqual(c.itens[0].quantidade, 3)
        self.assertEqual(c.total, Decimal("16.50"))

    def test_recusa_acima_do_estoque(self):
        c = Carrinho()
        c.adicionar(arroz(5), 4)
        with self.assertRaises(ValueError):
            c.adicionar(arroz(5), 2)   # 4 + 2 > 5

    def test_recusa_quantidade_zero(self):
        with self.assertRaises(ValueError):
            Carrinho().adicionar(arroz(), 0)

    def test_remover_e_limpar(self):
        c = Carrinho()
        c.adicionar(arroz(), 1)
        c.remover(0)
        self.assertEqual(c.total, Decimal("0"))


class TestFinalizar(unittest.TestCase):
    def setUp(self):
        self.c = Carrinho()
        self.c.adicionar(arroz(), 2)

    def test_carrinho_vazio(self):
        with self.assertRaises(ValueError):
            venda_service.finalizar(Carrinho(), None, "avista")

    def test_fiado_sem_cliente(self):
        with self.assertRaises(ValueError):
            venda_service.finalizar(self.c, None, "fiado")

    def test_forma_invalida(self):
        with self.assertRaises(ValueError):
            venda_service.finalizar(self.c, None, "cartao")

    def test_venda_valida_chama_repositorio(self):
        with mock.patch.object(venda_service.venda_repository, "registrar",
                               return_value=7) as reg:
            self.assertEqual(venda_service.finalizar(self.c, 3, "fiado"), 7)
        venda = reg.call_args[0][0]
        self.assertEqual(venda.cliente_id, 3)
        self.assertEqual(venda.total, Decimal("11.00"))


if __name__ == "__main__":
    unittest.main()
