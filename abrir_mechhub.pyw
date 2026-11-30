"""Abre o MechHub com dois cliques (sem janela preta).

1. Se o servidor ainda não estiver ligado, liga-o em segundo plano.
2. Abre o navegador em http://127.0.0.1:5000.

Se o servidor não conseguir ligar (ambiente .venv ausente, biblioteca faltando,
Python antigo...), abre o iniciar.bat, que conserta o ambiente e mostra o erro
numa janela em vez de falhar em silêncio. O motivo também fica registrado em
instance/servidor.log.

O atalho "MechHub" da Área de Trabalho e do Menu Iniciar aponta para este
arquivo (crie-o com: python criar_atalho.py). O servidor fica ligado até o
computador ser desligado; para desligá-lo antes, use parar_mechhub.pyw.
"""
import os
import socket
import subprocess
import time
import webbrowser
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOST, PORT = "127.0.0.1", 5000
URL = f"http://{HOST}:{PORT}"


def server_running() -> bool:
    with socket.socket() as sock:
        sock.settimeout(0.3)
        return sock.connect_ex((HOST, PORT)) == 0


def start_server() -> bool:
    """Liga o servidor sem janela. Devolve True se ele respondeu em até 60 s."""
    pythonw = HERE / ".venv" / "Scripts" / "pythonw.exe"
    if not pythonw.exists():
        return False
    (HERE / "instance").mkdir(exist_ok=True)
    log = open(HERE / "instance" / "servidor.log", "a", encoding="utf-8")
    flags = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NO_WINDOW", 0)
    proc = subprocess.Popen([str(pythonw), str(HERE / "run.py")], cwd=HERE, stdout=log, stderr=log,
                            stdin=subprocess.DEVNULL, creationflags=flags)
    for _ in range(240):
        if server_running():
            return True
        if proc.poll() is not None:  # o processo terminou: deu erro ao ligar
            return False
        time.sleep(0.25)
    return False


if __name__ == "__main__":
    if server_running() or start_server():
        webbrowser.open(URL)
    else:
        os.startfile(HERE / "iniciar.bat")
