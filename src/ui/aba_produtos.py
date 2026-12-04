
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from src.repositories import produto_repository
from src.services import foto_service
from src.services.formatacao import moeda
from src.ui.componentes import Aba, criar_tree, inserir, limpar, seguro
from src.ui.dialogo_produto import DialogoProduto
from src.ui.painel_produto import PainelProduto


class ProdutosAba(Aba):
    """Lista de produtos à esquerda; foto e detalhes do selecionado à direita."""

    def __init__(self, mestre):
        super().__init__(mestre)
        self.id_atual = None
        self.dados = {}
        self.v_busca = tk.StringVar()

        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        esquerda = ttk.Frame(self)
        esquerda.grid(row=0, column=0, sticky="nsew")

        barra = ttk.Frame(esquerda)
        barra.pack(fill="x", pady=(0, 10))

        ttk.Label(
            barra,
            text="Buscar:",
            style="Suave.TLabel"
        ).pack(side="left")

        e = ttk.Entry(
            barra,
            textvariable=self.v_busca,
            width=30
        )
        e.pack(side="left", padx=8)
        e.bind("<KeyRelease>", lambda ev: self.atualizar())

        ttk.Label(
            barra,
            text="nome, marca ou código de barras",
            style="Suave.TLabel"
        ).pack(side="left")

        ttk.Button(
            barra,
            text="+  Novo produto",
            style="Primario.TButton",
            command=self.novo
        ).pack(side="right")

        quadro, self.tree = criar_tree(
            esquerda,
            [
                ("codigo", "Código de barras", 120, "w"),
                ("nome", "Produto", 190, "w"),
                ("preco", "Preço", 85, "e"),
                ("custo", "Custo", 85, "e"),
                ("estoque", "Estoque", 100, "center")
            ],
            altura=16
        )

        quadro.pack(fill="both", expand=True)

        self.tree.bind(
            "<<TreeviewSelect>>",
            self.selecionar
        )
        self.tree.bind(
            "<Double-1>",
            lambda ev: self.editar()
        )

        self.painel = PainelProduto(
            self,
            self.editar,
            self.trocar_foto,
            self.excluir
        )
        self.painel.grid(
            row=0,
            column=1,
            sticky="ns",
            padx=(16, 0)
        )

    @seguro
    def atualizar(self, manter=None):
        alvo = manter or self.id_atual

        limpar(self.tree)
        self.dados = {}

        for p in produto_repository.listar(
            self.v_busca.get().strip()
        ):
            iid = str(p.id)
            self.dados[iid] = p

            inserir(
                self.tree,
                (
                    p.codigo_barras or "—",
                    p.nome,
                    moeda(p.preco),
                    moeda(p.custo),
                    f"{p.estoque} {p.unidade_medida}"
                ),
                iid=iid,
                alerta=p.estoque_baixo
            )

        if alvo in self.dados:
            self.id_atual = alvo
            self.tree.selection_set(alvo)
            self.tree.see(alvo)
            self.painel.mostrar(self.dados[alvo])
        else:
            self.id_atual = None
            self.painel.mostrar(None)

    def selecionar(self, _ev=None):
        sel = self.tree.selection()

        if not sel:
            return

        self.id_atual = sel[0]
        self.painel.mostrar(self.dados[sel[0]])

    def _atual(self):
        if self.id_atual not in self.dados:
            raise ValueError("Selecione um produto na lista.")

        return self.dados[self.id_atual]

    def novo(self):
        DialogoProduto(
            self,
            None,
            self._depois_de_salvar
        )

    @seguro
    def editar(self):
        DialogoProduto(
            self,
            self._atual(),
            self._depois_de_salvar
        )

    def _depois_de_salvar(self, nome):
        """Atualiza a lista e seleciona o produto que acabou de ser salvo."""
        self.v_busca.set("")
        self.id_atual = None
        self.atualizar()

        for iid, p in self.dados.items():
            if p.nome == nome:
                self.atualizar(manter=iid)
                break

    @seguro
    def trocar_foto(self):
        p = self._atual()

        caminho = filedialog.askopenfilename(
            parent=self,
            title="Escolher foto do produto",
            filetypes=[
                ("Imagens", "*.png *.jpg *.jpeg *.gif *.bmp *.webp"),
                ("Todos os arquivos", "*.*")
            ]
        )

        if not caminho:
            return

        nova = foto_service.salvar(
            caminho,
            p.codigo_barras or p.nome
        )

        try:
            produto_repository.atualizar_foto(p.id, nova)
        except Exception:
            foto_service.remover(nova)
            raise

        foto_service.remover(p.foto)
        self.atualizar(manter=self.id_atual)

    @seguro
    def excluir(self):
        p = self._atual()

        if messagebox.askyesno(
            "Excluir",
            f'Excluir o produto "{p.nome}"?'
        ):
            produto_repository.excluir(p.id)
            foto_service.remover(p.foto)
            self.id_atual = None
            self.atualizar()
