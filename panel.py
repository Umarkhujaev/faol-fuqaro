"""Boshqaruv paneli: veb-saytni (web/) beradi va botdagi murojaatlarni real vaqtda ko'rsatadi.

Manzil: kompyuterda http://localhost:8080/, serverda https://<domen>/faolfuqaro/api/...
API: GET api/state · GET api/file/<file_id> · POST api/action · POST api/done (multipart) · GET api/tick?key=…

Ommaviy so'rov (kirishsiz) murojaatlarni shaxsga bog'lanmagan holda oladi: izohsiz, koordinata ~100 m aniqlikda.
Holatni o'zgartirish (api/action, api/done) faqat tashkilot vakili yoki administrator tokeni bilan.
Token saytda botdan olingan 6 xonali kod bilan kirganda beriladi (12 soat).
"""
import hashlib
import hmac
import secrets
import time
import io
import logging
import os
import secrets
from datetime import datetime
from urllib.parse import urlencode

import aiohttp

from aiohttp import web
from aiogram.types import BufferedInputFile

import bot as B
from texts import CATS

log = logging.getLogger("faolfuqaro.panel")
WEB = os.path.join(B.BASE, "web")
CACHE = os.path.join(B.BASE, "cache")
os.makedirs(CACHE, exist_ok=True)
STATE = {}
OPS = "Veb-panel"


def ms(s):
    return int(datetime.fromisoformat(s).timestamp() * 1000) if s else None


# ---------- kirish tokeni (vakil / administrator) ----------
SECRET = hashlib.sha256(("faolfuqaro-panel:" + (B.TOKEN or "dev")).encode()).digest()
TOKEN_HOURS = 12
SERVER = os.environ.get("FAOL_SERVER") == "1"   # server.py rejimi: mijoz IP si proksi sarlavhasidan olinadi


def _sign(s):
    return hmac.new(SECRET, s.encode(), hashlib.sha256).hexdigest()[:32]


def make_token(uid):
    exp = int(time.time()) + TOKEN_HOURS * 3600
    return f"{uid}.{exp}.{_sign(f'{uid}.{exp}')}"


def is_staff(uid):
    return uid in B.ADMINS or bool(B.db.rep(uid))


def staff_of(req):
    """So'rovdagi token haqiqiy va egasi vakil/administrator bo'lsa — uning Telegram ID si."""
    t = req.headers.get("X-FF-Token") or ""
    try:
        uid, exp, sig = t.split(".")
        if not hmac.compare_digest(sig, _sign(f"{uid}.{exp}")) or int(exp) < time.time():
            return None
        uid = int(uid)
    except ValueError:
        return None
    return uid if is_staff(uid) else None


def client_ip(req):
    return (req.headers.get("X-FF-Client") if SERVER else None) or req.remote or "?"


def tick_key():
    """Cron kaliti bazada saqlanadi: cron buyrug'i bot tokenini bilmasdan ham ishlay oladi (tick.py)."""
    k = B.db.kv_get("tick_key")
    if not k:
        k = secrets.token_hex(16)
        B.db.kv_set("tick_key", k)
    return k


def report_json(r, full=True):
    db = B.db
    f = lambda fid: f"api/file/{fid}" if fid else None
    lat, lon = (r["lat"], r["lon"]) if full else (round(r["lat"], 3), round(r["lon"], 3))
    return dict(id=db.code(r["id"]), rid=r["id"], c=r["cat"], st=r["status"], t0=ms(r["created"]), lat=lat, lon=lon, txt=r["text"] if full else "",
                joins=len(db.joiners(r["id"])), org=B.org_name(r), reg=r["region_id"], dis=r["district_id"], disn=r["district"], video=bool(r["video"]), plan=ms(r["plan"]), due=ms(r["due"]), brig=r["brigade"] or "—", ai=r["ai"], rating=r["rating"],
                p1=f(r["photo1"]), p2=f(r["photo2"]), pa=f(r["after_photo"]), vid=f(r["video"]),
                tl=[dict(t=ms(h["t"]), s=h["status"], n=h["note"]) for h in db.history(r["id"])])


