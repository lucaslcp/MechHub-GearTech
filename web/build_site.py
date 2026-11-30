"""Monta a versão web do MechHub (GitHub Pages) na pasta _site/.

Uso:  .venv\\Scripts\\python.exe web\\build_site.py

O site é estático: index.html + shell.js carregam o Pyodide (Python no
navegador), instalam as bibliotecas e rodam o pacote mechhub (app.zip) com a
ponte web/mechhub_web.py. Para publicar, use web/publicar_site.py.
"""
import io
import json
import shutil
import subprocess
import sys
import zipfile
from datetime import datetime
from importlib.metadata import version
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
OUT = ROOT / "_site"

PYODIDE_VERSION = "314.0.7"
# Bibliotecas que já vêm compiladas no Pyodide (baixadas do CDN dele).
PYODIDE_PACKAGES = [
    "numpy", "pandas", "sqlalchemy", "pillow", "markupsafe", "jinja2", "click", "narwhals",
    "packaging", "charset-normalizer", "python-dateutil", "pytz", "tzdata", "six", "typing-extensions",
]
# Bibliotecas em Python puro que vão junto com o site, nas mesmas versões
# instaladas no .venv (as que passaram nos testes).
PURE_WHEELS = ["Flask", "Werkzeug", "itsdangerous", "blinker", "Flask-SQLAlchemy", "Flask-Login",
               "plotly", "reportlab"]
# Arquivos grandes do plotly que a versão web não usa (o plotly.min.js vai em vendor/).
PLOTLY_UNUSED = ("plotly/package_data/plotly.min.js", "plotly/package_data/widgetbundle.js",
                 "plotly/package_data/datasets/", "plotly/labextension/", "plotly-")


def slim_plotly(path: Path) -> None:
    src = zipfile.ZipFile(path)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as dst:
        for item in src.infolist():
            name = item.filename
            unused = any(name.startswith(p) for p in PLOTLY_UNUSED[:-1]) or (
                name.startswith(PLOTLY_UNUSED[-1]) and ".data/" in name)
            if not unused:
                dst.writestr(item, src.read(name))
    src.close()
    path.write_bytes(buf.getvalue())


def zip_package() -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for file in sorted((ROOT / "mechhub").rglob("*")):
            rel = file.relative_to(ROOT)
            if file.is_dir() or "__pycache__" in rel.parts or rel.parts[1] == "static":
                continue
            zf.write(file, rel.as_posix())
    return buf.getvalue()


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "wheels").mkdir(parents=True)

    for name in ("index.html", "shell.js", "mechhub_web.py"):
        shutil.copy2(WEB / name, OUT / name)
    shutil.copytree(ROOT / "mechhub" / "static", OUT / "static")
    (OUT / "app.zip").write_bytes(zip_package())

    from plotly.offline import get_plotlyjs

    (OUT / "vendor").mkdir()
    (OUT / "vendor" / "plotly.min.js").write_text(get_plotlyjs(), encoding="utf-8")

    pins = [f"{name}=={version(name)}" for name in PURE_WHEELS]
    subprocess.run([sys.executable, "-m", "pip", "download", "-q", "--no-deps", "--only-binary=:all:",
                    "--disable-pip-version-check", "-d", str(OUT / "wheels"), *pins], check=True)
    wheels = sorted(p.name for p in (OUT / "wheels").glob("*.whl"))
    for name in wheels:
        if name.startswith("plotly-"):
            slim_plotly(OUT / "wheels" / name)

    stamp = datetime.now().strftime("%Y%m%d%H%M%S")
    (OUT / "site.json").write_text(json.dumps({
        "pyodide": PYODIDE_VERSION, "packages": PYODIDE_PACKAGES, "wheels": wheels, "build": stamp,
    }, indent=2), encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")

    total = sum(f.stat().st_size for f in OUT.rglob("*") if f.is_file())
    print(f"Site montado em {OUT} ({total / 1e6:.1f} MB): {', '.join(pins)}")


if __name__ == "__main__":
    main()
