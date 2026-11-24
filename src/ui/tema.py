"""Cores, fontes e estilos (visual moderno) para todo o sistema."""
import tkinter.font as tkfont
from tkinter import ttk

COR = {
    "fundo": "#F3F6F4",
    "superficie": "#FFFFFF",
    "lateral": "#0B3B2E",
    "lateral_hover": "#14523F",
    "lateral_ativo": "#1B6B52",
    "destaque": "#4ADE80",
    "primaria": "#16A34A",
    "primaria_hover": "#15803D",
    "perigo": "#DC2626",
    "perigo_hover": "#B91C1C",
    "texto": "#1F2937",
    "suave": "#6B7280",
    "borda": "#D9E2DC",
    "zebra": "#F7FAF8",
    "selecao": "#D1FAE5",
    "cabecalho_tabela": "#E8F0EB",
    "botao": "#E5EBE7",
    "botao_hover": "#D4DDD7",
}

FONTE = "TkDefaultFont"


def fonte(tamanho=10, negrito=False):
    return (FONTE, tamanho, "bold") if negrito else (FONTE, tamanho)


def aplicar(raiz):
    """Configura os estilos ttk. Chamar uma vez, logo após criar a janela."""
    global FONTE
    familias = set(tkfont.families(raiz))
    FONTE = next((f for f in ("Segoe UI", "Helvetica Neue", "Ubuntu", "DejaVu Sans")
                  if f in familias), "TkDefaultFont")
    c = COR
    raiz.configure(bg=c["fundo"])
    raiz.option_add("*Font", (FONTE, 10))
    raiz.option_add("*TCombobox*Listbox.font", (FONTE, 10))
    raiz.option_add("*TCombobox*Listbox.selectBackground", c["primaria"])

    e = ttk.Style(raiz)
    e.theme_use("clam")
    e.configure(".", background=c["fundo"], foreground=c["texto"], font=(FONTE, 10),
                bordercolor=c["borda"], lightcolor=c["borda"], darkcolor=c["borda"],
                focuscolor=c["fundo"], troughcolor=c["fundo"])

    # Quadros e textos
    e.configure("TFrame", background=c["fundo"])
    e.configure("Cartao.TFrame", background=c["superficie"], relief="solid",
                borderwidth=1, bordercolor=c["borda"])
    e.configure("TLabel", background=c["fundo"], foreground=c["texto"])
    e.configure("Titulo.TLabel", font=(FONTE, 20, "bold"))
    e.configure("Suave.TLabel", foreground=c["suave"])
    e.configure("Cartao.TLabel", background=c["superficie"])
    e.configure("CartaoSuave.TLabel", background=c["superficie"],
                foreground=c["suave"], font=(FONTE, 10))
    e.configure("KPI.TLabel", background=c["superficie"], font=(FONTE, 22, "bold"),
                foreground=c["primaria"])
    e.configure("KPIAlerta.TLabel", background=c["superficie"],
                font=(FONTE, 22, "bold"), foreground=c["perigo"])
    e.configure("Total.TLabel", font=(FONTE, 22, "bold"), foreground=c["primaria"])
    e.configure("TLabelframe", background=c["fundo"], relief="solid", borderwidth=1,
                bordercolor=c["borda"])
    e.configure("TLabelframe.Label", background=c["fundo"], foreground=c["primaria"],
                font=(FONTE, 10, "bold"))

    # Campos
    e.configure("TEntry", fieldbackground=c["superficie"], padding=6,
                bordercolor=c["borda"], lightcolor=c["superficie"],
                darkcolor=c["superficie"])
    e.map("TEntry", bordercolor=[("focus", c["primaria"])],
          lightcolor=[("focus", c["primaria"])], darkcolor=[("focus", c["primaria"])])
    e.configure("TCombobox", fieldbackground=c["superficie"], background=c["botao"],
                arrowcolor=c["texto"], padding=5, bordercolor=c["borda"],
                lightcolor=c["superficie"], darkcolor=c["superficie"])
    e.map("TCombobox", fieldbackground=[("readonly", c["superficie"])],
          selectbackground=[("readonly", c["superficie"])],
          selectforeground=[("readonly", c["texto"])],
          bordercolor=[("focus", c["primaria"])])

    # Botões
    base = dict(padding=(16, 8), relief="flat", borderwidth=0, font=(FONTE, 10, "bold"))
    e.configure("TButton", background=c["botao"], foreground=c["texto"], **base)
    e.map("TButton", background=[("active", c["botao_hover"]), ("pressed", c["botao_hover"])])
    e.configure("Primario.TButton", background=c["primaria"], foreground="white", **base)
    e.map("Primario.TButton", background=[("active", c["primaria_hover"]),
                                          ("pressed", c["primaria_hover"])])
    e.configure("Perigo.TButton", background=c["perigo"], foreground="white", **base)
    e.map("Perigo.TButton", background=[("active", c["perigo_hover"]),
                                        ("pressed", c["perigo_hover"])])

    e.configure("TCheckbutton", background=c["fundo"], focuscolor=c["fundo"])
    e.map("TCheckbutton", background=[("active", c["fundo"])],
          indicatorcolor=[("selected", c["primaria"]), ("!selected", c["superficie"])])
    e.configure("TRadiobutton", background=c["fundo"], focuscolor=c["fundo"])
    e.map("TRadiobutton", background=[("active", c["fundo"])],
          indicatorcolor=[("selected", c["primaria"]), ("!selected", c["superficie"])])

    # Tabelas
    e.configure("Treeview", background=c["superficie"], fieldbackground=c["superficie"],
                foreground=c["texto"], rowheight=32, borderwidth=1,
                bordercolor=c["borda"], font=(FONTE, 10))
    e.map("Treeview", background=[("selected", c["selecao"])],
          foreground=[("selected", c["texto"])])
    e.configure("Treeview.Heading", background=c["cabecalho_tabela"],
                foreground=c["texto"], font=(FONTE, 10, "bold"), relief="flat",
                padding=(8, 8), borderwidth=0)
    e.map("Treeview.Heading", background=[("active", c["cabecalho_tabela"])])

    e.configure("Vertical.TScrollbar", background="#C5D1CA", troughcolor=c["fundo"],
                borderwidth=0, arrowsize=14, relief="flat")
    e.map("Vertical.TScrollbar", background=[("active", "#A9B8AF")])
