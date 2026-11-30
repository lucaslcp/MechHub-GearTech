"""Inicia o MechHub localmente: python run.py  →  http://127.0.0.1:5000"""
import os
import socket
import threading
import time
import webbrowser

from mechhub import create_app

app = create_app()


def open_browser_when_ready(port: int) -> None:
    """Abre o navegador só quando o servidor já aceita conexões (evita a página
    "127.0.0.1 se recusou a se conectar" enquanto ele ainda está ligando)."""
    def wait_and_open() -> None:
        for _ in range(240):  # até 60 s
            with socket.socket() as sock:
                sock.settimeout(0.3)
                if sock.connect_ex(("127.0.0.1", port)) == 0:
                    webbrowser.open(f"http://127.0.0.1:{port}")
                    return
            time.sleep(0.25)

    threading.Thread(target=wait_and_open, daemon=True).start()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    if os.environ.get("MECHHUB_ABRIR_NAVEGADOR") == "1":
        open_browser_when_ready(port)
    app.run(host="127.0.0.1", port=port, debug=os.environ.get("MECHHUB_DEBUG") == "1")
