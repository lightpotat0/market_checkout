
"""Janela de cadastro/edição de produto, com leitura de código de barras."""
import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from src.models.produto import Produto
from src.repositories import produto_repository
from src.repositories.conexao import ErroNegocio
from src.services import catalogo_service, foto_service
from src.services.validacao import (
    ler_codigo_barras,
    ler_decimal,
    ler_quantidade
)
from src.ui import imagens
from src.ui.tema import COR

TAM_PREVIA = (200, 200)
DICA = "Passe o leitor no código de barras (ou digite e tecle Enter)."

UNIDADES = ["UN", "KG", "G", "L", "ML", "M"]


class DialogoProduto(tk.Toplevel):
    def __init__(self, pai, produto, ao_salvar):
        super().__init__(pai)
        self.ao_salvar = ao_salvar
        self.produto = None
        self.foto_atual = None
        self.foto_nova = None
        self.foto_temp = None
        self.remover_foto = False
        self._resultado = None
        self._after_id = None
        self._img = None

        self.configure(bg=COR["fundo"])
        self.resizable(False, False)
        self.transient(pai.winfo_toplevel())
        self.protocol("WM_DELETE_WINDOW", self.fechar)
        self.bind("<Escape>", lambda ev: self.fechar())

        self.v_codigo, self.v_nome, self.v_marca = (
            tk.StringVar() for _ in range(3)
        )
        self.v_preco = tk.StringVar()
        self.v_custo = tk.StringVar()
        self.v_estoque = tk.StringVar()
        self.v_min = tk.StringVar()
        self.v_unidade = tk.StringVar(value="UN")

        self._montar()
        self._carregar(produto)

        self.update_idletasks()
        x = pai.winfo_rootx() + (
            pai.winfo_width() - self.winfo_width()
        ) // 2
        y = pai.winfo_rooty() + (
            pai.winfo_height() - self.winfo_height()
        ) // 3

        self.geometry(f"+{max(x, 0)}+{max(y, 0)}")
        self.wait_visibility()
        self.grab_set()
        self.ent_codigo.focus_set()

    def _montar(self):
        corpo = ttk.Frame(self, padding=22)
        corpo.pack()

        form = ttk.Frame(corpo)
        form.grid(row=0, column=0, sticky="n")

        ttk.Label(
            form,
            text="Código de barras",
            style="Suave.TLabel"
        ).grid(row=0, column=0, sticky="w")

        linha = ttk.Frame(form)
        linha.grid(row=1, column=0, sticky="w")

        self.ent_codigo = ttk.Entry(
            linha,
            textvariable=self.v_codigo,
            width=26
        )
        self.ent_codigo.pack(side="left")
        self.ent_codigo.bind("<Return>", self.ao_codigo)

        self.bt_buscar = ttk.Button(
            linha,
            text="Buscar dados",
            command=self.ao_codigo
        )
        self.bt_buscar.pack(side="left", padx=(8, 0))

        self.lb_status = ttk.Label(
            form,
            text=DICA,
            style="Suave.TLabel",
            wraplength=420,
            justify="left"
        )
        self.lb_status.grid(
            row=2, column=0, sticky="w", pady=(4, 10)
        )

        ttk.Label(
            form,
            text="Nome do produto",
            style="Suave.TLabel"
        ).grid(row=3, column=0, sticky="w")

        self.ent_nome = ttk.Entry(
            form,
            textvariable=self.v_nome,
            width=48
        )
        self.ent_nome.grid(
            row=4, column=0, sticky="w", pady=(0, 10)
        )

        ttk.Label(
            form,
            text="Marca",
            style="Suave.TLabel"
        ).grid(row=5, column=0, sticky="w")

        ttk.Entry(
            form,
            textvariable=self.v_marca,
            width=48
        ).grid(row=6, column=0, sticky="w", pady=(0, 10))

        numeros = ttk.Frame(form)
        numeros.grid(row=7, column=0, sticky="w")

        campos = [
            ("Preço de venda (R$)", self.v_preco),
            ("Custo (R$)", self.v_custo),
            ("Estoque", self.v_estoque),
            ("Estoque mínimo", self.v_min)
        ]

        self.ent_preco = None

        for i, (rotulo, var) in enumerate(campos):
            ttk.Label(
                numeros,
                text=rotulo,
                style="Suave.TLabel"
            ).grid(row=0, column=i, sticky="w", padx=(0 if i == 0 else 8, 0))

            entrada = ttk.Entry(
                numeros,
                textvariable=var,
                width=13
            )
            entrada.grid(
                row=1, column=i, padx=(0 if i == 0 else 8, 0)
            )

            if i == 0:
                self.ent_preco = entrada

        ttk.Label(
            form,
            text="Unidade de medida",
            style="Suave.TLabel"
        ).grid(row=8, column=0, sticky="w", pady=(10, 2))

        self.cb_unidade = ttk.Combobox(
            form,
            textvariable=self.v_unidade,
            values=UNIDADES,
            state="readonly",
            width=12
        )
        self.cb_unidade.grid(row=9, column=0, sticky="w")

        ttk.Label(
            form,
            text="O preço e o estoque serão registrados na unidade escolhida.",
            style="Suave.TLabel"
        ).grid(row=10, column=0, sticky="w", pady=(4, 0))

        botoes = ttk.Frame(form)
        botoes.grid(row=11, column=0, sticky="w", pady=(20, 0))

        ttk.Button(
            botoes,
            text="Salvar",
            style="Primario.TButton",
            command=self.salvar
        ).pack(side="left")

        ttk.Button(
            botoes,
            text="Cancelar",
            command=self.fechar
        ).pack(side="left", padx=10)

        foto = ttk.Frame(corpo)
        foto.grid(row=0, column=1, sticky="n", padx=(26, 0))

        ttk.Label(
            foto,
            text="Foto do produto",
            style="Suave.TLabel"
        ).pack(anchor="w")

        cartao = ttk.Frame(
            foto,
            style="Cartao.TFrame",
            padding=4
        )
        cartao.pack(pady=(2, 8))

        self.lb_previa = ttk.Label(
            cartao,
            style="Cartao.TLabel",
            anchor="center",
            justify="center"
        )
        self.lb_previa.pack()

        ttk.Button(
            foto,
            text="Escolher foto…",
            command=self.escolher_foto
        ).pack(fill="x", pady=2)

        ttk.Button(
            foto,
            text="Remover foto",
            command=self.tirar_foto
        ).pack(fill="x", pady=2)

    def _carregar(self, produto):
        self._descartar_temp()
        self.produto = produto
        self.foto_atual = produto.foto if produto else None
        self.foto_nova = None
        self.remover_foto = False

        self.title("Editar produto" if produto else "Novo produto")

        if produto:
            self.v_codigo.set(produto.codigo_barras or "")
            self.v_nome.set(produto.nome)
            self.v_marca.set(produto.marca or "")
            self.v_preco.set(str(produto.preco).replace(".", ","))
            self.v_custo.set(str(produto.custo).replace(".", ","))
            self.v_estoque.set(str(produto.estoque).replace(".", ","))
            self.v_min.set(str(produto.estoque_minimo).replace(".", ","))
            self.v_unidade.set(produto.unidade_medida or "UN")
        else:
            self.v_codigo.set("")
            self.v_nome.set("")
            self.v_marca.set("")
            self.v_preco.set("")
            self.v_custo.set("")
            self.v_estoque.set("0")
            self.v_min.set("0")
            self.v_unidade.set("UN")

        self._atualizar_previa()

    def _atualizar_previa(self):
        if self.foto_nova:
            self._img = imagens.arquivo(
                self.foto_nova,
                TAM_PREVIA
            )
        elif self.foto_atual and not self.remover_foto:
            self._img = imagens.foto_produto(
                self.foto_atual,
                TAM_PREVIA
            )
        else:
            self._img = imagens.placeholder(TAM_PREVIA)

        if self._img is not None:
            self.lb_previa.config(image=self._img, text="")
        else:
            self.lb_previa.config(
                image="",
                width=24,
                text="\n\nFotos indisponíveis\n"
                     "Instale o Pillow:\npip install Pillow\n\n"
            )

    def _definir_foto_nova(self, caminho, temporaria=False):
        anterior = self.foto_temp
        self.foto_nova = caminho
        self.foto_temp = caminho if temporaria else None
        self.remover_foto = False

        if anterior and anterior != caminho:
            self._apagar(anterior)

        self._atualizar_previa()

    def escolher_foto(self):
        caminho = filedialog.askopenfilename(
            parent=self,
            title="Escolher foto do produto",
            filetypes=[
                ("Imagens", "*.png *.jpg *.jpeg *.gif *.bmp *.webp"),
                ("Todos os arquivos", "*.*")
            ]
        )

        if caminho:
            self._definir_foto_nova(caminho)

    def tirar_foto(self):
        self._descartar_temp()
        self.foto_nova = None
        self.remover_foto = True
        self._atualizar_previa()

    @staticmethod
    def _apagar(caminho):
        try:
            os.remove(caminho)
        except OSError:
            pass

    def _descartar_temp(self):
        if self.foto_temp:
            if self.foto_nova == self.foto_temp:
                self.foto_nova = None

            self._apagar(self.foto_temp)
            self.foto_temp = None

    def _status(self, texto, erro=False):
        self.lb_status.config(
            text=texto,
            foreground=COR["perigo"] if erro else COR["suave"]
        )

    def ao_codigo(self, _ev=None):
        try:
            codigo = ler_codigo_barras(self.v_codigo.get())
        except ValueError as e:
            messagebox.showerror(
                "Atenção",
                str(e),
                parent=self
            )
            return "break"

        if not codigo:
            return "break"

        try:
            existente = produto_repository.buscar_por_codigo(codigo)
        except ErroNegocio as e:
            messagebox.showerror(
                "Atenção",
                str(e),
                parent=self
            )
            return "break"

        if existente and (
            self.produto is None or existente.id != self.produto.id
        ):
            if messagebox.askyesno(
                "Código já cadastrado",
                f'Este código já pertence a "{existente.nome}".\n\n'
                "Abrir esse produto para editar (por exemplo, repor estoque)?",
                parent=self
            ):
                self._carregar(existente)
                self._status("Produto carregado para edição.")
                self.ent_preco.focus_set()

            return "break"

        self._buscar_online(codigo)
        return "break"

    def _buscar_online(self, codigo):
        self.bt_buscar.state(["disabled"])
        self._status("Consultando a internet…")
        self._resultado = None

        def trabalho():
            try:
                achado = catalogo_service.buscar(codigo)
                imagem = None

                if achado and achado.imagem_url:
                    try:
                        imagem = catalogo_service.baixar_imagem(
                            achado.imagem_url
                        )
                    except catalogo_service.ErroConsulta:
                        imagem = None

                self._resultado = {
                    "achado": achado,
                    "imagem": imagem
                }

            except catalogo_service.ErroConsulta as e:
                self._resultado = {"erro": str(e)}

            except Exception as e:
                self._resultado = {
                    "erro": f"Erro inesperado na consulta: {e}"
                }

        threading.Thread(
            target=trabalho,
            daemon=True
        ).start()

        self._after_id = self.after(150, self._checar)

    def _checar(self):
        self._after_id = None

        if self._resultado is None:
            self._after_id = self.after(150, self._checar)
            return

        r, self._resultado = self._resultado, None
        self.bt_buscar.state(["!disabled"])

        if "erro" in r:
            self._status(r["erro"], erro=True)
            return

        achado = r["achado"]

        if achado is None:
            self._status(
                "Produto não encontrado na base online. "
                "Preencha o nome e os demais dados manualmente.",
                erro=True
            )
            self.ent_nome.focus_set()
            return

        if not self.v_nome.get().strip():
            self.v_nome.set(achado.nome)

        if not self.v_marca.get().strip():
            self.v_marca.set(achado.marca)

        imagem = r.get("imagem")

        if imagem:
            if self.foto_nova or (
                self.foto_atual and not self.remover_foto
            ):
                self._apagar(imagem)
            else:
                self._definir_foto_nova(
                    imagem,
                    temporaria=True
                )

        self._status(
            "Produto identificado! Confira e informe preço, custo e estoque."
        )
        self.ent_preco.focus_set()

    def salvar(self):
        gravada = None

        try:
            nome = self.v_nome.get().strip()

            if not nome:
                raise ValueError("Informe o nome do produto.")

            codigo = ler_codigo_barras(self.v_codigo.get())
            preco = ler_decimal(self.v_preco.get(), "Preço de venda")
            custo = ler_decimal(self.v_custo.get() or "0", "Custo")
            estoque = ler_quantidade(
                self.v_estoque.get() or "0",
                "Estoque"
            )
            minimo = ler_quantidade(
                self.v_min.get() or "0",
                "Estoque mínimo"
            )

            unidade = self.v_unidade.get()

            if unidade not in UNIDADES:
                raise ValueError("Selecione uma unidade de medida válida.")

            foto = self.foto_atual

            if self.foto_nova:
                gravada = foto_service.salvar(
                    self.foto_nova,
                    codigo or nome
                )
                foto = gravada

            elif self.remover_foto:
                foto = None

            produto = Produto(
                self.produto.id if self.produto else None,
                nome,
                preco,
                estoque,
                minimo,
                codigo or None,
                self.v_marca.get().strip() or None,
                foto,
                unidade,
                custo
            )

            produto_repository.salvar(produto)

        except (ValueError, RuntimeError, ErroNegocio) as e:
            if gravada:
                foto_service.remover(gravada)

            messagebox.showerror(
                "Atenção",
                str(e),
                parent=self
            )
            return

        if foto != self.foto_atual:
            foto_service.remover(self.foto_atual)

        self.fechar()
        self.ao_salvar(nome)

    def fechar(self):
        if self._after_id:
            self.after_cancel(self._after_id)
            self._after_id = None

        self._descartar_temp()
        self.grab_release()
        self.destroy()