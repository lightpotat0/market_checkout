"""Guarda as fotos dos produtos na pasta fotos/ (ao lado do main.py).

No banco fica só o nome do arquivo. Toda foto é reduzida (máx. 600 px) e
salva como JPEG, então aceita PNG, JPG, GIF, BMP, WEBP etc. Requer Pillow.
"""
import os
import re
import time

from src.repositories import conexao

PASTA_FOTOS = os.path.join(conexao.PASTA_RAIZ, "fotos")
TAMANHO_MAX = 600


def caminho(nome: str | None) -> str | None:
    """Caminho completo da foto, ou None se não existir."""
    if not nome:
        return None
    completo = os.path.join(PASTA_FOTOS, os.path.basename(nome))
    return completo if os.path.isfile(completo) else None


def salvar(origem: str, prefixo: str = "produto") -> str:
    """Copia a imagem para fotos/, reduzida, e devolve o nome do arquivo."""
    try:
        from PIL import Image, ImageOps
    except ImportError:
        raise RuntimeError("Para usar fotos instale o Pillow:  pip install Pillow")
    os.makedirs(PASTA_FOTOS, exist_ok=True)
    prefixo = re.sub(r"\W", "", prefixo) or "produto"
    nome = f"{prefixo}_{int(time.time() * 1000)}.jpg"
    try:
        with Image.open(origem) as img:
            img = ImageOps.exif_transpose(img)
            if img.mode in ("RGBA", "LA", "P"):
                img = img.convert("RGBA")
                fundo = Image.new("RGB", img.size, "white")   # transparência vira branco
                fundo.paste(img, mask=img.split()[-1])
                img = fundo
            else:
                img = img.convert("RGB")
            img.thumbnail((TAMANHO_MAX, TAMANHO_MAX))
            img.save(os.path.join(PASTA_FOTOS, nome), "JPEG", quality=88)
    except OSError:
        raise ValueError("Não foi possível abrir essa imagem. Escolha um arquivo "
                         "de imagem (PNG, JPG, GIF, BMP ou WEBP).")
    return nome


def remover(nome: str | None):
    """Apaga o arquivo da foto (se existir)."""
    c = caminho(nome)
    if c:
        try:
            os.remove(c)
        except OSError:
            pass
