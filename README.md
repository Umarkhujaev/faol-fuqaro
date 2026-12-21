# Faol Fuqaro

**Fuqarolik nazorati platformasi.** Ko‘chadagi muammodan — fuqaro tasdiqlagan natijagacha.

Fuqaro maishiy muammoni (oqova suv, quvur yorilishi, singan daraxt, uzilgan sim, chuqur yo‘l…) surat va joylashuv bilan yuboradi. Tizim hududni o‘zi aniqlaydi, murojaatni mas’ul tashkilotga muddat bilan yo‘naltiradi. Murojaat tashkilot «bajarildi» deganda emas, **fuqaro natijani ko‘rib tasdiqlaganda** yopiladi.

| Mahsulot | Manzil |
|---|---|
| 🌐 Veb-portal | https://umarkhujaev.github.io/faol-fuqaro/ |
| 📱 Mobil ilova (PWA — telefonga o‘rnatiladi) | https://umarkhujaev.github.io/faol-fuqaro/ilova.html |
| 🤖 Telegram bot | https://t.me/faolfuqaro_bot |
| 💻 Dastur kodi | https://github.com/Umarkhujaev/faol-fuqaro |

Zaxira manzil: https://markazcrm.uz/faolfuqaro/

**Ilovani o‘rnatish:** telefonda ilova manzilini oching → Android/Chrome’da «📲 Ilovani telefonga o‘rnatish» tugmasi yoki menyudagi «Bosh ekranga qo‘shish»; iPhone/Safari’da «Ulashish» → «Bosh ekranga qo‘shish».

> Veb-portal va ilovadagi raqamlar — namunaviy ma’lumotlar. Haqiqiy murojaatlar Telegram bot orqali qabul qilinadi.

---

## Platforma qismlari

| Qism | Kim uchun | Vazifasi |
|---|---|---|
| **Telegram bot** | Fuqaro | Surat + GPS bilan murojaat, holatni kuzatish, natijani tasdiqlash, Yashil ball |
| **Operatorlar markazi** (Telegram guruh) | Tashkilotlar | 17 tashkilot uchun alohida bo‘limlar, javob faqat Reply bilan |
| **Veb-panel / portal** | Hamma | Jonli xarita, hudud va davr filtrlari, shaxssiz fuqarolar lentasi |
| **Nazorat kabinetlari** | Hokimlik, tashkilot, jamoatchilik | Situatsion markaz, tashkilot taxtasi, jamoatchilik nazorati |
| **Mobil ilova** (prototip) | Fuqaro | Murojaat, kuzatuv, ball va imtiyozlar |

## Algoritm

1. **Yuborish** — surat va joylashuv; bot viloyat va tumanni o‘zi aniqlaydi (14 viloyat, 199 tuman, geoBoundaries).
2. **AI saralash** — matn va toifaga qarab mas’ul tashkilot (10 bo‘lim, 43 toifa, 17 tashkilot); xavf so‘zlari bo‘lsa — shoshilinch.
3. **Yo‘naltirish** — kartochka tashkilot bo‘limiga tushadi, hududdagi vakil belgilanadi.
4. **Ijro** — javob faqat Reply bilan: surat = bajarildi, sana = reja, matn = izoh. Reply’siz javobga bot eslatadi.
5. **Muddat va eskalatsiya** — muddat o‘tsa: tashkilot rahbari → tuman hokimligi → xalq qabulxonasi.
6. **Tasdiq** — fuqaro oldin/keyin suratini ko‘rib tasdiqlaydi yoki qayta ochadi.
7. **Bayonnoma** — yopilish bayonnomasi ikki tomonga ham yuboriladi, fuqaroga Yashil ball.

**Adolatli tartib:** yolg‘on axborot faqat joy surati va sabab bilan isbotlanadi, fuqaro javob beradi, qarorni mustaqil nazoratchi qabul qiladi. Tasdiqlansa −100 ball, hisob bloklanmaydi. Fuqaroda 7 kunlik e’tiroz huquqi bor.

## Integratsiyalar

