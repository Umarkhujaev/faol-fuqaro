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

import asyncio

import bot as B
import hudud
from texts import CATS, DUP_AUTO_M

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


def make_token(uid, hours=TOKEN_HOURS):
    exp = int(time.time()) + hours * 3600
    return f"{uid}.{exp}.{_sign(f'{uid}.{exp}')}"


CITIZEN_DAYS = 30   # ilovadagi fuqaro kirishi shuncha kun saqlanadi


def is_staff(uid):
    return uid in B.ADMINS or bool(B.db.rep(uid))


def user_of(req):
    """So'rovdagi token haqiqiy bo'lsa — egasining Telegram ID si (fuqaro yoki xodim)."""
    t = req.headers.get("X-FF-Token") or ""
    try:
        uid, exp, sig = t.split(".")
        if not hmac.compare_digest(sig, _sign(f"{uid}.{exp}")) or int(exp) < time.time():
            return None
        uid = int(uid)
    except ValueError:
        return None
    return uid if B.db.user(uid) or uid in B.ADMINS else None


def staff_of(req):
    """Token egasi vakil/administrator bo'lsa — uning Telegram ID si."""
    uid = user_of(req)
    return uid if uid and is_staff(uid) else None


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
    tc = ms(r["closed_at"]) or (ms(r["done_at"]) if r["status"] == "hal" else None)
    return dict(id=db.code(r["id"]), rid=r["id"], c=r["cat"], st=r["status"], t0=ms(r["created"]), lat=lat, lon=lon, txt=r["text"] if full else "",
                esc=r["esc"] or 0, tc=tc, src=r["source"] or "bot", voice=bool(r["voice"]),
                joins=len(db.joiners(r["id"])), org=B.org_name(r), reg=r["region_id"], dis=r["district_id"], disn=r["district"], video=bool(r["video"]), plan=ms(r["plan"]), due=ms(r["due"]), brig=r["brigade"] or "—", ai=r["ai"], rating=r["rating"],
                p1=f(r["photo1"]), p2=f(r["photo2"]), pa=f(r["after_photo"]), vid=f(r["video"]),
                tl=[dict(t=ms(h["t"]), s=h["status"], n=h["note"]) for h in db.history(r["id"])])


async def state(req):
    full = staff_of(req) is not None
    uid = user_of(req)
    mine = set(B.db.user_reports(uid)) if uid else set()
    rows = []
    for r in B.db.all_reports():
        if r["status"] != "rad" and r["cat"] in CATS:
            j = report_json(r, full or r["id"] in mine)
            j["mine"] = r["id"] in mine
            rows.append(j)
    return web.json_response({"ok": True, "bot": STATE["username"], "staff": full, "user": bool(uid), "reports": rows},
                             headers={"Cache-Control": "no-store"})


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
    out = me_json(u["id"])
    staff = is_staff(u["id"])
    out["token"] = make_token(u["id"], TOKEN_HOURS if staff else CITIZEN_DAYS * 24)
    return web.json_response(out, headers={"Cache-Control": "no-store"})


# ================= ilova va sayt integratsiyasi =================
def _j(data, status=200):
    return web.json_response(data, status=status, headers={"Cache-Control": "no-store"})


def me_json(uid):
    u = B.db.user(uid)
    ph = (u["phone"] if u else "") or ""
    b = (u["ball"] if u else 0) or 0
    (lo, lvl), nxt = B.level(b)
    return {"ok": True, "uid_hint": str(uid)[-3:], "name": ((u["name"] if u else None) or "Fuqaro").split()[0],
            "phone": f"+{ph[:5]} ••• •• {ph[-2:]}" if ph else "", "ball": b, "level": lvl,
            "next": ({"name": nxt[1], "at": nxt[0]} if nxt else None), "warned": B.db.warned(uid),
            "staff": is_staff(uid), "admin": uid in B.ADMINS, "reports": [B.db.code(x) for x in B.db.user_reports(uid)],
            "ledger": [{"t": ms(x["t"]), "v": x["delta"], "n": x["note"]} for x in B.db.ledger(uid, 20)]}


async def me(req):
    uid = user_of(req)
    if not uid:
        return _j({"ok": False, "error": "Kirish talab qilinadi"}, 401)
    return _j(me_json(uid))


async def warn_ok(req):
    """MJtK 199 ogohlantirishiga rozilik (ilovada birinchi murojaatdan oldin)."""
    uid = user_of(req)
    if not uid:
        return _j({"ok": False, "error": "Kirish talab qilinadi"}, 401)
    B.db.set_warned(uid)
    return _j({"ok": True})


