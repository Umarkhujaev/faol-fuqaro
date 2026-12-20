"""Avtomatik saralash: murojaatni mas'ul tashkilotga yo'naltirish va tavsifni toifa bilan solishtirish.

Hozir qoidalarga asoslangan (kalit so'zlar, lotin va kirill yozuvida). Keyinchalik shu funksiya o'rniga
til modeli ulanishi mumkin — chaqiruv joyi o'zgarmaydi.
"""
import re

from texts import CAT_ORG, CATS, ORGS

_CYR = dict(zip("абвгдеёжзийклмнопрстуфхцчшщъыьэюяўқғҳ",
                ["a", "b", "v", "g", "d", "e", "yo", "j", "z", "i", "y", "k", "l", "m", "n", "o", "p", "r", "s", "t", "u", "f",
                 "x", "ts", "ch", "sh", "sh", "", "i", "", "e", "yu", "ya", "o'", "q", "g'", "h"]))

KEYS = {
    "oqova": ["kanaliz", "oqova", "fekal", "septik", "badbo'y", "kanal to'l", "quduq tosh", "nechistot"],
    "suv": ["vodoprovod", "quvur yoril", "truba", "trub ", "suv oqyapti", "suv chiqyapti", "suv otilib", "suv quvur", "vodokanal"],
    "suvyoq": ["suv yo'q", "suv kelmayapti", "suv kelmaydi", "bosim past", "bosimi past", "suv uzil", "net vody"],
    "lyuk": ["lyuk", "qopqog'i yo'q", "ochiq quduq", "quduq ochiq", "kryshka"],
    "ichimlik": ["ichimlik suv", "suv loyqa", "suv sarg'ish", "suv hidli", "suvning rangi", "zanglagan suv", "mutnaya"],
    "ariq": ["ariq", "zovur", "kanal ifloslan", "ariq to'l", "aryk"],
    "issiqlik": ["isitish", "issiqlik yo'q", "batareya", "radiator", "sovuq uy", "otoplen", "issiq kelmayapti"],
    "bugquvur": ["bug' chiq", "issiq suv quvur", "qaynoq suv", "bug' ", "issiq suv oqyapti", "teplotrass"],
    "gazhid": ["gaz hid", "gaz sizib", "gaz hidi", "zapax gaza", "gaz chiqyapti"],
    "gazquvur": ["gaz quvur", "gaz trubasi", "gazoprovod", "sariq quvur", "gaz truba"],
    "elektr": ["sim uzil", "simi uzil", "simlar yerda", "provod", "yalang'och sim", "tok simi", "sim osilib", "uchqun"],
    "tok": ["tok yo'q", "svet yo'q", "elektr yo'q", "tok o'chdi", "kuchlanish", "svet o'chdi", "net sveta"],
    "shkaf": ["shkaf", "transformator", "podstans", "elektr qutisi", "schyotchik ochiq", "elektr shit"],
    "ustun": ["ustun qiyshay", "ustun sin", "stolb", "ustun yiqil", "beton ustun"],
    "chiroq": ["chiroq", "yoritgich", "fonar", "yonmayapti", "qorong'i ko'cha", "lampa"],
    "yol": ["chuqur", "asfalt", "yama", "dorog", "o'pqon", "yo'l buzil", "yo'l o'yil"],
    "trotuar": ["trotuar", "piyodalar yo'lak", "yo'lak buzil", "plitka", "bordyur"],
    "svetofor": ["svetofor", "svetafor", "chiroqli signal"],
    "belgi": ["yo'l belgisi", "belgi yo'q", "znak", "belgi sin", "ishora"],
    "toshqin": ["suv bos", "bosgan", "ko'lmak", "toshqin", "yomg'ir suvi", "luj", "suv to'pland", "suv yig'il"],
    "qor": ["qor", "muz", "sirpanchiq", "gololed", "qor tozalan"],
    "bekat": ["bekat", "ostanovka", "avtobus bekati", "bekat tomi"],
    "avtobus": ["avtobus kelmayapti", "avtobus yo'q", "marshrut", "transport qatnamay", "metro", "tramvay", "yo'nalish"],
    "daraxt": ["daraxt sin", "daraxt yiqil", "shox sin", "shox tush", "derev", "terak", "chinor", "ag'daril"],
    "kesish": ["kesyapti", "kesilmoqda", "kesib tashla", "arra", "noqonuniy kes", "daraxt kes", "rubyat"],
    "maydoncha": ["maydoncha", "bolalar maydon", "arg'imchoq", "qachqich", "kachel", "detskaya"],
    "park": ["skameyka", "o'rindiq", "park", "xiyobon", "favvora", "lavka"],
    "sugorish": ["qurib", "sug'orilmay", "maysa", "gazon", "ko'kalamzor", "gul qurib"],
    "chiqindi": ["konteyner", "chiqindi olib ketil", "axlat to'l", "musor", "chiqindi to'l", "axlatxona"],
    "axlat": ["chiqindi tashla", "axlat tashla", "qurilish chiqindi", "stixiyali", "axlat uyumi", "svalka"],
    "yoqish": ["yoqyapti", "yoqilmoqda", "barg yoq", "tutun", "olov yoq", "chiqindi yoq"],
    "olik": ["o'lik", "o'lgan", "jasad", "o'laksa"],
    "hojatxona": ["hojatxona", "tualet", "hojat"],
    "tom": ["tom ", "tomi", "chakka", "krovl", "shift oqyapti", "shiftdan suv"],
    "lift": ["lift"],
    "podezd": ["podezd", "podyezd", "eshik sin", "kodli eshik", "zina"],
    "qurilish": ["noqonuniy qurilish", "ruxsatsiz qurilish", "qurilish olib bor", "samostroy", "qurilish chang"],
    "bino": ["bino", "devor", "yoriq", "qulab", "qulash", "balkon", "avariya hol", "yorilib"],
    "it": ["itlar", "daydi", "sobak", "kuchuk", "it "],
    "tishlash": ["tishla", "tajovuz", "hujum qil", "quturgan", "bola qo'rqi"],
    "havo": ["havo ifloslan", "tutun", "is ", "chang ", "zavod", "hid tarqal", "smog"],
    "shovqin": ["shovqin", "baland musiqa", "tunda", "kechasi", "to'y musiqasi", "shum"],
    "hasharot": ["kalamush", "sichqon", "suvarak", "tarakan", "hasharot", "pashsha", "chivin", "krysa"],
}
DANGER = ["bola", "tok ur", "yong'in", "olov", "gaz hid", "gaz sizib", "jarohat", "qon ", "qulab tush", "uchqun", "o'lim",
          "tishlad", "ochiq lyuk", "yalang'och sim", "maktab", "bog'cha", "qariya", "nogiron", "portlash", "bug' chiq"]


