"""Faol Fuqaro — Telegram bot (aiogram 3).

Ishga tushirish: .env faylida BOT_TOKEN, keyin `python bot.py`.
"""
import asyncio
import csv
import html
import io
import logging
import os
import re
import time
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ChatType, ParseMode
from aiogram.filters import Command, CommandStart, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (BufferedInputFile, CallbackQuery, FSInputFile, InlineKeyboardButton, InlineKeyboardMarkup,
                           InputMediaPhoto, InputMediaVideo, InputProfilePhotoStatic, KeyboardButton, Message,
                           ReactionTypeEmoji, ReplyKeyboardMarkup, ReplyKeyboardRemove, ReplyParameters)
from PIL import Image, ImageFilter, ImageStat

import card
import hudud
import saralash
from db import DB
from texts import (APPEAL_DAYS, CAT_ORG, FAIR, FAKE_MIN, GUIDE, ORGS, SECS, CATS, CHECK_BONUS, CONFIRM_HOURS, DESC_MIN, DUP_RADIUS_M, FAKE_PENALTY, HELP, JOIN_BONUS, MONTH_LIMIT,
                   NIZOM, REWARDS, SOS, STATUS, VIDEO_BONUS, WELCOME, fmt_hours, level,
                   DUP_AUTO_M, MJTK, PRE_REPORT, VIDEO_MAX_S, VIDEO_MIN_S, VOICE_MAX_S)

BASE = os.path.dirname(os.path.abspath(__file__))
log = logging.getLogger("faolfuqaro")


# ---------------- sozlamalar ----------------
def load_env(path):
    env = {}
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip().strip('"').strip("'")
    for k in ("BOT_TOKEN", "OPERATOR_CHAT_ID", "ADMIN_IDS", "WEB_URL", "DB_PATH", "TZ", "PANEL_HOST", "PANEL_PORT", "ONEID_CLIENT_ID", "ONEID_CLIENT_SECRET", "ONEID_REDIRECT", "ONEID_SCOPE", "ONEID_URL", "ONEID_ROLES"):
        # .env fayli ustun: kompyuterdagi boshqa loyihalarning BOT_TOKEN o'zgaruvchisi aralashmasin
        if os.environ.get("FAOL_" + k):
            env[k] = os.environ["FAOL_" + k]
        elif not env.get(k) and os.environ.get(k) and k != "BOT_TOKEN":
            env[k] = os.environ[k]
    return env


ENV = load_env(os.path.join(BASE, ".env"))
# sozlamalar.txt — maxfiy bo'lmagan sozlamalar (operator guruhi, adminlar); .env dagi qiymatlar ustidan yoziladi
SETTINGS = os.path.join(BASE, "sozlamalar.txt")
if os.path.exists(SETTINGS):
    for _line in open(SETTINGS, encoding="utf-8-sig"):
        _line = _line.strip()
        if _line and not _line.startswith("#") and "=" in _line:
            _k, _v = _line.split("=", 1)
            if _k.strip() != "BOT_TOKEN" and _v.strip() and not os.environ.get("FAOL_" + _k.strip()):
                ENV[_k.strip()] = _v.strip()
TOKEN = ENV.get("BOT_TOKEN", "")
OP_CHAT = int(ENV["OPERATOR_CHAT_ID"]) if ENV.get("OPERATOR_CHAT_ID", "").lstrip("-").isdigit() else None
ADMINS = {int(x) for x in ENV.get("ADMIN_IDS", "").replace(" ", "").split(",") if x.lstrip("-").isdigit()}
WEB_URL = ENV.get("WEB_URL") or "https://markazcrm.uz/faolfuqaro/"
PANEL_HOST = ENV.get("PANEL_HOST", "127.0.0.1")
PANEL_PORT = int(ENV.get("PANEL_PORT", "8080") or 8080)
PANEL_URL = f"http://localhost:{PANEL_PORT}/"
TZ = ZoneInfo(ENV.get("TZ", "Asia/Tashkent"))
db = DB(os.path.join(BASE, ENV.get("DB_PATH", "faolfuqaro.db")), TZ)

router = Router()


async def retry(fn, tries=4):
    """Telegram «Too Many Requests» desa — aytilgan vaqt kutib qayta urinadi."""
    from aiogram.exceptions import TelegramRetryAfter
    for i in range(tries):
        try:
            return await fn()
        except TelegramRetryAfter as e:
            if i == tries - 1:
                raise
            log.info("Telegram cheklovi: %s s kutilmoqda", e.retry_after)
            await asyncio.sleep(e.retry_after + 1)


def esc(t):
    return html.escape(t or "", quote=False)


SETUP_PACE = 3.0       # guruhni sozlashda xabarlar orasidagi pauza (Telegram cheklovi ~20 xabar/daqiqa)
FORUM = False          # operatorlar guruhida mavzular (Topics) yoqilganmi
_forum_checked = float("-inf")
BOT_USERNAME = "faolfuqaro_bot"


# ---------------- holatlar ----------------
class R(StatesGroup):
    phone = State()
    near = State()
    danger = State()
    cat = State()
    loc = State()
    dup = State()
    photo1 = State()
    photo2 = State()
    video = State()
    desc = State()
    confirm = State()


class Ap(StatesGroup):
    text = State()


# ---------------- klaviaturalar ----------------
B_NEW, B_MINE, B_BALL, B_SOS, B_NIZOM, B_HELP, B_CANCEL, B_NEAR = (
    "📸 Murojaat yuborish", "📋 Murojaatlarim", "🌿 Yashil ball", "🆘 Favqulodda", "📖 Nizom", "ℹ️ Yordam", "❌ Bekor qilish",
    "🗺 Atrofimdagi murojaatlar")
B_CODE = "🔑 Kirish kodi"


def main_kb():
    return ReplyKeyboardMarkup(resize_keyboard=True, keyboard=[
        [KeyboardButton(text=B_NEW)],
        [KeyboardButton(text=B_MINE), KeyboardButton(text=B_NEAR)],
        [KeyboardButton(text=B_BALL), KeyboardButton(text=B_CODE)],
        [KeyboardButton(text=B_SOS), KeyboardButton(text=B_NIZOM), KeyboardButton(text=B_HELP)]])


def cancel_kb(*extra):
    rows = [[b] for b in extra] + [[KeyboardButton(text=B_CANCEL)]]
    return ReplyKeyboardMarkup(resize_keyboard=True, keyboard=rows)


def ik(rows):
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=t, callback_data=d) for t, d in row] for row in rows])


def sec_kb():
    items = [(f"{v['e']} {v['n']}", f"sec:{k}") for k, v in SECS.items()]
    rows = [items[i:i + 2] for i in range(0, len(items), 2)]
    rows.append([("🔥 Yong'in", "c:yongin"), ("🚗 YHQ buzilishi", "c:yhq")])
    return ik(rows)


def cat_kb(sec):
    rows = [[(f"{c['e']} {c['n']}", f"c:{k}")] for k, c in CATS.items() if c["sec"] == sec]
    rows.append([("⬅️ Bo'limlar", "sec:back")])
    return ik(rows)


SEC_CAPTION = (f"<b>2/6 · Muammo bo'limini tanlang</b>\n{len(CATS)} turdagi muammo, {len(SECS)} bo'lim. "
               "Mas'ul tashkilot va hudud avtomatik aniqlanadi.")
WARN = {
    "elektr": "Simga 8–10 metrdan yaqin bormang.",
    "shkaf": "Shkaf va simlarga tegmang, bolalarni uzoqlashtiring.",
    "ustun": "Ustun ostida turmang, transportni to'xtatmang.",
    "gazhid": "Hid kuchli bo'lsa avval <b>104</b> ga qo'ng'iroq qiling: olov yoqmang, chiroq va elektr jihozlarini yoqib-o'chirmang.",
    "gazquvur": "Gaz sizayotgan bo'lsa avval <b>104</b> ga qo'ng'iroq qiling. Yaqinida olov yoqmang.",
    "bugquvur": "Bug' va qaynoq suvga yaqinlashmang — kuyish xavfi.",
    "lyuk": "Lyuk atrofini imkon bo'lsa belgilab qo'ying (shox, quti), bolalarni uzoqlashtiring.",
    "bino": "Bino ichiga kirmang, atrofidan uzoqroq turing.",
    "tishlash": "Hayvon tishlagan bo'lsa darhol <b>103</b> ga murojaat qiling — quturishga qarshi emlash kerak.",
    "yoqish": "Katta yong'in bo'lsa — darhol <b>101</b>.",
    "svetofor": "Chorrahani ehtiyot bo'lib kesib o'ting.",
}


def op_kb(r):
    rid, st = r["id"], r["status"]
    rows = []
    if st == "yangi":
        rows.append([("✅ Qabul qilish", f"o:acc:{rid}"), ("🚚 Brigada yuborildi", f"o:go:{rid}")])
    elif st in ("qabul", "qayta"):
        rows.append([("🚚 Brigada yuborildi", f"o:go:{rid}"), ("🗓 Rejaga kiritish", f"o:plan:{rid}")])
    if st in ("yangi", "qabul", "qayta", "ishda", "rejada"):
        rows.append([("📸 Bajarildi — surat bilan", f"o:done:{rid}")])
    extra = [("🖼 Barcha suratlar", f"o:media:{rid}")]
    if st in ("yangi", "qabul", "qayta", "ishda", "rejada"):
        extra.append(("↪️ Boshqa tashkilot", f"o:mv:{rid}"))
    rows.append(extra)
    if st in ("yangi", "qabul", "qayta", "ishda", "rejada"):
        rows.append([("🚫 Yolg'on axborot — isbot bilan", f"o:fake:{rid}")])
    return ik(rows)


def org_kb(prefix, skip=None, per_row=2, cur=None):
    items = [(f"{o['e']} {o['s']}" + (" ✓" if k == cur else ""), f"{prefix}{k}") for k, o in ORGS.items() if k != skip]
    return [items[i:i + per_row] for i in range(0, len(items), per_row)]


# ---------------- yordamchilar ----------------
_bytes_cache = {}


async def send_asset(bot, chat_id, name, caption=None, reply_markup=None, **kw):
    """Rasm bir marta yuklanadi, keyin Telegram file_id si bilan darhol yuboriladi (bot qayta ishga tushsa ham)."""
    path = os.path.join(BASE, "assets", f"{name}.png")
    st = os.stat(path)
    key = f"asset:{name}:{st.st_size}:{int(st.st_mtime)}"
    fid = db.kv_get(key)
    if fid:
        try:
            return await bot.send_photo(chat_id, fid, caption=caption, reply_markup=reply_markup, **kw)
        except Exception as e:
            log.info("asset keshi yangilanadi (%s): %s", name, e)
    m = await bot.send_photo(chat_id, FSInputFile(path), caption=caption,
                             reply_markup=reply_markup, **kw)
    if m.photo:
        db.kv_set(key, m.photo[-1].file_id)
    return m


async def file_bytes(bot, file_id):
    if not file_id:
        return None
    if file_id in _bytes_cache:
        return _bytes_cache[file_id]
    buf = io.BytesIO()
    await bot.download(file_id, destination=buf)
    data = buf.getvalue()
    _bytes_cache[file_id] = data
    if len(_bytes_cache) > 48:
        _bytes_cache.pop(next(iter(_bytes_cache)))
    return data


def card_data(r):
    return dict(id=db.code(r["id"]), cat=r["cat"], status=r["status"], created=db.dt(r["created"]), due=db.deadline(r),
                addr=(f"{r['district']}, {r['region']}" if r["region"] else f"{r['lat']:.5f}, {r['lon']:.5f}"),
                joins=len(db.joiners(r["id"])), dist=r["district"] or "GPS nuqta tasdiqlangan", org=org_name(r))


def ball_for(r):
    return CATS[r["cat"]]["b"] + (VIDEO_BONUS if r["video"] else 0)


async def card_bytes(bot, r, with_after=False):
    before, after = await asyncio.gather(file_bytes(bot, r["photo1"]),
                                         file_bytes(bot, r["after_photo"] if with_after else None))
    return await asyncio.to_thread(card.render, card_data(r), before, after, ball_for(r))


async def card_photo(bot, r, with_after=False):
    return BufferedInputFile(await card_bytes(bot, r, with_after), filename=f"{db.code(r['id'])}.jpg")


def org_of(r):
    return r["org"] or CAT_ORG.get(r["cat"], "obod")


def org_name(r):
    return ORGS[org_of(r)]["n"]


def mention(rep):
    name = (rep["name"] or "vakil")[:28]
    return f'<a href="tg://user?id={rep["user_id"]}">{esc(name)}</a>'


def msg_link(chat, msg):
    s = str(chat)
    return f"https://t.me/c/{s[4:]}/{msg}" if s.startswith("-100") else None


async def react(bot, m, emoji="👍", fallback="✅ Qabul qilindi"):
    try:
        await bot.set_message_reaction(m.chat.id, m.message_id, reaction=[ReactionTypeEmoji(emoji=emoji)])
    except Exception:
        try:
            await m.reply(fallback)
        except Exception:
            pass


def is_operator(ev):
    chat = ev.message.chat if isinstance(ev, CallbackQuery) else ev.chat
    uid = ev.from_user.id
    return ((OP_CHAT is not None and chat.id == OP_CHAT) or uid in ADMINS
            or (chat.type == ChatType.PRIVATE and db.rep(uid) is not None))


def area_reps(r):
    return db.reps_for(org_of(r), r["region_id"], r["district_id"])


def sort_of(r):
    s = saralash.analyze(r["cat"], r["text"])
    if r["org"] and r["org"] != s["org"]:
        s["note"] = f"qo'lda «{ORGS[r['org']]['s']}» bo'limiga o'tkazilgan"
    return s


def op_text(r):
    c = CATS[r["cat"]]
    org = ORGS[org_of(r)]
    st, em = STATUS.get(r["status"], (r["status"], "•"))
    due = db.deadline(r)
    late = r["status"] in ("yangi", "qabul", "ishda", "qayta") and db.now() > due
    sort = sort_of(r)
    reps = area_reps(r)
    head = [f"{em} <b>{db.code(r['id'])}</b> · {c['e']} <b>{c['n']}</b>"]
    if c.get("urgent") or sort["danger"]:
        head.append("🚨 <b>SHOSHILINCH</b> — " + (f"xavf belgilari: {', '.join(sort['danger'])}" if sort["danger"] else "xavfli hudud"))
    head.append(f"🏢 <b>{org['n']}</b>" + (f" · {r['district']}" if r["district"] else ""))
    head.append(("👤 " + ", ".join(mention(x) for x in reps[:6]) + " — <b>murojaat sizga tegishli</b>") if reps
                else "👤 Vakil biriktirilmagan · /tashkilot")
    head.append(f"📌 Holat: <b>{st}</b>" + (f" · ⏰ muddat o'tgan ({r['esc']}-bosqich)" if late else ""))
    head.append(f"⏱ Muddat: {due.strftime('%d.%m.%Y %H:%M')} ({fmt_hours(c['h'])})")
    head.append(f"📍 {r['district'] + ', ' + r['region'] + ' · ' if r['region'] else ''}"
                f'<a href="https://maps.google.com/?q={r["lat"]},{r["lon"]}">xaritada</a> · '
                f"👥 qo'shilgan: {len(db.joiners(r['id']))}")
    if r["status"] in ("tekshiruv", "etiroz"):
        head.append("⚖️ <b>Nazoratchi qarorini kutmoqda</b> — muddat to'xtatilgan")
    head.append(f"🤖 Saralash: {sort['note']}" + (f" · surat aniqligi {r['ai']}%" if r["ai"] else ""))
    if r["brigade"]:
        head.append(f"🚚 Brigada: {esc(r['brigade'])}")
    tags = " ".join(x for x in (hudud.tag(r["district"]), hudud.tag(r["region"]), hudud.tag(org["s"])) if x)
    tail = ([""] + ([tags] if tags else []) +
            (["↩️ <i>Javob: shu xabarga Reply — surat = bajarildi, matn = fuqaroga, sana = reja</i>"]
             if r["status"] in ("yangi", "qabul", "qayta", "ishda", "rejada", "tasdiq") else []))
    txt = r["text"] or ""
    for lim in (320, 200, 100, 40):
        t = esc(txt if len(txt) <= lim else txt[:lim - 1] + "…")
        out = "\n".join(head + ["", f"«{t}»"] + tail)
        if len(re.sub(r"<[^>]+>", "", out)) <= 1000:
            return out
    return "\n".join(head)


