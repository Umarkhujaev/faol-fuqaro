"""Faol Fuqaro bot — toifalar, holatlar va matnlar (nizomga mos)."""

# Muammo bo'limlari (Telegram botda avval bo'lim, keyin toifa tanlanadi)
SECS = {
    "suv":       dict(n="Suv va kanalizatsiya",   e="💧"),
    "issiq":     dict(n="Issiqlik va gaz",        e="🔥"),
    "elektr":    dict(n="Elektr va yoritish",     e="⚡"),
    "yol":       dict(n="Yo'l va harakat",        e="🛣"),
    "transport": dict(n="Jamoat transporti",      e="🚌"),
    "obod":      dict(n="Obodonlashtirish",       e="🌳"),
    "tozalik":   dict(n="Chiqindi va tozalik",    e="🗑"),
    "uy":        dict(n="Uy-joy va qurilish",     e="🏢"),
    "hayvon":    dict(n="Hayvonlar",              e="🐕"),
    "eko":       dict(n="Ekologiya va sanitariya", e="🌫"),
}

# Mas'ul tashkilotlar: guruhda har biriga alohida bo'lim (mavzu). col — Telegram mavzu belgisi rangi.
ORGS = {
    "suvoqova":  dict(n="Suv ta'minoti va oqova korxonasi",   s="Suv va oqova",       e="💧", col=0x6FB9F0, ic="droplet"),
    "issiqlik":  dict(n="Issiqlik ta'minoti korxonasi",       s="Issiqlik ta'minoti", e="♨️", col=0xFB6F5F, ic="temperature-minus"),
    "gaz":       dict(n="Hududiy gaz ta'minoti",              s="Gaz ta'minoti",      e="🔵", col=0xFFD67E, ic="gas-station"),
    "elektr":    dict(n="Hududiy elektr tarmoqlari",          s="Elektr tarmoqlari",  e="⚡", col=0xFFD67E, ic="bolt"),
    "yoritish":  dict(n="Ko'cha yoritish xizmati",            s="Ko'cha yoritish",    e="💡", col=0xFFD67E, ic="bulb"),
    "yol":       dict(n="Yo'l xo'jaligi bo'limi",             s="Yo'l xo'jaligi",     e="🛣", col=0xCB86DB, ic="road"),
    "yhx":       dict(n="Yo'l harakati xavfsizligi xizmati",  s="Svetofor va belgilar", e="🚦", col=0xFB6F5F, ic="traffic-lights"),
    "transport": dict(n="Jamoat transporti boshqarmasi",      s="Jamoat transporti",  e="🚌", col=0x6FB9F0, ic="bus"),
    "obod":      dict(n="Obodonlashtirish boshqarmasi",       s="Obodonlashtirish",   e="🌳", col=0x8EEE98, ic="tree"),
    "chiqindi":  dict(n="Sanitar tozalash korxonasi",         s="Chiqindi va tozalik", e="🗑", col=0x8EEE98, ic="trash"),
    "uyjoy":     dict(n="Uy-joy inspeksiyasi",                s="Uy-joy inspeksiyasi", e="🏚", col=0xFB6F5F, ic="building"),
    "boshqaruv": dict(n="Boshqaruv kompaniyasi (ko'p qavatli uylar)", s="Boshqaruv kompaniyasi", e="🏢", col=0xCB86DB, ic="elevator"),
    "qurilish":  dict(n="Qurilish inspeksiyasi",              s="Qurilish nazorati",  e="🏗", col=0xFFD67E, ic="crane"),
    "hayvon":    dict(n="Qarovsiz hayvonlarni tutish xizmati", s="Hayvonlar xizmati", e="🐕", col=0xFF93B2, ic="paw"),
    "ekologiya": dict(n="Ekologiya inspeksiyasi",             s="Ekologiya",          e="🌿", col=0x8EEE98, ic="wind"),
    "sanepid":   dict(n="Sanitariya-epidemiologiya xizmati",  s="Sanitariya",         e="🧪", col=0xFF93B2, ic="bug"),
    "iib":       dict(n="Profilaktika inspektori (IIB)",      s="Jamoat tartibi",     e="👮", col=0x6FB9F0, ic="volume"),
}