| Tizim | Holati |
|---|---|
| Telegram Bot API (aiogram 3) | ishlaydi |
| OpenStreetMap (xarita) | ishlaydi |
| geoBoundaries (viloyat va tuman chegaralari) | ishlaydi |
| OneID (OAuth 2.0) | ulanishga tayyor |
| MyGov, xalq qabulxonalari | keyingi bosqich |

## Huquqiy asos

- O‘zbekiston Respublikasining «Jismoniy va yuridik shaxslarning murojaatlari to‘g‘risida»gi Qonuni (O‘RQ-445, 11.09.2017)
- «Jamoatchilik nazorati to‘g‘risida»gi Qonun (O‘RQ-474, 12.04.2018)
- «O‘zbekiston — 2030» strategiyasi

## Fayllar tuzilmasi

```
bot.py          Telegram bot (aiogram 3): fuqaro, operatorlar guruhi, vakillar, adolat tartibi
texts.py        Matnlar, 10 bo‘lim / 43 toifa / 17 tashkilot
saralash.py     Matn bo‘yicha avtomatik saralash va xavf belgilari
hudud.py        GPS → viloyat va tuman (hududlar.json)
db.py           SQLite bazasi
card.py         Murojaat kartochkasi rasmi (Pillow)
panel.py        Veb-panel (aiohttp): web/ ni beradi va jonli ma’lumot uzatadi
web/            Veb-portal va mobil ilova prototipi (HTML/CSS/JS)
                (GitHub Pages versiyasi — gh-pages tarmog‘ida, PWA bilan)
assets/, fonts/ Bot va guruh rasmlari, shriftlar
tests/          Avtomatik sinovlar
docs/BOT.md     Bot va guruhni sozlash bo‘yicha to‘liq qo‘llanma
```

## Ishga tushirish

Python 3.10+ kerak.

```bash
cp .env.example .env      # BOT_TOKEN ni @BotFather dan olib yozing
./start.sh                # Windows: start.bat
```

Bot ishga tushgach, veb-panel `http://127.0.0.1:8080` da ochiladi. Operatorlar guruhini ulash, bo‘limlar va vakillar — [docs/BOT.md](docs/BOT.md).

Sinovlar: `python tests/test_flow.py` va `python tests/test_panel.py`.

> `.env` (bot kaliti), baza va loglar repozitoriyga qo‘shilmaydi — `.gitignore` ga qarang.

## Jamoa — TIZIMCHILAR

Huquqni muhofaza qilish akademiyasi (HMQA) magistratura tinglovchilari:

- Ibragimova Gulnoza
- Baxtiyorov Ibrohim
- Abdug‘affarov Akmal

Mentor: Umarxo‘jayev Asadbek


## Serverda doimiy ishlatish (kompyutersiz)

Bot `server.py` orqali **webhook** rejimida ishlaydi: Telegram xabarni serverga o'zi yuboradi, shuning uchun
kompyuter o'chiq bo'lsa ham bot, sayt va ilova jonli ma'lumot bilan ishlaydi.

**cPanel hosting («Setup Python App», Passenger):**
1. Python ilova yarating: ildiz papka `faolfuqaro_app`, manzil `<domen>/faolfuqaro/api`, kirish fayli `passenger_wsgi.py`.
2. Kodni shu papkaga yuklang, `pip install -r requirements.txt`.
3. `.env` faylida `BOT_TOKEN` va `PUBLIC_URL=https://<domen>/faolfuqaro/api` (token faqat serverda turadi).
4. Ilovani qayta ishga tushiring — birinchi so'rovda webhook o'zi o'rnatiladi (`<PUBLIC_URL>/health` ni oching).
5. Cron (har 5 daqiqa) muddat nazorati uchun: `python server.py --tick-url` chiqargan manzilni `curl -s` bilan chaqiring.

**VPS:** `PUBLIC_URL` bilan `python server.py` (nginx → 127.0.0.1:8080), systemd xizmati sifatida.

Xavfsizlik: ommaviy `api/state` izohsiz va ~100 m aniqlikda; holatni o'zgartirish faqat vakil/administrator
tokeni bilan (botdan `/kod` olib saytga kirganda beriladi); webhook maxfiy kalit bilan tekshiriladi.
Sinovlar: `python tests/test_flow.py`, `tests/test_panel.py`, `tests/test_server.py`.