async def refresh_op(bot, r):
    if not r["op_chat"] or not r["op_msg"]:
        return
    try:
        await bot.edit_message_caption(chat_id=r["op_chat"], message_id=r["op_msg"], caption=op_text(r), reply_markup=op_kb(r))
    except Exception as e:  # xabar o'zgarmagan bo'lishi mumkin
        log.debug("refresh_op: %s", e)


async def op_targets():
    if OP_CHAT is not None:
        return [OP_CHAT]
    return list(ADMINS)


async def notify_ops(bot, text, reply_markup=None):
    for t in await op_targets():
        try:
            await bot.send_message(t, text, reply_markup=reply_markup, disable_web_page_preview=True)
        except Exception as e:
            log.warning("operatorga yuborilmadi %s: %s", t, e)


async def ops_reply(bot, r, text=None, photo=None):
    """Murojaat kartochkasiga javob sifatida (o'sha mavzuda) xabar yuboradi va uni murojaatga bog'laydi."""
    if not r["op_chat"] or not r["op_msg"]:
        if text:
            await notify_ops(bot, text)
        return None
    rp = ReplyParameters(message_id=r["op_msg"], allow_sending_without_reply=True)
    try:
        if photo is not None:
            m = await bot.send_photo(r["op_chat"], photo, caption=text, reply_parameters=rp, message_thread_id=r["thread"])
        else:
            m = await bot.send_message(r["op_chat"], text, reply_parameters=rp, message_thread_id=r["thread"],
                                       disable_web_page_preview=True)
    except Exception as e:
        log.warning("kartochkaga javob yuborilmadi: %s", e)
        return None
    db.map_msg(r["op_chat"], m.message_id, r["id"])
    return m


async def check_forum(bot, force=False):
    global FORUM, _forum_checked
    if OP_CHAT is None or (not force and time.monotonic() - _forum_checked < 120):
        return FORUM
    _forum_checked = time.monotonic()
    try:
        FORUM = bool(getattr(await bot.get_chat(OP_CHAT), "is_forum", False))
    except Exception as e:
        log.warning("guruh ma'lumoti olinmadi: %s", e)
    return FORUM


async def org_thread(bot, org):
    if OP_CHAT is None or not await check_forum(bot):
        return None
    t = db.topic_get(OP_CHAT, org)
    if t:
        return t
    o = ORGS[org]
    try:
        ft = await retry(lambda: bot.create_forum_topic(OP_CHAT, f"{o['e']} {o['s']}", icon_color=o["col"]))
    except Exception as e:
        log.warning("bo'lim ochilmadi (%s): %s", org, e)
        return None
    db.topic_set(OP_CHAT, org, ft.message_thread_id)
    await topic_banner(bot, org, ft.message_thread_id)
    return ft.message_thread_id


def org_caption(org):
    o = ORGS[org]
    cats = [f"{c['e']} {c['n']}" for c in CATS.values() if c["org"] == org]
    return (f"{o['e']} <b>{o['n']}</b>\nBu bo'limga faqat shu tashkilotga tegishli murojaatlar tushadi — "
            "hudud (viloyat, tuman) avtomatik aniqlanadi.\n\n<b>Toifalar:</b>\n" + "\n".join(cats) +
            "\n\n↩️ Javobni murojaat kartochkasiga Reply qilib yozing. Vakil bo'lish: /tashkilot")


async def topic_banner(bot, org, thread):
    key = f"banner:{OP_CHAT}:{org}"
    old = db.kv_get(key)
    if old and old.startswith("v2:"):
        return False
    try:
        m = await retry(lambda: send_asset(bot, OP_CHAT, f"org_{org}", caption=org_caption(org), message_thread_id=thread))
        db.kv_set(key, f"v2:{m.message_id}")
        try:
            await asyncio.sleep(SETUP_PACE)
            await retry(lambda: bot.pin_chat_message(OP_CHAT, m.message_id, disable_notification=True))
        except Exception:
            pass
        return True
    except Exception as e:
        log.warning("bo'lim rasmi yuborilmadi (%s): %s", org, e)
        return False


def photo_quality(data):
    """(ok, izoh). Aniqlik — Laplas filtri dispersiyasi, yorug'lik — o'rtacha yorqinlik."""
    im = Image.open(io.BytesIO(data)).convert("L")
    im.thumbnail((640, 640))
    bright = ImageStat.Stat(im).mean[0]
    lap = im.filter(ImageFilter.Kernel((3, 3), [0, 1, 0, 1, -4, 1, 0, 1, 0], 1, 128))
    w, h = lap.size
    sharp = ImageStat.Stat(lap.crop((4, 4, w - 4, h - 4))).stddev[0]
    if bright < 30:
        return False, f"surat juda qorong'i (yorug'lik {int(bright)}/255)"
    if sharp < 2.2:
        return False, "surat xira — telefonni qimirlatmay, muammoga fokus qilib oling"
    return True, f"aniqlik {min(99, int(60 + sharp * 3))}%"


def photo_score(data):
    ok, why = photo_quality(data)
    return ok, why, (int(why.split()[1].rstrip("%")) if ok else 0)


# ---------------- /start va ro'yxat ----------------
@router.message(CommandStart(), F.chat.type == ChatType.PRIVATE)
async def start(m: Message, state: FSMContext, bot: Bot):
    await state.clear()
    arg = (m.text or "").split(maxsplit=1)[1].strip() if len((m.text or "").split()) > 1 else ""
    if arg == "login":
        return await send_code(m, state)
    if arg.startswith("login_") and 6 <= len(arg) <= 40:
        return await login_start(m, state, arg[6:])
    if arg.startswith("cat_") and arg[4:] in CATS:
        return await new_report(m, state, bot, pre=arg[4:])
    if arg.startswith("join_") and arg[5:].isdigit():
        return await join_link(m, state, bot, int(arg[5:]))
    if arg == "murojaat":
        return await new_report(m, state, bot)
    if arg.startswith("vakil_"):
        return await vakil_join(m, bot, arg[6:])
    if arg == "rep" and db.rep(m.from_user.id):
        return await vakil_welcome(m, bot, db.rep(m.from_user.id)["org"])
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🌐 Veb-portal va jonli xarita", url=WEB_URL)]]) if WEB_URL.startswith("http") else None
    await send_asset(bot, m.chat.id, "welcome", caption=WELCOME, reply_markup=kb)
    if not db.user(m.from_user.id) or not db.user(m.from_user.id)["phone"]:
        await ask_phone(m, state)
    else:
        await m.answer("Quyidagi menyudan tanlang 👇", reply_markup=main_kb())


async def ask_phone(m: Message, state: FSMContext, then=None):
    await state.set_state(R.phone)
    await state.update_data(then=then)
    await m.answer("🔐 Murojaat rasmiy bo'lishi uchun telefon raqamingizni tasdiqlang. "
                   "Raqamingiz ochiq e'lon qilinmaydi.",
                   reply_markup=ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True, keyboard=[
                       [KeyboardButton(text="📱 Raqamni yuborish", request_contact=True)], [KeyboardButton(text=B_CANCEL)]]))


@router.message(R.phone, F.contact)
async def got_phone(m: Message, state: FSMContext, bot: Bot):
    if m.contact.user_id != m.from_user.id:
        await m.answer("Faqat o'zingizning raqamingizni yuboring (tugma orqali).")
        return
    phone = m.contact.phone_number.lstrip("+")
    if db.phone_taken(phone, m.from_user.id):
        await m.answer("Bu raqam boshqa hisobga bog'langan. Bitta shaxs — bitta hisob.")
        return
    db.save_user(m.from_user.id, phone, m.from_user.full_name)
    d = await state.get_data()
    then = d.get("then")
    await state.clear()
    if not db.warned(m.from_user.id):
        if then and (then == "code" or then.startswith("login:")):
            # sayt/ilovaga kirish to'xtamaydi; ogohlantirish murojaat yuborishdan oldin majburiy
            await after_phone(m, state, bot, then)
            return await show_warning(m, None)
        await m.answer("✅ Raqam tasdiqlandi.", reply_markup=main_kb())
        return await show_warning(m, then)
    await after_phone(m, state, bot, then)


async def show_warning(m: Message, then=None):
    """MJtK 199 — mas'uliyat haqida ogohlantirish. Rozilik bosilmaguncha murojaat yuborib bo'lmaydi."""
    await m.answer(MJTK, reply_markup=ik([[("✅ Tanishdim va roziman", f"wn:{then or ''}"[:64])]]))


@router.callback_query(F.data.startswith("wn:"))
async def warning_ok(q: CallbackQuery, state: FSMContext, bot: Bot):
    db.set_warned(q.from_user.id)
    await q.message.edit_reply_markup(reply_markup=None)
    await q.answer("Rahmat! Endi murojaat yuborishingiz mumkin.")
    await after_phone(q.message.model_copy(update={"from_user": q.from_user}), state, bot, q.data[3:] or None)


async def after_phone(m: Message, state: FSMContext, bot: Bot, then=None):
    if then == "code":
        await m.answer("✅ Raqam tasdiqlandi.", reply_markup=main_kb())
        return await send_code(m, state)
    if then and then.startswith("login:"):
        db.login_set(then[6:], m.from_user.id)
        await m.answer("✅ <b>Raqam tasdiqlandi.</b>\nSayt yoki ilovaga qayting — kirish avtomatik davom etadi.\n\n"
                       "🔒 Ismingiz va raqamingiz ommaga ham, tashkilotga ham ko'rsatilmaydi.", reply_markup=main_kb())
        return
    if then and then.startswith("new"):
        return await new_report(m, state, bot, pre=then[4:] or None)
    await m.answer("Quyidagi menyudan tanlang 👇", reply_markup=main_kb())


@router.message(R.phone, ~F.text.startswith("/"))
async def phone_other(m: Message, state: FSMContext):
    if m.text == B_CANCEL:
        await state.clear()
        await m.answer("Bekor qilindi.", reply_markup=main_kb())
        return
    await m.answer("Iltimos, «📱 Raqamni yuborish» tugmasini bosing.")


# ---------------- sayt/ilova uchun Telegram orqali kirish ----------------
@router.message(Command("kod"), F.chat.type == ChatType.PRIVATE)
@router.message(F.text == B_CODE, F.chat.type == ChatType.PRIVATE)
async def send_code(m: Message, state: FSMContext):
    """Raqami tasdiqlangan fuqaroga 6 xonali bir martalik kirish kodi."""
    u = db.user(m.from_user.id)
    if not u or not u["phone"]:
        await state.set_state(R.phone)
        await state.update_data(then="code")
        return await m.answer("🔐 <b>Faol Fuqaro'ga kirish</b>\nAvval telefon raqamingizni tasdiqlang — pastdagi tugmani bosing. "
                              "Raqam Telegram'dan olinadi, terish shart emas.",
                              reply_markup=ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True, keyboard=[
                                  [KeyboardButton(text="📱 Raqamni ulashish", request_contact=True)], [KeyboardButton(text=B_CANCEL)]]))
    code = db.code_new(m.from_user.id)
    await m.answer(f"🔑 <b>Kirish kodingiz:</b>  <code>{code}</code>\n\n"
                   "Kodni Faol Fuqaro ilovasi yoki saytidagi «Telegram orqali kirish» oynasiga kiriting.\n"
                   "Kod <b>5 daqiqa</b> amal qiladi va bir marta ishlatiladi.\n\n"
                   "⚠️ Kodni hech kimga bermang. Faol Fuqaro xodimlari kod so'ramaydi.", reply_markup=main_kb())



async def login_start(m: Message, state: FSMContext, code: str):
    if not code.isalnum():
        return await m.answer("Kirish havolasi noto'g'ri. Saytdagi «Telegram orqali kirish» tugmasini qayta bosing.")
    u = db.user(m.from_user.id)
    if u and u["phone"]:
        db.login_set(code, m.from_user.id)
        return await m.answer("✅ <b>Kirish tasdiqlandi.</b> Sayt yoki ilovaga qayting.\n"
                              f"Raqam: +{u['phone'][:5]} ••• •• {u['phone'][-2:]}", reply_markup=main_kb())
    await state.set_state(R.phone)
    await state.update_data(then="login:" + code)
    await m.answer("🔐 <b>Faol Fuqaro'ga kirish</b>\nTelefon raqamingizni tasdiqlang — pastdagi tugmani bosing. "
                   "Raqam Telegram'dan olinadi, terish shart emas.",
                   reply_markup=ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True, keyboard=[
                       [KeyboardButton(text="📱 Raqamni ulashish", request_contact=True)], [KeyboardButton(text=B_CANCEL)]]))


# ---------------- boshqalarning murojaatlari (shaxsiy ma'lumotsiz) ----------------
def public_line(r, dist=None):
    st, em = STATUS.get(r["status"], ("—", "•"))
    c = CATS[r["cat"]]
    return (f"{c['e']} <b>{c['n']}</b> · {em} {st}" + (f" · {int(dist)} m" if dist is not None else "")
            + f"\n   {db.code(r['id'])} · {len(db.joiners(r['id'])) + 1} kishi ko'rdi")


@router.message(F.text == B_NEAR, F.chat.type == ChatType.PRIVATE)
@router.message(Command("atrof"), F.chat.type == ChatType.PRIVATE)
async def near_ask(m: Message, state: FSMContext):
    await state.set_state(R.near)
    await m.answer("🗺 <b>Atrofimdagi murojaatlar</b>\nJoylashuvingizni yuboring — 3 km radiusdagi ochiq murojaatlarni ko'rsataman.\n"
                   "🔒 Boshqalarning ismi, raqami, aniq manzili va izohi ko'rsatilmaydi.",
                   reply_markup=cancel_kb(KeyboardButton(text="📍 Joylashuvni yuborish", request_location=True)))


@router.message(R.near, F.location)
async def near_list(m: Message, state: FSMContext):
    await state.clear()
    rows = db.near_all(m.location.latitude, m.location.longitude, 3000)
    if not rows:
        return await m.answer("Yaqin atrofda ochiq murojaat yo'q. 👍", reply_markup=main_kb())
    kb = [[(f"👁 Men ham ko'rdim · {db.code(r['id'])}", f"jn:{r['id']}")] for r, _ in rows if r["user_id"] != m.from_user.id][:6]
    await m.answer("🗺 <b>3 km radiusda</b>\n\n" + "\n".join(public_line(r, d) for r, d in rows), reply_markup=ik(kb) if kb else main_kb())
    if kb:
        await m.answer("«Men ham ko'rdim» — murojaat og'irligi oshadi, hal bo'lganda +5 ball.", reply_markup=main_kb())


async def join_link(m: Message, state: FSMContext, bot: Bot, rid: int):
    r = db.get(rid) or db.get(rid - 24500)
    if not r or r["status"] in ("hal", "rad"):
        return await m.answer("Bu murojaat yopilgan yoki topilmadi. Rahmat! 🙏", reply_markup=main_kb())
    await bot.send_photo(m.chat.id, await card_photo(bot, r), caption=public_line(r) + "\n\n🔒 Arizachi ma'lumotlari ko'rsatilmaydi.",
                         reply_markup=ik([[("👁 Men ham ko'rdim", f"jn:{r['id']}")]]))


