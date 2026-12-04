
"""Backup do banco de dados MySQL."""

import datetime
import os
import shutil
import subprocess

from src.repositories import conexao


PASTA_BACKUP = os.path.join(conexao.PASTA_RAIZ, "backups")
MANTER = 30

CAMINHOS_MYSQLDUMP = [
    r"C:\Program Files\MySQL\MySQL Server 8.0\bin\mysqldump.exe",
    r"C:\Program Files\MySQL\MySQL Server 8.4\bin\mysqldump.exe",
]


def localizar_mysqldump():
    """Localiza o executável do mysqldump."""

    encontrado = shutil.which("mysqldump")

    if encontrado:
        return encontrado

    for caminho in CAMINHOS_MYSQLDUMP:
        if os.path.isfile(caminho):
            return caminho

    raise RuntimeError(
        "Não foi possível localizar o mysqldump.exe."
    )


def fazer_backup():
    cfg = conexao.configuracao()

    os.makedirs(PASTA_BACKUP, exist_ok=True)

    arquivo = os.path.join(
        PASTA_BACKUP,
        f"mercado_{datetime.datetime.now():%Y-%m-%d_%H%M%S}.sql"
    )

    mysqldump = localizar_mysqldump()

    cmd = [
        mysqldump,
        f"--host={cfg['host']}",
        f"--port={cfg['port']}",
        f"--user={cfg['user']}",
        "--routines",
        "--triggers",
        "--single-transaction",
        f"--result-file={arquivo}",
        cfg["database"]
    ]

    env = dict(os.environ)

    if cfg["password"]:
        env["MYSQL_PWD"] = cfg["password"]

    try:
        subprocess.run(
            cmd,
            check=True,
            env=env,
            capture_output=True,
            text=True
        )

    except subprocess.CalledProcessError as e:
        if os.path.exists(arquivo):
            os.remove(arquivo)

        raise RuntimeError(
            e.stderr.strip() or "Falha ao executar o mysqldump."
        )

    antigos = sorted(
        f for f in os.listdir(PASTA_BACKUP)
        if f.endswith(".sql")
    )

    for nome in antigos[:-MANTER]:
        os.remove(os.path.join(PASTA_BACKUP, nome))

    return arquivo


if __name__ == "__main__":
    try:
        print("Backup salvo em:", fazer_backup())
    except RuntimeError as erro:
        print("ERRO:", erro)
        raise SystemExit(1)
