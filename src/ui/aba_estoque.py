
import tkinter as tk
from tkinter import ttk

from src.repositories import produto_repository, compra_repository
from src.services.formatacao import moeda
from src.ui.componentes import Aba, criar_tree, inserir, limpar, seguro


def formatar_quantidade(valor):
    return f"{valor:g}"


class EstoqueAba(Aba):
    def __init__(self, mestre):
        super().__init__(mestre)

        self.v_busca = tk.StringVar()
        self.v_baixo = tk.BooleanVar(value=False)
        self.v_filtro_validade = tk.StringVar(value="todos")
        self.v_busca_lote = tk.StringVar()

        abas = ttk.Notebook(self)
        abas.pack(fill="both", expand=True)

        self.aba_estoque = ttk.Frame(abas, padding=10)
        self.aba_validade = ttk.Frame(abas, padding=10)

        abas.add(self.aba_estoque, text="Estoque geral")
        abas.add(self.aba_validade, text="Validade dos lotes")

        self._montar_estoque()
        self._montar_validade()

    def _montar_estoque(self):
        topo = ttk.Frame(self.aba_estoque)
        topo.pack(fill="x", pady=(0, 10))

        ttk.Label(
            topo,
            text="Buscar:",
            style="Suave.TLabel"
        ).pack(side="left")

        entrada = ttk.Entry(
            topo,
            textvariable=self.v_busca,
            width=32
        )
        entrada.pack(side="left", padx=8)
        entrada.bind(
            "<KeyRelease>",
            lambda ev: self.carregar_estoque()
        )

        ttk.Checkbutton(
            topo,
            text="Mostrar só estoque baixo",
            variable=self.v_baixo,
            command=self.carregar_estoque
        ).pack(side="left", padx=14)

        quadro, self.tree = criar_tree(
            self.aba_estoque,
            [
                ("nome", "Produto", 280, "w"),
                ("preco", "Preço", 100, "e"),
                ("estoque", "Estoque", 120, "center"),
                ("min", "Mínimo", 120, "center"),
                ("sit", "Situação", 130, "center")
            ],
            altura=18
        )
        quadro.pack(fill="both", expand=True)

        self.lb = ttk.Label(
            self.aba_estoque,
            text="",
            style="Suave.TLabel"
        )
        self.lb.pack(anchor="w", pady=(8, 0))

    def _montar_validade(self):
        topo = ttk.Frame(self.aba_validade)
        topo.pack(fill="x", pady=(0, 10))

        ttk.Label(
            topo,
            text="Buscar produto ou lote:",
            style="Suave.TLabel"
        ).pack(side="left")

        entrada = ttk.Entry(
            topo,
            textvariable=self.v_busca_lote,
            width=28
        )
        entrada.pack(side="left", padx=8)
        entrada.bind(
            "<KeyRelease>",
            lambda ev: self.carregar_lotes()
        )

        ttk.Label(
            topo,
            text="Situação:",
            style="Suave.TLabel"
        ).pack(side="left", padx=(12, 4))

        filtro = ttk.Combobox(
            topo,
            textvariable=self.v_filtro_validade,
            state="readonly",
            width=25,
            values=[
                "todos",
                "vencidos",
                "proximos",
                "validos",
                "sem_validade"
            ]
        )
        filtro.pack(side="left")
        filtro.bind(
            "<<ComboboxSelected>>",
            lambda ev: self.carregar_lotes()
        )

        quadro, self.tree_lotes = criar_tree(
            self.aba_validade,
            [
                ("produto", "Produto", 220, "w"),
                ("lote", "Código do lote", 130, "center"),
                ("quantidade", "Quantidade disponível", 150, "center"),
                ("validade", "Validade", 110, "center"),
                ("situacao", "Situação", 210, "center")
            ],
            altura=18
        )
        quadro.pack(fill="both", expand=True)

        self.lb_lotes = ttk.Label(
            self.aba_validade,
            text="",
            style="Suave.TLabel"
        )
        self.lb_lotes.pack(anchor="w", pady=(8, 0))

    @seguro
    def atualizar(self):
        self.carregar_estoque()
        self.carregar_lotes()

    @seguro
    def carregar_estoque(self):
        limpar(self.tree)

        produtos = produto_repository.listar(
            self.v_busca.get().strip(),
            self.v_baixo.get()
        )

        baixos = 0

        for p in produtos:
            unidade = getattr(p, "unidade_medida", "UN") or "UN"

            if p.situacao != "OK":
                baixos += 1

            inserir(
                self.tree,
                (
                    p.nome,
                    moeda(p.preco),
                    f"{formatar_quantidade(p.estoque)} {unidade}",
                    f"{formatar_quantidade(p.estoque_minimo)} {unidade}",
                    p.situacao
                ),
                alerta=p.situacao != "OK"
            )

        self.lb.config(
            text=f"{len(produtos)} produto(s) listado(s) — "
                 f"{baixos} com estoque baixo ou zerado."
        )

    @seguro
    def carregar_lotes(self):
        limpar(self.tree_lotes)

        lotes = compra_repository.listar_lotes(
            situacao=self.v_filtro_validade.get(),
            busca=self.v_busca_lote.get().strip()
        )

        vencidos = 0
        proximos = 0

        for lote in lotes:
            situacao = lote["situacao"]

            if situacao == "VENCIDO":
                vencidos += 1

            if situacao == "PRÓXIMO DO VENCIMENTO":
                proximos += 1

            validade = lote["validade"]

            if validade:
                validade = validade.strftime("%d/%m/%Y")
            else:
                validade = "Não informada"

            unidade = lote.get("unidade_medida") or "UN"

            inserir(
                self.tree_lotes,
                (
                    lote["produto"],
                    lote["codigo_lote"] or "—",
                    f'{formatar_quantidade(lote["quantidade_disponivel"])} {unidade}',
                    validade,
                    situacao
                ),
                alerta=situacao == "VENCIDO"
            )

        self.lb_lotes.config(
            text=f"{len(lotes)} lote(s) listado(s) — "
                 f"{vencidos} vencido(s) e "
                 f"{proximos} próximo(s) do vencimento."
        )