@router.callback_query(F.data.startswith("jn:"))
async def join_cb(q: CallbackQuery, state: FSMContext):
    r = db.get(int(q.data[3:]))
    u = db.user(q.from_user.id)
    if not u or not u["phone"]:
        await q.answer("Avval telefon raqamingizni tasdiqlang: /start", show_alert=True)
        return
    if not r or r["status"] in ("hal", "rad"):
        await q.answer("Murojaat yopilgan.", show_alert=True)
        return
    if r["user_id"] == q.from_user.id:
        await q.answer("Bu sizning murojaatingiz.", show_alert=True)
        return
    ok = db.join(r["id"], q.from_user.id)
    await q.answer(f"Qo'shildingiz! Hal bo'lganda +{JOIN_BONUS} ball." if ok else "Siz allaqachon qo'shilgansiz.", show_alert=True)


# ---------------- umumiy buyruqlar ----------------
@router.message(F.text == B_CANCEL)
@router.message(Command("bekor"))
async def cancel(m: Message, state: FSMContext):
    await state.clear()
    await m.answer("Bekor qilindi. Menyu 👇", reply_markup=main_kb() if m.chat.type == ChatType.PRIVATE else ReplyKeyboardRemove())


@router.message(Command("sos"))
@router.message(F.text == B_SOS)
async def sos(m: Message, bot: Bot):
    await send_asset(bot, m.chat.id, "sos", caption=SOS)


@router.message(Command("nizom"))
@router.message(F.text == B_NIZOM)
async def nizom(m: Message, bot: Bot):
    await send_asset(bot, m.chat.id, "talablar", caption="📸 <b>Surat va video talablari</b>")
    await m.answer(NIZOM)


@router.message(Command("yordam", "help"))
@router.message(F.text == B_HELP)
async def help_(m: Message):
    await m.answer(HELP)


@router.message(F.migrate_to_chat_id)
async def migrated(m: Message, bot: Bot):
    """Guruh supergroupga aylansa, operator chat ID avtomatik yangilanadi."""
    global OP_CHAT
    if OP_CHAT is not None and m.chat.id == OP_CHAT:
        OP_CHAT = m.migrate_to_chat_id
        path = SETTINGS
        try:
            lines = open(path, encoding="utf-8-sig").read().splitlines() if os.path.exists(path) else []
            lines = [l for l in lines if not l.startswith("OPERATOR_CHAT_ID=")] + [f"OPERATOR_CHAT_ID={OP_CHAT}"]
            open(path, "w", encoding="utf-8").write("\n".join(lines) + "\n")
        except OSError:
            log.exception("sozlamalar.txt yangilanmadi")
        log.info("Operator guruhi yangi ID ga o'tdi: %s", OP_CHAT)
        await check_forum(bot, force=True)


@router.message(Command("menid"))
async def menid(m: Message):
    await m.answer(f"Sizning Telegram ID: <code>{m.from_user.id}</code>")


@router.message(Command("guruh"))
async def guruh(m: Message):
    await m.answer(f"Bu chat ID: <code>{m.chat.id}</code>\nsozlamalar.txt faylidagi OPERATOR_CHAT_ID ga yozing va botni qayta ishga tushiring.")


# ---------------- murojaat oqimi ----------------
@router.message(Command("murojaat"), F.chat.type == ChatType.PRIVATE)
@router.message(F.text == B_NEW, F.chat.type == ChatType.PRIVATE)
async def new_report(m: Message, state: FSMContext, bot: Bot, pre=None):
    u = db.user(m.from_user.id)
    if not u or not u["phone"]:
        await ask_phone(m, state, then="new:" + (pre or ""))
        return
    await state.clear()
    if not db.warned(m.from_user.id):
        return await show_warning(m, "new:" + (pre or ""))
    await state.set_state(R.danger)
    if pre:
        await state.update_data(pre=pre)
    await m.answer(PRE_REPORT + "\n\n<b>1/6 · Xavf tekshiruvi</b>\n\nHozir kimningdir <b>hayoti yoki sog'lig'iga xavf</b> bormi?\n"
                   "<i>Yong'in, uzilib tushgan tok simi, gaz hidi, bino qulashi, jarohat.</i>",
                   reply_markup=ik([[("🆘 Ha, xavf bor", "d:1")], [("✅ Yo'q, xavf yo'q", "d:0")]]))


@router.callback_query(R.danger, F.data.startswith("d:"))
async def danger(q: CallbackQuery, state: FSMContext, bot: Bot):
    await q.message.edit_reply_markup(reply_markup=None)
    if q.data == "d:1":
        await state.clear()
        await send_asset(bot, q.message.chat.id, "sos", caption=SOS, reply_markup=ik([[("Xavf o'tdi, boshqa muammo", "again")]]))
    else:
        pre = (await state.get_data()).get("pre")
        if pre in CATS:
            await q.answer()
            return await set_cat(q.message, state, pre)
        await state.set_state(R.cat)
        await send_asset(bot, q.message.chat.id, "toifalar", caption=SEC_CAPTION, reply_markup=sec_kb())
    await q.answer()


@router.callback_query(F.data == "again")
async def again(q: CallbackQuery, state: FSMContext, bot: Bot):
    await q.answer()
    await new_report(q.message.model_copy(update={"from_user": q.from_user}), state, bot)


@router.callback_query(R.cat, F.data.startswith("sec:"))
async def choose_sec(q: CallbackQuery):
    k = q.data[4:]
    try:
        if k in SECS:
            await q.message.edit_caption(caption=f"<b>2/6 · {SECS[k]['e']} {SECS[k]['n']}</b>\nMuammo turini tanlang:",
                                         reply_markup=cat_kb(k))
        else:
            await q.message.edit_caption(caption=SEC_CAPTION, reply_markup=sec_kb())
    except Exception as e:
        log.debug("choose_sec: %s", e)
    await q.answer()


@router.callback_query(R.cat, F.data.startswith("c:"))
async def choose_cat(q: CallbackQuery, state: FSMContext, bot: Bot):
    k = q.data[2:]
    await q.message.edit_reply_markup(reply_markup=None)
    await q.answer()
    if k == "yongin":
        await state.clear()
        await send_asset(bot, q.message.chat.id, "sos", caption=SOS)
        return
    if k == "yhq":
        await state.clear()
        await q.message.answer("🚗 Yo'l harakati qoidabuzarliklari IIV tizimida qabul qilinadi: <b>dyhxx.ejarima.uz</b>\n"
                               "Videoregistrator yozuvi 120 soniyagacha, sana va vaqt ko'rinishi va 3 ish kuni ichida "
                               "yuborilishi kerak.", reply_markup=main_kb())
        return
    await set_cat(q.message, state, k)


async def set_cat(msg, state, k):
    c = CATS[k]
    await state.update_data(cat=k)
    await state.set_state(R.loc)
    warn = f"\n\n⚠️ <b>Ehtiyot bo'ling.</b> {WARN[k]}" if k in WARN else ""
    await msg.answer(f"{c['e']} <b>{c['n']}</b> → {c['o']}, muddat {fmt_hours(c['h'])}.{warn}\n\n"
                           "<b>3/6 · Joylashuv</b>\nMuammo turgan joydan «📍 Joylashuvni yuborish» tugmasini bosing.",
                           reply_markup=cancel_kb(KeyboardButton(text="📍 Joylashuvni yuborish", request_location=True)))


@router.message(R.loc, F.location)
async def got_loc(m: Message, state: FSMContext):
    if m.forward_origin or m.venue:
        await m.answer("Joylashuvni o'zingiz, hozir turgan joydan yuboring (tugma orqali).")
        return
    lat, lon = m.location.latitude, m.location.longitude
    w = hudud.where(lat, lon)
    if not w:
        await m.answer("📍 Bu nuqta O'zbekiston hududidan tashqarida. Muammo turgan joydan qayta yuboring.")
        return
    d = await state.update_data(lat=lat, lon=lon, **w)
    await m.answer(f"📍 Hudud aniqlandi: <b>{w['district']}</b>, {w['region']}")
    same = db.nearby_open(d["cat"], lat, lon, DUP_AUTO_M)
    if same:
        await state.clear()
        res = await merge_duplicate(m.bot, same[0], m.from_user.id)
        return await m.answer(res["text"], reply_markup=main_kb())
    near = db.nearby_open(d["cat"], lat, lon, DUP_RADIUS_M)
    if near:
        r, dist = near
        await state.set_state(R.dup)
        await state.update_data(dup=r["id"])
        st, em = STATUS[r["status"]]
        await m.answer(f"🔁 <b>{int(dist)} m</b> naridagi shu muammo allaqachon yuborilgan: <b>{db.code(r['id'])}</b> ({em} {st}), "
                       f"{len(db.joiners(r['id']))} kishi qo'shilgan.\n\nQo'shilsangiz murojaat og'irligi oshadi va hal bo'lganda +{JOIN_BONUS} ball olasiz.",
                       reply_markup=ik([[("➕ Qo'shilish", f"j:{r['id']}")], [("Bu boshqa muammo", "j:0")]]))
        return
    await ask_photo(m, state, 1)


@router.message(R.loc, ~F.text.startswith("/"))
async def loc_other(m: Message):
    await m.answer("📍 Iltimos, «Joylashuvni yuborish» tugmasini bosing. (Telefonda GPS yoqilgan bo'lsin.)")


@router.callback_query(R.dup, F.data.startswith("j:"))
async def dup_choice(q: CallbackQuery, state: FSMContext):
    await q.message.edit_reply_markup(reply_markup=None)
    await q.answer()
    rid = int(q.data[2:])
    if rid:
        r = db.get(rid)
        if r["user_id"] == q.from_user.id:
            await q.message.answer("Bu murojaatni o'zingiz yuborgansiz 🙂", reply_markup=main_kb())
        elif db.join(rid, q.from_user.id):
            db.log(rid, r["status"], "Yana bir fuqaro qo'shildi")
            await refresh_op(q.bot, db.get(rid))
            await q.message.answer(f"✅ Siz <b>{db.code(rid)}</b> ga qo'shildingiz. Holat o'zgarsa xabar beraman.", reply_markup=main_kb())
        else:
            await q.message.answer("Siz bu murojaatga avval qo'shilgansiz.", reply_markup=main_kb())
        await state.clear()
        return
    await ask_photo(q.message, state, 1)


async def merge_duplicate(bot, r, uid):
    """Takroriy murojaat: yangi murojaat ochilmaydi, fuqaro mavjudiga qo'shiladi. Hal bo'lganda hammaga xabar boradi."""
    code = db.code(r["id"])
    if r["user_id"] == uid:
        return dict(ok=True, merged=True, id=code, text=f"🔁 Bu joydagi shu muammoni o'zingiz allaqachon yuborgansiz: <b>{code}</b>. "
                                                       "Holatini «📋 Murojaatlarim» bo'limida kuzating.")
    fresh = db.join(r["id"], uid)
    org = org_name(r)
    if fresh:
        db.log(r["id"], r["status"], "Takroriy murojaat avtomatik birlashtirildi")
        n = len(db.joiners(r["id"])) + 1
        await refresh_op(bot, db.get(r["id"]))
        await ops_reply(bot, r, f"🔁 <b>{code}</b>: shu joydan takroriy murojaat keldi va birlashtirildi — endi <b>{n}</b> fuqaro kutmoqda.")
        db.notice_add(uid, f"{code} — takroriy murojaat", f"Bu muammo allaqachon {org} tomonidan ko'rib chiqilmoqda. "
                      f"Siz unga qo'shildingiz: hal bo'lganda xabar olasiz va +{JOIN_BONUS} ball.", rid=r["id"], kind="merge")
    st, em = STATUS[r["status"]]
    return dict(ok=True, merged=True, id=code, text=(
        f"🔁 <b>Takroriy murojaat</b>\n\nAynan shu joyda ({DUP_AUTO_M} m ichida) bu muammo allaqachon yuborilgan: <b>{code}</b>.\n"
        f"🏢 Uni <b>{org}</b> ko'rib chiqmoqda · holati: {em} {st}.\n\n"
        + (f"✅ Murojaatingiz unga avtomatik birlashtirildi. Hal bo'lganda sizga ham xabar keladi va +{JOIN_BONUS} ball olasiz."
           if fresh else "Siz bu murojaatga avval qo'shilgansiz — holat o'zgarsa xabar beraman.")))


async def ask_photo(m: Message, state: FSMContext, k):
    await state.set_state(R.photo1 if k == 1 else R.photo2)
    txt = ("<b>4/6 · 1-surat: umumiy ko'rinish</b>\nJoy taniladigan qilib, hozir suratga oling (📎 → Kamera)."
           if k == 1 else "<b>4/6 · 2-surat: yaqin ko'rinish</b>\nMuammoning o'zini aniq, yaqindan oling.")
    await m.answer(txt, reply_markup=cancel_kb())


@router.message(StateFilter(R.photo1, R.photo2), F.photo)
async def got_photo(m: Message, state: FSMContext, bot: Bot):
    if m.forward_origin:
        await m.answer("Boshqa joydan uzatilgan surat qabul qilinmaydi. Hozir o'zingiz suratga oling.")
        return
    p = m.photo[-1]
    if max(p.width, p.height) < 800:
        await m.answer(f"Surat o'lchami kichik ({p.width}×{p.height}). Kamida 800 piksel bo'lsin — kameradan to'g'ridan-to'g'ri oling.")
        return
    if db.photo_used(p.file_unique_id):
        await m.answer("Bu surat avval boshqa murojaatda ishlatilgan. Yangi surat oling.")
        return
    ok, why, sc = await asyncio.to_thread(photo_score, await file_bytes(bot, p.file_id))
    if not ok:
        await m.answer(f"❌ Sifat tekshiruvi: {why}. Qayta suratga oling.")
        return
    cur = await state.get_state()
    if cur == R.photo1.state:
        await state.update_data(photo1=p.file_id, uniq1=p.file_unique_id, ai=sc)
        await m.answer(f"✅ Qabul qilindi · {why}")
        await ask_photo(m, state, 2)
    else:
        d = await state.get_data()
        if d.get("uniq1") == p.file_unique_id:
            await m.answer("Ikkinchi surat birinchisidan farq qilishi kerak.")
            return
        await state.update_data(photo2=p.file_id, uniq2=p.file_unique_id)
        await state.set_state(R.video)
        await m.answer(f"✅ Qabul qilindi · {why}\n\n<b>5/6 · Video (ixtiyoriy)</b>\n"
                       f"Muammo harakatda ko'rinsa (oqayotgan suv, uchqun, tiqilib qolgan transport) — video yuboring, +{VIDEO_BONUS} ball:\n"
                       f"• 🎥 <b>oddiy video</b> — 📎 → Kamera → video, yoki\n"
                       f"• ⭕ <b>dumaloq video-xabar</b> — mikrofon tugmasini bir marta bosib kamera belgisiga o'tkazing va bosib turing.\n"
                       f"Davomiyligi {VIDEO_MIN_S}–{VIDEO_MAX_S} soniya. Kerak bo'lmasa — o'tkazib yuboring.",
                       reply_markup=ik([[("⏭ Videosiz davom etish", "v:skip")]]))


@router.message(StateFilter(R.photo1, R.photo2), F.document)
async def photo_as_doc(m: Message):
    await m.answer("Suratni fayl sifatida emas, oddiy surat qilib yuboring (📎 → Kamera).")


@router.message(StateFilter(R.photo1, R.photo2), ~F.text.startswith("/"))
async def photo_other(m: Message):
    await m.answer("📸 Surat kutilmoqda. Bekor qilish uchun «❌ Bekor qilish».")