def _notice_json(n):
    return {"id": n["id"], "t": ms(n["t"]), "title": n["title"], "text": n["text"], "kind": n["kind"],
            "rid": B.db.code(n["rid"]) if n["rid"] else None, "all": n["uid"] is None}


async def notices(req):
    uid = user_of(req)
    return _j({"ok": True, "items": [_notice_json(n) for n in B.db.notices_for(uid)]})


async def broadcast(req):
    """Administrator: hammaga e'lon — ilova qo'ng'iroqchasiga va (xohlasa) Telegram botga."""
    uid = user_of(req)
    if uid not in B.ADMINS:
        return _j({"ok": False, "error": "Faqat administrator"}, 403)
    d = await req.json()
    title, text = str(d.get("title", "")).strip()[:120], str(d.get("text", "")).strip()[:2000]
    if len(title) < 3 or len(text) < 5:
        return _j({"ok": False, "error": "Sarlavha va matnni to'ldiring"}, 400)
    nid = B.db.notice_add(None, title, text, kind="broadcast")
    sent = 0
    if d.get("tg"):
        bot = STATE["bot"]
        ids = B.db.all_user_ids()

        async def run():
            for i, u in enumerate(ids):
                try:
                    await bot.send_message(u, f"📢 <b>{B.esc(title)}</b>\n\n{B.esc(text)}")
                except Exception:
                    pass
                if i % 20 == 19:
                    await asyncio.sleep(1.1)
        asyncio.get_running_loop().create_task(run())
        sent = len(ids)
    return _j({"ok": True, "id": nid, "telegram": sent})


async def partners(req):
    return _j({"ok": True, "items": [dict(id=p["id"], name=p["name"], url=p["url"], logo=p["logo"], offer=p["offer"]) for p in B.db.partners()]})


async def partner_edit(req):
    uid = user_of(req)
    if uid not in B.ADMINS:
        return _j({"ok": False, "error": "Faqat administrator"}, 403)
    d = await req.json()
    if d.get("del"):
        B.db.partner_del(int(d["del"]))
        return _j({"ok": True})
    name = str(d.get("name", "")).strip()[:80]
    url, logo = str(d.get("url", "")).strip()[:300], str(d.get("logo", "")).strip()[:500]
    if len(name) < 2 or (url and not url.startswith("https://")) or (logo and not logo.startswith("https://")):
        return _j({"ok": False, "error": "Nom va https:// bilan boshlanuvchi havolalar kerak"}, 400)
    pid = B.db.partner_add(name, url, logo, str(d.get("offer", "")).strip()[:200])
    return _j({"ok": True, "id": pid})


KINDS = {"homiy": "Homiy brend (Yashil ball imtiyozlari)", "davlat": "Davlat tashkiloti / hokimlik", "kommunal": "Kommunal korxona",
         "oav": "OAV va blogerlar", "it": "IT, universitet, tadqiqot", "ngo": "NNT va volontyorlar", "boshqa": "Boshqa"}


async def partner_apply(req):
    """Saytdagi «Hamkor bo'lish» formasi: bazaga yoziladi va administratorlarga Telegramda yuboriladi."""
    ip = client_ip(req)
    if B.db.partner_apps_recent(ip) >= 3:
        return _j({"ok": False, "error": "Bir soatda 3 tadan ko'p ariza yuborib bo'lmaydi"}, 429)
    try:
        d = await req.json()
    except Exception:
        return _j({"ok": False, "error": "Noto'g'ri so'rov"}, 400)
    g = lambda k, n: str(d.get(k, "")).strip()[:n]
    name, org, phone, kind, msg = g("name", 80), g("org", 120), g("phone", 30), g("kind", 20), g("msg", 1500)
    digits = "".join(ch for ch in phone if ch.isdigit())
    if len(name) < 2 or len(org) < 2 or not 9 <= len(digits) <= 15 or kind not in KINDS:
        return _j({"ok": False, "error": "Ism, tashkilot, telefon va hamkorlik turini to'ldiring"}, 400)
    aid = B.db.partner_app_add(name, org, phone, kind, msg, ip)
    text = (f"🤝 <b>Yangi hamkorlik arizasi #{aid}</b>\n\n👤 {B.esc(name)}\n🏢 {B.esc(org)}\n📞 {B.esc(phone)}\n"
            f"🏷 {KINDS[kind]}\n\n{B.esc(msg) or '—'}")
    for a in B.ADMINS:
        try:
            await STATE["bot"].send_message(a, text)
        except Exception as e:
            log.info("hamkorlik arizasi adminga yetmadi: %s", e)
    return _j({"ok": True, "id": aid})


