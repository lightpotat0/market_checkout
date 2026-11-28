"""Peças reutilizadas pelas telas."""
from functools import wraps
from tkinter import messagebox, ttk

from src.repositories.conexao import ErroNegocio
from src.ui.tema import COR


def seguro(func):
    """Mostra uma janela de erro em vez de fechar o programa."""
    @wraps(func)
    def interno(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except (ErroNegocio, ValueError) as e:
            messagebox.showerror("Atenção", str(e))
    return interno


def criar_tree(pai, colunas, altura=12):
    """colunas = [(id, titulo, largura, alinhamento), ...]"""
    quadro = ttk.Frame(pai)
    tree = ttk.Treeview(quadro, columns=[c[0] for c in colunas],
                        show="headings", height=altura, selectmode="browse")
    for cid, titulo, larg, anc in colunas:
        tree.heading(cid, text=titulo, anchor="w" if anc == "w" else "center")
        tree.column(cid, width=larg, anchor=anc)
    barra = ttk.Scrollbar(quadro, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=barra.set)
    tree.pack(side="left", fill="both", expand=True)
    barra.pack(side="right", fill="y")
    tree.tag_configure("impar", background=COR["zebra"])
    tree.tag_configure("alerta", foreground=COR["perigo"])
    return quadro, tree


def inserir(tree, valores, iid=None, alerta=False):
    """Insere uma linha com fundo listrado; alerta = texto vermelho."""
    faixa = "impar" if len(tree.get_children()) % 2 else "par"
    tags = (faixa, "alerta") if alerta else (faixa,)
    tree.insert("", "end", iid=iid, values=valores, tags=tags)


def limpar(tree):
    tree.delete(*tree.get_children())


def cartao_kpi(pai, rotulo, alerta=False):
    """Cartão com um número grande. Devolve (quadro, label_do_valor)."""
    quadro = ttk.Frame(pai, style="Cartao.TFrame", padding=(18, 14))
    ttk.Label(quadro, text=rotulo, style="CartaoSuave.TLabel").pack(anchor="w")
    valor = ttk.Label(quadro, text="—",
                      style="KPIAlerta.TLabel" if alerta else "KPI.TLabel")
    valor.pack(anchor="w", pady=(4, 0))
    return quadro, valor


class Aba(ttk.Frame):
    """Base de todas as telas: atualizar() é chamado ao abrir a tela."""

    def __init__(self, mestre):
        super().__init__(mestre, padding=(24, 16))

    def atualizar(self):
        pass
