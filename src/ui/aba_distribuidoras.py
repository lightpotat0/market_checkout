
import tkinter as tk
from tkinter import messagebox, ttk

from src.repositories import distribuidora_repository
from src.ui.componentes import Aba, criar_tree, inserir, limpar, seguro


class DistribuidorasAba(Aba):
    def __init__(self, mestre):
        super().__init__(mestre)

        self.id_atual = None
        self.dados = {}

        self.v_nome = tk.StringVar()
        self.v_cnpj = tk.StringVar()
        self.v_telefone = tk.StringVar()
        self.v_email = tk.StringVar()
        self.v_endereco = tk.StringVar()
        self.v_busca = tk.StringVar()

        form = ttk.LabelFrame(
            self,
            text=" Cadastro de distribuidora ",
            padding=12
        )
        form.pack(fill="x")

        campos = [
            ("Nome", self.v_nome, 32),
            ("CNPJ", self.v_cnpj, 22),
            ("Telefone", self.v_telefone, 18),
            ("E-mail", self.v_email, 30),
            ("Endereço", self.v_endereco, 45)
        ]

        for i, (rotulo, var, largura) in enumerate(campos):
            coluna = i % 3
            linha = (i // 3) * 2

            ttk.Label(
                form,
                text=rotulo,
                style="Suave.TLabel"
            ).grid(
                row=linha,
                column=coluna,
                sticky="w",
                padx=4
            )

            ttk.Entry(
                form,
                textvariable=var,
                width=largura
            ).grid(
                row=linha + 1,
                column=coluna,
                sticky="ew",
                padx=4,
                pady=(2, 8)
            )

        form.columnconfigure(0, weight=1)
        form.columnconfigure(1, weight=1)
        form.columnconfigure(2, weight=1)

        ttk.Label(
            form,
            text="Observações",
            style="Suave.TLabel"
        ).grid(
            row=4,
            column=0,
            sticky="w",
            padx=4
        )

        self.observacoes = tk.Text(
            form,
            height=3,
            width=50,
            wrap="word"
        )
        self.observacoes.grid(
            row=5,
            column=0,
            columnspan=3,
            sticky="ew",
            padx=4,
            pady=(2, 8)
        )

        botoes = ttk.Frame(form)
        botoes.grid(
            row=6,
            column=0,
            columnspan=3,
            sticky="w",
            pady=(8, 0)
        )

        ttk.Button(
            botoes,
            text="Salvar",
            style="Primario.TButton",
            command=self.salvar
        ).pack(side="left", padx=4)

        ttk.Button(
            botoes,
            text="Novo",
            command=self.novo
        ).pack(side="left", padx=4)

        ttk.Button(
            botoes,
            text="Desativar",
            style="Perigo.TButton",
            command=self.excluir
        ).pack(side="left", padx=4)

        busca = ttk.Frame(self)
        busca.pack(fill="x", pady=(16, 6))

        ttk.Label(
            busca,
            text="Buscar:",
            style="Suave.TLabel"
        ).pack(side="left")

        entrada_busca = ttk.Entry(
            busca,
            textvariable=self.v_busca,
            width=32
        )
        entrada_busca.pack(side="left", padx=8)

        entrada_busca.bind(
            "<KeyRelease>",
            lambda ev: self.atualizar()
        )

        quadro, self.tree = criar_tree(
            self,
            [
                ("id", "Cód.", 60, "center"),
                ("nome", "Distribuidora", 220, "w"),
                ("cnpj", "CNPJ", 150, "w"),
                ("telefone", "Telefone", 130, "w"),
                ("email", "E-mail", 200, "w"),
                ("endereco", "Endereço", 220, "w")
            ]
        )

        quadro.pack(fill="both", expand=True)

        self.tree.bind(
            "<<TreeviewSelect>>",
            self.selecionar
        )

    @seguro
    def atualizar(self):
        limpar(self.tree)
        self.dados = {}

        distribuidoras = distribuidora_repository.listar(
            self.v_busca.get().strip()
        )

        for d in distribuidoras:
            iid = str(d["id"])
            self.dados[iid] = d

            inserir(
                self.tree,
                (
                    d["id"],
                    d["nome"],
                    d.get("cnpj") or "",
                    d.get("telefone") or "",
                    d.get("email") or "",
                    d.get("endereco") or ""
                ),
                iid=iid
            )

    def novo(self):
        self.id_atual = None

        for var in (
            self.v_nome,
            self.v_cnpj,
            self.v_telefone,
            self.v_email,
            self.v_endereco
        ):
            var.set("")

        self.observacoes.delete("1.0", "end")
        self.tree.selection_remove(
            self.tree.selection()
        )

    def selecionar(self, evento=None):
        selecionados = self.tree.selection()

        if not selecionados:
            return

        d = self.dados[selecionados[0]]

        self.id_atual = d["id"]

        self.v_nome.set(d["nome"] or "")
        self.v_cnpj.set(d.get("cnpj") or "")
        self.v_telefone.set(d.get("telefone") or "")
        self.v_email.set(d.get("email") or "")
        self.v_endereco.set(d.get("endereco") or "")

        self.observacoes.delete("1.0", "end")
        self.observacoes.insert(
            "1.0",
            d.get("observacoes") or ""
        )

    @seguro
    def salvar(self):
        nome = self.v_nome.get().strip()

        if not nome:
            raise ValueError(
                "Informe o nome da distribuidora."
            )

        distribuidora_repository.salvar(
            nome=nome,
            cnpj=self.v_cnpj.get(),
            telefone=self.v_telefone.get(),
            email=self.v_email.get(),
            endereco=self.v_endereco.get(),
            observacoes=self.observacoes.get(
                "1.0",
                "end"
            ).strip(),
            distribuidora_id=self.id_atual
        )

        messagebox.showinfo(
            "Sucesso",
            "Distribuidora salva com sucesso."
        )

        self.novo()
        self.atualizar()

    @seguro
    def excluir(self):
        if self.id_atual is None:
            raise ValueError(
                "Selecione uma distribuidora na lista."
            )

        confirmar = messagebox.askyesno(
            "Desativar distribuidora",
            "Deseja desativar esta distribuidora?\n\n"
            "O histórico das compras será preservado."
        )

        if confirmar:
            distribuidora_repository.excluir(
                self.id_atual
            )

            messagebox.showinfo(
                "Sucesso",
                "Distribuidora desativada."
            )

            self.novo()
            self.atualizar()
