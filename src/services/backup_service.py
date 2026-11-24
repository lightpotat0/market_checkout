"""Backup do banco com mysqldump.

Uso pelo terminal:  python -m src.services.backup_service
Guarda os arquivos na pasta "backups" e mantém só os 30 mais recentes.
"""
import datetime
import os
import subprocess

from src.repositories import conexao

PASTA_BACKUP = os.path.join(conexao.PASTA_RAIZ, "backups")
MANTER = 30


def fazer_backup():
    cfg = conexao.configuracao()
    os.makedirs(PASTA_BACKUP, exist_ok=True)
    arquivo = os.path.join(
        PASTA_BACKUP, f"mercado_{datetime.datetime.now():%Y-%m-%d_%H%M}.sql")
    cmd = ["mysqldump", f"--host={cfg['host']}", f"--port={cfg['port']}",
           f"--user={cfg['user']}", "--routines", "--triggers",
           "--single-transaction", f"--result-file={arquivo}", cfg["database"]]
    env = dict(os.environ)
    if cfg["password"]:
        env["MYSQL_PWD"] = cfg["password"]   # evita a senha na linha de comando
    try:
        subprocess.run(cmd, check=True, env=env, capture_output=True, text=True)
    except FileNotFoundError:
        raise RuntimeError("O programa mysqldump não foi encontrado. Adicione a "
                           "pasta bin do MySQL ao PATH do Windows.")
    except subprocess.CalledProcessError as e:
        if os.path.exists(arquivo):
            os.remove(arquivo)
        raise RuntimeError(e.stderr.strip() or "Falha ao executar o mysqldump.")

    antigos = sorted(f for f in os.listdir(PASTA_BACKUP) if f.endswith(".sql"))
    for nome in antigos[:-MANTER]:
        os.remove(os.path.join(PASTA_BACKUP, nome))
    return arquivo


if __name__ == "__main__":
    try:
        print("Backup salvo em:", fazer_backup())
    except RuntimeError as erro:
        print("ERRO:", erro)
        raise SystemExit(1)