async def state(req):
    full = staff_of(req) is not None
    rows = [report_json(r, full) for r in B.db.all_reports() if r["status"] != "rad" and r["cat"] in CATS]
    return web.json_response({"ok": True, "bot": STATE["username"], "staff": full, "reports": rows}, headers={"Cache-Control": "no-store"})


def _file_known(fid):
    return B.db.c.execute("SELECT 1 FROM reports WHERE ? IN (photo1, photo2, after_photo, video) LIMIT 1", (fid,)).fetchone() is not None


async def file(req):
    fid = req.match_info["fid"]
    if not fid.replace("-", "").replace("_", "").isalnum() or len(fid) > 200:
        raise web.HTTPBadRequest()
    if not _file_known(fid):
        raise web.HTTPNotFound()
    path = os.path.join(CACHE, fid)
    if not os.path.exists(path):
        buf = io.BytesIO()
        try:
            await STATE["bot"].download(fid, destination=buf)
        except Exception as e:
            log.info("fayl yuklanmadi %s: %s", fid, e)
            raise web.HTTPNotFound()
        with open(path, "wb") as fh:
            fh.write(buf.getvalue())
    ct = "video/mp4" if fid.startswith("BA") else "image/jpeg"
    return web.FileResponse(path, headers={"Content-Type": ct, "Cache-Control": "max-age=86400"})


def _denied():
    return web.json_response({"ok": False, "error": "Bu amal faqat tashkilot vakili yoki administrator uchun. Botdan /kod olib, saytga kiring."}, status=403)


async def action(req):
    if staff_of(req) is None:
        return _denied()
    try:
        j = await req.json()
        rid, act = int(j["rid"]), j["act"]
        bot = STATE["bot"]
        if act == "acc":
            await B.op_accept(bot, rid, OPS)
        elif act == "go":
            await B.op_go(bot, rid, OPS, (j.get("brig") or "")[:40] or None)
        elif act == "fake":
            await B.op_fake(bot, rid, OPS)
        elif act == "plan":
            d = datetime.strptime(j["date"], "%Y-%m-%d").replace(hour=18, tzinfo=B.TZ)
            await B.op_plan_set(bot, rid, d, (j.get("note") or "Rejaga kiritildi")[:200], OPS)
        else:
            return web.json_response({"ok": False, "error": "Noma'lum amal"}, status=400)
    except B.OpError as e:
        return web.json_response({"ok": False, "error": str(e)}, status=409)
    except (KeyError, ValueError) as e:
        return web.json_response({"ok": False, "error": f"Noto'g'ri so'rov: {e}"}, status=400)
    return web.json_response({"ok": True})


async def done(req):
    if staff_of(req) is None:
        return _denied()
    try:
        data = await req.post()
        rid, up = int(data["rid"]), data["photo"]
        raw = up.file.read()
        if len(raw) > 15 * 1024 * 1024:
            return web.json_response({"ok": False, "error": "Surat 15 MB dan katta"}, status=413)
        r = B.db.get(rid)
        if not r:
            return web.json_response({"ok": False, "error": "Topilmadi"}, status=404)
        bot = STATE["bot"]
        msg = await B.ops_reply(bot, r, f"📸 {B.db.code(rid)} · keyingi holat (veb-panel)", photo=BufferedInputFile(raw, "keyin.jpg"))
        if msg is None:
            targets = await B.op_targets()
            dest = targets[0] if targets else r["user_id"]
            msg = await bot.send_photo(dest, BufferedInputFile(raw, "keyin.jpg"), caption=f"{B.db.code(rid)} · keyingi holat (veb-panel)")
        await B.op_done_set(bot, rid, msg.photo[-1].file_id, OPS, (data.get("note") or "Bajarildi")[:200])
    except B.OpError as e:
        return web.json_response({"ok": False, "error": str(e)}, status=409)
    except (KeyError, ValueError, AttributeError) as e:
        return web.json_response({"ok": False, "error": f"Noto'g'ri so'rov: {e}"}, status=400)
    return web.json_response({"ok": True})


