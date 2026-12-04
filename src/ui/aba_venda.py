
import tkinter as tk
from tkinter import messagebox, ttk

from src.repositories import cliente_repository, produto_repository
from src.repositories.conexao import ErroNegocio
from src.services import venda_service
from src.services.formatacao import moeda
from src.services.validacao import ler_quantidade
from src.ui.componentes import Aba, criar_tree, inserir, limpar, seguro


class VendaAba(Aba):
    def __init__(self, mestre):
        super().__init__(mestre)

        self.carrinho = venda_service.Carrinho()
        self.produtos = []
        self.clientes = []
        self.ultima_venda_id = None

        self.v_busca = tk.StringVar()
        self.v_qtd = tk.StringVar(value="1")
        self.v_codigo = tk.StringVar()
        self.v_forma = tk.StringVar(value="dinheiro")

        topo = ttk.LabelFrame(
            self,
            text="  Adicionar produto  ",
            padding=12
        )
        topo.pack(fill="x")

        ttk.Label(
            topo,
            text="Código de barras (leitor)",
            style="Suave.TLabel"
        ).grid(row=0, column=0, sticky="w", padx=4)

        ttk.Label(
            topo,
            text="Qtd.",
            style="Suave.TLabel"
        ).grid(row=0, column=1, sticky="w", padx=4)

        self.ent_codigo = ttk.Entry(
            topo,
            textvariable=self.v_codigo,
            width=24
        )
        self.ent_codigo.grid(row=1, column=0, padx=4)
        self.ent_codigo.bind("<Return>", self.ler_codigo)

        ttk.Entry(
            topo,
            textvariable=self.v_qtd,
            width=10
        ).grid(row=1, column=1, padx=4, sticky="w")

        ttk.Label(
            topo,
            text="Passe o leitor aqui (ou digite o código e tecle Enter)",
            style="Suave.TLabel"
        ).grid(row=1, column=2, columnspan=2, sticky="w", padx=8)

        ttk.Label(
            topo,
            text="Ou busque pelo nome",
            style="Suave.TLabel"
        ).grid(row=2, column=0, sticky="w", padx=4, pady=(10, 0))

        ttk.Label(
            topo,
            text="Produto",
            style="Suave.TLabel"
        ).grid(row=2, column=1, columnspan=2, sticky="w", padx=4, pady=(10, 0))

        busca = ttk.Entry(
            topo,
            textvariable=self.v_busca,
            width=24
        )
        busca.grid(row=3, column=0, padx=4)
        busca.bind(
            "<KeyRelease>",
            lambda ev: self.carregar_produtos()
        )

        self.cb_prod = ttk.Combobox(
            topo,
            state="readonly",
            width=44
        )
        self.cb_prod.grid(
            row=3,
            column=1,
            columnspan=2,
            padx=4,
            sticky="w"
        )

        ttk.Button(
            topo,
            text="Adicionar",
            style="Primario.TButton",
            command=self.adicionar
        ).grid(row=3, column=3, padx=(8, 4))

        quadro, self.tree = criar_tree(
            self,
            [
                ("nome", "Produto", 330, "w"),
                ("preco", "Preço aplicado", 120, "e"),
                ("qtd", "Qtd.", 70, "center"),
                ("sub", "Subtotal", 110, "e")
            ],
            altura=7
        )

        quadro.pack(fill="both", expand=True, pady=12)

        rodape = ttk.Frame(self)
        rodape.pack(fill="x")

        esq = ttk.LabelFrame(
            rodape,
            text="  Pagamento  ",
            padding=12
        )
        esq.pack(side="left", fill="y")

        ttk.Radiobutton(
            esq,
            text="Dinheiro",
            value="dinheiro",
            variable=self.v_forma
        ).grid(row=0, column=0, sticky="w")

        ttk.Radiobutton(
            esq,
            text="Cartão",
            value="cartao",
            variable=self.v_forma
        ).grid(row=0, column=1, sticky="w", padx=8)

        ttk.Radiobutton(
            esq,
            text="PIX",
            value="pix",
            variable=self.v_forma
        ).grid(row=0, column=2, sticky="w", padx=8)

        ttk.Radiobutton(
            esq,
            text="Fiado",
            value="fiado",
            variable=self.v_forma
        ).grid(row=0, column=3, sticky="w", padx=8)

        ttk.Label(
            esq,
            text="Cliente (obrigatório no fiado)",
            style="Suave.TLabel"
        ).grid(
            row=1,
            column=0,
            columnspan=4,
            sticky="w",
            pady=(8, 2)
        )

        self.cb_cli = ttk.Combobox(
            esq,
            state="readonly",
            width=44
        )
        self.cb_cli.grid(
            row=2,
            column=0,
            columnspan=4
        )

        dir_ = ttk.Frame(rodape)
        dir_.pack(side="right")

        ttk.Label(
            dir_,
            text="Total da venda",
            style="Suave.TLabel"
        ).pack(anchor="e")

        self.lb_total = ttk.Label(
            dir_,
            text="R$ 0,00",
            style="Total.TLabel"
        )
        self.lb_total.pack(anchor="e", pady=(0, 10))

        linha = ttk.Frame(dir_)
        linha.pack(anchor="e")

        ttk.Button(
            linha,
            text="Remover item",
            command=self.remover
        ).pack(side="left", padx=4)

        ttk.Button(
            linha,
            text="Limpar",
            command=self.limpar_carrinho
        ).pack(side="left", padx=4)

        ttk.Button(
            linha,
            text="Finalizar venda",
            style="Primario.TButton",
            command=self.finalizar
        ).pack(side="left", padx=(4, 0))

    @seguro
    def atualizar(self):
        self.carregar_produtos()
        self.clientes = cliente_repository.listar()

        self.cb_cli["values"] = ["(sem cliente)"] + [
            f"{c.nome} — deve {moeda(c.saldo_devedor)}"
            for c in self.clientes
        ]

        self.cb_cli.current(0)
        self.ent_codigo.focus_set()

    def carregar_produtos(self):
        try:
            self.produtos = produto_repository.listar(
                self.v_busca.get().strip()
            )

        except ErroNegocio as e:
            messagebox.showerror("Atenção", str(e))
            return

        self.cb_prod["values"] = [
            f"{p.nome} — {moeda(p.preco)} "
            f"(estoque: {p.estoque} {p.unidade_medida})"
            for p in self.produtos
        ]

        if self.produtos:
            self.cb_prod.current(0)
        else:
            self.cb_prod.set("")

    def redesenhar(self):
        limpar(self.tree)

        for n, item in enumerate(self.carrinho.itens):
            inserir(
                self.tree,
                (
                    item.nome,
                    moeda(item.preco),
                    item.quantidade,
                    moeda(item.subtotal)
                ),
                iid=str(n)
            )

        self.lb_total.config(
            text=moeda(self.carrinho.total)
        )

    @seguro
    def ler_codigo(self, _ev=None):
        codigo = self.v_codigo.get().strip()
        self.v_codigo.set("")
        self.ent_codigo.focus_set()

        if not codigo:
            return

        produto = produto_repository.buscar_por_codigo(codigo)

        if produto is None:
            raise ValueError(
                f"Nenhum produto cadastrado com o código {codigo}."
            )

        quantidade = ler_quantidade(
            self.v_qtd.get(),
            "Quantidade"
        )

        self.carrinho.adicionar(produto, quantidade)

        self.v_qtd.set("1")
        self.redesenhar()

    @seguro
    def adicionar(self):
        idx = self.cb_prod.current()

        if idx < 0:
            raise ValueError("Escolha um produto.")

        quantidade = ler_quantidade(
            self.v_qtd.get(),
            "Quantidade"
        )

        self.carrinho.adicionar(
            self.produtos[idx],
            quantidade
        )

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

        cliente_id = (
            self.clientes[idx - 1].id
            if idx > 0
            else None
        )

        total = self.carrinho.total

        self.ultima_venda_id = venda_service.finalizar(
            self.carrinho,
            cliente_id,
            self.v_forma.get()
        )

        messagebox.showinfo(
            "Venda registrada",
            f"Venda nº {self.ultima_venda_id}\n"
            f"Total: {moeda(total)}\n"
            "Registrada com sucesso!"
        )

        self.limpar_carrinho()
        self.v_forma.set("dinheiro")
        self.atualizar()