@router.message(R.video, F.video | F.video_note)
async def got_video(m: Message, state: FSMContext):
    v = m.video or m.video_note
    if m.forward_origin:
        return await m.answer("Boshqa joydan uzatilgan video qabul qilinmaydi. Joyida o'zingiz oling.")
    if not VIDEO_MIN_S <= (v.duration or 0) <= VIDEO_MAX_S:
        await m.answer(f"Video davomiyligi {v.duration} s. {VIDEO_MIN_S}–{VIDEO_MAX_S} soniya bo'lishi kerak.")
        return
    await state.update_data(video=v.file_id)
    await m.answer(("⭕ Dumaloq video" if m.video_note else "🎥 Video") + f" qabul qilindi · +{VIDEO_BONUS} ball")
    await ask_desc(m, state)


@router.callback_query(R.video, F.data == "v:skip")
async def skip_video(q: CallbackQuery, state: FSMContext):
    await q.message.edit_reply_markup(reply_markup=None)
    await q.answer()
    await ask_desc(q.message, state)


@router.message(R.video, ~F.text.startswith("/"))
async def video_other(m: Message):
    await m.answer("🎥 Oddiy yoki dumaloq video yuboring, yoki «Videosiz davom etish» tugmasini bosing.")


async def ask_desc(m: Message, state: FSMContext):
    await state.set_state(R.desc)
    await m.answer("<b>6/6 · Izoh</b>\nNima bo'ldi, qachondan beri, kimga xalaqit beryapti?\n\n"
                   f"✍️ Matn bilan yozing (kamida {DESC_MIN} belgi) <b>yoki</b>\n"
                   f"🎙 <b>ovozli xabar</b> yuboring — mikrofon tugmasini bosib gapiring (2–{VOICE_MAX_S} soniya).", reply_markup=cancel_kb())


@router.message(R.desc, F.voice)
async def got_voice(m: Message, state: FSMContext, bot: Bot):
    v = m.voice
    if m.forward_origin:
        return await m.answer("Uzatilgan ovozli xabar qabul qilinmaydi — o'zingiz gapiring.")
    if not 2 <= (v.duration or 0) <= VOICE_MAX_S:
        return await m.answer(f"Ovozli xabar {v.duration} s. 2–{VOICE_MAX_S} soniya bo'lsin.")
    d = await state.get_data()
    await state.update_data(voice=f"voice:{v.file_id}")
    if d.get("text"):
        return await to_confirm(m, state, bot, d["text"])
    await m.answer("🎙 Ovozli izoh qabul qilindi.\nXohlasangiz qisqa matn ham yozing yoki shu holicha davom eting.",
                   reply_markup=ik([[("➡️ Matnsiz davom etish", "dv:go")]]))


@router.callback_query(R.desc, F.data == "dv:go")
async def voice_only(q: CallbackQuery, state: FSMContext, bot: Bot):
    await q.message.edit_reply_markup(reply_markup=None)
    await q.answer()
    d = await state.get_data()
    if not d.get("voice"):
        return await ask_desc(q.message, state)
    await to_confirm(q.message, state, bot, "🎙 Ovozli izoh ilova qilingan")


@router.message(R.desc, F.text, ~F.text.startswith("/"))
async def got_desc(m: Message, state: FSMContext, bot: Bot):
    t = m.text.strip()
    if t == B_CANCEL:
        return await cancel(m, state)
    d = await state.get_data()
    if len(t) < DESC_MIN and not d.get("voice"):
        await m.answer(f"Batafsilroq yozing (kamida {DESC_MIN} belgi) yoki 🎙 ovozli xabar yuboring.")
        return
    await to_confirm(m, state, bot, t)


async def to_confirm(m: Message, state: FSMContext, bot: Bot, t: str):
    d = await state.update_data(text=t[:1000])
    await state.set_state(R.confirm)
    c = CATS[d["cat"]]
    preview = dict(id="FF-·····", cat=d["cat"], status="yangi", created=db.now(), due=db.now() + timedelta(hours=c["h"]),
                   addr=(f"{d['district']}, {d['region']}" if d.get("region") else f"{d['lat']:.5f}, {d['lon']:.5f}"), joins=0,
                   dist=d.get("district") or "GPS nuqta tasdiqlangan")
    img = await asyncio.to_thread(card.render, preview, await file_bytes(bot, d["photo1"]), None, c["b"] + (VIDEO_BONUS if d.get("video") else 0))
    await m.answer_photo(BufferedInputFile(img, "preview.jpg"),
                         caption=f"<b>Tekshiring</b>\n{c['e']} {c['n']}\n🏢 {ORGS[saralash.analyze(d['cat'], t)['org']]['n']}\n"
                                 f"📍 {d.get('district', '')}, {d.get('region', '')}\n⏱ Muddat: {fmt_hours(c['h'])}\n"
                                 f"📷 2 ta surat{' + video' if d.get('video') else ''}{' + 🎙 ovozli izoh' if d.get('voice') else ''}\n📝 {esc(t[:300])}",
                         reply_markup=ik([[("✅ Yuborish", "s:ok")], [("↩️ Qaytadan boshlash", "s:no")]]))
    await m.answer("👆 Ma'lumotlar to'g'ri bo'lsa, «Yuborish» ni bosing.", reply_markup=main_kb())


@router.callback_query(R.confirm, F.data.startswith("s:"))
async def submit(q: CallbackQuery, state: FSMContext, bot: Bot):
    await q.message.edit_reply_markup(reply_markup=None)
    await q.answer()
    if q.data == "s:no":
        await state.clear()
        return await new_report(q.message.model_copy(update={"from_user": q.from_user}), state, bot)
    d = await state.get_data()
    await state.clear()
    try:
        await bot.send_chat_action(q.message.chat.id, "upload_photo")
    except Exception:
        pass
    await create_report(bot, q.from_user.id, d, chat_id=q.message.chat.id)


async def create_report(bot, uid, d, chat_id=None):
    """Murojaatni yaratadi, fuqaroga kartochka va tashkilotga yuboradi. Bot ham, ilova (api/report) ham shuni chaqiradi."""
    rid = db.create(uid, d)
    if d.get("region_id"):
        db.set(rid, region_id=d["region_id"], region=d["region"], district_id=d["district_id"], district=d["district"])
    sort = saralash.analyze(d["cat"], d["text"])
    if sort["org"] != CAT_ORG[d["cat"]]:
        db.set(rid, org=sort["org"])
        db.log(rid, "yangi", f"Avtomatik saralash: {ORGS[sort['org']]['n']} ga yo'naltirildi")
    r = db.get(rid)
    img = await card_bytes(bot, r)

    src = " · 📱 ilovadan" if d.get("source") == "app" else ""

    async def to_citizen():
        m = await bot.send_photo(chat_id or uid, BufferedInputFile(img, f"{db.code(rid)}.jpg"),
                                 caption=f"✅ <b>Murojaat qabul qilindi: {db.code(rid)}</b>{src}\n\n🏢 {org_name(r)}\n"
                                         f"📍 {r['district'] or ''}, {r['region'] or ''}\n⏱ Muddat: "
                                         f"{db.deadline(r).strftime('%d.%m.%Y %H:%M')}\n\nTashkilot javobi shu chatga keladi. "
                                         f"Qo'shimcha ma'lumot yubormoqchi bo'lsangiz — shu xabarga <b>Reply</b> qiling.\n"
                                         f"Tasdiqlasangiz +{ball_for(r)} Yashil ball.", reply_markup=main_kb())
        db.map_msg(m.chat.id, m.message_id, rid)

    db.notice_add(uid, f"{db.code(rid)} qabul qilindi", f"{CATS[r['cat']]['n']} · {org_name(r)} ga yuborildi. "
                  f"Muddat: {db.deadline(r).strftime('%d.%m.%Y %H:%M')}.", rid=rid, kind="new")
    # fuqaroga javob va tashkilotga kartochka bir vaqtda ketadi
    for res in await asyncio.gather(to_citizen(), send_to_ops(bot, r, img=img), return_exceptions=True):
        if isinstance(res, Exception):
            log.error("yuborishda xato: %s", res)
    if r["voice"]:
        await send_voice_ops(bot, db.get(rid))
    return db.get(rid)


async def send_voice_ops(bot, r):
    """Ovozli izohni tashkilot kartochkasiga javob sifatida qo'shadi."""
    if not r["op_chat"]:
        return
    kind, fid = (r["voice"].split(":", 1) + [""])[:2]
    kw = dict(caption=f"🎙 {db.code(r['id'])} — fuqaroning ovozli izohi", reply_to_message_id=r["op_msg"])
    if r["thread"]:
        kw["message_thread_id"] = r["thread"]
    try:
        send = {"voice": bot.send_voice, "audio": bot.send_audio}.get(kind, bot.send_document)
        m = await send(r["op_chat"], fid, **kw)
        db.map_msg(r["op_chat"], m.message_id, r["id"])
    except Exception as e:
        log.warning("ovozli izoh yuborilmadi: %s", e)


async def send_to_ops(bot, r, img=None):
    targets = await op_targets()
    if not targets:
        log.warning("OPERATOR_CHAT_ID ham, ADMIN_IDS ham yo'q — %s hech kimga yuborilmadi", db.code(r["id"]))
        return
    t = targets[0]
    img = img or await card_bytes(bot, r)
    thread = await org_thread(bot, org_of(r)) if t == OP_CHAT else None
    kw = dict(caption=op_text(r), reply_markup=op_kb(r))
    try:
        msg = await bot.send_photo(t, BufferedInputFile(img, f"{db.code(r['id'])}.jpg"), message_thread_id=thread, **kw)
    except Exception as e:
        if not thread:
            log.error("operatorga yuborishda xato: %s", e)
            return
        log.warning("bo'limga yuborilmadi (%s) — umumiy chatga", e)
        db.topic_set(t, org_of(r), None)
        thread = None
        try:
            msg = await bot.send_photo(t, BufferedInputFile(img, f"{db.code(r['id'])}.jpg"), **kw)
        except Exception as e2:
            log.error("operatorga yuborishda xato: %s", e2)
            return
    db.set(r["id"], op_chat=t, op_msg=msg.message_id, thread=thread)
    db.map_msg(t, msg.message_id, r["id"])
    r = db.get(r["id"])
    jobs = [notify_reps(bot, r, msg)]
    if thread and (CATS[r["cat"]].get("urgent") or sort_of(r)["danger"]):
        link = msg_link(t, msg.message_id)
        jobs.append(bot.send_message(t, f"🚨 <b>Shoshilinch:</b> {db.code(r['id'])} · {CATS[r['cat']]['n']} → {org_name(r)}"
                                        + (f"\n<a href=\"{link}\">Kartochkani ochish</a>" if link else "")))
    await asyncio.gather(*jobs, return_exceptions=True)


async def notify_reps(bot, r, card_msg):
    """Mas'ul tashkilot vakillariga shaxsiy xabar: kartochka + «guruhda ochish». Reply qilib javob berishsa — murojaatga bog'lanadi."""
    reps = area_reps(r)
    if not reps or not card_msg.photo:
        return
    link = msg_link(card_msg.chat.id, card_msg.message_id)
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="👥 Guruhda ochish", url=link)]]) if link else None
    c = CATS[r["cat"]]
    text = (f"🔔 <b>{db.code(r['id'])}</b> · {c['e']} {c['n']}\nMurojaat <b>sizga tegishli</b> — {org_name(r)}.\n"
            + (f"📍 {r['district']}, {r['region']}\n" if r["region"] else "") +
            f"⏱ Muddat: {db.deadline(r).strftime('%d.%m.%Y %H:%M')}\n\n"
            "↩️ Shu xabarga Reply qilib javob bering: surat = bajarildi, matn = fuqaroga izoh, «15.02.2027 sabab» = reja.")

    async def one(rep):
        try:
            m = await bot.send_photo(rep["user_id"], card_msg.photo[-1].file_id, caption=text, reply_markup=kb)
            db.map_msg(rep["user_id"], m.message_id, r["id"])
        except Exception as e:
            log.info("vakilga yetmadi %s: %s", rep["user_id"], e)
    await asyncio.gather(*(one(x) for x in reps))


# ---------------- operator amallari (Telegram guruhi va veb-panel uchun umumiy) ----------------
class OpError(Exception):
    pass


async def op_accept(bot, rid, who):
    r = db.get(rid)
    if not r or r["status"] != "yangi":
        raise OpError("Bu bosqichda qabul qilib bo'lmaydi")
    db.status(rid, "qabul", f"{org_name(r)} qabul qildi ({who})")
    await citizen(bot, r, f"🔵 <b>{db.code(rid)}</b> qabul qilindi. Mas'ul: {org_name(r)}.")
    await refresh_op(bot, db.get(rid))


def _auto_accept(r, who):
    if r["status"] == "yangi":
        db.status(r["id"], "qabul", f"{org_name(r)} qabul qildi ({who})")
        return db.get(r["id"])
    return r


async def op_go(bot, rid, who, brig=None):
    r = db.get(rid)
    if not r or r["status"] not in ("yangi", "qabul", "qayta"):
        raise OpError("Brigada faqat yangi yoki qabul qilingan murojaatga yuboriladi")
    r = _auto_accept(r, who)
    brig = brig or who
    db.set(rid, brigade=brig)
    db.status(rid, "ishda", f"{brig} joyiga yuborildi ({who})")
    await citizen(bot, r, f"🚚 <b>{db.code(rid)}</b>: brigada joyiga yuborildi.")
    await refresh_op(bot, db.get(rid))


async def op_plan_set(bot, rid, d, note, who):
    r = db.get(rid)
    if not r or r["status"] not in ("yangi", "qabul", "qayta"):
        raise OpError("Rejaga faqat yangi yoki qabul qilingan murojaat kiritiladi")
    if not db.now() < d <= db.now() + timedelta(days=90):
        raise OpError("Sana bugundan keyin va 90 kun ichida bo'lishi kerak")
    r = _auto_accept(r, who)
    db.set(rid, plan=d.isoformat(), brigade=who)
    db.status(rid, "rejada", f"{note} · {d.strftime('%d.%m.%Y')}")
    await citizen(bot, r, f"🗓 <b>{db.code(rid)}</b> rejaga kiritildi: {d.strftime('%d.%m.%Y')}.\nSabab: {note}")
    await refresh_op(bot, db.get(rid))


async def op_done_set(bot, rid, file_id, who, note="Bajarildi"):
    r = db.get(rid)
    if not r or r["status"] not in ("yangi", "qabul", "qayta", "ishda", "rejada"):
        raise OpError("Bu murojaat allaqachon bajarilgan yoki yopilgan" if r else "Topilmadi")
    _auto_accept(r, who)
    db.set(rid, after_photo=file_id, done_at=db.now().isoformat())
    db.status(rid, "tasdiq", f"{note}, keyingi holat surati yuklandi ({who})")
    r = db.get(rid)
    cm = await bot.send_photo(r["user_id"], await card_photo(bot, r, with_after=True),
                         caption=f"🔷 <b>{db.code(rid)}</b>: {esc(org_name(r))} ishni bajardi deb belgiladi.\n\n"
                                 f"Suratni ko'ring. Muammo haqiqatan hal bo'ldimi? {CONFIRM_HOURS} soat ichida javob bering, "
                                 "aks holda avtomatik tasdiqlanadi.",
                         reply_markup=ik([[("✅ Hal bo'ldi", f"u:ok:{rid}"), ("❌ Hal bo'lmadi", f"u:no:{rid}")]]))
    db.map_msg(cm.chat.id, cm.message_id, rid)
    await refresh_op(bot, r)


