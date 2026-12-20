{
const { CATS, SECS, REDIRECT, CM, ST, REWARDS, RCATS, BADGES, LPERKS, LEVELS, user, H, D } = FF;
const { esc, fd, fday, ago, num } = ART;
const $ = id => document.getElementById(id);
const HOST = !!document.getElementById("stage");
const EMB = !HOST || document.documentElement.classList.contains("emb");
if (HOST && EMB) { document.body.className = "embed"; $("stage").style.display = "block"; $("stage").style.padding = "0"; }
let S = STORE.get();
const now = () => Date.now();
if (HOST) document.querySelectorAll("[data-brand]").forEach(e => e.innerHTML = ART.brand(38, e.dataset.brand));
const HOME = { lat: 41.3475, lon: 69.2865 };
const mtr = (a, b) => Math.round(FMAP.km(a.lat, a.lon, b.lat, b.lon) * 1000), gps = L => L.lat.toFixed(5) + ", " + L.lon.toFixed(5);
const sdi = r => (+String(r.id).replace(/\D/g, "").slice(-3)) | 0;
const where = L => FMAP.where(L.lat, L.lon) || { r: null, d: null, dn: "Belgilangan nuqta" };

/* qoralama */
const SAMPLE = () => ({ c: "oqova", pre: null, loc: { lat: 41.3482, lon: 69.2851 }, p: 2, video: true, txt: "Ko'p qavatli uy yonidagi kanalizatsiya qudug'i toshib, oqova suv bolalar maydonchasiga oqib kelmoqda. Ikki kundan beri hid kuchli.", anon: true, dup: null });
let DR = EMB ? SAMPLE() : { c: null, pre: null, loc: null, p: 0, video: false, txt: "", anon: true, dup: null };
let SEL = null, SEG = "faol", MAPSEL = null, ERR = "";

const mine = () => S.R.filter(r => r.mine);
const selR = () => S.R.find(r => r.id === SEL) || mine().find(r => r.st === "tasdiq") || mine()[0];
const ball = () => S.U.ball;
const lvl = b => [...LEVELS].reverse().find(l => b >= l[0]);
const nextL = b => LEVELS.find(l => l[0] > b);
const toast = (m, ic = "ti-circle-check") => { const t = document.querySelector(".toast2"); if (!t) return; t.innerHTML = `<i class="ti ${ic}" style="color:#7ef0c4;font-size:20px"></i>${esc(m)}`; t.classList.add("on"); clearTimeout(toast.k); toast.k = setTimeout(() => t.classList.remove("on"), 2400); };
const tag = r => { const l = STORE.late(r), s = ST[r.st]; return `<span class="tag ${l ? "t-red" : "t-" + s.c}">${l ? "Kechikmoqda" : s.l}</span>`; };
const ic = (c, sz = 44, r = 15) => `<span class="ic" style="width:${sz}px;height:${sz}px;border-radius:${r}px;background:${c.col}1a;color:${c.col}"><i class="ti ${c.ic}"></i></span>`;

/* ---------- komponentlar ---------- */
const sb = light => `<div class="sb ${light ? "light" : ""}"><span>9:41</span><span class="r"><i class="ti ti-antenna-bars-5"></i><i class="ti ti-wifi"></i><i class="ti ti-battery-3"></i></span></div>`;
const tabs = on => `<nav class="tabs">${[["home", "ti-smart-home", "Bosh"], ["map", "ti-map-2", "Xarita"], ["fab"], ["track", "ti-clipboard-list", "Murojaatlar"], ["profile", "ti-user-circle", "Profil"]].map(([k, i, l]) => k === "fab" ? `<a href="#sos" aria-label="Yangi murojaat"><span class="fab"><i class="ti ti-camera-plus"></i></span></a>` : `<a href="#${k}" class="${on === k ? "on" : ""}"><i class="ti ${i}"></i>${l}</a>`).join("")}</nav>`;
const hdr = (t, back = "home", right = "") => `<div class="hdr"><a class="back" href="#${back}" aria-label="Orqaga"><i class="ti ti-chevron-left"></i></a><h2>${t}</h2>${right}</div>`;
const steps = n => `<div class="stepper">${[1, 2, 3, 4, 5].map(i => `<i class="${i <= n ? "on" : ""}"></i>`).join("")}</div>`;
const scr = (cls, inner) => `<div class="scrn ${cls}">${inner}<div class="toast2"></div></div>`;
const prog5 = r => { const k = { yangi: 1, qabul: 2, ishda: 3, rejada: 3, qayta: 2, tasdiq: 4, hal: 5 }[r.st]; return `<div class="prog5">${[1, 2, 3, 4, 5].map(i => `<i class="${i <= k ? (r.st === "hal" ? "g" : r.st === "qayta" && i === k ? "r" : "on") : ""}"></i>`).join("")}</div>`; };

/* ---------- ekranlar ---------- */
const V = {};
V.splash = () => scr("splash", `<div class="lg">${ART.logo(110)}</div><h1>Faol Fuqaro</h1><p>Ko'rdingizmi? Xabar bering.</p><div class="loader"><i></i></div><p class="xs" style="position:absolute;bottom:40px;left:0;right:0;opacity:.6">O\'zbekiston · v1.1</p>`);
V.login = () => scr("", `<div class="loginhero"><img class="lhimg" src="img/fasl-${UI.season()}.jpg" alt=""><div style="position:absolute;inset:0;z-index:1;pointer-events:none">${sb(true)}</div></div>
<div class="pad" style="margin-top:-90px;position:relative;z-index:2"><div style="width:72px;height:72px">${ART.logo(72)}</div><h1 style="font-size:30px;margin-top:16px">Mahallangiz sizni<br>eshitadi</h1><p class="mut" style="margin-top:10px">Muammoni yuboring, hal bo'lishini kuzating va Yashil ball to'plang.</p></div>
<div class="pad" style="margin-top:auto;padding-bottom:30px;display:grid;gap:10px"><a class="btn tgbtn" href="#tg" data-a="tgstart"><i class="ti ti-brand-telegram"></i>Telegram orqali kirish</a><a class="btn btn-s" href="#oneid" style="min-height:54px;border-radius:18px"><span class="oid">One<b>ID</b></span>orqali kirish</a><p class="xs mut" style="text-align:center;margin-top:4px"><i class="ti ti-lock"></i> Ismingiz ommaga ko'rinmaydi · <a href="index.html#maxfiylik" style="color:var(--brand);font-weight:700">Maxfiylik</a> · <a href="index.html#nizom" style="color:var(--brand);font-weight:700">Nizom</a></p></div>`);
let TGOK = false, TGERR = "", TGBUSY = false, TGWHO = "";
const otpBoxes = id => `<div class="otp" id="${id}" role="group" aria-label="6 xonali kod">${[0, 1, 2, 3, 4, 5].map(i => `<input data-i="${i}" inputmode="numeric" pattern="[0-9]*" maxlength="1" autocomplete="${i ? "off" : "one-time-code"}" aria-label="${i + 1}-raqam">`).join("")}</div>`;
V.tg = () => scr("", sb() + hdr("Telegram orqali kirish", "login") + `<div class="body"><div class="pad">
${TGOK ? `<div class="tgdone"><span><i class="ti ti-circle-check"></i></span><h2>Xush kelibsiz${TGWHO ? ", " + esc(TGWHO) : ""}!</h2><p class="mut">Raqamingiz Telegram orqali tasdiqlandi.</p><a class="btn btn-p" href="#home" style="width:100%;margin-top:22px;min-height:54px;border-radius:16px">Kabinetga kirish</a></div>` : `
<div class="tgsteps">
  <div class="tgs"><span class="n">1</span><div><b>Botni oching</b><span>@faolfuqaro_bot — Faol Fuqaro'ning rasmiy boti</span><a class="btn tgbtn sm" href="https://t.me/faolfuqaro_bot?start=login" target="_blank" rel="noopener"><i class="ti ti-brand-telegram"></i>Telegram'da ochish</a></div></div>
  <div class="tgs"><span class="n">2</span><div><b>«📱 Raqamni ulashish» ni bosing</b><span>Bot raqamingizni tasdiqlab, 6 xonali kod yuboradi</span></div></div>
  <div class="tgs on"><span class="n">3</span><div><b>Kodni kiriting</b><span>Kod 5 daqiqa amal qiladi</span></div></div>
</div>
${otpBoxes("otpA")}
${TGERR ? `<p class="otperr"><i class="ti ti-alert-circle"></i>${esc(TGERR)}</p>` : ""}
<button class="btn btn-p" data-a="otpgo" style="width:100%;min-height:54px;border-radius:16px;margin-top:14px" ${TGBUSY ? "disabled" : ""}>${TGBUSY ? `<span class="spin" style="border-color:rgba(255,255,255,.35);border-top-color:#fff"></span>Tekshirilmoqda` : `<i class="ti ti-login-2"></i>Kirish`}</button>
<p class="xs mut" style="text-align:center;margin-top:14px">Kod kelmadimi? Botda <b>/kod</b> deb yozing yoki «🔑 Kirish kodi» tugmasini bosing.</p>
${STORE.live() ? "" : `<div class="demonote"><i class="ti ti-flask"></i><span>Namuna rejimi: bot bu sahifaga ulanmagan, shuning uchun istalgan 6 xonali kod qabul qilinadi. Bot kompyuteringizda ishga tushganda (localhost:8080) kod haqiqatan tekshiriladi.</span></div>`}`}
</div></div>`);
async function otpSubmit(code) {
  if (TGBUSY) return;
  if (!/^\d{6}$/.test(code)) { TGERR = "6 ta raqamni kiriting"; route(); return; }
  TGBUSY = true; TGERR = ""; route();
  try {
    if (STORE.live()) {
      const r = await fetch("api/login/code", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ code }) }), j = await r.json();
      if (!j.ok) throw new Error(j.error || "Kod noto'g'ri");
      TGWHO = j.name || "";
    } else { await new Promise(r => setTimeout(r, 700)); TGWHO = "Dilshoda"; }
    TGOK = true;
  } catch (e) { TGERR = e.message || "Bog'lanib bo'lmadi"; }
  TGBUSY = false; route();
  if (!TGOK) setTimeout(() => { const f = document.querySelector("#otpA input"); f && f.focus(); }, 50);
}
/* OTP katakchalari: avtomatik o'tish, o'chirish, nusxa joylash */
document.addEventListener("input", e => {
  const el = e.target; if (!el.closest || !el.closest(".otp")) return;
  const box = el.closest(".otp"), ins = [...box.querySelectorAll("input")], d = el.value.replace(/\D/g, "");
  if (d.length > 1) { d.slice(0, 6).split("").forEach((c, i) => ins[i] && (ins[i].value = c)); } else el.value = d;
  const nx = ins.find(x => !x.value); (nx || ins[5]).focus();
  const code = ins.map(x => x.value).join("");
  box.classList.toggle("full", code.length === 6);
  if (code.length === 6) box.dispatchEvent(new CustomEvent("otp:done", { bubbles: true, detail: code }));
});
document.addEventListener("keydown", e => {
  const el = e.target; if (!el.closest || !el.closest(".otp") || e.key !== "Backspace" || el.value) return;
  const ins = [...el.closest(".otp").querySelectorAll("input")], i = ins.indexOf(el); if (i > 0) { ins[i - 1].value = ""; ins[i - 1].focus(); }
});
document.addEventListener("otp:done", e => { if (e.target.id === "otpA") otpSubmit(e.detail); });