def _c(sec, org, n, h, b, ic, col, e, urgent=False, im=None):
    d = dict(sec=sec, org=org, o=ORGS[org]["n"], n=n, h=h, b=b, ic=ic, col=col, e=e)
    if urgent:
        d["urgent"] = True
    if im:
        d["im"] = im
    return d


# Toifalar: bo'lim, mas'ul tashkilot, muddat (soat), Yashil ball, belgi. Birinchi to'qqizta — asl toifalar.
CATS = {
    "oqova":     _c("suv", "suvoqova", "Oqova suv toshishi", 24, 30, "droplet-half-2", (139, 92, 246), "🟣"),
    "suv":       _c("suv", "suvoqova", "Vodoprovod: suv chiqishi", 24, 30, "droplet", (14, 165, 233), "💧"),
    "daraxt":    _c("obod", "obod", "Daraxt sinishi", 12, 25, "tree", (22, 163, 74), "🌳"),
    "elektr":    _c("elektr", "elektr", "Elektr simi uzilishi", 2, 30, "bolt", (245, 158, 11), "⚡", True),
    "it":        _c("hayvon", "hayvon", "Daydi itlar", 72, 15, "paw", (161, 98, 7), "🐕"),
    "yol":       _c("yol", "yol", "Yo'ldagi chuqurlar", 240, 20, "road", (71, 85, 105), "🕳"),
    "toshqin":   _c("yol", "obod", "Yo'lni suv bosishi", 24, 25, "cloud-rain", (37, 99, 235), "🌊"),
    "bino":      _c("uy", "uyjoy", "Bino qulash xavfi", 24, 30, "building", (220, 38, 38), "🏚", True),
    "chiroq":    _c("elektr", "yoritish", "Ko'cha yoritgichi yonmaydi", 72, 15, "bulb", (202, 138, 4), "💡"),
    # suv va kanalizatsiya
    "suvyoq":    _c("suv", "suvoqova", "Suv yo'q yoki bosim past", 24, 20, "droplet-off", (56, 189, 248), "🚱", im="suv"),
    "lyuk":      _c("suv", "suvoqova", "Ochiq yoki singan lyuk", 6, 30, "circle-dashed", (100, 116, 139), "⚠️", True, im="oqova"),
    "ichimlik":  _c("suv", "sanepid", "Ichimlik suvi sifati yomon", 48, 25, "bottle", (6, 182, 212), "🧪", im="suv"),
    "ariq":      _c("suv", "obod", "Ariq va zovur ifloslangan", 120, 15, "ripple", (37, 99, 235), "〰️", im="toshqin"),
    # issiqlik va gaz
    "issiqlik":  _c("issiq", "issiqlik", "Uyda issiqlik yo'q", 24, 25, "temperature-minus", (239, 68, 68), "🥶", im="bino"),
    "bugquvur":  _c("issiq", "issiqlik", "Issiq suv yoki bug' quvuri yorilgan", 6, 30, "flame", (234, 88, 12), "♨️", True, im="suv"),
    "gazhid":    _c("issiq", "gaz", "Gaz hidi", 2, 30, "gas-station", (234, 179, 8), "💨", True, im="bino"),
    "gazquvur":  _c("issiq", "gaz", "Gaz quvuri shikastlangan", 4, 30, "tool", (202, 138, 4), "🔧", True, im="bino"),
    # elektr va yoritish
    "tok":       _c("elektr", "elektr", "Elektr ta'minoti yo'q", 12, 20, "plug-off", (250, 204, 21), "🔌", im="elektr"),
    "shkaf":     _c("elektr", "elektr", "Ochiq elektr shkafi yoki transformator", 6, 25, "alert-triangle", (245, 158, 11), "🟧", True, im="elektr"),
    "ustun":     _c("elektr", "elektr", "Qiyshaygan yoki singan ustun", 12, 25, "building-broadcast-tower", (217, 119, 6), "🗼", True, im="elektr"),
    # yo'l va harakat
    "trotuar":   _c("yol", "yol", "Trotuar buzilgan", 240, 15, "walk", (148, 163, 184), "🚶", im="yol"),
    "svetofor":  _c("yol", "yhx", "Svetofor ishlamayapti", 4, 25, "traffic-lights", (220, 38, 38), "🚦", True, im="yol"),
    "belgi":     _c("yol", "yhx", "Yo'l belgisi yo'q yoki singan", 72, 15, "sign-right", (234, 88, 12), "🪧", im="yol"),
    "qor":       _c("yol", "obod", "Qor va muz tozalanmagan", 12, 15, "snowflake", (125, 211, 252), "❄️", im="yol"),
    # jamoat transporti
    "bekat":     _c("transport", "transport", "Bekat shikastlangan", 120, 15, "bus-stop", (59, 130, 246), "🚏", im="yol"),
    "avtobus":   _c("transport", "transport", "Jamoat transporti qatnamayapti", 48, 15, "bus", (37, 99, 235), "🚌", im="yol"),
    # obodonlashtirish
    "kesish":    _c("obod", "ekologiya", "Daraxtlar noqonuniy kesilmoqda", 6, 30, "axe", (21, 128, 61), "🪓", im="daraxt"),
    "maydoncha": _c("obod", "obod", "Bolalar maydonchasi shikastlangan", 72, 20, "mood-kid", (236, 72, 153), "🛝", im="daraxt"),
    "park":      _c("obod", "obod", "Skameyka va park jihozlari", 120, 10, "armchair-2", (34, 197, 94), "🪑", im="daraxt"),
    "sugorish":  _c("obod", "obod", "Ko'kalamzorlar qurib qolmoqda", 72, 15, "plant-2", (132, 204, 22), "🌱", im="daraxt"),
    # chiqindi va tozalik
    "chiqindi":  _c("tozalik", "chiqindi", "Chiqindi olib ketilmagan", 24, 15, "trash", (120, 113, 108), "🗑", im="yol"),
    "axlat":     _c("tozalik", "chiqindi", "Noqonuniy chiqindi tashlangan", 48, 20, "trash-x", (87, 83, 78), "🚯", im="yol"),
    "yoqish":    _c("tozalik", "ekologiya", "Chiqindi yoki barg yoqilmoqda", 6, 25, "flame", (249, 115, 22), "🔥", im="daraxt"),
    "olik":      _c("tozalik", "sanepid", "O'lik hayvon", 12, 15, "alert-octagon", (113, 113, 122), "☣️", im="it"),
    "hojatxona": _c("tozalik", "obod", "Jamoat hojatxonasi ishlamayapti", 72, 10, "toilet-paper", (100, 116, 139), "🚻", im="bino"),
    # uy-joy va qurilish
    "tom":       _c("uy", "boshqaruv", "Tom chakka o'tkazmoqda", 72, 20, "home-exclamation", (168, 85, 247), "🏠", im="bino"),
    "lift":      _c("uy", "boshqaruv", "Lift ishlamayapti", 24, 20, "elevator", (99, 102, 241), "🛗", im="bino"),
    "podezd":    _c("uy", "boshqaruv", "Podezd ifloslangan yoki eshik singan", 72, 10, "door", (139, 92, 246), "🚪", im="bino"),
    "qurilish":  _c("uy", "qurilish", "Noqonuniy qurilish", 120, 25, "crane", (234, 179, 8), "🏗", im="bino"),
    # hayvonlar
    "tishlash":  _c("hayvon", "hayvon", "Tajovuzkor hayvon (tishlash xavfi)", 6, 25, "dog", (190, 18, 60), "🦮", True, im="it"),
    # ekologiya va sanitariya
    "havo":      _c("eko", "ekologiya", "Havo ifloslanishi yoki tutun", 24, 20, "wind", (100, 116, 139), "🌫", im="toshqin"),
    "shovqin":   _c("eko", "iib", "Tungi shovqin", 6, 10, "volume", (124, 58, 237), "🔊", im="bino"),
    "hasharot":  _c("eko", "sanepid", "Kemiruvchi va hasharotlar", 72, 15, "bug", (101, 163, 13), "🐀", im="oqova"),
}
CAT_ORG = {k: c["org"] for k, c in CATS.items()}