async def op_comment(bot, rid, text, who):
    r = db.get(rid)
    if not r or r["status"] in ("hal", "rad"):
        raise OpError("Murojaat yopilgan")
    r = _auto_accept(r, who)
    db.log(rid, r["status"], f"Izoh ({who}): {text[:300]}")
    await citizen(bot, r, f"🏢 <b>{db.code(rid)}</b> · {esc(org_name(r))}:\n{esc(text)}\n\n"
                          "<i>Javob yozish uchun shu xabarga Reply qiling.</i>", joiners=False)
    await refresh_op(bot, db.get(rid))


async def op_move(bot, rid, org, who):
    r = db.get(rid)
    if not r or r["status"] in ("hal", "rad", "tasdiq") or org not in ORGS:
        raise OpError("Bu murojaatni o'tkazib bo'lmaydi")
    if org == org_of(r):
        raise OpError("Murojaat allaqachon shu tashkilotda")
    old_chat, old_msg = r["op_chat"], r["op_msg"]
    db.set(rid, org=org)
    db.log(rid, r["status"], f"{ORGS[org]['n']} ga o'tkazildi ({who})")
    if old_chat and old_msg:
        try:
            await bot.edit_message_caption(chat_id=old_chat, message_id=old_msg, reply_markup=None,
                                           caption=f"↪️ <b>{db.code(rid)}</b> → {ORGS[org]['e']} <b>{ORGS[org]['n']}</b> "
                                                   f"bo'limiga o'tkazildi ({esc(who)}).")
        except Exception as e:
            log.debug("eski kartochka: %s", e)
    await send_to_ops(bot, db.get(rid))
    await citizen(bot, r, f"↪️ <b>{db.code(rid)}</b> mas'ul tashkilotga yo'naltirildi: {ORGS[org]['n']}.", joiners=False)


ACTIVE = ("yangi", "qabul", "qayta", "ishda", "rejada")
FAKE_RE = re.compile(r"^\s*(yolg'?on(\s+axborot)?|soxta)\b[\s:.,-]*", re.I)


def _dt(s):
    return db.dt(s).strftime("%d.%m.%Y %H:%M") if s else "—"


