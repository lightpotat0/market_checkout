"""Identifica um produto pelo código de barras na internet.

Usa o Open Food Facts (base aberta e gratuita, sem cadastro nem chave).
Cobre bem alimentos e bebidas; produtos que não estiverem lá precisam ser
preenchidos à mão (e depois ficam guardados no banco do mercado).
Só a biblioteca padrão do Python é usada.
"""
import json
import os
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass

URL = ("https://world.openfoodfacts.org/api/v2/product/{codigo}.json"
       "?fields=product_name,product_name_pt,brands,quantity,"
       "image_front_url,image_url")
USER_AGENT = "MercadoEstoqueFiado/1.0 (projeto de estagio)"
TIMEOUT = 8                      # segundos
LIMITE_IMAGEM = 5 * 1024 * 1024  # 5 MB


class ErroConsulta(Exception):
    """Falha ao consultar a internet (mensagem pronta para o usuário)."""


@dataclass
class ProdutoOnline:
    nome: str
    marca: str
    imagem_url: str | None


def interpretar(dados: dict) -> ProdutoOnline | None:
    """Converte a resposta do Open Food Facts; None se o produto não existe."""
    if not isinstance(dados, dict) or dados.get("status") != 1:
        return None
    p = dados.get("product") or {}
    nome = (p.get("product_name_pt") or p.get("product_name") or "").strip()
    if not nome:
        return None
    quantidade = (p.get("quantity") or "").strip()
    if quantidade and quantidade.lower() not in nome.lower():
        nome = f"{nome} {quantidade}"
    marca = (p.get("brands") or "").split(",")[0].strip()
    imagem = p.get("image_front_url") or p.get("image_url") or None
    return ProdutoOnline(nome[:100], marca[:100], imagem)


def buscar(codigo: str) -> ProdutoOnline | None:
    """Consulta o código. Devolve None se não encontrado; ErroConsulta se falhar."""
    url = URL.format(codigo=urllib.parse.quote(codigo, safe=""))
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            dados = json.load(resp)
    except urllib.error.HTTPError as e:
        if e.code == 404:        # o serviço responde 404 quando não conhece o código
            return None
        raise ErroConsulta(f"O serviço de consulta respondeu com erro ({e.code}).") from e
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        raise ErroConsulta("Não foi possível consultar a internet. Verifique a "
                           "conexão ou preencha os dados manualmente.") from e
    except ValueError as e:      # JSON inválido
        raise ErroConsulta("Resposta inesperada do serviço de consulta.") from e
    return interpretar(dados)


def baixar_imagem(url: str) -> str:
    """Baixa a foto para um arquivo temporário e devolve o caminho."""
    if urllib.parse.urlparse(url).scheme not in ("http", "https"):
        raise ErroConsulta("Endereço de imagem inválido.")
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            conteudo = resp.read(LIMITE_IMAGEM + 1)
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        raise ErroConsulta("Não foi possível baixar a foto do produto.") from e
    if len(conteudo) > LIMITE_IMAGEM:
        raise ErroConsulta("A foto do produto é grande demais.")
    fd, caminho = tempfile.mkstemp(suffix=".img")
    with os.fdopen(fd, "wb") as f:
        f.write(conteudo)
    return caminho