GUIDE = (
    "📌 <b>Operatorlar uchun qoida</b>\n\n"
    "Bot murojaatni joylashuv bo'yicha <b>viloyat va tumanga</b>, toifa va tavsif bo'yicha <b>mas'ul tashkilotga</b> taqsimlaydi "
    "va vakilni belgilaydi.\n\n"
    "↩️ <b>Javobni faqat murojaat xabariga Reply qilib yozing</b>:\n"
    "• <b>surat</b> → «Bajarildi», fuqaro tasdiqlaydi\n"
    "• <b>matn</b> → fuqaroga izoh\n"
    "• <b>15.02.2027 sabab</b> → rejaga kiritiladi\n"
    "• <b>qabul</b> yoki <b>brigada yo'lda</b> → holat o'zgaradi\n"
    "• <b>surat + «Yolg'on: sabab»</b> → yolg'on axborot da'vosi (nazoratchi hal qiladi)\n\n"
    "📋 Murojaat yopilganda bayonnoma ikki tomonga — fuqaro va tashkilotga yuboriladi.\n"
    "Vakil bo'lish: /tashkilot · hududlar: /hudud"
)

FAIR = (
    "⚖️ <b>Yolg'on axborot va e'tiroz tartibi</b>\n\n"
    "<b>1. Da'vo faqat isbot bilan.</b> Tashkilot kartochkaga Reply qilib joydagi holat suratini yuboradi, izohiga "
    "<code>Yolg'on: sabab</code> yozadi (kamida 15 belgi). Isbotsiz da'vo qabul qilinmaydi.\n"
    "<b>2. Fuqaro xabardor qilinadi.</b> U o'z izohini yuborishi mumkin; muddat to'xtatiladi.\n"
    "<b>3. Qarorni mustaqil nazoratchi qabul qiladi</b> — tashkilot emas. U fuqaro surati, GPS nuqta, vaqt va "
    "tashkilot isbotini solishtiradi.\n"
    "<b>4. Tasdiqlansa:</b> −100 ball, hisob bloklanmaydi. Asossiz bo'lsa — murojaat davom etadi.\n"
    "<b>5. E'tiroz — 7 kun.</b> Fuqaro «⚖️ E'tiroz bildirish» tugmasi bilan yozadi. Qanoatlantirilsa ball qaytariladi "
    "va murojaat qayta ochiladi; rad etilsa qaror yakuniy.\n"
    "<b>6. Har bosqich ikki tomonga bayonnoma bilan</b> yuboriladi va tarixda saqlanadi."
)