async def login_state(req):
    """Sayt/ilova «Telegram orqali kirish»: bot raqamni tasdiqlaganini tekshiradi (10 daqiqa)."""
    code = req.match_info["code"]
    if not code.isalnum() or len(code) > 40:
        raise web.HTTPBadRequest()
    u = B.db.login_get(code)
    if not u or not u["phone"]:
        return web.json_response({"ok": True, "verified": False}, headers={"Cache-Control": "no-store"})
    ph = u["phone"]
    return web.json_response({"ok": True, "verified": True, "name": (u["name"] or "Fuqaro").split()[0], "phone": f"+{ph[:5]} ••• •• {ph[-2:]}"},
                             headers={"Cache-Control": "no-store"})


TRIES = {}


async def login_code(req):
    """Ilova/sayt: botdan olingan 6 xonali kod bilan kirish. IP bo'yicha 5 daqiqada 8 urinish."""
    ip = client_ip(req)
    now = datetime.now().timestamp()
    TRIES[ip] = [t for t in TRIES.get(ip, []) if now - t < 300]
    if len(TRIES[ip]) >= 8:
        return web.json_response({"ok": False, "error": "Urinishlar ko'p. 5 daqiqadan keyin qayta urinib ko'ring."}, status=429)
    TRIES[ip].append(now)
    try:
        code = str((await req.json()).get("code", "")).strip()
    except Exception:
        code = ""
    if not (len(code) == 6 and code.isdigit()):
        return web.json_response({"ok": False, "error": "Kod 6 ta raqamdan iborat"}, status=400)
    u = B.db.code_use(code)
    if not u:
        return web.json_response({"ok": False, "error": "Kod noto'g'ri yoki muddati o'tgan. Botda /kod yozib yangisini oling."}, status=400)
    ph = u["phone"] or ""
    out = {"ok": True, "name": (u["name"] or "Fuqaro").split()[0], "phone": f"+{ph[:5]} ••• •• {ph[-2:]}" if ph else ""}
    if is_staff(u["id"]):
        out.update(staff=True, token=make_token(u["id"]))
    return web.json_response(out, headers={"Cache-Control": "no-store"})


async def tick(req):
    """Muddat nazorati: cron har 5 daqiqada chaqiradi (serverda doimiy fon jarayoni bo'lmagani uchun)."""
    if not hmac.compare_digest(req.query.get("key", ""), tick_key()):
        raise web.HTTPForbidden()
    await B.tick(STATE["bot"])
    return web.json_response({"ok": True, "t": datetime.now().isoformat(timespec="seconds")})


ALLOW = ("https://umarkhujaev.github.io", "https://markazcrm.uz", "https://www.markazcrm.uz")


@web.middleware
async def cors(req, handler):
    """GitHub Pages dagi sayt va ilova ham jonli ma'lumotni olishi uchun."""
    origin = req.headers.get("Origin", "")
    if req.method == "OPTIONS":
        resp = web.Response(status=204)
    else:
        resp = await handler(req)
    if origin in ALLOW:
        resp.headers.update({"Access-Control-Allow-Origin": origin, "Vary": "Origin",
                             "Access-Control-Allow-Headers": "Content-Type, X-FF-Token", "Access-Control-Allow-Methods": "GET, POST, OPTIONS"})
    return resp


# ---------- OneID (id.egov.uz) — xodimlar uchun ----------
ONE = {k: B.ENV.get(k, "") for k in ("ONEID_CLIENT_ID", "ONEID_CLIENT_SECRET", "ONEID_REDIRECT", "ONEID_SCOPE", "ONEID_URL", "ONEID_ROLES")}
ONE["ONEID_URL"] = ONE["ONEID_URL"] or "https://sso.egov.uz/sso/oauth/Authorization.do"
STATES = {}


def _page(title, body):
    return web.Response(content_type="text/html", text=f"""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>{title}</title><body style="font-family:system-ui;max-width:560px;margin:60px auto;padding:0 20px;color:#0f172a"><h2>{title}</h2>{body}<p><a href="/#kirish">← Kirish sahifasi</a></p></body>""")


