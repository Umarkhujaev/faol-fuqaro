# Faol Fuqaro — Telegram bot (@faolfuqaro_bot)

Fuqaro maishiy muammoni surat va joylashuv bilan yuboradi, tashkilot operatorlari guruhda qabul qilib bajaradi,
fuqaro natijani tasdiqlaydi va Yashil ball oladi.

## 1. Kompyuterda ishga tushirish (Windows)

1. Python 3.10+ o'rnating: https://www.python.org/downloads/ — o'rnatishda **"Add python.exe to PATH"** belgisini qo'ying.
2. Shu papkani istalgan joyga chiqaring (masalan, `Hujjatlar\faol-bot`).
3. **`start.bat`** ni ikki marta bosing. Birinchi marta kutubxonalar o'rnatiladi (1–2 daqiqa).
4. Oynada `Bot ishga tushdi: @faolfuqaro_bot` chiqsa — Telegram'da botga `/start` yozing.

Oyna ochiq turganda bot ishlaydi. Kompyuter o'chsa yoki oyna yopilsa, bot to'xtaydi —
doimiy ishlashi uchun serverga joylang (4-bo'lim).

Mac/Linux: `./start.sh`.

## 2. Tashkilot operatorlari guruhini ulash

1. Telegram'da guruh oching (masalan, "Faol Fuqaro — operatorlar"), botni guruhga qo'shing va **admin** qiling.
2. Guruhda `/guruh` yozing — bot guruh ID sini beradi (masalan `-1001234567890`).
3. Botga shaxsiy chatda `/menid` yozing — o'zingizning ID ingiz.
4. `sozlamalar.txt` faylini Bloknot bilan oching va yozing (bot kaliti esa faqat `.env` da turadi):
   ```
   OPERATOR_CHAT_ID=-1001234567890
   ADMIN_IDS=123456789
   ```
5. `start.bat` oynasini yopib, qayta ishga tushiring.

Endi har bir yangi murojaat guruhga suratlari bilan keladi va tugmalar chiqadi:
**Qabul qilish → Brigada yuborildi / Rejaga kiritish → Bajarildi (keyingi holat surati bilan)**.
"Yolg'on axborot · −100 ball" tugmasi faqat `ADMIN_IDS` dagilarga ishlaydi: fuqaro hisobidan 100 ball ayiriladi, hisob **bloklanmaydi**.

Guruh ulanmagan bo'lsa, murojaatlar `ADMIN_IDS` dagi odamlarga shaxsiy chatda keladi.
Guruh keyinchalik supergroupga aylansa (Telegram ID ni o'zgartiradi), bot yangi ID ni `sozlamalar.txt` ga o'zi yozadi.

## Operatorlar guruhi: bo'limlar, vakillar, Reply bilan javob

**Bir martalik sozlash** (guruh egasi):
1. Guruh sozlamalarida **Topics (Mavzular)** ni yoqing.
2. Botni guruhga **admin** qiling: guruh ma'lumotlarini o'zgartirish, xabarlarni qadash, mavzularni boshqarish, a'zolarni taklif qilish.
3. Guruhda `/sozla` yozing — bot guruh suratini qo'yadi, har mas'ul tashkilotga alohida bo'lim (mavzu) ochadi va qo'llanmani qadab qo'yadi.

**Tashkilot vakillari:**
- Guruh a'zosi `/tashkilot` yozib, o'z tashkilotini tanlaydi.
- Yoki admin `/vakil` → tashkilot → bir martalik havola oladi va xodimga yuboradi; xodim havolani ochsa, vakil bo'ladi va guruhga qo'shilish havolasini oladi.
- `/vakillar` — kim qaysi tashkilotga mas'ul.

**Murojaat tushganda:** bot toifa va tavsifni tahlil qilib mas'ul tashkilotni aniqlaydi (tavsif boshqa xizmatni ko'rsatsa — o'sha yerga yo'naltiradi), kartochkani o'sha tashkilot bo'limiga joylaydi, vakillarni belgilaydi («murojaat sizga tegishli») va ularga shaxsiy xabar yuboradi. Xavf belgilari (bola, uchqun, gaz...) bo'lsa — SHOSHILINCH.

**Javob faqat Reply bilan** (guruhda kartochkaga yoki vakilning shaxsiy xabariga):
- surat → «Bajarildi», fuqaro tasdiqlaydi
- matn → fuqaroga izoh (yangi murojaat avtomatik qabul qilinadi)
- `15.02.2027 sabab` → rejaga kiritiladi
- `qabul` / `brigada ...` → holat o'zgaradi

Reply'siz yuborilgan surat murojaatga bog'lanmaydi — bot eslatadi. Izohga kod yozilsa (`FF-24501`), shu murojaatga bog'lanadi.
Fuqaro ham bot xabariga Reply qilib yozsa, xabari tashkilotga o'sha kartochkaga javob sifatida boradi (ismi va raqami ko'rsatilmaydi).

