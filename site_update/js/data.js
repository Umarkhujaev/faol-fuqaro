/* Faol Fuqaro — umumiy ma'lumotlar (namuna) */
window.FF = (function () {
  const H = 36e5, D = 24 * H;

  /* 43 toifa, 10 bo'lim — Telegram bot (texts.py) bilan bir manbadan */
  const SECS = [{"id": "suv", "n": "Suv va kanalizatsiya", "col": "#0EA5E9", "ic": "ti-droplet"}, {"id": "issiq", "n": "Issiqlik va gaz", "col": "#F97316", "ic": "ti-flame"}, {"id": "elektr", "n": "Elektr va yoritish", "col": "#EAB308", "ic": "ti-bolt"}, {"id": "yol", "n": "Yo'l va harakat", "col": "#8B5CF6", "ic": "ti-road"}, {"id": "transport", "n": "Jamoat transporti", "col": "#3B82F6", "ic": "ti-bus"}, {"id": "obod", "n": "Obodonlashtirish", "col": "#22C55E", "ic": "ti-tree"}, {"id": "tozalik", "n": "Chiqindi va tozalik", "col": "#78716C", "ic": "ti-trash"}, {"id": "uy", "n": "Uy-joy va qurilish", "col": "#A855F7", "ic": "ti-building"}, {"id": "hayvon", "n": "Hayvonlar", "col": "#F43F5E", "ic": "ti-paw"}, {"id": "eko", "n": "Ekologiya va sanitariya", "col": "#64748B", "ic": "ti-wind"}];
  const CATS = [
    {"id": "oqova", "n": "Oqova suv toshishi", "s": "Kanalizatsiya, quduq toshishi", "o": "Suv ta'minoti va oqova korxonasi", "h": 24, "b": 30, "ic": "ti-droplet-half-2", "col": "#8B5CF6", "sec": "suv"},
    {"id": "suv", "n": "Vodoprovod: suv chiqishi", "s": "Quvur yorilishi, suv oqishi", "o": "Suv ta'minoti va oqova korxonasi", "h": 24, "b": 30, "ic": "ti-droplet", "col": "#0EA5E9", "sec": "suv"},
    {"id": "daraxt", "n": "Daraxt sinishi", "s": "Yo'l va yo'lakni to'sgan", "o": "Obodonlashtirish boshqarmasi", "h": 12, "b": 25, "ic": "ti-tree", "col": "#16A34A", "sec": "obod"},
    {"id": "elektr", "n": "Elektr simi uzilishi", "s": "Xavfli hudud, tok urishi xavfi", "o": "Hududiy elektr tarmoqlari", "h": 2, "b": 30, "ic": "ti-bolt", "col": "#F59E0B", "sec": "elektr", "urgent": true},
    {"id": "it", "n": "Daydi itlar", "s": "Qarovsiz hayvonlar to'dasi", "o": "Qarovsiz hayvonlarni tutish xizmati", "h": 72, "b": 15, "ic": "ti-paw", "col": "#A16207", "sec": "hayvon"},
    {"id": "yol", "n": "Yo'ldagi chuqurlar", "s": "O'pirilish, buzilgan qoplama", "o": "Yo'l xo'jaligi bo'limi", "h": 240, "b": 20, "ic": "ti-road", "col": "#475569", "sec": "yol"},
    {"id": "toshqin", "n": "Yo'lni suv bosishi", "s": "Ariq toshishi, yomg'ir suvi", "o": "Obodonlashtirish boshqarmasi", "h": 24, "b": 25, "ic": "ti-cloud-rain", "col": "#2563EB", "sec": "yol"},
    {"id": "bino", "n": "Bino qulash xavfi", "s": "Devor yorilishi, ag'darilish", "o": "Uy-joy inspeksiyasi", "h": 24, "b": 30, "ic": "ti-building", "col": "#DC2626", "sec": "uy", "urgent": true},
    {"id": "chiroq", "n": "Ko'cha yoritgichi yonmaydi", "s": "Chiroqlar yonmaydi", "o": "Ko'cha yoritish xizmati", "h": 72, "b": 15, "ic": "ti-bulb", "col": "#CA8A04", "sec": "elektr"},
    {"id": "suvyoq", "n": "Suv yo'q yoki bosim past", "s": "Quvurda suv kelmaydi yoki juda kuchsiz", "o": "Suv ta'minoti va oqova korxonasi", "h": 24, "b": 20, "ic": "ti-droplet-off", "col": "#38BDF8", "sec": "suv", "im": "suv"},
    {"id": "lyuk", "n": "Ochiq yoki singan lyuk", "s": "Qopqog'i yo'q quduq — yiqilish xavfi", "o": "Suv ta'minoti va oqova korxonasi", "h": 6, "b": 30, "ic": "ti-circle-dashed", "col": "#64748B", "sec": "suv", "urgent": true, "im": "oqova"},
    {"id": "ichimlik", "n": "Ichimlik suvi sifati yomon", "s": "Loyqa, hidli yoki rangli suv", "o": "Sanitariya-epidemiologiya xizmati", "h": 48, "b": 25, "ic": "ti-bottle", "col": "#06B6D4", "sec": "suv", "im": "suv"},
    {"id": "ariq", "n": "Ariq va zovur ifloslangan", "s": "Ariq, zovur to'lib qolgan", "o": "Obodonlashtirish boshqarmasi", "h": 120, "b": 15, "ic": "ti-ripple", "col": "#2563EB", "sec": "suv", "im": "toshqin"},
    {"id": "issiqlik", "n": "Uyda issiqlik yo'q", "s": "Radiator sovuq, isitish ishlamaydi", "o": "Issiqlik ta'minoti korxonasi", "h": 24, "b": 25, "ic": "ti-temperature-minus", "col": "#EF4444", "sec": "issiq", "im": "bino"},
    {"id": "bugquvur", "n": "Issiq suv yoki bug' quvuri yorilgan", "s": "Issiqlik trassasidan bug' yoki qaynoq suv", "o": "Issiqlik ta'minoti korxonasi", "h": 6, "b": 30, "ic": "ti-flame", "col": "#EA580C", "sec": "issiq", "urgent": true, "im": "suv"},
    {"id": "gazhid", "n": "Gaz hidi", "s": "Avval 104 ga qo'ng'iroq qiling", "o": "Hududiy gaz ta'minoti", "h": 2, "b": 30, "ic": "ti-gas-station", "col": "#EAB308", "sec": "issiq", "urgent": true, "im": "bino"},
    {"id": "gazquvur", "n": "Gaz quvuri shikastlangan", "s": "Sariq quvur egilgan, sinib qolgan", "o": "Hududiy gaz ta'minoti", "h": 4, "b": 30, "ic": "ti-tool", "col": "#CA8A04", "sec": "issiq", "urgent": true, "im": "bino"},
    {"id": "tok", "n": "Elektr ta'minoti yo'q", "s": "Uy yoki ko'chada elektr yo'q", "o": "Hududiy elektr tarmoqlari", "h": 12, "b": 20, "ic": "ti-plug-off", "col": "#FACC15", "sec": "elektr", "im": "elektr"},
    {"id": "shkaf", "n": "Ochiq elektr shkafi yoki transformator", "s": "Ochiq qolgan shkaf, simlar ko'rinadi", "o": "Hududiy elektr tarmoqlari", "h": 6, "b": 25, "ic": "ti-alert-triangle", "col": "#F59E0B", "sec": "elektr", "urgent": true, "im": "elektr"},
    {"id": "ustun", "n": "Qiyshaygan yoki singan ustun", "s": "Elektr ustuni egilgan, qulash xavfi", "o": "Hududiy elektr tarmoqlari", "h": 12, "b": 25, "ic": "ti-building-broadcast-tower", "col": "#D97706", "sec": "elektr", "urgent": true, "im": "elektr"},
    {"id": "trotuar", "n": "Trotuar buzilgan", "s": "Plitka ko'chgan, bordyur buzilgan", "o": "Yo'l xo'jaligi bo'limi", "h": 240, "b": 15, "ic": "ti-walk", "col": "#94A3B8", "sec": "yol", "im": "yol"},
    {"id": "svetofor", "n": "Svetofor ishlamayapti", "s": "Chorrahada signal ishlamayapti", "o": "Yo'l harakati xavfsizligi xizmati", "h": 4, "b": 25, "ic": "ti-traffic-lights", "col": "#DC2626", "sec": "yol", "urgent": true, "im": "yol"},
    {"id": "belgi", "n": "Yo'l belgisi yo'q yoki singan", "s": "Belgi yo'qolgan, egilgan yoki ko'rinmaydi", "o": "Yo'l harakati xavfsizligi xizmati", "h": 72, "b": 15, "ic": "ti-sign-right", "col": "#EA580C", "sec": "yol", "im": "yol"},
    {"id": "qor", "n": "Qor va muz tozalanmagan", "s": "Yo'lak va yo'llarda muz, qor", "o": "Obodonlashtirish boshqarmasi", "h": 12, "b": 15, "ic": "ti-snowflake", "col": "#7DD3FC", "sec": "yol", "im": "yol"},
    {"id": "bekat", "n": "Bekat shikastlangan", "s": "Tomi, o'rindig'i yoki oynasi singan", "o": "Jamoat transporti boshqarmasi", "h": 120, "b": 15, "ic": "ti-bus-stop", "col": "#3B82F6", "sec": "transport", "im": "yol"},
    {"id": "avtobus", "n": "Jamoat transporti qatnamayapti", "s": "Yo'nalish ishlamayapti, uzoq kutish", "o": "Jamoat transporti boshqarmasi", "h": 48, "b": 15, "ic": "ti-bus", "col": "#2563EB", "sec": "transport", "im": "yol"},
    {"id": "kesish", "n": "Daraxtlar noqonuniy kesilmoqda", "s": "Ruxsatsiz daraxt kesish", "o": "Ekologiya inspeksiyasi", "h": 6, "b": 30, "ic": "ti-axe", "col": "#15803D", "sec": "obod", "im": "daraxt"},
    {"id": "maydoncha", "n": "Bolalar maydonchasi shikastlangan", "s": "Arg'imchoq, qachqich singan", "o": "Obodonlashtirish boshqarmasi", "h": 72, "b": 20, "ic": "ti-mood-kid", "col": "#EC4899", "sec": "obod", "im": "daraxt"},
    {"id": "park", "n": "Skameyka va park jihozlari", "s": "Skameyka, favvora, park jihozlari", "o": "Obodonlashtirish boshqarmasi", "h": 120, "b": 10, "ic": "ti-armchair-2", "col": "#22C55E", "sec": "obod", "im": "daraxt"},
    {"id": "sugorish", "n": "Ko'kalamzorlar qurib qolmoqda", "s": "Maysa va daraxtlar sug'orilmayapti", "o": "Obodonlashtirish boshqarmasi", "h": 72, "b": 15, "ic": "ti-plant-2", "col": "#84CC16", "sec": "obod", "im": "daraxt"},
    {"id": "chiqindi", "n": "Chiqindi olib ketilmagan", "s": "Konteyner to'lgan, olib ketilmagan", "o": "Sanitar tozalash korxonasi", "h": 24, "b": 15, "ic": "ti-trash", "col": "#78716C", "sec": "tozalik", "im": "yol"},
    {"id": "axlat", "n": "Noqonuniy chiqindi tashlangan", "s": "Stixiyali axlatxona, qurilish chiqindisi", "o": "Sanitar tozalash korxonasi", "h": 48, "b": 20, "ic": "ti-trash-x", "col": "#57534E", "sec": "tozalik", "im": "yol"},
    {"id": "yoqish", "n": "Chiqindi yoki barg yoqilmoqda", "s": "Barg, chiqindi yoqilmoqda — tutun", "o": "Ekologiya inspeksiyasi", "h": 6, "b": 25, "ic": "ti-flame", "col": "#F97316", "sec": "tozalik", "im": "daraxt"},
    {"id": "olik", "n": "O'lik hayvon", "s": "Ko'chada o'lik hayvon", "o": "Sanitariya-epidemiologiya xizmati", "h": 12, "b": 15, "ic": "ti-alert-octagon", "col": "#71717A", "sec": "tozalik", "im": "it"},
    {"id": "hojatxona", "n": "Jamoat hojatxonasi ishlamayapti", "s": "Yopiq, iflos yoki ishlamaydi", "o": "Obodonlashtirish boshqarmasi", "h": 72, "b": 10, "ic": "ti-toilet-paper", "col": "#64748B", "sec": "tozalik", "im": "bino"},
    {"id": "tom", "n": "Tom chakka o'tkazmoqda", "s": "Ko'p qavatli uy tomi oqyapti", "o": "Boshqaruv kompaniyasi (ko'p qavatli uylar)", "h": 72, "b": 20, "ic": "ti-home-exclamation", "col": "#A855F7", "sec": "uy", "im": "bino"},
    {"id": "lift", "n": "Lift ishlamayapti", "s": "Lift to'xtagan, ishlamayapti", "o": "Boshqaruv kompaniyasi (ko'p qavatli uylar)", "h": 24, "b": 20, "ic": "ti-elevator", "col": "#6366F1", "sec": "uy", "im": "bino"},
    {"id": "podezd", "n": "Podezd ifloslangan yoki eshik singan", "s": "Iflos podezd, singan eshik", "o": "Boshqaruv kompaniyasi (ko'p qavatli uylar)", "h": 72, "b": 10, "ic": "ti-door", "col": "#8B5CF6", "sec": "uy", "im": "bino"},
    {"id": "qurilish", "n": "Noqonuniy qurilish", "s": "Ruxsatsiz qurilish ishlari", "o": "Qurilish inspeksiyasi", "h": 120, "b": 25, "ic": "ti-crane", "col": "#EAB308", "sec": "uy", "im": "bino"},
    {"id": "tishlash", "n": "Tajovuzkor hayvon (tishlash xavfi)", "s": "Tajovuzkor hayvon — tishlasa 103", "o": "Qarovsiz hayvonlarni tutish xizmati", "h": 6, "b": 25, "ic": "ti-dog", "col": "#BE123C", "sec": "hayvon", "urgent": true, "im": "it"},
    {"id": "havo", "n": "Havo ifloslanishi yoki tutun", "s": "Tutun, chang, kimyoviy hid", "o": "Ekologiya inspeksiyasi", "h": 24, "b": 20, "ic": "ti-wind", "col": "#64748B", "sec": "eko", "im": "toshqin"},
    {"id": "shovqin", "n": "Tungi shovqin", "s": "Kechasi baland musiqa, shovqin", "o": "Profilaktika inspektori (IIB)", "h": 6, "b": 10, "ic": "ti-volume", "col": "#7C3AED", "sec": "eko", "im": "bino"},
    {"id": "hasharot", "n": "Kemiruvchi va hasharotlar", "s": "Kalamush, suvarak, hasharotlar", "o": "Sanitariya-epidemiologiya xizmati", "h": 72, "b": 15, "ic": "ti-bug", "col": "#65A30D", "sec": "eko", "im": "oqova"}
  ];
  const REDIRECT = [
    { id: "yongin", n: "Yong'in", s: "Darhol 101 ga qo'ng'iroq", ic: "ti-flame", tel: "101", col: "#EF4444" },
    { id: "yhq", n: "YHQ buzilishi", s: "IIV YHXX tizimiga yo'naltiriladi", ic: "ti-car", tel: "dyhxx.ejarima.uz", col: "#64748B" }
  ];
  const CM = Object.fromEntries(CATS.map(c => [c.id, c]));
  const ORGS = [...new Set(CATS.map(c => c.o))];

  /* hududlar: 14 ta viloyat/shahar va 199 tuman (js/geo.js) */
  const REGIONS = FMAP.R;
  /* namunaviy murojaatlar zichlashadigan markazlar: [lat, lon, radius (xarita birligi ~1.4 km)] */
  const HUB = { "UZ-TK": [41.305, 69.262, 7.5], "UZ-TO": [41.475, 69.59, 3.3] };
  REGIONS.forEach(r => { if (!HUB[r.id]) HUB[r.id] = [r.ll[0], r.ll[1], 3.3]; });
  const ST = {
    yangi:   { l: "Yangi",              c: "amber" },
    qabul:   { l: "Qabul qilindi",      c: "blue" },
    ishda:   { l: "Bajarilmoqda",       c: "violet" },
    rejada:  { l: "Rejaga kiritildi",   c: "slate" },
    tasdiq:  { l: "Tasdiq kutilmoqda",  c: "cyan" },
    hal:     { l: "Hal qilindi",        c: "green" },
    qayta:   { l: "Qayta ochildi",      c: "red" },
    rad:     { l: "Soxta deb topildi",  c: "slate" }
  };

  /* deterministik tasodif */
  let sd = 20261219;
  const rnd = () => (sd = (sd * 1664525 + 1013904223) % 4294967296) / 4294967296;
  const pick = a => a[Math.floor(rnd() * a.length)];

  const STREETS_ANY = ["Mustaqillik ko'chasi", "Amir Temur ko'chasi", "Navoiy ko'chasi", "Bobur ko'chasi", "Istiqlol ko'chasi", "Ibn Sino ko'chasi", "Mirzo Ulug'bek ko'chasi", "Do'stlik ko'chasi", "Yoshlik ko'chasi", "Bog'bon ko'chasi", "Navro'z ko'chasi", "Tinchlik ko'chasi"];
  const STREETS = ["Amir Temur ko'chasi", "Bog'ishamol ko'chasi", "Shahrisabz ko'chasi", "Bunyodkor shoh ko'chasi", "Qatortol ko'chasi", "Muqimiy ko'chasi", "Farg'ona yo'li", "Sharof Rashidov ko'chasi", "Navoiy ko'chasi", "Chilonzor ko'chasi", "Yangi Sergeli ko'chasi", "Mustaqillik shoh ko'chasi", "Shota Rustaveli ko'chasi", "Bobur ko'chasi", "Taras Shevchenko ko'chasi"];
  const TXT = {
    oqova: ["Kanalizatsiya qudug'i toshib, oqova suv hovliga chiqyapti", "Ko'p qavatli uy yerto'lasini oqova suv bosdi", "Quduq qopqog'idan oqova suv otilib chiqyapti, hid kuchli"],
    suv: ["Yer ostidagi quvur yorilib, suv yo'lakka chiqyapti", "Uch kundan beri quvurdan suv oqmoqda, muz qatlami paydo bo'ldi", "Vodoprovod tarmog'ida avariya, hovli suv ichida"],
    daraxt: ["Shamolda katta chinor sinib, yo'lning yarmini to'sib qo'ydi", "Singan shox elektr simiga osilib turibdi", "Qurigan terak avtoturargoh ustiga qulash xavfi bor"],
    elektr: ["Tok simi uzilib yerda yotibdi, bolalar o'ynaydigan joy", "Ustun qiyshayib, simlar osilib qoldi", "Transformator yonida uchqun chiqyapti"],
    it: ["Bolalar maydonchasida 6–7 ta daydi it to'dasi", "Maktab yo'lida itlar o'quvchilarga tashlanmoqda", "Bozor yonida itlar to'dasi kechasi hujum qiladi"],
    yol: ["Yo'l o'rtasida katta chuqur, mashinalar qarama-qarshi bo'lakka chiqyapti", "Lyuk atrofi o'pirilib, chuqur hosil bo'lgan", "Asfalt qoplamasi butunlay ko'chib ketgan"],
    toshqin: ["Yomg'irdan keyin chorrahani suv bosdi, piyodalar o'ta olmaydi", "Ariq to'lib, yo'lga toshib chiqqan", "Yer osti o'tish joyini suv bosgan"],
    bino: ["Eski uy devorida katta yoriq paydo bo'ldi, kengaymoqda", "Balkon plitasi osilib qolgan, pastdan odamlar o'tadi", "Tashlandiq bino devori ko'chaga og'ib turibdi"],
    chiroq: ["Butun ko'cha bo'ylab chiroqlar yonmaydi", "Maktab oldidagi yoritgich bir oydan beri ishlamaydi", "Park yo'lagi kechasi butunlay qorong'i"]
  };

  /* fasllarga qarab toifalar og'irligi: qish — quvurlar, bahor — toshqin va chuqurlar, yoz — oqova, kuz — daraxt va yoritgich */
  const SEAS = {
    qish:  { oqova: 1.3, suv: 2.0, daraxt: .6, elektr: 1.7, it: 1, yol: 1.1, toshqin: .4, bino: .8, chiroq: 1.5 },
    bahor: { oqova: 1, suv: .9, daraxt: 1.3, elektr: .8, it: 1.1, yol: 1.9, toshqin: 2.1, bino: 1.3, chiroq: .7 },
    yoz:   { oqova: 1.6, suv: 1.3, daraxt: .8, elektr: 1.3, it: 1.4, yol: 1, toshqin: .5, bino: .9, chiroq: .7 },
    kuz:   { oqova: 1, suv: 1, daraxt: 1.7, elektr: 1, it: 1, yol: 1.2, toshqin: .9, bino: 1, chiroq: 1.4 }
  };
  const seasonOf = t => ["qish", "qish", "bahor", "bahor", "bahor", "yoz", "yoz", "yoz", "kuz", "kuz", "kuz", "qish"][new Date(t).getMonth()];
  const wpick = (o) => { const e = Object.entries(o), tot = e.reduce((a, x) => a + x[1], 0); let k = rnd() * tot; for (const [n, w] of e) { if ((k -= w) <= 0) return n; } return e[0][0]; };

  function seed(now) {
    sd = 20261219;
    const N = 2600, R = [];
    const RW = Object.fromEntries(REGIONS.map(r => [r.id, r.pop / 1e6 * ({ "UZ-TK": 2.6, "UZ-TO": .8, "UZ-QR": .8 }[r.id] || 1)]));
    const Q = Object.fromEntries(REGIONS.map((r, i) => [r.id, [1.08, .86, .97, .92, 1.02, .8, .95, .9, 1.05, .84, .99, .88, .93, 1.0][i % 14]]));
    const raw = [];
    for (let i = 0; i < N; i++) raw.push(now - (1 - Math.cbrt(rnd())) * 365 * D - rnd() * 2 * H);
    raw.sort((a, b) => a - b);
    raw.forEach((t0, i) => {
      const rid = wpick(RW), c = wpick(SEAS[seasonOf(t0)]), cat = CM[c], q = Q[rid];
      const L = FMAP.randIn(rid, rnd, rnd() < .74 ? HUB[rid] : null);
      const age = (now - t0) / H, sla = cat.h / q, x = rnd();
      let st;
      if (age < sla * .15) st = x < .7 ? "yangi" : "qabul";
      else if (age < sla * .5) st = x < .15 ? "yangi" : x < .45 ? "qabul" : x < .9 ? "ishda" : "tasdiq";
      else if (age < sla * 1.3) st = x < .12 ? "qabul" : x < .42 ? "ishda" : x < .66 ? "tasdiq" : x < .74 && (c === "yol" || c === "bino") ? "rejada" : "hal";
      else if (age < sla * 1.3 + 96) st = x < .1 ? "ishda" : x < .2 ? "qayta" : x < .45 ? "tasdiq" : x < .5 && (c === "yol" || c === "bino") ? "rejada" : "hal";
      else if (age > 50 * 24) st = x < .02 && (c === "yol" || c === "bino") && age < 80 * 24 ? "rejada" : "hal";
      else st = x < .03 / q ? "ishda" : x < .045 ? "qayta" : x < .065 && (c === "yol" || c === "bino") ? "rejada" : x < .07 ? "qabul" : "hal";
      if (st === "rejada" && age > 80 * 24) st = "hal";
      const hub = rid === "UZ-TK" ? STREETS : STREETS_ANY;
      const r = {
        id: "FF-" + (100000 + i * 3 + Math.floor(rnd() * 3)), c, st, t0, lat: +L.lat.toFixed(5), lon: +L.lon.toFixed(5), reg: rid, dis: L.d, dist: L.dn,
        addr: L.dn + ", " + pick(hub) + ", " + (2 + Math.floor(rnd() * 90)) + "-uy",
        txt: pick(TXT[c]), joins: Math.floor(Math.pow(rnd(), 2) * (st === "yangi" ? 4 : 16)), video: rnd() > .55,
        mine: false, plan: null, brig: "Brigada " + (1 + Math.floor(rnd() * 4)),
        ai: 86 + Math.floor(rnd() * 13), tl: [{ t: t0, s: "yangi", n: "Fuqaro yubordi · AI tasnifladi (" + cat.n.toLowerCase() + ")" }]
      };
      const step = (k, s, n) => r.tl.push({ t: Math.min(now - 6e4, t0 + k * H), s, n });
      const sp = cat.h / q;
      if (st !== "yangi") step(Math.min(1.5, sp * .06) + rnd() * .5, "qabul", cat.o + " qabul qildi");
      if (["ishda", "tasdiq", "hal", "qayta"].includes(st)) step(Math.min(sp * .25, 8) + rnd(), "ishda", r.brig + " joyiga chiqdi");
      if (st === "rejada") { r.plan = now + (6 + Math.floor(rnd() * 40)) * D; step(Math.min(age * .5, 20), "rejada", "Kapital ta'mirlash rejasiga kiritildi"); }
      const dn = Math.min(age - 1, sp * (0.35 + rnd() * .95));
      if (st === "qayta") { step(Math.min(age * .6, sp * .6), "tasdiq", "Tashkilot: bajarildi"); step(Math.min(age * .8, sp * .7), "qayta", "Fuqaro rad etdi: muammo saqlanib qolgan"); }
      if (st === "tasdiq" || st === "hal") { if (st === "hal" && rnd() < .06) { step(dn * .7, "tasdiq", "Tashkilot: bajarildi"); step(dn * .8, "qayta", "Fuqaro rad etdi: muammo saqlanib qolgan"); step(dn * .9, "ishda", "Qayta ishlov: " + r.brig); } step(dn, "tasdiq", "Bajarildi · keyingi holat surati yuklandi"); }
      if (st === "hal") { const auto = rnd() < .05; step(Math.min(age - .3, dn + (auto ? 72 : 2 + rnd() * 20)), "hal", auto ? "Avtomatik tasdiqlandi (72 soat javobsiz)" : "Fuqaro tasdiqladi · +" + cat.b + " Yashil ball"); if (!auto) r.rating = r.tl.some(e => e.s === "qayta") ? 2 + Math.floor(rnd() * 2) : 3 + Math.floor(Math.pow(rnd(), .5) * 3) - (rnd() < .1 ? 1 : 0); }
      R.push(r);
    });
    /* «mening» murojaatlarim: Yunusobod tumanidan, so'nggi oylardan */
    R.filter(r => r.reg === "UZ-TK" && /Yunus/.test(r.dist) && now - r.t0 < 150 * D).slice(-7).forEach(r => r.mine = true);
    return R;
  }

  const user = {
    name: "Dilshoda Rahimova", short: "Dilshoda", mahalla: "Bog'ishamol MFY, Yunusobod", level: "Faol fuqaro",
    ball: 1240, month: 185, rank: 37, reports: 42, solved: 36, checks: 11, earned: 2310, spent: 1070,
    stats: { solved: 36, videos: 19, checks: 11, joins: 14, winter: 4, trees: 5, urgent: 3, streak: 5 }
  };
  const LEVELS = [[0, "Kurtak"], [250, "Faol fuqaro"], [1500, "Mahalla posboni"], [4000, "Shahar homiysi"]];
  /* imtiyozlar katalogi (namunaviy hamkorlar) */
  const RCATS = [["all", "Hammasi", "ti-layout-grid"], ["kommunal", "Kommunal", "ti-home-bolt"], ["transport", "Transport", "ti-bus"], ["aloqa", "Aloqa", "ti-wifi"], ["madaniyat", "Madaniyat", "ti-ticket"], ["ekologiya", "Ekologiya", "ti-plant-2"], ["sport", "Sport va ta'lim", "ti-barbell"], ["xayriya", "Xayriya", "ti-heart-handshake"]];
  const REWARDS = [
    { id: "k1", cat: "kommunal", n: "Kommunal to'lovga 25 000 so'm", s: "Suv yoki chiqindi to'lovidan chegirma", p: 500, ic: "ti-home-bolt", col: "#0891B2", tag: "Hamkorlik bilan", val: 30, lim: "Oyiga 1 marta", how: "Kodni to'lov ilovasida «Faol Fuqaro chegirmasi» maydoniga kiriting yoki kassada QR ni ko'rsating.", hot: 1 },
    { id: "k2", cat: "kommunal", n: "Elektr to'loviga 15 000 so'm", s: "Hududiy elektr tarmoqlari hisobiga", p: 300, ic: "ti-bolt", col: "#F59E0B", tag: "Hamkorlik bilan", val: 30, lim: "Oyiga 1 marta", how: "Elektr to'lovi sahifasida kupon kodini kiriting." },
    { id: "t1", cat: "transport", n: "Metro va avtobus: 10 safar", s: "Transport kartasiga yuklanadi", p: 300, ic: "ti-bus", col: "#3D5AFE", tag: "Hamkor", val: 60, lim: "Oyiga 2 marta", how: "QR kodni kassada ko'rsating — safarlar kartangizga yuklanadi.", hot: 1 },
    { id: "t2", cat: "transport", n: "Velo-ijara: 3 soat", s: "Shahar velostansiyalarida", p: 150, ic: "ti-bike", col: "#16A34A", tag: "Hamkor", val: 30, lim: "Haftasiga 1 marta", how: "Velostansiya ilovasida kupon kodini kiriting." },
    { id: "a1", cat: "aloqa", n: "Mobil internet 5 GB", s: "Telekom hamkor, 30 kun", p: 250, ic: "ti-wifi", col: "#7C3AED", tag: "Hamkor", val: 14, lim: "Oyiga 1 marta", how: "USSD so'rov yoki operator ilovasida kodni faollashtiring." },
    { id: "m1", cat: "madaniyat", n: "Muzey va teatr: 2 chipta", s: "Davlat muzeylari va teatrlar", p: 400, ic: "ti-ticket", col: "#DB2777", tag: "Madaniyat", val: 45, lim: "Oyiga 1 marta", how: "Kassada QR kodni ko'rsating, 2 kishilik chipta beriladi." },
    { id: "m2", cat: "madaniyat", n: "Kino chiptasi", s: "Hamkor kinoteatrlarda", p: 200, ic: "ti-movie", col: "#E11D48", tag: "Hamkor", val: 30, lim: "Oyiga 2 marta", how: "Kassada yoki onlayn xaridda kupon kodini kiriting." },
    { id: "e1", cat: "ekologiya", n: "2 ta ko'chat sovg'a", s: "Hovlingizga ekib beriladi", p: 120, ic: "ti-plant-2", col: "#16A34A", tag: "Ekologik", val: 60, lim: "Mavsumda 1 marta", how: "Mahalla bog'idan QR bilan olasiz; xohlasangiz ekib berishadi.", hot: 1 },
    { id: "e2", cat: "ekologiya", n: "Saralash qoplari to'plami", s: "Chiqindini saralash uchun", p: 80, ic: "ti-recycle", col: "#65A30D", tag: "Ekologik", val: 30, lim: "Oyiga 1 marta", how: "Mahalla idorasida QR ni ko'rsating." },
    { id: "s1", cat: "sport", n: "Sport zal: 1 oylik abonement", s: "Hamkor sport majmualari", p: 900, ic: "ti-barbell", col: "#0F766E", tag: "Hamkor", val: 30, lim: "Oyiga 1 marta", how: "Qabulxonada QR kodni ko'rsating." },
    { id: "s2", cat: "sport", n: "Onlayn kurs: IT asoslari", s: "8 haftalik sertifikatli kurs", p: 600, ic: "ti-school", col: "#2563EB", tag: "Ta'lim", val: 90, lim: "Yiliga 2 marta", how: "Kurs platformasida kupon kodini kiriting." },
    { id: "x1", cat: "xayriya", n: "Mahalla bolalar maydonchasiga", s: "Ballingiz obodonlashtirish jamg'armasiga o'tadi", p: 100, ic: "ti-heart-handshake", col: "#EF4444", tag: "Xayriya", val: 0, lim: "Cheklovsiz", how: "Ball darhol jamg'armaga o'tadi, hisobot ilovada e'lon qilinadi.", gift: 1 }
  ];
  /* darajalar imtiyozlari: murojaatlar ko'rib chiqilishida ustuvorlik BERMAYDI — hamma teng */
  const LPERKS = [
    ["Murojaat yuborish va kuzatish", "Imtiyozlar katalogi", "Kupon muddati 30 kun"],
    ["Jamoatchilik tekshiruvi (+10 ball)", "Mavsumiy aksiyalar", "Kupon muddati 45 kun"],
    ["Imtiyozlar 10% arzonroq", "Mahalla yig'inida faxriy yorliq", "Kupon muddati 60 kun"],
    ["Imtiyozlar 20% arzonroq", "Yillik «Faol fuqaro» tantanasiga taklif", "Shahar loyihalarini tanlashda ovoz"]
  ];
  const BADGES = [
    { id: "first", n: "Birinchi qadam", s: "Birinchi murojaat hal bo'ldi", ic: "ti-flag-3", col: "#3D5AFE", g: 1, k: "solved" },
    { id: "h10", n: "10 ta hal", s: "10 murojaat hal bo'ldi", ic: "ti-trophy", col: "#F59E0B", g: 10, k: "solved" },
    { id: "h50", n: "50 ta hal", s: "50 murojaat hal bo'ldi", ic: "ti-crown", col: "#D97706", g: 50, k: "solved" },
    { id: "vid", n: "Video ustasi", s: "10 ta murojaat video bilan", ic: "ti-video", col: "#7C3AED", g: 10, k: "videos" },
    { id: "chk", n: "Tekshiruvchi", s: "10 ta jamoatchilik tekshiruvi", ic: "ti-radar-2", col: "#0891B2", g: 10, k: "checks" },
    { id: "chk25", n: "Bosh nazoratchi", s: "25 ta tekshiruv", ic: "ti-eye-check", col: "#0E7490", g: 25, k: "checks" },
    { id: "join", n: "Hamjihat", s: "10 marta «Men ham ko'rdim»", ic: "ti-users-group", col: "#DB2777", g: 10, k: "joins" },
    { id: "qish", n: "Qish posboni", s: "Qishda 5 ta murojaat", ic: "ti-snowflake", col: "#0EA5E9", g: 5, k: "winter" },
    { id: "eco", n: "Ekolog", s: "5 ta daraxt murojaati", ic: "ti-leaf", col: "#16A34A", g: 5, k: "trees" },
    { id: "tez", n: "Tezkor guvoh", s: "3 ta shoshilinch murojaat", ic: "ti-bolt", col: "#E11D48", g: 3, k: "urgent" },
    { id: "streak", n: "4 hafta faol", s: "4 hafta ketma-ket murojaat", ic: "ti-calendar-star", col: "#9333EA", g: 4, k: "streak" },
    { id: "posbon", n: "Mahalla posboni", s: "1 500 Yashil ball to'plash", ic: "ti-shield-star", col: "#0B1229", g: 1500, k: "ball" }
  ];
  const LAWS = [
    ["O'zbekiston Respublikasi Qonuni", "Jismoniy va yuridik shaxslarning murojaatlari to'g'risida", "Murojaat turlari, ko'rib chiqish muddatlari (15–30 kun), elektron murojaatga talablar"],
    ["O'zbekiston Respublikasi Qonuni", "Shaxsga doir ma'lumotlar to'g'risida", "Fuqarolar ma'lumotlarini yig'ish, saqlash va himoya qilish"],
    ["695-son hujjat, 24.10.2024", "Aholi muammolarini hal qilishda jamoatchilik nazorati tizimi samaradorligini oshirish chora-tadbirlari to'g'risida", "Jamoatchilik nazorati va «Xalq nazorati» tizimi"],
    ["VMQ 747-son, 20.09.2018", "Yo'l harakati xavfsizligi sohasidagi huquqbuzarliklarga qarshi kurashish samaradorligini oshirishga doir qo'shimcha chora-tadbirlar", "YHQ buzilishi videoyozuvlarini qabul qilish va rag'batlantirish"],
    ["VMQ 202-son, 08.07.2011", "Qarovsiz qolgan hayvonlarni tutish va saqlash bilan bog'liq xizmatlar faoliyatini takomillashtirish", "Daydi hayvonlar bo'yicha murojaatlarni yo'naltirish"],
    ["O'zbekiston Respublikasi Jinoyat kodeksi, 202-1-modda", "Hayvonlarga nisbatan shafqatsiz munosabatda bo'lish", "Platforma hayvonlarga zarar yetkazishga chaqiruvchi murojaatlarni rad etadi"]
  ];

  return { H, D, CATS, SECS, REDIRECT, CM, ORGS, REGIONS, HUB, ST, seed, seasonOf, user, LEVELS, LPERKS, REWARDS, RCATS, BADGES, LAWS, STREETS, STREETS_ANY, TXT };
})();
