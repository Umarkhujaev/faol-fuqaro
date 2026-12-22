/* Faol Fuqaro — umumiy holat. Namuna rejimi: brauzer xotirasi. Jonli rejim: bot serveri (api/state). */
window.STORE = (function () {
  const KEY = "faolfuqaro-v3", { H, CM, ORGS } = FF;
  let S = null, LIVE = false, BOT = "", sig = "", STAFF = false;
  /* bot serveri manzili: o'z domenida — nisbiy "api/", GitHub Pages da — markazcrm.uz dagi server */
  const API = /github\.io$/.test(location.hostname) ? "https://markazcrm.uz/faolfuqaro/api/" : "api/";
  const TK = "faolfuqaro-token";
  const tok = () => { try { return localStorage.getItem(TK) || ""; } catch (e) { return ""; } };
  const hdr = (h) => Object.assign({}, h || {}, tok() ? { "X-FF-Token": tok() } : {});
  const url = p => p && p.startsWith("api/") ? API + p.slice(4) : p;
  function fresh() {
    const now = Date.now();
    return { v: 3, R: FF.seed(now), U: { ball: FF.user.ball, hist: [
      { t: now - 2 * H, d: "FF-24180 hal qilindi · oqova suv", v: 30 },
      { t: now - 26 * H, d: "Jamoatchilik tekshiruvi FF-24257", v: 10 },
      { t: now - 3 * 24 * H, d: "FF-24117 hal qilindi · yo'ldagi chuqur", v: 25 },
      { t: now - 4 * 24 * H, d: "Almashtirildi: Mobil internet 5 GB", v: -250 },
      { t: now - 6 * 24 * H, d: "FF-24089 hal qilindi · daraxt sinishi", v: 30 },
      { t: now - 9 * 24 * H, d: "FF-24051 ga qo'shilish", v: 5 }
    ] } };
  }
  function load() { try { const s = JSON.parse(localStorage.getItem(KEY)); if (s && s.v === 3 && s.R) return s; } catch (e) {} return null; }
  function get() { if (!S) S = load() || fresh(); return S; }
  function save() { if (LIVE) return; try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) {} }
  function reset() { S = fresh(); save(); return S; }
  addEventListener("storage", e => { if (e.key === KEY && !LIVE) { const n = load(); if (n) { S = n; dispatchEvent(new Event("ff:sync")); } } });

  /* ---------- jonli rejim ---------- */
  function conv(a) {
    const w0 = FMAP.where(a.lat, a.lon) || { r: null, d: null, dn: "Hududdan tashqarida" };
    /* hududni bot aniqlaydi (Toshkent shahri tumanlari aniqroq); bo'lmasa — xaritadan */
    const w = a.reg ? { r: a.reg, d: a.dis || w0.d, dn: a.disn || w0.dn } : w0;
    return { id: a.id, rid: a.rid, c: a.c, st: a.st, t0: a.t0, reg: w.r, dis: w.d, dist: w.dn, addr: w.dn + " · " + a.lat.toFixed(5) + ", " + a.lon.toFixed(5), txt: a.txt, joins: a.joins, video: a.video, mine: false, plan: a.plan, due: a.due, brig: a.brig || "—", ai: a.ai || null, tl: a.tl, p1: url(a.p1), p2: url(a.p2), pa: url(a.pa), vid: url(a.vid), lat: a.lat, lon: a.lon, rating: a.rating, live: true };
  }
  function ingest(j) {
    const old = new Set(get().R.map(r => r.id)), was = LIVE;
    S.R = j.reports.filter(a => CM[a.c] && FF.ST[a.st]).map(conv); BOT = j.bot || ""; STAFF = !!j.staff;
    if (was) S.R.filter(r => !old.has(r.id)).forEach(r => dispatchEvent(new CustomEvent("ff:new", { detail: r })));
  }
  async function pull() {
    const r = await fetch(API + "state", { cache: "no-store", headers: hdr() }); if (!r.ok) throw 0;
    const t = await r.text(); if (t === sig) return false; sig = t;
    const j = JSON.parse(t); if (!j.ok) throw 0; ingest(j); return true;
  }
  async function connect() {
    if (!/^https?:$/.test(location.protocol) || /claude|anthropic/i.test(location.hostname)) return false;
    try { get(); await pull(); LIVE = true; } catch (e) { return false; }
    setInterval(async () => { try { if (await pull()) dispatchEvent(new Event("ff:sync")); } catch (e) {} }, 4000);
    return true;
  }
  async function act(r, a, data) {
    if (!LIVE) return false;
    let res;
    if (a === "done") { const fd = new FormData(); fd.append("rid", r.rid); fd.append("note", data.note || ""); fd.append("photo", data.file); res = await fetch(API + "done", { method: "POST", body: fd, headers: hdr() }); }
    else res = await fetch(API + "action", { method: "POST", headers: hdr({ "Content-Type": "application/json" }), body: JSON.stringify(Object.assign({ rid: r.rid, act: a }, data || {})) });
    const j = await res.json().catch(() => ({})); if (!res.ok || !j.ok) throw new Error(j.error || "Server xatosi");
    try { await pull(); } catch (e) {}
    return true;
  }

  const due = r => r.plan || r.due || r.t0 + CM[r.c].h * H;
  const open = r => !["hal", "tasdiq", "rejada", "rad"].includes(r.st);
  const late = r => open(r) && Date.now() > due(r);
  const lateBy = r => (Date.now() - due(r)) / (CM[r.c].h * H);
  const level = r => !late(r) ? 0 : lateBy(r) >= 2 ? 3 : lateBy(r) >= 1 ? 2 : 1;
  const doneAt = r => { const x = [...r.tl].reverse().find(e => e.s === "tasdiq"); return x ? x.t : null; };
  const reopened = r => r.tl.some(e => e.s === "qayta");
  const left = r => due(r) - Date.now();
  const dueTxt = r => {
    if (r.st === "hal") return ["Hal qilindi", "ok"];
    if (r.st === "tasdiq") return ["Tasdiq kutilmoqda", "ok"];
    if (r.st === "rejada") return ["Reja: " + ART.fday(r.plan), "ok"];
    const m = left(r), a = Math.abs(m), h = Math.floor(a / H), mm = Math.round((a % H) / 6e4);
    const t = h >= 48 ? Math.round(h / 24) + " kun" : h ? h + " soat " + mm + " daq" : mm + " daq";
    return m < 0 ? [t + " kechikdi", "late"] : [t + " qoldi", m < CM[r.c].h * H * .25 ? "soon" : "ok"];
  };
  function orgStats(o, list) {
    const rs = (list || S.R).filter(r => CM[r.c].o === o && r.st !== "rad"), h = rs.filter(r => r.st === "hal");
    const ot = h.filter(r => doneAt(r) <= due(r)).length, re = rs.filter(reopened).length;
    const av = h.length ? h.reduce((a, r) => a + (doneAt(r) - r.t0) / H, 0) / h.length : null;
    const score = rs.length ? Math.round((h.length / rs.length) * 50 + (ot / (h.length || 1)) * 35 + (1 - re / rs.length) * 15) : 0;
    return { o, n: rs.length, hal: h.length, hp: Math.round(h.length / (rs.length || 1) * 100), op: h.length ? Math.round(ot / h.length * 100) : 0, re, av, late: rs.filter(late).length, score };
  }
  const allOrgs = list => ORGS.map(o => orgStats(o, list)).sort((a, b) => b.score - a.score);
  function push(r, s, n) { r.st = s; r.tl.push({ t: Date.now(), s, n }); save(); }
  return { get, save, reset, due, late, level, doneAt, reopened, dueTxt, orgStats, allOrgs, push, left, connect, act, live: () => LIVE, bot: () => BOT, staff: () => STAFF, api: p => API + p,
    login: async code => { const r = await fetch(API + "login/code", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ code }) }), j = await r.json();
      if (j.ok && j.token) { try { localStorage.setItem(TK, j.token); } catch (e) {} try { await pull(); dispatchEvent(new Event("ff:sync")); } catch (e) {} }
      return j; } };
})();
