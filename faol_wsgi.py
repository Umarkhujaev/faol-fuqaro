"""cPanel «Setup Python App» (Passenger) uchun kirish nuqtasi (ilova sozlamasida: faol_wsgi.py, application).

cPanel ilova yaratilganda passenger_wsgi.py ni o'z namunasiga almashtiradi, shuning uchun asosiy fayl shu.

Passenger faqat WSGI ni tushunadi, bot esa asinxron (aiogram + aiohttp). Shuning uchun har bir Passenger
jarayoni o'z ichida bitta fon oqimida asinxron serverni Unix soketida ishga tushiradi (server.serve_unix),
bu WSGI funksiya esa kelgan so'rovni shu soketga uzatadi va javobni qaytaradi.

Ilova manzili cPanel da: <domen>/faolfuqaro/api  →  so'rov yo'li …/api/… ko'rinishida uzatiladi.
"""
import asyncio
import http.client
import os
import socket
import sys
import threading

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
RUN = os.path.join(BASE, "run")
os.makedirs(RUN, exist_ok=True)
_lock = threading.Lock()
_sock = {"pid": None, "path": None}
HOP = {"connection", "keep-alive", "transfer-encoding", "te", "trailer", "upgrade", "proxy-authorization", "proxy-authenticate"}


def _start():
    """Shu jarayon uchun asinxron serverni (bir marta) ishga tushiradi."""
    with _lock:
        if _sock["pid"] == os.getpid():
            return _sock["path"]
        path = os.path.join(RUN, f"app-{os.getpid()}.sock")
        for f in os.listdir(RUN):          # o'lik jarayonlardan qolgan soketlar
            try:
                pid = int(f.split("-")[1].split(".")[0])
                os.kill(pid, 0)
            except (ValueError, IndexError, ProcessLookupError):
                try:
                    os.unlink(os.path.join(RUN, f))
                except OSError:
                    pass
            except PermissionError:
                pass
        ready = threading.Event()
        err = []

        def run():
            try:
                import server
                asyncio.run(server.serve_unix(path, ready))
            except BaseException as e:   # noqa: BLE001 — xato logga va birinchi so'rovga chiqadi
                err.append(e)
                ready.set()
                import logging
                logging.getLogger("faolfuqaro").exception("server to'xtadi")

        threading.Thread(target=run, name="faolfuqaro", daemon=True).start()
        ready.wait(60)
        if err:
            raise RuntimeError(f"Server ishga tushmadi: {err[0]!r}")
        _sock.update(pid=os.getpid(), path=path)
        return path


class _UnixConn(http.client.HTTPConnection):
    def __init__(self, path, timeout=60):
        super().__init__("localhost", timeout=timeout)
        self._path = path

    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.settimeout(self.timeout)
        self.sock.connect(self._path)


SETUP_PAGE = """<!doctype html><html lang="uz"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Faol Fuqaro — server sozlamasi</title>
<body style="font-family:system-ui,sans-serif;max-width:520px;margin:40px auto;padding:0 16px;color:#0f172a">
<h2>Faol Fuqaro — bot tokenini ulash</h2>
<p>{msg}</p>
<form method="post" autocomplete="off">
<input type="hidden" name="key" value="{key}">
<label>Bot tokeni (BotFather):<br>
<input type="password" name="token" id="token" style="width:100%;padding:10px;font-size:16px" autocomplete="off"></label>
<p><button type="submit" style="padding:10px 18px;font-size:16px">Saqlash</button></p>
</form></body></html>"""


def _token_set():
    env = os.path.join(BASE, ".env")
    if os.environ.get("FAOL_BOT_TOKEN"):
        return True
    if os.path.exists(env):
        for line in open(env, encoding="utf-8"):
            if line.strip().startswith("BOT_TOKEN=") and len(line.strip()) > 20:
                return True
    return False


