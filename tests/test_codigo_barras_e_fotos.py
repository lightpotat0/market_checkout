import io
import json
import os
import shutil
import tempfile
import unittest
import urllib.error
from decimal import Decimal
from unittest import mock

from src.models.produto import Produto
from src.repositories import conexao, produto_repository
from src.services import catalogo_service, foto_service
from src.services.validacao import ler_codigo_barras

try:
    from PIL import Image
except ImportError:      # Pillow não instalado: os testes de foto são pulados
    Image = None


class TestCodigoBarras(unittest.TestCase):
    def test_aceita_numeros(self):
        self.assertEqual(ler_codigo_barras(" 7891000100103 "), "7891000100103")
        self.assertEqual(ler_codigo_barras(""), "")

    def test_recusa_invalidos(self):
        for ruim in ("123", "abc1234567", "7891000 100103", "78910001001031234567", "１２３４５６７"):
            with self.assertRaises(ValueError, msg=ruim):
                ler_codigo_barras(ruim)


class TestCatalogoOnline(unittest.TestCase):
    ACHADO = {"status": 1, "product": {
        "product_name": "Chocolate com avelã", "brands": "Marca A, Marca B",
        "quantity": "400 g", "image_front_url": "https://exemplo.com/f.jpg"}}

    def test_interpreta_produto(self):
        p = catalogo_service.interpretar(self.ACHADO)
        self.assertEqual(p.nome, "Chocolate com avelã 400 g")
        self.assertEqual(p.marca, "Marca A")
        self.assertEqual(p.imagem_url, "https://exemplo.com/f.jpg")

    def test_nao_repete_quantidade_e_prefere_portugues(self):
        p = catalogo_service.interpretar({"status": 1, "product": {
            "product_name": "Rice", "product_name_pt": "Arroz 1 kg",
            "quantity": "1 kg"}})
        self.assertEqual(p.nome, "Arroz 1 kg")
        self.assertIsNone(p.imagem_url)

    def test_nao_encontrado(self):
        self.assertIsNone(catalogo_service.interpretar({"status": 0}))
        self.assertIsNone(catalogo_service.interpretar({"status": 1, "product": {}}))
        self.assertIsNone(catalogo_service.interpretar(None))

    def test_buscar_com_resposta_simulada(self):
        with mock.patch.object(catalogo_service.urllib.request, "urlopen") as uo:
            uo.return_value.__enter__.return_value = io.BytesIO(
                json.dumps(self.ACHADO).encode())
            p = catalogo_service.buscar("7891000100103")
        self.assertEqual(p.marca, "Marca A")
        pedido = uo.call_args[0][0]
        self.assertIn("7891000100103", pedido.full_url)
        self.assertIn("MercadoEstoqueFiado", pedido.get_header("User-agent"))

    def test_buscar_404_e_sem_internet(self):
        erro404 = urllib.error.HTTPError("u", 404, "nf", {}, None)
        with mock.patch.object(catalogo_service.urllib.request, "urlopen",
                               side_effect=erro404):
            self.assertIsNone(catalogo_service.buscar("7891000100103"))
        with mock.patch.object(catalogo_service.urllib.request, "urlopen",
                               side_effect=urllib.error.URLError("sem rede")):
            with self.assertRaises(catalogo_service.ErroConsulta):
                catalogo_service.buscar("7891000100103")

    def test_baixar_imagem_recusa_endereco_estranho(self):
        with self.assertRaises(catalogo_service.ErroConsulta):
            catalogo_service.baixar_imagem("file:///etc/passwd")


