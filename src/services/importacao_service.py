"""Importa os dados que já existem (cadernos/planilhas) para o sistema.

Salve a planilha do Excel como "CSV (separado por ponto e vírgula)".

  python -m src.services.importacao_service produtos produtos.csv
     colunas: nome;preco;estoque;estoque_minimo  (opcionais: codigo_barras;marca)

  python -m src.services.importacao_service clientes clientes.csv
     colunas: nome;telefone;limite_fiado;saldo_devedor
     (saldo_devedor = quanto o cliente já deve hoje; opcional)
"""
import csv
import sys
from decimal import Decimal

from src.models.cliente import Cliente
from src.models.produto import Produto
from src.repositories import cliente_repository, produto_repository
from src.repositories.conexao import ErroNegocio


def _dec(txt):
    t = (txt or "0").strip()
    if "," in t:
        t = t.replace(".", "").replace(",", ".")
    return Decimal(t or "0")


def ler_csv(caminho):
    with open(caminho, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f, delimiter=";"))


def importar_produtos(linhas):
    for r in linhas:
        produto_repository.salvar(Produto(
            None, r["nome"].strip(), _dec(r["preco"]),
            int(r.get("estoque") or 0), int(r.get("estoque_minimo") or 0),
            codigo_barras=(r.get("codigo_barras") or "").strip() or None,
            marca=(r.get("marca") or "").strip() or None))


def importar_clientes(linhas):
    for r in linhas:
        nome = r["nome"].strip()
        cliente_repository.salvar(Cliente(
            None, nome, (r.get("telefone") or "").strip(),
            _dec(r.get("limite_fiado"))))
        saldo = _dec(r.get("saldo_devedor"))
        if saldo > 0:
            cliente_repository.definir_saldo_inicial(nome, saldo)


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("produtos", "clientes"):
        print(__doc__)
        raise SystemExit(1)
    dados = ler_csv(sys.argv[2])
    try:
        (importar_produtos if sys.argv[1] == "produtos" else importar_clientes)(dados)
    except (ErroNegocio, KeyError, ValueError) as e:
        print("ERRO:", e)
        raise SystemExit(1)
    print(f"{len(dados)} linha(s) importada(s).")
