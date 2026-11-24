import tkinter as tk
from tkinter import messagebox, ttk

from src.models.produto import Produto
from src.repositories import produto_repository
from src.services.formatacao import moeda
from src.services.validacao import ler_decimal, ler_inteiro
from src.ui.componentes import Aba, criar_tree, inserir, limpar, seguro


class ProdutosAba(Aba):
    def __init__(self, mestre):
        super().__init__(mestre)
        self.id_atual = None
        self.dados = {}
        self.v_nome, self.v_preco = tk.StringVar(), tk.StringVar()
        self.v_estoque, self.v_min = tk.StringVar(), tk.StringVar()
        self.v_busca = tk.StringVar()

        form = ttk.LabelFrame(self, text="  Cadastro de produto  ", padding=12)
        form.pack(fill="x")
        campos = [("Nome", self.v_nome, 32), ("Preço (R$)", self.v_preco, 10),
                  ("Estoque", self.v_estoque, 8),
                  ("Estoque mínimo", self.v_min, 8)]
        for i, (rotulo, var, larg) in enumerate(campos):
            ttk.Label(form, text=rotulo, style="Suave.TLabel").grid(
                row=0, column=i, sticky="w", padx=4)
            ttk.Entry(form, textvariable=var, width=larg).grid(
                row=1, column=i, padx=4, pady=(2, 0))
        botoes = ttk.Frame(form)
        botoes.grid(row=2, column=0, columnspan=4, sticky="w", pady=(12, 0))
        ttk.Button(botoes, text="Salvar", style="Primario.TButton",
                   command=self.salvar).pack(side="left", padx=(4, 6))
        ttk.Button(botoes, text="Novo", command=self.novo).pack(side="left", padx=6)
        ttk.Button(botoes, text="Excluir", style="Perigo.TButton",
                   command=self.excluir).pack(side="left", padx=6)

        busca = ttk.Frame(self)
        busca.pack(fill="x", pady=(16, 6))
        ttk.Label(busca, text="Buscar:", style="Suave.TLabel").pack(side="left")
        e = ttk.Entry(busca, textvariable=self.v_busca, width=32)
        e.pack(side="left", padx=8)
        e.bind("<KeyRelease>", lambda ev: self.atualizar())

        quadro, self.tree = criar_tree(self, [
            ("id", "Cód.", 60, "center"), ("nome", "Produto", 300, "w"),
            ("preco", "Preço", 100, "e"), ("estoque", "Estoque", 90, "center"),
            ("min", "Mínimo", 90, "center")])
        quadro.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.selecionar)

    @seguro
    def atualizar(self):
        limpar(self.tree)
        self.dados = {}
        for p in produto_repository.listar(self.v_busca.get().strip()):
            iid = str(p.id)
            self.dados[iid] = p
            inserir(self.tree, (p.id, p.nome, moeda(p.preco), p.estoque,
                                p.estoque_minimo), iid=iid, alerta=p.estoque_baixo)

    def novo(self):
        self.id_atual = None
        for v in (self.v_nome, self.v_preco, self.v_estoque, self.v_min):
            v.set("")
        self.tree.selection_remove(self.tree.selection())

    def selecionar(self, _ev=None):
        sel = self.tree.selection()
        if not sel:
            return
        p = self.dados[sel[0]]
        self.id_atual = p.id
        self.v_nome.set(p.nome)
        self.v_preco.set(str(p.preco).replace(".", ","))
        self.v_estoque.set(str(p.estoque))
        self.v_min.set(str(p.estoque_minimo))

    @seguro
    def salvar(self):
        nome = self.v_nome.get().strip()
        if not nome:
            raise ValueError("Informe o nome do produto.")
        produto = Produto(
            self.id_atual, nome,
            ler_decimal(self.v_preco.get(), "Preço"),
            ler_inteiro(self.v_estoque.get() or "0", "Estoque"),
            ler_inteiro(self.v_min.get() or "0", "Estoque mínimo"))
        produto_repository.salvar(produto)
        self.novo()
        self.atualizar()

    @seguro
    def excluir(self):
        if self.id_atual is None:
            raise ValueError("Selecione um produto na lista.")
        if messagebox.askyesno("Excluir", "Excluir este produto?"):
            produto_repository.excluir(self.id_atual)
            self.novo()
            self.atualizar()