async def oneid_start(req):
    if not ONE["ONEID_CLIENT_ID"]:
        return _page("OneID hali ulanmagan", "<p>OneID orqali kirish uchun platforma Raqamli texnologiyalar vazirligida ro'yxatdan o'tadi va "
                     "<code>client_id</code>, <code>client_secret</code> oladi. Ularni <code>.env</code> fayliga yozing:</p>"
                     "<pre>ONEID_CLIENT_ID=...\nONEID_CLIENT_SECRET=...\nONEID_REDIRECT=https://sizning-domen/auth/oneid/callback\nONEID_SCOPE=...</pre>")
    st = secrets.token_urlsafe(16)
    STATES[st] = datetime.now().timestamp()
    q = urlencode({"response_type": "one_code", "client_id": ONE["ONEID_CLIENT_ID"], "redirect_uri": ONE["ONEID_REDIRECT"],
                   "scope": ONE["ONEID_SCOPE"] or ONE["ONEID_CLIENT_ID"], "state": st})
    raise web.HTTPFound(ONE["ONEID_URL"] + "?" + q)


async def oneid_callback(req):
    code, st = req.query.get("code", ""), req.query.get("state", "")
    if not code or st not in STATES or datetime.now().timestamp() - STATES.pop(st) > 600:
        return _page("Kirish bekor qilindi", "<p>Sessiya muddati o'tgan yoki havola noto'g'ri. Qaytadan urinib ko'ring.</p>")
    base = {"client_id": ONE["ONEID_CLIENT_ID"], "client_secret": ONE["ONEID_CLIENT_SECRET"]}
    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=20)) as h:
            async with h.post(ONE["ONEID_URL"], data=dict(base, grant_type="one_authorization_code", code=code, redirect_uri=ONE["ONEID_REDIRECT"])) as r:
                tok = (await r.json(content_type=None)).get("access_token")
            async with h.post(ONE["ONEID_URL"], data=dict(base, grant_type="one_access_token_identify", access_token=tok, scope=ONE["ONEID_SCOPE"] or ONE["ONEID_CLIENT_ID"])) as r:
                who = await r.json(content_type=None)
    except Exception as e:
        log.warning("OneID xatosi: %s", e)
        return _page("OneID bilan bog'lanib bo'lmadi", "<p>Keyinroq urinib ko'ring.</p>")
    pin = str(who.get("pin") or "")
    ph = hashlib.sha256(pin.encode()).hexdigest() if pin else ""
    roles = dict(x.split("=", 1) for x in ONE["ONEID_ROLES"].split(",") if "=" in x)
    role = roles.get(ph)
    if not role:
        log.info("OneID: ruxsat yo'q (%s)", who.get("full_name"))
        return _page("Ruxsat berilmagan", f"<p>{who.get('full_name', 'Foydalanuvchi')}, sizga kabinet biriktirilmagan. Tashkilotingiz administratoriga murojaat qiling.</p>")
    # Pasport ma'lumotlari saqlanmaydi: faqat ism va rol
    log.info("OneID kirish: %s → %s", who.get("full_name"), role)
    raise web.HTTPFound(f"/#{role}")


async def index(req):
    return web.FileResponse(os.path.join(WEB, "index.html"))


def make_app():
    app = web.Application(client_max_size=16 * 1024 * 1024, middlewares=[cors])
    app.router.add_get("/api/state", state)
    app.router.add_get("/api/tick", tick)
    app.router.add_get("/api/file/{fid}", file)
    app.router.add_post("/api/action", action)
    app.router.add_post("/api/done", done)
    app.router.add_get("/api/login/{code}", login_state)
    app.router.add_post("/api/login/code", login_code)
    app.router.add_get("/auth/oneid", oneid_start)
    app.router.add_get("/auth/oneid/callback", oneid_callback)
    app.router.add_get("/", index)
    app.router.add_static("/", WEB)
    return app


async def start(bot, username, host, port):
    STATE.update(bot=bot, username=username)
    runner = web.AppRunner(make_app(), access_log=None)
    await runner.setup()
    try:
        await web.TCPSite(runner, host, port).start()
    except OSError as e:
        log.error("Panel %s:%s da ochilmadi (port band?): %s", host, port, e)
    return runner