V.oneid = () => scr("", sb() + hdr("OneID orqali kirish", "login") + `<div class="body"><div class="pad">
<div class="oidhero"><span class="oid big">One<b>ID</b></span><p class="sm">Yagona identifikatsiya tizimi · id.egov.uz</p></div>
<div class="consent" style="margin-top:18px"><h4><i class="ti ti-shield-check"></i> Faol Fuqaro OneID'dan oladi</h4><ul><li class="y"><i class="ti ti-check"></i>F.I.Sh. — faqat sizga ko'rinadi</li><li class="y"><i class="ti ti-check"></i>Tasdiqlangan foydalanuvchi belgisi</li><li class="n"><i class="ti ti-x"></i>Pasport, manzil, tug'ilgan sana saqlanmaydi</li><li class="n"><i class="ti ti-x"></i>Ismingiz tashkilotga va ommaga ko'rsatilmaydi</li></ul></div>
<a class="btn" href="https://id.egov.uz/" target="_blank" rel="noopener" data-a="oidgo" style="width:100%;min-height:56px;border-radius:18px;background:#0b1b3f;color:#fff;margin-top:6px">OneID sahifasiga o'tish<i class="ti ti-external-link"></i></a>
<p class="xs mut" style="margin-top:12px;text-align:center">OneID'da login-parol, ERI yoki mobil ilova orqali tasdiqlaysiz va avtomatik qaytasiz.</p>
${STORE.live() ? "" : `<a class="btn btn-s" href="#home" style="width:100%;margin-top:10px">Davom etish (demo)</a><p class="xs mut" style="margin-top:8px;text-align:center">Prototipda OneID ulanmagan: platforma ro'yxatdan o'tib client_id olgach ishlaydi.</p>`}
</div></div>`);
V.feed = () => {
  const L = S.R.filter(r => !r.mine && r.st !== "rad" && r.lat).map(r => [r, mtr(r, HOME)]).filter(x => x[1] < 6000).sort((a, b) => b[0].tl.at(-1).t - a[0].tl.at(-1).t).slice(0, 24);
  return scr("", sb() + hdr("Atrofimdagi murojaatlar", "home") + `<div class="body"><div class="privb"><i class="ti ti-shield-lock"></i><span>Boshqalarning ismi, telefoni, aniq manzili va izohi ko'rinmaydi</span></div>
${L.map(([r, m]) => { const c = CM[r.c]; return `<div class="fcard"><div class="photo">${ART.scene(r.c, r.st === "hal", sdi(r), { stamp: false })}${tag(r)}</div><div class="in"><div style="display:flex;gap:10px;align-items:center">${ic(c, 38, 12)}<div style="flex:1;min-width:0"><b>${c.n}</b><div class="xs mut">${esc(r.dist)} · ${m < 1000 ? m + " m" : (m / 1000).toFixed(1) + " km"} · ${ago(r.t0, now())}</div></div></div>
<div class="fm"><span><i class="ti ti-eye"></i>${r.joins + 1} kishi ko'rdi</span>${r.st === "hal" ? `<span style="color:var(--green)"><i class="ti ti-circle-check"></i>Hal qilingan</span>` : `<button class="btn btn-p btn-sm" data-a="metoo" data-id="${r.id}"><i class="ti ti-eye-check"></i>Men ham ko'rdim</button>`}</div></div></div>`; }).join("") || `<p class="pad mut">Yaqin atrofda murojaat yo'q.</p>`}<div style="height:20px"></div></div>${tabs("home")}`);
};

V.home = () => {
  const m = mine(), wait = m.find(r => r.st === "tasdiq"), b = ball(), L = lvl(b), N = nextL(b);
  return scr("", `<div class="body"><div class="hero-a">${sb(true)}<div class="hi"><span class="av">DR</span><div><span>Assalomu alaykum,</span><b>${user.short}</b></div><a class="bell" href="#notif" aria-label="Bildirishnomalar"><i class="ti ti-bell"></i><i class="d"></i></a></div>
