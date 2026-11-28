import tkinter as tk
from tkinter import ttk

from src.repositories import produto_repository
from src.services.formatacao import moeda
from src.ui.componentes import Aba, criar_tree, inserir, limpar, seguro


class EstoqueAba(Aba):
    def __init__(self, mestre):
        super().__init__(mestre)
        self.v_busca = tk.StringVar()
        self.v_baixo = tk.BooleanVar(value=False)
        topo = ttk.Frame(self)
        topo.pack(fill="x", pady=(0, 10))
        ttk.Label(topo, text="Buscar:", style="Suave.TLabel").pack(side="left")
        e = ttk.Entry(topo, textvariable=self.v_busca, width=32)
        e.pack(side="left", padx=8)
        e.bind("<KeyRelease>", lambda ev: self.atualizar())
        ttk.Checkbutton(topo, text="Mostrar só estoque baixo", variable=self.v_baixo,
                        command=self.atualizar).pack(side="left", padx=14)
        quadro, self.tree = criar_tree(self, [
            ("nome", "Produto", 320, "w"), ("preco", "Preço", 100, "e"),
            ("estoque", "Estoque", 90, "center"), ("min", "Mínimo", 90, "center"),
            ("sit", "Situação", 110, "center")], altura=18)
        quadro.pack(fill="both", expand=True)
        self.lb = ttk.Label(self, text="", style="Suave.TLabel")
        self.lb.pack(anchor="w", pady=(8, 0))

    @seguro
    def atualizar(self):
        limpar(self.tree)
        produtos = produto_repository.listar(self.v_busca.get().strip(),
                                             self.v_baixo.get())
        baixos = 0
        for p in produtos:
            if p.situacao != "OK":
                baixos += 1
            inserir(self.tree, (p.nome, moeda(p.preco), p.estoque,
                                p.estoque_minimo, p.situacao),
                    alerta=p.situacao != "OK")
        self.lb.config(text=f"{len(produtos)} produto(s) listado(s) — "
                            f"{baixos} com estoque baixo ou zerado.")
