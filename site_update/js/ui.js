/* Faol Fuqaro — ko'rinish: fasl mavzulari, animatsiya boshqaruvi, zarralar */
window.UI = (function () {
  const KEY = "ff-ui", root = document.documentElement;
  const SEASONS = {
    qish:  { n: "Qish",  ic: "ti-snowflake", t: "Qor va sovuq: quvur yorilishi, muzlagan yo'llar ko'payadi" },
    bahor: { n: "Bahor", ic: "ti-flower",    t: "Yomg'ir mavsumi: suv bosishi va ariq toshishi ko'payadi" },
    yoz:   { n: "Yoz",   ic: "ti-sun",       t: "Issiq mavsum: suv ta'minoti va elektr yuklamasi ortadi" },
    kuz:   { n: "Kuz",   ic: "ti-leaf",      t: "Shamol va xazon: daraxt sinishi, ariqlar tiqilishi" }
  };
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  let st = { season: "auto", anim: reduce ? 1 : 2, fx: !reduce, dens: 55, speed: 1, live: true, mini: false };
  try { Object.assign(st, JSON.parse(localStorage.getItem(KEY)) || {}); } catch (e) {}
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) {} };
  const auto = () => ["qish", "qish", "bahor", "bahor", "bahor", "yoz", "yoz", "yoz", "kuz", "kuz", "kuz", "qish"][new Date().getMonth()];
  const season = () => st.season === "auto" ? auto() : st.season;

  /* ---------- zarralar (qor, gulbarg, yorug'lik, xazon) ---------- */
  let cv, cx, parts = [], raf = 0, last = 0;
  const LEAF = ["#E8590C", "#F59F00", "#C2410C", "#D9480F", "#B45309"], PETAL = ["#F9A8D4", "#FBCFE8", "#F472B6", "#FDF2F8"];
  function mk(s, top) {
    const w = innerWidth, h = innerHeight, r = Math.random;
    const p = { x: r() * w, y: top ? -20 : r() * h, a: r() * 6.28, va: (r() - .5) * 2.4, ph: r() * 6.28 };
    if (s === "qish") Object.assign(p, { r: 1.2 + r() * 3, vy: 22 + r() * 46, vx: -8 + r() * 16, o: .45 + r() * .5 });
    if (s === "bahor") Object.assign(p, { r: 4 + r() * 5, vy: 26 + r() * 34, vx: 10 + r() * 26, o: .6 + r() * .35, c: PETAL[r() * 4 | 0] });
    if (s === "yoz") Object.assign(p, { r: 1.5 + r() * 3.500, vy: -(6 + r() * 14), vx: -6 + r() * 12, o: .15 + r() * .4, y: top ? h + 10 : r() * h });
    if (s === "kuz") Object.assign(p, { r: 6 + r() * 7, vy: 30 + r() * 42, vx: 14 + r() * 30, o: .7 + r() * .3, c: LEAF[r() * 5 | 0] });
    return p;
  }
  function tick(t) {
    raf = requestAnimationFrame(tick);
    const dt = Math.min(.05, (t - last) / 1000) * st.speed; last = t;
    const s = season(), w = cv.width = innerWidth, h = cv.height = innerHeight;
    for (const p of parts) {
      p.ph += dt * 1.6; p.a += p.va * dt;
      p.x += (p.vx + Math.sin(p.ph) * (s === "qish" ? 14 : 22)) * dt; p.y += p.vy * dt;
      if (p.y > h + 24 || p.y < -30 || p.x > w + 30 || p.x < -30) Object.assign(p, mk(s, true), p.x > w + 30 ? { x: -20, y: Math.random() * h } : {});
      cx.globalAlpha = p.o;
      if (s === "qish") { cx.fillStyle = "#fff"; cx.shadowColor = "rgba(90,120,255,.9)"; cx.shadowBlur = 6; cx.beginPath(); cx.arc(p.x, p.y, p.r, 0, 6.28); cx.fill(); }
      else if (s === "yoz") { const g = cx.createRadialGradient(p.x, p.y, 0, p.x, p.y, p.r * 4); g.addColorStop(0, "rgba(255,196,60,.95)"); g.addColorStop(1, "rgba(255,196,60,0)"); cx.fillStyle = g; cx.beginPath(); cx.arc(p.x, p.y, p.r * 4, 0, 6.28); cx.fill(); }
      else { cx.save(); cx.translate(p.x, p.y); cx.rotate(p.a); cx.scale(1, .55 + .45 * Math.sin(p.ph * 1.3)); cx.fillStyle = p.c; cx.beginPath();
        if (s === "bahor") cx.ellipse(0, 0, p.r, p.r * .62, 0, 0, 6.28);
        else { cx.moveTo(-p.r, 0); cx.quadraticCurveTo(0, -p.r * .9, p.r, 0); cx.quadraticCurveTo(0, p.r * .9, -p.r, 0); }
        cx.fill(); cx.restore(); }
    }
    cx.globalAlpha = 1; cx.shadowBlur = 0;
  }
  function particles() {
    const on = st.fx && st.anim == 2 && !document.hidden;
    if (!cv) { cv = document.createElement("canvas"); cv.id = "fxcv"; cv.setAttribute("aria-hidden", "true"); document.body.appendChild(cv); cx = cv.getContext("2d"); }
    cancelAnimationFrame(raf); cv.hidden = !on;
    if (!on) return;
    const n = Math.round(st.dens / 100 * Math.min(140, innerWidth * innerHeight / 9000)), s = season();
    parts = Array.from({ length: n }, () => mk(s, false)); last = performance.now(); raf = requestAnimationFrame(tick);
  }
  document.addEventListener("visibilitychange", particles);

  /* ---------- qo'llash ---------- */
  function apply(silent) {
    root.dataset.season = season(); root.dataset.anim = st.anim; root.style.setProperty("--spd", (1 / st.speed).toFixed(2));
    if (document.body) particles();
    if (!silent) dispatchEvent(new Event("ff:ui"));
  }
  function set(k, v) { st[k] = v; save(); apply(); }

  /* ---------- sonlarni sanab chiqish ---------- */
  function count(scope) {
    (scope || document).querySelectorAll("[data-n]").forEach(el => {
      const to = +el.dataset.n, suf = el.dataset.suf || "", f = v => String(Math.round(v)).replace(/\B(?=(\d{3})+(?!\d))/g, " ") + suf;
      if (st.anim == 0 || el.dataset.done == to) { el.textContent = f(to); el.dataset.done = to; return; }
      el.dataset.done = to; const t0 = performance.now(), dur = 900 / st.speed;
      (function step(t) { const k = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - k, 3); el.textContent = f(to * e); if (k < 1) requestAnimationFrame(step); })(t0);
    });
  }

  /* ---------- sozlamalar oynasi ---------- */
  const seg = (k, opts) => `<div class="seg2" role="group">${opts.map(([v, l, ic]) => `<button type="button" class="${String(st[k]) === String(v) ? "on" : ""}" data-ui="${k}" data-v="${v}">${ic ? `<i class="ti ${ic}"></i>` : ""}${l}</button>`).join("")}</div>`;
  function panelHTML() {
    const s = season();
    return `<div class="uip-h"><b>Ko'rinish va animatsiya</b><button type="button" class="uip-x" data-ui="close" aria-label="Yopish"><i class="ti ti-x"></i></button></div>
<label class="uip-l">Fasl mavzusi <span>${st.season === "auto" ? "Avto: hozir " + SEASONS[s].n.toLowerCase() : SEASONS[s].n}</span></label>
${seg("season", [["auto", "Avto", "ti-wand"], ["qish", "Qish", "ti-snowflake"], ["bahor", "Bahor", "ti-flower"], ["yoz", "Yoz", "ti-sun"], ["kuz", "Kuz", "ti-leaf"]])}
<p class="uip-t"><i class="ti ${SEASONS[s].ic}"></i>${SEASONS[s].t}</p>
<label class="uip-l">Animatsiyalar</label>
${seg("anim", [[0, "O'chiq"], [1, "Yengil"], [2, "To'liq"]])}
<div class="uip-r"><span><i class="ti ${SEASONS[s].ic}"></i> Fasl effekti</span><button type="button" class="sw2 ${st.fx ? "on" : ""}" data-ui="fx" data-v="${st.fx ? 0 : 1}" aria-label="Fasl effekti" aria-pressed="${st.fx}"></button></div>
<label class="uip-l" for="uiDens">Zichlik <span>${st.dens}%</span></label><input id="uiDens" type="range" min="10" max="100" step="5" value="${st.dens}" data-ui="dens">
<label class="uip-l" for="uiSpeed">Tezlik <span>${st.speed}×</span></label><input id="uiSpeed" type="range" min="0.5" max="2" step="0.25" value="${st.speed}" data-ui="speed">
<div class="uip-r"><span><i class="ti ti-broadcast"></i> Jonli yangilanish</span><button type="button" class="sw2 ${st.live ? "on" : ""}" data-ui="live" data-v="${st.live ? 0 : 1}" aria-label="Jonli yangilanish" aria-pressed="${st.live}"></button></div>`;
  }
  let pop;
  function toggle(anchor) {
    if (pop && !pop.hidden) { pop.hidden = true; return; }
    if (!pop) { pop = document.createElement("div"); pop.className = "uip"; pop.id = "uip"; document.body.appendChild(pop); }
    pop.innerHTML = panelHTML(); pop.hidden = false;
    const r = anchor.getBoundingClientRect();
    pop.style.top = Math.min(innerHeight - pop.offsetHeight - 10, r.bottom + 10) + "px";
    pop.style.left = Math.max(10, Math.min(innerWidth - pop.offsetWidth - 10, r.right - pop.offsetWidth)) + "px";
  }
  document.addEventListener("click", e => {
    const b = e.target.closest("[data-ui]");
    if (b && b.tagName !== "INPUT") {
      const k = b.dataset.ui, v = b.dataset.v;
      if (k === "open") { toggle(b); return; }
      if (k === "close") { pop.hidden = true; return; }
      set(k, k === "season" ? v : k === "fx" || k === "live" ? v === "1" : +v);
      if (pop && !pop.hidden) pop.innerHTML = panelHTML();
      return;
    }
    if (pop && !pop.hidden && !e.target.closest("#uip")) pop.hidden = true;
  });
  document.addEventListener("input", e => { const k = e.target.dataset && e.target.dataset.ui; if (k === "dens" || k === "speed") { set(k, +e.target.value); e.target.previousElementSibling.querySelector("span").textContent = k === "dens" ? st.dens + "%" : st.speed + "×"; } });
  document.addEventListener("keydown", e => { if (e.key === "Escape" && pop) pop.hidden = true; });
  addEventListener("resize", () => { if (st.fx) particles(); });

  apply(true);
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", particles); else particles();
  return { st, set, season, SEASONS, count, apply, button: (cls = "iconb") => `<button type="button" class="${cls}" data-ui="open" aria-label="Ko'rinish va animatsiya sozlamalari" title="Fasl va animatsiya"><i class="ti ${SEASONS[season()].ic}"></i></button>` };
})();