def _dur(td):
    m = int(td.total_seconds() // 60)
    d, h, mi = m // 1440, m % 1440 // 60, m % 60
    return (f"{d} kun " if d else "") + (f"{h} soat " if h or d else "") + f"{mi} daq"


async def op_fake_request(bot, rid, photo_id, reason, who):
    """Tashkilot da'vosi: faqat isbot (joy surati + sabab) bilan. Qarorni nazoratchi qabul qiladi."""
    r = db.get(rid)
    if not r or r["status"] not in ACTIVE:
        raise OpError("Bu bosqichda yolg'on axborot da'vosini berib bo'lmaydi")
    reason = (reason or "").strip()
    if not photo_id:
        raise OpError("Isbot kerak: joydagi holat suratini Reply qilib yuboring, izohiga «Yolg'on: sabab» yozing")
    if len(reason) < FAKE_MIN:
        raise OpError(f"Sababni batafsil yozing (kamida {FAKE_MIN} belgi): nima tekshirildi va nima topildi")
    db.set(rid, fake_by=who, fake_reason=reason[:500], fake_photo=photo_id, fake_at=db.now().isoformat(), prev_status=r["status"])
    db.status(rid, "tekshiruv", f"Yolg'on axborot da'vosi ({who}): {reason[:300]}")
    r = db.get(rid)
    await refresh_op(bot, r)
    try:
        cm = await bot.send_photo(r["user_id"], photo_id, caption=(
            f"⚖️ <b>{db.code(rid)}</b>: {esc(org_name(r))} murojaatingizni haqiqatga to'g'ri kelmaydi deb hisoblamoqda.\n\n"
            f"Sabab: «{esc(reason[:400])}»\n(yuqorida — tashkilot isboti)\n\n"
            "Qarorni tashkilot emas, <b>mustaqil nazoratchi</b> qabul qiladi. O'z izohingizni (xohlasangiz yangi surat bilan) "
            "shu xabarga <b>Reply</b> qilib yuboring."))
        db.map_msg(cm.chat.id, cm.message_id, rid)
    except Exception as e:
        log.info("fuqaroga yetmadi: %s", e)
    await moderation(bot, r, "fake")


async def moderation(bot, r, kind):
    """Nazoratchiga (adminlarga) dalillar bilan qaror kartochkasi."""
    st = db.user_stats(r["user_id"])
    c = CATS[r["cat"]]
    lines = [("⚖️ <b>Nazorat: yolg'on axborot da'vosi</b>" if kind == "fake" else "⚖️ <b>Nazorat: fuqaro e'tirozi</b>")
             + f" · {db.code(r['id'])}",
             f"{c['e']} {c['n']} · {r['district'] or ''}, {r['region'] or ''}",
             "",
             f"👤 <b>Fuqaro dalili:</b> GPS nuqta ({r['lat']:.5f}, {r['lon']:.5f}), yuborilgan {_dt(r['created'])}, "
             f"surat aniqligi {r['ai'] or '—'}%, video {'bor' if r['video'] else 'yo‘q'}, qo'shilganlar {len(db.joiners(r['id']))}",
             f"📊 Fuqaro tarixi: jami {sum(st.values())} murojaat, hal qilingan {st.get('hal', 0)}, "
             f"avval yolg'on deb topilgan {st.get('rad', 0) - (1 if r['status'] in ('rad', 'etiroz') else 0)}",
             f"🏢 <b>Tashkilot da'vosi:</b> {esc(org_name(r))} · {esc(r['fake_by'] or '')} · {_dt(r['fake_at'])}",
             f"Sabab: «{esc((r['fake_reason'] or '')[:400])}»"]
    if kind == "appeal":
        lines += [f"Qaror: tasdiqlangan ({esc(r['verdict_by'] or '')})", "",
                  f"📝 <b>Fuqaro e'tirozi</b> ({_dt(r['appeal_at'])}): «{esc((r['appeal_text'] or '')[:500])}»"]
        kb = ik([[("✅ Qanoatlantirish: +100, qayta ochish", f"ap:ok:{r['id']}")], [("❌ Rad etish — yakuniy", f"ap:no:{r['id']}")]])
    else:
        kb = ik([[("✅ Yolg'on deb tasdiqlash (−100)", f"fk:ok:{r['id']}")], [("↩️ Asossiz — murojaat davom etadi", f"fk:no:{r['id']}")]])
    lines += ["", "<i>Suratlar: 1–2 — fuqaro, 3 — tashkilot isboti" + (", 4 — e'tirozdagi yangi surat" if kind == "appeal" and r["appeal_photo"] else "") + ".</i>"]
    media = [InputMediaPhoto(media=r["photo1"]), InputMediaPhoto(media=r["photo2"]), InputMediaPhoto(media=r["fake_photo"])]
    if kind == "appeal" and r["appeal_photo"]:
        media.append(InputMediaPhoto(media=r["appeal_photo"]))
    targets = list(ADMINS) or ([OP_CHAT] if OP_CHAT else [])
    for t in targets:
        try:
            await bot.send_media_group(t, media)
            await bot.send_message(t, "\n".join(lines), reply_markup=kb, disable_web_page_preview=True)
        except Exception as e:
            log.warning("nazoratchiga yuborilmadi %s: %s", t, e)


async def op_fake(bot, rid, who, reason=None):
    """Nazoratchi qarori: yolg'on axborot tasdiqlandi (−100, blok yo'q, 7 kunlik e'tiroz huquqi)."""
    r = db.get(rid)
    if not r or r["status"] in ("hal", "rad", "etiroz"):
        raise OpError("Bu murojaatni endi soxta deb belgilab bo'lmaydi")
    code = db.code(rid)
    if not r["fake_reason"]:
        db.set(rid, fake_by=who, fake_reason=reason or "Nazoratchi qarori", fake_at=db.now().isoformat())
    db.set(rid, verdict_by=who, closed_at=db.now().isoformat())
    db.status(rid, "rad", f"Nazoratchi ({who}) yolg'on axborot deb tasdiqladi · {FAKE_PENALTY} ball")
    db.add_ball(r["user_id"], FAKE_PENALTY, f"{code}: atayin yolg'on axborot")
    await refresh_op(bot, db.get(rid))
    await protocol(bot, db.get(rid), "rad")


async def protocol(bot, r, kind, got=None):
    """Yopilish/qaror bayonnomasi — ikki tomonga: fuqaroga va tashkilotga (kartochkaga javob)."""
    c = CATS[r["cat"]]
    code = db.code(r["id"])
    head = {"hal": "🟢 Hal qilindi — fuqaro tasdiqladi", "auto": "🟢 Hal qilindi — 72 soat javobsiz, avtomatik tasdiq",
            "rad": "⛔ Atayin yolg'on axborot deb topildi", "final": "⛔ E'tiroz rad etildi — qaror yakuniy",
            "reopen": "🔴 E'tiroz qanoatlantirildi — murojaat qayta ochildi", "notfake": "↩️ Da'vo asossiz — murojaat davom etadi"}[kind]
    title = "Yopilish bayonnomasi" if kind in ("hal", "auto", "rad", "final") else "Qaror bayonnomasi"
    L = [f"📋 <b>{title} · {code}</b>", f"Natija: <b>{head}</b>", f"Toifa: {c['e']} {c['n']}"]
    if r["region"]:
        L.append(f"Hudud: {r['district']}, {r['region']}")
    L += [f"Mas'ul: {esc(org_name(r))}", f"Ochilgan: {_dt(r['created'])}"]
    photo, buttons = None, None
    if kind in ("hal", "auto"):
        end = db.dt(r["done_at"]) or db.now()
        due = db.deadline(r)
        late = end - due
        L += [f"Yopilgan: {_dt(r['closed_at'])}",
              f"Bajarish vaqti: {_dur(end - db.dt(r['created']))} · " + (f"⏰ {_dur(late)} kechikib" if late.total_seconds() > 0 else "muddatida ✅"),
              "Isbot: oldin va keyin suratlari (kartochkada)"]
        if got is not None:
            L.append(f"Yashil ball: +{got}" if got else "Yashil ball: oylik 300 limit to'lgan")
        photo = BufferedInputFile(await card_bytes(bot, r, with_after=True), f"{code}.jpg")
    elif kind in ("rad", "final"):
        L += [f"Yopilgan: {_dt(r['closed_at'])}", f"Tashkilot da'vosi: «{esc((r['fake_reason'] or '')[:300])}» ({esc(r['fake_by'] or '')})",
              f"Qaror: mustaqil nazoratchi — {esc(r['verdict_by'] or '')}", f"Jarima: {FAKE_PENALTY} Yashil ball · hisob bloklanmaydi"]
        if kind == "rad":
            until = (db.dt(r["closed_at"]) + timedelta(days=APPEAL_DAYS)).strftime("%d.%m.%Y")
            L.append(f"E'tiroz: {until} gacha — «⚖️ E'tiroz bildirish» tugmasi")
            buttons = ik([[("⚖️ E'tiroz bildirish", f"et:{r['id']}")]])
        else:
            L.append(f"Fuqaro e'tirozi: «{esc((r['appeal_text'] or '')[:200])}» — rad etildi")
        photo = r["fake_photo"]
    elif kind == "reopen":
        L += [f"Jarima bekor qilindi: +{-FAKE_PENALTY} ball qaytarildi", f"Yangi muddat: {db.deadline(r).strftime('%d.%m.%Y %H:%M')}"]
    elif kind == "notfake":
        L += ["Nazoratchi tashkilot da'vosini asossiz deb topdi.", f"Muddat: {db.deadline(r).strftime('%d.%m.%Y %H:%M')} (tekshiruv vaqti qo'shildi)"]
    text = "\n".join(L)
    try:
        if photo is not None:
            m = await bot.send_photo(r["user_id"], photo, caption=text, reply_markup=buttons)
        else:
            m = await bot.send_message(r["user_id"], text, reply_markup=buttons)
        db.map_msg(m.chat.id, m.message_id, r["id"])
        if kind in ("hal", "auto") and m.photo:
            photo = m.photo[-1].file_id
    except Exception as e:
        log.info("bayonnoma fuqaroga yetmadi: %s", e)
    if kind in ("hal", "auto"):
        for uid in db.joiners(r["id"]):
            try:
                await bot.send_message(uid, f"🟢 <b>{code}</b> hal qilindi (siz qo'shilgan murojaat). +{JOIN_BONUS} ball.")
            except Exception:
                pass
    reps = area_reps(r)
    org_text = text + (("\n" + ", ".join(mention(x) for x in reps)) if reps and kind in ("reopen", "notfake") else "")
    await ops_reply(bot, r, org_text, photo=photo if isinstance(photo, str) else None)


@router.callback_query(F.data.startswith("o:"))
async def op_action(q: CallbackQuery, bot: Bot):
    if not is_operator(q):
        await q.answer("Bu amal faqat tashkilot operatorlari uchun.", show_alert=True)
        return
    parts = q.data.split(":")
    act, r = parts[1], db.get(int(parts[2]))
    if not r:
        await q.answer("Topilmadi")
        return
    who = q.from_user.full_name
    try:
        if act == "acc":
            await op_accept(bot, r["id"], who)
        elif act == "go":
            await op_go(bot, r["id"], who)
        elif act == "plan":
            await q.answer("🗓 Shu kartochkaga Reply qilib yozing:\n15.02.2027 sabab\n\nSana 90 kun ichida bo'lsin.", show_alert=True)
            return
        elif act == "done":
            await q.answer("📸 Bajarilgan ish suratini shu kartochkaga Reply qilib yuboring — fuqaroga tasdiq uchun ketadi.",
                           show_alert=True)
            return
        elif act == "media":
            media = [InputMediaPhoto(media=r["photo1"], caption=f"{db.code(r['id'])} · fuqaro suratlari"),
                     InputMediaPhoto(media=r["photo2"])] + ([InputMediaVideo(media=r["video"])] if r["video"] else [])
            sent = await bot.send_media_group(q.message.chat.id, media, message_thread_id=q.message.message_thread_id,
                                              reply_parameters=ReplyParameters(message_id=q.message.message_id,
                                                                               allow_sending_without_reply=True))
            for x in sent or []:
                db.map_msg(q.message.chat.id, x.message_id, r["id"])
        elif act == "mv":
            await q.message.edit_reply_markup(reply_markup=ik(org_kb(f"o:to:{r['id']}:", skip=org_of(r)) +
                                                              [[("⬅️ Orqaga", f"o:back:{r['id']}")]]))
        elif act == "back":
            await q.message.edit_reply_markup(reply_markup=op_kb(r))
        elif act == "to":
            await op_move(bot, r["id"], parts[3], who)
        elif act == "fake":
            await q.answer("🚫 Faqat isbot bilan: joydagi holat suratini shu kartochkaga Reply qilib yuboring, izohiga "
                           f"«Yolg'on: sabab» yozing (kamida {FAKE_MIN} belgi). Qarorni mustaqil nazoratchi qabul qiladi, "
                           "fuqaro 7 kun ichida e'tiroz bildira oladi.", show_alert=True)
            return
        else:
            raise OpError("Bu bosqichda mumkin emas")
    except OpError as e:
        await q.answer(str(e), show_alert=True)
        return
    await q.answer("Bajarildi")


# ---------------- Reply orqali javob ----------------
CODE_RE = re.compile(r"\bFF-?(\d{5})\b", re.I)
DATE_RE = re.compile(r"^\s*(\d{1,2}\.\d{1,2}\.\d{4})\s*(.*)$", re.S)
ACCEPT_W = {"+", "qabul", "qabul qilindi", "qabul qildik", "qabul qilamiz", "ok", "ko'rildi"}
GO_W = ("brigada", "yo'lda", "chiqdik", "jo'natildi")
ANSWER_W = ("bajarildi", "tayyor", "hal qilindi", "tuzatildi", "bartaraf", "qabul")
_reminded = {}


def target_rid(m):
    if m.reply_to_message:
        rid = db.msg_rid(m.chat.id, m.reply_to_message.message_id)
        if rid:
            return rid
    mt = CODE_RE.search(m.text or m.caption or "")
    if mt:
        r = db.by_code("FF-" + mt.group(1))
        return r["id"] if r else None
    return None


async def op_reply(m: Message, bot: Bot, rid: int):
    who = m.from_user.full_name
    try:
        cap = (m.caption or m.text or "").replace("ʻ", "'").replace("‘", "'").replace("’", "'")
        fm = FAKE_RE.match(cap)
        if fm:
            await op_fake_request(bot, rid, m.photo[-1].file_id if m.photo else None, cap[fm.end():], who)
            return await m.reply("⚖️ Da'vo isbot bilan qabul qilindi. Fuqaro xabardor qilindi, qarorni mustaqil nazoratchi qabul qiladi.")
        if m.photo:
            await op_done_set(bot, rid, m.photo[-1].file_id, who, note=(m.caption or "Bajarildi").strip()[:200])
            return await react(bot, m, "👍", "✅ Fuqaroga tasdiq uchun yuborildi.")
        if m.document and (m.document.mime_type or "").startswith("image/"):
            return await m.reply("📸 Suratni fayl emas, oddiy surat qilib yuboring.")
        if m.video or m.video_note or m.voice:
            r = db.get(rid)
            await bot.copy_message(r["user_id"], m.chat.id, m.message_id)
            await op_comment(bot, rid, "Tashkilot video/ovozli xabar yubordi (yuqorida).", who)
            return await react(bot, m)
        t = (m.text or "").strip()
        if not t:
            return
        low = t.lower().replace("ʻ", "'").replace("‘", "'").replace("’", "'")
        dm = DATE_RE.match(t)
        if dm:
            d = datetime.strptime(dm.group(1), "%d.%m.%Y").replace(hour=18, tzinfo=TZ)
            await op_plan_set(bot, rid, d, dm.group(2).strip()[:200] or "Rejaga kiritildi", who)
        elif low in ACCEPT_W:
            await op_accept(bot, rid, who)
        elif low.startswith(GO_W) and db.get(rid)["status"] in ("yangi", "qabul", "qayta"):
            await op_go(bot, rid, who, who)
            if len(t.split()) > 2:
                await op_comment(bot, rid, t[:1500], who)
        else:
            await op_comment(bot, rid, t[:1500], who)
    except OpError as e:
        return await m.reply(f"⚠️ {e}.")
    except ValueError:
        return await m.reply("Sana formati: KK.OO.YYYY, masalan 15.02.2027")
    await react(bot, m)


async def remind(m: Message):
    k = m.from_user.id
    if time.monotonic() - _reminded.get(k, float("-inf")) < 90:
        return
    _reminded[k] = time.monotonic()
    await m.reply("↩️ <b>Qaysi murojaatga?</b> Bu xabar hech bir murojaatga bog'lanmadi.\n"
                  "Murojaat kartochkasini tanlab <b>Reply</b> qiling va qayta yuboring — fuqaroga avtomatik yetadi. "
                  "Yoki izohda murojaat kodini yozing (masalan FF-24501).")


def _in_op_chat(m: Message):
    return OP_CHAT is not None and m.chat.id == OP_CHAT


@router.message(F.func(_in_op_chat), ~F.text.startswith("/"))
async def op_group_msg(m: Message, bot: Bot):
    if not m.from_user or m.from_user.is_bot:
        return
    rid = target_rid(m)
    if rid:
        return await op_reply(m, bot, rid)
    low = (m.text or m.caption or "").lower()
    if m.photo or m.video or (m.document and (m.document.mime_type or "").startswith("image/")) or any(w in low for w in ANSWER_W):
        await remind(m)


async def citizen_reply(m: Message, bot: Bot, r):
    if r["status"] == "rad" and not r["appeal_state"]:
        return await m.answer("Bu qarorga e'tiroz bildirish uchun bayonnomadagi «⚖️ E'tiroz bildirish» tugmasini bosing.")
    if r["status"] in ("hal", "rad"):
        return await m.answer("Bu murojaat yopilgan. Yangi muammo bo'lsa — «📸 Murojaat yuborish».", reply_markup=main_kb())
    if r["status"] in ("tekshiruv", "etiroz"):
        for a in ADMINS:
            try:
                await bot.send_message(a, f"📝 <b>{db.code(r['id'])}</b> · fuqaro izohi (nazorat uchun):")
                await bot.copy_message(a, m.chat.id, m.message_id)
            except Exception:
                pass
        db.log(r["id"], r["status"], f"Fuqaro izohi: {(m.text or m.caption or '[surat]')[:300]}")
    if not r["op_chat"] or not r["op_msg"]:
        return await m.answer("Murojaat hali tashkilotga ulanmagan, birozdan keyin urinib ko'ring.")
    head = f"💬 <b>{db.code(r['id'])}</b> · arizachidan:"
    rp = ReplyParameters(message_id=r["op_msg"], allow_sending_without_reply=True)
    try:
        if m.photo:
            sent = await bot.send_photo(r["op_chat"], m.photo[-1].file_id, caption=f"{head}\n{esc(m.caption or '')}",
                                        reply_parameters=rp, message_thread_id=r["thread"])
        elif m.text:
            sent = await bot.send_message(r["op_chat"], f"{head}\n{esc(m.text[:1500])}", reply_parameters=rp,
                                          message_thread_id=r["thread"])
        else:
            sent = await bot.copy_message(r["op_chat"], m.chat.id, m.message_id, reply_parameters=rp,
                                          message_thread_id=r["thread"], caption=head)
    except Exception as e:
        log.warning("arizachi xabari yetkazilmadi: %s", e)
        return await m.answer("Xabar yetkazilmadi, keyinroq urinib ko'ring.")
    db.map_msg(r["op_chat"], sent.message_id, r["id"])
    db.log(r["id"], r["status"], "Arizachi qo'shimcha xabar yubordi")
    await react(bot, m, "👍", "✅ Tashkilotga yetkazildi.")


def plain(t):
    return re.sub(r"<[^>]+>", "", t or "").replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")


async def citizen(bot, r, text, joiners=True):
    ids = [r["user_id"]] + (db.joiners(r["id"]) if joiners else [])
    p = plain(text).strip()
    for uid in ids:
        db.notice_add(uid, db.code(r["id"]), p, rid=r["id"], kind="status")

    async def one(uid):
        try:
            m = await bot.send_message(uid, text)
            db.map_msg(uid, m.message_id, r["id"])
        except Exception as e:
            log.info("fuqaroga yetmadi %s: %s", uid, e)
    await asyncio.gather(*(one(u) for u in ids))


# ---------------- fuqaro tasdig'i ----------------
async def close_ok(bot, r, auto=False):
    db.set(r["id"], closed_at=db.now().isoformat())
    db.status(r["id"], "hal", "Avtomatik tasdiqlandi (72 soat javobsiz)" if auto else "Fuqaro tasdiqladi")
    code = db.code(r["id"])
    got = db.add_ball(r["user_id"], ball_for(r), f"{code} hal qilindi")
    for uid in db.joiners(r["id"]):
        db.add_ball(uid, JOIN_BONUS, f"{code} ga qo'shilish")
    await refresh_op(bot, db.get(r["id"]))
    await protocol(bot, db.get(r["id"]), "auto" if auto else "hal", got)


@router.callback_query(F.data.startswith("u:"))
async def user_confirm(q: CallbackQuery, bot: Bot):
    _, act, rid = q.data.split(":")
    r = db.get(int(rid))
    if not r or r["user_id"] != q.from_user.id:
        await q.answer("Bu murojaat sizniki emas.", show_alert=True)
        return
    if r["status"] != "tasdiq":
        await q.answer("Bu murojaat allaqachon yopilgan.")
        return
    await q.message.edit_reply_markup(reply_markup=None)
    if act == "ok":
        await close_ok(bot, r)
        stars = [("⭐" * n + f"  {n}", f"rt:{r['id']}:{n}") for n in range(5, 0, -1)]
        await q.message.answer("⭐ <b>Tashkilot ishini baholang</b>\nBahoingiz tashkilot reytingiga qo'shiladi.", reply_markup=ik([stars[:2], stars[2:]]))
    else:
        db.status(r["id"], "qayta", "Fuqaro rad etdi: muammo saqlanib qolgan")
        await q.message.answer(f"🔴 <b>{db.code(r['id'])}</b> qayta ochildi va tashkilot reytingiga yozildi.")
        r = db.get(r["id"])
        await refresh_op(bot, r)
        reps = area_reps(r)
        await ops_reply(bot, r, f"🔴 <b>{db.code(r['id'])}</b>: fuqaro natijani rad etdi — muammo hal bo'lmagan. Qayta ishlang."
                        + (("\n" + ", ".join(mention(x) for x in reps)) if reps else ""))
    await q.answer()


@router.callback_query(F.data.startswith("rt:"))
async def rate(q: CallbackQuery, bot: Bot):
    _, rid, n = q.data.split(":")
    r = db.get(int(rid))
    if not r or r["user_id"] != q.from_user.id:
        await q.answer("Bu murojaat sizniki emas.", show_alert=True)
        return
    db.set(r["id"], rating=int(n))
    db.log(r["id"], r["status"], f"Fuqaro bahosi: {n}/5")
    await q.message.edit_text(f"Rahmat! Bahoingiz: {'⭐' * int(n)}  · tashkilot reytingiga qo'shildi.")
    await ops_reply(bot, r, f"⭐ <b>{db.code(r['id'])}</b>: fuqaro bahosi {'⭐' * int(n)} ({n}/5)")
    await q.answer()


# ---------------- murojaatlarim va ball ----------------
@router.message(Command("murojaatlarim"))
@router.message(F.text == B_MINE)
async def mine(m: Message):
    rows = db.mine(m.from_user.id)
    if not rows:
        await m.answer("Hali murojaatingiz yo'q. «📸 Murojaat yuborish» ni bosing.", reply_markup=main_kb())
        return
    lines, kb = [], []
    for r in rows:
        st, em = STATUS.get(r["status"], ("Rad etildi", "⛔"))
        lines.append(f"{em} <b>{db.code(r['id'])}</b> · {CATS[r['cat']]['n']} — {st}")
        kb.append([(f"{db.code(r['id'])} · batafsil", f"r:{r['id']}")])
    await m.answer("📋 <b>Murojaatlarim</b>\n\n" + "\n".join(lines), reply_markup=ik(kb[:8]))


@router.callback_query(F.data.startswith("r:"))
async def report_card(q: CallbackQuery, bot: Bot):
    r = db.get(int(q.data[2:]))
    if not r or r["user_id"] != q.from_user.id:
        await q.answer("Topilmadi")
        return
    hist = "\n".join(f"• {db.dt(h['t']).strftime('%d.%m %H:%M')} — {h['note']}" for h in db.history(r["id"])[-6:])
    kb = ik([[("✅ Hal bo'ldi", f"u:ok:{r['id']}"), ("❌ Hal bo'lmadi", f"u:no:{r['id']}")]]) if r["status"] == "tasdiq" else None
    await bot.send_photo(q.message.chat.id, await card_photo(bot, r, with_after=bool(r["after_photo"])),
                         caption=f"<b>{db.code(r['id'])}</b>\n{hist}", reply_markup=kb)
    await q.answer()


@router.message(Command("ball"))
@router.message(F.text == B_BALL)
async def ball(m: Message, bot: Bot):
    u = db.user(m.from_user.id)
    b = u["ball"] if u else 0
    (lo, name), nxt = level(b)
    hist = "\n".join(f"{'+' if x['delta'] > 0 else ''}{x['delta']} · {x['note']}" for x in db.ledger(m.from_user.id)) or "hali yo'q"
    rw = "\n".join(f"• {n} — {p} ball" for n, p in REWARDS)
    await send_asset(bot, m.chat.id, "ball",
                     caption=f"🌿 <b>Yashil ball: {b}</b>\nDaraja: <b>{name}</b>" + (f" · «{nxt[1]}» gacha {nxt[0] - b}" if nxt else "") +
                             f"\nBu oy: {db.month_earned(m.from_user.id)}/{MONTH_LIMIT}\n\n<b>So'nggi harakatlar</b>\n{hist}\n\n"
                             f"<b>Rag'batlar</b> (hamkorlar bilan kelishuvdan keyin ochiladi)\n{rw}")


# ---------------- admin ----------------
@router.message(Command("stat"))
async def stat(m: Message):
    if not is_operator(m):
        return
    s = db.stats()
    over = db.overdue()
    txt = "\n".join(f"{STATUS.get(k, (k, '•'))[1]} {STATUS.get(k, (k, ''))[0]}: {v}" for k, v in s.items()) or "hali murojaat yo'q"
    await m.answer(f"📊 <b>Statistika</b>\nJami: {sum(s.values())}\n{txt}\n\n⏰ Muddati o'tgan: {len(over)}")


@router.message(Command("export"))
async def export(m: Message):
    if not is_operator(m):
        return
    buf = io.StringIO()
    w = csv.writer(buf, delimiter=";")
    w.writerow(["kod", "toifa", "tashkilot", "holat", "lat", "lon", "yuborilgan", "muddat", "bajarilgan", "yopilgan", "qo'shilganlar", "tavsif"])
    for r in db.all_reports():
        w.writerow([db.code(r["id"]), CATS[r["cat"]]["n"], org_name(r), r["status"], round(r["lat"], 3), round(r["lon"], 3),
                    r["created"], db.deadline(r).isoformat(), r["done_at"] or "", r["closed_at"] or "", len(db.joiners(r["id"])), r["text"]])
    await m.answer_document(BufferedInputFile(buf.getvalue().encode("utf-8-sig"), "faolfuqaro_murojaatlar.csv"),
                            caption="Anonim eksport (koordinata ~100 m aniqlikda, arizachi ko'rsatilmagan).")


@router.message(Command("panel"))
async def panel_cmd(m: Message):
    if not is_operator(m):
        await m.answer("Panel faqat tashkilot operatorlari va administratorlar uchun.")
        return
    await m.answer(f"🖥 <b>Boshqaruv paneli</b>\nBot ishlayotgan kompyuterda oching: <code>{PANEL_URL}</code>\n\n"
                   "Situatsion markaz, tashkilot taxtasi va jamoatchilik nazorati — botga kelgan murojaatlar real vaqtda.")


# ---------------- nazoratchi qarori va fuqaro e'tirozi ----------------
async def _close_mod_card(q: CallbackQuery, verdict):
    try:
        await q.message.edit_text((q.message.html_text or q.message.text or "") + f"\n\n<b>Qaror:</b> {verdict} — {esc(q.from_user.full_name)}, "
                                  f"{db.now().strftime('%d.%m.%Y %H:%M')}", reply_markup=None, disable_web_page_preview=True)
    except Exception as e:
        log.debug("mod card: %s", e)


@router.callback_query(F.data.startswith("fk:"))
async def fake_verdict(q: CallbackQuery, bot: Bot):
    if q.from_user.id not in ADMINS:
        return await q.answer("Qarorni faqat nazoratchi qabul qiladi.", show_alert=True)
    _, act, rid = q.data.split(":")
    r = db.get(int(rid))
    if not r or r["status"] != "tekshiruv":
        return await q.answer("Bu da'vo bo'yicha qaror allaqachon qabul qilingan.", show_alert=True)
    who = q.from_user.full_name
    if act == "ok":
        await op_fake(bot, r["id"], who)
        await _close_mod_card(q, "✅ yolg'on axborot tasdiqlandi (−100)")
    else:
        paused = db.now() - (db.dt(r["fake_at"]) or db.now())
        db.set(r["id"], due=(db.dt(r["due"]) + paused).isoformat(),
               plan=(db.dt(r["plan"]) + paused).isoformat() if r["plan"] else None, verdict_by=who)
        db.status(r["id"], r["prev_status"] or "qabul", f"Nazoratchi ({who}): yolg'on axborot da'vosi asossiz")
        r = db.get(r["id"])
        await refresh_op(bot, r)
        await protocol(bot, r, "notfake")
        await _close_mod_card(q, "↩️ da'vo asossiz, murojaat davom etadi")
    await q.answer("Qaror saqlandi")


@router.callback_query(F.data.startswith("et:"))
async def appeal_start(q: CallbackQuery, state: FSMContext):
    r = db.get(int(q.data[3:]))
    if not r or r["user_id"] != q.from_user.id:
        return await q.answer("Bu murojaat sizniki emas.", show_alert=True)
    if r["status"] != "rad" or r["appeal_state"]:
        return await q.answer("Bu qaror bo'yicha e'tiroz allaqachon berilgan yoki qaror yakuniy.", show_alert=True)
    if db.now() > db.dt(r["closed_at"]) + timedelta(days=APPEAL_DAYS):
        return await q.answer(f"E'tiroz muddati ({APPEAL_DAYS} kun) o'tgan.", show_alert=True)
    await state.set_state(Ap.text)
    await state.update_data(rid=r["id"])
    await q.message.answer(f"⚖️ <b>{db.code(r['id'])} — e'tiroz</b>\n\nNima uchun qaror noto'g'ri ekanini yozing (kamida 20 belgi). "
                           "Joydan yangi surat bo'lsa — surat yuborib, izohiga matnni yozing.\nE'tirozni boshqa nazoratchi ko'rib chiqadi.",
                           reply_markup=cancel_kb())
    await q.answer()


@router.message(Ap.text, F.photo | F.text)
async def appeal_text(m: Message, state: FSMContext, bot: Bot):
    t = (m.caption or m.text or "").strip()
    if t == B_CANCEL:
        return await cancel(m, state)
    if len(t) < 20:
        return await m.answer("Batafsilroq yozing (kamida 20 belgi).")
    rid = (await state.get_data())["rid"]
    await state.clear()
    r = db.get(rid)
    if not r or r["status"] != "rad" or r["appeal_state"]:
        return await m.answer("Bu qaror bo'yicha e'tiroz qabul qilinmaydi.", reply_markup=main_kb())
    db.set(rid, appeal_text=t[:1000], appeal_photo=m.photo[-1].file_id if m.photo else None, appeal_at=db.now().isoformat(),
           appeal_state="kutilmoqda")
    db.status(rid, "etiroz", "Fuqaro e'tiroz bildirdi")
    r = db.get(rid)
    await refresh_op(bot, r)
    await ops_reply(bot, r, f"⚖️ <b>{db.code(rid)}</b>: fuqaro qarorga e'tiroz bildirdi — mustaqil nazoratchi ko'rib chiqmoqda.")
    await moderation(bot, r, "appeal")
    await m.answer("✅ E'tirozingiz qabul qilindi. Nazoratchi qarori sizga va tashkilotga bayonnoma bilan yuboriladi.",
                   reply_markup=main_kb())


@router.callback_query(F.data.startswith("ap:"))
async def appeal_verdict(q: CallbackQuery, bot: Bot):
    if q.from_user.id not in ADMINS:
        return await q.answer("Qarorni faqat nazoratchi qabul qiladi.", show_alert=True)
    _, act, rid = q.data.split(":")
    r = db.get(int(rid))
    if not r or r["status"] != "etiroz":
        return await q.answer("Bu e'tiroz bo'yicha qaror allaqachon qabul qilingan.", show_alert=True)
    who = q.from_user.full_name
    if act == "ok":
        db.ball_force(r["user_id"], -FAKE_PENALTY, f"{db.code(r['id'])}: e'tiroz qanoatlantirildi, jarima qaytarildi")
        db.set(r["id"], appeal_state="qanoatlantirildi", closed_at=None, plan=None, esc=0,
               due=(db.now() + timedelta(hours=CATS[r["cat"]]["h"])).isoformat())
        db.status(r["id"], "qayta", f"Nazoratchi ({who}): e'tiroz qanoatlantirildi, murojaat qayta ochildi")
        r = db.get(r["id"])
        await refresh_op(bot, r)
        await protocol(bot, r, "reopen")
        await _close_mod_card(q, "✅ e'tiroz qanoatlantirildi")
    else:
        db.set(r["id"], appeal_state="rad")
        db.status(r["id"], "rad", f"Nazoratchi ({who}): e'tiroz rad etildi, qaror yakuniy")
        r = db.get(r["id"])
        await refresh_op(bot, r)
        await protocol(bot, r, "final")
        await _close_mod_card(q, "❌ e'tiroz rad etildi")
    await q.answer("Qaror saqlandi")


@router.message(Command("hudud"))
async def hudud_cmd(m: Message):
    if not is_operator(m):
        return
    tree = {}
    for x in db.by_area():
        reg = tree.setdefault(x["region"], {})
        d = reg.setdefault(x["district"], [0, 0])
        d[0] += x["n"]
        if x["status"] in ("yangi", "qabul", "ishda", "qayta", "rejada", "tasdiq", "tekshiruv", "etiroz"):
            d[1] += x["n"]
    if not tree:
        return await m.reply("Hali hududlar bo'yicha murojaat yo'q.")
    L = ["🗺 <b>Hududlar bo'yicha murojaatlar</b> (jami · ochiq)", ""]
    for reg, ds in sorted(tree.items(), key=lambda kv: -sum(v[0] for v in kv[1].values())):
        L.append(f"<b>{reg}</b> — {sum(v[0] for v in ds.values())} · {sum(v[1] for v in ds.values())}")
        for dn, (a, o) in sorted(ds.items(), key=lambda kv: -kv[1][0])[:12]:
            L.append(f"   {hudud.tag(dn)} {a} · {o}")
    await m.reply("\n".join(L[:90]))


# ---------------- tashkilot vakillari va guruh sozlamasi ----------------
async def vakil_welcome(m: Message, bot: Bot, org, invite_kb=None):
    o = ORGS[org]
    await send_asset(bot, m.chat.id, "vakil", reply_markup=invite_kb, caption=(
        f"✅ <b>{o['e']} {o['n']}</b> vakili sifatida ro'yxatdan o'tdingiz.\n\n"
        "Tashkilotingizga murojaat tushsa, guruhda sizni belgilayman va shu yerga ham xabar yuboraman.\n"
        "Javobni o'sha xabarga <b>Reply</b> qilib yozing:\n• surat → bajarildi\n• matn → fuqaroga izoh\n"
        "• <code>15.02.2027 sabab</code> → reja\n\nTashkilotni almashtirish: /tashkilot"))


async def vakil_join(m: Message, bot: Bot, token):
    org = db.invite_use(token)
    if not org:
        return await m.answer("Taklif havolasi eskirgan yoki allaqachon ishlatilgan. Administratordan yangisini so'rang.")
    db.rep_set(m.from_user.id, org, m.from_user.full_name, m.from_user.username)
    kb = None
    if OP_CHAT is not None:
        try:
            link = await bot.create_chat_invite_link(OP_CHAT, name=f"{ORGS[org]['s']} vakili"[:32], member_limit=1,
                                                     expire_date=db.now() + timedelta(days=1))
            kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="👥 Operatorlar guruhiga qo'shilish",
                                                                             url=link.invite_link)]])
        except Exception as e:
            log.warning("guruh taklif havolasi yaratilmadi: %s", e)
    await vakil_welcome(m, bot, org, kb)
    await m.answer("📍 Qaysi hudud murojaatlariga mas'ulsiz?", reply_markup=region_kb(org))
    for a in ADMINS:
        try:
            await bot.send_message(a, f"👤 {mention(db.rep(m.from_user.id))} — <b>{ORGS[org]['n']}</b> vakili sifatida ro'yxatdan o'tdi.")
        except Exception:
            pass


