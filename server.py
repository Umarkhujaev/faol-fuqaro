"""Faol Fuqaro — serverda doimiy ishlash rejimi (kompyutersiz).

Telegram xabarlarni webhook orqali yuboradi, shuning uchun bot faqat so'rov kelganda ishlaydi va
oddiy hostingda (cPanel «Python App», Passenger) ham, VPS da ham ishlaydi.

    python server.py                 VPS: aiohttp shu kompyuterda PORT da; WEBHOOK_URL bo'lsa webhook, bo'lmasa polling
    passenger_wsgi.py                cPanel: Passenger shu faylni chaqiradi (ichida server.serve_unix)

Sozlamalar (.env yoki muhit o'zgaruvchilari, FAOL_ prefiksi bilan ham bo'ladi):
    BOT_TOKEN       botning maxfiy tokeni (faqat serverdagi .env da)
    PUBLIC_URL      API ning ommaviy manzili, masalan https://markazcrm.uz/faolfuqaro/api
                    (webhook: PUBLIC_URL/tg)
Muddat nazorati: cron har 5 daqiqada `python tick.py` ni ishga tushiradi (u PUBLIC_URL/tick ni chaqiradi).
"""
import asyncio
import hashlib
from datetime import datetime, timezone
import logging
import os
import sys

os.environ.setdefault("FAOL_SERVER", "1")
BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
os.chdir(BASE)

from aiohttp import web  # noqa: E402
from aiogram import Bot, Dispatcher  # noqa: E402
from aiogram.client.default import DefaultBotProperties  # noqa: E402
from aiogram.enums import ParseMode  # noqa: E402
from aiogram.webhook.aiohttp_server import SimpleRequestHandler  # noqa: E402

def _restore_db():
    """Birinchi ishga tushishda kompyuterdagi bazani ko'chirish: FAOL_DB_B64 (gzip+base64) bo'lsa va baza hali yo'q bo'lsa."""
    import base64
    import gzip
    data = os.environ.get("FAOL_DB_B64")
    path = os.path.join(BASE, os.environ.get("FAOL_DB_PATH") or "faolfuqaro.db")
    if data and not os.path.exists(path):
        with open(path, "wb") as f:
            f.write(gzip.decompress(base64.b64decode(data)))


_restore_db()
import bot as B  # noqa: E402

sys.modules.setdefault("bot", B)
import panel  # noqa: E402
from fsm_sqlite import SQLiteStorage  # noqa: E402

log = logging.getLogger("faolfuqaro.server")
PUBLIC_URL = (os.environ.get("FAOL_PUBLIC_URL") or B.ENV.get("PUBLIC_URL") or "").rstrip("/")
UPDATES = ["message", "edited_message", "callback_query", "my_chat_member", "chat_member"]


def webhook_secret():
    return hashlib.sha256(("faolfuqaro-webhook:" + B.TOKEN).encode()).hexdigest()[:48]


def setup_logging():
    logging.basicConfig(force=True, level=logging.INFO, format="%(asctime)s %(process)d %(levelname)s %(message)s",
                        handlers=[logging.StreamHandler(), logging.FileHandler(os.path.join(BASE, "bot.log"), encoding="utf-8")])


async def build(polling=False):
    """Bot, dispetcher va veb-ilova (panel API + webhook)."""
    setup_logging()
    if not B.TOKEN:
        raise SystemExit(".env faylida BOT_TOKEN yo'q")
    bot = Bot(B.TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher(storage=SQLiteStorage(B.db.path))
    dp.include_router(B.router)
    me = await bot.get_me()
    B.BOT_USERNAME = me.username or B.BOT_USERNAME
    panel.STATE.update(bot=bot, username=me.username)
    app = panel.make_app()
    if not polling:
        SimpleRequestHandler(dp, bot, secret_token=webhook_secret()).register(app, path="/api/tg")
    async def health(req):
        out = {"ok": True, "bot": me.username, "pid": os.getpid()}
        try:
            info = await bot.get_webhook_info()
            out.update(webhook=info.url or None, pending=info.pending_update_count, last_error=info.last_error_message,
                       last_error_ago_s=int(datetime.now(timezone.utc).timestamp() - info.last_error_date.timestamp()) if info.last_error_date else None)
        except Exception as e:
            out["webhook_error"] = str(e)[:200]
        return web.json_response(out, headers={"Cache-Control": "no-store"})
    app.router.add_get("/api/health", health)
    return bot, dp, app, me


async def once_per_deploy(bot):
    """Menyu, avatar va webhookni faqat kerak bo'lganda o'rnatadi (har bir jarayon ishga tushganda emas)."""
    try:
        if PUBLIC_URL:
            want = PUBLIC_URL + "/tg"
            info = await bot.get_webhook_info()
            if info.url != want:
                await bot.set_webhook(want, secret_token=webhook_secret(), allowed_updates=UPDATES, drop_pending_updates=False)
                log.info("Webhook o'rnatildi: %s", want)
        if PUBLIC_URL:
            B.db.kv_set("public_url", PUBLIC_URL)
            panel.tick_key()
        if B.db.kv_get("menus") != "v3":
            await B.set_menus(bot)
            B.db.kv_set("menus", "v3")
        await B.set_avatar(bot)
        await B.check_forum(bot, force=True)
    except Exception as e:
        log.warning("Boshlang'ich sozlash: %s", e)


async def serve_unix(path, ready=None):
    """Passenger uchun: ilova shu jarayonga xos Unix soketida tinglaydi."""
    bot, dp, app, me = await build()
    runner = web.AppRunner(app, access_log=None)
    await runner.setup()
    if os.path.exists(path):
        os.unlink(path)
    await web.UnixSite(runner, path).start()
    log.info("Server tayyor (Passenger, pid %s): @%s", os.getpid(), me.username)
    if ready:
        ready.set()
    asyncio.get_running_loop().create_task(once_per_deploy(bot))
    await asyncio.Event().wait()


async def serve_tcp(host, port):
    """VPS uchun: oddiy aiohttp server; PUBLIC_URL bo'lmasa — polling (sinov uchun)."""
    polling = not PUBLIC_URL
    bot, dp, app, me = await build(polling=polling)
    runner = web.AppRunner(app, access_log=None)
    await runner.setup()
    await web.TCPSite(runner, host, port).start()
    log.info("Server: http://%s:%s · @%s · %s", host, port, me.username, "polling" if polling else "webhook " + PUBLIC_URL + "/tg")
    asyncio.create_task(B.watcher(bot))
    if polling:
        await bot.delete_webhook(drop_pending_updates=False)
        await B.set_menus(bot)
        await dp.start_polling(bot)
    else:
        await once_per_deploy(bot)
        await asyncio.Event().wait()


if __name__ == "__main__":
    if "--tick-url" in sys.argv:
        print((PUBLIC_URL or "https://<domen>/faolfuqaro/api") + "/tick?key=" + panel.tick_key())
        sys.exit()
    port = int(os.environ.get("PORT") or B.ENV.get("PANEL_PORT") or 8080)
    try:
        asyncio.run(serve_tcp(os.environ.get("HOST", "127.0.0.1"), port))
    except KeyboardInterrupt:
        pass