def norm(text):
    t = (text or "").lower().replace("ʻ", "'").replace("ʼ", "'").replace("‘", "'").replace("’", "'").replace("`", "'")
    t = "".join(_CYR.get(ch, ch) for ch in t)
    return " " + re.sub(r"[^a-z0-9' ]+", " ", t) + " "


def scores(text):
    t = norm(text)
    return {k: sum(1 for w in ws if w in t) for k, ws in KEYS.items()}


def analyze(cat, text):
    """→ dict(org, match, suggest, danger, note). Tavsif boshqa xizmatni aniq ko'rsatsa — o'sha tashkilotga yo'naltiradi."""
    sc = scores(text)
    best = max(sc, key=lambda k: sc[k])
    t = norm(text)
    danger = sorted({w.strip() for w in DANGER if w in t})
    suggest = None
    if (sc[best] >= 2 or sc.get(cat, 0) == 0) and sc[best] > sc.get(cat, 0) and CAT_ORG[best] != CAT_ORG[cat]:
        suggest = best
    match = sc.get(cat, 0) > 0
    org = CAT_ORG[cat]
    if suggest and sc[best] >= 2 * sc.get(cat, 0):
        org = CAT_ORG[suggest]
        note = (f"tavsif bo'yicha «{ORGS[org]['s']}»ga yo'naltirildi (fuqaro «{CATS[cat]['n']}» tanlagan)")
    elif suggest:
        note = f"⚠️ tavsif «{CATS[suggest]['n']}»ga ham o'xshaydi — tekshiring"
    elif match:
        note = "toifa tavsifga mos ✓"
    else:
        note = "toifa fuqaro tanlovi bo'yicha"
    return dict(org=org, match=match, suggest=suggest, danger=danger, note=note)