## Muammo turlari va hududlar

- **43 turdagi muammo, 10 bo'lim, 17 mas'ul tashkilot** (`texts.py` — bot, panel va sayt uchun yagona manba). Botda avval bo'lim, keyin tur tanlanadi.
- **Hudud avtomatik:** joylashuvdan viloyat va tuman aniqlanadi (`hudud.py`, `hududlar.json` — geoBoundaries ADM2). Toshkent shahri ichida manba chegaralari siljigani uchun 12 tuman markaziga eng yaqinlik bo'yicha (Yangihayot ham). O'zbekistondan tashqaridagi nuqta qabul qilinmaydi.
- Kartochkada: tuman, viloyat va heshteglar (`#Chilonzor #Toshkent #Suv_va_oqova`) — guruhda bosib, shu hudud murojaatlarini ko'rish mumkin. `/hudud` — hududlar kesimida statistika.
- Vakil `/tashkilot` → tashkilot → hudud (respublika / viloyat / tuman). Faqat o'z hududidagi murojaatlarda belgilanadi.

## Yolg'on axborot, e'tiroz va bayonnoma

1. Tashkilot kartochkaga **Reply** qilib joy suratini yuboradi, izohiga `Yolg'on: sabab` yozadi (kamida 15 belgi). Suratsiz yoki asossiz da'vo qabul qilinmaydi.
2. Fuqaro isbotni ko'radi va o'z izohini Reply bilan yuboradi; muddat to'xtatiladi.
3. Qarorni **mustaqil nazoratchi** (`ADMIN_IDS`) qabul qiladi: unga fuqaro suratlari, GPS, vaqt, fuqaro tarixi va tashkilot isboti keladi.
4. Tasdiqlansa −100 ball, hisob bloklanmaydi; asossiz bo'lsa murojaat davom etadi (tekshiruv vaqti muddatga qo'shiladi).
5. Fuqaro **7 kun ichida e'tiroz** bildiradi. Qanoatlantirilsa ball qaytadi va murojaat qayta ochiladi; rad etilsa qaror yakuniy.
6. Har yopilish va qaror — **ikki tomonga bayonnoma** (fuqaroga va guruhdagi kartochkaga): natija, hudud, muddat bajarildimi, isbot, ball.

## Komissiya uchun ko'rsatish tartibi

1. Kompyuter yoniq, internetga ulangan va uyqu rejimiga o'tmaydigan bo'lsin; "Faol Fuqaro bot" qora oynasi ochiq tursin.
2. Komissiya a'zolari Telegram'da **@faolfuqaro_bot** ni ochib `/start` bosadi → telefon raqamini ulashadi → "Murojaat yuborish": toifa, joylashuv, 2 ta surat, video (ixtiyoriy), izoh.
3. Murojaat darhol "Faol Fuqaro — operatorlar" guruhiga va http://localhost:8080/ paneliga keladi.
4. Operator guruhda yoki panelda: Qabul qilish → Brigada yuborildi → Bajarildi (keyingi holat surati bilan).
5. Fuqaro botda natijani ko'radi, "Tasdiqlayman" bosadi va Yashil ball oladi; "🔑 Kirish kodi" bilan ilova/kabinetga kiradi.

