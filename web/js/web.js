{
const { CATS, SECS, REDIRECT, CM, ORGS, ST, REWARDS, RCATS, BADGES, LEVELS, LPERKS, LAWS, H, D } = FF;
const { esc, fd, fday, ago, num } = ART;
const $ = id => document.getElementById(id);
let S = STORE.get();
const now = () => Date.now();
const LIVE = () => STORE.live();
const tag = r => { const l = STORE.late(r), s = ST[r.st]; return `<span class="tag ${l ? "t-red" : "t-" + s.c}">${l ? "Muddati o'tgan" : s.l}</span>`; };
const toast = (m, ic = "ti-circle-check") => { const t = $("toast"); t.innerHTML = `<i class="ti ${ic}" style="color:#7ef0c4;font-size:20px"></i>${esc(m)}`; t.classList.add("on"); clearTimeout(toast.k); toast.k = setTimeout(() => t.classList.remove("on"), 3000); };
const catIc = (c, sz = 40) => `<span class="ic" style="width:${sz}px;height:${sz}px;background:${c.col}18;color:${c.col}"><i class="ti ${c.ic}"></i></span>`;
const dueChip = r => { const [t, k] = STORE.dueTxt(r); return `<span class="due ${k}"><i class="ti ${k === "late" ? "ti-alarm" : "ti-clock"}"></i>${t}</span>`; };
const hrs = h => h < 48 ? h + " soat" : h / 24 + " kun";
const pic = (r, after, o = {}) => ART.scene(r.c, after, (+String(r.id).slice(-3)) | 0, Object.assign(after ? (r.pa ? { src: r.pa } : {}) : (r.p1 ? { src: r.p1 } : {}), o));
const hasAfter = r => r.live ? !!r.pa : (["tasdiq", "hal"].includes(r.st) || r.tl.some(e => e.s === "tasdiq"));
const MON = ["yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentabr", "oktabr", "noyabr", "dekabr"];
const today = () => { const d = new Date(); return d.getDate() + "-" + MON[d.getMonth()] + ", " + d.getFullYear(); };
const C = { get br() { return ART.cssv("--brand") || "#3D5AFE"; } };

document.querySelectorAll("[data-brand]").forEach(e => e.innerHTML = ART.brand(38, e.dataset.brand));
$("uibtn1").innerHTML = UI.button();

/* ================= HUDUD VA DAVR FILTRI ================= */
const RM = FMAP.RM, DM = FMAP.DM;
const PER = [["1", "Bugun"], ["7", "7 kun"], ["30", "30 kun"], ["90", "3 oy"], ["365", "12 oy"], ["yil", "Bu yil"], ["qish", "Qish"], ["bahor", "Bahor"], ["yoz", "Yoz"], ["kuz", "Kuz"], ["all", "Butun davr"]];
let G = (() => { try { return Object.assign({ reg: null, dis: null, per: "30", from: null, to: null }, JSON.parse(localStorage.getItem("ff-filt")) || {}); } catch (e) { return { reg: null, dis: null, per: "30" }; } })();
const saveG = () => { try { localStorage.setItem("ff-filt", JSON.stringify(G)); } catch (e) {} };
function range(g = G) {
  const n = now(), d = new Date(n), y = d.getFullYear(), m = d.getMonth();
  if (g.per === "custom" && g.from) return [new Date(g.from + "T00:00").getTime(), g.to ? new Date(g.to + "T23:59:59").getTime() : n];
  if (/^\d+$/.test(g.per)) return [g.per === "1" ? new Date(y, m, d.getDate()).getTime() : n - g.per * D, n];
  if (g.per === "yil") return [new Date(y, 0, 1).getTime(), n];
  const S0 = { qish: 11, bahor: 2, yoz: 5, kuz: 8 }[g.per];
  if (S0 != null) { let sy = y; if (S0 === 11) { if (m < 11) sy = y - 1; } else if (m < S0) sy = y - 1; const f = new Date(sy, S0, 1).getTime(), t = new Date(sy, S0 + 3, 1).getTime() - 1; return [f, Math.min(t, n)]; }
  return [0, n];
}
const perName = () => G.per === "custom" ? fday(range()[0]) + " – " + fday(range()[1]) : (PER.find(p => p[0] === G.per) || PER[2])[1] + (["qish", "bahor", "yoz", "kuz"].includes(G.per) ? " " + new Date(range()[0]).getFullYear() + (G.per === "qish" ? "–" + String(new Date(range()[0]).getFullYear() + 1).slice(2) : "") : "");
const scopeName = (short) => G.dis ? DM[G.dis].n : G.reg ? (RM[G.reg].id === "UZ-QR" ? "Qoraqalpog'iston Respublikasi" : RM[G.reg].sh) : short ? "Respublika" : "O'zbekiston Respublikasi";
const inReg = r => (!G.reg || r.reg === G.reg) && (!G.dis || r.dis === G.dis);
let MEMO = {};
const memo = (k, f) => { const sig = k + "|" + JSON.stringify(G) + "|" + S.R.length + "|" + SYNC; return MEMO[sig] || (Object.keys(MEMO).length > 40 && (MEMO = {}), MEMO[sig] = f()); };
let SYNC = 0;
const RG = () => memo("rg", () => S.R.filter(r => r.st !== "rad" && inReg(r)));
const FR = () => memo("fr", () => { const [f, t] = range(); return RG().filter(r => r.t0 >= f && r.t0 <= t); });
const ACT = () => memo("act", () => { const [f, t] = range(); return RG().filter(r => r.st !== "hal" || (r.t0 >= f && r.t0 <= t)); });
const PFR = () => memo("pfr", () => { const [f, t] = range(); return S.R.filter(r => r.st !== "rad" && r.t0 >= f && r.t0 <= t); });
const regCounts = () => memo("rc", () => { const o = {}; PFR().forEach(r => { if (r.reg) o[r.reg] = (o[r.reg] || 0) + 1; }); return o; });
const disCounts = () => memo("dc", () => { const o = {}; PFR().forEach(r => { if (r.dis) o[r.dis] = (o[r.dis] || 0) + 1; }); return o; });
const mapO = (o = {}) => Object.assign({ late: STORE.late, focus: G.reg, focusD: G.dis, onRegion: 1, counts: regCounts(), dcounts: G.reg ? disCounts() : null }, o);

/* ---------- ko'rsatkichlar: tanlangan hudud va davr bo'yicha hisoblanadi ---------- */
const MON3 = ["yan", "fev", "mar", "apr", "may", "iyn", "iyl", "avg", "sen", "okt", "noy", "dek"];
function buckets(f, t) {
  const span = t - f, B = [];
  if (span <= 32 * D) { let d0 = new Date(f); d0 = new Date(d0.getFullYear(), d0.getMonth(), d0.getDate()).getTime(); for (let x = d0; x <= t; x += D) B.push([x, x + D, String(new Date(x).getDate()).padStart(2, "0") + "." + String(new Date(x).getMonth() + 1).padStart(2, "0")]); }
  else if (span <= 130 * D) { for (let x = f; x <= t; x += 7 * D) { const e = new Date(x); B.push([x, x + 7 * D, e.getDate() + " " + MON3[e.getMonth()]]); } }
  else { let d0 = new Date(f); d0 = new Date(d0.getFullYear(), d0.getMonth(), 1); while (d0.getTime() <= t) { const n = new Date(d0.getFullYear(), d0.getMonth() + 1, 1); B.push([d0.getTime(), n.getTime(), MON3[d0.getMonth()]]); d0 = n; } }
  return B.length ? B : [[f, t, ""]];
}
const halAt = r => { const e = r.tl.find(x => x.s === "hal"); return e ? e.t : null; };
function calc(L, f, t) {
  const hal = L.filter(r => r.st === "hal"), n = L.length || 1, B = buckets(f, t);
  const IN = B.map(() => 0), OUT = B.map(() => 0), LATE = B.map(() => 0), bi = x => { for (let i = 0; i < B.length; i++) if (x >= B[i][0] && x < B[i][1]) return i; return -1; };
  L.forEach(r => { const i = bi(r.t0); if (i >= 0) { IN[i]++; const dn = STORE.doneAt(r); if ((dn && dn > STORE.due(r)) || STORE.late(r)) LATE[i]++; } const h = halAt(r); if (h) { const j = bi(h); if (j >= 0) OUT[j]++; } });
  const ot = hal.filter(r => STORE.doneAt(r) <= STORE.due(r)).length, rated = L.filter(r => r.rating);
  return { DAYS: B.map(b => b[2]), IN, OUT, LATE, total: L.length, hal: hal.length, hp: Math.round(hal.length / n * 100), ot: hal.length ? Math.round(ot / hal.length * 100) : 0,
    avg: hal.length ? Math.round(hal.reduce((a, r) => a + (STORE.doneAt(r) - r.t0) / H, 0) / hal.length) : 0, users: L.length + L.reduce((a, r) => a + (r.joins || 0), 0),
    today: L.filter(r => now() - r.t0 < D).length, work: L.filter(r => ["qabul", "ishda", "qayta", "rejada", "yangi"].includes(r.st)).length, late: L.filter(STORE.late).length,
    sat: rated.length ? Math.round(rated.reduce((a, r) => a + r.rating, 0) / rated.length * 20) : 0,
    hok: L.filter(r => STORE.level(r) === 2).length, prok: L.filter(r => STORE.level(r) === 3).length, re: L.filter(STORE.reopened).length,
    share: SECS.map(x => Math.round(L.filter(r => (CM[r.c] || {}).sec === x.id).length / n * 100)) };
}
function M() {
  return memo("M", () => {
    const [f, t] = range(), m = calc(FR(), f, t), A = ACT();
    m.late = A.filter(STORE.late).length; m.hok = A.filter(r => STORE.level(r) === 2).length; m.prok = A.filter(r => STORE.level(r) === 3).length;
    m.work = A.filter(r => ["qabul", "ishda", "qayta", "rejada", "yangi"].includes(r.st)).length;
    const span = t - f, pv = span < 400 * D && f > 0 ? RG().filter(r => r.t0 >= f - span && r.t0 < f).length : 0;
    m.delta = pv ? Math.round((m.total - pv) / pv * 100) : null;
    m.areas = areas(FR());
    return m;
  });
}
const dTxt = (v, inv) => v == null ? "" : `<span style="color:${(v >= 0) !== !!inv ? "var(--green)" : "var(--red)"};font-weight:700">${v >= 0 ? "+" : ""}${v}%</span> oldingi davrga`;
function areas(L) {
  if (G.dis) return [];
  const keys = G.reg ? FMAP.D.filter(d => d.r === G.reg).map(d => [d.id, d.n.replace(/ tumani$/, "")]) : FMAP.R.map(r => [r.id, r.id === "UZ-TK" ? "Toshkent shahri" : r.sh.replace(" viloyati", "")]);
  return keys.map(([id, n]) => { const rs = L.filter(r => (G.reg ? r.dis : r.reg) === id), h = rs.filter(r => r.st === "hal"), rt = rs.filter(r => r.rating);
    return { id, n, c: rs.length, v: rs.length ? Math.round(h.length / rs.length * 100) : 0, late: rs.filter(STORE.late).length, avg: h.length ? Math.round(h.reduce((a, r) => a + (STORE.doneAt(r) - r.t0) / H, 0) / h.length) : null, sat: rt.length ? Math.round(rt.reduce((a, r) => a + r.rating, 0) / rt.length * 20) : null }; })
    .filter(a => a.c).sort((a, b) => b.v - a.v || b.c - a.c);
}

/* ---------- kontekst paneli: hudud + davr ---------- */
let FD = null, HQ = "";
const nrm = s => s.toLowerCase().replace(/[ʻʼ'`‘’]/g, "");
function hudList() {
  const rc = regCounts(), dc = disCounts(), q = nrm(HQ.trim());
  const tot = PFR().length, mx = Math.max(1, ...Object.values(rc));
  let h = q ? "" : `<button class="hrow ${!G.reg ? "on" : ""}" data-a="g-reg" data-v=""><i class="ti ti-world"></i><span><b>O'zbekiston Respublikasi</b><small>14 hudud · 199 tuman</small></span><em>${num(tot)}</em></button>`;
  FMAP.R.forEach(r => {
    const ds = FMAP.D.filter(d => d.r === r.id), mr = !q || nrm(r.n).includes(q) || nrm(r.cap).includes(q), md = q ? ds.filter(d => nrm(d.n).includes(q)) : [];
    if (!mr && !md.length) return;
    const open = G.reg === r.id || md.length;
    h += `<button class="hrow ${G.reg === r.id && !G.dis ? "on" : ""}" data-a="g-reg" data-v="${r.id}"><i class="ti ${r.id === "UZ-TK" ? "ti-building-skyscraper" : "ti-map-2"}"></i><span><b>${r.id === "UZ-TK" ? "Toshkent shahri" : r.n}</b><small>Markaz: ${r.cap} · <i class="hb"><i style="width:${(rc[r.id] || 0) / mx * 100}%"></i></i></small></span><em>${num(rc[r.id] || 0)}</em></button>`;
    if (open) h += `<div class="hsub">${(md.length ? md : ds).sort((a, b) => (dc[b.id] || 0) - (dc[a.id] || 0)).map(d => `<button class="hrow d ${G.dis === d.id ? "on" : ""}" data-a="g-dis" data-v="${d.id}"><span><b>${d.n}</b></span><em>${num(dc[d.id] || 0)}</em></button>`).join("")}</div>`;
  });
  return h || `<p class="mut sm" style="padding:14px">Topilmadi</p>`;
}
function ctxHTML() {
  const [f, t] = range();
  return `<div class="ctxd"><button class="ctxb${FD === "hud" ? " on" : ""}" data-a="fd" data-v="hud" aria-haspopup="true"><i class="ti ti-map-pin-2"></i><span><small>Hudud</small><b>${G.dis ? DM[G.dis].n + " · " + RM[G.reg].sh.replace(" viloyati", "") : scopeName()}</b></span><i class="ti ti-chevron-down"></i></button>
${FD === "hud" ? `<div class="ddp hud"><label class="hs"><i class="ti ti-search"></i><input id="hq" value="${esc(HQ)}" placeholder="Viloyat, shahar yoki tuman…" autocomplete="off" aria-label="Hudud qidirish"></label><div class="hl" id="hl">${hudList()}</div></div>` : ""}</div>
<div class="ctxd"><button class="ctxb${FD === "per" ? " on" : ""}" data-a="fd" data-v="per" aria-haspopup="true"><i class="ti ti-calendar-event"></i><span><small>Davr</small><b>${perName()}</b></span><i class="ti ti-chevron-down"></i></button>
${FD === "per" ? `<div class="ddp per"><h5>Tezkor</h5><div class="pg">${PER.slice(0, 6).concat([PER[10]]).map(([k, l]) => `<button class="${G.per === k ? "on" : ""}" data-a="g-per" data-v="${k}">${l}</button>`).join("")}</div><h5>Fasllar bo'yicha</h5><div class="pg s">${[["qish", "Qish", "ti-snowflake"], ["bahor", "Bahor", "ti-flower"], ["yoz", "Yoz", "ti-sun"], ["kuz", "Kuz", "ti-leaf"]].map(([k, l, ic]) => `<button class="${G.per === k ? "on" : ""}" data-a="g-per" data-v="${k}"><i class="ti ${ic}"></i>${l}</button>`).join("")}</div><h5>Oraliq</h5><div class="pr"><input type="date" id="pFrom" value="${G.per === "custom" && G.from ? G.from : new Date(f).toISOString().slice(0, 10)}" aria-label="Boshlanish"><span>—</span><input type="date" id="pTo" value="${new Date(t).toISOString().slice(0, 10)}" aria-label="Tugash"><button class="btn btn-p btn-sm" data-a="g-cust">Qo'llash</button></div></div>` : ""}</div>
<div class="qper">${[["7", "7 kun"], ["30", "30 kun"], ["90", "3 oy"], ["365", "12 oy"]].map(([k, l]) => `<button class="${G.per === k ? "on" : ""}" data-a="g-per" data-v="${k}">${l}</button>`).join("")}</div>
<span class="ctxn"><b>${num(FR().length)}</b> murojaat<span> · ${fday(f || S.R[0].t0)} – ${fday(t)}</span></span>${G.reg ? `<button class="ctxx" data-a="g-reg" data-v=""><i class="ti ti-arrow-back-up"></i>Respublika</button>` : ""}`;
}
function renderCtx() { document.querySelectorAll(".ctxbar").forEach(e => { if (e.offsetParent !== null || e.id === "ctx") e.innerHTML = ctxHTML(); }); const q = $("hq"); if (q && FD === "hud") { q.focus(); q.setSelectionRange(q.value.length, q.value.length); } }
function setG(k, v) {
  if (k === "reg") { G.reg = v || null; G.dis = null; } else if (k === "dis") { G.dis = v; G.reg = DM[v].r; } else Object.assign(G, k);
  saveG(); FD = null; HQ = ""; SEL = null; route(true);
}

/* ---------- telefon ekrani (ilova) ---------- */
function phone(el, screen) {
  if (!el) return;
  el.innerHTML = `<div class="app" style="position:absolute;left:0;top:0;width:390px;height:844px;border-radius:0;transform-origin:0 0;pointer-events:none" aria-hidden="true">${FFAPP.render(screen)}</div>`;
  if (!el.ro) { el.ro = new ResizeObserver(() => el.firstChild && (el.firstChild.style.transform = `scale(${el.clientWidth / 390})`)); el.ro.observe(el); }
  el.firstChild.style.transform = `scale(${el.clientWidth / 390})`;
}

/* ---------- umumiy bo'laklar ---------- */
const LEG = [["#F59E0B", "Yangi"], ["#3B82F6", "Qabul"], ["#8B5CF6", "Bajarilmoqda"], ["#06B6D4", "Tasdiq"], ["#22C55E", "Hal"], ["#EF4444", "Kechikkan"]];
const feedItem = r => `<div class="fi" data-a="open" data-id="${r.id}" tabindex="0"><div class="photo">${pic(r, r.st === "hal" && hasAfter(r), { stamp: false })}</div><div><div class="row"><b>${CM[r.c].n}</b>${tag(r)}</div><div class="xs mut" style="margin-top:3px">${esc(r.dist)}${r.reg && r.reg !== "UZ-TK" ? ", " + RM[r.reg].sh.replace(" viloyati", "") : ""} · ${ago(r.tl.at(-1).t, now())}</div><div class="xs mut">${esc(r.id)} · ${CM[r.c].o}</div></div></div>`;
const TLI = { yangi: ["ti-send", "#F59E0B"], qabul: ["ti-inbox", "#3B82F6"], ishda: ["ti-truck", "#8B5CF6"], rejada: ["ti-calendar", "#64748B"], tasdiq: ["ti-photo-check", "#06B6D4"], hal: ["ti-circle-check", "#22C55E"], qayta: ["ti-refresh-alert", "#EF4444"] };
function detail(r, mode, inDr) {
  const c = CM[r.c], aft = hasAfter(r);
  let h = `<div class="dt">`;
  if (mode === "public" && !inDr) h += `<div style="display:flex;justify-content:space-between;gap:10px;align-items:center;margin-bottom:12px"><b style="font-size:13px" class="mut">${esc(r.id)}</b>${tag(r)}</div>`;
  const pub = mode === "public", place = esc(r.dist) + (r.reg ? ", " + (RM[r.reg].id === "UZ-TK" ? "Toshkent shahri" : RM[r.reg].sh) : "");
  h += `<div style="display:flex;gap:12px;align-items:center;margin-bottom:14px">${catIc(c, 44)}<div><h3 style="font-size:19px">${c.n}</h3><span class="sm mut">${pub ? place : esc(r.addr) + (r.reg ? " · " + RM[r.reg].sh : "")}</span></div></div>`;
  h += aft ? `<div class="ba"><div><span class="xs mut" style="font-weight:700">OLDIN</span><div class="photo">${pic(r, false, { ai: r.ai })}</div></div><div><span class="xs mut" style="font-weight:700">KEYIN</span><div class="photo">${pic(r, true)}</div></div></div>`
    : r.p2 ? `<div class="gal2"><div class="photo">${pic(r, false, { ai: r.ai })}</div><div class="photo">${ART.scene(r.c, false, 0, { src: r.p2, stamp: false })}</div></div>` : `<div class="photo">${pic(r, false, { ai: r.ai })}</div>`;
  if (r.vid && mode !== "public") h += `<video src="${esc(r.vid)}" controls preload="none"></video>`;
  h += pub ? `<div class="privn"><i class="ti ti-shield-lock"></i><span>Arizachining ismi, telefoni, aniq manzili va izohi <b>ko'rsatilmaydi</b>. Joylashuv tuman darajasida.</span></div>` : `<p style="margin:14px 0 0">${esc(r.txt)}</p>`;
  h += `<div class="kv"><span>Mas'ul</span><b>${c.o}</b><span>Yuborilgan</span><b>${fd(r.t0)}</b><span>Muddat</span><b>${fd(STORE.due(r))} · ${dueChip(r)}</b>${r.joins ? `<span>Qo'shilganlar</span><b>${r.joins} fuqaro</b>` : ""}${pub ? `<span>Hudud</span><b>${place}</b>` : ""}${mode !== "public" ? `<span>Brigada</span><b>${esc(r.brig)}</b>` + (r.ai ? `<span>AI tekshiruv</span><b>Aniqlik ${r.ai}% · toifa mos</b>` : "") + (r.lat ? `<span>Koordinata</span><b>${r.lat.toFixed(5)}, ${r.lon.toFixed(5)}</b>` : "") : ""}${r.rating ? `<span>Fuqaro bahosi</span><b class="stars">${"★".repeat(r.rating)}<span style="color:#d6dbe8">${"★".repeat(5 - r.rating)}</span></b>` : ""}</div>`;
  if (mode === "org") h += actions(r);
  if (pub && r.st !== "hal") h += `<div class="acts" style="margin-top:12px"><a class="btn btn-p btn-sm" href="https://t.me/faolfuqaro_bot?start=join_${esc(String(r.rid || r.id).replace(/\D/g, ""))}" target="_blank" rel="noopener"><i class="ti ti-eye-check"></i>Men ham ko'rdim</a><span class="xs mut">Telegram bot orqali qo'shilasiz · hal bo'lsa +5 ball</span></div>`;
  if (mode === "view" && DROLE === "markaz" && !["hal", "rad"].includes(r.st)) h += `<div class="acts" style="margin-top:12px"><button class="btn btn-s btn-sm" data-a="fake" data-id="${r.id}" style="color:var(--red)"><i class="ti ti-alert-octagon"></i>Atayin yolg'on axborot (−100 ball)</button></div>`;
  h += `<h4 style="font-size:14px;margin-top:18px">Murojaat tarixi</h4><ul class="tl">${r.tl.map(e => { const [ic, col] = TLI[e.s] || TLI.yangi; return `<li><i class="ti ${ic}" style="background:${col}"></i><b>${fd(e.t)}</b>${esc(e.n)}</li>`; }).join("")}${STORE.late(r) ? `<li><i class="ti ti-arrow-big-up-lines" style="background:#E11D48"></i><b>Eskalatsiya · ${STORE.level(r)}-bosqich</b>${["", "Tashkilot rahbariga yuborildi", "Tuman hokimligiga ko'tarildi", "Xalq qabulxonasi va prokuraturaga yuborildi"][STORE.level(r)]}</li>` : ""}</ul></div>`;
  return h;
}
const kpiCards = arr => arr.map(([l, v, c, ic, sp, d, suf]) => `<div class="kpi"><div class="top"><span>${l}</span><span class="ic" style="background:${c}18;color:${c}"><i class="ti ${ic}"></i></span></div><div class="v" ${typeof v === "number" ? `data-n="${v}" data-suf="${suf || ""}"` : ""}>${typeof v === "number" ? num(v) + (suf || "") : v}</div>${sp && sp.length > 1 ? ART.spark(sp, c) : ""}${d ? `<div class="xs" style="margin-top:2px;color:var(--mut);font-weight:600">${d}</div>` : ""}</div>`).join("");
function donutHTML() {
  const m = M();
  return ART.donut(SECS.map((c, i) => ({ v: m.share[i], c: c.col })), { big: num(m.total), small: "murojaat", label: "Bo'limlar ulushi" }) + `<div class="lg" style="flex:1">${SECS.map((c, i) => `<div><i style="background:${c.col}"></i>${c.n}<b>${m.share[i]}%</b></div>`).join("")}</div>`;
}
const distBars = (lim = 14) => { const A = M().areas; return (A.slice(0, lim).map((d, i) => `<button class="abar" data-a="${G.reg ? "g-dis" : "g-reg"}" data-v="${d.id}" title="${esc(d.n)}: tanlash"><b class="mut">${i + 1}</b><span>${esc(d.n)}</span><div class="bar"><i style="width:${d.v}%;${d.v < 72 ? "background:linear-gradient(90deg,#f59e0b,#ef4444)" : ""}"></i></div><b style="text-align:right">${d.v}%</b><span class="xs mut" style="text-align:right">${num(d.c)}</span></button>`).join("") || `<p class="mut sm">${G.dis ? "Tuman tanlangan — hududlar kesimi yo'q." : "Bu davrda ma'lumot yo'q."}</p>`) + `<p class="xs mut">Hal qilingan ulush · ${G.reg ? "tumanlar" : "viloyatlar"} kesimida · ${perName().toLowerCase()}. Nomini bosing — xarita va ko'rsatkichlar shu hududga o'tadi.</p>`; };
const orgTable = full => `<table class="sla"><thead><tr><th>Tashkilot</th><th>Murojaat</th><th>Hal</th><th>O'z vaqtida</th>${full ? "<th>Qayta ochilgan</th><th>Kechikkan</th>" : ""}<th>Reyting</th></tr></thead><tbody>${STORE.allOrgs(FR()).map(s => `<tr><td>${s.o}</td><td>${s.n}</td><td>${s.hp}%</td><td>${s.op}%</td>${full ? `<td>${s.re}</td><td style="color:${s.late ? "var(--red)" : "inherit"};font-weight:700">${s.late}</td>` : ""}<td><div class="prog"><div class="bar"><i style="width:${s.score}%"></i></div><b>${s.score}</b></div></td></tr>`).join("")}</tbody></table>`;
const lineHTML = (h = 240) => { const m = M(); return ART.line([{ v: m.IN, c: C.br }, { v: m.OUT, c: "#22C55E" }, { v: m.LATE, c: "#E11D48", fill: false, dash: 1 }], m.DAYS, { h, label: "Murojaatlar dinamikasi" }); };
const rateBox = (L) => { const R = (L || FR()).filter(r => r.st === "hal"), n = R.length || 1, re = R.filter(STORE.reopened).length, au = R.filter(r => r.tl.some(e => /vtomatik/.test(e.n))).length; const a = [Math.round((R.length - re - au) / n * 100), Math.round(re / n * 100), Math.round(au / n * 100)];
  return `<div style="display:grid;gap:14px">${[["Birinchi tasdiqda «Hal bo'ldi»", a[0], "#16A34A"], ["Qayta ochilgandan keyin hal bo'lgan", a[1], "#E11D48"], ["Javobsiz, avtomatik tasdiq", a[2], "#94A3B8"]].map(([l, v, cl]) => `<div><div style="display:flex;justify-content:space-between;font-size:13.5px;font-weight:600"><span>${l}</span><b>${v}%</b></div><div class="bar" style="margin-top:6px"><i style="width:${v}%;background:${cl}"></i></div></div>`).join("")}<p class="xs mut">Fuqaro tashkilot yuklagan keyingi holat suratini ko'rib baho beradi · ${scopeName(1)} · ${perName().toLowerCase()}.</p></div>`; };
const lateTable = rows => `<table><thead><tr><th>Murojaat</th><th>Toifa</th><th>Hudud</th><th>Tashkilot</th><th>Holat</th><th>Muddat</th><th>Eskalatsiya</th></tr></thead><tbody>${rows.map(r => `<tr class="trow" data-a="open" data-id="${r.id}"><td><b>${esc(r.id)}</b><div class="xs mut">${fday(r.t0)}</div></td><td>${CM[r.c].n}</td><td class="sm">${esc(r.dist)}<div class="xs mut">${r.reg ? RM[r.reg].sh.replace(" viloyati", "") : ""}</div></td><td class="sm">${CM[r.c].o}</td><td>${tag(r)}</td><td>${dueChip(r)}</td><td><div class="escal">${[1, 2, 3].map(k => `<i class="${STORE.level(r) >= k ? "on" : ""}"></i>`).join("")}</div><span class="xs mut">${["—", "Rahbar", "Hokimlik", "Prokuratura"][STORE.level(r)]}</span></td></tr>`).join("") || `<tr><td colspan="7" class="mut">Hozircha yo'q</td></tr>`}</tbody></table>`;
const sample = () => LIVE() ? `<span class="tag t-green">Jonli: @${esc(STORE.bot())}</span>` : `<span class="sample">Namuna ma'lumotlar</span>`;

/* ================= PORTAL ================= */
let HXC = "oqova";
const HXT = { oqova: "Oqova qudug'i toshishi", daraxt: "Yo'lni to'sgan singan daraxt", yol: "Yo'ldagi chuqur", chiroq: "O'chgan ko'cha yoritgichi" };
function hxFig() {
  const c = CM[HXC];
  return `<div class="cmp" style="--p:52%"><img class="aft" src="img/${HXC}-2.jpg" alt="${HXT[HXC]}: bartaraf etilgandan keyin" draggable="false"><div class="bef"><img src="img/${HXC}-1.jpg" alt="${HXT[HXC]}: murojaat paytida" draggable="false"></div><span class="lb l">Oldin</span><span class="lb r">Keyin</span><i class="hd"><i class="ti ti-arrows-horizontal"></i></i><input type="range" min="0" max="100" value="52" aria-label="Oldin va keyin suratini solishtirish"></div>
<figcaption><div class="hxc">${Object.keys(HXT).map(k => `<button class="${k === HXC ? "on" : ""}" data-a="hxc" data-v="${k}"><i class="ti ${CM[k].ic}"></i>${CM[k].n.split(":")[0]}</button>`).join("")}</div><span>${HXT[HXC]} · mas'ul: ${c.o} · muddat ${hrs(c.h)}</span></figcaption>
<div class="hx-phone"><div class="scr" id="heroPhone"></div></div>`;
}
/* ================= HOMIYLAR, QO'LLANMA, HAMKORLIK, OCHIQ NAZORAT ================= */
let PARTNERS = null;
async function loadPartners() {
  if (PARTNERS) return PARTNERS;
  try { PARTNERS = (await STORE.call("partners")).items || []; } catch (e) { PARTNERS = STORE.partners() || []; }
  return PARTNERS;
}
const ini2 = n => String(n || "?").trim().split(/\s+/).map(x => x[0]).join("").slice(0, 2).toUpperCase();
function renderStrip() {
  const el = $("pstrip"); if (!el) return;
  const draw = P => {
    const items = P.length ? P.map(p => `<a class="pl" ${p.url ? `href="${esc(p.url)}" target="_blank" rel="noopener sponsored"` : ""} title="${esc(p.offer || p.name)}">${p.logo ? `<img src="${esc(p.logo)}" alt="${esc(p.name)}" loading="lazy">` : `<span class="pli">${esc(ini2(p.name))}</span>`}<b>${esc(p.name)}</b></a>`)
      : Array.from({ length: 6 }, (_, i) => `<a class="pl ph" href="#hamkorlik"><span class="pli"><i class="ti ${["ti-building-store", "ti-coffee", "ti-bus", "ti-device-mobile", "ti-books", "ti-plant"][i]}"></i></span><b>Sizning brendingiz</b></a>`);
    const row = items.join("");
    el.innerHTML = `<div class="wrap pswrap"><span class="pslbl"><i class="ti ti-leaf"></i>Yashil ballni sarflash mumkin bo'lgan homiylar</span><div class="psm"><div class="pst">${row}${row}</div></div><a class="pscta" href="#hamkorlik">Hamkor bo'ling<i class="ti ti-arrow-right"></i></a></div>`;
  };
  draw(PARTNERS || []); loadPartners().then(draw);
}
let QTAB = "bot";
const QSTEPS = {
  bot: [["ti-brand-telegram", "Botni oching", "@faolfuqaro_bot → «Boshlash». Birinchi marta telefon raqamingizni ulashasiz."], ["ti-scale", "Ogohlantirish bilan tanishing", "MJtK 199-modda haqidagi ogohlantirishga «Tanishdim va roziman» deysiz — bir marta."],
    ["ti-category", "Toifani tanlang", "«📸 Muammo yuborish» → xavf yo'qligini tasdiqlang → muammo turini tanlang."], ["ti-camera", "2 ta surat", "Umumiy va yaqin ko'rinish. Ikkalasi ham majburiy, joyida olingan bo'lsin."],
    ["ti-current-location", "Joylashuv", "«📍 Joylashuvni yuborish» tugmasi. Yaqinda shu muammo bo'lsa, bot qo'shilishni taklif qiladi."], ["ti-video", "Video — ixtiyoriy", "Oddiy video yoki dumaloq video-xabar (3–60 s). Kerak bo'lmasa — «⏭ Videosiz davom etish»."],
    ["ti-microphone", "Izoh yoki ovoz", "Matn yozing yoki ovozli xabar yuboring, so'ng «Yuborish»."]],
  ilova: [["ti-device-mobile", "Ilovani o'rnating", "Telefonda ilova sahifasini oching → «Ilovani telefonga o'rnatish»."], ["ti-login-2", "Telegram orqali kiring", "Botdan 6 xonali kod olasiz va ilovaga kiritasiz. Birinchi kirishda MJtK 199 ogohlantirishi."],
    ["ti-camera-plus", "Kamera tugmasi", "Pastdagi kamera tugmasi → xavf tekshiruvi → toifa."], ["ti-camera", "Suratga oling", "Ilova kamerasi bilan yoki galereyadan: 1-surat umumiy, 2-surat yaqin."],
    ["ti-current-location", "GPS", "Joylashuv o'zi aniqlanadi, kerak bo'lsa nuqtani xaritada to'g'rilaysiz."], ["ti-video", "Video va ovoz", "Video yozing yoki galereyadan tanlang, ovozli izohni bitta tugma bilan yozing."],
    ["ti-bell-ringing", "Kuzating", "Qo'ng'iroqchada har bosqich: qabul, brigada, bajarildi. Nusxasi botga ham keladi."]]
};
function renderQollanma() {
  $("qSteps").innerHTML = QSTEPS[QTAB].map(([ic, b, s], i) => `<li style="--i:${i}"><span class="qn2">${i + 1}</span><span class="qi"><i class="ti ${ic}"></i></span><b>${b}</b><span>${s}</span></li>`).join("");
  document.querySelectorAll(".qtabs button").forEach(b => b.classList.toggle("on", b.dataset.v === QTAB));
}
const HKT = [["homiy", "ti-building-store", "#16A34A", "Homiy brend", "Yashil ball evaziga chegirma yoki sovg'a bering. Logo sayt tepasida va ilovada."],
  ["davlat", "ti-building-community", "#3D5AFE", "Davlat tashkiloti", "Hokimlik va idoralar: murojaatlarni qabul qilish, nazorat va kunlik hisobot."],
  ["kommunal", "ti-droplet", "#0891B2", "Kommunal korxona", "Suv, elektr, gaz, obodonlashtirish: o'z kabinetingiz va brigadalar taxtasi."],
  ["oav", "ti-news", "#E11D48", "OAV va blogerlar", "Ochiq ma'lumot, kechikkan murojaatlar va reytinglar asosida materiallar."],
  ["it", "ti-school", "#7C3AED", "IT va universitetlar", "Tadqiqot, AI modellar, talabalar amaliyoti va ochiq ma'lumot tahlili."],
  ["ngo", "ti-users-group", "#D97706", "NNT va volontyorlar", "Shanbaliklar, jamoatchilik tekshiruvi va mahalla tashabbuslari."]];
function renderHamkorlik() {
  $("hkTypes").innerHTML = HKT.map(([k, ic, c, n, s]) => `<button class="hkt" data-a="hkpick" data-v="${k}" style="--c:${c}"><span class="hi2"><i class="ti ${ic}"></i></span><b>${n}</b><span>${s}</span><em>Ariza qoldirish<i class="ti ti-arrow-right"></i></em></button>`).join("");
  const now2 = P => { $("hkNow").innerHTML = P.length ? `<h4>Hozirgi homiylar</h4><div class="hkp">${P.map(p => `<a ${p.url ? `href="${esc(p.url)}" target="_blank" rel="noopener sponsored"` : ""}>${p.logo ? `<img src="${esc(p.logo)}" alt="${esc(p.name)}">` : `<span class="pli">${esc(ini2(p.name))}</span>`}<span><b>${esc(p.name)}</b>${p.offer ? `<small>${esc(p.offer)}</small>` : ""}</span></a>`).join("")}</div>` : `<div class="hkfirst"><i class="ti ti-sparkles"></i><span><b>Birinchi homiy bo'ling</b>Logo sayt tepasidagi qatorda va ilovada birinchi bo'lib ko'rinadi.</span></div>`; };
  now2(PARTNERS || []); loadPartners().then(now2);
}
const fmtH = h => h >= 48 ? Math.round(h / 24) + " kun" : Math.round(h) + " soat";
const escTag = e => e >= 3 ? `<span class="tag nodot t-red">Xalq qabulxonasi</span>` : e >= 2 ? `<span class="tag nodot t-amber">Hokimlik</span>` : `<span class="tag nodot t-blue">Tashkilot</span>`;
async function renderHisobot() {
  const K = $("nzK");
  if (!K.dataset.on) K.innerHTML = `<div class="nzload"><span class="spin"></span>Serverdan yuklanmoqda…</div>`;
  let j;
  try { j = await STORE.call("oversight"); } catch (e) {
    K.innerHTML = `<div class="nzoff"><i class="ti ti-plug-connected-x"></i><div><b>Jonli ma'lumot hozir mavjud emas</b><span>Hisobot server bilan aloqa tiklanganda shu yerda ko'rinadi. Namunaviy raqamlar ko'rsatilmaydi.</span></div></div>`;
    $("nzOver").innerHTML = $("nzLate").innerHTML = ""; $("nzT").textContent = ""; return;
  }
  K.dataset.on = 1;
  K.innerHTML = [["ti-folder-open", "#3D5AFE", j.open, "ochiq murojaat"], ["ti-alarm", "#E11D48", j.overdue, "muddati o'tgan"], ["ti-building-community", "#D97706", j.esc2, "hokimlik nazoratida"], ["ti-building-bank", "#B91C1C", j.esc3, "Xalq qabulxonasida"], ["ti-clock-exclamation", "#7C3AED", j.late_done, "kech hal qilingan"], ["ti-circle-check", "#16A34A", j.ontime_done, "o'z vaqtida hal qilingan"]]
    .map(([ic, c, v, l]) => `<div class="nzc" style="--c:${c}"><span><i class="ti ${ic}"></i></span><b data-n="${v}">${num(v)}</b><small>${l}</small></div>`).join("");
  $("nzT").innerHTML = `<i class="ti ti-refresh"></i> Yangilangan: ${fd(j.t)} · ma'lumot @faolfuqaro_bot bazasidan`;
  const row = (r, late) => { const c = CM[r.c] || { n: r.c, ic: "ti-alert-circle", col: "#64748b" }; return `<div class="nzr">${catIc(c, 40)}<div><div class="t1"><b>${esc(r.id)}</b>${escTag(r.esc)}</div><span class="t2">${esc(c.n)} · ${esc(r.org || "—")}${r.dis ? " · " + esc(r.dis) : ""}</span></div><span class="lt ${late ? "y" : "r"}">${late ? "+" : ""}${fmtH(r.late_h)}<small>${late ? "kech hal" : "kechikmoqda"}</small></span></div>`; };
  $("nzOver").innerHTML = j.overdue_list.length ? j.overdue_list.map(r => row(r, false)).join("") : `<div class="nzempty"><i class="ti ti-mood-happy"></i>Muddati o'tgan ochiq murojaat yo'q</div>`;
  $("nzLate").innerHTML = j.late_list.length ? j.late_list.slice().reverse().map(r => row(r, true)).join("") : `<div class="nzempty"><i class="ti ti-circle-check"></i>Kech hal qilingan murojaat yo'q</div>`;
  UI.count(K);
}
document.addEventListener("submit", async e => {
  if (e.target.id !== "hkF") return;
  e.preventDefault();
  const f = e.target, d = Object.fromEntries(new FormData(f).entries()), er = $("hkErr"), bt = $("hkBtn");
  const dg = (d.phone || "").replace(/\D/g, "");
  er.hidden = true;
  if ((d.name || "").trim().length < 2 || (d.org || "").trim().length < 2 || dg.length < 9) { er.textContent = "Ism, tashkilot va telefon raqamini to'ldiring."; er.hidden = false; return; }
  bt.disabled = true; bt.innerHTML = `<span class="spin" style="border-color:rgba(255,255,255,.35);border-top-color:#fff"></span>Yuborilmoqda`;
  try { await STORE.call("partner_apply", d); f.querySelectorAll(".f2,label,#hkBtn").forEach(x => x.hidden = true); $("hkOk").hidden = false; toast("Hamkorlik arizasi yuborildi", "ti-heart-handshake"); }
  catch (x) { er.textContent = x.message; er.hidden = false; bt.disabled = false; bt.innerHTML = `<i class="ti ti-send"></i>Arizani yuborish`; }
});

function renderHome() {
  renderStrip();
  $("hxph").innerHTML = hxFig(); phone($("heroPhone"), "track");
  $("cats").innerHTML = CATS.filter(c => !c.im).map(c => `<a class="cat ph" href="https://t.me/faolfuqaro_bot?start=cat_${c.id}" target="_blank" rel="noopener" title="Telegram botda «${c.n}» murojaatini boshlash"><div class="photo cph">${ART.scene(c.id, false, 0, { stamp: false })}<span class="tgo"><i class="ti ti-brand-telegram"></i>Botda yuborish</span></div><div><h3><i class="ti ${c.ic}" style="color:${c.col}"></i> ${c.n}</h3><p>${c.s}</p><div class="meta"><span class="tag nodot t-slate"><i class="ti ti-clock"></i>${hrs(c.h)}</span><span class="tag nodot t-green"><i class="ti ti-leaf"></i>${c.b} ball</span>${c.urgent ? `<span class="tag nodot t-red">Shoshilinch</span>` : ""}</div></div></a>`).join("")
    + `<a class="cat" href="https://t.me/faolfuqaro_bot?start=murojaat" target="_blank" rel="noopener">${catIc({ ic: "ti-layout-grid", col: "#6366F1" }, 46)}<div><h3>Yana ${CATS.filter(c => c.im).length} turdagi muammo</h3><p>${SECS.map(x => x.n).join(" · ")}</p><div class="meta"><span class="tag nodot t-blue"><i class="ti ti-brand-telegram"></i>Botda tanlash</span></div></div></a>`
    + REDIRECT.map(c => `<div class="cat red">${catIc(c, 46)}<div><h3>${c.n}</h3><p>${c.s}</p><div class="meta"><span class="tag nodot t-red"><i class="ti ti-phone"></i>${c.tel}</span><span class="tag nodot t-slate">Ariza ochilmaydi</span></div></div></div>`).join("");
  $("qulay").innerHTML = QULAY.map(([ic, c, t, d]) => `<div class="qc"><span class="ic" style="--c:${c}"><i class="ti ${ic}"></i></span><b>${t}</b><span>${d}</span></div>`).join("");
  $("homeMap").innerHTML = ART.map(S.R.filter(r => r.st !== "rad" && now() - r.t0 < 30 * D), { late: STORE.late, heat: 1, wheel: "ctrl", key: "home" }) + `<div class="legend">${LEG.map(([c, l]) => `<span><i style="background:${c}"></i>${l}</span>`).join("")}</div>`;
  $("rwds").innerHTML = REWARDS.filter(w => w.hot || ["k2", "m1", "s2"].includes(w.id)).slice(0, 5).map(rwCard).join("");
  phone($("ph1"), "home"); phone($("ph2"), "wallet");
  seasonUI();
}
/* ---------- imtiyozlar, qulayliklar, yutuqlar ---------- */
const QULAY = [["ti-clock-bolt", "#3D5AFE", "60 soniyada murojaat", "Ariza yozish, idoraga borish shart emas: surat, joy va bitta tugma"], ["ti-brand-telegram", "#229ED9", "Telegram, ilova yoki sayt", "Qaysi biri qulay bo'lsa — hammasi bitta tizimga tushadi"],
  ["ti-hourglass-high", "#D97706", "Muddat kafolati", "Har toifaning mas'uli va muddati bor; kechiksa avtomatik yuqoriga ko'tariladi"], ["ti-map-pin-check", "#16A34A", "Natijani o'zingiz tasdiqlaysiz", "«Keyin» suratini ko'rib «Hal bo'ldi» demaguningizcha yopilmaydi"],
  ["ti-shield-lock", "#0891B2", "Shaxsingiz yashirin", "Ism va telefon ommaga ham, tashkilotga ham ko'rsatilmaydi"], ["ti-gift", "#DB2777", "Ball va imtiyozlar", "Kommunal chegirma, transport, madaniyat va ekologik sovg'alar"],
  ["ti-eye", "#7C3AED", "Hammasi ochiq", "Har bir tashkilotning tezligi va sifati xaritada va reytingda"], ["ti-map-2", "#0F766E", "Butun respublika", "14 hudud, 199 tuman — o'z mahallangizni kuzating"]];
const rwCard = w => `<a class="rwk" href="ilova.html#reward" data-rwl="${w.id}" style="--c:${w.col}"><span class="wt"><i class="ti ${w.ic}"></i></span><div><b>${w.n}</b><span>${w.s}</span></div><span class="pp"><i class="ti ti-leaf"></i>${num(w.p)}</span></a>`;
let ICAT = "all";
function renderImtiyoz() {
  phone($("iph1"), "rewards"); phone($("iph2"), "voucher");
  $("iFlow").innerHTML = [["ti-camera-plus", "#3D5AFE", "Muammoni yuboring", "Telegram bot, ilova yoki sayt orqali — surat va joylashuv bilan"], ["ti-circle-check", "#16A34A", "Hal bo'lganini tasdiqlang", "«Keyin» suratini ko'rib tasdiqlaysiz — +15–30 ball tushadi"], ["ti-gift", "#DB2777", "Imtiyozni tanlang", "Ilovadagi katalogdan: chegirma, chipta, internet, ko'chat"], ["ti-qrcode", "#0B1229", "QR kodni ko'rsating", "Kassada yoki hamkor ilovasida — kupon bir zumda ishlaydi"]]
    .map(([ic, c, t, d], i) => `<div class="ifs"><span class="n">0${i + 1}</span><span class="ic" style="--c:${c}"><i class="ti ${ic}"></i></span><b>${t}</b><span>${d}</span></div>`).join("");
  $("iCat").innerHTML = RCATS.map(([k, l, ic]) => `<button class="chip ${ICAT === k ? "on" : ""}" data-a="icat" data-v="${k}"><i class="ti ${ic}"></i>${l}</button>`).join("");
  $("iCards").innerHTML = REWARDS.filter(w => ICAT === "all" || w.cat === ICAT).map(w => `<a class="ick" href="ilova.html#reward" data-rwl="${w.id}" style="--c:${w.col}"><div class="ict"><span class="wt"><i class="ti ${w.ic}"></i></span>${w.hot ? `<span class="hot"><i class="ti ti-flame"></i>Ommabop</span>` : ""}<i class="ti ${w.ic} big"></i></div><div class="icb"><span class="xs mut">${RCATS.find(c => c[0] === w.cat)[1]} · ${w.tag}</span><b>${w.n}</b><span class="sm mut">${w.s}</span><div class="icf"><span class="pp"><i class="ti ti-leaf"></i>${num(w.p)} ball</span><span class="xs mut">${w.gift ? "darhol" : w.val + " kun amal qiladi"}</span></div></div></a>`).join("");
  $("iLv").innerHTML = LEVELS.map(([t, n], i) => `<div class="ilc l${i}"><span class="ln">${["ti-plant", "ti-leaf", "ti-shield-star", "ti-crown"][i].replace(/^/, '<i class="ti ') + '"></i>'}</span><span class="lt">${i + 1}-daraja</span><h3>${n}</h3><b class="th">${num(t)}+ ball</b><ul>${LPERKS[i].map(p => `<li><i class="ti ti-check"></i>${p}</li>`).join("")}</ul></div>`).join("");
  $("iBd").innerHTML = BADGES.map(x => `<div class="ibg" style="--c:${x.col}"><span class="bi"><i class="ti ${x.ic}"></i></span><b>${x.n}</b><span>${x.s}</span></div>`).join("");
  $("iFaq").innerHTML = [["Ball pulmi?", "Yo'q. Ball pulga almashtirilmaydi va boshqa odamga o'tkazilmaydi — faqat imtiyozlarga yoki xayriyaga."], ["Ball qachon tushadi?", "Murojaatingiz hal bo'lib, siz «Hal bo'ldi» deb tasdiqlaganingizdan keyin. 72 soat javob bermasangiz, avtomatik tasdiqlanadi."], ["Cheklov bormi?", "Oyiga ko'pi bilan 300 ball. Ball 12 oy amal qiladi."], ["Yolg'on xabar uchun nima bo'ladi?", "Atayin yolg'on axborot aniqlansa, 100 ball ayiriladi. Hisob bloklanmaydi."], ["Imtiyozni qanday olaman?", "Ilovada «Yashil ball → Imtiyozlar» bo'limidan tanlaysiz, kupon QR kodini kassada ko'rsatasiz."], ["Daraja murojaatni tezlashtiradimi?", "Yo'q. Barcha murojaatlar teng muddatda ko'riladi."]]
    .map(([q, a], i) => `<details ${i === 0 ? "open" : ""}><summary>${q}<i class="ti ti-chevron-down"></i></summary><p>${a}</p></details>`).join("");
}
/* fasl: hero yorlig'i va «bu faslda ko'paygan» lentasi — ma'lumotdan hisoblanadi */
const STIP = {
  qish: ["Sovuqda quvurlar yoriladi, simlar uziladi, yo'llar muzlaydi.", ["suv", "elektr", "chiroq"], "Suv oqayotgan quvurni ko'rsangiz — darhol yuboring: muz qatlami xavfli."],
  bahor: ["Qor erishi va yomg'irda ariqlar toshadi, yo'llarda chuqurlar ochiladi.", ["toshqin", "yol", "bino"], "Suv bosgan yo'lni chetlab o'ting, suratni xavfsiz joydan oling."],
  yoz: ["Issiqda oqova va elektr tarmoqlariga yuk oshadi.", ["oqova", "elektr", "it"], "Uzilgan simga 8–10 metrdan yaqin bormang — 103 yoki 112 ga qo'ng'iroq qiling."],
  kuz: ["Kuzgi shamolda daraxt shoxlari sinadi, kunlar qisqaradi.", ["daraxt", "chiroq", "yol"], "Yo'lni to'sgan daraxtni ko'rsangiz — yonidan o'tmang, surat bilan yuboring."]
};
function seasonUI() {
  const k = UI.season(), se = UI.SEASONS[k], t = STIP[k];
  $("seasonBar").innerHTML = `<div class="sbh"><span class="sic"><i class="ti ${se.ic}"></i></span><div><b>${se.n} mavsumi</b><span>${t[0]}</span></div></div><div class="sbt"><i class="ti ti-info-circle"></i>${t[2]}</div>${t[1].map(id => { const c = CM[id]; return `<a class="sbi" href="https://t.me/faolfuqaro_bot?start=cat_${id}" target="_blank" rel="noopener" style="--c:${c.col}"><span class="ic"><i class="ti ${c.ic}"></i></span><span><b>${c.n.replace("Vodoprovod: ", "")}</b><em>Botda yuborish</em></span></a>`; }).join("")}`;
}
let F = { st: "all", cat: "all" }, SEL = null, LN = 24;
const FST = [["all", "Hammasi"], ["open", "Ochiq"], ["late", "Kechikkan"], ["tasdiq", "Tasdiqda"], ["hal", "Hal qilingan"]];
const fit = r => (F.cat === "all" || r.c === F.cat || (CM[r.c] || {}).sec === F.cat) && (F.st === "all" || (F.st === "open" && r.st !== "hal") || (F.st === "late" && STORE.late(r)) || r.st === F.st);
function renderMap() {
  renderCtx();
  $("fSt").innerHTML = FST.map(([k, l]) => `<button class="chip ${F.st === k ? "on" : ""}" data-a="fst" data-v="${k}">${l}</button>`).join("");
  $("fCat").innerHTML = `<button class="chip ${F.cat === "all" ? "on" : ""}" data-a="fcat" data-v="all">Barchasi</button>` + SECS.map(c => `<button class="chip ${F.cat === c.id ? "on" : ""}" data-a="fcat" data-v="${c.id}"><i class="ti ${c.ic}"></i>${c.n}</button>`).join("");
  const list = FR().filter(fit).sort((a, b) => b.t0 - a.t0), r = list.find(x => x.id === SEL) || (SEL && S.R.find(x => x.id === SEL));
  $("bigMap").innerHTML = ART.map(list, mapO({ sel: r && r.id, heat: 1, key: "pub" }));
  $("mapList").innerHTML = `<p class="xs mut" style="margin:0 0 8px">${num(list.length)} ta · ${scopeName(1)}</p>` + (list.slice(0, 30).map(feedItem).join("") || `<p class="mut sm">Mos murojaat yo'q.</p>`);
  $("mapDet").innerHTML = r ? `<button class="iconb" data-a="unsel" aria-label="Yopish" style="float:right;margin:-4px -4px 0 0"><i class="ti ti-x"></i></button>` + detail(r, "public") : hudCard();
  $("mapDet").classList.toggle("emp", !r);
}
function hudCard() {
  const m = M(), A = m.areas;
  return `<div class="hudc"><span class="schip"><i class="ti ti-map-pin-2"></i>${esc(scopeName(1))}</span><h3>${esc(G.dis ? DM[G.dis].n : G.reg ? RM[G.reg].n : "O'zbekiston Respublikasi")}</h3><p class="sm mut">${perName()} · xaritadan hudud yoki pinni tanlang</p>
<div class="hk"><div><b>${num(m.total)}</b><span>murojaat</span></div><div><b>${m.hp}%</b><span>hal qilingan</span></div><div><b>${m.late}</b><span>kechikkan</span></div><div><b>${m.sat}%</b><span>qoniqish</span></div></div>
${A.length ? `<h4>${G.reg ? "Tumanlar" : "Hududlar"} reytingi</h4>${A.slice(0, 7).map((d, i) => `<button class="abar sm" data-a="${G.reg ? "g-dis" : "g-reg"}" data-v="${d.id}"><b class="mut">${i + 1}</b><span>${esc(d.n)}</span><div class="bar"><i style="width:${d.v}%"></i></div><b>${d.v}%</b></button>`).join("")}` : ""}</div>`;
}
function renderStats() {
  renderCtx();
  const m = M();
  $("stK").innerHTML = [["Murojaatlar", m.total, "", "var(--brand)", "ti-message-report", dTxt(m.delta)], ["Hal qilingan", m.hp, "%", "var(--green)", "ti-circle-check", num(m.hal) + " ta"], ["O'z vaqtida", m.ot, "%", "var(--cyan)", "ti-clock-check", "o'rtacha " + m.avg + " soat"], ["Fuqarolar qoniqishi", m.sat, "%", "var(--violet)", "ti-mood-happy", "baho asosida"]].map(([l, v, suf, c, ic, d]) => `<div class="kpi" style="box-shadow:var(--sh-1)"><span class="ic" style="background:color-mix(in srgb,${c} 12%,#fff);color:${c}"><i class="ti ${ic}"></i></span><div class="v" data-n="${v}" data-suf="${suf}">${num(v)}${suf}</div><div class="d"><span>${l}</span><span class="xs">${d}</span></div></div>`).join("");
  $("stT").textContent = perName() + " · " + scopeName(1);
  $("stLine").innerHTML = ART.line([{ v: m.IN, c: C.br }, { v: m.OUT, c: "#22C55E" }], m.DAYS, { label: "Kelgan va hal qilingan murojaatlar" });
  $("stDonut").innerHTML = donutHTML(); $("stDist").innerHTML = distBars(); $("stOrg").innerHTML = orgTable(false); $("stRate").innerHTML = rateBox();
  $("stMap").innerHTML = ART.map(FR(), mapO({ heat: 1, choro: choro(), key: "stat", wheel: "ctrl" }));
  $("stDT").textContent = G.reg ? "Tumanlar kesimida" : "Hududlar kesimida";
}
const choro = () => { if (G.reg) return null; const A = calc(PFR(), 0, 1), o = {}; const by = {}; PFR().forEach(r => { (by[r.reg] = by[r.reg] || []).push(r); }); Object.entries(by).forEach(([k, L]) => o[k] = L.filter(r => r.st === "hal").length / L.length); const v = Object.values(o), mn = Math.min(...v), mx = Math.max(...v); Object.keys(o).forEach(k => o[k] = (o[k] - mn) / ((mx - mn) || 1)); return o; };
function renderDocs() {
  $("nTab").innerHTML = `<table><thead><tr><th>Toifa</th><th>Mas'ul tashkilot</th><th>Muddat</th><th>Ball</th></tr></thead><tbody>${CATS.map(c => `<tr><td><b>${c.n}</b></td><td>${c.o}</td><td>${hrs(c.h)}</td><td>${c.b}</td></tr>`).join("")}</tbody></table>`;
  $("laws").innerHTML = LAWS.map(([k, n, d], i) => `<div class="law"><span class="ic" style="background:var(--brand-50);color:var(--brand)"><i class="ti ${i < 2 ? "ti-scale" : "ti-file-certificate"}"></i></span><div><span class="xs mut" style="font-weight:700">${esc(k)}</span><h3>${esc(n)}</h3><p class="sm mut">${esc(d)}</p></div></div>`).join("");
}
/* ---------- fuqarolar lentasi: ommaviy, shaxsiy ma'lumotsiz ---------- */
let LF = { cat: "all", st: "all" };
function renderLenta() {
  renderCtx();
  const L = FR().filter(r => (LF.cat === "all" || r.c === LF.cat || (CM[r.c] || {}).sec === LF.cat) && (LF.st === "all" || (LF.st === "open" ? r.st !== "hal" : r.st === "hal"))).sort((a, b) => b.tl.at(-1).t - a.tl.at(-1).t);
  $("lF").innerHTML = [["all", "Hammasi"], ["open", "Hal qilinmagan"], ["hal", "Hal qilingan"]].map(([k, l]) => `<button class="chip ${LF.st === k ? "on" : ""}" data-a="lst" data-v="${k}">${l}</button>`).join("") + `<span style="width:1px;background:var(--line);margin:0 4px"></span>` + [["all", "Barcha bo'limlar", ""]].concat(SECS.map(c => [c.id, c.n, c.ic])).map(([k, l, ic]) => `<button class="chip ${LF.cat === k ? "on" : ""}" data-a="lcat" data-v="${k}">${ic ? `<i class="ti ${ic}"></i>` : ""}${l}</button>`).join("");
  $("lN").textContent = num(L.length) + " ta murojaat · " + scopeName(1) + " · " + perName().toLowerCase();
  $("lG").innerHTML = L.slice(0, LN).map(r => { const c = CM[r.c], aft = r.st === "hal" && hasAfter(r);
    return `<article class="lc"><div class="lph">${aft ? `<div class="ba2"><div class="photo">${pic(r, false, { stamp: false })}</div><div class="photo">${pic(r, true, { stamp: false })}</div><span class="bal">OLDIN</span><span class="bar2">KEYIN</span></div>` : `<div class="photo">${pic(r, false, { stamp: false })}</div>`}${tag(r)}</div>
<div class="lb"><div class="lh">${catIc(c, 36)}<div><b>${c.n}</b><span class="xs mut"><i class="ti ti-map-pin"></i> ${esc(r.dist)}${r.reg && r.reg !== "UZ-TK" ? ", " + RM[r.reg].sh.replace(" viloyati", "") : ""}</span></div></div>
<div class="lm"><span><i class="ti ti-clock"></i>${ago(r.t0, now())}</span><span><i class="ti ti-eye"></i>${r.joins + 1} fuqaro ko'rdi</span>${r.st === "hal" ? `<span><i class="ti ti-hourglass-empty"></i>${Math.max(1, Math.round((STORE.doneAt(r) - r.t0) / H))} soatda</span>` : dueChip(r)}</div>
<div class="la"><button class="btn btn-s btn-sm" data-a="lopen" data-id="${r.id}"><i class="ti ti-list-details"></i>Batafsil</button>${r.st !== "hal" ? `<a class="btn btn-p btn-sm" href="https://t.me/faolfuqaro_bot?start=join_${String(r.rid || r.id).replace(/\D/g, "")}" target="_blank" rel="noopener"><i class="ti ti-eye-check"></i>Men ham ko'rdim</a>` : `<span class="xs" style="color:var(--green);font-weight:700"><i class="ti ti-circle-check"></i> Fuqaro tasdiqlagan</span>`}</div></div></article>`; }).join("") || `<p class="mut">Bu hudud va davrda murojaat yo'q.</p>`;
  $("lMore").hidden = L.length <= LN;
}
/* ---------- kirish: Telegram (fuqaro) va OneID (xodim) ---------- */
let LOGIN = { tab: "fuqaro", code: null, st: null, who: null, poll: null, consent: false };
function renderLogin() {
  $("loginArt").innerHTML = `<div class="lgph"><img src="img/${["qish", "bahor", "yoz", "kuz"].includes(UI.season()) ? "fasl-" + UI.season() : "fasl-bahor"}.jpg" alt=""></div>`;
  const L = LOGIN, tg = L.code ? "https://t.me/faolfuqaro_bot?start=login_" + L.code : "";
  $("lgBox").innerHTML = `<div class="ltabs"><button class="${L.tab === "fuqaro" ? "on" : ""}" data-a="ltab" data-v="fuqaro"><i class="ti ti-user-heart"></i>Fuqaro</button><button class="${L.tab === "xodim" ? "on" : ""}" data-a="ltab" data-v="xodim"><i class="ti ti-id-badge-2"></i>Tashkilot xodimi</button></div>`
  + (L.tab === "fuqaro" ? (L.st === "ok" ? `<div class="lok"><span class="ic" style="background:var(--green-50);color:var(--green);width:64px;height:64px;font-size:34px"><i class="ti ti-circle-check"></i></span><h2>Xush kelibsiz${L.who ? ", " + esc(L.who) : ""}!</h2><p class="mut sm">Raqamingiz tasdiqlandi · kabinet ochilmoqda…</p></div>`
    : `<h2>Telegram orqali kirish</h2><p class="mut sm">Parol va SMS kerak emas. Raqamingiz <b>@faolfuqaro_bot</b> da tasdiqlanadi.</p>
<ol class="lsteps"><li><b>Botni oching</b><span><a href="https://t.me/faolfuqaro_bot?start=login" target="_blank" rel="noopener">t.me/faolfuqaro_bot</a> — rasmiy bot</span></li><li><b>«📱 Raqamni ulashish» ni bosing</b><span>Bot 6 xonali kod yuboradi, kod 5 daqiqa amal qiladi</span></li><li><b>Kodni shu yerga kiriting</b><span>Kod bir marta ishlatiladi</span></li></ol>
<a class="btn tgb" href="https://t.me/faolfuqaro_bot?start=login" target="_blank" rel="noopener"><i class="ti ti-brand-telegram"></i>Botni ochish</a>
<label class="otpl">Kirish kodi</label><div class="otp" id="otpW" role="group" aria-label="6 xonali kod">${[0, 1, 2, 3, 4, 5].map(i => `<input data-i="${i}" inputmode="numeric" pattern="[0-9]*" maxlength="1" autocomplete="${i ? "off" : "one-time-code"}" aria-label="${i + 1}-raqam">`).join("")}</div>
${L.err ? `<p class="otperr"><i class="ti ti-alert-circle"></i>${esc(L.err)}</p>` : ""}
<button class="btn btn-p" data-a="wotp" style="width:100%;min-height:52px;margin-top:12px" ${L.busy ? "disabled" : ""}>${L.busy ? "Tekshirilmoqda…" : `<i class="ti ti-login-2"></i>Kirish`}</button>
<p class="xs mut" style="margin-top:12px">Kod kelmadimi? Botda <b>/kod</b> deb yozing.</p>
${LIVE() ? "" : `<div class="demo-n"><i class="ti ti-flask"></i><span>Namuna rejimi: bu ochiq namoyish sahifasi, istalgan 6 xonali kod qabul qilinadi. Haqiqiy murojaatlar @faolfuqaro_bot orqali qabul qilinadi.</span></div>`}
<button class="lnk" data-a="ltab" data-v="xodim">Tashkilot xodimimisiz? OneID orqali kiring</button>`)
  : !L.consent ? `<h2>OneID orqali kirish</h2><p class="mut sm">Hokimlik, mas'ul tashkilot va nazorat xodimlari uchun. Siz <b>id.egov.uz</b> (Yagona identifikatsiya tizimi) sahifasiga yo'naltirilasiz.</p>
<div class="consent"><h4><i class="ti ti-shield-check"></i> Platforma OneID'dan nimalarni oladi</h4><ul><li class="y"><i class="ti ti-check"></i>F.I.Sh. — kabinetda ko'rsatish uchun</li><li class="y"><i class="ti ti-check"></i>Tasdiqlangan foydalanuvchi belgisi</li><li class="y"><i class="ti ti-check"></i>Lavozim/tashkilot — ruxsatlar ro'yxatidan</li><li class="n"><i class="ti ti-x"></i>Pasport ma'lumotlari, manzil, tug'ilgan sana <b>saqlanmaydi</b></li><li class="n"><i class="ti ti-x"></i>JShShIR faqat bir martalik moslik tekshiruvi uchun, ochiq ko'rinishda saqlanmaydi</li></ul></div>
<label class="ck"><input type="checkbox" id="lgAgree"> <span><a href="#maxfiylik">Maxfiylik siyosati</a> va <a href="#nizom">Nizom</a> bilan tanishdim</span></label>
<button class="btn oneidb" data-a="oneid"><span class="oid">One<b>ID</b></span>OneID orqali davom etish<i class="ti ti-external-link"></i></button>
<h4 style="margin:22px 0 10px;font-size:13px" class="mut">DEMO KABINETLAR</h4><div class="demo-roles">${[["markaz", "Hokimlik · Situatsion markaz", "ti-device-desktop-analytics"], ["tashkilot", "Mas'ul tashkilot", "ti-tool"], ["nazorat", "Jamoatchilik nazorati", "ti-eye-check"]].map(([k, l, ic]) => `<a href="#${k}"><i class="ti ${ic}"></i>${l}<i class="ti ti-chevron-right"></i></a>`).join("")}</div>`
  : `<h2>OneID sahifasiga o'tilmoqda</h2><div class="tgw"><div class="spin"></div><div><b>id.egov.uz yangi oynada ochildi</b><span class="xs mut">Login-parol, ERI kaliti yoki mobil ilova orqali tasdiqlang</span></div></div>
<div class="demo-n"><i class="ti ti-info-circle"></i><span>${LIVE() ? "OneID qaytgach, kabinet avtomatik ochiladi." : "Prototipda OneID ulanmagan: buning uchun platforma Raqamli texnologiyalar vazirligida ro'yxatdan o'tib client_id oladi. Hozircha demo kabinetni tanlang."}</span></div>
<div class="demo-roles">${[["markaz", "Hokimlik · Situatsion markaz", "ti-device-desktop-analytics"], ["tashkilot", "Mas'ul tashkilot", "ti-tool"], ["nazorat", "Jamoatchilik nazorati", "ti-eye-check"]].map(([k, l, ic]) => `<a href="#${k}"><i class="ti ${ic}"></i>${l}<i class="ti ti-chevron-right"></i></a>`).join("")}</div><button class="lnk" data-a="oidback">Orqaga</button>`);
}
async function webOtp(code) {
  if (LOGIN.busy) return;
  if (!/^\d{6}$/.test(code)) { LOGIN.err = "6 ta raqamni kiriting"; renderLogin(); return; }
  LOGIN.busy = true; LOGIN.err = ""; renderLogin();
  try {
    if (LIVE()) { const j = await STORE.login(code); if (!j.ok) throw new Error(j.error || "Kod noto'g'ri"); LOGIN.who = j.name; }
    else { await new Promise(r => setTimeout(r, 600)); LOGIN.who = "Dilshoda"; }
    LOGIN.st = "ok"; LOGIN.busy = false; renderLogin(); setTimeout(() => location.href = "ilova.html#home", 1300); return;
  } catch (e) { LOGIN.err = e.message || "Bog'lanib bo'lmadi"; }
  LOGIN.busy = false; renderLogin(); setTimeout(() => { const f = document.querySelector("#otpW input"); f && f.focus(); }, 40);
}
addEventListener("otp:done", e => { if (e.target.id === "otpW") webOtp(e.detail); });

/* ================= DASHBOARD ================= */
const ROLES = {
  markaz: { t: "Hokimlik", sub: "Situatsion markaz", who: ["Bekzod Saidov", "Hokimlik operatori", "BS"], ic: "ti-device-desktop-analytics",
    menu: [["", "Umumiy ko'rinish", "ti-layout-dashboard"], ["xarita", "Jonli xarita", "ti-map-2"], ["eskalatsiya", "Eskalatsiya", "ti-arrow-big-up-lines", "late"], ["tashkilotlar", "Tashkilotlar", "ti-building-community"], ["tumanlar", "Hududlar", "ti-map-pins"], ["hisobot", "Hisobotlar", "ti-file-analytics"]] },
  tashkilot: { t: "Mas'ul tashkilot", sub: "Tashkilot paneli", who: ["Rustam Qodirov", "Dispetcher", "RQ"], ic: "ti-tool",
    menu: [["", "Murojaatlar taxtasi", "ti-layout-kanban", "new"], ["royxat", "Ro'yxat", "ti-list-details"], ["xarita", "Xarita", "ti-map-2"], ["brigadalar", "Brigadalar", "ti-users-group"], ["korsatkich", "Ko'rsatkichlar", "ti-chart-donut"]] },
  nazorat: { t: "Jamoatchilik nazorati", sub: "OAV va prokuratura", who: ["Malika Yusupova", "Jurnalist, kuzatuvchi", "MY"], ic: "ti-eye-check",
    menu: [["", "Kechikkanlar", "ti-alarm", "late"], ["reyting", "Tashkilotlar reytingi", "ti-trophy"], ["qayta", "Qayta ochilganlar", "ti-refresh-alert", "re"], ["ochiq", "Ochiq ma'lumot", "ti-database-export"]] }
};
let DROLE = "markaz", DTAB = "", ORG = ORGS[0], OPEN = null, FORM = null, DD = null, DF = { st: "all" }, NEWN = 0, FILE = null;
const orgR = () => DROLE === "tashkilot" ? ACT().filter(r => CM[r.c].o === ORG) : ACT();
const cnt = k => k === "late" ? RG().filter(STORE.late).length : k === "new" ? RG().filter(r => r.st === "yangi" && (DROLE !== "tashkilot" || CM[r.c].o === ORG)).length : k === "re" ? RG().filter(r => r.st === "qayta").length : 0;
function shell() {
  const R = ROLES[DROLE], se = UI.SEASONS[UI.season()];
  $("dash").classList.toggle("mini", !!UI.st.mini);
  $("side").innerHTML = `<a class="brand" href="#home" title="Ochiq portal">${ART.brand(38, R.sub)}</a>
<div class="rolebox"><button class="rolebtn" data-a="rolemenu" aria-haspopup="true"><span class="av">${R.who[2]}</span><div><b>${R.who[0]}</b><span class="r">${R.t} · ${R.who[1]}</span></div><i class="ti ti-selector"></i></button>
${DD === "role" ? `<div class="rolemenu">${Object.entries(ROLES).map(([k, v]) => `<a href="#${k}" class="${k === DROLE ? "on" : ""}"><i class="ti ${v.ic}"></i>${v.t}</a>`).join("")}<a href="ilova.html"><i class="ti ti-user-heart"></i>Fuqaro (mobil ilova)</a></div>` : ""}</div>
<h5>${R.sub.toUpperCase()}</h5><nav>${R.menu.map(([k, l, ic, c]) => { const n = c ? cnt(c) : 0; return `<a href="#${DROLE}${k ? "-" + k : ""}" class="${k === DTAB ? "on" : ""}" title="${l}"><i class="ti ${ic}"></i><span class="lbl">${l}</span>${n ? `<span class="cnt">${n}</span>` : ""}</a>`; }).join("")}</nav>
<h5>OCHIQ PORTAL</h5><nav><a href="#xarita" title="Ochiq xarita"><i class="ti ti-world"></i><span class="lbl">Ochiq xarita</span></a><a href="#nizom" title="Nizom"><i class="ti ti-file-certificate"></i><span class="lbl">Nizom</span></a><a href="ilova.html" title="Mobil ilova"><i class="ti ti-device-mobile"></i><span class="lbl">Mobil ilova</span></a><a href="https://t.me/faolfuqaro_bot" target="_blank" rel="noopener" title="Telegram bot"><i class="ti ti-brand-telegram"></i><span class="lbl">Telegram bot</span></a></nav>
<button class="seasonc" data-ui="open"><div><b><i class="ti ${se.ic}"></i>${se.n} mavzusi</b><span>${se.t}</span></div></button>
<div class="sidef"><button data-a="mini" aria-label="Menyuni yig'ish" title="Menyuni yig'ish"><i class="ti ti-layout-sidebar-left-collapse"></i></button>${UI.button("")}<a href="#home" title="Chiqish" aria-label="Chiqish"><i class="ti ti-logout"></i></a></div>`;
  const pg = R.menu.find(m => m[0] === DTAB) || R.menu[0], ev = events();
  $("topb").innerHTML = `<div class="crumb"><i class="ti ${pg[2]}" style="color:var(--brand);font-size:20px"></i>${pg[1]}<span>· ${R.sub}</span></div>
<label class="search"><i class="ti ti-search"></i><input id="q" placeholder="Raqam, manzil yoki toifa…" aria-label="Qidiruv" autocomplete="off"><div class="sres" id="sres" hidden></div></label>
<span class="live ${LIVE() ? "" : "demo"}">${LIVE() ? "Jonli · @" + esc(STORE.bot()) : "Demo rejim"}</span><span style="flex:1"></span><span class="sm mut" style="white-space:nowrap">${today()}</span>
${UI.button()}
<div class="tbx"><button class="iconb" data-a="bell" aria-label="Bildirishnomalar"><i class="ti ti-bell"></i>${NEWN ? `<span class="dot"></span>` : ""}</button>${DD === "bell" ? `<div class="ddn"><h4>Bildirishnomalar <span class="tag t-blue">${ev.length}</span></h4>${ev.map(([e, r]) => { const [ic, col] = TLI[e.s] || TLI.yangi; return `<button class="nt" data-a="open" data-id="${r.id}"><span class="ic" style="background:${col}1c;color:${col}"><i class="ti ${ic}"></i></span><span><b>${esc(r.id)} · ${CM[r.c].n}</b><span class="mut">${esc(e.n)} · ${ago(e.t, now())}</span></span></button>`; }).join("") || `<p class="mut sm" style="padding:16px">Hozircha yo'q</p>`}</div>` : ""}</div>
<div class="prof"><span class="av" style="width:34px;height:34px;border-radius:11px;font-size:13px">${R.who[2]}</span><div><b>${R.who[0]}</b><span>${R.who[1]}</span></div></div>`;
}
const events = () => RG().filter(r => now() - r.tl.at(-1).t < 30 * D).flatMap(r => r.tl.map(e => [e, r])).sort((a, b) => b[0].t - a[0].t).slice(0, 8);
const greet = () => { const h = new Date().getHours(); return h < 5 ? "Xayrli tun" : h < 11 ? "Xayrli tong" : h < 18 ? "Xayrli kun" : "Xayrli kech"; };
const banner = (h, p, st) => { const se = UI.SEASONS[UI.season()]; return `<div class="banner"><div><span class="schip"><i class="ti ${se.ic}"></i>${se.n} · ${today()}</span><h1>${h}</h1><p>${p}</p></div><div class="bstats">${st.map(([v, l]) => `<div><b>${v}</b><span>${l}</span></div>`).join("")}</div></div>`; };
const head = (h, p, right = "") => `<div class="dh"><div><h1>${h}</h1><p>${p} · ${sample()}</p></div><div class="acts">${right}</div></div>`;
const botCard = () => LIVE() ? "" : `<div class="botc"><span class="ic" style="background:#229ED9;color:#fff;width:46px;height:46px;font-size:24px"><i class="ti ti-brand-telegram"></i></span><div style="flex:1;min-width:220px"><b>Jonli rejim: @faolfuqaro_bot</b><div class="sm mut">Murojaat yuborish uchun Telegram botni oching. Bu ochiq namoyish sahifasida <b>namunaviy ma'lumotlar</b> ko'rsatilmoqda.</div></div><a class="btn btn-s btn-sm" href="https://t.me/faolfuqaro_bot" target="_blank" rel="noopener"><i class="ti ti-external-link"></i>Botni ochish</a></div>`;
function mapPage(list, dark) {
  list = list.filter(r => r.st !== "hal" || FR().includes(r));
  const l2 = list.filter(r => DF.st === "all" || (DF.st === "open" && r.st !== "hal") || (DF.st === "late" && STORE.late(r)) || r.st === DF.st), r = l2.find(x => x.id === SEL) || l2[0];
  return `<div class="mapfullp"><div class="mp">${ART.map(l2, mapO({ sel: r && r.id, dark, heat: dark, key: "dm" + DROLE }))}<div class="mchips">${FST.map(([k, l]) => `<button class="chip ${DF.st === k ? "on" : ""}" data-a="dfst" data-v="${k}">${l} · ${list.filter(x => k === "all" || (k === "open" && x.st !== "hal") || (k === "late" && STORE.late(x)) || x.st === k).length}</button>`).join("")}</div></div><div class="det">${r ? detail(r, DROLE === "tashkilot" ? "org" : "view") : `<p class="mut" style="padding:22px">Murojaat yo'q.</p>`}</div></div>`;
}
const COLS = [["yangi", "Yangi", "#F59E0B"], ["qabul", "Qabul qilingan", "#3B82F6"], ["ishda", "Bajarilmoqda", "#8B5CF6"], ["rejada", "Rejada", "#64748B"], ["tasdiq", "Tasdiq kutilmoqda", "#06B6D4"], ["hal", "Hal qilindi", "#22C55E"]];
const orgSel = () => `<select id="orgSel" aria-label="Tashkilot" style="border:1px solid var(--line);border-radius:10px;padding:8px 10px;background:#fff;font-weight:700;font-size:14px;min-height:40px">${ORGS.map(o => `<option ${o === ORG ? "selected" : ""}>${o}</option>`).join("")}</select>`;
const BRIG = () => ["Brigada 1", "Brigada 2", "Brigada 3", "Brigada 4"].map((b, i) => { const rs = orgR().filter(r => r.brig === b), h = rs.filter(r => r.st === "hal").length; return { b, n: rs.length, h, w: rs.filter(r => r.st === "ishda").length, p: LIVE() ? (rs.length ? Math.round(h / rs.length * 100) : 0) : [96, 91, 84, 77][(i + ORG.length) % 4] }; }).sort((a, b) => b.p - a.p);
const PAGES = {
  markaz() {
    const m = M(), urg = ACT().filter(r => (CM[r.c].urgent && !["hal", "tasdiq"].includes(r.st)) || STORE.late(r)).sort((a, b) => STORE.left(a) - STORE.left(b)).slice(0, 30);
    return banner(greet() + ", Bekzod", `${esc(scopeName())} · ${perName().toLowerCase()}: ${num(m.total)} ta murojaat, ${num(m.work)} tasi ishda, ${m.late} tasining muddati o'tgan.`, [[num(m.total), "murojaat"], [m.hp + "%", "hal qilingan"], [m.avg + " soat", "o'rtacha muddat"]]) + botCard()
      + `<div class="dk">${kpiCards([["Murojaatlar", m.total, C.br, "ti-inbox", m.IN.slice(-14), dTxt(m.delta)], ["Ishda", m.work, "#8B5CF6", "ti-tool", null, "bugun kelgan: " + m.today], ["Muddati o'tgan", m.late, "#E11D48", "ti-alarm", m.LATE.slice(-14), m.hok + " hokimlikda · " + m.prok + " prokuraturada"], ["Hal qilindi", m.hal, "#16A34A", "ti-circle-check", m.OUT.slice(-14), m.hp + "% ulush"], ["O'rtacha muddat", m.avg, "#D97706", "ti-clock-hour-4", null, m.ot + "% o'z vaqtida", " soat"], ["Qoniqish", m.sat, "#0891B2", "ti-mood-happy", null, "fuqaro bahosi", "%"]])}</div>
<div class="g-map"><div class="darkmap">${ART.map(ACT().filter(r => r.st !== "hal" || FR().includes(r)), mapO({ dark: 1, heat: 1, key: "mz" }))}<div class="ov"><div>${LEG.filter((_, i) => i !== 1 && i !== 3).map(([c, l]) => `<span><i class="d" style="background:${c}"></i>${l}</span>`).join("")}</div><div><i class="ti ti-flame" style="color:#ff8a00"></i>Issiqlik: ochiq murojaatlar zichligi</div></div></div>
<div class="panel" style="padding:18px"><h3>Shoshilinch va eskalatsiya <span class="tag t-red">${urg.length} ta</span></h3><div class="alerts">${urg.map(r => `<div class="al ${CM[r.c].urgent ? "urg" : ""}" data-a="open" data-id="${r.id}" tabindex="0">${catIc(CM[r.c], 38)}<div><b>${CM[r.c].n} · ${esc(r.dist)}</b><span class="xs mut">${esc(r.id)} · ${CM[r.c].o}</span><div>${dueChip(r)}</div></div>${STORE.late(r) ? `<div style="text-align:right"><div class="escal">${[1, 2, 3].map(k => `<i class="${STORE.level(r) >= k ? "on" : ""}"></i>`).join("")}</div><span class="xs mut">${STORE.level(r)}-bosqich</span></div>` : `<span class="tag t-red">Shoshilinch</span>`}</div>`).join("") || `<p class="mut sm">Shoshilinch murojaat yo'q.</p>`}</div></div></div>
<div class="g3"><div class="panel"><h3>Murojaatlar dinamikasi <span class="lg" style="display:flex;gap:14px;font-weight:600"><div><i style="background:var(--brand)"></i>Kelgan</div><div><i style="background:#22C55E"></i>Hal qilingan</div><div><i style="background:#E11D48"></i>Muddati o'tgan</div></span></h3>${lineHTML()}</div><div class="panel"><h3>Toifalar</h3><div class="dn">${donutHTML()}</div></div></div>
<div class="grid2"><div class="panel"><h3>Tashkilotlar SLA nazorati</h3><div class="scroll">${orgTable(true)}</div></div><div class="panel"><h3>${G.reg ? "Tumanlar" : "Hududlar"} reytingi <a class="sm" href="#markaz-tumanlar" style="font-weight:700">Barchasi</a></h3>${distBars(8)}</div></div>`;
  },
  "markaz-xarita": () => head("Jonli xarita", "Hududni xaritadan bosib tanlang, g'ildirak bilan yaqinlashtiring") + mapPage(ACT(), true),
  "markaz-eskalatsiya"() {
    const L = ACT().filter(STORE.late), n = k => L.filter(r => STORE.level(r) === k).length;
    return head("Eskalatsiya", "Muddati o'tgan murojaatlar bosqichma-bosqich yuqoriga ko'tariladi") + `<div class="lvls">${[["1-bosqich · Tashkilot rahbari", n(1), "Muddat o'tishi bilan", "linear-gradient(135deg,#d97706,#b45309)", "ti-user-exclamation"], ["2-bosqich · Tuman hokimligi", n(2), "Muddat 2 baravar o'tganda", "linear-gradient(135deg,#e11d48,#9f1239)", "ti-building-bank"], ["3-bosqich · Xalq qabulxonasi, prokuratura", n(3), "Muddat 3 baravar o'tganda", "linear-gradient(135deg,#7c3aed,#4c1d95)", "ti-scale"]].map(([t, v, s, bg, ic]) => `<div class="lvl" style="background:${bg}"><h4><i class="ti ${ic}"></i>${t}</h4><b data-n="${v}">${v}</b><span>${s}</span></div>`).join("")}</div><div class="panel"><h3>Muddati o'tgan murojaatlar</h3><div class="scroll">${lateTable(L.sort((a, b) => STORE.level(b) - STORE.level(a)))}</div></div>`;
  },
  "markaz-tashkilotlar": () => head("Tashkilotlar", "Reyting: hal qilingan ulush 50%, o'z vaqtida 35%, qayta ochilmagan 15%") + `<div class="ocards">${STORE.allOrgs(FR()).map(s => `<div class="panel ocard">${ART.ring(s.score, s.score >= 70 ? "#16A34A" : s.score >= 45 ? "#D97706" : "#E11D48", 72)}<div><h3>${s.o}</h3><div class="m"><span>${s.n} murojaat</span><span>${s.hp}% hal</span><span style="color:${s.late ? "var(--red)" : "inherit"}">${s.late} kechikkan</span><span>${s.re} qayta</span></div></div></div>`).join("")}</div><div class="panel"><h3>SLA jadvali</h3><div class="scroll">${orgTable(true)}</div></div>`,
  "markaz-tumanlar"() {
    const A = M().areas, top = A[0], low = A[A.length - 1];
    return head(G.reg ? "Tumanlar" : "Hududlar", G.reg ? esc(scopeName()) + " tumanlari kesimida" : "14 hudud kesimida · xaritada rang — hal qilingan ulush") + `<div class="hgrid"><div class="panel hmap">${ART.map(FR(), mapO({ heat: 0, choro: choro(), key: "hud" }))}<div class="hleg"><span>Hal qilingan ulush</span><i></i><span>past</span><span>yuqori</span></div></div>
<div class="panel"><h3>Eng yaxshi va eng past</h3>${top ? `<div class="hbest"><div class="g"><i class="ti ti-trophy"></i><b>${esc(top.n)}</b><span>${top.v}% hal · ${num(top.c)} murojaat</span></div>${low && low !== top ? `<div class="r"><i class="ti ti-alert-triangle"></i><b>${esc(low.n)}</b><span>${low.v}% hal · ${low.late} kechikkan</span></div>` : ""}</div>` : ""}${distBars(G.reg ? 30 : 14)}</div></div>
<div class="panel" style="margin-top:16px"><h3>Batafsil jadval <span class="sample">${perName()}</span></h3><div class="scroll"><table><thead><tr><th>${G.reg ? "Tuman" : "Hudud"}</th><th>Murojaat</th><th>Hal qilingan</th><th>O'rtacha muddat</th><th>Kechikkan</th><th>Qoniqish</th><th></th></tr></thead><tbody>${A.map(d => `<tr class="trow" data-a="${G.reg ? "g-dis" : "g-reg"}" data-v="${d.id}"><td><b>${esc(d.n)}</b></td><td>${num(d.c)}</td><td><div class="prog"><div class="bar"><i style="width:${d.v}%"></i></div><b>${d.v}%</b></div></td><td>${d.avg == null ? "—" : d.avg + " soat"}</td><td style="color:${d.late ? "var(--red)" : "inherit"};font-weight:700">${d.late}</td><td>${d.sat == null ? "—" : d.sat + "%"}</td><td><i class="ti ti-chevron-right mut"></i></td></tr>`).join("") || `<tr><td colspan="7" class="mut">Ma'lumot yo'q</td></tr>`}</tbody></table></div></div>`;
  },
  "markaz-hisobot"() {
    const m = M();
    return head("Hisobotlar", "Rahbariyat va OAV uchun tayyor ma'lumot", `<button class="btn btn-s btn-sm" data-a="copyjson"><i class="ti ti-braces"></i>JSON</button><button class="btn btn-p btn-sm" data-a="copycsv"><i class="ti ti-file-spreadsheet"></i>CSV nusxalash</button>`) + `<div class="dk">${kpiCards([["Jami", m.total, C.br, "ti-message-report"], ["Hal qilingan", m.hp, "#16A34A", "ti-circle-check", null, "", "%"], ["O'z vaqtida", m.ot, "#0891B2", "ti-clock-check", null, "", "%"], ["Muddati o'tgan", m.late, "#E11D48", "ti-alarm"], ["Qayta ochilgan", m.re, "#D97706", "ti-refresh-alert"], ["Qoniqish", m.sat, "#7C3AED", "ti-mood-happy", null, "", "%"]])}</div><div class="g3"><div class="panel"><h3>Dinamika</h3>${lineHTML(260)}</div><div class="panel"><h3>Toifalar</h3><div class="dn">${donutHTML()}</div></div></div>`;
  },
  tashkilot() {
    const rs = orgR(), st = STORE.orgStats(ORG, FR());
    return head("Murojaatlar taxtasi", orgSel(), `<a class="btn btn-s btn-sm" href="#tashkilot-xarita"><i class="ti ti-map-2"></i>Xaritada</a><a class="btn btn-s btn-sm" href="#tashkilot-brigadalar"><i class="ti ti-users"></i>Brigadalar</a>`) + botCard()
      + `<div class="dk">${kpiCards([["Yangi", rs.filter(r => r.st === "yangi").length, "#F59E0B", "ti-inbox"], ["Ishda", rs.filter(r => ["qabul", "ishda", "qayta"].includes(r.st)).length, "#8B5CF6", "ti-tool"], ["Kechikkan", st.late, "#E11D48", "ti-alarm"], ["Tasdiq kutilmoqda", rs.filter(r => r.st === "tasdiq").length, "#0891B2", "ti-photo-check"], ["Hal qilingan", st.hp, "#16A34A", "ti-circle-check", null, "", "%"], ["Reyting", st.score, C.br, "ti-trophy", null, "", "/100"]])}</div>
<div class="kan">${COLS.map(([k, l, c]) => { const items = rs.filter(r => r.st === k || (k === "qabul" && r.st === "qayta")).sort((a, b) => STORE.left(a) - STORE.left(b)); return `<div class="col"><h4><i style="width:9px;height:9px;border-radius:50%;background:${c}"></i>${l}<span>${items.length}</span></h4>${items.map(r => `<button class="tk" data-a="open" data-id="${r.id}"><div class="photo">${pic(r, ["tasdiq", "hal"].includes(r.st) && hasAfter(r), { stamp: false })}</div><div style="display:flex;justify-content:space-between;gap:6px;margin-bottom:4px"><span class="xs mut" style="font-weight:700">${esc(r.id)}</span>${r.st === "qayta" ? `<span class="tag t-red">Qayta</span>` : CM[r.c].urgent ? `<span class="tag t-red">Shoshilinch</span>` : ""}</div><b>${CM[r.c].n}</b><div class="xs mut" style="margin-top:2px">${esc(r.addr)}</div><div class="ft">${dueChip(r)}<span>${r.joins ? `<i class="ti ti-users"></i> ${r.joins}` : ""}</span></div></button>`).join("") || `<p class="xs mut" style="padding:6px">Bo'sh</p>`}</div>`; }).join("")}</div>`;
  },
  "tashkilot-royxat": () => head("Ro'yxat", orgSel()) + `<div class="panel"><div class="scroll"><table><thead><tr><th>Murojaat</th><th>Toifa</th><th>Manzil</th><th>Holat</th><th>Muddat</th><th>Brigada</th></tr></thead><tbody>${orgR().sort((a, b) => b.t0 - a.t0).map(r => `<tr class="trow" data-a="open" data-id="${r.id}"><td><b>${esc(r.id)}</b><div class="xs mut">${fd(r.t0)}</div></td><td>${CM[r.c].n}</td><td class="sm">${esc(r.addr)}</td><td>${tag(r)}</td><td>${dueChip(r)}</td><td>${esc(r.brig)}</td></tr>`).join("") || `<tr><td colspan="6" class="mut">Murojaat yo'q</td></tr>`}</tbody></table></div></div>`,
  "tashkilot-xarita": () => head("Xarita", orgSel()) + mapPage(orgR(), false),
  "tashkilot-brigadalar": () => head("Brigadalar", orgSel()) + `<div class="grid2"><div class="panel"><h3>Reyting <span class="sample">oy yakunida e'lon qilinadi</span></h3>${BRIG().map((x, i) => `<div style="display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:12px;align-items:center;padding:10px 0;border-bottom:1px solid var(--line-2)"><span class="av" style="width:34px;height:34px;font-size:13px;${i === 0 ? "background:linear-gradient(135deg,#f59e0b,#ea580c)" : ""}">${i === 0 ? '<i class="ti ti-crown"></i>' : i + 1}</span><div><b style="font-size:14px">${x.b}</b><div class="bar" style="margin-top:6px"><i style="width:${x.p}%"></i></div></div><div style="text-align:right"><b>${x.p}%</b><div class="xs mut">${x.h} ta yopilgan</div></div></div>`).join("")}</div><div class="panel"><h3>Hozir joyida</h3>${orgR().filter(r => r.st === "ishda").map(r => `<div class="al" data-a="open" data-id="${r.id}" tabindex="0" style="margin-bottom:8px">${catIc(CM[r.c], 38)}<div><b>${esc(r.brig)} · ${CM[r.c].n}</b><span class="xs mut">${esc(r.addr)}</span></div>${dueChip(r)}</div>`).join("") || `<p class="mut sm">Hozir joyida brigada yo'q.</p>`}</div></div>`,
  "tashkilot-korsatkich"() { const s = STORE.orgStats(ORG, FR()); return head("Ko'rsatkichlar", orgSel()) + `<div class="grid2"><div class="panel ocard">${ART.ring(s.score, s.score >= 70 ? "#16A34A" : s.score >= 45 ? "#D97706" : "#E11D48", 96)}<div><h3 style="font-size:18px">${s.o}</h3><div class="m"><span>${s.n} murojaat</span><span>${s.hp}% hal qilingan</span><span>${s.op}% o'z vaqtida</span><span>${s.re} qayta ochilgan</span><span>${s.av == null ? "—" : Math.round(s.av) + " soat"} o'rtacha</span></div></div></div><div class="panel"><h3>Fuqarolar bahosi</h3>${rateBox()}</div></div><div class="panel" style="margin-top:16px"><h3>Boshqa tashkilotlar bilan solishtirish</h3><div class="scroll">${orgTable(true)}</div></div>`; },
  nazorat() {
    const m = M(), L = ACT().filter(r => STORE.late(r) || r.st === "qayta");
    return banner("Jamoatchilik nazorati", "OAV, bloggerlar va prokuratura uchun: kim muddatni o'tkazdi, kim «bajarildi» deb yopdi-yu, muammo qoldi.", [[m.late, "muddati o'tgan"], [m.hok, "hokimlikda"], [m.prok, "prokuraturada"]])
      + `<div class="dk">${kpiCards([["Muddati o'tgan", m.late, "#E11D48", "ti-alarm"], ["Hokimlikka ko'tarilgan", m.hok, "#D97706", "ti-arrow-big-up-lines"], ["Prokuraturaga", m.prok, "#7C3AED", "ti-scale"], ["Qayta ochilgan", m.re, "#0891B2", "ti-refresh-alert"], ["O'z vaqtida", m.ot, "#16A34A", "ti-clock-check", null, "", "%"], ["Qoniqish", m.sat, C.br, "ti-mood-happy", null, "", "%"]])}</div><div class="panel"><h3>Muddati o'tgan va qayta ochilgan murojaatlar <span class="sm mut" style="font-weight:600">rahbar → hokimlik → xalq qabulxonasi va prokuratura</span></h3><div class="scroll">${lateTable(L)}</div></div>`;
  },
  "nazorat-reyting": () => head("Tashkilotlar reytingi", "Raqamlar ochiq, xulosani jamoatchilik chiqaradi") + `<div class="grid2"><div class="panel"><h3>Reyting</h3><div class="scroll">${orgTable(true)}</div></div><div class="panel"><h3>Fuqarolar natijani qanday baholadi</h3>${rateBox()}</div></div>`,
  "nazorat-qayta"() { const L = FR().filter(STORE.reopened).sort((a, b) => b.t0 - a.t0).slice(0, 60); return head("Qayta ochilganlar", "Tashkilot «bajarildi» degan, fuqaro esa rad etgan murojaatlar") + `<div class="rcards">${L.map(r => `<div class="rcd" data-a="open" data-id="${r.id}" tabindex="0"><div class="ba"><div class="photo">${pic(r, false)}</div><div class="photo">${pic(r, hasAfter(r), hasAfter(r) ? {} : { stamp: false })}</div></div><div class="in"><div style="display:flex;justify-content:space-between;gap:8px"><b>${esc(r.id)} · ${CM[r.c].n}</b>${tag(r)}</div><div class="sm mut" style="margin-top:4px">${CM[r.c].o} · ${esc(r.dist)}</div><p class="sm" style="margin-top:8px;color:var(--red);font-weight:600"><i class="ti ti-refresh-alert"></i> ${esc((r.tl.find(e => e.s === "qayta") || {}).n || "")}</p></div></div>`).join("") || `<p class="mut">Qayta ochilgan murojaat yo'q.</p>`}</div>`; },
  "nazorat-ochiq": () => head("Ochiq ma'lumot", "Anonimlashtirilgan: arizachi ko'rsatilmaydi, koordinata yaxlitlangan", `<button class="btn btn-s btn-sm" data-a="copyjson"><i class="ti ti-braces"></i>JSON</button><button class="btn btn-p btn-sm" data-a="copycsv"><i class="ti ti-file-spreadsheet"></i>CSV nusxalash</button>`) + `<div class="g3"><div class="panel"><h3>Dinamika</h3>${lineHTML(250)}</div><div class="panel"><h3>Ma'lumot tarkibi</h3><ul class="sm" style="padding-left:18px;color:var(--ink-2);display:grid;gap:8px;margin:0"><li>Murojaat raqami, toifa, mas'ul tashkilot, tuman</li><li>Holat, yuborilgan vaqt, muddat, bajarilgan vaqt</li><li>Qo'shilgan fuqarolar soni, eskalatsiya bosqichi</li><li>Arizachining ismi, telefoni va aniq manzili <b>kiritilmaydi</b></li></ul></div></div><div class="panel" style="margin-top:16px"><h3>Xarita</h3><div style="position:relative;height:440px;border-radius:14px;overflow:hidden">${ART.map(FR(), mapO({ heat: 1, key: "och" }))}</div></div>`
};
function actions(r) {
  let a = "";
  if (r.st === "yangi") a = `<button class="btn btn-p btn-sm" data-a="acc" data-id="${r.id}"><i class="ti ti-check"></i>Qabul qilish</button>`;
  if (r.st === "qabul" || r.st === "qayta") a = `<button class="btn btn-p btn-sm" data-a="go" data-id="${r.id}"><i class="ti ti-truck"></i>Brigadani yuborish</button><button class="btn btn-s btn-sm" data-a="plan" data-id="${r.id}"><i class="ti ti-calendar"></i>Rejaga kiritish</button>`;
  if (r.st === "ishda" || r.st === "rejada") a = `<button class="btn btn-ok btn-sm" data-a="done" data-id="${r.id}"><i class="ti ti-photo-check"></i>Bajarildi</button>`;
  if (r.st === "tasdiq") a = `<span class="sm mut"><i class="ti ti-hourglass"></i> Fuqaro tasdig'i kutilmoqda (72 soat). Javob bo'lmasa avtomatik tasdiqlanadi.</span>`;
  let f = "";
  if (FORM === "go") f = `<div class="frm"><label>Brigada<select id="fBrig">${["Brigada 1", "Brigada 2", "Brigada 3", "Brigada 4"].map(b => `<option>${b}</option>`).join("")}</select></label><div class="acts"><button class="btn btn-p btn-sm" data-a="gook" data-id="${r.id}">Yuborish</button><button class="btn btn-s btn-sm" data-a="fx">Bekor</button></div></div>`;
  if (FORM === "plan") f = `<div class="frm"><label>Bajarish sanasi (90 kungacha)<input type="date" id="fDate"></label><label>Sabab<textarea id="fNote" rows="2">Kapital ta'mirlash rejasiga kiritildi</textarea></label><div class="acts"><button class="btn btn-p btn-sm" data-a="planok" data-id="${r.id}">Saqlash</button><button class="btn btn-s btn-sm" data-a="fx">Bekor</button></div></div>`;
  if (FORM === "done" || FORM === "done2") f = `<div class="frm">${FORM === "done2" ? `<div class="photo" style="height:170px">${FILE ? `<img src="${FILE.url}" alt="Keyingi holat">` : pic(r, true)}</div><span class="sm" style="color:var(--green);font-weight:700"><i class="ti ti-map-pin-check"></i> ${FILE ? "Surat tanlandi: " + esc(FILE.file.name) : "GPS mos: muammo nuqtasidan 14 m · AI: muammo bartaraf etilgan (94%)"}</span>` : LIVE() ? `<label class="upl"><span class="ic" style="background:var(--brand-50);color:var(--brand)"><i class="ti ti-camera"></i></span><span><b>Keyingi holat suratini tanlang</b><br><span class="xs mut">Majburiy · fuqaroga tasdiq uchun yuboriladi</span></span><input type="file" id="fFile" accept="image/*"></label>` : `<button class="upl" data-a="cap"><span class="ic" style="background:var(--brand-50);color:var(--brand)"><i class="ti ti-camera"></i></span><span><b>Keyingi holat surati</b><br><span class="xs mut">Majburiy · ilova kamerasi orqali, nuqtadan 100 m ichida</span></span></button>`}<label>Izoh<textarea id="fDone" rows="2">Muammo to'liq bartaraf etildi</textarea></label><div class="acts"><button class="btn btn-ok btn-sm" data-a="doneok" data-id="${r.id}" ${FORM === "done2" ? "" : "disabled"}>Fuqaroga tasdiqqa yuborish</button><button class="btn btn-s btn-sm" data-a="fx">Bekor</button></div></div>`;
  return `<div class="acts" style="margin-top:6px">${a}</div>${f}`;
}
function openDrawer(id, mode) {
  OPEN = id; const r = S.R.find(x => x.id === id); if (!r) return;
  mode = mode || (!$("portal").hidden ? "public" : DROLE === "tashkilot" ? "org" : "view");
  $("drawerPn").innerHTML = `<div class="hd"><div><span class="xs mut" style="font-weight:700">${esc(r.id)}</span><div>${tag(r)}</div></div><button class="iconb" data-a="close" aria-label="Yopish"><i class="ti ti-x"></i></button></div>` + detail(r, mode, 1);
  $("drawer").classList.add("on");
}
function renderDash(keep) {
  shell(); renderCtx();
  const k = DROLE + (DTAB ? "-" + DTAB : ""), el = $("dmainc"), y = scrollY;
  el.className = "main" + (keep ? "" : " rise"); el.innerHTML = (PAGES[k] || PAGES[DROLE])();
  UI.count(el); if (keep) scrollTo(0, y);
}

/* ================= ROUTER ================= */
const PV = ["home", "xarita", "imtiyozlar", "lenta", "statistika", "nizom", "qonunchilik", "maxfiylik", "kirish", "qollanma", "hamkorlik", "hisobot"];
let LASTH = "";
function route(keep) {
  const h = location.hash.slice(1) || (LIVE() ? "markaz" : "home"), nz = /^n\d+$/.test(h), [rl, ...tb] = h.split("-");
  const isD = !!ROLES[rl];
  $("portal").hidden = isD; $("dash").hidden = !isD;
  if (isD) { delete document.body.dataset.view; if (rl !== DROLE || tb.join("-") !== DTAB) { DF.st = "all"; if (keep !== true) SEL = null; } DROLE = rl; DTAB = tb.join("-"); if (!ROLES[rl].menu.some(m => m[0] === DTAB)) DTAB = ""; DD = null; renderDash(keep === true); }
  else {
    const v = PV.includes(h) ? h : nz ? "nizom" : "home";
    PV.forEach(x => $("v-" + x).hidden = x !== v);
    $("pfoot").hidden = v === "kirish" || v === "xarita";
    document.querySelectorAll("#pnav a,.ptabs a").forEach(a => a.classList.toggle("on", a.getAttribute("href") === "#" + v));
    document.body.classList.remove("navon"); document.body.dataset.view = v;
    ({ home: renderHome, xarita: renderMap, imtiyozlar: renderImtiyoz, lenta: renderLenta, statistika: renderStats, nizom: renderDocs, qonunchilik: renderDocs, maxfiylik: () => {}, kirish: renderLogin, qollanma: renderQollanma, hamkorlik: renderHamkorlik, hisobot: renderHisobot })[v]();
    UI.count($("v-" + v));
  }
  if (keep !== true) { if (nz) setTimeout(() => $(h)?.scrollIntoView(), 0); else if (h !== LASTH) scrollTo(0, 0); }
  LASTH = h;
}
const soft = () => { if ($("drawer").classList.contains("on") && FORM) return; route(true); if (OPEN && $("drawer").classList.contains("on")) openDrawer(OPEN); };
addEventListener("hashchange", () => route());
addEventListener("scroll", () => { const c = document.getElementById("fxcv"); if (c) c.style.opacity = Math.max(0, 1 - scrollY / 520).toFixed(2); }, { passive: true });
addEventListener("ff:sync", () => { S = STORE.get(); SYNC++; soft(); });
addEventListener("fm:region", e => { const { r, d } = e.detail; if (d && G.reg === r) setG("dis", d); else if (G.reg !== r || G.dis) setG("reg", r); });
addEventListener("ff:ui", () => { $("uibtn1").innerHTML = UI.button(); MEMO = {}; soft(); });
addEventListener("ff:new", e => { NEWN++; toast("Yangi murojaat: " + e.detail.id + " · " + CM[e.detail.c].n, "ti-bell-ringing"); });

/* namuna rejimida «jonli» oqim: vaqti-vaqti bilan yangi murojaat tushadi */
let demoN = 0;
setInterval(() => {
  if (LIVE() || !UI.st.live || $("dash").hidden || document.hidden || demoN >= 6 || $("drawer").classList.contains("on") || FD) return;
  const c = CATS[(demoN * 4 + 1) % CATS.length], rg = G.reg || ["UZ-TK", "UZ-SA", "UZ-FA", "UZ-AN", "UZ-TK", "UZ-QA"][demoN % 6], t0 = now(); demoN++;
  let k = demoN * 7919; const rnd = () => ((k = (k * 1664525 + 1013904223) % 4294967296) / 4294967296);
  const L = FMAP.randIn(rg, rnd, FF.HUB[rg]);
  const r = { id: "FF-" + (109000 + demoN), c: c.id, st: "yangi", t0, lat: L.lat, lon: L.lon, reg: rg, dis: L.d, dist: L.dn, addr: L.dn + ", " + FF.STREETS_ANY[demoN % FF.STREETS_ANY.length] + ", " + (10 + demoN * 7) + "-uy", txt: FF.TXT[c.id][demoN % 3], joins: 0, video: false, mine: false, plan: null, brig: "—", ai: 91 + demoN % 7, tl: [{ t: t0, s: "yangi", n: "Fuqaro yubordi · AI tasnifladi (" + c.n.toLowerCase() + ")" }] };
  S.R.push(r); STORE.save(); SYNC++; dispatchEvent(new CustomEvent("ff:new", { detail: r })); route(true);
}, 24000);

/* ================= HODISALAR ================= */
function copy(txt, what) { navigator.clipboard?.writeText(txt).then(() => toast(what + " nusxalandi")).catch(() => toast("Nusxalab bo'lmadi: brauzer ruxsat bermadi", "ti-alert-circle")); }
async function doAct(r, a, st, note, data) {
  try { if (LIVE()) await STORE.act(r, a, data); else STORE.push(r, st, note); } catch (e) { toast(e.message || "Xato", "ti-alert-circle"); return false; }
  S = STORE.get(); SYNC++; return true;
}
document.addEventListener("click", async e => {
  const b = e.target.closest("[data-a]");
  if (FD && !e.target.closest(".ctxd")) { FD = null; HQ = ""; renderCtx(); }
  if (!b) { if (DD && !e.target.closest(".rolebox,.tbx")) { DD = null; shell(); } return; }
  const a = b.dataset.a, id = b.dataset.id;
  if (a === "qtab") { QTAB = b.dataset.v; renderQollanma(); return; }
  if (a === "hkpick") { $("hkKind").value = b.dataset.v; $("hkform").scrollIntoView({ behavior: "smooth" }); setTimeout(() => document.querySelector("#hkF input[name=name]")?.focus({ preventScroll: true }), 500); return; }
  if (a === "hkgo") { e.preventDefault(); $("hkform").scrollIntoView({ behavior: "smooth" }); return; }
  let r = id && S.R.find(x => x.id === id);
  if (a === "rolemenu" || a === "bell") { DD = DD === (a === "bell" ? "bell" : "role") ? null : (a === "bell" ? "bell" : "role"); if (a === "bell") NEWN = 0; shell(); return; }
  if (a === "mini") { UI.set("mini", !UI.st.mini); return; }
  if (a === "fd") { FD = FD === b.dataset.v ? null : b.dataset.v; HQ = ""; renderCtx(); return; }
  if (a === "g-reg") { setG("reg", b.dataset.v); return; }
  if (a === "g-dis") { setG("dis", b.dataset.v); return; }
  if (a === "g-per") { setG({ per: b.dataset.v, from: null, to: null }); return; }
  if (a === "g-cust") { const f = $("pFrom").value, t = $("pTo").value; if (!f || (t && t < f)) { toast("Sanalarni to'g'ri tanlang", "ti-alert-circle"); return; } setG({ per: "custom", from: f, to: t || null }); return; }
  if (a === "unsel") { SEL = null; renderMap(); return; }
  if (a === "hxc") { HXC = b.dataset.v; $("hxph").innerHTML = hxFig(); phone($("heroPhone"), "track"); return; }
  if (a === "navopen") { document.body.classList.add("navon"); return; }
  if (a === "navclose") { document.body.classList.remove("navon"); return; }
  if (a === "icat") { ICAT = b.dataset.v; renderImtiyoz(); return; }
  if (a === "lst") { LF.st = b.dataset.v; LN = 24; renderLenta(); return; }
  if (a === "lcat") { LF.cat = b.dataset.v; LN = 24; renderLenta(); return; }
  if (a === "lmore") { LN += 24; renderLenta(); return; }
  if (a === "lopen") { openDrawer(id, "public"); return; }
  if (a === "ltab") { LOGIN.tab = b.dataset.v; LOGIN.consent = false; renderLogin(); return; }
  if (a === "wotp") { webOtp([...document.querySelectorAll("#otpW input")].map(x => x.value).join("")); return; }
  if (a === "oidback") { LOGIN.consent = false; renderLogin(); return; }
  if (a === "oneid") { if (!$("lgAgree").checked) { toast("Avval maxfiylik siyosati bilan tanishganingizni belgilang", "ti-alert-circle"); return; } LOGIN.consent = true; if (LIVE()) { location.href = "auth/oneid"; return; } window.open("https://id.egov.uz/", "_blank", "noopener"); renderLogin(); return; }
  if (a === "fake") { if (!confirm(r.id + ": murojaat atayin yolg'on deb belgilansinmi?\nFuqaro hisobidan 100 ball ayiriladi (bloklanmaydi). Bu qaror jamoatchilik nazoratiga ko'rinadi.")) return; const ok2 = await doAct(r, "fake", "rad", "Atayin yolg'on axborot deb topildi · −100 ball"); if (ok2) { toast(r.id + ": −100 ball, murojaat yopildi", "ti-alert-octagon"); $("drawer").classList.remove("on"); OPEN = null; SYNC++; route(true); } return; }
  if (a === "pin" || a === "open") {
    $("sres") && ($("sres").hidden = true); DD = null;
    if (!$("portal").hidden) { SEL = id; if ($("v-xarita").hidden) location.hash = "xarita"; else renderMap(); return; }
    if (a === "pin" && DTAB === "xarita") { SEL = id; FORM = null; renderDash(true); return; }
    FORM = null; FILE = null; shell(); openDrawer(id); return;
  }
  if (a === "close") { $("drawer").classList.remove("on"); OPEN = null; FORM = null; return; }
  if (a === "fst") { F.st = b.dataset.v; renderMap(); return; }
  if (a === "fcat") { F.cat = b.dataset.v; renderMap(); return; }
  if (a === "dfst") { DF.st = b.dataset.v; SEL = null; renderDash(true); return; }
  if (a === "role") { location.hash = b.dataset.v; return; }
  if (a === "copyjson") { copy(JSON.stringify(FR().map(r => ({ id: r.id, toifa: CM[r.c].n, tashkilot: CM[r.c].o, hudud: r.reg ? RM[r.reg].sh : "", tuman: r.dist, holat: STORE.late(r) ? "muddati o'tgan" : ST[r.st].l, eskalatsiya: STORE.level(r), yuborilgan: new Date(r.t0).toISOString(), muddat: new Date(STORE.due(r)).toISOString(), bajarilgan: STORE.doneAt(r) ? new Date(STORE.doneAt(r)).toISOString() : null, qoshilganlar: r.joins })), null, 1), "JSON"); return; }
  if (a === "copycsv") { copy("id;toifa;hudud;tuman;tashkilot;holat;muddat\n" + FR().map(r => [r.id, CM[r.c].n, r.reg ? RM[r.reg].sh : "", r.dist, CM[r.c].o, STORE.late(r) ? "muddati o'tgan" : ST[r.st].l, fday(STORE.due(r))].join(";")).join("\n"), "CSV"); return; }
  const inMap = DTAB === "xarita" && !$("drawer").classList.contains("on"), redraw = rid => { if (inMap) { SEL = rid; renderDash(true); } else { route(true); openDrawer(rid); } };
  if (a === "fx") { FORM = null; FILE = null; redraw(OPEN || SEL); return; }
  if (a === "go" || a === "plan" || a === "done") { FORM = a; FILE = null; OPEN = id; redraw(id); return; }
  if (a === "cap") { FORM = "done2"; redraw(OPEN || SEL); return; }
  let ok = false;
  if (a === "acc") ok = await doAct(r, "acc", "qabul", CM[r.c].o + " qabul qildi") && (toast(r.id + " qabul qilindi"), true);
  if (a === "gook") { const bg = $("fBrig").value; if (!LIVE()) r.brig = bg; ok = await doAct(r, "go", "ishda", bg + " joyiga yuborildi", { brig: bg }) && (toast(bg + " yuborildi"), true); }
  if (a === "planok") { const v = $("fDate").value; if (!v) { toast("Sanani tanlang", "ti-alert-circle"); return; } const t = new Date(v + "T18:00").getTime(); if (t < now() || t > now() + 90 * D) { toast("Sana bugundan 90 kungacha bo'lishi kerak", "ti-alert-circle"); return; } const nt = $("fNote").value.trim() || "Rejaga kiritildi"; if (!LIVE()) r.plan = t; ok = await doAct(r, "plan", "rejada", nt + " · " + fday(t), { date: v, note: nt }) && (toast("Rejaga kiritildi"), true); }
  if (a === "doneok") { const nt = $("fDone").value.trim() || "keyingi holat surati yuklandi"; if (LIVE() && !FILE) { toast("Avval suratni tanlang", "ti-alert-circle"); return; } ok = await doAct(r, "done", "tasdiq", "Bajarildi · " + nt, { note: nt, file: FILE && FILE.file }) && (toast("Fuqaroga tasdiqqa yuborildi"), true); }
  if (ok) { FORM = null; FILE = null; redraw(id); }
});
document.addEventListener("change", e => {
  if (e.target.id === "orgSel") { ORG = e.target.value; SEL = null; renderDash(true); }
  if (e.target.id === "fFile" && e.target.files[0]) { FILE = { file: e.target.files[0], url: URL.createObjectURL(e.target.files[0]) }; FORM = "done2"; const id = OPEN || SEL; if ($("drawer").classList.contains("on")) openDrawer(id); else renderDash(true); }
});
document.addEventListener("input", e => {
  if (e.target.closest && e.target.closest(".cmp")) { e.target.closest(".cmp").style.setProperty("--p", e.target.value + "%"); return; }
  if (e.target.id === "hq") { HQ = e.target.value; $("hl").innerHTML = hudList(); return; }
  if (e.target.id !== "q") return;
  const q = e.target.value.trim().toLowerCase(), box = $("sres");
  if (q.length < 2) { box.hidden = true; return; }
  const res = S.R.filter(x => (x.id + " " + x.addr + " " + CM[x.c].n + " " + x.txt).toLowerCase().includes(q)).slice(0, 7);
  box.hidden = false; box.innerHTML = res.map(r => `<button type="button" data-a="open" data-id="${r.id}">${catIc(CM[r.c], 32)}<span><b>${esc(r.id)} · ${CM[r.c].n}</b><br><span class="xs mut">${esc(r.addr)}</span></span></button>`).join("") || `<p class="mut sm" style="padding:10px">Topilmadi</p>`;
});
document.addEventListener("keydown", e => { if (e.key === "Escape") { $("drawer").classList.remove("on"); if (DD) { DD = null; shell(); } if (FD) { FD = null; renderCtx(); } } if ((e.key === "Enter" || e.key === " ") && e.target.matches(".fi,.al,.rcd,.trow")) { e.preventDefault(); e.target.click(); } });
document.addEventListener("click", e => { const l = e.target.closest("[data-rwl]"); if (l) try { sessionStorage.setItem("ff-rw", l.dataset.rwl); } catch (x) {} }, true);
document.querySelectorAll(".role[data-role]").forEach(a => a.addEventListener("click", ev => { ev.preventDefault(); location.hash = a.dataset.role; }));
route();
STORE.connect().then(ok => { if (ok) { S = STORE.get(); route(); toast("Jonli rejim: @" + STORE.bot() + " bazasiga ulandi", "ti-plug-connected"); } });
}