@router.message(Command("tashkilot"))
async def tashkilot_cmd(m: Message):
    uid = m.from_user.id
    if not (is_operator(m) or db.rep(uid)):
        return await m.answer("Vakil bo'lish uchun administrator bergan taklif havolasidan foydalaning.")
    cur = db.rep(uid)
    rows = org_kb("tk:", cur=cur["org"] if cur else None) + ([[("🚫 Vakillikdan chiqish", "tk:off")]] if cur else [])
    await m.reply("🏢 <b>Qaysi tashkilot vakilisiz?</b>\nShu tashkilot murojaatlarida sizni belgilayman va shaxsiy xabar yuboraman.",
                  reply_markup=ik(rows))


@router.callback_query(F.data.startswith("tk:"))
async def tashkilot_cb(q: CallbackQuery, bot: Bot):
    uid, k = q.from_user.id, q.data[3:]
    if not (is_operator(q) or db.rep(uid)):
        return await q.answer("Faqat operatorlar guruhi a'zolari uchun.", show_alert=True)
    if k == "off":
        db.rep_del(uid)
        await q.answer("Vakillikdan chiqdingiz.", show_alert=True)
        return
    if k not in ORGS:
        return await q.answer()
    db.rep_set(uid, k, q.from_user.full_name, q.from_user.username)
    await q.answer(f"✅ Siz endi «{ORGS[k]['s']}» vakilisiz. Endi hududingizni tanlang.", show_alert=True)
    try:
        await q.message.answer(f"📍 {mention(db.rep(uid))}, qaysi hudud murojaatlariga mas'ulsiz?", reply_markup=region_kb(k))
    except Exception as e:
        log.warning("hudud tanlash xabari: %s", e)
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔔 Shaxsiy xabarlarni yoqish",
                                                                     url=f"https://t.me/{BOT_USERNAME}?start=rep")]])
    try:
        await q.message.answer(f"👤 {mention(db.rep(uid))} — <b>{ORGS[k]['e']} {ORGS[k]['n']}</b> vakili. "
                               "Shu tashkilot murojaatlarida belgilanadi.", reply_markup=kb)
    except Exception:
        pass


def region_kb(org):
    items = [(r["n"].replace(" viloyati", " v.").replace(" Respublikasi", " R."), f"tr:{org}:{i}") for i, r in enumerate(hudud.REGIONS)]
    return ik([[("🇺🇿 Butun respublika", f"tr:{org}:all")]] + [items[i:i + 2] for i in range(0, len(items), 2)])


@router.callback_query(F.data.startswith("tr:") | F.data.startswith("td:"))
async def rep_area_cb(q: CallbackQuery):
    parts = q.data.split(":")
    rep_row = db.rep(q.from_user.id)
    if not rep_row or rep_row["org"] != parts[1]:
        return await q.answer("Avval /tashkilot orqali shu tashkilot vakili bo'ling.", show_alert=True)
    if parts[0] == "tr":
        if parts[2] == "all":
            db.rep_area(q.from_user.id, None, None)
            await q.answer("✅ Butun respublika bo'yicha belgilanasiz.", show_alert=True)
            return
        reg = hudud.REGIONS[int(parts[2])]
        ds = hudud.districts_of(reg["id"])
        items = [(d["n"].replace(" tumani", ""), f"td:{parts[1]}:{parts[2]}:{j}") for j, d in enumerate(ds)]
        rows = [[(f"🏙 Butun {reg['n']}", f"td:{parts[1]}:{parts[2]}:all")]] + [items[i:i + 3] for i in range(0, len(items), 3)]
        try:
            await q.message.edit_text(f"📍 <b>{reg['n']}</b> — qaysi tuman?", reply_markup=ik(rows))
        except Exception:
            pass
        return await q.answer()
    reg = hudud.REGIONS[int(parts[2])]
    if parts[3] == "all":
        db.rep_area(q.from_user.id, reg["id"], None)
        label = reg["n"]
    else:
        d = hudud.districts_of(reg["id"])[int(parts[3])]
        db.rep_area(q.from_user.id, reg["id"], d["id"])
        label = f"{d['n']}, {reg['n']}"
    await q.answer(f"✅ Hudud: {label}", show_alert=True)
    try:
        await q.message.edit_text(f"✅ {mention(db.rep(q.from_user.id))} — <b>{ORGS[parts[1]]['n']}</b> vakili · 📍 {label}",
                                  reply_markup=None)
    except Exception:
        pass


@router.message(Command("vakil"))
async def vakil_cmd(m: Message):
    if m.from_user.id not in ADMINS:
        return await m.reply("Taklif havolasini faqat administrator yaratadi.")
    await m.reply("🔗 Qaysi tashkilot xodimi uchun vakil taklif havolasi kerak?",
                  reply_markup=ik(org_kb("vk:") + [[("📦 Barcha tashkilotlar uchun havolalar", "vk:all")]]))


@router.callback_query(F.data.startswith("vk:"))
async def vakil_cb(q: CallbackQuery, bot: Bot):
    if q.from_user.id not in ADMINS or (q.data[3:] not in ORGS and q.data[3:] != "all"):
        return await q.answer("Faqat administrator.", show_alert=True)
    org = q.data[3:]
    if org == "all":
        text = ("🔗 <b>Tashkilot vakillari uchun taklif havolalari</b> (har biri bir martalik, 7 kun)\n\n"
                + "\n\n".join(f"{o['e']} <b>{o['n']}</b>\nhttps://t.me/{BOT_USERNAME}?start=vakil_{db.invite_new(k)}"
                                for k, o in ORGS.items())
                + "\n\nHar havolani o'sha tashkilot xodimiga yuboring: u vakil bo'ladi, hududini tanlaydi va guruhga qo'shilish havolasini oladi.")
    else:
        link = f"https://t.me/{BOT_USERNAME}?start=vakil_{db.invite_new(org)}"
        text = (f"🔗 <b>{ORGS[org]['n']}</b> vakili uchun taklif (bir martalik, 7 kun):\n{link}\n\n"
                "Havolani tashkilot xodimiga yuboring. U botni ochgach vakil bo'ladi va operatorlar guruhiga qo'shilish havolasini oladi.")
    try:
        await bot.send_message(q.from_user.id, text, disable_web_page_preview=True)
        await q.answer("Havola shaxsiy chatingizga yuborildi.", show_alert=True)
    except Exception:
        await q.message.answer(text, disable_web_page_preview=True)
        await q.answer()


@router.message(Command("vakillar"))
async def vakillar_cmd(m: Message):
    if not is_operator(m):
        return
    lines, rows = ["🏢 <b>Mas'ul tashkilotlar va vakillar</b>", ""], []
    for k, o in ORGS.items():
        reps = db.reps(k)
        def area(x):
            if x["district_id"]:
                d = next((d for d in hudud.districts_of(x["region_id"]) if d["id"] == x["district_id"]), None)
                return f" ({d['n'] if d else ''})"
            return f" ({hudud.R_BY_ID[x['region_id']]['n']})" if x["region_id"] else ""
        lines.append(f"{o['e']} <b>{o['n']}</b>: " + (", ".join(mention(x) + area(x) for x in reps) if reps else "<i>vakil yo'q</i>"))
        if m.from_user.id in ADMINS:
            rows += [[(f"❌ {x['name'][:20]} ({o['s']})", f"vd:{x['user_id']}")] for x in reps]
    lines += ["", "Vakil bo'lish: /tashkilot · taklif havolasi: /vakil"]
    await m.reply("\n".join(lines), reply_markup=ik(rows) if rows else None)


@router.callback_query(F.data.startswith("vd:"))
async def vakil_del_cb(q: CallbackQuery):
    if q.from_user.id not in ADMINS:
        return await q.answer("Faqat administrator.", show_alert=True)
    db.rep_del(int(q.data[3:]))
    await q.answer("Vakil olib tashlandi.", show_alert=True)