STATUS = {
    "yangi":  ("Yangi", "🟠"),
    "qabul":  ("Qabul qilindi", "🔵"),
    "ishda":  ("Bajarilmoqda", "🟣"),
    "rejada": ("Rejaga kiritildi", "🗓"),
    "tasdiq": ("Tasdiq kutilmoqda", "🔷"),
    "hal":    ("Hal qilindi", "🟢"),
    "qayta":  ("Qayta ochildi", "🔴"),
    "rad":    ("Rad etildi", "⛔"),
    "tekshiruv": ("Soxtalik tekshiruvi", "🟡"),
    "etiroz": ("E'tiroz ko'rib chiqilmoqda", "⚖️"),
}
STEP_INDEX = {"yangi": 0, "qabul": 1, "qayta": 1, "ishda": 2, "rejada": 2, "tasdiq": 3, "hal": 4, "rad": 0, "tekshiruv": 1, "etiroz": 1}
APPEAL_DAYS = 7
FAKE_MIN = 15

LEVELS = [(0, "Kurtak"), (250, "Faol fuqaro"), (1500, "Mahalla posboni"), (4000, "Shahar homiysi")]
MONTH_LIMIT = 300
VIDEO_BONUS = 5
JOIN_BONUS = 5
CHECK_BONUS = 10
FAKE_PENALTY = -100
DUP_RADIUS_M = 50
CONFIRM_HOURS = 72
DESC_MIN = 15