Kompyuter o'chsa yoki uxlasa bot to'xtaydi — 24/7 ishlashi uchun loyihani serverga (VPS) ko'chirish kerak, kod o'zgarmaydi.

## 3. Boshqaruv paneli (jonli dashboard)

Bot ishga tushganda shu kompyuterda veb-panel ham ochiladi: **http://localhost:8080/**
(guruhda `/panel` buyrug'i manzilni yuboradi).

- Panel botga kelgan **haqiqiy murojaatlarni** real vaqtda ko'rsatadi (har 4 soniyada yangilanadi,
  yangi murojaat kelsa bildirishnoma chiqadi): Situatsion markaz, Tashkilot taxtasi, Jamoatchilik nazorati.
- Fuqaroning suratlari, videosi, joylashuvi xaritada; tashkilot yuklagan "keyin" surati.
- Paneldan ham ishlash mumkin: **Qabul qilish → Brigadani yuborish / Rejaga kiritish → Bajarildi (surat yuklash)**.
  Har bir amal Telegram'dagi kabi fuqaroga xabar bo'lib boradi.
- Fasl mavzulari (qish/bahor/yoz/kuz) va animatsiyalarni yuqoridagi ❄️/🌸/☀️/🍂 tugmasidan boshqarasiz.
- Panel sukut bo'yicha faqat shu kompyuterdan ochiladi (`PANEL_HOST=127.0.0.1`). Tarmoqqa ochish uchun
  `PANEL_HOST=0.0.0.0` qiling — lekin panelda parol yo'q, shuning uchun faqat ishonchli ichki tarmoqda.

## 3.1. Kirish: Telegram (fuqaro) va OneID (xodim)

- **Fuqaro** ilova yoki saytda «Telegram orqali kirish» → botni ochadi (`?start=login`) → «📱 Raqamni ulashish» →
  bot **6 xonali kod** yuboradi → fuqaro kodni ilova/saytga kiritadi → `POST api/login/code` tekshiradi → kabinet ochiladi.
  Kod 5 daqiqa amal qiladi, bir marta ishlatiladi; IP bo'yicha 5 daqiqada 8 urinish. Ro'yxatdan o'tgan fuqaro yangi kodni
  `/kod` yoki «🔑 Kirish kodi» tugmasi bilan oladi.
- **Xodim** «OneID orqali kirish» ni bosadi → `/auth/oneid` → id.egov.uz. OneID ulash uchun platforma Raqamli
  texnologiyalar vazirligida ro'yxatdan o'tib `client_id`/`client_secret` oladi va `.env` ga yozadi
  (`ONEID_CLIENT_ID`, `ONEID_CLIENT_SECRET`, `ONEID_REDIRECT`, `ONEID_SCOPE`, `ONEID_ROLES`).
  So'rov parametrlari (`one_code`, `one_authorization_code`, `one_access_token_identify`) shartnoma bilan beriladigan
  hujjat bo'yicha tekshiriladi. Pasport ma'lumotlari saqlanmaydi; ruxsat JShShIR ning sha256 xeshi orqali beriladi.

## 3.2. Saytdan botga havolalar

| Havola | Nima qiladi |
|---|---|
| `t.me/faolfuqaro_bot?start=murojaat` | Yangi murojaat |
| `t.me/faolfuqaro_bot?start=cat_oqova` | Toifa oldindan tanlangan murojaat (`oqova, suv, daraxt, elektr, it, yol, toshqin, bino, chiroq`) |
| `t.me/faolfuqaro_bot?start=join_ID` | «Men ham ko'rdim» — mavjud murojaatga qo'shilish |
| `t.me/faolfuqaro_bot?start=login` | Sayt/ilovaga kirish: raqam tasdig'i va 6 xonali kod |

## 4. Bot nima qiladi (nizom bo'yicha)

- **Ro'yxat:** telefon raqami tugma orqali tasdiqlanadi; bitta raqam — bitta hisob.
- **Xavf tekshiruvi:** "Ha, xavf bor" → ariza ochilmaydi, 101/103/104/112 raqamlari.
- **9 toifa** va har birining mas'uli, muddati, bali. Yong'in → 101, YHQ → dyhxx.ejarima.uz.
- **Joylashuv** faqat tugma orqali (uzatilgan joylashuv qabul qilinmaydi). 50 m ichida shu toifadagi
  ochiq murojaat bo'lsa — "Qo'shilish" taklif qilinadi.
