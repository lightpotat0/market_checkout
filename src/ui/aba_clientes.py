import tkinter as tk
from tkinter import messagebox, ttk

from src.models.cliente import Cliente
from src.repositories import cliente_repository
from src.services.formatacao import moeda
from src.services.validacao import ler_decimal
from src.ui.componentes import Aba, criar_tree, inserir, limpar, seguro


class ClientesAba(Aba):
    def __init__(self, mestre):
        super().__init__(mestre)
        self.id_atual = None
        self.dados = {}
        self.v_nome, self.v_tel = tk.StringVar(), tk.StringVar()
        self.v_limite, self.v_busca = tk.StringVar(), tk.StringVar()

        form = ttk.LabelFrame(self, text="  Cadastro de cliente  ", padding=12)
        form.pack(fill="x")
        campos = [("Nome", self.v_nome, 32), ("Telefone", self.v_tel, 18),
                  ("Limite de fiado (R$)", self.v_limite, 12)]
        for i, (rotulo, var, larg) in enumerate(campos):
            ttk.Label(form, text=rotulo, style="Suave.TLabel").grid(
                row=0, column=i, sticky="w", padx=4)
            ttk.Entry(form, textvariable=var, width=larg).grid(
                row=1, column=i, padx=4, pady=(2, 0))
        botoes = ttk.Frame(form)
        botoes.grid(row=2, column=0, columnspan=3, sticky="w", pady=(12, 0))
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
            ("id", "Cód.", 60, "center"), ("nome", "Cliente", 260, "w"),
            ("tel", "Telefone", 130, "w"), ("limite", "Limite", 100, "e"),
            ("saldo", "Deve", 100, "e")])
        quadro.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.selecionar)

    @seguro
    def atualizar(self):
        limpar(self.tree)
        self.dados = {}
        for c in cliente_repository.listar(self.v_busca.get().strip()):
            iid = str(c.id)
            self.dados[iid] = c
            inserir(self.tree, (c.id, c.nome, c.telefone or "", moeda(c.limite_fiado),
                                moeda(c.saldo_devedor)), iid=iid,
                    alerta=c.saldo_devedor > 0)

    def novo(self):
        self.id_atual = None
        for v in (self.v_nome, self.v_tel, self.v_limite):
            v.set("")
        self.tree.selection_remove(self.tree.selection())

    def selecionar(self, _ev=None):
        sel = self.tree.selection()
        if not sel:
            return
        c = self.dados[sel[0]]
        self.id_atual = c.id
        self.v_nome.set(c.nome)
        self.v_tel.set(c.telefone or "")
        self.v_limite.set(str(c.limite_fiado).replace(".", ","))

    @seguro
    def salvar(self):
        nome = self.v_nome.get().strip()
        if not nome:
            raise ValueError("Informe o nome do cliente.")
        cliente = Cliente(self.id_atual, nome, self.v_tel.get().strip(),
                          ler_decimal(self.v_limite.get() or "0", "Limite de fiado"))
        cliente_repository.salvar(cliente)
        self.novo()
        self.atualizar()

    @seguro
    def excluir(self):
        if self.id_atual is None:
            raise ValueError("Selecione um cliente na lista.")
        if messagebox.askyesno("Excluir", "Excluir este cliente?"):
            cliente_repository.excluir(self.id_atual)
            self.novo()
            self.atualizar()
