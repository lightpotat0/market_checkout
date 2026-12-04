"""Janela principal do sistema (Tkinter): barra lateral + páginas."""
import os
import sys
import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk

from src.repositories import conexao
from src.services import backup_service
from src.ui import tema
from src.ui.aba_clientes import ClientesAba
from src.ui.aba_contas import ContasAba
from src.ui.aba_estoque import EstoqueAba
from src.ui.aba_inicio import InicioAba
from src.ui.aba_produtos import ProdutosAba
from src.ui.aba_relatorios import RelatoriosAba
from src.ui.aba_venda import VendaAba
from src.ui.tema import COR, fonte
from src.ui.aba_compras import ComprasAba
from src.ui.aba_distribuidoras import DistribuidorasAba

PASTA_ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
         "agosto", "setembro", "outubro", "novembro", "dezembro"]
DIAS = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira",
        "sexta-feira", "sábado", "domingo"]


class ItemMenu(tk.Frame):
    """Botão da barra lateral, com faixa verde quando selecionado."""

    def __init__(self, pai, texto, comando):
        super().__init__(pai, bg=COR["lateral"], cursor="hand2")
        self.ativo = False
        self.barra = tk.Frame(self, width=4, bg=COR["lateral"])
        self.barra.pack(side="left", fill="y")
        self.rotulo = tk.Label(self, text=texto, anchor="w", bg=COR["lateral"],
                               fg="#D1FAE5", font=fonte(11), padx=18, pady=11)
        self.rotulo.pack(side="left", fill="x", expand=True)
        for w in (self, self.rotulo, self.barra):
            w.bind("<Button-1>", lambda ev: comando())
            w.bind("<Enter>", lambda ev: self._cor(True))
            w.bind("<Leave>", lambda ev: self._cor(False))

    def _cor(self, hover):
        if self.ativo:
            fundo = COR["lateral_ativo"]
        else:
            fundo = COR["lateral_hover"] if hover else COR["lateral"]
        self.config(bg=fundo)
        self.rotulo.config(bg=fundo)
        self.barra.config(bg=COR["destaque"] if self.ativo else fundo)

    def definir_ativo(self, ativo):
        self.ativo = ativo
        self.rotulo.config(font=fonte(11, ativo), fg="white" if ativo else "#D1FAE5")
        self._cor(False)


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Mercadinho Vaz — CAIXA REGISTRADORA")
        self.geometry("1180x720")
        self.minsize(1100, 660)
        tema.aplicar(self)
        self._icone = self._carregar_imagem("icone.png")
        if self._icone:
            self.iconphoto(True, self._icone)
        self.itens, self.paginas, self.titulos = {}, {}, {}
        self.atual = None
        self._montar_lateral()
        self._montar_principal()
        self.after(100, lambda: self.mostrar("Início"))

    def _carregar_imagem(self, nome, reduzir=1):
        try:
            img = tk.PhotoImage(file=os.path.join(PASTA_ASSETS, nome))
            return img.subsample(reduzir) if reduzir > 1 else img
        except tk.TclError:
            return None

    def _montar_lateral(self):
        lateral = tk.Frame(self, bg=COR["lateral"], width=230)
        lateral.pack(side="left", fill="y")
        lateral.pack_propagate(False)

        marca = tk.Frame(lateral, bg=COR["lateral"])
        marca.pack(fill="x", padx=18, pady=(22, 18))
        self._logo = self._carregar_imagem("icone.png", 5)
        if self._logo:
            tk.Label(marca, image=self._logo, bg=COR["lateral"]).pack(side="left")
        textos = tk.Frame(marca, bg=COR["lateral"])
        textos.pack(side="left", padx=10)
        tk.Label(textos, text="Mercadinho Vaz", bg=COR["lateral"], fg="white",
                 font=fonte(10, True)).pack(anchor="w")
        tk.Label(textos, text="Caixa Registradora", bg=COR["lateral"], fg="#FACC15",
                 font=fonte(9)).pack(anchor="w")

        self.menu = tk.Frame(lateral, bg=COR["lateral"])
        self.menu.pack(fill="x", pady=(6, 0))

        rodape = tk.Frame(lateral, bg=COR["lateral"])
        rodape.pack(side="bottom", fill="x", pady=14)
        ItemMenu(rodape, "Fazer backup", self.backup).pack(fill="x")
        ItemMenu(rodape, "Sair", self.destroy).pack(fill="x")

    def _montar_principal(self):
        principal = ttk.Frame(self)
        principal.pack(side="right", fill="both", expand=True)

        cab = ttk.Frame(principal, padding=(24, 18, 24, 0))
        cab.pack(fill="x")
        self.lb_titulo = ttk.Label(cab, text="", style="Titulo.TLabel")
        self.lb_titulo.pack(side="left")
        hoje = date.today()
        ttk.Label(cab, style="Suave.TLabel",
                  text=f"{DIAS[hoje.weekday()]}, {hoje.day} de "
                       f"{MESES[hoje.month - 1]} de {hoje.year}").pack(side="right")

        self.conteudo = ttk.Frame(principal)
        self.conteudo.pack(fill="both", expand=True)
        self.conteudo.rowconfigure(0, weight=1)
        self.conteudo.columnconfigure(0, weight=1)

        paginas = [
            ("Início", "Visão geral do mercado", lambda m: InicioAba(m, self.mostrar)),
            ("Venda", "Registrar uma venda", VendaAba),
            ("Produtos", "Cadastro de produtos", ProdutosAba),
            ("Estoque", "Consulta de estoque", EstoqueAba),
            ("Compras", "Registrar compras de distribuidoras", ComprasAba),
            ("Distribuidoras", "Cadastro de fornecedores", DistribuidorasAba),
            ("Clientes", "Cadastro de clientes", ClientesAba),
            ("Contas (fiado)", "Contas dos clientes", ContasAba),
            ("Relatórios", "Relatórios do mercado", RelatoriosAba),
        ]
        for nome, _desc, criar in paginas:
            pagina = criar(self.conteudo)
            pagina.grid(row=0, column=0, sticky="nsew")
            self.paginas[nome] = pagina
            item = ItemMenu(self.menu, nome, lambda n=nome: self.mostrar(n))
            item.pack(fill="x")
            self.itens[nome] = item

    def mostrar(self, nome):
        if self.atual:
            self.itens[self.atual].definir_ativo(False)
        self.atual = nome
        self.itens[nome].definir_ativo(True)
        self.lb_titulo.config(text=nome)
        pagina = self.paginas[nome]
        pagina.tkraise()
        pagina.atualizar()

    def backup(self):
        try:
            arquivo = backup_service.fazer_backup()
            messagebox.showinfo("Backup", f"Backup salvo em:\n{arquivo}")
        except Exception as e:  # mysqldump ausente, senha errada etc.
            messagebox.showerror("Backup", f"Não foi possível fazer o backup.\n\n{e}")


def main():
    if sys.platform == "win32":
        try:  # faz o ícone aparecer na barra de tarefas do Windows
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
                "mercado.estoque.fiado")
        except Exception:
            pass
    try:
        conexao.testar()
        conexao.migrar()   # acrescenta colunas novas, se o banco for antigo
    except conexao.ErroNegocio as e:
        raiz = tk.Tk()
        raiz.withdraw()
        messagebox.showerror(
            "Banco de dados",
            f"{e}\n\nSe for a primeira vez, rode o arquivo "
            "database/schema.sql e confira a senha no config.ini.")
        raiz.destroy()
        return
    App().mainloop()