REWARDS = [
    ("Ko'chat sovg'a (2 ta daraxt)", 120),
    ("Mobil internet 5 GB", 250),
    ("Jamoat transporti: 10 safar", 300),
    ("Muzey va teatr chiptasi", 400),
    ("Kommunal to'lov uchun chegirma", 500),
]


def fmt_hours(h: int) -> str:
    return f"{h} soat" if h < 48 else f"{h // 24} kun"


def level(ball: int):
    cur = [l for l in LEVELS if ball >= l[0]][-1]
    nxt = next((l for l in LEVELS if l[0] > ball), None)
    return cur, nxt


WELCOME = (
    "<b>Assalomu alaykum! Bu — Faol Fuqaro.</b>\n\n"
    "Ko'chadagi maishiy muammoni surat va joylashuv bilan yuboring: oqova suv, quvur yorilishi, "
    "singan daraxt, uzilgan tok simi, daydi itlar, yo'l chuqurlari, suv bosishi.\n\n"
    "Bot joylashuv bo'yicha <b>viloyat va tumanni</b> o'zi aniqlaydi, murojaatni <b>mas'ul tashkilotga</b> muddat bilan "
    "yuboradi. Tashkilot bajargach, natijani <b>o'zingiz tasdiqlaysiz</b> va Yashil ball olasiz. "
    "Yopilganda ikki tomonga bayonnoma beriladi.\n\n"
    "🗺 «Atrofimdagi murojaatlar» — qo'shnilaringiz nimani ko'rgan; ism va raqamlar ko'rinmaydi.\n\n"
    "⚠️ Hayotga xavf bo'lsa — ariza yozmang: <b>101, 103, 104, 112</b>."
)

SOS = (
    "🆘 <b>Ariza yozmang — darhol qo'ng'iroq qiling</b>\n\n"
    "🔥 Yong'in — <b>101</b>\n"
    "🚑 Tez tibbiy yordam — <b>103</b>\n"
    "🧯 Gaz xizmati — <b>104</b>\n"
    "📞 Yagona xizmat — <b>112</b>\n"
    "👮 Militsiya — <b>102</b>\n\n"
    "• Uzilgan tok simiga 8–10 metrdan yaqin bormang.\n"
    "• Gaz hidi bo'lsa chiroq va olov yoqmang, xonani shamollating.\n"
    "• Qulagan binoga o'zingiz kirmang.\n\n"
    "<i>Favqulodda holatlar uchun Yashil ball berilmaydi.</i>"
)

NIZOM = (
    "📖 <b>Asosiy qoidalar</b>\n\n"
    "1. Bot favqulodda xizmatlar o'rnini bosmaydi: hayotga xavf bo'lsa 101, 103, 104, 112.\n"
    "2. Shaxs telefon raqami orqali tasdiqlanadi; ismingiz ochiq e'lon qilinmaydi.\n"
    "3. <b>Surat talablari:</b> 2 ta surat (umumiy va yaqin), tiniq, tahrirsiz, joyida olingan. "
    "Video ixtiyoriy: 10–60 soniya (+5 ball).\n"
    "4. Joylashuv muammo nuqtasidan yuboriladi. 50 m ichida shu toifadagi ochiq murojaat bo'lsa, "
    "unga qo'shilasiz.\n"
    "5. Tashkilot ish vaqtida 2 soat ichida qabul qiladi va toifa muddatida bartaraf etadi "
    "yoki 90 kungacha rejaga kiritadi.\n"
    "6. Muddat o'tsa: tashkilot rahbari → hokimlik → xalq qabulxonasi.\n"
    "7. Tashkilot «bajarildi» desa, keyingi holat suratini ko'rib <b>72 soat</b> ichida tasdiqlaysiz. "
    "Javob bo'lmasa avtomatik tasdiqlanadi.\n"
    "8. Ball faqat tasdiqdan keyin; oyiga ko'pi bilan 300.\n"
    "9. <b>Atayin yolg'on axborot:</b> tashkilot isbot (joy surati va sabab) bilan da'vo qiladi, qarorni mustaqil "
    "nazoratchi qabul qiladi. Tasdiqlansa −100 ball, hisob bloklanmaydi. <b>7 kun ichida e'tiroz</b> bildirish mumkin; "
    "qanoatlantirilsa ball qaytariladi.\n"
    "10. Murojaat yopilganda fuqaro va tashkilotga yopilish bayonnomasi yuboriladi.\n"
    "11. Yo'l harakati qoidabuzarligi — dyhxx.ejarima.uz (IIV tizimi).\n\n"
    "<i>Nizom loyihasi; ishga tushirishdan oldin yurist va hamkor tashkilotlar bilan kelishiladi.</i>"
)