async def oversight(req):
    """Jamoatchilik nazorati: hal bo'lmagan va kech hal qilingan murojaatlar (shaxsga bog'lanmagan)."""
    o = B.oversight_stats()
    n = B.db.now()

    def row(r):
        due = B.db.deadline(r)
        end = n if r["status"] != "hal" else (B.db.dt(r["done_at"]) or B.db.dt(r["closed_at"]) or n)
        return {"id": B.db.code(r["id"]), "c": r["cat"], "org": B.org_name(r), "dis": r["district"], "reg": r["region_id"],
                "due": ms(r["due"]), "late_h": round(max(0, (end - due).total_seconds()) / 3600, 1), "esc": r["esc"] or 0, "st": r["status"]}
    late_done = []
    for r in B.db.all_reports():
        if r["status"] == "hal" and r["cat"] in CATS:
            done = B.db.dt(r["done_at"]) or B.db.dt(r["closed_at"])
            if done and done > B.db.deadline(r):
                late_done.append(row(r))
    return _j({"ok": True, "t": ms(n.isoformat()), "open": o["open"], "overdue": o["overdue"], "esc2": o["esc2"], "esc3": o["esc3"],
               "late_done": o["late_done"], "ontime_done": o["ontime_done"],
               "overdue_list": [row(r) for _, r in o["worst"][:50]], "late_list": late_done[-50:]})


MAX_PHOTO, MAX_VIDEO, MAX_VOICE = 12 * 1024 * 1024, 40 * 1024 * 1024, 8 * 1024 * 1024


async def _upload(bot, chat, kind, data, name, caption):
    """Ilovadan kelgan faylni fuqaroning bot chatiga yuborib, Telegram file_id sini oladi (keyin hammasi bot bilan bir xil ishlaydi)."""
    f = BufferedInputFile(data, name)
    if kind == "photo":
        m = await bot.send_photo(chat, f, caption=caption, disable_notification=True)
        p = m.photo[-1]
        return p.file_id, p.file_unique_id
    if kind == "video":
        m = await bot.send_video(chat, f, caption=caption, disable_notification=True)
        return m.video.file_id if m.video else m.document.file_id, None
    try:
        m = await bot.send_voice(chat, f, caption=caption, disable_notification=True)
        return "voice:" + m.voice.file_id, None
    except Exception:
        m = await bot.send_document(chat, f, caption=caption, disable_notification=True)
        return "doc:" + m.document.file_id, None