- **Surat talablari:** 2 ta surat, kamida 800 px, qorong'i va xira surat rad etiladi, bir surat ikki marta
  ishlatilmaydi, uzatilgan surat qabul qilinmaydi. Video ixtiyoriy, 10–60 s (+5 ball).
- **Tavsif** kamida 15 belgi → oldindan ko'rish kartochkasi → yuborish.
- **Tasdiqlash:** operator "Bajarildi" + surat → fuqaroga oldin/keyin kartochkasi va "Hal bo'ldi / Hal bo'lmadi".
  72 soat javob bo'lmasa avtomatik tasdiqlanadi. Rad etilsa, murojaat qayta ochiladi.
- **Eskalatsiya:** har 5 daqiqada tekshiriladi; muddat o'tsa 1-bosqich (rahbar), 1× o'tsa 2-bosqich (hokimlik),
  2× o'tsa 3-bosqich (xalq qabulxonasi) — operatorlarga va fuqaroga xabar.
- **Yashil ball:** toifa bali + video bonusi, qo'shilganlarga +5, oyiga ko'pi bilan 300.
- **Atrofimdagi murojaatlar** (`/atrof`): joylashuv yuboriladi → 3 km radiusdagi ochiq murojaatlar; ism, raqam,
  aniq manzil va izoh ko'rsatilmaydi. «👁 Men ham ko'rdim» — qo'shilish (hal bo'lganda +5).
- **Atayin yolg'on axborot:** administrator belgilaydi → −100 ball, hisob bloklanmaydi, fuqaroga sababi yuboriladi.
- **Baho:** fuqaro "Hal bo'ldi" degach, tashkilot ishini 1–5 yulduz bilan baholaydi (panelda "Qoniqish").
- **Operator buyruqlari:** `/stat`, `/panel`, `/export` (CSV), `/guruh`, `/menid`. Bot buyruqlar menyusini o'zi o'rnatadi (shaxsiy chat va guruh uchun alohida).

Ma'lumotlar `faolfuqaro.db` (SQLite) faylida saqlanadi — uni o'chirmang.

## 5. Serverga joylash (doimiy ishlashi uchun)

Har qanday Linux VPS (masalan, mahalliy hosting yoki Hetzner/DigitalOcean):
```
sudo apt install -y python3-venv
cd faol-bot && ./start.sh
```
Fonda ishlashi uchun `tmux` yoki systemd xizmati ishlating. O'zbekiston fuqarolarining shaxsiy ma'lumotlari
mamlakat hududidagi serverlarda saqlanishi kerakligini hisobga oling.

## 6. Xavfsizlik

- `.env` faylida bot **tokeni** bor — uni hech kimga bermang, GitHub'ga yuklamang.
- Token oshkor bo'lsa: @BotFather → `/revoke` → yangi tokenni `.env` ga yozing.

## 7. Sinov

```
pip install -r requirements.txt
python tests/test_flow.py
python tests/test_panel.py
```
Telegram serverisiz 111 + 21 ta tekshiruv: to'liq fuqaro oqimi, dublikat, operator amallari, rad etish, ball,
reja, eskalatsiya, avtomatik tasdiq, oylik limit, yolg'on axborot (−100, blok yo'q), Telegram orqali kirish,
toifali havola, atrofdagi murojaatlar va «Men ham ko'rdim».

## Rasmlar

`assets/` — botdagi rasmlar (welcome, sos, toifalar, talablar, ball), `avatar.png` (bot rasmi) va
`descpic.png` (BotFather → Edit Description Picture uchun, 640×360), `logo.png`.
`web/` — veb-panel fayllari; `web/img/` — muammo suratlari (Google Flow AI bilan yaratilgan namunalar) va xarita (© OpenStreetMap).
Bot rasmini o'rnatish: @BotFather → `/setuserpic` → @faolfuqaro_bot → `assets/avatar.png` ni yuboring.
