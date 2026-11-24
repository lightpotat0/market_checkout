import tkinter as tk
from tkinter import messagebox, ttk

from src.repositories import cliente_repository, produto_repository
from src.repositories.conexao import ErroNegocio
from src.services import venda_service
from src.services.formatacao import moeda
from src.services.validacao import ler_inteiro
from src.ui.componentes import Aba, criar_tree, inserir, limpar, seguro


class VendaAba(Aba):
    def __init__(self, mestre):
        super().__init__(mestre)
        self.carrinho = venda_service.Carrinho()
        self.produtos = []      # produtos mostrados na caixa de seleção
        self.clientes = []
        self.v_busca, self.v_qtd = tk.StringVar(), tk.StringVar(value="1")
        self.v_forma = tk.StringVar(value="avista")

        topo = ttk.LabelFrame(self, text="  Adicionar produto  ", padding=12)
        topo.pack(fill="x")
        ttk.Label(topo, text="Buscar", style="Suave.TLabel").grid(
            row=0, column=0, sticky="w", padx=4)
        ttk.Label(topo, text="Produto", style="Suave.TLabel").grid(
            row=0, column=1, sticky="w", padx=4)
        ttk.Label(topo, text="Qtd.", style="Suave.TLabel").grid(
            row=0, column=2, sticky="w", padx=4)
        busca = ttk.Entry(topo, textvariable=self.v_busca, width=16)
        busca.grid(row=1, column=0, padx=4)
        busca.bind("<KeyRelease>", lambda ev: self.carregar_produtos())
        self.cb_prod = ttk.Combobox(topo, state="readonly", width=48)
        self.cb_prod.grid(row=1, column=1, padx=4)
        ttk.Entry(topo, textvariable=self.v_qtd, width=6).grid(row=1, column=2, padx=4)
        ttk.Button(topo, text="Adicionar", style="Primario.TButton",
                   command=self.adicionar).grid(row=1, column=3, padx=(8, 4))

        quadro, self.tree = criar_tree(self, [
            ("nome", "Produto", 330, "w"), ("preco", "Preço", 100, "e"),
            ("qtd", "Qtd.", 70, "center"), ("sub", "Subtotal", 110, "e")], altura=9)
        quadro.pack(fill="both", expand=True, pady=12)

        rodape = ttk.Frame(self)
        rodape.pack(fill="x")
        esq = ttk.LabelFrame(rodape, text="  Pagamento  ", padding=12)
        esq.pack(side="left", fill="y")
        ttk.Radiobutton(esq, text="À vista", value="avista",
                        variable=self.v_forma).grid(row=0, column=0, sticky="w")
        ttk.Radiobutton(esq, text="Fiado", value="fiado",
                        variable=self.v_forma).grid(row=0, column=1, sticky="w", padx=14)
        ttk.Label(esq, text="Cliente (obrigatório no fiado)",
                  style="Suave.TLabel").grid(row=1, column=0, columnspan=2,
                                             sticky="w", pady=(8, 2))
        self.cb_cli = ttk.Combobox(esq, state="readonly", width=44)
        self.cb_cli.grid(row=2, column=0, columnspan=2)

        dir_ = ttk.Frame(rodape)
        dir_.pack(side="right")
        ttk.Label(dir_, text="Total da venda", style="Suave.TLabel").pack(anchor="e")
        self.lb_total = ttk.Label(dir_, text="R$ 0,00", style="Total.TLabel")
        self.lb_total.pack(anchor="e", pady=(0, 10))
        linha = ttk.Frame(dir_)
        linha.pack(anchor="e")
        ttk.Button(linha, text="Remover item", command=self.remover).pack(
            side="left", padx=4)
        ttk.Button(linha, text="Limpar", command=self.limpar_carrinho).pack(
            side="left", padx=4)
        ttk.Button(linha, text="Finalizar venda", style="Primario.TButton",
                   command=self.finalizar).pack(side="left", padx=(4, 0))

    @seguro
    def atualizar(self):
        self.carregar_produtos()
        self.clientes = cliente_repository.listar()
        self.cb_cli["values"] = ["(sem cliente)"] + [
            f"{c.nome}  —  deve {moeda(c.saldo_devedor)} / limite {moeda(c.limite_fiado)}"
            for c in self.clientes]
        self.cb_cli.current(0)

    def carregar_produtos(self):
        try:
            self.produtos = produto_repository.listar(self.v_busca.get().strip())
        except ErroNegocio as e:
            messagebox.showerror("Atenção", str(e))
            return
        self.cb_prod["values"] = [
            f"{p.nome}  —  {moeda(p.preco)}  (estoque: {p.estoque})"
            for p in self.produtos]
        if self.produtos:
            self.cb_prod.current(0)
        else:
            self.cb_prod.set("")

    def redesenhar(self):
        limpar(self.tree)
        for n, i in enumerate(self.carrinho.itens):
            inserir(self.tree, (i.nome, moeda(i.preco), i.quantidade,
                                moeda(i.subtotal)), iid=str(n))
        self.lb_total.config(text=moeda(self.carrinho.total))

    @seguro
    def adicionar(self):
        idx = self.cb_prod.current()
        if idx < 0:
            raise ValueError("Escolha um produto.")
        qtd = ler_inteiro(self.v_qtd.get(), "Quantidade")
        self.carrinho.adicionar(self.produtos[idx], qtd)
        self.v_qtd.set("1")
        self.redesenhar()

    def remover(self):
        sel = self.tree.selection()
        if sel:
            self.carrinho.remover(int(sel[0]))
            self.redesenhar()

    def limpar_carrinho(self):
        self.carrinho.limpar()
        self.redesenhar()

    @seguro
    def finalizar(self):
        idx = self.cb_cli.current()
        cliente_id = self.clientes[idx - 1].id if idx > 0 else None
        total = self.carrinho.total
        venda_service.finalizar(self.carrinho, cliente_id, self.v_forma.get())
        messagebox.showinfo("Venda registrada",
                            f"Venda de {moeda(total)} registrada com sucesso!")
        self.limpar_carrinho()
        self.v_forma.set("avista")
        self.atualizar()
