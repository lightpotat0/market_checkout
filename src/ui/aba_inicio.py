from tkinter import ttk

from src.repositories import (cliente_repository, produto_repository,
                              relatorio_repository)
from src.services.formatacao import moeda
from src.ui.componentes import (Aba, cartao_kpi, criar_tree, inserir, limpar,
                                seguro)
from src.ui.tema import fonte


class InicioAba(Aba):
    """Painel com os números principais do mercado."""

    def __init__(self, mestre, ir_para):
        super().__init__(mestre)
        topo = ttk.Frame(self)
        topo.pack(fill="x")
        topo.columnconfigure((0, 1, 2, 3), weight=1, uniform="kpi")

        c1, self.k_hoje = cartao_kpi(topo, "Vendas hoje")
        c2, self.k_mes = cartao_kpi(topo, "Vendas no mês")
        c3, self.k_receber = cartao_kpi(topo, "Total a receber (fiado)")
        c4, self.k_baixo = cartao_kpi(topo, "Produtos com estoque baixo", alerta=True)
        for i, c in enumerate((c1, c2, c3, c4)):
            c.grid(row=0, column=i, sticky="nsew",
                   padx=(0 if i == 0 else 8, 0 if i == 3 else 8))

        ttk.Button(self, text="+  Nova venda", style="Primario.TButton",
                   command=lambda: ir_para("Venda")).pack(anchor="w", pady=16)

        listas = ttk.Frame(self)
        listas.pack(fill="both", expand=True)
        listas.columnconfigure((0, 1), weight=1, uniform="l")
        listas.rowconfigure(1, weight=1)
        ttk.Label(listas, text="Repor estoque", font=fonte(11, True)
                  ).grid(row=0, column=0, sticky="w", pady=(0, 6))
        ttk.Label(listas, text="Quem mais deve", font=fonte(11, True)
                  ).grid(row=0, column=1, sticky="w", pady=(0, 6), padx=(8, 0))
        q1, self.t_baixo = criar_tree(listas, [
            ("nome", "Produto", 200, "w"), ("est", "Estoque", 70, "center"),
            ("min", "Mínimo", 70, "center")], altura=8)
        q2, self.t_dev = criar_tree(listas, [
            ("nome", "Cliente", 220, "w"), ("deve", "Deve", 110, "e")], altura=8)
        q1.grid(row=1, column=0, sticky="nsew", padx=(0, 8))
        q2.grid(row=1, column=1, sticky="nsew", padx=(8, 0))

    @seguro
    def atualizar(self):
        t = relatorio_repository.vendas_totais()
        devedores = cliente_repository.listar("", True)
        devedores.sort(key=lambda c: c.saldo_devedor, reverse=True)
        baixos = produto_repository.listar("", True)

        self.k_hoje.config(text=moeda(t["hoje"]))
        self.k_mes.config(text=moeda(t["mes"]))
        self.k_receber.config(text=moeda(sum(c.saldo_devedor for c in devedores)))
        self.k_baixo.config(text=str(len(baixos)))

        limpar(self.t_baixo)
        for p in baixos[:15]:
            inserir(self.t_baixo, (p.nome, p.estoque, p.estoque_minimo), alerta=True)
        limpar(self.t_dev)
        for c in devedores[:15]:
            inserir(self.t_dev, (c.nome, moeda(c.saldo_devedor)))