HELP = (
    "ℹ️ <b>Yordam</b>\n\n"
    "/murojaat — yangi murojaat\n"
    "/murojaatlarim — murojaatlar holati\n"
    "/atrof — atrofimdagi murojaatlar (shaxsiy ma'lumotsiz)\n"
    "/ball — Yashil ball va rag'batlar\n"
    "/sos — favqulodda raqamlar\n"
    "/nizom — qoidalar va talablar\n\n"
    "Tashkilot operatorlari uchun: /menid — Telegram ID, /guruh — guruh ID si, "
    "/stat — statistika, /export — CSV."
)


# ---------------- 2026-12: integratsiya va mas'uliyat ----------------
DUP_AUTO_M = 10      # shu radiusda shu turdagi ochiq murojaat bo'lsa — avtomatik birlashtiriladi (takroriy murojaat)
VIDEO_MIN_S, VIDEO_MAX_S = 3, 60
VOICE_MAX_S = 120

MJTK = ("⚖️ <b>Mas'uliyat haqida ogohlantirish</b>\n\n"
        "Faol Fuqaro orqali yuborilgan har bir murojaat mas'ul tashkilotga rasmiy topshiriq sifatida yuboriladi va "
        "brigadalar joyiga chiqadi.\n\n"
        "🚫 <b>Qasddan yolg'on murojaat yuborish taqiqlanadi.</b>\n"
        "• Platformada: yolg'on deb topilgan murojaat uchun <b>−100 Yashil ball</b> va vaqtincha bloklash.\n"
        "• Qonunda: ichki ishlar organlari, yong'in xizmati, tez tibbiy yordam va boshqa maxsus xizmatlarni "
        "qasddan aldab chaqirish O'zbekiston Respublikasi <b>Ma'muriy javobgarlik to'g'risidagi kodeksining 199-moddasi</b> "
        "bo'yicha bazaviy hisoblash miqdorining <b>1 baravaridan 3 baravarigacha</b> jarimaga sabab bo'ladi.\n\n"
        "✅ Faqat o'zingiz ko'rgan, haqiqiy muammo haqida, joyida olingan surat bilan xabar bering.")

MJTK_SHORT = ("⚖️ Eslatma: qasddan yolg'on murojaat — −100 ball; maxsus xizmatlarni aldab chaqirish — "
              "MJtK 199-modda (BHM ning 1–3 baravari jarima).")

PRE_REPORT = ("📋 <b>Murojaat uchun nima kerak</b>\n\n"
              "📸 <b>2 ta surat</b> — majburiy, joyida hozir olingan: umumiy ko'rinish va yaqin ko'rinish\n"
              "📍 <b>Joylashuv</b> — muammo turgan joydan (GPS)\n"
              "🎥 <b>Video</b> — ixtiyoriy: oddiy video yoki dumaloq video-xabar (3–60 soniya), +5 ball\n"
              "🎙 <b>Izoh</b> — matn yozing yoki ovozli xabar yuboring\n\n"
              "⏱ Hammasi 1–2 daqiqa. Bir joydagi bir xil muammo ikkinchi marta yuborilsa, tizim uni avtomatik birlashtiradi.")
