import csv
from tkinter import filedialog, messagebox, ttk

from src.repositories import (cliente_repository, produto_repository,
                              relatorio_repository)
from src.services.formatacao import moeda
from src.ui.componentes import Aba, criar_tree, inserir, seguro
from src.ui.tema import fonte


class RelatoriosAba(Aba):
    OPCOES = ["Estoque baixo", "Clientes devedores", "Total vendido"]

    def __init__(self, mestre):
        super().__init__(mestre)
        self.colunas, self.linhas = [], []
        topo = ttk.Frame(self)
        topo.pack(fill="x", pady=(0, 10))
        ttk.Label(topo, text="Relatório:", style="Suave.TLabel").pack(side="left")
        self.cb = ttk.Combobox(topo, state="readonly", values=self.OPCOES, width=24)
        self.cb.current(0)
        self.cb.pack(side="left", padx=8)
        self.cb.bind("<<ComboboxSelected>>", lambda ev: self.gerar())
        ttk.Button(topo, text="Gerar", style="Primario.TButton",
                   command=self.gerar).pack(side="left", padx=4)
        ttk.Button(topo, text="Exportar CSV", command=self.exportar).pack(
            side="left", padx=4)
        self.espaco = ttk.Frame(self)
        self.espaco.pack(fill="both", expand=True)
        self.lb = ttk.Label(self, text="", font=fonte(11, True))
        self.lb.pack(anchor="w", pady=(10, 0))
        self.tree = None

    def atualizar(self):
        self.gerar()

    @seguro
    def gerar(self):
        nome = self.cb.get()
        if nome == "Estoque baixo":
            produtos = produto_repository.listar("", True)
            self.colunas = [("Produto", 320, "w"), ("Estoque", 90, "center"),
                            ("Mínimo", 90, "center"), ("Preço", 100, "e")]
            self.linhas = [(p.nome, p.estoque, p.estoque_minimo, moeda(p.preco))
                           for p in produtos]
            resumo = f"{len(produtos)} produto(s) abaixo do mínimo."
        elif nome == "Clientes devedores":
            clientes = cliente_repository.listar("", True)
            clientes.sort(key=lambda c: c.saldo_devedor, reverse=True)
            self.colunas = [("Cliente", 280, "w"), ("Telefone", 140, "w"),
                            ("Deve", 110, "e")]
            self.linhas = [(c.nome, c.telefone or "", moeda(c.saldo_devedor))
                           for c in clientes]
            total = sum(c.saldo_devedor for c in clientes)
            resumo = (f"{len(clientes)} cliente(s) devendo — "
                      f"total a receber: {moeda(total)}")
        else:
            rows = relatorio_repository.vendas_por_dia()
            t = relatorio_repository.vendas_totais()
            self.colunas = [("Dia", 110, "w"), ("Nº vendas", 90, "center"),
                            ("À vista", 110, "e"), ("Fiado", 110, "e"),
                            ("Total", 110, "e")]
            self.linhas = [(r["dia"].strftime("%d/%m/%Y"), r["qtd"], moeda(r["avista"]),
                            moeda(r["fiado"]), moeda(r["total"])) for r in rows]
            resumo = (f"Hoje: {moeda(t['hoje'])}   |   Este mês: {moeda(t['mes'])}"
                      f"   |   Total geral: {moeda(t['geral'])}")
        self.desenhar()
        self.lb.config(text=resumo)

    def desenhar(self):
        for w in self.espaco.winfo_children():
            w.destroy()
        quadro, self.tree = criar_tree(
            self.espaco, [(str(i), t, l, a) for i, (t, l, a) in enumerate(self.colunas)],
            altura=18)
        quadro.pack(fill="both", expand=True)
        for linha in self.linhas:
            inserir(self.tree, linha)

    def exportar(self):
        if not self.linhas:
            messagebox.showinfo("Exportar", "Gere um relatório com dados primeiro.")
            return
        caminho = filedialog.asksaveasfilename(
            defaultextension=".csv", filetypes=[("CSV", "*.csv")],
            initialfile=self.cb.get().lower().replace(" ", "_") + ".csv")
        if not caminho:
            return
        with open(caminho, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow([c[0] for c in self.colunas])
            w.writerows(self.linhas)
        messagebox.showinfo("Exportar", "Arquivo salvo com sucesso.")
