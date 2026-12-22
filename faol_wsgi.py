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


def application(environ, start_response):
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