async def report(req):
    """Ilovadan murojaat: 2 ta surat (majburiy), video va ovozli izoh (ixtiyoriy). Bot bilan bir xil yo'ldan o'tadi."""
    uid = user_of(req)
    if not uid:
        return _j({"ok": False, "error": "Avval Telegram orqali kiring"}, 401)
    u = B.db.user(uid)
    if not u or not u["phone"]:
        return _j({"ok": False, "error": "Telefon raqami tasdiqlanmagan. Botda /start bosing."}, 403)
    if u["blocked_until"] and B.db.dt(u["blocked_until"]) and B.db.dt(u["blocked_until"]) > B.db.now():
        return _j({"ok": False, "error": "Hisobingiz vaqtincha cheklangan (yolg'on murojaat)."}, 403)
    if not B.db.warned(uid):
        return _j({"ok": False, "error": "Avval mas'uliyat haqidagi ogohlantirishga rozilik bering", "need_warn": True}, 403)
    form, files = {}, {}
    try:
        reader = await req.multipart()
        async for part in reader:
            lim = MAX_VIDEO if part.name == "video" else MAX_VOICE if part.name == "voice" else MAX_PHOTO
            if part.filename:
                buf = bytearray()
                while True:
                    chunk = await part.read_chunk(256 * 1024)
                    if not chunk:
                        break
                    buf += chunk
                    if len(buf) > lim:
                        return _j({"ok": False, "error": f"{part.name}: fayl juda katta"}, 413)
                files[part.name] = (bytes(buf), part.filename, part.headers.get("Content-Type", ""))
            else:
                form[part.name] = (await part.text())[:2000]
    except Exception as e:
        return _j({"ok": False, "error": f"Fayllarni o'qib bo'lmadi: {e}"}, 400)
    cat = form.get("cat", "")
    if cat not in CATS:
        return _j({"ok": False, "error": "Muammo turi tanlanmagan"}, 400)
    try:
        lat, lon = float(form.get("lat")), float(form.get("lon"))
    except (TypeError, ValueError):
        return _j({"ok": False, "error": "Joylashuv yo'q"}, 400)
    w = hudud.where(lat, lon)
    if not w:
        return _j({"ok": False, "error": "Nuqta O'zbekiston hududidan tashqarida"}, 400)
    text = form.get("text", "").strip()
    if len(text) < B.DESC_MIN and "voice" not in files:
        return _j({"ok": False, "error": f"Izoh kamida {B.DESC_MIN} belgi yoki ovozli izoh bo'lsin"}, 400)
    if "photo1" not in files or "photo2" not in files:
        return _j({"ok": False, "error": "2 ta surat majburiy: umumiy va yaqin ko'rinish"}, 400)
    bot = STATE["bot"]
    same = B.db.nearby_open(cat, lat, lon, DUP_AUTO_M)
    if same:
        res = await B.merge_duplicate(bot, same[0], uid)
        try:
            await bot.send_message(uid, res["text"])
        except Exception:
            pass
        return _j({"ok": True, "merged": True, "id": res["id"], "text": B.plain(res["text"])})
    scores = []
    for k in ("photo1", "photo2"):
        ok, why, sc = await asyncio.to_thread(B.photo_score, files[k][0])
        if not ok:
            return _j({"ok": False, "error": f"{'1' if k == 'photo1' else '2'}-surat: {why}. Qayta suratga oling."}, 400)
        scores.append(sc)
    try:
        await bot.send_message(uid, "📱 <b>Ilovadan murojaat kelmoqda</b> — suratlar shu chatga ham saqlanadi.", disable_notification=True)
        chat = uid
    except Exception:
        chat = B.ADMINS[0] if B.ADMINS else None
    if chat is None:
        return _j({"ok": False, "error": "Botga /start bosing va qayta urinib ko'ring"}, 503)
    try:
        p1, u1 = await _upload(bot, chat, "photo", files["photo1"][0], "1.jpg", "📷 1-surat · umumiy ko'rinish")
        p2, u2 = await _upload(bot, chat, "photo", files["photo2"][0], "2.jpg", "📷 2-surat · yaqin ko'rinish")
        if B.db.photo_used(u1) or B.db.photo_used(u2) or u1 == u2:
            return _j({"ok": False, "error": "Bu surat avval ishlatilgan yoki ikki surat bir xil. Yangi surat oling."}, 400)
        vid = (await _upload(bot, chat, "video", files["video"][0], files["video"][1] or "video.mp4", "🎥 Video"))[0] if "video" in files else None
        voice = (await _upload(bot, chat, "voice", files["voice"][0], files["voice"][1] or "izoh.ogg", "🎙 Ovozli izoh"))[0] if "voice" in files else None
    except Exception as e:
        log.exception("ilova fayllari Telegramga yuklanmadi")
        return _j({"ok": False, "error": f"Fayllarni yuklab bo'lmadi: {str(e)[:120]}"}, 502)
    d = dict(cat=cat, lat=lat, lon=lon, text=(text or "🎙 Ovozli izoh ilova qilingan")[:1000], photo1=p1, photo2=p2, uniq1=u1, uniq2=u2,
             video=vid, voice=voice, ai=min(scores), source="app", **w)
    r = await B.create_report(bot, uid, d, chat_id=chat)
    return _j({"ok": True, "merged": False, "id": B.db.code(r["id"]), "org": B.org_name(r),
               "due": ms(r["due"]), "ball": B.ball_for(r), "report": report_json(r, True)})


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
    app = web.Application(client_max_size=64 * 1024 * 1024, middlewares=[cors])
    app.router.add_get("/api/state", state)
    app.router.add_get("/api/me", me)
    app.router.add_post("/api/warn", warn_ok)
    app.router.add_post("/api/report", report)
    app.router.add_get("/api/notices", notices)
    app.router.add_post("/api/broadcast", broadcast)
    app.router.add_get("/api/partners", partners)
    app.router.add_post("/api/partners", partner_edit)
    app.router.add_post("/api/partner_apply", partner_apply)
    app.router.add_get("/api/oversight", oversight)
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
