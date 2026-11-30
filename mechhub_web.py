"""Ponte entre o navegador e o MechHub na versão web (GitHub Pages).

No GitHub Pages não existe servidor Python. Por isso o site carrega o Pyodide
(Python compilado para WebAssembly) e roda o MESMO código do MechHub dentro do
navegador de quem abre a página. O shell.js chama request() para cada clique ou
formulário, e esta função entrega a requisição ao Flask pelo cliente de testes
do Werkzeug (que também guarda o cookie de login).

Diferenças em relação ao servidor normal:
- O banco SQLite fica no navegador de cada visitante (IndexedDB).
- O Python do navegador não tem OpenSSL, então as senhas usam PBKDF2 com uma
  implementação em Python puro (só nesta versão de demonstração).
"""
import hashlib
import hmac
import os


def _pbkdf2_hmac(hash_name, password, salt, iterations, dklen=None):
    """PBKDF2 (RFC 8018) em Python puro, para o Pyodide, que não tem OpenSSL."""
    if isinstance(password, str):
        password = password.encode()
    if isinstance(salt, str):
        salt = salt.encode()
    size = hashlib.new(hash_name).digest_size
    dklen = dklen or size
    key = b""
    block = 1
    while len(key) < dklen:
        u = hmac.new(password, salt + block.to_bytes(4, "big"), hash_name).digest()
        acc = int.from_bytes(u, "big")
        for _ in range(iterations - 1):
            u = hmac.new(password, u, hash_name).digest()
            acc ^= int.from_bytes(u, "big")
        key += acc.to_bytes(size, "big")
        block += 1
    return key[:dklen]


if not hasattr(hashlib, "pbkdf2_hmac"):
    hashlib.pbkdf2_hmac = _pbkdf2_hmac

import werkzeug.security as _security  # noqa: E402

_generate = _security.generate_password_hash


def _generate_password_hash(password, method="pbkdf2:sha256:2000", salt_length=16):
    return _generate(password, method="pbkdf2:sha256:2000", salt_length=salt_length)


_security.generate_password_hash = _generate_password_hash

os.environ.setdefault("MECHHUB_DATABASE_URL", "sqlite:////data/mechhub.db")
os.environ.setdefault("MECHHUB_SECRET_KEY", "mechhub-versao-web")

from mechhub import create_app  # noqa: E402

app = create_app()
_client = app.test_client()


def _host(base_url):
    return base_url.split("/")[2].split(":")[0]


def get_session(base_url):
    """Cookie de login atual, para o shell.js guardar e manter o login ao recarregar."""
    cookie = _client.get_cookie("session", domain=_host(base_url))
    return cookie.value if cookie else ""


def set_session(value, base_url):
    if value:
        _client.set_cookie("session", value, domain=_host(base_url))


def request(method, path, query="", body=b"", content_type="", base_url="http://localhost/"):
    """Executa uma requisição no Flask e devolve o que o navegador precisa mostrar."""
    options = {"method": method, "base_url": base_url, "follow_redirects": True}
    if query:
        options["query_string"] = query
    if method != "GET":
        options["data"] = body.encode() if isinstance(body, str) else bytes(body)
        options["content_type"] = content_type or "application/x-www-form-urlencoded"
    resp = _client.open(path, **options)
    req = resp.request
    final = req.path + ("?" + req.query_string.decode() if req.query_string else "")
    return {
        "status": resp.status_code,
        "mimetype": resp.mimetype or "",
        "disposition": resp.headers.get("Content-Disposition", ""),
        "final": final,
        "body": resp.get_data(),
    }
