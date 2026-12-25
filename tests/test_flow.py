"""To'liq oqim sinovi: Telegram serverisiz, soxta sessiya bilan.

python tests/test_flow.py
"""
import asyncio
import io
import os
import sys
import tempfile
from datetime import datetime, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp()
os.environ.update(FAOL_BOT_TOKEN="123456:TEST", FAOL_OPERATOR_CHAT_ID="-100500", FAOL_ADMIN_IDS="900", FAOL_DB_PATH=os.path.join(TMP, "t.db"))

from aiogram import Bot, Dispatcher
from aiogram.client.session.base import BaseSession
from aiogram.methods import (AnswerCallbackQuery, CopyMessage, CreateChatInviteLink, CreateForumTopic, EditMessageCaption,
                             EditMessageReplyMarkup, EditMessageText, GetFile, GetMe, PinChatMessage, SendDocument,
                             SendMediaGroup, SendMessage, SendPhoto, SetChatPhoto, SetMessageReaction, SetMyProfilePhoto)
from aiogram.types import Chat, ChatInviteLink, File, ForumTopic, Message, MessageId, PhotoSize, Update, User

import bot as B
from PIL import Image

SAMPLE = sys.argv[1] if len(sys.argv) > 1 else "/tmp/before.jpg"
JPG = open(SAMPLE, "rb").read()
_b = io.BytesIO()
Image.open(io.BytesIO(JPG)).resize((64, 48)).save(_b, "JPEG")
TINY = _b.getvalue()


class Fake(BaseSession):
    def __init__(self):
        super().__init__()
        self.calls, self.mid, self.forum = [], 1000, False

    async def close(self):
        pass

    async def make_request(self, bot, method, timeout=None):
        self.calls.append(method)
        self.mid += 1
        now = datetime.now()
        if isinstance(method, GetMe):
            return User(id=42, is_bot=True, first_name="Faol Fuqaro", username="faolfuqaro_bot")
        if isinstance(method, GetFile):
            return File(file_id=method.file_id, file_unique_id="u" + method.file_id, file_path=f"photos/{method.file_id}.jpg")
        if type(method).__name__ in ("SendMessage", "SendPhoto", "SendDocument", "SendVoice", "SendVideo", "SendAudio"):
            from aiogram.types import Document, Video, Voice
            chat = Chat(id=method.chat_id, type="private" if method.chat_id > 0 else "supergroup")
            kw = {}
            n = type(method).__name__
            if n == "SendPhoto":
                kw["photo"] = [PhotoSize(file_id=f"p{self.mid}", file_unique_id=f"up{self.mid}", width=1280, height=720)]
            if n == "SendVoice":
                kw["voice"] = Voice(file_id=f"vo{self.mid}", file_unique_id=f"uvo{self.mid}", duration=5)
            if n == "SendVideo":
                kw["video"] = Video(file_id=f"vd{self.mid}", file_unique_id=f"uvd{self.mid}", width=640, height=480, duration=9)
            if n in ("SendDocument", "SendAudio"):
                kw["document"] = Document(file_id=f"dc{self.mid}", file_unique_id=f"udc{self.mid}")
            return Message(message_id=self.mid, date=now, chat=chat, text=getattr(method, "text", None), **kw)
        if type(method).__name__ == "GetChat":
            from aiogram.types import AcceptedGiftTypes, ChatFullInfo
            return ChatFullInfo(id=method.chat_id, type="supergroup", is_forum=self.forum, accent_color_id=0, max_reaction_count=11,
                                accepted_gift_types=AcceptedGiftTypes(unlimited_gifts=False, limited_gifts=False,
                                                                      unique_gifts=False, premium_subscription=False, gifts_from_channels=False))
        if isinstance(method, CreateForumTopic):
            return ForumTopic(message_thread_id=self.mid, name=method.name, icon_color=method.icon_color or 0x6FB9F0)
        if isinstance(method, CreateChatInviteLink):
            return ChatInviteLink(invite_link=f"https://t.me/+inv{self.mid}", creator=User(id=42, is_bot=True, first_name="b"),
                                  creates_join_request=False, is_primary=False, is_revoked=False)
        if isinstance(method, CopyMessage):
            return MessageId(message_id=self.mid)
        if isinstance(method, SendMediaGroup):
            return [Message(message_id=self.mid, date=now, chat=Chat(id=method.chat_id, type="supergroup"))]
        if isinstance(method, (AnswerCallbackQuery, EditMessageReplyMarkup, EditMessageText)):
            return True
        return True

    async def stream_content(self, url, headers=None, timeout=30, chunk_size=65536, raise_for_status=True):
        yield TINY if "tiny" in url else JPG


U = User(id=7, is_bot=False, first_name="Dilshoda")
OP = User(id=900, is_bot=False, first_name="Rustam")
PCHAT = Chat(id=7, type="private")
GCHAT = Chat(id=-100500, type="supergroup", title="Operatorlar")
uid = [1]