<div style="margin-top:18px;display:flex;gap:8px;flex-wrap:wrap;position:relative;z-index:1"><span class="pillg" style="background:rgba(255,255,255,.16)"><i class="ti ti-map-pin"></i>${user.mahalla}</span><span class="pillg" style="background:rgba(255,255,255,.16)"><i class="ti ti-cloud"></i>+4°</span></div></div>
<a class="ballc" href="#wallet"><span class="coin3d"><i class="ti ti-leaf"></i></span><div><b class="n">${num(b)}</b> <span class="lv">Yashil ball</span><div class="bar" style="margin-top:6px"><i style="width:${N ? Math.round((b - L[0]) / (N[0] - L[0]) * 100) : 100}%;background:linear-gradient(90deg,#22c55e,#16a34a)"></i></div><div class="lv" style="margin-top:4px">${L[1]}${N ? " · " + N[1] + " darajasigacha " + num(N[0] - b) : ""}</div></div><i class="ti ti-chevron-right" style="color:#b4bccf;font-size:22px"></i></a>
${(() => { const se = UI.SEASONS[UI.season()]; return `<div class="seasonA"><span class="sic"><i class="ti ${se.ic}"></i></span><div><b>${se.n} mavsumi</b><span>${se.t}</span></div></div>`; })()}
<a class="cta-big" href="#sos"><span class="ic"><i class="ti ti-camera-plus"></i></span><span><b>Muammo haqida xabar berish</b><span>Surat, joylashuv · 60 soniya</span></span><i class="ti ti-arrow-right" style="margin-left:auto;font-size:22px"></i></a>
${wait ? `<div class="sect"><h3>Diqqat</h3></div><a class="alertc" href="#det" data-sel="${wait.id}"><span class="ic" style="background:#16a34a;color:#fff;border-radius:14px"><i class="ti ti-photo-check"></i></span><span><b>${wait.id} bajarildi deb belgilandi</b><span>Keyingi holat suratini ko'rib, natijani tasdiqlang · +${CM[wait.c].b} ball</span></span></a>` : ""}
<div class="sect"><h3>Tezkor xabar</h3><a href="#cat">Barchasi</a></div>
<div class="qgrid">${CATS.slice(0, 8).map(c => `<a class="q" href="#sos" data-pre="${c.id}"><span class="ic" style="color:${c.col}"><i class="ti ${c.ic}"></i></span>${c.n.replace("Vodoprovod: ", "").replace("Elektr simi uzilishi", "Elektr simi").replace("Yo'ldagi chuqurlar", "Yo'l chuqurlari")}</a>`).join("")}</div>
<div class="sect"><h3>Yaqiningizda</h3><a href="#feed">Lenta</a></div>
<a class="minimap" href="#map" style="display:block">${ART.map(S.R.filter(r => r.st !== "hal" || now() - r.t0 < 30 * D), { static: 1, sm: 1, late: STORE.late, view: { lat: HOME.lat - .004, lon: HOME.lon, s: 70 }, mark: HOME, key: "amini" })}<span class="lbl"><i class="ti ti-radar-2" style="color:var(--brand)"></i> 3 km radiusda ${S.R.filter(r => r.st !== "hal" && r.lat && mtr(r, HOME) < 3000).length} ta ochiq murojaat</span></a>
<a class="feedbtn" href="#feed"><span class="ic"><i class="ti ti-users-group"></i></span><span><b>Atrofimdagi murojaatlar</b><span>Qo'shnilaringiz nimani ko'rdi · «Men ham ko'rdim» +5 ball</span></span><i class="ti ti-chevron-right"></i></a>
<div class="sect"><h3>Mening murojaatlarim</h3><a href="#track">${m.length} ta</a></div>
<div class="hlist">${m.map(r => `<a class="hcard" href="#det" data-sel="${r.id}"><div class="photo">${ART.scene(r.c, ["tasdiq", "hal"].includes(r.st), sdi(r), { stamp: false })}</div><div class="in"><div style="display:flex;justify-content:space-between;gap:6px;align-items:center"><span class="xs mut" style="font-weight:700">${esc(r.id)}</span>${tag(r)}</div><b style="margin-top:4px">${CM[r.c].n}</b><div style="margin-top:8px">${prog5(r)}</div></div></a>`).join("")}</div>
<div style="height:24px"></div></div>${tabs("home")}`);
};
V.notif = () => scr("", sb() + hdr("Bildirishnomalar", "home") + `<div class="body">${[
  ["ti-photo-check", "#16a34a", "FF-24194 bajarildi", "Suv ta'minoti va oqova korxonasi keyingi holat suratini yukladi. Natijani tasdiqlang.", "12 daq", 1],
  ["ti-truck", "#8b5cf6", "Brigada yo'lda", "FF-24257 bo'yicha Brigada 2 joyiga chiqdi.", "1 soat", 1],
  ["ti-coin", "#d97706", "+30 Yashil ball", "FF-24180 hal qilindi, ball hisobingizga tushdi.", "2 soat", 0],
  ["ti-radar-2", "#3d5afe", "Jamoatchilik tekshiruvi", "Yaqiningizdagi FF-24117 ni tekshirib bering: +10 ball.", "Kecha", 0],
  ["ti-alarm", "#e11d48", "Muddat o'tdi", "FF-24236 hokimlikka ko'tarildi (2-bosqich).", "Kecha", 0]
].map(([i, c, t, d, w, n]) => `<div class="notif ${n ? "new" : ""}"><span class="ic" style="background:${c}1a;color:${c};border-radius:14px"><i class="ti ${i}"></i></span><div><div style="display:flex;justify-content:space-between;gap:8px"><b>${t}</b><span class="xs mut">${w}</span></div><span class="sm mut">${d}</span></div></div>`).join("")}</div>`);

V.sos = () => scr("", sb() + hdr("Yangi murojaat") + steps(1) + `<div class="body"><div class="pad"><h1 style="font-size:26px;letter-spacing:-.03em">Hozir kimningdir hayoti yoki sog'lig'iga xavf bormi?</h1><p class="mut" style="margin:10px 0 20px">Yong'in, uzilib tushgan tok simi, gaz hidi, bino qulashi yoki jarohat.</p></div>
<div class="big2"><a class="choice danger" href="#emergency"><span class="ic" style="background:#e11d48;color:#fff"><i class="ti ti-urgent"></i></span><span><b>Ha, xavf bor</b><span>Favqulodda xizmat raqamlari</span></span><i class="ti ti-chevron-right" style="margin-left:auto;color:#e11d48;font-size:22px"></i></a>
<a class="choice" href="#${DR.pre ? "cam1" : "cat"}" data-a="nodanger"><span class="ic" style="background:var(--green-50);color:var(--green)"><i class="ti ti-shield-check"></i></span><span><b>Yo'q, xavf yo'q</b><span>Murojaat yuborishni davom ettirish</span></span><i class="ti ti-chevron-right" style="margin-left:auto;color:#b4bccf;font-size:22px"></i></a></div>
<div class="pad" style="margin-top:22px"><div class="box2" style="display:flex;gap:12px;align-items:flex-start"><i class="ti ti-info-circle" style="color:var(--brand);font-size:22px"></i><span class="sm mut">Faol Fuqaro favqulodda xizmatlar o'rnini bosmaydi. Hayotga xavf bo'lsa, avval qo'ng'iroq qiling.</span></div></div></div>`);
V.emergency = () => scr("", sb() + hdr("Favqulodda holat", "sos") + `<div class="body"><div class="sos"><i class="ti ti-urgent" style="font-size:34px"></i><h3>Ariza yozmang, darhol qo'ng'iroq qiling</h3><p style="opacity:.9;font-size:14px">Xavfsiz joyga o'ting va quyidagi raqamlardan biriga qo'ng'iroq qiling.</p></div>
<div class="calls">${[["101", "Yong'in xizmati", "ti-flame"], ["103", "Tez tibbiy yordam", "ti-ambulance"], ["104", "Gaz xizmati", "ti-flame"], ["112", "Yagona xizmat", "ti-phone-call"]].map(([n, l, i]) => `<button class="call" data-a="call" data-v="${n}"><b>${n}</b><span>${l}</span></button>`).join("")}</div>
<div class="tips"><div><i class="ti ti-bolt"></i>Uzilgan tok simiga 8–10 metrdan yaqin bormang, boshqalarni ham uzoqlashtiring.</div><div><i class="ti ti-flame"></i>Gaz hidi bo'lsa chiroq va olov yoqmang, xonani shamollating.</div><div><i class="ti ti-building"></i>Qulagan binoga o'zingiz kirmang, qutqaruvchilarni kuting.</div></div>
<div class="pad" style="margin-top:16px"><p class="xs mut" style="text-align:center">Favqulodda holatlar uchun Yashil ball berilmaydi.</p></div></div><div class="foot"><a class="btn btn-s" href="#cat">Xavf yo'q, boshqa muammo</a></div>`);
V.cat = () => scr("", sb() + hdr("Muammo turi", "sos") + steps(2) + `<div class="body">${SECS.map(x => `<h4 class="csec"><i class="ti ${x.ic}" style="color:${x.col}"></i>${x.n}</h4><div class="cgrid">${CATS.filter(c => c.sec === x.id).map(c => `<a class="cbtn ${DR.c === c.id ? "on" : ""}" href="#cam1" data-c="${c.id}">${ic(c, 42, 14)}<b>${c.n}</b><span>${c.h < 48 ? c.h + " soat" : c.h / 24 + " kun"} · ${c.b} ball</span></a>`).join("")}</div>`).join("")}<h4 class="csec"><i class="ti ti-phone" style="color:#EF4444"></i>Favqulodda</h4><div class="cgrid">${REDIRECT.map(c => `<a class="cbtn red" href="${c.id === "yongin" ? "#emergency" : "#cat"}" data-a="${c.id === "yhq" ? "yhq" : ""}">${ic(c, 42, 14)}<b>${c.n}</b><span>${c.s}</span></a>`).join("")}</div><div style="height:24px"></div></div>`);
const cam = k => {
  const c = CM[DR.c || "oqova"];
  return scr("cam", `<div class="view">${ART.scene(c.id, false, k + 3, { stamp: false })}</div><div class="shade"></div>${sb(true)}<div class="top"><a class="back" href="#${k === 1 ? "cat" : "cam1"}" aria-label="Orqaga"><i class="ti ti-x"></i></a><span class="pillg">${k}/2 · ${k === 1 ? "Umumiy ko'rinish" : "Yaqin ko'rinish"}</span><span class="pillg" style="margin-left:auto"><i class="ti ti-current-location" style="color:#7ef0c4"></i>±6 m</span></div>
<div class="guide"><i></i><i></i><i></i><i></i><div class="scanl"></div></div>
<div class="aibox"><span class="ic" style="background:linear-gradient(135deg,#3d5afe,#7c3aed);color:#fff;width:44px;height:44px;border-radius:14px"><i class="ti ti-sparkles"></i></span><div><b>AI: ${c.n.toLowerCase()} aniqlandi</b><span style="opacity:.8">Aniqlik ${92 + k}% · yuzlar va raqamlar xiralashtiriladi</span></div></div>
<div class="camb">${k === 2 ? `<div class="thumbs"><div class="photo">${ART.scene(c.id, false, 4, { stamp: false })}</div></div>` : `<button class="camsm off" data-a="gal" aria-label="Galereya o'chirilgan"><i class="ti ti-photo-off"></i></button>`}<button class="shut" data-a="shot" aria-label="Suratga olish"><i></i></button><button class="camsm" aria-label="Kamerani almashtirish"><i class="ti ti-camera-rotate"></i></button></div><div class="toast2"></div>`);
};
V.cam1 = () => cam(1); V.cam2 = () => cam(2);
V.loc = () => {
  const c = CM[DR.c || "oqova"], L = DR.loc || HOME, w = where(L);
  const dup = S.R.find(r => r.c === c.id && !["hal", "rad"].includes(r.st) && r.lat && mtr(r, L) < 300);
  DR.dup = dup ? dup.id : null;
  const near = S.R.filter(r => r.st !== "hal" && r.lat && Math.abs(r.lat - L.lat) < .08 && Math.abs(r.lon - L.lon) < .1);
  return scr("", `<div class="mapfull">${ART.map(near, { mark: L, pick: 1, late: STORE.late, view: { lat: L.lat - .0035, lon: L.lon, s: 95 }, key: "aloc" })}<div style="position:absolute;top:0;left:0;right:0;z-index:9;pointer-events:none">${sb()}</div><div class="mapsearch" style="top:56px"><a href="#cam2" aria-label="Orqaga"><i class="ti ti-chevron-left" style="font-size:22px;color:var(--ink)"></i></a><i class="ti ti-pointer"></i>Muammo nuqtasini xaritada bosing</div>
<div class="sheet"><div class="addr">${ic({ col: "#3D5AFE", ic: "ti-map-pin-filled" }, 46)}<div><b style="font-size:15px">${esc(w.dn)}${w.r ? " · " + (w.r === "UZ-TK" ? "Toshkent sh." : FMAP.RM[w.r].sh.replace(" viloyati", "")) : ""}</b><div class="xs mut">GPS ${gps(L)} · aniqlik ±6 m</div></div></div>
${dup ? `<div class="warn"><b><i class="ti ti-copy"></i> Yaqinda shu muammo bor: ${dup.id}</b><span>${ST[dup.st].l} · ${dup.joins} fuqaro qo'shilgan · ${mtr(dup, L)} m</span><div style="display:grid;grid-template-columns:1fr 1fr;gap:8px"><button class="btn btn-p btn-sm" data-a="join">Qo'shilish · +5</button><a class="btn btn-s btn-sm" href="#desc">Bu boshqa muammo</a></div></div>` : `<a class="btn btn-p" href="#desc" style="width:100%;margin-top:14px;min-height:54px;border-radius:16px">Joylashuvni tasdiqlash</a>`}</div></div><div class="toast2"></div>`);
};
V.desc = () => {
  const c = CM[DR.c || "oqova"];
  return scr("", sb() + hdr("Tafsilotlar", "loc") + steps(4) + `<div class="body"><div class="form2">
<div class="box2"><h4>SURATLAR · AI TEKSHIRUVDAN O'TDI</h4><div class="ph3"><div class="photo">${ART.scene(c.id, false, 4, { stamp: false })}</div><div class="photo">${ART.scene(c.id, false, 5, { stamp: false })}</div>${DR.video ? `<div class="photo" style="display:grid;place-items:center;background:#0b1229;color:#fff"><i class="ti ti-player-play-filled" style="font-size:26px"></i><span class="xs" style="position:absolute;bottom:6px">0:24</span></div>` : `<button class="add" data-a="vid"><span><i class="ti ti-video-plus" style="font-size:24px"></i><br>Video<br>+5 ball</span></button>`}</div></div>
<div class="box2"><h4>MUAMMO TAVSIFI</h4><textarea class="ta" id="txt" placeholder="Nima bo'ldi, qachondan beri, kimga xalaqit beryapti?" aria-label="Muammo tavsifi">${esc(DR.txt)}</textarea>${ERR ? `<div class="err2">${ERR}</div>` : ""}<div class="xs mut" style="margin-top:6px">Kamida 15 belgi</div></div>
<div class="box2" style="display:grid;gap:14px"><div class="tog"><span>Video qo'shish <span class="xs mut">(+5 ball)</span></span><button class="sw ${DR.video ? "on" : ""}" data-a="vid" aria-label="Video"></button></div><div class="tog"><span>Ismimni tashkilotga ko'rsatmaslik</span><button class="sw ${DR.anon ? "on" : ""}" data-a="anon" aria-label="Anonim"></button></div></div>
<div class="box2"><h4>YO'NALTIRILADI</h4><div style="display:flex;gap:12px;align-items:center">${ic(c, 46)}<div><b>${c.n}</b><div class="sm mut">${c.o}</div></div></div><div class="ilist" style="margin:12px 0 0;border:0;padding:0"><div><span>Bartaraf etish muddati</span><b>${c.h < 48 ? c.h + " soat" : c.h / 24 + " kun"}</b></div><div><span>Tasdiqdan keyin</span><b style="color:var(--green)">+${c.b + (DR.video ? 5 : 0)} Yashil ball</b></div></div></div>
</div><div style="height:12px"></div></div><div class="foot"><button class="btn btn-p" data-a="send"><i class="ti ti-send"></i>Murojaatni yuborish</button></div>`);
};
V.ok = () => {
  const r = S.R.find(x => x.id === SEL) || mine()[0], c = CM[r.c];
  return scr("okscr", sb(true) + `<div class="body"><div class="okmark"><i class="ti ti-check"></i></div><div style="text-align:center;margin-top:28px" class="pad"><h1 style="font-size:28px">Murojaat qabul qilindi</h1><p style="opacity:.8;margin-top:8px">Raqami <b>${esc(r.id)}</b>. Holat o'zgarsa bildirishnoma keladi.</p></div>
<div class="okcard"><div><span>Mas'ul tashkilot</span><b>${c.o}</b></div><div><span>Muddat</span><b>${fd(STORE.due(r))}</b></div><div><span>AI tekshiruv</span><b>Aniqlik ${r.ai}% · takror yo'q</b></div><div><span>Tasdiqdan keyin</span><b style="color:#86efac">+${c.b + (r.video ? 5 : 0)} Yashil ball</b></div></div></div>
<div class="foot" style="background:none;display:grid;gap:10px"><a class="btn btn-p" href="#det" data-sel="${r.id}">Holatini kuzatish</a><a class="btn btn-g" href="#home" style="min-height:52px;border-radius:18px">Bosh sahifa</a></div>`);
};
V.track = () => {
  const m = mine(), g = { faol: m.filter(r => !["hal", "tasdiq"].includes(r.st)), tasdiq: m.filter(r => r.st === "tasdiq"), hal: m.filter(r => r.st === "hal") };
  return scr("", sb() + `<div class="hdr"><h2 style="font-size:26px">Murojaatlarim</h2><button class="back" aria-label="Filtr"><i class="ti ti-adjustments-horizontal"></i></button></div><div class="seg">${[["faol", "Faol"], ["tasdiq", "Tasdiqlash"], ["hal", "Hal qilingan"]].map(([k, l]) => `<button class="${SEG === k ? "on" : ""}" data-a="seg" data-v="${k}">${l} · ${g[k].length}</button>`).join("")}</div>
<div class="body">${g[SEG].map(r => { const [t, k] = STORE.dueTxt(r); return `<a class="rcard" href="#det" data-sel="${r.id}"><div class="top"><div class="photo">${ART.scene(r.c, ["tasdiq", "hal"].includes(r.st), sdi(r), { stamp: false })}</div><div><div style="display:flex;justify-content:space-between;gap:6px"><span class="xs mut" style="font-weight:700">${esc(r.id)}</span>${tag(r)}</div><b style="margin-top:4px">${CM[r.c].n}</b><span class="xs mut">${esc(r.dist)} · ${ago(r.t0, now())}</span></div></div>${prog5(r)}<div class="meta"><span>${CM[r.c].o}</span><span class="due ${k}" style="font-size:12px"><i class="ti ti-clock"></i> ${t}</span></div></a>`; }).join("") || `<div class="pad" style="text-align:center;padding-top:60px"><i class="ti ti-mood-smile" style="font-size:46px;color:#b4bccf"></i><p class="mut" style="margin-top:8px">Bu bo'limda murojaat yo'q</p></div>`}<div style="height:16px"></div></div>${tabs("track")}`);
};
V.det = () => {
  const r = selR(), c = CM[r.c], after = r.tl.some(e => e.s === "tasdiq");
  const order = ["yangi", "qabul", "ishda", "tasdiq", "hal"], k = { yangi: 0, qabul: 1, qayta: 1, ishda: 2, rejada: 2, tasdiq: 3, hal: 4 }[r.st];
  const icon = { yangi: ["ti-send", "#F59E0B"], qabul: ["ti-inbox", "#3B82F6"], ishda: ["ti-truck", "#8B5CF6"], rejada: ["ti-calendar", "#64748B"], tasdiq: ["ti-photo-check", "#06B6D4"], hal: ["ti-circle-check", "#22C55E"], qayta: ["ti-refresh-alert", "#EF4444"] };
  const [dt, dk] = STORE.dueTxt(r);
  return scr("", sb() + hdr(esc(r.id), "track", `<button class="back" aria-label="Ulashish"><i class="ti ti-share"></i></button>`) + `<div class="body">
<div class="gal"><div class="photo">${ART.scene(r.c, false, sdi(r), { ai: r.ai })}</div>${after ? `<div class="photo">${ART.scene(r.c, true, sdi(r))}</div>` : ""}</div>
<div class="pad" style="margin-top:14px;display:flex;gap:12px;align-items:center">${ic(c, 48, 16)}<div style="flex:1"><b style="font-size:18px">${c.n}</b><div class="xs mut">${esc(r.addr)}</div></div>${tag(r)}</div>
<div class="flow">${["Yuborildi", "Qabul", "Ishda", "Bajarildi", "Tasdiq"].map((l, i) => `<div class="${i <= k ? "on" : ""}"><i class="ti ${["ti-send", "ti-inbox", "ti-truck", "ti-photo-check", "ti-circle-check"][i]}"></i>${l}</div>`).join("")}</div>
${r.st === "tasdiq" ? `<div class="confirm"><h4>Tashkilot ishni bajardi deb belgiladi</h4><p class="sm" style="opacity:.8">Yuqoridagi "keyin" suratini ko'ring. Muammo haqiqatan hal bo'ldimi?</p><div class="acts"><button class="btn btn-ok" data-a="ok"><i class="ti ti-check"></i>Hal bo'ldi</button><button class="btn btn-g" data-a="no"><i class="ti ti-x"></i>Hal bo'lmadi</button></div><p class="xs" style="opacity:.6;margin-top:10px;text-align:center">Tasdiqlasangiz +${c.b + (r.video ? 5 : 0)} Yashil ball · 72 soat ichida javob bering</p></div>` : ""}
<div class="sect"><h3>Ma'lumot</h3></div>
<div class="ilist"><div><span>Mas'ul</span><b style="text-align:right">${c.o}</b></div><div><span>Brigada</span><b>${esc(r.brig)}</b></div><div><span>Muddat</span><b class="due ${dk}">${dt}</b></div><div><span>Qo'shilgan fuqarolar</span><b>${r.joins}</b></div><div><span>Tavsif</span><b style="text-align:right;font-weight:600">${esc(r.txt)}</b></div></div>
<div class="sect"><h3>Tarix</h3></div>
<ul class="tl2">${r.tl.slice().reverse().map(e => { const [i, col] = icon[e.s] || icon.yangi; return `<li><i class="ti ${i}" style="background:${col}"></i><b>${fd(e.t)}</b>${esc(e.n)}</li>`; }).join("")}</ul><div style="height:20px"></div></div>`);
};
V.map = () => {
  const r = S.R.find(x => x.id === MAPSEL) || S.R.filter(x => x.st === "ishda" && x.lat && mtr(x, HOME) < 5000).pop() || S.R.find(x => x.st === "ishda");
  return scr("", `<div class="mapfull">${ART.map(S.R.filter(x => x.st !== "hal" || now() - x.t0 < 30 * D), { sel: r && r.id, late: STORE.late, heat: 1, view: r ? { lat: r.lat - .006, lon: r.lon, s: 60 } : { lat: HOME.lat, lon: HOME.lon, s: 40 }, key: "amap" })}<div style="position:absolute;top:0;left:0;right:0;z-index:9;pointer-events:none">${sb()}</div><div class="mapsearch" style="top:56px"><i class="ti ti-search"></i>Tuman, ko'cha yoki raqam<i class="ti ti-adjustments-horizontal" style="margin-left:auto;color:var(--ink)"></i></div>
<div style="position:absolute;top:118px;left:18px;right:0;z-index:3;display:flex;gap:8px;overflow-x:auto;scrollbar-width:none">${["Hammasi", "Yaqinimda", "Kechikkan", "Hal qilingan"].map((l, i) => `<span class="chip ${i === 0 ? "on" : ""}" style="flex:none;box-shadow:var(--sh-1)">${l}</span>`).join("")}</div>
${r ? `<div class="sheet" style="bottom:0"><div style="display:grid;grid-template-columns:96px minmax(0,1fr);gap:12px"><div class="photo" style="height:86px">${ART.scene(r.c, ["tasdiq", "hal"].includes(r.st), sdi(r), { stamp: false })}</div><div><div style="display:flex;justify-content:space-between;gap:6px"><span class="xs mut" style="font-weight:700">${esc(r.id)}</span>${tag(r)}</div><b style="display:block;margin-top:3px">${CM[r.c].n}</b><span class="xs mut">${esc(r.dist)} · ${r.joins} kishi qo'shilgan</span></div></div><div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:12px"><a class="btn btn-s btn-sm" href="#det" data-sel="${r.id}">Batafsil</a><button class="btn btn-p btn-sm" data-a="metoo" data-id="${r.id}">Men ham ko'rdim · +5</button></div></div>` : ""}</div>${tabs("map")}`);
};
/* ---------- Yashil ball, imtiyozlar, kuponlar, yutuqlar ---------- */
let RCAT = "all", RWSEL = null, VSEL = null, CONF = false, HSEG = "all", VSEG = "faol";
const RM = Object.fromEntries(REWARDS.map(w => [w.id, w]));
const lvi = b => LEVELS.findIndex(l => l === lvl(b));
const disc = b => [0, 0, .1, .2][lvi(b)] || 0;
const price = w => Math.round(w.p * (1 - disc(ball())) / 5) * 5;
try { const x = sessionStorage.getItem("ff-rw"); if (x) { RWSEL = x; sessionStorage.removeItem("ff-rw"); } } catch (e) {}
const vouchers = () => (S.U.v = S.U.v || [{ id: "v1", rw: "t1", code: "FF-T7QK-9MXD", t: now() - 3 * D, exp: now() + 57 * D, used: 0 }, { id: "v2", rw: "e1", code: "FF-E2HB-4RWN", t: now() - 40 * D, exp: now() + 20 * D, used: now() - 30 * D }]);
const vcode = () => "FF-" + Array.from({ length: 8 }, () => "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"[Math.floor(Math.random() * 32)]).join("").replace(/(.{4})/, "$1-");
const bprog = b => { const st = Object.assign({}, user.stats, { ball: ball() }); return Math.min(1, (st[b.k] || 0) / b.g); };
const wtile = (w, sz = 54) => `<span class="wt" style="--c:${w.col};width:${sz}px;height:${sz}px"><i class="ti ${w.ic}"></i></span>`;
const left = d => d <= 0 ? "muddati tugagan" : d < D ? Math.ceil(d / H) + " soat qoldi" : Math.ceil(d / D) + " kun qoldi";
V.wallet = () => {
  const b = ball(), L = lvl(b), N = nextL(b), li = lvi(b), vs = vouchers().filter(v => !v.used && v.exp > now());
  const month = Math.min(300, user.month + S.U.hist.filter(h => h.t > now() - 2 * H && h.v > 0).reduce((a, h) => a + h.v, 0));
  const chk = S.R.find(r => r.st === "hal" && !r.mine && !r.chk), earned = BADGES.filter(x => bprog(x) >= 1).length;
  const aff = REWARDS.filter(w => price(w) <= b).sort((x, y) => (y.hot || 0) - (x.hot || 0) || y.p - x.p).slice(0, 6);
  const H2 = [...S.U.hist].sort((a, c) => c.t - a.t).filter(h => HSEG === "all" || (HSEG === "in" ? h.v > 0 : h.v < 0)).slice(0, 8);
  return scr("", sb() + hdr("Yashil ball", "home", `<a class="back" href="#badges" aria-label="Yutuqlar"><i class="ti ti-award"></i></a>`) + `<div class="body">
<div class="wcard2"><div class="wt1"><span>Balans</span><span class="pillg"><i class="ti ti-shield-star"></i>${L[1]}</span></div>
<div class="wbal"><span class="coin3d sm"><i class="ti ti-leaf"></i></span><b data-n="${b}">${num(b)}</b><span>ball</span></div>
<div class="wlv"><div class="bar"><i style="width:${N ? Math.round((b - L[0]) / (N[0] - L[0]) * 100) : 100}%"></i></div><span>${N ? `«${N[1]}» darajasigacha <b>${num(N[0] - b)}</b> ball · ${LPERKS[li + 1][0].toLowerCase()}` : "Eng yuqori daraja"}</span></div>
<div class="wact">${[["#rewards", "ti-gift", "Imtiyozlar", REWARDS.length], ["#vouchers", "ti-ticket", "Kuponlarim", vs.length], ["#badges", "ti-award", "Yutuqlar", earned + "/" + BADGES.length], ["#reward", "ti-heart-handshake", "Xayriya", ""]].map(([h, ic, l, n], i) => `<a href="${h}"${i === 3 ? ' data-rw="x1"' : ""}><span><i class="ti ${ic}"></i>${n !== "" ? `<em>${n}</em>` : ""}</span>${l}</a>`).join("")}</div></div>
<div class="wst"><div><b>${num(user.earned)}</b><span>jami olingan</span></div><div><b>${num(user.spent + (user.ball - b > 0 ? user.ball - b : 0))}</b><span>sarflangan</span></div><div><b>${month}<small>/300</small></b><span>bu oy</span></div></div>
${aff.length ? `<div class="sect"><h3>Ballingiz yetadi</h3><a href="#rewards">Barchasi</a></div><div class="hscroll">${aff.map(w => `<a class="rwc" href="#reward" data-rw="${w.id}">${wtile(w, 46)}<b>${w.n}</b><span class="pp"><i class="ti ti-leaf"></i>${num(price(w))}</span></a>`).join("")}</div>` : ""}
${chk ? `<div class="sect"><h3>Vazifa</h3></div><div class="task"><span class="ic" style="background:var(--brand);color:#fff;border-radius:14px"><i class="ti ti-radar-2"></i></span><div><b style="font-size:14px">Jamoatchilik tekshiruvi · +10</b><div class="xs mut">${chk.id} · ${CM[chk.c].n.toLowerCase()} · 400 m</div><div style="display:flex;gap:8px;margin-top:8px"><button class="btn btn-p btn-sm" data-a="chk" data-id="${chk.id}">Hal bo'lgan</button><button class="btn btn-s btn-sm" data-a="chkno" data-id="${chk.id}">Hal bo'lmagan</button></div></div></div>` : ""}
<div class="sect"><h3>Ball qanday yig'iladi</h3></div>
<div class="earn">${[["ti-circle-check", "Hal bo'lgan murojaat", "+15–30", "#16a34a"], ["ti-video", "Video bilan yuborish", "+5", "#7c3aed"], ["ti-eye-check", "«Men ham ko'rdim»", "+5", "#db2777"], ["ti-radar-2", "Jamoatchilik tekshiruvi", "+10", "#0891b2"], ["ti-alert-octagon", "Atayin yolg'on axborot", "−100", "#e11d48"]].map(([ic, l, v, c]) => `<div><span class="ic" style="background:${c}1a;color:${c}"><i class="ti ${ic}"></i></span><span>${l}</span><b style="color:${v[0] === "−" ? "var(--red)" : "var(--green)"}">${v}</b></div>`).join("")}</div>
<div class="sect"><h3>Tarix</h3></div><div class="seg sm">${[["all", "Hammasi"], ["in", "Olingan"], ["out", "Sarflangan"]].map(([k, l]) => `<button class="${HSEG === k ? "on" : ""}" data-a="hseg" data-v="${k}">${l}</button>`).join("")}</div>
<div class="ilist">${H2.map(h => `<div><span style="color:var(--ink);font-weight:600">${esc(h.d)}<br><span class="xs mut" style="font-weight:500">${ago(h.t, now())}</span></span><b style="color:${h.v > 0 ? "var(--green)" : "var(--red)"}">${h.v > 0 ? "+" : ""}${h.v}</b></div>`).join("") || `<div><span class="mut">Hali yo'q</span></div>`}</div>
<p class="xs mut pad" style="margin-top:12px">Ball pul emas, boshqaga o'tkazilmaydi, 12 oy amal qiladi. Hamkorlar va imtiyozlar namunaviy.</p><div style="height:20px"></div></div>`);
};
V.rewards = () => {
  const b = ball(), L = REWARDS.filter(w => RCAT === "all" || w.cat === RCAT), hot = REWARDS.find(w => w.hot && price(w) <= b) || REWARDS[0];
  return scr("", sb() + hdr("Imtiyozlar", "wallet", `<a class="balp" href="#wallet"><i class="ti ti-leaf"></i>${num(b)}</a>`) + `<div class="body">
<div class="hscroll chips2">${RCATS.map(([k, l, ic]) => `<button class="chip ${RCAT === k ? "on" : ""}" data-a="rcat" data-v="${k}"><i class="ti ${ic}"></i>${l}</button>`).join("")}</div>
${RCAT === "all" ? `<a class="rhero" href="#reward" data-rw="${hot.id}" style="--c:${hot.col}"><div><span class="pillg"><i class="ti ti-flame"></i>Mavsum taklifi</span><h3>${hot.n}</h3><p>${hot.s}</p><span class="pp big"><i class="ti ti-leaf"></i>${num(price(hot))} ball</span></div><i class="ti ${hot.ic} bgic"></i></a>` : ""}
${disc(b) ? `<div class="dnote"><i class="ti ti-discount-2"></i>«${lvl(b)[1]}» darajasi: barcha imtiyozlar ${disc(b) * 100}% arzon</div>` : `<div class="dnote"><i class="ti ti-discount-2"></i>«Mahalla posboni» darajasida imtiyozlar 10% arzonlashadi</div>`}
<div class="rgrid">${L.map(w => { const pr = price(w), ok = b >= pr; return `<a class="rgc${ok ? "" : " lk"}" href="#reward" data-rw="${w.id}">${wtile(w)}<b>${w.n}</b><span class="xs mut">${w.s}</span><div class="rft"><span class="pp"><i class="ti ti-leaf"></i>${num(pr)}</span>${ok ? `<span class="go"><i class="ti ti-arrow-right"></i></span>` : ""}</div>${ok ? "" : `<div class="need"><div class="bar"><i style="width:${Math.round(b / pr * 100)}%"></i></div><span>yana ${num(pr - b)} ball</span></div>`}</a>`; }).join("")}</div>
<p class="xs mut pad" style="margin:14px 0 24px">Hamkorlar namunaviy · kommunal chegirmalar hokimlik va korxonalar bilan kelishuvdan keyin ishlaydi.</p></div>${tabs("profile")}`);
};
V.reward = () => {
  const w = RM[RWSEL] || REWARDS[0], b = ball(), pr = price(w), ok = b >= pr;
  return scr("", sb() + hdr(w.gift ? "Xayriya" : "Imtiyoz", "rewards") + `<div class="body">
<div class="rbig" style="--c:${w.col}"><i class="ti ${w.ic}"></i><span class="pillg">${w.tag}</span></div>
<div class="pad" style="margin-top:16px"><h1 style="font-size:24px;letter-spacing:-.02em">${w.n}</h1><p class="mut" style="margin-top:6px">${w.s}</p>
<div class="pricebox"><div><span class="xs mut">Narxi</span><b><i class="ti ti-leaf"></i>${num(pr)} ball</b>${pr < w.p ? `<s class="xs mut">${num(w.p)}</s>` : ""}</div><div><span class="xs mut">Balans</span><b>${num(b)}</b></div><div><span class="xs mut">Qoladi</span><b style="color:${ok ? "var(--ink)" : "var(--red)"}">${ok ? num(b - pr) : "—"}</b></div></div></div>
<div class="ilist" style="margin-top:14px">${w.gift ? "" : `<div><span>Amal qilish</span><b>${w.val} kun</b></div>`}<div><span>Cheklov</span><b>${w.lim}</b></div><div><span>Qanday foydalaniladi</span><b style="text-align:right;font-weight:600;max-width:200px">${w.how}</b></div></div>
${ok ? "" : `<div class="pad"><div class="needbig"><i class="ti ti-target-arrow"></i><span>Yana <b>${num(pr - b)} ball</b> kerak. Har bir hal bo'lgan murojaat 15–30 ball beradi.</span></div></div>`}
<div style="height:110px"></div></div>
<div class="foot"><button class="btn ${ok ? "btn-p" : "btn-s"}" data-a="rwbuy" ${ok ? "" : "disabled"} style="width:100%;min-height:56px;border-radius:18px"><i class="ti ${w.gift ? "ti-heart" : "ti-gift"}"></i>${w.gift ? "Xayriya qilish" : "Almashtirish"} · ${num(pr)} ball</button></div>
${CONF ? `<div class="sheetbg" data-a="rwno"></div><div class="csheet"><i class="grab"></i><h3>${w.gift ? "Xayriyani tasdiqlang" : "Almashtirishni tasdiqlang"}</h3><div class="cs1">${wtile(w, 48)}<div><b>${w.n}</b><span class="xs mut">${w.gift ? "Ball jamg'armaga o'tadi" : w.val + " kun amal qiladigan kupon"}</span></div></div>
<div class="cs2"><span>Balans</span><b>${num(b)} → ${num(b - pr)}</b></div><button class="btn btn-p" data-a="rwok" style="width:100%;min-height:54px;border-radius:16px">Tasdiqlash</button><button class="btn btn-s" data-a="rwno" style="width:100%;margin-top:8px">Bekor qilish</button></div>` : ""}`);
};
V.vouchers = () => {
  const vs = vouchers(), act = vs.filter(v => !v.used && v.exp > now()), old = vs.filter(v => v.used || v.exp <= now()), L = VSEG === "faol" ? act : old;
  return scr("", sb() + hdr("Kuponlarim", "wallet") + `<div class="seg">${[["faol", "Faol · " + act.length], ["old", "Ishlatilgan · " + old.length]].map(([k, l]) => `<button class="${VSEG === k ? "on" : ""}" data-a="vseg" data-v="${k}">${l}</button>`).join("")}</div><div class="body">
${L.map(v => { const w = RM[v.rw]; return `<a class="vcard${v.used ? " used" : ""}" href="#voucher" data-vv="${v.id}" style="--c:${w.col}"><div class="vl">${wtile(w, 46)}</div><div class="vm"><b>${w.n}</b><span class="xs mut">${v.used ? "Ishlatildi · " + ART.fday(v.used) : left(v.exp - now())}</span><code>${v.code}</code></div><div class="vr">${v.used ? `<i class="ti ti-circle-check"></i>` : `<i class="ti ti-qrcode"></i><span>QR</span>`}</div></a>`; }).join("") || `<div class="empty"><i class="ti ti-ticket"></i><b>${VSEG === "faol" ? "Faol kupon yo'q" : "Hali ishlatilmagan"}</b><a class="btn btn-p btn-sm" href="#rewards">Imtiyozlarni ko'rish</a></div>`}
<div style="height:20px"></div></div>${tabs("profile")}`);
};
V.voucher = () => {
  const v = vouchers().find(x => x.id === VSEL) || vouchers()[0], w = RM[v.rw];
  if (w.gift) return scr("vscr", sb(true) + `<div class="hdr light"><a class="back" href="#wallet" aria-label="Orqaga"><i class="ti ti-chevron-left"></i></a><h2>Rahmat!</h2></div><div class="body"><div class="gift"><span><i class="ti ti-heart-handshake"></i></span><h2>${num(w.p)} ball mahallangiz uchun</h2><p>${w.n}. Jamg'arma hisoboti ilovada e'lon qilinadi.</p><div class="gbar"><span>Jamg'arma hisobotini «Yashil ball → Xayriya» bo'limida kuzatasiz.</span></div><a class="btn btn-g" href="#wallet" style="margin-top:22px">Yashil ballga qaytish</a></div></div>`);
  return scr("vscr", sb(true) + `<div class="hdr light"><a class="back" href="#vouchers" aria-label="Orqaga"><i class="ti ti-chevron-left"></i></a><h2>Kupon</h2></div><div class="body"><div class="vbig" style="--c:${w.col}">
<div class="vh">${wtile(w, 44)}<div><b>${w.n}</b><span>${v.used ? "Ishlatilgan" : left(v.exp - now())}</span></div></div>
<div class="qrw${v.used ? " used" : ""}">${ART.qr(v.code, 210)}${v.used ? `<span class="stampu">ISHLATILGAN</span>` : ""}</div>
<div class="vc"><code>${v.code}</code><button class="iconb" data-a="vcopy" data-v="${v.code}" aria-label="Kodni nusxalash"><i class="ti ti-copy"></i></button></div>
<p class="vhow"><i class="ti ti-info-circle"></i>${w.how}</p>
<div class="vcut"><i></i><i></i></div>
<div class="vfoot"><span><i class="ti ti-sun-high"></i>Skanerlashda ekran yorqinligini oshiring</span><span><i class="ti ti-calendar"></i>${ART.fday(v.exp)} gacha</span></div></div>
${v.used ? "" : `<button class="btn btn-g" data-a="vuse" data-v="${v.id}" style="width:calc(100% - 36px);margin:16px 18px 0">Ishlatildi deb belgilash (demo)</button>`}<div style="height:24px"></div></div>`);
};
V.badges = () => {
  const b = ball(), li = lvi(b), N = nextL(b), got = BADGES.filter(x => bprog(x) >= 1);
  return scr("", sb() + hdr("Yutuqlar", "wallet") + `<div class="body">
<div class="bhero"><div class="bring">${ART.ring(Math.round(got.length / BADGES.length * 100), "#22c55e", 84)}</div><div><b>${got.length} / ${BADGES.length} nishon</b><span>${user.solved} ta hal bo'lgan murojaat · reyting #${user.rank}</span></div></div>
<div class="sect"><h3>Darajalar va imtiyozlar</h3></div>
<div class="ladder">${LEVELS.map(([t, n], i) => `<div class="lstep ${i < li ? "done" : i === li ? "cur" : ""}"><span class="ln"><i class="ti ${i < li ? "ti-check" : i === li ? "ti-map-pin-filled" : "ti-lock"}"></i></span><div><div class="lt"><b>${n}</b><span>${num(t)}+ ball</span></div>${i === li && N ? `<div class="bar" style="margin:6px 0 4px"><i style="width:${Math.round((b - t) / (N[0] - t) * 100)}%"></i></div>` : ""}<ul>${LPERKS[i].map(p => `<li>${p}</li>`).join("")}</ul></div></div>`).join("")}</div>
<div class="fair"><i class="ti ti-scale"></i><span>Daraja murojaat ko'rib chiqilishida <b>ustuvorlik bermaydi</b> — har bir murojaat teng muddatda ko'riladi.</span></div>
<div class="sect"><h3>Nishonlar</h3></div>
<div class="bgrid">${BADGES.map(x => { const p = bprog(x), st = Object.assign({}, user.stats, { ball: b }); return `<div class="bdg ${p >= 1 ? "on" : ""}" style="--c:${x.col}"><span class="bi"><i class="ti ${p >= 1 ? x.ic : "ti-lock"}"></i></span><b>${x.n}</b><span class="xs mut">${x.s}</span>${p >= 1 ? `<span class="ok"><i class="ti ti-check"></i>Olingan</span>` : `<div class="bar"><i style="width:${Math.round(p * 100)}%"></i></div><span class="xs mut">${num(st[x.k] || 0)} / ${num(x.g)}</span>`}</div>`; }).join("")}</div>
<div style="height:24px"></div></div>${tabs("profile")}`);
};
V.profile = () => {
  const b = ball(), L = lvl(b);
  const BD = BADGES.slice(0, 8).map(x => [x.ic, x.n, x.col, bprog(x) < 1]);
  return scr("", sb() + `<div class="hdr"><h2 style="font-size:26px">Profil</h2><button class="back" aria-label="Sozlamalar"><i class="ti ti-settings"></i></button></div><div class="body">
<div class="pcard"><div class="pav">DR<i class="ti ti-check b"></i></div><h3 style="font-size:20px;margin-top:14px">${user.name}</h3><p class="sm mut">${user.mahalla}</p><div style="display:flex;gap:6px;justify-content:center;margin-top:10px"><span class="tag t-green"><i class="ti ti-leaf"></i>${L[1]}</span><span class="tag nodot t-blue">OneID tasdiqlangan</span></div>
<div class="st3"><div><b>${user.reports}</b><span>murojaat</span></div><div><b>${user.solved}</b><span>hal bo'lgan</span></div><div><b>#${user.rank}</b><span>reyting</span></div></div></div>
<a class="pwal" href="#wallet"><span class="coin3d sm"><i class="ti ti-leaf"></i></span><div><b>${num(b)} Yashil ball</b><span class="xs mut">${vouchers().filter(v => !v.used && v.exp > now()).length} ta faol kupon · imtiyozlar</span></div><i class="ti ti-chevron-right"></i></a>
<div class="sect"><h3>Yutuqlar</h3><a href="#badges">${BADGES.filter(x => bprog(x) >= 1).length} / ${BADGES.length}</a></div>
<div class="badges">${BD.map(([i, l, c, lk]) => `<div class="badge ${lk ? "lock" : ""}"><span class="ic" style="background:${c}"><i class="ti ${lk ? "ti-lock" : i}"></i></span>${l}</div>`).join("")}</div>
<div class="sect"><h3>Sozlamalar</h3></div>
<div class="menu"><a href="#notif"><i class="ti ti-bell"></i>Bildirishnomalar<i class="ti ti-chevron-right"></i></a><a><i class="ti ti-language"></i>Til: O'zbekcha<i class="ti ti-chevron-right"></i></a><a href="index.html#nizom" target="_top"><i class="ti ti-file-certificate"></i>Nizom va shartlar<i class="ti ti-chevron-right"></i></a><a href="index.html#qonunchilik" target="_top"><i class="ti ti-lock"></i>Maxfiylik<i class="ti ti-chevron-right"></i></a><a><i class="ti ti-brand-telegram"></i>Telegram bot<i class="ti ti-chevron-right"></i></a><a href="#login" style="color:var(--red)"><i class="ti ti-logout" style="color:var(--red)"></i>Chiqish</a></div><div style="height:20px"></div></div>${tabs("profile")}`);
};

/* ---------- tashqi ko'rinish (veb-sahifa va vitrina uchun) ---------- */
window.FFAPP = { render: k => { const keep = DR; DR = SAMPLE(); S = STORE.get(); const h = (V[k] || V.home)(); DR = keep; return h; } };
if (HOST) {
/* ---------- router ---------- */
const LIST = [["splash", "Splash", "ti-sparkles"], ["login", "Kirish", "ti-login-2"], ["tg", "Telegram tasdiq", "ti-brand-telegram"], ["oneid", "OneID orqali", "ti-id-badge-2"], ["feed", "Atrofimdagi murojaatlar", "ti-users-group"], ["home", "Bosh ekran", "ti-smart-home"], ["sos", "Xavf tekshiruvi", "ti-urgent"], ["emergency", "Favqulodda raqamlar", "ti-phone-call"], ["cat", "Toifa tanlash", "ti-category"], ["cam1", "Kamera va AI", "ti-camera"], ["loc", "Joylashuv", "ti-map-pin"], ["desc", "Tafsilot va yuborish", "ti-send"], ["ok", "Qabul qilindi", "ti-circle-check"], ["track", "Murojaatlarim", "ti-clipboard-list"], ["det", "Holat va tasdiqlash", "ti-photo-check"], ["map", "Xarita", "ti-map-2"], ["wallet", "Yashil ball", "ti-leaf"], ["rewards", "Imtiyozlar katalogi", "ti-gift"], ["reward", "Imtiyozni olish", "ti-discount-check"], ["vouchers", "Kuponlarim", "ti-ticket"], ["voucher", "Kupon QR kodi", "ti-qrcode"], ["badges", "Yutuqlar va darajalar", "ti-award"], ["profile", "Profil va yutuqlar", "ti-user-circle"], ["notif", "Bildirishnomalar", "ti-bell"]];
function route() {
  let h = location.hash.slice(1) || (EMB ? "home" : "splash");
  if (h === "vitrina" && !EMB) { $("stage").hidden = true; $("vit").hidden = false; vitrina(); window.scrollTo(0, 0); return; }
  $("stage").hidden = false; $("vit").hidden = true;
  if (!V[h]) h = "home";
  if (["cam1", "cam2", "loc", "desc"].includes(h) && !DR.c) DR.c = DR.pre || "oqova";
  if (h === "loc" && !DR.loc) DR.loc = { lat: 41.3482, lon: 69.2851 };
  if (h === "tg" && !EMB && !TGOK) setTimeout(() => { const f = document.querySelector("#otpA input"); f && f.focus(); }, 80);
  $("app").innerHTML = V[h]();
  $("rside").innerHTML = `<h4>EKRANLAR</h4>` + LIST.map(([k, l, i]) => `<a href="#${k}" class="${k === h ? "on" : ""}"><i class="ti ${i}"></i>${l}</a>`).join("");
  if (h === "splash" && !EMB) { clearTimeout(route.t); route.t = setTimeout(() => { if (location.hash.slice(1) === "splash" || !location.hash) location.hash = "login"; }, 2200); }
}
function vitrina() {
  const g = $("vgrid"); if (g.dataset.on) return; g.dataset.on = 1;
  g.innerHTML = LIST.map(([k, l], i) => `<div class="vcell" data-go="${k}" style="cursor:pointer"><div class="vphone"><div class="scr"><div class="app" style="position:absolute;left:0;top:0;width:390px;height:844px;border-radius:0;transform:scale(${236 / 390});transform-origin:0 0;pointer-events:none">${FFAPP.render(k)}</div></div></div><b>${String(i + 1).padStart(2, "0")} · ${l}</b></div>`).join("");
}
function fitDevice() { if (EMB) return; const d = $("device"); if (innerWidth <= 480) { d.style.transform = ""; return; } const s = Math.min(1, (innerHeight - 40) / 868); d.style.transform = `scale(${s})`; d.style.marginBottom = `${-868 * (1 - s)}px`; }
addEventListener("resize", fitDevice); fitDevice();
addEventListener("hashchange", route);
addEventListener("ff:sync", () => { S = STORE.get(); route(); });

/* ---------- hodisalar ---------- */
function award(d, v) { S.U.ball += v; S.U.hist.push({ t: now(), d, v }); STORE.save(); }
document.addEventListener("click", e => {
  const vg = e.target.closest("[data-go]"); if (vg) { location.hash = vg.dataset.go; return; }
  const el = e.target.closest("[data-sel],[data-pre],[data-c],[data-a],[data-rw],[data-vv]"); if (!el) return;
  if (el.dataset.sel) SEL = el.dataset.sel;
  if (el.dataset.rw) { RWSEL = el.dataset.rw; CONF = false; }
  if (el.dataset.vv) VSEL = el.dataset.vv;
  if (el.dataset.pre) { DR = { c: el.dataset.pre, pre: el.dataset.pre, loc: null, p: 0, video: false, txt: "", anon: true }; }
  if (el.dataset.c) { DR.c = el.dataset.c; }
  const a = el.dataset.a; if (!a) return;
  const r = el.dataset.id && S.R.find(x => x.id === el.dataset.id);
  if (a === "nodanger" && !DR.pre) DR = { c: null, pre: null, loc: null, p: 0, video: false, txt: "", anon: true };
  if (a === "call") { toast("Qo'ng'iroq: " + el.dataset.v + " (demo)", "ti-phone"); }
  if (a === "yhq") { e.preventDefault(); toast("YHQ buzilishi: dyhxx.ejarima.uz ga yo'naltirildi", "ti-car"); }
  if (a === "gal") toast("Galereya o'chirilgan: faqat jonli kamera", "ti-photo-off");
  if (a === "shot") { DR.p++; location.hash = DR.p >= 2 || location.hash === "#cam2" ? "loc" : "cam2"; }
  if (a === "join") { const d = S.R.find(x => x.id === DR.dup); if (d) { d.joins++; STORE.save(); SEL = d.id; toast("Siz " + d.id + " ga qo'shildingiz", "ti-users"); setTimeout(() => location.hash = "det", 700); } }
  if (a === "vid") { DR.txt = ($("txt") || {}).value ?? DR.txt; DR.video = !DR.video; route(); }
  if (a === "anon") { DR.txt = ($("txt") || {}).value ?? DR.txt; DR.anon = !DR.anon; route(); }
  if (a === "send") {
    const t = ($("txt").value || "").trim(); DR.txt = t;
    if (t.length < 15) { ERR = "Muammoni batafsilroq yozing (kamida 15 belgi)."; route(); return; }
    ERR = ""; const c = CM[DR.c], id = "FF-" + (110000 + S.R.length), L = DR.loc || HOME, t0 = now(), w = where(L);
    S.R.push({ id, c: c.id, st: "yangi", t0, lat: L.lat, lon: L.lon, reg: w.r, dis: w.d, dist: w.dn, addr: w.dn + " · " + gps(L), txt: t, joins: 0, video: DR.video, mine: true, plan: null, brig: "—", ai: 94, tl: [{ t: t0, s: "yangi", n: "Fuqaro yubordi · AI tasnifladi (" + c.n.toLowerCase() + ")" }] });
    STORE.save(); SEL = id; DR = { c: null, pre: null, loc: null, p: 0, video: false, txt: "", anon: true }; location.hash = "ok";
  }
  if (a === "seg") { SEG = el.dataset.v; route(); }
  if (a === "otpgo") otpSubmit([...document.querySelectorAll("#otpA input")].map(x => x.value).join(""));
  if (a === "tgstart" && !EMB) { TGOK = false; TGERR = ""; }
  if (a === "pin") { MAPSEL = el.dataset.id; if (location.hash === "#map") route(); }
  const R = selR();
  if (a === "ok") { const c = CM[R.c], v = c.b + (R.video ? 5 : 0); STORE.push(R, "hal", "Fuqaro tasdiqladi · +" + v + " Yashil ball"); award(R.id + " hal qilindi · " + c.n.toLowerCase(), v); route(); toast("+" + v + " Yashil ball hisobingizga tushdi", "ti-leaf"); }
  if (a === "no") { STORE.push(R, "qayta", "Fuqaro rad etdi: muammo saqlanib qolgan"); route(); toast("Murojaat qayta ochildi, tashkilot reytingiga yozildi", "ti-refresh-alert"); }
  if (a === "metoo" && r) { r.joins++; STORE.save(); route(); toast("Qo'shildingiz: hal bo'lganda +5 ball", "ti-users"); }
  if (a === "chk" && r) { r.mine = r.mine; r.tl.push({ t: now(), s: "hal", n: "Jamoatchilik tekshiruvi: tasdiqlandi" }); r.chk = 1; award("Jamoatchilik tekshiruvi " + r.id, 10); route(); toast("+10 Yashil ball", "ti-leaf"); }
  if (a === "chkno" && r) { STORE.push(r, "qayta", "Jamoatchilik tekshiruvi: muammo saqlanib qolgan"); award("Jamoatchilik tekshiruvi " + r.id, 10); route(); toast("Murojaat qayta ochildi · +10 ball", "ti-refresh-alert"); }
  if (a === "hseg") { HSEG = el.dataset.v; route(); }
  if (a === "rcat") { RCAT = el.dataset.v; route(); }
  if (a === "vseg") { VSEG = el.dataset.v; route(); }
  if (a === "rwbuy") { CONF = true; route(); }
  if (a === "rwno") { CONF = false; route(); }
  if (a === "rwok") { const w = RM[RWSEL] || REWARDS[0], pr = price(w); CONF = false; if (ball() < pr) { route(); return; }
    award((w.gift ? "Xayriya: " : "Imtiyoz: ") + w.n, -pr); const v = { id: "v" + now(), rw: w.id, code: vcode(), t: now(), exp: now() + (w.val || 0) * D, used: w.gift ? now() : 0 };
    vouchers().unshift(v); STORE.save(); VSEL = v.id; location.hash = "voucher"; setTimeout(() => toast(w.gift ? "Rahmat! Ball jamg'armaga o'tdi" : "Kupon tayyor: " + v.code, w.gift ? "ti-heart" : "ti-ticket"), 300); }
  if (a === "vuse") { const v = vouchers().find(x => x.id === el.dataset.v); if (v) { v.used = now(); STORE.save(); route(); toast("Kupon ishlatildi", "ti-circle-check"); } }
  if (a === "vcopy") { navigator.clipboard?.writeText(el.dataset.v).then(() => toast("Kod nusxalandi", "ti-copy")).catch(() => toast("Kod: " + el.dataset.v, "ti-copy")); }
});
document.addEventListener("input", e => { if (e.target.id === "txt") { DR.txt = e.target.value; if (ERR && DR.txt.length >= 15) { ERR = ""; } } });
addEventListener("fm:pick", e => { if (location.hash !== "#loc") return; DR.loc = { lat: e.detail.lat, lon: e.detail.lon }; route(); });
route();
}
}
if (document.getElementById("uibtnA")) { const f = () => document.getElementById("uibtnA").innerHTML = UI.button("btn btn-g"); f(); addEventListener("ff:ui", f); }
