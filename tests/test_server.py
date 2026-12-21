"""Server rejimi sinovi: Passenger (WSGI) → Unix soket → aiohttp; Telegram webhook; suhbat holati SQLite da.

python tests/test_server.py   (Telegram serverisiz, soxta sessiya bilan)
"""
import io
import json
import os
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
TMP = tempfile.mkdtemp()
os.environ.update(FAOL_BOT_TOKEN="123456:TEST", FAOL_OPERATOR_CHAT_ID="-100500", FAOL_ADMIN_IDS="900",
                  FAOL_DB_PATH=os.path.join(TMP, "s.db"), FAOL_SERVER="1")
sys.argv = sys.argv[:1]

from aiogram import Bot  # noqa: E402

import server  # noqa: E402
from test_flow import Fake  # noqa: E402

FAKE = Fake()
_Bot = server.Bot
server.Bot = lambda token, **kw: _Bot(token, session=FAKE, **kw)
import passenger_wsgi as P  # noqa: E402

ok = 0


def check(c, name):
    global ok
    print(("  ✓ " if c else "  ✗ ") + name)
    assert c, name
    ok += 1


def call(method, path, body=None, headers=None, script="/faolfuqaro/api"):
    raw = json.dumps(body).encode() if isinstance(body, (dict, list)) else (body or b"")
    env = {"REQUEST_METHOD": method, "SCRIPT_NAME": script, "PATH_INFO": path.split("?")[0], "QUERY_STRING": path.split("?")[1] if "?" in path else "",
           "CONTENT_LENGTH": str(len(raw)), "CONTENT_TYPE": "application/json" if raw else "", "wsgi.input": io.BytesIO(raw), "REMOTE_ADDR": "203.0.113.7"}
    for k, v in (headers or {}).items():
        env["HTTP_" + k.upper().replace("-", "_")] = v
    out = {}

    def sr(status, hdrs):
        out["status"], out["headers"] = int(status.split()[0]), dict(hdrs)
    data = b"".join(P.application(env, sr))
    return out["status"], out["headers"], data


def update(uid, text, n):
    return {"update_id": n, "message": {"message_id": n, "date": int(time.time()), "chat": {"id": uid, "type": "private"},
                                        "from": {"id": uid, "is_bot": False, "first_name": "Dilshoda"}, "text": text}}


st, h, d = call("GET", "/health")
check(st == 200 and json.loads(d)["bot"] == "faolfuqaro_bot", "Passenger → soket → server: health")
st, h, d = call("GET", "/state")
check(st == 200 and json.loads(d)["ok"], "api/state Passenger orqali")
SEC = server.webhook_secret()
st, *_ = call("POST", "/tg", update(7, "/start", 1))
check(st == 401, "webhook: maxfiy kalitsiz rad etiladi")
st, *_ = call("POST", "/tg", update(7, "/start", 2), {"X-Telegram-Bot-Api-Secret-Token": SEC})
check(st == 200, "webhook: /start qabul qilindi")
time.sleep(1.5)
texts = [getattr(c, "text", "") or "" for c in FAKE.calls]
check(any("Faol" in t or "Assalom" in t or "telefon" in t.lower() for t in texts), "bot javob yubordi")
import sqlite3  # noqa: E402
_c = sqlite3.connect(server.B.db.path)
rows = _c.execute("SELECT k, state FROM fsm").fetchall()
check(any(":7:7:" in k and s for k, s in rows), f"suhbat holati bazada saqlandi {rows[:2]}")
st, h, d = call("GET", "/tick?key=" + server.panel.tick_key())
check(st == 200, "cron: tick")
st, h, d = call("OPTIONS", "/state", headers={"Origin": "https://umarkhujaev.github.io"})
check(h.get("Access-Control-Allow-Origin") == "https://umarkhujaev.github.io", "CORS Passenger orqali")
print(f"\n{ok} ta tekshiruv o'tdi")
os._exit(0)