def upd(**msg):
    uid[0] += 1
    frm = msg.pop("frm", U)
    chat = msg.pop("chat", PCHAT)
    return Update(update_id=uid[0], message=Message(message_id=uid[0], date=datetime.now(), chat=chat, from_user=frm, **msg))


def cb(data, frm=U, chat=PCHAT):
    uid[0] += 1
    from aiogram.types import CallbackQuery
    m = Message(message_id=uid[0], date=datetime.now(), chat=chat, from_user=User(id=42, is_bot=True, first_name="b"), text="x")
    return Update(update_id=uid[0], callback_query=CallbackQuery(id=str(uid[0]), from_user=frm, chat_instance="c", message=m, data=data))


def photo(fid, w=1280, h=960):
    return [PhotoSize(file_id=fid, file_unique_id="u" + fid, width=w, height=h)]


def reply_to(mid, chat=GCHAT):
    return Message(message_id=mid, date=datetime.now(), chat=chat, from_user=User(id=42, is_bot=True, first_name="b"), text="k")


def last_text(s, chat_id=None):
    for c in reversed(s.calls):
        if isinstance(c, (SendMessage, SendPhoto)) and (chat_id is None or c.chat_id == chat_id):
            return getattr(c, "text", None) or getattr(c, "caption", "") or ""
    return ""