def _setup(environ, start_response):
    """Bir martalik sahifa: token hali yo'q bo'lsa va FAOL_SETUP_KEY to'g'ri bo'lsa, tokenni .env ga yozadi."""
    import html
    import re
    from urllib.parse import parse_qs
    want = os.environ.get("FAOL_SETUP_KEY", "")
    if _token_set() or len(want) < 16:
        start_response("404 Not Found", [("Content-Type", "text/plain; charset=utf-8")])
        return [b"Not found"]
    q = parse_qs(environ.get("QUERY_STRING", ""))
    msg = "Tokenni kiriting va «Saqlash» ni bosing."
    if environ["REQUEST_METHOD"] == "POST":
        n = int(environ.get("CONTENT_LENGTH") or 0)
        f = parse_qs(environ["wsgi.input"].read(n).decode() if n else "")
        key, tok = (f.get("key") or [""])[0], (f.get("token") or [""])[0].strip()
        if key != want:
            msg = "Kalit noto'g'ri."
        elif not re.fullmatch(r"\d{6,12}:[A-Za-z0-9_-]{30,}", tok):
            msg = "Bu bot tokeniga o'xshamaydi. BotFather bergan tokenni to'liq qo'ying."
        else:
            env = os.path.join(BASE, ".env")
            fd = os.open(env, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                fh.write("BOT_TOKEN=" + tok + "\n")
            os.makedirs(os.path.join(BASE, "tmp"), exist_ok=True)
            with open(os.path.join(BASE, "tmp", "restart.txt"), "w") as fh:
                fh.write("1")
            start_response("200 OK", [("Content-Type", "text/html; charset=utf-8")])
            return ["<meta charset=utf-8><h2>Saqlandi ✓</h2><p>Server qayta ishga tushmoqda. Bu sahifa endi yopiladi.</p>".encode()]
    key = (q.get("key") or [""])[0]
    start_response("200 OK", [("Content-Type", "text/html; charset=utf-8"), ("Cache-Control", "no-store")])
    return [SETUP_PAGE.format(msg=html.escape(msg), key=html.escape(key)).encode()]


def application(environ, start_response):
    if (environ.get("SCRIPT_NAME", "") + environ.get("PATH_INFO", "")).rstrip("/").endswith("/api/setup"):
        return _setup(environ, start_response)
    try:
        path = _start()
    except Exception as e:
        start_response("503 Service Unavailable", [("Content-Type", "text/plain; charset=utf-8")])
        return [f"Faol Fuqaro serveri ishga tushmadi: {e}".encode()]
    full = environ.get("SCRIPT_NAME", "") + environ.get("PATH_INFO", "")
    i = full.find("/api")
    target = (full[i:] if i >= 0 else "/api" + full) or "/api"
    if environ.get("QUERY_STRING"):
        target += "?" + environ["QUERY_STRING"]
    n = int(environ.get("CONTENT_LENGTH") or 0)
    body = environ["wsgi.input"].read(n) if n else None
    headers = {k[5:].replace("_", "-").title(): v for k, v in environ.items() if k.startswith("HTTP_") and k[5:].lower().replace("_", "-") not in HOP}
    headers.pop("X-Ff-Client", None)
    if environ.get("CONTENT_TYPE"):
        headers["Content-Type"] = environ["CONTENT_TYPE"]
    if n:
        headers["Content-Length"] = str(n)
    fwd = environ.get("HTTP_X_FORWARDED_FOR", "").split(",")[0].strip()
    headers["X-FF-Client"] = fwd or environ.get("REMOTE_ADDR", "?")
    conn = _UnixConn(path)
    try:
        conn.request(environ["REQUEST_METHOD"], target, body=body, headers=headers)
        r = conn.getresponse()
        data = r.read()
        out = [(k, v) for k, v in r.getheaders() if k.lower() not in HOP and k.lower() != "content-length"]
        out.append(("Content-Length", str(len(data))))
        start_response(f"{r.status} {r.reason}", out)
        return [data]
    except Exception as e:
        start_response("502 Bad Gateway", [("Content-Type", "text/plain; charset=utf-8")])
        return [f"Faol Fuqaro serveri javob bermadi: {e}".encode()]
    finally:
        conn.close()