@unittest.skipIf(Image is None, "Pillow não instalado")
class TestFotos(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.mkdtemp()
        self.fotos = os.path.join(self.pasta, "fotos")
        self._p = mock.patch.object(foto_service, "PASTA_FOTOS", self.fotos)
        self._p.start()

    def tearDown(self):
        self._p.stop()
        shutil.rmtree(self.pasta, ignore_errors=True)

    def _imagem(self, nome, modo="RGBA", tam=(1200, 600)):
        caminho = os.path.join(self.pasta, nome)
        Image.new(modo, tam, (200, 30, 30, 0) if modo == "RGBA" else "red").save(caminho)
        return caminho

    def test_salva_reduzida_como_jpeg(self):
        nome = foto_service.salvar(self._imagem("a.png"), "7891000100103")
        self.assertTrue(nome.startswith("7891000100103_") and nome.endswith(".jpg"))
        caminho = foto_service.caminho(nome)
        self.assertTrue(os.path.isfile(caminho))
        with Image.open(caminho) as img:
            self.assertEqual(img.format, "JPEG")
            self.assertLessEqual(max(img.size), foto_service.TAMANHO_MAX)

    def test_prefixo_com_caracteres_estranhos(self):
        nome = foto_service.salvar(self._imagem("b.png"), "../Arroz do Zé/1kg")
        self.assertNotIn("/", nome)
        self.assertNotIn("..", nome)

    def test_remover_e_caminho_inexistente(self):
        nome = foto_service.salvar(self._imagem("c.png", "RGB"), "x")
        foto_service.remover(nome)
        self.assertIsNone(foto_service.caminho(nome))
        self.assertIsNone(foto_service.caminho(None))
        foto_service.remover(None)           # não pode dar erro

    def test_arquivo_que_nao_e_imagem(self):
        falso = os.path.join(self.pasta, "texto.png")
        with open(falso, "w") as f:
            f.write("isto não é uma imagem")
        with self.assertRaises(ValueError):
            foto_service.salvar(falso, "x")

    def test_caminho_nao_sai_da_pasta(self):
        self.assertIsNone(foto_service.caminho("../../etc/passwd"))


class TestBancoProdutos(unittest.TestCase):
    def test_codigo_vazio_vira_null(self):
        p = Produto(None, "Arroz", Decimal("5.5"), 10, 2, codigo_barras="  ", marca="")
        with mock.patch.object(produto_repository, "executar") as ex:
            produto_repository.salvar(p)
        parametros = ex.call_args[0][1]
        self.assertIsNone(parametros[0])     # codigo_barras
        self.assertIsNone(parametros[2])     # marca

    def test_buscar_por_codigo(self):
        linha = {"id": 1, "codigo_barras": "789", "nome": "Arroz", "marca": None,
                 "foto": None, "preco": Decimal("5.5"), "estoque": 3,
                 "estoque_minimo": 1}
        with mock.patch.object(produto_repository, "consultar", return_value=[linha]):
            self.assertEqual(produto_repository.buscar_por_codigo("789").nome, "Arroz")
        with mock.patch.object(produto_repository, "consultar", return_value=[]):
            self.assertIsNone(produto_repository.buscar_por_codigo("000000"))

    def test_migracao_so_acrescenta_o_que_falta(self):
        with mock.patch.object(conexao, "configuracao", return_value={"database": "mercado"}), \
             mock.patch.object(conexao, "consultar",
                               return_value=[{"coluna": "id"}, {"coluna": "marca"}]), \
             mock.patch.object(conexao, "executar") as ex:
            conexao.migrar()
        sqls = " ".join(c[0][0] for c in ex.call_args_list)
        self.assertIn("codigo_barras", sqls)
        self.assertIn("foto", sqls)
        self.assertNotIn("ADD COLUMN marca", sqls)

    def test_migracao_banco_ja_atualizado_nao_faz_nada(self):
        colunas = [{"coluna": c} for c in ("codigo_barras", "marca", "foto")]
        with mock.patch.object(conexao, "configuracao", return_value={"database": "mercado"}), \
             mock.patch.object(conexao, "consultar", return_value=colunas), \
             mock.patch.object(conexao, "executar") as ex:
            conexao.migrar()
        ex.assert_not_called()

    def test_valor_em_estoque(self):
        self.assertEqual(Produto(1, "x", Decimal("2.5"), 4).valor_em_estoque, Decimal("10.0"))


if __name__ == "__main__":
    unittest.main()