async def main():
    s = Fake()
    bot = Bot("123456:TEST", session=s)
    dp = Dispatcher()
    dp.include_router(B.router)
    f = lambda u: dp.feed_update(bot, u)
    ok = 0

    def check(cond, name):
        nonlocal ok
        print(("  ✓ " if cond else "  ✗ ") + name)
        assert cond, name
        ok += 1

    from aiogram.types import Contact, Location, Video
    await f(upd(text="/start"))
    check("telefon" in last_text(s).lower(), "start: telefon so'raladi")
    await f(upd(contact=Contact(phone_number="+998901112233", first_name="D", user_id=7)))
    check(B.db.user(7)["phone"] == "998901112233", "telefon saqlandi")
    check("199-moddasi" in last_text(s) and "1 baravaridan 3 baravarigacha" in last_text(s), "ro'yxatdan keyin MJtK 199 ogohlantirishi")
    await f(upd(text="📸 Murojaat yuborish"))
    check("199-moddasi" in last_text(s) and B.db.get(1) is None, "rozilik bermaguncha murojaat boshlanmaydi")
    await f(cb("wn:"))
    check(B.db.warned(7), "rozilik saqlandi")

    await f(upd(text="📸 Murojaat yuborish"))
    check("xavf" in last_text(s).lower() and "2 ta surat" in last_text(s) and "dumaloq" in last_text(s), "eslatma (2 surat, video, ovoz) va xavf savoli")
    await f(cb("d:1"))
    check("101" in last_text(s), "xavf bor → SOS raqamlari")

    await f(upd(text="/murojaat"))
    await f(cb("d:0"))
    check("bo'limini" in last_text(s) and "43 turdagi" in last_text(s), "bo'limlar ko'rsatildi (43 toifa)")
    await f(cb("sec:suv"))
    em = next(c for c in reversed(s.calls) if isinstance(c, EditMessageCaption))
    check("Oqova suv toshishi" in str(em.reply_markup) and "Ochiq yoki singan lyuk" in str(em.reply_markup), "bo'lim ichidagi toifalar")
    await f(cb("c:oqova"))
    check("joylashuv" in last_text(s).lower(), "joylashuv so'raldi")
    await f(upd(text="salom"))
    check("tugmasini" in last_text(s), "joylashuv o'rniga matn → eslatma")
    await f(upd(location=Location(latitude=43.2, longitude=76.9)))
    check("tashqarida" in last_text(s), "O'zbekistondan tashqaridagi nuqta rad etildi")
    await f(upd(location=Location(latitude=41.3651, longitude=69.2846)))
    check(any("Yunusobod tumani" in (getattr(c, "text", "") or "") for c in s.calls[-3:]), "hudud avtomatik: Yunusobod tumani")
    check("1-surat" in last_text(s), "1-surat so'raldi")
    await f(upd(photo=photo("small", 400, 300)))
    check("kichik" in last_text(s), "kichik surat rad etildi")
    await f(upd(photo=photo("ph1")))
    check("2-surat" in last_text(s), "1-surat qabul qilindi")
    await f(upd(photo=photo("ph1")))
    check("farq" in last_text(s), "bir xil surat rad etildi")
    await f(upd(photo=photo("ph2")))
    check("Video" in last_text(s), "video bosqichi")
    check("dumaloq" in last_text(s), "video bosqichi: oddiy yoki dumaloq")
    await f(upd(video=Video(file_id="v1", file_unique_id="uv1", width=1280, height=720, duration=2)))
    check("3–60" in last_text(s), "juda qisqa video rad etildi")
    await f(upd(video=Video(file_id="v1", file_unique_id="uv1", width=1280, height=720, duration=24)))
    check("Izoh" in last_text(s) and "ovozli" in last_text(s), "video qabul qilindi, izoh: matn yoki ovoz")
    await f(upd(text="qisqa"))
    check("kamida" in last_text(s), "qisqa tavsif rad etildi")
    await f(upd(text="Kanalizatsiya qudug'i toshib, oqova suv bolalar maydonchasiga oqmoqda"))
    check(any(isinstance(c, SendPhoto) and "Tekshiring" in (c.caption or "") for c in s.calls), "oldindan ko'rish kartochkasi")
    await f(cb("s:ok"))
    r = B.db.get(1)
    check(r and r["status"] == "yangi" and r["video"] == "v1", "murojaat saqlandi")
    gcard = next(c for c in s.calls if isinstance(c, SendPhoto) and c.chat_id == -100500)
    check("Reply" in gcard.caption and "FF-24501" in gcard.caption and "Suv ta'minoti" in gcard.caption,
          "guruhga bitta kartochka: kod, mas'ul tashkilot, Reply eslatmasi")
    check(r["op_msg"] is not None and B.db.msg_rid(-100500, r["op_msg"]) == 1, "operator xabari murojaatga bog'landi")
    check("toifa tavsifga mos" in gcard.caption and "xavf belgilari: bola" in gcard.caption, "saralash: toifa mos, xavf belgisi")
    check("Yunusobod tumani, Toshkent shahri" in gcard.caption and "#Yunusobod" in gcard.caption, "kartochkada hudud va heshteg")
    check(B.db.get(1)["district_id"] == "UZ-TK-yunusabad", "hudud bazaga yozildi")

    # dublikat: boshqa fuqaro 20 m narida
    U2 = User(id=8, is_bot=False, first_name="Aziz")
    p2 = Chat(id=8, type="private")
    B.db.save_user(8, "998907778899", "Aziz")
    B.db.set_warned(8)
    await f(upd(text="/murojaat", frm=U2, chat=p2))
    await f(cb("d:0", frm=U2, chat=p2))
    await f(cb("c:oqova", frm=U2, chat=p2))
    await f(upd(location=Location(latitude=41.36525, longitude=69.2847), frm=U2, chat=p2))
    check("allaqachon" in last_text(s, 8), "50 m ichida dublikat topildi")
    await f(cb(f"j:{r['id']}", frm=U2, chat=p2))
    check(B.db.joiners(1) == [8], "ikkinchi fuqaro qo'shildi")

    # takroriy murojaat: 10 m ichida avtomatik birlashtiriladi
    U3, p3 = User(id=11, is_bot=False, first_name="Nodira"), Chat(id=11, type="private")
    B.db.save_user(11, "998905554433", "Nodira")
    B.db.set_warned(11)
    await f(upd(text="/murojaat", frm=U3, chat=p3))
    await f(cb("d:0", frm=U3, chat=p3))
    await f(cb("c:oqova", frm=U3, chat=p3))
    await f(upd(location=Location(latitude=41.36513, longitude=69.28462), frm=U3, chat=p3))
    check("Takroriy murojaat" in last_text(s, 11) and "birlashtirildi" in last_text(s, 11) and 11 in B.db.joiners(1),
          "10 m ichida takroriy murojaat avtomatik birlashtirildi")
    check(any("takroriy murojaat keldi" in (getattr(c, "text", "") or "") for c in s.calls), "tashkilotga takroriy murojaat haqida xabar")
    check(B.db.notices_for(11)[0]["kind"] == "merge", "ilova qo'ng'iroqchasiga bildirishnoma")
    B.db.c.execute("DELETE FROM joins WHERE user_id=11"); B.db.c.commit()

    # operator
    await f(cb("o:acc:1", frm=U, chat=PCHAT))
    check(B.db.get(1)["status"] == "yangi", "oddiy foydalanuvchi operator amalini bajara olmaydi")
    await f(cb("o:acc:1", frm=OP, chat=GCHAT))
    check(B.db.get(1)["status"] == "qabul", "operator qabul qildi")
    check("qabul qilindi" in last_text(s, 7), "fuqaroga xabar ketdi")
    await f(cb("o:go:1", frm=OP, chat=GCHAT))
    check(B.db.get(1)["status"] == "ishda", "brigada yuborildi")
    await f(cb("o:done:1", frm=OP, chat=GCHAT))
    await f(upd(photo=photo("after0"), frm=OP, chat=GCHAT))
    check(B.db.get(1)["status"] == "ishda" and "Qaysi murojaatga" in last_text(s, -100500), "Reply'siz surat → eslatma, bog'lanmadi")
    await f(upd(text="Brigada 30 daqiqada yetib boradi", frm=OP, chat=GCHAT, reply_to_message=reply_to(B.db.get(1)["op_msg"])))
    check("30 daqiqada" in last_text(s, 7) and "Reply" in last_text(s, 7), "matnli Reply → fuqaroga izoh")
    check(isinstance(s.calls[-1], SetMessageReaction), "operator xabariga 👍 reaksiya")
    cmsg = s.calls[-2]
    cmid = next(m for (m,) in B.db.c.execute("SELECT msg FROM msgmap WHERE chat=7 AND rid=1 ORDER BY msg DESC LIMIT 1"))
    await f(upd(text="Rahmat, kutyapmiz. Hid juda kuchli", reply_to_message=reply_to(cmid, PCHAT)))
    rel = next(c for c in reversed(s.calls) if isinstance(c, SendMessage) and c.chat_id == -100500)
    check("arizachidan" in rel.text and rel.reply_parameters.message_id == B.db.get(1)["op_msg"], "fuqaro Reply → tashkilotga, kartochkaga bog'langan")
    check("Dilshoda" not in rel.text and "998" not in rel.text, "fuqaro shaxsi tashkilotga ko'rinmaydi")
    await f(upd(photo=photo("after1"), frm=OP, chat=GCHAT, reply_to_message=reply_to(B.db.get(1)["op_msg"])))
    r = B.db.get(1)
    check(r["status"] == "tasdiq" and r["after_photo"] == "after1", "keyingi holat surati yuklandi")
    check(any(isinstance(c, SendPhoto) and c.chat_id == 7 and "bajardi" in (c.caption or "") for c in s.calls), "fuqaroga tasdiq so'rovi")

    # rad etish → qayta
    await f(cb("u:no:1", frm=U2, chat=p2))
    check(B.db.get(1)["status"] == "tasdiq", "boshqa fuqaro tasdiqlay olmaydi")
    await f(cb("u:no:1"))
    check(B.db.get(1)["status"] == "qayta", "fuqaro rad etdi → qayta ochildi")
    await f(upd(photo=photo("after2"), caption="FF-24501 qayta tozalandi", frm=OP, chat=GCHAT))
    check(B.db.get(1)["status"] == "tasdiq", "Reply'siz, lekin izohda kod → to'g'ri murojaatga bog'landi")
    await f(cb("u:ok:1"))
    r = B.db.get(1)
    check(r["status"] == "hal", "fuqaro tasdiqladi → hal")
    check(B.db.user(7)["ball"] == 35, f"ball: 30 + video 5 = {B.db.user(7)['ball']}")
    check(B.db.user(8)["ball"] == 5, "qo'shilgan fuqaroga +5")

    # reja
    rid2 = B.db.create(7, dict(cat="yol", lat=41.30, lon=69.20, text="Katta chuqur yo'l o'rtasida", photo1="a", photo2="b"))
    B.db.status(rid2, "qabul", "test")
    B.db.map_msg(-100500, 555, rid2)
    await f(upd(text="31.13.2027 xato", frm=OP, chat=GCHAT, reply_to_message=reply_to(555)))
    check("formati" in last_text(s, -100500), "noto'g'ri sana rad etildi")
    dd = (datetime.now() + timedelta(days=20)).strftime("%d.%m.%Y")
    await f(upd(text=f"{dd} Kapital ta'mirlash rejasiga kiritildi", frm=OP, chat=GCHAT, reply_to_message=reply_to(555)))
    check(B.db.get(rid2)["status"] == "rejada", "rejaga kiritildi")

    # eskalatsiya
    rid3 = B.db.create(7, dict(cat="elektr", lat=41.31, lon=69.21, text="Sim uzilib yerda yotibdi", photo1="a", photo2="b"))
    B.db.set(rid3, due=(B.db.now() - timedelta(hours=5)).isoformat())
    await B.tick(bot)
    check(B.db.get(rid3)["esc"] == 3, "elektr 5 soat kechikdi → 3-bosqich")
    check("xalq qabulxonasiga" in last_text(s, -100500), "operatorlarga eskalatsiya xabari")
    check(any(isinstance(c, SendPhoto) and "3-bosqich" in (c.caption or "") and "Kutayotgan fuqarolar" in (c.caption or "") for c in s.calls[-12:]),
          "xalq qabulxonasi bo'limiga kartochka va kechikish")
    ov = B.oversight_text(B.oversight_stats())
    check("Muddati o'tgan" in ov and "Kechikib hal qilingan" in ov and B.db.code(rid3) in ov, "kunlik nazorat hisoboti")

    # ovozli izoh bilan murojaat
    from aiogram.types import Voice
    from aiogram.methods import SendVoice
    await f(upd(text="/murojaat"))
    await f(cb("d:0"))
    await f(cb("c:daraxt"))
    await f(upd(location=Location(latitude=41.3000, longitude=69.2400)))
    await f(upd(photo=photo("ph5")))
    await f(upd(photo=photo("ph6")))
    await f(cb("v:skip"))
    await f(upd(voice=Voice(file_id="vo1", file_unique_id="uvo1", duration=1)))
    check("2–120" in last_text(s), "juda qisqa ovozli xabar rad etildi")
    await f(upd(voice=Voice(file_id="vo1", file_unique_id="uvo1", duration=9)))
    check("Ovozli izoh qabul qilindi" in last_text(s), "ovozli izoh qabul qilindi")
    await f(cb("dv:go"))
    check(any(isinstance(c, SendPhoto) and "ovozli izoh" in (c.caption or "") for c in s.calls[-4:]), "oldindan ko'rishda ovozli izoh")
    await f(cb("s:ok"))
    rv = B.db.c.execute("SELECT * FROM reports WHERE voice IS NOT NULL ORDER BY id DESC").fetchone()
    check(rv and rv["voice"] == "voice:vo1", "ovozli izoh bazada")
    check(any(isinstance(c, SendVoice) and c.chat_id == -100500 for c in s.calls[-8:]), "ovozli izoh tashkilot kartochkasiga yuborildi")

    # avtomatik tasdiq
    rid4 = B.db.create(7, dict(cat="chiroq", lat=41.32, lon=69.22, text="Chiroqlar yonmayapti butun ko'chada", photo1="a", photo2="b"))
    B.db.set(rid4, status="tasdiq", after_photo="c", done_at=(B.db.now() - timedelta(hours=73)).isoformat())
    await B.tick(bot)
    check(B.db.get(rid4)["status"] == "hal", "72 soatdan keyin avtomatik tasdiq")

    # oylik limit
    B.db.add_ball(7, 1000, "test")
    check(B.db.month_earned(7) <= 300, f"oylik limit 300: {B.db.month_earned(7)}")

    # atayin yolg'on axborot: isbot → nazoratchi → −100 → e'tiroz
    B.db.add_ball(8, 150, "sinov uchun boshlang'ich ball")
    b0 = B.db.user(8)["ball"]
    rid5 = B.db.create(8, dict(cat="it", lat=41.33, lon=69.23, text="Soxta xabar sinov uchun yozildi", photo1="a", photo2="b"))
    B.db.map_msg(-100500, 777, rid5)
    await f(cb(f"o:fake:{rid5}", frm=OP, chat=GCHAT))
    check(B.db.get(rid5)["status"] == "yangi", "tugma darhol jarima bermaydi — isbot so'raydi")
    await f(upd(text="Yolg'on: bunday it yo'q", frm=OP, chat=GCHAT, reply_to_message=reply_to(777)))
    check(B.db.get(rid5)["status"] == "yangi" and "Isbot kerak" in last_text(s, -100500), "suratsiz da'vo qabul qilinmadi")
    await f(upd(photo=photo("proof1"), caption="Yolg'on: qisqa", frm=OP, chat=GCHAT, reply_to_message=reply_to(777)))
    check(B.db.get(rid5)["status"] == "yangi" and "kamida 15" in last_text(s, -100500), "asossiz (qisqa) sabab qabul qilinmadi")
    await f(upd(photo=photo("proof1"), caption="Yolg'on: joyga brigada bordi, 3 soat kuzatildi, daydi it umuman yo'q, aholi ham tasdiqladi",
                frm=OP, chat=GCHAT, reply_to_message=reply_to(777)))
    r5 = B.db.get(rid5)
    check(r5["status"] == "tekshiruv" and r5["fake_photo"] == "proof1" and B.db.user(8)["ball"] == b0, "da'vo isbot bilan → tekshiruv, ball hali ayirilmadi")
    check(any(isinstance(c, SendPhoto) and c.chat_id == 8 and "mustaqil nazoratchi" in (c.caption or "") for c in s.calls[-12:]),
          "fuqaroga tashkilot isboti va izoh huquqi yuborildi")
    mod = next(c for c in reversed(s.calls) if isinstance(c, SendMessage) and c.chat_id == 900 and "Nazorat" in c.text)
    check("Fuqaro dalili" in mod.text and "Fuqaro tarixi" in mod.text and "fk:ok" in str(mod.reply_markup), "nazoratchiga dalillar kartochkasi")
    await f(cb(f"fk:ok:{rid5}", frm=U2, chat=p2))
    check(B.db.get(rid5)["status"] == "tekshiruv", "fuqaro/operator qaror qabul qila olmaydi")
    await f(cb(f"fk:ok:{rid5}", frm=OP, chat=Chat(id=900, type="private")))
    check(B.db.get(rid5)["status"] == "rad" and not B.db.blocked(8), "nazoratchi tasdiqladi → rad, hisob bloklanmadi")
    check(B.db.user(8)["ball"] == b0 - 100, f"−100 ball: {b0} → {B.db.user(8)['ball']}")
    pr = next(c for c in reversed(s.calls) if isinstance(c, SendPhoto) and c.chat_id == 8)
    check("Yopilish bayonnomasi" in pr.caption and "bloklanmaydi" in pr.caption and "et:" in str(pr.reply_markup), "fuqaroga bayonnoma + e'tiroz tugmasi")
    check(any(isinstance(c, SendMessage) and c.chat_id == -100500 and "Yopilish bayonnomasi" in c.text for c in s.calls[-8:]),
          "tashkilotga ham bayonnoma")
    await f(cb(f"et:{rid5}", frm=U2, chat=p2))
    await f(upd(text="qisqa", frm=U2, chat=p2))
    check("kamida 20" in last_text(s, 8), "qisqa e'tiroz qabul qilinmadi")
    await f(upd(text="It har kuni ertalab shu yerda bo'ladi, qo'shnilar ham ko'rgan, surat ertalab soat 8 da olingan", frm=U2, chat=p2))
    check(B.db.get(rid5)["status"] == "etiroz", "e'tiroz qabul qilindi")
    await f(cb(f"ap:ok:{rid5}", frm=OP, chat=Chat(id=900, type="private")))
    check(B.db.get(rid5)["status"] == "qayta" and B.db.user(8)["ball"] == b0, "e'tiroz qanoatlantirildi: ball qaytdi, qayta ochildi")
    check(any(isinstance(c, SendMessage) and c.chat_id == 8 and "qayta ochildi" in c.text for c in s.calls[-6:]), "fuqaroga qaror bayonnomasi")
    await f(cb(f"et:{rid5}", frm=U2, chat=p2))
    check("allaqachon" in str(s.calls[-1]), "ikkinchi e'tiroz yo'q")
    await f(upd(text="/murojaat", frm=U2, chat=p2))
    check("Xavf tekshiruvi" in last_text(s, 8), "jarimadan keyin ham murojaat yubora oladi")

    U3 = User(id=9, is_bot=False, first_name="Nodira")
    p3 = Chat(id=9, type="private")
    # deep-link: saytdan Telegram orqali kirish
    await f(upd(text="/start login_abc123"))
    check(B.db.login_get("abc123") is not None and "tasdiqlandi" in last_text(s, 7).lower(), "login_ kodi: ro'yxatdan o'tgan fuqaro darhol tasdiqlandi")
    await f(upd(text="/start login_new777", frm=U3, chat=p3))
    check("Raqamni ulashish" in str(s.calls[-1]), "yangi fuqarodan raqam so'raladi")
    await f(upd(contact=Contact(phone_number="+998935550011", first_name="Nodira", user_id=9), frm=U3, chat=p3))
    check(B.db.login_get("new777") is not None and any("Sayt yoki ilovaga qayting" in (getattr(c, "text", "") or "") for c in s.calls[-4:]), "raqam ulashilgach kirish tasdiqlandi")
    check("199-moddasi" in last_text(s, 9), "yangi foydalanuvchiga MJtK ogohlantirishi ham ko'rsatildi")
    # ilova/sayt uchun 6 xonali kod
    await f(upd(text="/kod"))
    import re as _re
    mt = _re.search(r"<code>(\d{6})</code>", last_text(s, 7))
    check(mt is not None and "5 daqiqa" in last_text(s, 7), "/kod: 6 xonali kod yuborildi")
    check(B.db.code_use(mt.group(1))["id"] == 7 and B.db.code_use(mt.group(1)) is None, "kod bir marta ishlaydi")
    U4 = User(id=10, is_bot=False, first_name="Sardor"); p4 = Chat(id=10, type="private")
    await f(upd(text="/start login", frm=U4, chat=p4))
    check("Raqamni ulashish" in str(s.calls[-1]), "ro'yxatdan o'tmagan: avval raqam so'raladi")
    await f(upd(contact=Contact(phone_number="+998977770022", first_name="Sardor", user_id=10), frm=U4, chat=p4))
    mt = next((m for m in (_re.search(r"<code>(\d{6})</code>", getattr(c, "text", "") or "") for c in reversed(s.calls[-5:])) if m), None)
    check(mt is not None and B.db.code_use(mt.group(1))["phone"].endswith("0022"), "raqam ulashilgach kod keldi va ishlaydi")
    await f(upd(text="🔑 Kirish kodi", frm=U4, chat=p4))
    check("<code>" in last_text(s, 10), "«Kirish kodi» tugmasi")

    # deep-link: toifa oldindan tanlangan
    await f(upd(text="/start cat_daraxt", frm=U3, chat=p3))
    check("199-moddasi" in last_text(s, 9), "rozilik bermagan foydalanuvchi: avval ogohlantirish")
    await f(cb("wn:new:daraxt", frm=U3, chat=p3))
    check("Xavf tekshiruvi" in last_text(s, 9), "roziligdan keyin murojaat davom etdi (toifa saqlangan)")
    await f(cb("d:0", frm=U3, chat=p3))
    check("Daraxt sinishi" in last_text(s, 9) and "Joylashuv" in last_text(s, 9), "cat_ havola: toifa so'ralmasdan joylashuvga o'tdi")
    await f(upd(text="❌ Bekor qilish", frm=U3, chat=p3))
    # atrofimdagi murojaatlar va «men ham ko'rdim»
    await f(upd(text="🗺 Atrofimdagi murojaatlar", frm=U3, chat=p3))
    await f(upd(location=Location(latitude=41.3105, longitude=69.2102), frm=U3, chat=p3))
    near = next((c for c in reversed(s.calls) if getattr(c, "chat_id", None) == 9 and "3 km radiusda</b>" in (getattr(c, "text", "") or "")), None)
    check(near is not None and "+998" not in near.text and "Nodira" not in near.text, "atrofdagi ro'yxat shaxsiy ma'lumotsiz")
    jid = int(near.reply_markup.inline_keyboard[0][0].callback_data[3:])
    await f(cb(f"jn:{jid}", frm=U3, chat=p3))
    check(9 in B.db.joiners(jid), "«Men ham ko'rdim» — qo'shildi")
    await f(upd(text=f"/start join_{jid}", frm=U3, chat=p3))
    check(any(isinstance(c, SendPhoto) and c.chat_id == 9 for c in s.calls[-3:]), "join_ havola: kartochka ko'rsatildi")

    # boshqalar
    await f(upd(text="📋 Murojaatlarim"))
    check("FF-24501" in last_text(s, 7), "murojaatlarim ro'yxati")
    await f(cb("r:1"))
    check(isinstance(s.calls[-2], SendPhoto) or any(isinstance(c, SendPhoto) for c in s.calls[-3:]), "kartochka yuborildi")
    await f(upd(text="🌿 Yashil ball"))
    check("Yashil ball" in last_text(s, 7), "ball sahifasi")
    await f(upd(text="/stat", frm=OP, chat=GCHAT))
    check("Statistika" in last_text(s, -100500), "statistika")
    await f(upd(text="/export", frm=OP, chat=GCHAT))
    check(isinstance(s.calls[-1], SendDocument), "CSV eksport")
    await f(upd(text="📖 Nizom"))
    check("qoidalar" in last_text(s, 7).lower(), "nizom")
    await f(upd(text="🆘 Favqulodda"))
    check("112" in last_text(s, 7), "sos")

    # ---- tashkilot vakillari, avtomatik saralash, bo'limlar ----
    REP = User(id=901, is_bot=False, first_name="Bobur", username="bobur_elektr")
    await f(upd(text="/tashkilot", frm=REP, chat=GCHAT))
    check("Qaysi tashkilot" in last_text(s, -100500), "/tashkilot: tashkilot tanlash")
    await f(cb("tk:elektr", frm=REP, chat=GCHAT))
    check(B.db.rep(901)["org"] == "elektr", "vakil ro'yxatdan o'tdi (Elektr tarmoqlari)")
    check(any("qaysi hudud" in (getattr(c, "text", "") or "") for c in s.calls[-4:]), "vakildan hudud so'raldi")
    await f(cb("tr:elektr:0", frm=REP, chat=GCHAT))
    await f(cb("td:elektr:0:all", frm=REP, chat=GCHAT))
    check(B.db.rep(901)["region_id"] == "UZ-TK", "vakil hududi: Toshkent shahri")
    REP2 = User(id=902, is_bot=False, first_name="Anvar")
    await f(upd(text="/tashkilot", frm=REP2, chat=GCHAT))
    await f(cb("tk:elektr", frm=REP2, chat=GCHAT))
    await f(cb("tr:elektr:9", frm=REP2, chat=GCHAT))
    await f(cb("td:elektr:9:all", frm=REP2, chat=GCHAT))
    check(B.db.rep(902)["region_id"] == "UZ-SA", "ikkinchi vakil: Samarqand viloyati")
    s.forum = True
    B._forum_checked = float("-inf")
    n0 = len(s.calls)
    await f(upd(text="/murojaat", frm=U3, chat=p3))
    await f(cb("d:0", frm=U3, chat=p3))
    await f(cb("c:daraxt", frm=U3, chat=p3))
    await f(upd(location=Location(latitude=41.2801, longitude=69.2001), frm=U3, chat=p3))
    await f(upd(photo=photo("dz1"), frm=U3, chat=p3))
    await f(upd(photo=photo("dz2"), frm=U3, chat=p3))
    await f(cb("v:skip", frm=U3, chat=p3))
    await f(upd(text="Daraxt yiqilib tok simi uzildi, simlar yerda, uchqun chiqyapti, bolalar o'tadi", frm=U3, chat=p3))
    await f(cb("s:ok", frm=U3, chat=p3))
    rz = B.db.c.execute("SELECT * FROM reports ORDER BY id DESC LIMIT 1").fetchone()
    check(rz["cat"] == "daraxt" and B.org_of(rz) == "elektr", "avtomatik saralash: tavsif bo'yicha Elektr tarmoqlariga")
    new = s.calls[n0:]
    check(any(isinstance(c, CreateForumTopic) and "Elektr" in c.name for c in new), "guruhda tashkilot bo'limi (mavzu) ochildi")
    gc = next(c for c in new if isinstance(c, SendPhoto) and c.chat_id == -100500 and "FF-" in (c.caption or ""))
    check(any(isinstance(c, SendPhoto) and c.chat_id == -100500 and "Bu bo'limga faqat" in (c.caption or "") for c in new),
          "yangi bo'limga rasm va toifalar ro'yxati qo'yildi")
    check(gc.message_thread_id == rz["thread"] and rz["thread"], "kartochka o'z bo'limiga tushdi")
    check("tg://user?id=901" in gc.caption and "sizga tegishli" in gc.caption and "902" not in gc.caption,
          "faqat shu hudud vakili belgilandi (Samarqand vakili emas)")
    check("#Elektr_tarmoqlari" in gc.caption, "tashkilot heshtegi")
    check("SHOSHILINCH" in gc.caption, "xavf belgilari → shoshilinch")
    pv = next((c for c in new if isinstance(c, SendPhoto) and c.chat_id == 901), None)
    check(pv is not None and "sizga tegishli" in pv.caption, "vakilga shaxsiy xabar ketdi")
    pmid = B.db.c.execute("SELECT msg FROM msgmap WHERE chat=901 AND rid=?", (rz["id"],)).fetchone()[0]
    RCH = Chat(id=901, type="private")
    await f(upd(text="qabul", frm=REP, chat=RCH, reply_to_message=reply_to(pmid, RCH)))
    check(B.db.get(rz["id"])["status"] == "qabul", "vakil shaxsiy chatda Reply bilan qabul qildi")
    await f(cb(f"o:mv:{rz['id']}", frm=OP, chat=GCHAT))
    await f(cb(f"o:to:{rz['id']}:obod", frm=OP, chat=GCHAT))
    check(B.db.get(rz["id"])["org"] == "obod" and any(isinstance(c, EditMessageCaption) and "o'tkazildi" in (c.caption or "")
                                                     for c in s.calls[-12:]), "boshqa tashkilotga o'tkazildi")
    await f(upd(photo=photo("dz-after"), frm=REP, chat=RCH, reply_to_message=reply_to(pmid, RCH)))
    check(B.db.get(rz["id"])["status"] == "tasdiq", "vakil surat Reply → bajarildi")
    # admin taklif havolasi
    ADM = User(id=900, is_bot=False, first_name="Rustam")
    await f(upd(text="/vakil", frm=ADM, chat=GCHAT))
    await f(cb("vk:hayvon", frm=ADM, chat=GCHAT))
    mt = _re.search(r"start=vakil_(\w+)", last_text(s, 900))
    check(mt is not None, "admin: vakil taklif havolasi shaxsiy chatga")
    await f(cb("vk:all", frm=ADM, chat=GCHAT))
    check(last_text(s, 900).count("start=vakil_") == 17, "barcha 17 tashkilot uchun havolalar")
    await f(upd(text="/hudud", frm=OP, chat=GCHAT))
    check("Toshkent shahri" in last_text(s, -100500) and "#Yunusobod" in last_text(s, -100500), "/hudud statistikasi")
    NEWR = User(id=950, is_bot=False, first_name="Kamola"); nch = Chat(id=950, type="private")
    await f(upd(text=f"/start vakil_{mt.group(1)}", frm=NEWR, chat=nch))
    check(B.db.rep(950)["org"] == "hayvon" and any(isinstance(c, CreateChatInviteLink) for c in s.calls[-8:]),
          "taklif havolasi: vakil bo'ldi + guruhga qo'shilish havolasi")
    await f(upd(text=f"/start vakil_{mt.group(1)}", frm=U3, chat=p3))
    check(B.db.rep(9) is None and "eskirgan" in last_text(s, 9), "taklif havolasi bir martalik")
    # guruh sozlamasi
    B.SETUP_PACE = 0
    await f(upd(text="/sozla", frm=ADM, chat=GCHAT))
    for _ in range(50):
        await asyncio.sleep(0.02)
        if "tayyor" in last_text(s, -100500):
            break
    check(any(isinstance(c, SetChatPhoto) for c in s.calls[-160:]) and any(isinstance(c, PinChatMessage) for c in s.calls[-160:]),
          "/sozla: guruh surati va qadalgan qo'llanma")
    check("bo'limlari: 17/17" in last_text(s, -100500), "/sozla: 17 ta tashkilot bo'limi, har birida rasm")
    await B.set_avatar(bot)
    check(any(isinstance(c, SetMyProfilePhoto) for c in s.calls[-3:]), "bot avatari o'rnatiladi")
    await f(upd(text="/start"))
    st = next(c for c in reversed(s.calls) if isinstance(c, SendPhoto) and c.chat_id == 7)
    check(isinstance(st.photo, str), "rasm keshi: qayta yuklamasdan file_id bilan (tez)")

    # kartochkalarni saqlab qo'yish (ko'rish uchun)
    import card
    out = os.path.join(TMP, "cards")
    os.makedirs(out, exist_ok=True)
    for st in ("yangi", "tasdiq", "hal"):
        d = B.card_data(B.db.get(1))
        d["status"] = st
        open(os.path.join(out, f"{st}.jpg"), "wb").write(card.render(d, JPG, JPG if st != "yangi" else None, 35))
    print(f"\n{ok} ta tekshiruv o'tdi · kartochkalar: {out}")
    await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
