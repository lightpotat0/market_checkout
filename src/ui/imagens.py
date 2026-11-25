"""Imagens para o Tkinter. Usa o Pillow; sem ele as funções devolvem None."""
import os

from src.services import foto_service
from src.ui.tema import COR

_cache = {}   # guarda as imagens (o Tkinter apaga a imagem se ninguém a referenciar)


def _pil():
    try:
        from PIL import Image, ImageDraw, ImageFont, ImageTk
        return Image, ImageDraw, ImageFont, ImageTk
    except ImportError:
        return None


def disponivel() -> bool:
    return _pil() is not None


def placeholder(tamanho, texto="Sem foto"):
    """Quadro cinza com o texto, para produto sem foto."""
    pil = _pil()
    if not pil:
        return None
    Image, ImageDraw, ImageFont, ImageTk = pil
    chave = ("ph", tamanho, texto)
    if chave not in _cache:
        img = Image.new("RGB", tamanho, COR["superficie"])
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((0, 0, tamanho[0] - 1, tamanho[1] - 1), radius=16,
                            fill="#EEF3EF", outline=COR["borda"])
        try:
            fonte = ImageFont.load_default(size=18)
        except TypeError:           # Pillow antigo: só a fonte pequena
            fonte = ImageFont.load_default()
        caixa = d.textbbox((0, 0), texto, font=fonte)
        d.text(((tamanho[0] - (caixa[2] - caixa[0])) / 2,
                (tamanho[1] - (caixa[3] - caixa[1])) / 2),
               texto, fill=COR["suave"], font=fonte)
        _cache[chave] = ImageTk.PhotoImage(img)
    return _cache[chave]


def arquivo(caminho, tamanho):
    """Imagem de um arquivo, ajustada para caber em `tamanho` (largura, altura)."""
    pil = _pil()
    if not pil:
        return None
    Image, _, _, ImageTk = pil
    try:
        chave = (caminho, tamanho, os.path.getmtime(caminho))
    except OSError:
        return placeholder(tamanho)
    if chave not in _cache:
        try:
            with Image.open(caminho) as img:
                img = img.convert("RGB")
                img.thumbnail(tamanho)
                fundo = Image.new("RGB", tamanho, COR["superficie"])
                fundo.paste(img, ((tamanho[0] - img.width) // 2,
                                  (tamanho[1] - img.height) // 2))
        except OSError:
            return placeholder(tamanho)
        _cache[chave] = ImageTk.PhotoImage(fundo)
    return _cache[chave]


def foto_produto(nome_arquivo, tamanho):
    """Foto do produto (pelo nome salvo no banco) ou o quadro 'Sem foto'."""
    caminho = foto_service.caminho(nome_arquivo)
    return arquivo(caminho, tamanho) if caminho else placeholder(tamanho)
