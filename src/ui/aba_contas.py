import tkinter as tk
from tkinter import ttk

from src.repositories import (cliente_repository, pagamento_repository,
                              venda_repository)
from src.services.formatacao import data_br, moeda
from src.services.validacao import ler_decimal
from src.ui.componentes import Aba, criar_tree, inserir, limpar, seguro
from src.ui.tema import fonte


class ContasAba(Aba):
    def __init__(self, mestre):
        super().__init__(mestre)
        self.dados = {}
        self.atual = None
        self.v_dev = tk.BooleanVar(value=True)
        self.v_valor = tk.StringVar()

        topo = ttk.Frame(self)
        topo.pack(fill="x", pady=(0, 10))
        ttk.Checkbutton(topo, text="Mostrar só quem está devendo", variable=self.v_dev,
                        command=self.atualizar).pack(side="left")
        quadro, self.tree = criar_tree(self, [
            ("nome", "Cliente", 260, "w"), ("tel", "Telefone", 130, "w"),
            ("limite", "Limite", 100, "e"), ("saldo", "Deve", 100, "e"),
            ("disp", "Disponível", 100, "e")], altura=7)
        quadro.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.selecionar)

        pag = ttk.LabelFrame(self, text="  Receber pagamento  ", padding=12)
        pag.pack(fill="x", pady=12)
        self.lb_cli = ttk.Label(pag, text="Selecione um cliente na lista acima.",
                                font=fonte(10, True))
        self.lb_cli.grid(row=0, column=0, columnspan=4, sticky="w")
        ttk.Label(pag, text="Valor pago (R$):", style="Suave.TLabel").grid(
            row=1, column=0, sticky="w", pady=(8, 0))
        ttk.Entry(pag, textvariable=self.v_valor, width=12).grid(
            row=1, column=1, padx=6, pady=(8, 0))
        ttk.Button(pag, text="Registrar pagamento", style="Primario.TButton",
                   command=self.pagar).grid(row=1, column=2, padx=6, pady=(8, 0))
        ttk.Button(pag, text="Pagar tudo", command=self.pagar_tudo).grid(
            row=1, column=3, padx=6, pady=(8, 0))

        hist = ttk.Frame(self)
        hist.pack(fill="both", expand=True)
        hist.columnconfigure((0, 1), weight=1, uniform="h")
        ttk.Label(hist, text="Compras no fiado", font=fonte(10, True)).grid(
            row=0, column=0, sticky="w", pady=(0, 4))
        ttk.Label(hist, text="Pagamentos recebidos", font=fonte(10, True)).grid(
            row=0, column=1, sticky="w", pady=(0, 4), padx=(8, 0))
        q1, self.t_compras = criar_tree(hist, [
            ("data", "Data", 150, "w"), ("valor", "Valor", 100, "e")], altura=5)
        q2, self.t_pags = criar_tree(hist, [
            ("data", "Data", 150, "w"), ("valor", "Valor", 100, "e")], altura=5)
        q1.grid(row=1, column=0, sticky="nsew", padx=(0, 8))
        q2.grid(row=1, column=1, sticky="nsew", padx=(8, 0))
        hist.rowconfigure(1, weight=1)

    @seguro
    def atualizar(self):
        limpar(self.tree)
        self.dados = {}
        for c in cliente_repository.listar("", self.v_dev.get()):
            iid = str(c.id)
            self.dados[iid] = c
            inserir(self.tree, (c.nome, c.telefone or "", moeda(c.limite_fiado),
                                moeda(c.saldo_devedor), moeda(c.disponivel)),
                    iid=iid, alerta=c.saldo_devedor > 0)
        if self.atual and str(self.atual.id) in self.dados:
            self.tree.selection_set(str(self.atual.id))
        else:
            self.atual = None
            self.lb_cli.config(text="Selecione um cliente na lista acima.")
            limpar(self.t_compras)
            limpar(self.t_pags)

    @seguro
    def selecionar(self, _ev=None):
        sel = self.tree.selection()
        if not sel:
            return
        self.atual = self.dados[sel[0]]
        self.lb_cli.config(text=f"{self.atual.nome} — deve "
                                f"{moeda(self.atual.saldo_devedor)}")
        limpar(self.t_compras)
        limpar(self.t_pags)
        for c in venda_repository.compras_fiado(self.atual.id):
            inserir(self.t_compras, (data_br(c["data_hora"]), moeda(c["total"])))
        for p in pagamento_repository.listar(self.atual.id):
            inserir(self.t_pags, (data_br(p["data_hora"]), moeda(p["valor"])))

    def _pagar(self, valor):
        if self.atual is None:
            raise ValueError("Selecione um cliente na lista.")
        if valor <= 0:
            raise ValueError("Informe um valor maior que zero.")
        pagamento_repository.registrar(self.atual.id, valor)
        self.v_valor.set("")
        self.atualizar()
        if self.atual:
            self.selecionar()

    @seguro
    def pagar(self):
        self._pagar(ler_decimal(self.v_valor.get(), "Valor pago"))

    @seguro
    def pagar_tudo(self):
        if self.atual is None:
            raise ValueError("Selecione um cliente na lista.")
        self._pagar(self.atual.saldo_devedor)
