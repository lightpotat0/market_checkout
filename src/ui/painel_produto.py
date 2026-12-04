
"""Painel lateral com foto e detalhes do produto selecionado."""
from tkinter import ttk

from src.models.produto import Produto
from src.services.formatacao import moeda
from src.ui import imagens
from src.ui.tema import COR, fonte

TAM_FOTO = (280, 220)

SITUACAO = {
    "OK": "Em estoque",
    "BAIXO": "Estoque baixo",
    "ZERADO": "Zerado"
}


class PainelProduto(ttk.Frame):
    LARGURA = 330

    def __init__(self, pai, ao_editar, ao_trocar_foto, ao_excluir):
        super().__init__(
            pai,
            style="Cartao.TFrame",
            padding=18,
            width=self.LARGURA
        )

        self.pack_propagate(False)
        self._img = None

        self.vazio = ttk.Label(
            self,
            justify="center",
            style="CartaoSuave.TLabel",
            text="Clique em um produto da lista\n"
                 "para ver a foto e os detalhes."
        )
        self.vazio.pack(expand=True)

        self.conteudo = ttk.Frame(
            self,
            style="Cartao.TFrame"
        )

        self.lb_foto = ttk.Label(
            self.conteudo,
            style="Cartao.TLabel",
            anchor="center"
        )
        self.lb_foto.pack(pady=(0, 12))

        self.lb_nome = ttk.Label(
            self.conteudo,
            style="Cartao.TLabel",
            font=fonte(14, True),
            wraplength=self.LARGURA - 40,
            justify="left"
        )
        self.lb_nome.pack(anchor="w")

        self.lb_marca = ttk.Label(
            self.conteudo,
            style="CartaoSuave.TLabel"
        )
        self.lb_marca.pack(anchor="w", pady=(0, 10))

        ttk.Separator(
            self.conteudo
        ).pack(fill="x", pady=(0, 10))

        grade = ttk.Frame(
            self.conteudo,
            style="Cartao.TFrame"
        )
        grade.pack(fill="x")
        grade.columnconfigure(1, weight=1)

        self.valores = {}

        campos = [
            ("codigo", "Código de barras"),
            ("unidade", "Unidade de medida"),
            ("preco", "Preço de venda"),
            ("custo", "Custo de aquisição"),
            ("lucro", "Lucro por unidade"),
            ("margem", "Margem sobre venda"),
            ("estoque", "Estoque"),
            ("minimo", "Estoque mínimo"),
            ("situacao", "Situação"),
            ("total", "Valor em estoque"),
            ("total_custo", "Custo em estoque")
        ]

        for i, (chave, rotulo) in enumerate(campos):
            ttk.Label(
                grade,
                text=rotulo,
                style="CartaoSuave.TLabel"
            ).grid(
                row=i,
                column=0,
                sticky="w",
                pady=3
            )

            lb = ttk.Label(
                grade,
                style="Cartao.TLabel",
                font=fonte(10, True)
            )
            lb.grid(
                row=i,
                column=1,
                sticky="e",
                pady=3
            )

            self.valores[chave] = lb

        botoes = ttk.Frame(
            self.conteudo,
            style="Cartao.TFrame"
        )
        botoes.pack(
            side="bottom",
            fill="x",
            pady=(14, 0)
        )

        ttk.Button(
            botoes,
            text="Editar produto",
            style="Primario.TButton",
            command=ao_editar
        ).pack(fill="x", pady=3)

        ttk.Button(
            botoes,
            text="Alterar foto",
            command=ao_trocar_foto
        ).pack(fill="x", pady=3)

        ttk.Button(
            botoes,
            text="Excluir",
            style="Perigo.TButton",
            command=ao_excluir
        ).pack(fill="x", pady=3)

    def mostrar(self, p: Produto | None):
        if p is None:
            self.conteudo.pack_forget()
            self.vazio.pack(expand=True)
            return

        self.vazio.pack_forget()
        self.conteudo.pack(fill="both", expand=True)

        self._img = imagens.foto_produto(
            p.foto,
            TAM_FOTO
        )

        if self._img is not None:
            self.lb_foto.config(
                image=self._img,
                text=""
            )
        else:
            self.lb_foto.config(
                image="",
                text="Fotos indisponíveis\n"
                     "(instale o Pillow: pip install Pillow)",
                justify="center",
                foreground=COR["suave"]
            )

        self.lb_nome.config(text=p.nome)
        self.lb_marca.config(
            text=p.marca or "Marca não informada"
        )

        v = self.valores

        lucro = p.preco - p.custo
        margem = (
            lucro / p.preco * 100
            if p.preco > 0
            else 0
        )

        v["codigo"].config(text=p.codigo_barras or "—")
        v["unidade"].config(text=p.unidade_medida)
        v["preco"].config(text=moeda(p.preco))
        v["custo"].config(text=moeda(p.custo))
        v["lucro"].config(
            text=moeda(lucro),
            foreground=COR["primaria"] if lucro >= 0 else COR["perigo"]
        )
        v["margem"].config(text=f"{margem:.2f}%")
        v["estoque"].config(
            text=f"{p.estoque} {p.unidade_medida}"
        )
        v["minimo"].config(
            text=f"{p.estoque_minimo} {p.unidade_medida}"
        )

        v["situacao"].config(
            text=SITUACAO[p.situacao],
            foreground=(
                COR["primaria"]
                if p.situacao == "OK"
                else COR["perigo"]
            )
        )

        v["total"].config(
            text=moeda(p.valor_em_estoque)
        )
        v["total_custo"].config(
            text=moeda(p.custo_em_estoque)
        )