GROUP_DESC = ("Faol Fuqaro — mas'ul tashkilotlar operatorlari. Har tashkilotning o'z bo'limi bor. "
              "Murojaatga faqat kartochkaga Reply qilib javob bering. Qo'llanma — qadalgan xabarda.")


async def setup_group(bot):
    out = []
    forum = await check_forum(bot, force=True)
    try:
        if db.kv_get(f"gphoto:{OP_CHAT}") != "v2":
            await bot.set_chat_photo(OP_CHAT, FSInputFile(os.path.join(BASE, "assets", "guruh.jpg")))
            db.kv_set(f"gphoto:{OP_CHAT}", "v2")
        out.append("✅ Guruh surati o'rnatildi")
    except Exception as e:
        out.append(f"⚠️ Guruh surati: botga «Guruh ma'lumotlarini o'zgartirish» huquqini bering ({str(e)[:80]})")
    try:
        await bot.set_chat_description(OP_CHAT, GROUP_DESC)
        out.append("✅ Guruh tavsifi yozildi")
    except Exception as e:
        out.append("✅ Guruh tavsifi yozildi" if "not modified" in str(e) else f"⚠️ Tavsif: {str(e)[:80]}")
    if forum:
        made = []
        for k in ORGS:
            had = db.topic_get(OP_CHAT, k)
            t = await org_thread(bot, k)
            if t:
                made.append(k)
                if had and await topic_banner(bot, k, t):
                    await asyncio.sleep(SETUP_PACE)
                if not had:
                    await asyncio.sleep(SETUP_PACE * 2)
        out.append(f"✅ Tashkilot bo'limlari: {len(made)}/{len(ORGS)} (har birida rasm va toifalar ro'yxati)")
    else:
        out.append("ℹ️ Mavzular (Topics) yoqilmagan — murojaatlar umumiy chatga tushadi. Guruh sozlamalarida «Topics» ni yoqib, "
                   "/sozla ni qayta yozing.")
    try:
        old = db.kv_get(f"guide:{OP_CHAT}")
        if old:
            try:
                await bot.delete_message(OP_CHAT, int(old))
            except Exception:
                pass
        old2 = db.kv_get(f"fair:{OP_CHAT}")
        if old2:
            try:
                await bot.delete_message(OP_CHAT, int(old2))
            except Exception:
                pass
        g = await retry(lambda: send_asset(bot, OP_CHAT, "qollanma", caption=GUIDE))
        db.kv_set(f"guide:{OP_CHAT}", str(g.message_id))
        await asyncio.sleep(SETUP_PACE)
        f2 = await retry(lambda: send_asset(bot, OP_CHAT, "adolat", caption=FAIR))
        db.kv_set(f"fair:{OP_CHAT}", str(f2.message_id))
        await asyncio.sleep(SETUP_PACE)
        await retry(lambda: bot.pin_chat_message(OP_CHAT, f2.message_id, disable_notification=True))
        await asyncio.sleep(SETUP_PACE)
        await retry(lambda: bot.pin_chat_message(OP_CHAT, g.message_id, disable_notification=True))
        out.append("✅ Qo'llanma va «Yolg'on axborot va e'tiroz tartibi» qadab qo'yildi")
    except Exception as e:
        out.append(f"⚠️ Qo'llanma qadalmadi: botga «Xabarlarni qadash» huquqini bering ({str(e)[:80]})")
    return out


@router.message(Command("sozla"))
async def sozla_cmd(m: Message, bot: Bot):
    if m.from_user.id not in ADMINS:
        return await m.reply("Guruhni faqat administrator sozlaydi.")
    if OP_CHAT is None or m.chat.id != OP_CHAT:
        return await m.reply("Bu buyruqni operatorlar guruhida yozing.")
    await m.reply(f"⚙️ Sozlanmoqda: {len(ORGS)} ta bo'lim, rasmlar va qo'llanma. Telegram cheklovi sababli 2–3 daqiqa davom etadi.")

    async def run():
        try:
            res = await setup_group(bot)
            await asyncio.sleep(SETUP_PACE)
            await retry(lambda: bot.send_message(OP_CHAT, "⚙️ <b>Guruh sozlamasi tayyor</b>\n" + "\n".join(res)))
        except Exception:
            log.exception("guruhni sozlashda xato")
    asyncio.create_task(run())


@router.message(F.chat.type == ChatType.PRIVATE, F.reply_to_message, StateFilter(None), ~F.text.startswith("/"))
async def private_reply(m: Message, bot: Bot):
    """Shaxsiy chatda bot xabariga Reply: arizachi → tashkilotga, vakil → murojaatga javob."""
    rid = db.msg_rid(m.chat.id, m.reply_to_message.message_id)
    r = db.get(rid) if rid else None
    if r:
        uid = m.from_user.id
        if uid == r["user_id"] or uid in db.joiners(rid):
            return await citizen_reply(m, bot, r)
        if db.rep(uid) or uid in ADMINS:
            return await op_reply(m, bot, rid)
    await fallback(m)


@router.message(F.chat.type == ChatType.PRIVATE)
async def fallback(m: Message):
    await m.answer("Menyudan tanlang 👇", reply_markup=main_kb())


# ---------------- fon vazifalari ----------------
ESC_TXT = {1: "tashkilot rahbariga yuborildi", 2: "tuman hokimligiga ko'tarildi", 3: "xalq qabulxonasiga yuborildi"}


async def watcher(bot: Bot, every=300):
    while True:
        try:
            await tick(bot)
        except Exception as e:
            log.exception("watcher: %s", e)
        await asyncio.sleep(every)


# Jamoatchilik nazorati: muddati o'tgan murojaatlar operatorlar guruhidagi alohida bo'limlarga tushadi
ESC_TOPICS = {"hokimlik": ("🏛 Hokimlik nazorati", 13338331,
                           "🏛 <b>Hokimlik nazorati</b>\nMas'ul tashkilot muddatni o'tkazib yuborgan murojaatlar (2-bosqich) shu yerga tushadi. "
                           "Har kuni 09:00 da hisobot: hal bo'lmagan, kechikkan va kech hal qilingan murojaatlar."),
              "xalq": ("📮 Xalq qabulxonasi", 16478047,
                       "📮 <b>Xalq qabulxonasi</b>\nHokimlik bosqichida ham hal bo'lmagan murojaatlar (3-bosqich) shu yerga tushadi. "
                       "Hisobotlar saytdagi «Jamoatchilik nazorati» sahifasida ham ochiq e'lon qilinadi.")}


async def esc_thread(bot, key):
    if OP_CHAT is None or not await check_forum(bot):
        return None
    t = db.topic_get(OP_CHAT, "esc_" + key)
    if t:
        return t
    name, color, intro = ESC_TOPICS[key]
    try:
        ft = await retry(lambda: bot.create_forum_topic(OP_CHAT, name, icon_color=color))
    except Exception as e:
        log.warning("nazorat bo'limi ochilmadi (%s): %s", key, e)
        return None
    db.topic_set(OP_CHAT, "esc_" + key, ft.message_thread_id)
    try:
        m = await bot.send_message(OP_CHAT, intro, message_thread_id=ft.message_thread_id)
        await bot.pin_chat_message(OP_CHAT, m.message_id, disable_notification=True)
    except Exception:
        pass
    return ft.message_thread_id


async def esc_post(bot, r, key, lvl):
    """Muddati o'tgan murojaat kartochkasini hokimlik / xalq qabulxonasi bo'limiga yuboradi."""
    if OP_CHAT is None:
        return
    thread = await esc_thread(bot, key)
    code, c = db.code(r["id"]), CATS[r["cat"]]
    late = db.now() - db.deadline(r)
    link = msg_link(r["op_chat"], r["op_msg"]) if r["op_chat"] and r["op_msg"] else None
    cap = (f"⏰ <b>{code}</b> · {c['e']} {c['n']}\n🏢 Mas'ul: <b>{org_name(r)}</b>\n"
           + (f"📍 {r['district']}, {r['region']}\n" if r["region"] else "") +
           f"⏱ Muddat: {db.deadline(r).strftime('%d.%m.%Y %H:%M')} · kechikish: <b>{_dur(late)}</b>\n"
           f"📈 {lvl}-bosqich: {ESC_TXT[lvl]}\n👥 Kutayotgan fuqarolar: {len(db.joiners(r['id'])) + 1}"
           + (f"\n<a href=\"{link}\">Tashkilotdagi kartochka</a>" if link else ""))
    try:
        img = await card_bytes(bot, r)
        m = await bot.send_photo(OP_CHAT, BufferedInputFile(img, f"{code}.jpg"), caption=cap, message_thread_id=thread)
        db.map_msg(OP_CHAT, m.message_id, r["id"])
    except Exception as e:
        log.warning("nazorat bo'limiga yuborilmadi: %s", e)


def oversight_stats():
    """Jamoatchilik nazorati: hal bo'lmagan (muddati o'tgan), kechikib hal qilingan, bosqichlar."""
    n = db.now()
    out = dict(open=0, overdue=0, esc2=0, esc3=0, late_done=0, ontime_done=0, worst=[])
    for r in db.all_reports():
        if r["status"] in ("rad",) or r["cat"] not in CATS:
            continue
        due = db.deadline(r)
        if r["status"] == "hal":
            done = db.dt(r["done_at"]) or db.dt(r["closed_at"])
            if done and done > due:
                out["late_done"] += 1
            else:
                out["ontime_done"] += 1
            continue
        out["open"] += 1
        if n > due:
            out["overdue"] += 1
            out["worst"].append((n - due, r))
        out["esc2"] += (r["esc"] or 0) >= 2
        out["esc3"] += (r["esc"] or 0) >= 3
    out["worst"].sort(key=lambda x: -x[0].total_seconds())
    return out


def oversight_text(o):
    lines = [f"📊 <b>Jamoatchilik nazorati · kunlik hisobot</b> — {db.now().strftime('%d.%m.%Y')}",
             f"🟡 Ochiq murojaatlar: <b>{o['open']}</b>",
             f"🔴 Muddati o'tgan (hal bo'lmagan): <b>{o['overdue']}</b>",
             f"🏛 Hokimlikka ko'tarilgan: <b>{o['esc2']}</b> · 📮 Xalq qabulxonasiga: <b>{o['esc3']}</b>",
             f"✅ O'z vaqtida hal qilingan: <b>{o['ontime_done']}</b> · ⌛ Kechikib hal qilingan: <b>{o['late_done']}</b>"]
    if o["worst"]:
        lines.append("\n<b>Eng ko'p kechikkanlar:</b>")
        for late, r in o["worst"][:5]:
            lines.append(f"• {db.code(r['id'])} · {CATS[r['cat']]['n']} · {org_name(r)} — {_dur(late)}")
    lines.append(f"\n🌐 Ochiq hisobot: {WEB_URL.rstrip('/')}/#nazorat" if WEB_URL.startswith("http") else "")
    return "\n".join(x for x in lines if x is not None)


async def daily_report(bot):
    today = db.now().strftime("%Y-%m-%d")
    if db.now().hour < 9 or db.kv_get("daily_report") == today or OP_CHAT is None:
        return
    db.kv_set("daily_report", today)
    text = oversight_text(oversight_stats())
    for key in ESC_TOPICS:
        try:
            await bot.send_message(OP_CHAT, text, message_thread_id=await esc_thread(bot, key), disable_web_page_preview=True)
        except Exception as e:
            log.warning("kunlik hisobot yuborilmadi (%s): %s", key, e)


async def tick(bot: Bot):
    await daily_report(bot)
    for r, lvl in db.overdue():
        if lvl > (r["esc"] or 0):
            db.set(r["id"], esc=lvl)
            if lvl >= 2:
                await esc_post(bot, db.get(r["id"]), "hokimlik" if lvl == 2 else "xalq", lvl)
            db.log(r["id"], r["status"], f"Muddat o'tdi — {lvl}-bosqich: {ESC_TXT[lvl]}")
            code = db.code(r["id"])
            reps = area_reps(r)
            await ops_reply(bot, r, f"⏰ <b>{code}</b> ({CATS[r['cat']]['n']}): muddat o'tdi — {lvl}-bosqich, {ESC_TXT[lvl]}."
                            + (("\n" + ", ".join(mention(x) for x in reps) + " — iltimos, javob bering.") if reps else ""))
            await citizen(bot, r, f"⏰ <b>{code}</b>: tashkilot muddatni o'tkazib yubordi. Murojaat {ESC_TXT[lvl]}.")
            await refresh_op(bot, db.get(r["id"]))
    for r in db.waiting_confirm(CONFIRM_HOURS):
        await close_ok(bot, r, auto=True)


async def set_menus(bot):
    from aiogram.types import BotCommand, BotCommandScopeAllGroupChats, BotCommandScopeAllPrivateChats
    try:
        await bot.set_my_commands([BotCommand(command=c, description=d) for c, d in (
            ("start", "Bosh menyu"), ("murojaat", "Yangi murojaat yuborish"), ("murojaatlarim", "Murojaatlarim holati"),
            ("atrof", "Atrofimdagi murojaatlar"), ("kod", "Ilova va saytga kirish kodi"), ("ball", "Yashil ball va rag'batlar"), ("sos", "Favqulodda raqamlar"), ("nizom", "Qoidalar va talablar"), ("yordam", "Yordam"))],
            scope=BotCommandScopeAllPrivateChats())
        await bot.set_my_commands([BotCommand(command=c, description=d) for c, d in (
            ("tashkilot", "Vakil sifatida ro'yxatdan o'tish"), ("vakillar", "Tashkilotlar va vakillar"), ("hudud", "Hududlar bo'yicha"),
            ("stat", "Statistika"),
            ("panel", "Boshqaruv paneli"), ("export", "CSV eksport"), ("vakil", "Vakil taklif havolasi (admin)"),
            ("sozla", "Guruhni sozlash (admin)"), ("guruh", "Guruh ID si"), ("menid", "Mening ID im"))],
            scope=BotCommandScopeAllGroupChats())
    except Exception as e:
        log.warning("Buyruqlar menyusi o'rnatilmadi: %s", e)


async def set_avatar(bot):
    if db.kv_get("avatar") == "v2":
        return
    try:
        await bot.set_my_profile_photo(photo=InputProfilePhotoStatic(photo=FSInputFile(os.path.join(BASE, "assets", "avatar.jpg"))))
        db.kv_set("avatar", "v2")
        log.info("Bot avatari o'rnatildi")
    except Exception as e:
        log.warning("Bot avatari o'rnatilmadi: %s", e)


async def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                        handlers=[logging.StreamHandler(), logging.FileHandler(os.path.join(BASE, "bot.log"), encoding="utf-8")])
    if not TOKEN:
        raise SystemExit(".env faylida BOT_TOKEN yo'q")
    bot = Bot(TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()
    dp.include_router(router)
    me = await bot.get_me()
    global BOT_USERNAME
    BOT_USERNAME = me.username or BOT_USERNAME
    log.info("Bot ishga tushdi: @%s · operator chat: %s · adminlar: %s", me.username, OP_CHAT, ADMINS or "-")
    await set_menus(bot)
    await set_avatar(bot)
    if await check_forum(bot, force=True):
        log.info("Operatorlar guruhida tashkilot bo'limlari (Topics) yoqilgan")
    import sys
    sys.modules.setdefault("bot", sys.modules[__name__])
    import panel
    await panel.start(bot, me.username, PANEL_HOST, PANEL_PORT)
    log.info("Boshqaruv paneli: %s", PANEL_URL)
    asyncio.create_task(watcher(bot))
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
    except Exception:
        logging.getLogger("faolfuqaro").exception("Bot to'xtadi — xato tafsiloti")
        raise
