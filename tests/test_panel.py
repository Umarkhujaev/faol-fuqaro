"""Panel sinovi: bot bazasi → veb-panel (api/state), paneldagi amallar → fuqaroga xabar.

python tests/test_panel.py   (Telegram serverisiz, soxta sessiya bilan)
"""
import asyncio
import json
import os
import sys
import tempfile
from datetime import datetime, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
TMP = tempfile.mkdtemp()
os.environ.update(FAOL_BOT_TOKEN="123456:TEST", FAOL_OPERATOR_CHAT_ID="-100500", FAOL_ADMIN_IDS="900", FAOL_DB_PATH=os.path.join(TMP, "p.db"))
sys.argv = sys.argv[:1]

import aiohttp
from aiogram import Bot
from aiogram.methods import SendPhoto
sys.path.insert(0, os.path.join(ROOT, "tests"))
from test_flow import Fake  # noqa: E402  soxta Telegram sessiyasi

import bot as B  # noqa: E402
import panel  # noqa: E402


async def main():
    s = Fake()
    bot = Bot("123456:TEST", session=s)
    B.db.save_user(7, "998901112233", "Dilshoda")
    mk = lambda c, lat, lon, t: B.db.create(7, dict(cat=c, lat=lat, lon=lon, text=t, photo1="AgACp1", photo2="AgACp2", ai=93))
    r1 = mk("oqova", 41.3651, 69.2846, "Kanalizatsiya qudug'i toshib, oqova suv hovliga chiqmoqda")
    r2 = mk("daraxt", 41.3112, 69.2401, "Singan daraxt yo'lni to'sib qo'ydi")
    r3 = mk("yol", 41.2950, 69.2100, "Katta chuqur yo'l o'rtasida")
    runner = await panel.start(bot, "faolfuqaro_bot", "127.0.0.1", 18080)
    ok = 0

    def check(c, name):
        nonlocal ok
        print(("  ✓ " if c else "  ✗ ") + name)
        assert c, name
        ok += 1

    async with aiohttp.ClientSession() as h:
        st = await (await h.get("http://127.0.0.1:18080/api/state")).json()
        check(st["ok"] and len(st["reports"]) == 3, "api/state: 3 ta murojaat")
        a = st["reports"][0]
        check(a["id"] == "FF-24501" and a["p1"] == "api/file/AgACp1" and a["tl"][0]["s"] == "yangi", "murojaat maydonlari")
        check(not st["staff"] and a["txt"] == "" and a["lat"] == 41.365, "ommaviy: izohsiz, koordinata ~100 m")
        res = await h.post("http://127.0.0.1:18080/api/action", json={"rid": r1, "act": "acc"})
        check(res.status == 403 and B.db.get(r1)["status"] == "yangi", "tokensiz amal rad etildi")
        res = await h.post("http://127.0.0.1:18080/api/action", json={"rid": r1, "act": "acc"}, headers={"X-FF-Token": "900.9999999999.deadbeef"})
        check(res.status == 403, "soxta token rad etildi")
        c7 = B.db.code_new(7)
        j = await (await h.post("http://127.0.0.1:18080/api/login/code", json={"code": c7})).json()
        check(j["ok"] and j.get("token") and not j.get("staff"), "fuqaroga ilova tokeni beriladi (xodim emas)")
        CT = {"X-FF-Token": j["token"]}
        res = await h.post("http://127.0.0.1:18080/api/action", json={"rid": r1, "act": "acc"}, headers=CT)
        check(res.status == 403, "fuqaro tokeni bilan operator amali rad etildi")
        st7 = await (await h.get("http://127.0.0.1:18080/api/state", headers=CT)).json()
        mine = [x for x in st7["reports"] if x["mine"]]
        check(len(mine) == 3 and mine[0]["txt"], "fuqaro o'z murojaatlarini to'liq ko'radi")
        me = await (await h.get("http://127.0.0.1:18080/api/me", headers=CT)).json()
        check(me["name"] == "Dilshoda" and not me["warned"] and len(me["reports"]) == 3, "api/me")

        # ilovadan murojaat
        from test_flow import JPG
        def form(**kw):
            fd = aiohttp.FormData()
            for k, v in dict(cat="daraxt", lat="41.2800", lon="69.2000", text="Shamolda katta daraxt yiqilib yo'lni to'sdi").items():
                fd.add_field(k, kw.pop(k, v))
            for k, (data, name, ct) in kw.items():
                fd.add_field(k, data, filename=name, content_type=ct)
            return fd
        files = dict(photo1=(JPG, "a.jpg", "image/jpeg"), photo2=(JPG[:-2] + b"\xff\xd9", "b.jpg", "image/jpeg"))
        res = await h.post("http://127.0.0.1:18080/api/report", data=form(**files), headers=CT)
        jj = await res.json()
        check(res.status == 403 and jj.get("need_warn"), "ilova: MJtK roziligisiz murojaat qabul qilinmaydi")
        await h.post("http://127.0.0.1:18080/api/warn", headers=CT)
        check(B.db.warned(7), "api/warn: rozilik saqlandi")
        res = await h.post("http://127.0.0.1:18080/api/report", data=form(photo1=files["photo1"]), headers=CT)
        check(res.status == 400 and "2 ta surat" in (await res.json())["error"], "ilova: 2 ta surat majburiy")
        res = await h.post("http://127.0.0.1:18080/api/report", data=form(lat="43.2", lon="76.9", **files), headers=CT)
        check(res.status == 400 and "tashqarida" in (await res.json())["error"], "ilova: O'zbekistondan tashqari rad etildi")
        n0 = len(s.calls)
        files["voice"] = (b"OggS" + b"0" * 200, "izoh.ogg", "audio/ogg")
        res = await h.post("http://127.0.0.1:18080/api/report", data=form(**files), headers=CT)
        jj = await res.json()
        rr = B.db.c.execute("SELECT * FROM reports ORDER BY id DESC").fetchone()
        check(res.status == 200 and jj["ok"] and not jj["merged"] and rr["source"] == "app" and rr["voice"], f"ilova: murojaat yaratildi {jj.get('id')}")
        check(any(isinstance(c, SendPhoto) and c.chat_id == -100500 and jj["id"] in (c.caption or "") for c in s.calls[n0:]),
              "ilovadagi murojaat operatorlar guruhiga tushdi (bot bilan integratsiya)")
        check(any(isinstance(c, SendPhoto) and c.chat_id == 7 and "ilovadan" in (c.caption or "") for c in s.calls[n0:]),
              "fuqaroga botda ham kartochka keldi")
        res = await h.post("http://127.0.0.1:18080/api/report", data=form(lat="41.28003", lon="69.20004", **files), headers=CT)
        jj = await res.json()
        check(jj["ok"] and jj["merged"] and "o'zingiz" in jj["text"], "ilova: 10 m ichida takroriy — yangi murojaat ochilmadi")
        nt = await (await h.get("http://127.0.0.1:18080/api/notices", headers=CT)).json()
        check(nt["items"] and nt["items"][0]["kind"] == "new", "qo'ng'iroqcha: murojaat qabul qilindi bildirishnomasi")
        ov = await (await h.get("http://127.0.0.1:18080/api/oversight")).json()
        check(ov["ok"] and ov["open"] >= 3 and "overdue_list" in ov, "api/oversight: jamoatchilik nazorati")
        pa = await h.post("http://127.0.0.1:18080/api/partner_apply", json={"name": "Ali", "org": "Yashil Do'kon MChJ", "phone": "+998 90 123 45 67", "kind": "homiy", "msg": "Ball evaziga chegirma"})
        check((await pa.json())["ok"] and any("hamkorlik arizasi" in (getattr(c, "text", "") or "") for c in s.calls[-3:]), "hamkorlik arizasi adminga yetdi")
        bad = await h.post("http://127.0.0.1:18080/api/broadcast", json={"title": "Test", "text": "Salom hammaga"}, headers=CT)
        check(bad.status == 403, "fuqaro umumiy xabar yubora olmaydi")
        B.db.save_user(900, "998900000900", "Admin")
        j = await (await h.post("http://127.0.0.1:18080/api/login/code", json={"code": B.db.code_new(900)})).json()
        check(j["ok"] and j.get("staff") and j.get("token"), "administratorga token beriladi")
        TOK = {"X-FF-Token": j["token"]}
        bc = await (await h.post("http://127.0.0.1:18080/api/broadcast", json={"title": "Shanbalik", "text": "Shanba kuni mahallada obodonlashtirish"}, headers=TOK)).json()
        nt = await (await h.get("http://127.0.0.1:18080/api/notices")).json()
        check(bc["ok"] and nt["items"][0]["title"] == "Shanbalik" and nt["items"][0]["all"], "admin: hammaga e'lon → ilova qo'ng'iroqchasi")
        pr = await (await h.post("http://127.0.0.1:18080/api/partners", json={"name": "Hamkor", "url": "https://example.uz", "offer": "10% chegirma"}, headers=TOK)).json()
        pl = await (await h.get("http://127.0.0.1:18080/api/partners")).json()
        check(pr["ok"] and pl["items"][0]["name"] == "Hamkor", "admin: hamkor brend qo'shildi")
        st2 = await (await h.get("http://127.0.0.1:18080/api/state", headers=TOK)).json()
        check(st2["staff"] and st2["reports"][0]["txt"].startswith("Kanalizatsiya"), "token bilan to'liq ma'lumot")
        f = await h.get("http://127.0.0.1:18080/api/file/AgACnotours")
        check(f.status == 404, "begona fayl ID si berilmaydi")
        o = await h.options("http://127.0.0.1:18080/api/state", headers={"Origin": "https://umarkhujaev.github.io"})
        check(o.headers.get("Access-Control-Allow-Origin") == "https://umarkhujaev.github.io", "CORS: GitHub Pages")
        t = await h.get("http://127.0.0.1:18080/api/tick?key=" + panel.tick_key())
        check(t.status == 200 and (await h.get("http://127.0.0.1:18080/api/tick?key=x")).status == 403, "tick: faqat kalit bilan")
        f = await h.get("http://127.0.0.1:18080/api/file/AgACp1")
        check(f.status == 200 and len(await f.read()) > 1000, "surat proksi")
        idx = await h.get("http://127.0.0.1:18080/")
        check(idx.status == 200 and "Faol" in await idx.text(), "index.html beriladi")
        js = await h.get("http://127.0.0.1:18080/js/web.js")
        check(js.status == 200, "statik fayllar")

        post = lambda d: h.post("http://127.0.0.1:18080/api/action", json=d, headers=TOK)
        res = await post({"rid": r1, "act": "plan", "date": "2020-01-01", "note": "x"})
        check(res.status == 409, "noto'g'ri sana rad etildi")
        res = await post({"rid": r1, "act": "acc"})
        check((await res.json())["ok"] and B.db.get(r1)["status"] == "qabul", "panel: qabul qilish")
        check(any(getattr(c, "chat_id", None) == 7 and "qabul qilindi" in (getattr(c, "text", "") or "") for c in s.calls), "fuqaroga xabar ketdi")
        await post({"rid": r1, "act": "go", "brig": "Brigada 2"})
        check(B.db.get(r1)["status"] == "ishda" and B.db.get(r1)["brigade"] == "Brigada 2", "panel: brigada")
        fd = aiohttp.FormData()
        fd.add_field("rid", str(r1)); fd.add_field("note", "Quduq tozalandi")
        fd.add_field("photo", open("/tmp/after.jpg", "rb") if os.path.exists("/tmp/after.jpg") else b"x" * 2000, filename="k.jpg", content_type="image/jpeg")
        res = await h.post("http://127.0.0.1:18080/api/done", data=fd, headers=TOK)
        j = await res.json()
        check(j["ok"] and B.db.get(r1)["status"] == "tasdiq" and B.db.get(r1)["after_photo"], "panel: bajarildi + surat")
        check(any(isinstance(c, SendPhoto) and c.chat_id == 7 and "bajardi" in (c.caption or "") for c in s.calls), "fuqaroga tasdiq so'rovi")
        await post({"rid": r2, "act": "acc"})
        d = (datetime.now() + timedelta(days=12)).strftime("%Y-%m-%d")
        res = await post({"rid": r2, "act": "plan", "date": d, "note": "Kapital ta'mirlash"})
        check((await res.json())["ok"] and B.db.get(r2)["status"] == "rejada", "panel: rejaga kiritish")
        B.db.set(r3, due=(B.db.now() - timedelta(hours=300)).isoformat())
        st = await (await h.get("http://127.0.0.1:18080/api/state")).json()
        check({x["st"] for x in st["reports"]} == {"tasdiq", "rejada", "yangi"}, "holatlar yangilandi")
        json.dump(st, open(os.path.join(TMP, "state.json"), "w"), ensure_ascii=False)
        j = await (await h.get("http://127.0.0.1:18080/api/login/zz9")).json()
        check(j["ok"] and not j["verified"], "api/login: tasdiqlanmagan kod")
        B.db.login_set("zz9", 7)
        j = await (await h.get("http://127.0.0.1:18080/api/login/zz9")).json()
        check(j["verified"] and j["name"] == "Dilshoda" and "•" in j["phone"], "api/login: bot tasdig'idan keyin (raqam yashirilgan)")
        B.db.add_ball(7, 200, "sinov"); b0 = B.db.user(7)["ball"]
        res = await post({"rid": r3, "act": "fake"})
        check((await res.json())["ok"] and B.db.get(r3)["status"] == "rad" and B.db.user(7)["ball"] == b0 - 100 and not B.db.blocked(7), "panel: yolg'on axborot → −100, blok yo'q")
        c = B.db.code_new(7)
        j = await (await h.post("http://127.0.0.1:18080/api/login/code", json={"code": c})).json()
        check(j["ok"] and j["name"] == "Dilshoda" and "•" in j["phone"], "api/login/code: kod bilan kirish")
        r2 = await h.post("http://127.0.0.1:18080/api/login/code", json={"code": c})
        check(r2.status == 400, "api/login/code: kod qayta ishlamaydi")
        o = await h.get("http://127.0.0.1:18080/auth/oneid", allow_redirects=False)
        check(o.status == 200 and "client_id" in await o.text(), "OneID sozlanmagan bo'lsa yo'riqnoma ko'rsatiladi")

    # brauzerda jonli rejim
    try:
        from playwright.async_api import async_playwright
        async with async_playwright() as p:
            br = await p.chromium.launch(executable_path="/usr/bin/google-chrome")
            pg = await br.new_page(viewport={"width": 1440, "height": 900})
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            await pg.goto("http://127.0.0.1:18080/")
            await pg.wait_for_timeout(2500)
            txt = await pg.inner_text("body")
            check("Jonli" in txt and "faolfuqaro_bot" in txt, "brauzer: jonli rejim yoqildi")
            await pg.screenshot(path="/tmp/live_markaz.png")
            await pg.goto("http://127.0.0.1:18080/#tashkilot")
            await pg.wait_for_timeout(1200)
            await pg.screenshot(path="/tmp/live_org.png")
            check(not errs, f"brauzer xatosiz {errs[:2]}")
            await br.close()
    except ImportError:
        print("  (playwright yo'q — brauzer sinovi o'tkazib yuborildi)")
    await runner.cleanup()
    print(f"\n{ok} ta tekshiruv o'tdi")
    await bot.session.close()


asyncio.run(main())
