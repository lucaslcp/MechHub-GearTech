"""Monta e publica a versão web no GitHub Pages (branch gh-pages).

Uso:  .venv\\Scripts\\python.exe web\\publicar_site.py

Depois de alguns minutos o site fica em https://<usuário>.github.io/MechHub-GearTech/
"""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_site  # noqa: E402

ROOT = build_site.ROOT
SITE = build_site.OUT


def git(*args, cwd=ROOT) -> str:
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True,
                          text=True, encoding="utf-8").stdout.strip()


def main() -> None:
    build_site.main()
    origin = git("remote", "get-url", "origin")
    name = git("config", "user.name")
    email = git("config", "user.email")
    commit = git("rev-parse", "--short", "HEAD")
    git("init", "-q", "-b", "gh-pages", cwd=SITE)
    git("add", "-A", cwd=SITE)
    git("-c", f"user.name={name}", "-c", f"user.email={email}", "commit", "-q",
        "-m", f"Site do MechHub (gerado de {commit})", cwd=SITE)
    git("push", "-q", "--force", origin, "gh-pages", cwd=SITE)
    print("Publicado na branch gh-pages. O GitHub Pages atualiza em 1 ou 2 minutos.")


if __name__ == "__main__":
    main()
