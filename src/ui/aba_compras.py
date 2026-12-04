
import tkinter as tk
from tkinter import messagebox, ttk
from decimal import Decimal, InvalidOperation

from src.repositories import (
    distribuidora_repository,
    produto_repository
)
from src.services import compra_service
from src.ui.componentes import Aba, criar_tree


class ComprasAba(Aba):
    def __init__(self, mestre):
        super().__init__(mestre)

        self.distribuidoras = {}
        self.produtos = {}
        self.itens = {}

        self.criar_interface()
        self.carregar_distribuidoras()
        self.carregar_produtos()

    def criar_interface(self):
        topo = ttk.LabelFrame(self, text="Dados da compra", padding=10)
        topo.pack(fill="x", padx=10, pady=10)

        ttk.Label(topo, text="Distribuidora:").grid(
            row=0, column=0, sticky="w", padx=5, pady=5
        )

        self.combo_distribuidora = ttk.Combobox(
            topo,
            state="readonly",
            width=35
        )
        self.combo_distribuidora.grid(
            row=0, column=1, sticky="ew", padx=5, pady=5
        )

        ttk.Label(topo, text="Número da nota:").grid(
            row=0, column=2, sticky="w", padx=5, pady=5
        )

        self.numero_nota = ttk.Entry(topo, width=20)
        self.numero_nota.grid(
            row=0, column=3, sticky="ew", padx=5, pady=5
        )

        ttk.Label(topo, text="Observações:").grid(
            row=1, column=0, sticky="w", padx=5, pady=5
        )

        self.observacoes = ttk.Entry(topo)
        self.observacoes.grid(
            row=1, column=1, columnspan=3,
            sticky="ew", padx=5, pady=5
        )

        topo.columnconfigure(1, weight=1)
        topo.columnconfigure(3, weight=1)

        produtos_frame = ttk.LabelFrame(
            self,
            text="Adicionar produtos",
            padding=10
        )
        produtos_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(produtos_frame, text="Produto:").grid(
            row=0, column=0, sticky="w", padx=5, pady=5
        )

        self.combo_produto = ttk.Combobox(
            produtos_frame,
            state="readonly",
            width=35
        )
        self.combo_produto.grid(
            row=0, column=1, sticky="ew", padx=5, pady=5
        )
        self.combo_produto.bind(
            "<<ComboboxSelected>>",
            self.selecionar_produto
        )

        self.label_quantidade = ttk.Label(
            produtos_frame,
            text="Quantidade:"
        )
        self.label_quantidade.grid(
            row=0, column=2, sticky="w", padx=5, pady=5
        )

        self.quantidade = ttk.Entry(produtos_frame, width=12)
        self.quantidade.grid(
            row=0, column=3, padx=5, pady=5
        )

        ttk.Label(produtos_frame, text="Custo unitário:").grid(
            row=1, column=0, sticky="w", padx=5, pady=5
        )

        self.custo = ttk.Entry(produtos_frame, width=15)
        self.custo.grid(
            row=1, column=1, sticky="w", padx=5, pady=5
        )

        ttk.Label(produtos_frame, text="Código do lote:").grid(
            row=1, column=2, sticky="w", padx=5, pady=5
        )

        self.lote = ttk.Entry(produtos_frame, width=15)
        self.lote.grid(
            row=1, column=3, padx=5, pady=5
        )

        ttk.Label(
            produtos_frame,
            text="Validade (AAAA-MM-DD):"
        ).grid(row=2, column=0, sticky="w", padx=5, pady=5)

        self.validade = ttk.Entry(produtos_frame, width=15)
        self.validade.grid(
            row=2, column=1, sticky="w", padx=5, pady=5
        )

        ttk.Button(
            produtos_frame,
            text="Adicionar produto",
            command=self.adicionar_item
        ).grid(row=2, column=3, sticky="e", padx=5, pady=5)

        produtos_frame.columnconfigure(1, weight=1)

        lista_frame = ttk.LabelFrame(
            self,
            text="Produtos da compra",
            padding=10
        )
        lista_frame.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=5
        )

        quadro_tree, self.tree = criar_tree(
            lista_frame,
            (
                ("produto", "Produto", 220, "w"),
                ("quantidade", "Quantidade", 100, "center"),
                ("custo", "Custo unitário", 120, "center"),
                ("validade", "Validade", 110, "center"),
                ("lote", "Lote", 120, "center"),
                ("subtotal", "Subtotal", 120, "e")
            )
        )

        quadro_tree.pack(fill="both", expand=True)

        botoes = ttk.Frame(lista_frame)
        botoes.pack(fill="x", pady=8)

        ttk.Button(
            botoes,
            text="Remover selecionado",
            command=self.remover_item
        ).pack(side="left", padx=5)

        self.total_label = ttk.Label(
            botoes,
            text="Total da compra: R$ 0,00",
            font=("Arial", 12, "bold")
        )
        self.total_label.pack(side="right", padx=5)

        rodape = ttk.Frame(self)
        rodape.pack(fill="x", padx=10, pady=10)

        ttk.Button(
            rodape,
            text="Registrar compra",
            command=self.registrar_compra
        ).pack(side="right", padx=5)

        ttk.Button(
            rodape,
            text="Limpar compra",
            command=self.limpar_compra
        ).pack(side="right", padx=5)

    def carregar_distribuidoras(self):
        distribuidoras = distribuidora_repository.listar()

        self.distribuidoras = {
            d["nome"]: d["id"]
            for d in distribuidoras
        }

        nomes = list(self.distribuidoras.keys())
        self.combo_distribuidora["values"] = nomes

        if nomes:
            self.combo_distribuidora.current(0)

    def carregar_produtos(self):
        produtos = produto_repository.listar()

        self.produtos = {
            f"{p.nome} (ID: {p.id})": p
            for p in produtos
        }

        self.combo_produto["values"] = list(self.produtos.keys())

    def selecionar_produto(self, evento=None):
        produto = self.produtos.get(self.combo_produto.get())

        if produto is None:
            return

        unidade = getattr(produto, "unidade_medida", "UN") or "UN"

        self.label_quantidade.config(
            text=f"Quantidade ({unidade}):"
        )

        self.custo.delete(0, "end")
        self.custo.insert(0, str(produto.custo))

    def adicionar_item(self):
        produto = self.produtos.get(self.combo_produto.get())

        if produto is None:
            messagebox.showwarning(
                "Atenção",
                "Selecione um produto."
            )
            return

        try:
            quantidade = Decimal(
                self.quantidade.get().replace(",", ".")
            )

            custo = Decimal(
                self.custo.get().replace(",", ".")
            )

            if (
                not quantidade.is_finite()
                or not custo.is_finite()
                or quantidade <= 0
                or custo < 0
            ):
                raise ValueError

        except (InvalidOperation, ValueError):
            messagebox.showerror(
                "Dados inválidos",
                "Informe uma quantidade válida e um custo não negativo."
            )
            return

        if produto.id in self.itens:
            messagebox.showwarning(
                "Atenção",
                "Esse produto já foi adicionado à compra."
            )
            return

        validade = self.validade.get().strip() or None
        lote = self.lote.get().strip() or None
        unidade = getattr(produto, "unidade_medida", "UN") or "UN"

        subtotal = quantidade * custo

        item = {
            "produto_id": produto.id,
            "quantidade": quantidade,
            "custo_unitario": custo,
            "validade": validade,
            "codigo_lote": lote
        }

        self.itens[produto.id] = item

        self.tree.insert(
            "",
            "end",
            iid=str(produto.id),
            values=(
                produto.nome,
                f"{quantidade} {unidade}",
                f"R$ {custo:.2f}",
                validade or "-",
                lote or "-",
                f"R$ {subtotal:.2f}"
            )
        )

        self.atualizar_total()
        self.limpar_campos_produto()

    def remover_item(self):
        selecionados = self.tree.selection()

        if not selecionados:
            return

        for iid in selecionados:
            produto_id = int(iid)
            self.itens.pop(produto_id, None)
            self.tree.delete(iid)

        self.atualizar_total()

    def atualizar_total(self):
        total = sum(
            (
                item["quantidade"] * item["custo_unitario"]
                for item in self.itens.values()
            ),
            Decimal("0")
        )

        self.total_label.config(
            text=f"Total da compra: R$ {total:.2f}"
        )

    def limpar_campos_produto(self):
        self.combo_produto.set("")
        self.label_quantidade.config(text="Quantidade:")
        self.quantidade.delete(0, "end")
        self.custo.delete(0, "end")
        self.lote.delete(0, "end")
        self.validade.delete(0, "end")

    def limpar_compra(self):
        self.itens.clear()

        for item in self.tree.get_children():
            self.tree.delete(item)

        self.numero_nota.delete(0, "end")
        self.observacoes.delete(0, "end")

        self.limpar_campos_produto()
        self.atualizar_total()

    def registrar_compra(self):
        nome_distribuidora = self.combo_distribuidora.get()
        distribuidora_id = self.distribuidoras.get(nome_distribuidora)

        if not distribuidora_id:
            messagebox.showwarning(
                "Atenção",
                "Cadastre ou selecione uma distribuidora."
            )
            return

        if not self.itens:
            messagebox.showwarning(
                "Atenção",
                "Adicione pelo menos um produto."
            )
            return

        try:
            compra_id = compra_service.registrar(
                distribuidora_id=distribuidora_id,
                numero_nota=self.numero_nota.get(),
                itens=list(self.itens.values()),
                observacoes=self.observacoes.get()
            )

            messagebox.showinfo(
                "Compra registrada",
                f"Compra registrada com sucesso!\n"
                f"Número da compra: {compra_id}"
            )

            self.limpar_compra()
            self.carregar_produtos()

        except Exception as erro:
            messagebox.showerror(
                "Erro ao registrar compra",
                str(erro)
            )
