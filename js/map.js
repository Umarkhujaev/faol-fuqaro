/* Faol Fuqaro — interaktiv xarita: butun O'zbekiston, viloyat/tuman chegaralari, yaqinlashtirish, klaster, issiqlik.
   Fon: © OpenStreetMap (z8 respublika + z13 viloyat markazlari), chegaralar: geoBoundaries (UN OCHA). */
window.FMAP = (function () {
  const U = window.UZ, P = U.P, RAD = Math.PI / 180, REG = {}, V = {}, MAXS = 150;
  let uid = 0;
  const proj = (lat, lon) => [lon * RAD * P.s + P.tx, -Math.log(Math.tan(Math.PI / 4 + lat * RAD / 2)) * P.s + P.ty];
  const unproj = (x, y) => [(2 * Math.atan(Math.exp((P.ty - y) / P.s)) - Math.PI / 2) / RAD, (x - P.tx) / P.s / RAD];
  const km = (a, b, c, d) => { const R = 6371, x = (c - a) * RAD, y = (d - b) * RAD, h = Math.sin(x / 2) ** 2 + Math.cos(a * RAD) * Math.cos(c * RAD) * Math.sin(y / 2) ** 2; return 2 * R * Math.asin(Math.sqrt(h)); };

  /* ---------- hududlar: poligonlar, nuqta qaysi tuman/viloyatda ---------- */
  const RM = {}, DM = {};
  U.R.forEach(r => RM[r.id] = r);
  U.D.forEach(d => DM[d.id] = d);
  const parse = d => d.split("M").filter(Boolean).map(s => s.replace(/Z/g, "").split("L").map(p => p.split(",").map(Number)));
  const pip = (x, y, rings) => { let ins = false; for (const pts of rings) for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) { const a = pts[i], b = pts[j]; if ((a[1] > y) !== (b[1] > y) && x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]) ins = !ins; } return ins; };
  function where(lat, lon) {
    const [x, y] = proj(lat, lon);
    for (const d of U.D) { const b = d.bb; if (x < b[0] || x > b[2] || y < b[1] || y > b[3]) continue; d.pp = d.pp || parse(d.d); if (pip(x, y, d.pp)) return { r: d.r, d: d.id, dn: d.n }; }
    let best = null, bd = 1e9; for (const d of U.D) { const q = Math.hypot(d.c[0] - x, d.c[1] - y); if (q < bd) { bd = q; best = d; } }
    return bd < 25 ? { r: best.r, d: best.id, dn: best.n, near: 1 } : null;
  }
  function randIn(rid, rnd, near) {
    const R = RM[rid];
    for (let k = 0; k < 400; k++) {
      let x, y;
      if (near) { const [cx, cy] = proj(near[0], near[1]); const a = rnd() * Math.PI * 2, rr = Math.sqrt(rnd()) * near[2]; x = cx + Math.cos(a) * rr; y = cy + Math.sin(a) * rr * .8; }
      else { x = R.bb[0] + rnd() * (R.bb[2] - R.bb[0]); y = R.bb[1] + rnd() * (R.bb[3] - R.bb[1]); }
      for (const d of U.D) { if (d.r !== rid) continue; const b = d.bb; if (x < b[0] || x > b[2] || y < b[1] || y > b[3]) continue; d.pp = d.pp || parse(d.d); if (pip(x, y, d.pp)) { const [lat, lon] = unproj(x, y); return { lat, lon, d: d.id, dn: d.n }; } }
    }
    const [lat, lon] = R.ll; return { lat, lon, d: null, dn: R.cap };
  }

  /* ---------- registr: ART.map() HTML qaytaradi, kuzatuvchi DOM ga tushganda o'rnatadi ---------- */
  function html(pins, o = {}) {
    const id = "fm" + (uid++);
    REG[id] = { pins, o };
    const k = Object.keys(REG); if (k.length > 60) k.slice(0, k.length - 60).forEach(x => { if (!document.querySelector(`[data-fm="${x}"]`)) delete REG[x]; });
    return `<div class="fmap${o.dark ? " dark" : ""}${o.sm ? " sm" : ""}${o.static ? " static" : ""}${o.pick ? " pick" : ""}" data-fm="${id}"></div>`;
  }
  const mo = new MutationObserver(() => document.querySelectorAll(".fmap:not([data-on])").forEach(mount));
  mo.observe(document.documentElement, { childList: true, subtree: true });

  const STC = { yangi: "#F59E0B", qabul: "#3B82F6", ishda: "#8B5CF6", rejada: "#64748B", tasdiq: "#06B6D4", hal: "#22C55E", qayta: "#EF4444", late: "#E11D48" };
  let HEATI = null;
  function heatSprite() {
    if (HEATI) return HEATI;
    const c = document.createElement("canvas"); c.width = c.height = 128; const g = c.getContext("2d"), gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
    gr.addColorStop(0, "rgba(255,92,40,.55)"); gr.addColorStop(.35, "rgba(255,140,0,.28)"); gr.addColorStop(1, "rgba(255,160,0,0)");
    g.fillStyle = gr; g.fillRect(0, 0, 128, 128); return HEATI = c;
  }

  function mount(el) {
    const ent = REG[el.dataset.fm]; el.dataset.on = 1; if (!ent) return;
    const { pins, o } = ent, CM = FF.CM, key = o.key || null;
    const pts = pins.filter(r => r.lat != null).map(r => { const [x, y] = proj(r.lat, r.lon); return { r, x, y, late: o.late ? o.late(r) : false }; });
    el.innerHTML = `<div class="fm-st"><div class="fm-ras">${U.RAS.map((r, i) => `<img src="${r.src}" alt="" draggable="false" data-i="${i}" class="${r.k}">`).join("")}</div>
<svg class="fm-svg" preserveAspectRatio="none"><path class="fm-out" fill-rule="evenodd" d="M-3000 -3000H4000V4000H-3000Z${U.C}"/><g class="fm-reg">${U.R.map(r => `<path d="${r.d}" data-r="${r.id}"/>`).join("")}</g><g class="fm-dis"></g><path class="fm-cty" d="${U.C}"/><g class="fm-foc"></g></svg>
<canvas class="fm-heat"></canvas><div class="fm-lbl"></div><div class="fm-pins"></div>${o.mark ? `<i class="fm-mark"></i>` : ""}</div>
${o.static ? "" : `<div class="fm-ctl"><button data-z="1" aria-label="Yaqinlashtirish" title="Yaqinlashtirish"><i class="ti ti-plus"></i></button><button data-z="-1" aria-label="Uzoqlashtirish" title="Uzoqlashtirish"><i class="ti ti-minus"></i></button><button data-z="fit" aria-label="Butun hudud" title="Butun hudud"><i class="ti ti-focus-centered"></i></button>${o.mark || o.pick ? `<button data-z="me" aria-label="Belgilangan nuqta" title="Belgilangan nuqta"><i class="ti ti-current-location"></i></button>` : ""}</div><div class="fm-tip" hidden></div><div class="fm-hint" hidden>Yaqinlashtirish uchun Ctrl + g'ildirak</div>`}
<div class="fm-sc"><i></i><span></span></div><div class="fm-lo" hidden><i class="ti ti-zoom-question"></i>Batafsil ko'cha xaritasi viloyat markazlarida · prototip</div><span class="attr">© OpenStreetMap · geoBoundaries</span>`;
    const st = el.querySelector(".fm-st"), svg = el.querySelector("svg"), imgs = [...el.querySelectorAll(".fm-ras img")], cv = el.querySelector(".fm-heat"), ctx = cv.getContext("2d"),
      lbl = el.querySelector(".fm-lbl"), pl = el.querySelector(".fm-pins"), mk = el.querySelector(".fm-mark"), tip = el.querySelector(".fm-tip"), sc = el.querySelector(".fm-sc"), lo = el.querySelector(".fm-lo");
    let W = 0, H = 0, view = null, dirty = 0, clv = null, cls = [], anim = null;
    const focR = o.focusD ? DM[o.focusD] : o.focus ? RM[o.focus] : null;

    /* fokus: tanlangan hududdan tashqarisi xiralashadi, tumanlar chiziladi */
    const dis = svg.querySelector(".fm-dis"), foc = svg.querySelector(".fm-foc");
    const rid = o.focusD ? DM[o.focusD].r : o.focus || null;
    dis.innerHTML = U.D.filter(d => !rid || d.r === rid).map(d => `<path d="${d.d}" data-d="${d.id}" class="${o.focusD === d.id ? "on" : ""}"/>`).join("");
    el.classList.toggle("hasfoc", !!rid);
    if (rid) foc.innerHTML = `<path class="fm-dim" fill-rule="evenodd" d="M-3000 -3000H4000V4000H-3000Z${(o.focusD ? DM[o.focusD] : RM[rid]).d}"/><path class="fm-sel" d="${(o.focusD ? DM[o.focusD] : RM[rid]).d}"/>`;
    if (o.choro) svg.querySelectorAll(".fm-reg path").forEach(p => { const v = o.choro[p.dataset.r]; if (v != null) { p.style.fill = `color-mix(in srgb, var(--brand) ${Math.round(10 + v * 55)}%, transparent)`; p.classList.add("ch"); } });
    svg.querySelectorAll(".fm-reg path").forEach(p => p.classList.toggle("on", p.dataset.r === rid));

    /* yorliqlar */
    const showDL = !!rid;
    lbl.innerHTML = U.R.map(r => `<span class="rl" data-r="${r.id}"><b>${r.id === "UZ-TK" ? "Toshkent sh." : r.sh.replace(" viloyati", "")}</b>${o.counts && o.counts[r.id] != null ? `<em>${o.counts[r.id]}</em>` : ""}</span>`).join("")
      + (showDL ? U.D.filter(d => d.r === rid).map(d => `<span class="dl" data-d="${d.id}">${d.n.replace(/ tumani$/, "")}${o.dcounts && o.dcounts[d.id] ? `<em>${o.dcounts[d.id]}</em>` : ""}</span>`).join("") : "");
    const lbs = [...lbl.children].map(e => { const r = e.dataset.r ? RM[e.dataset.r] : DM[e.dataset.d]; return { e, x: r.c[0], y: r.c[1], reg: !!e.dataset.r, id: e.dataset.r || e.dataset.d }; });
    const tk = lbs.find(l => l.id === "UZ-TK"); if (tk) { const p = proj(41.33, 69.27); tk.x = p[0]; tk.y = p[1]; }

    function fitBB(b, pad = 28) { const w = Math.max(1, b[2] - b[0]), h = Math.max(1, b[3] - b[1]); const s = Math.min((W - pad * 2) / w, (H - pad * 2) / h); return { cx: (b[0] + b[2]) / 2, cy: (b[1] + b[3]) / 2, s: Math.min(MAXS, s) }; }
    const UZBB = [0, 0, 1000, 657];
    function initView() {
      if (key && V[key] && V[key].f === (o.focusD || o.focus || "") ) return Object.assign({}, V[key]);
      if (o.view) { const [x, y] = proj(o.view.lat, o.view.lon); return { cx: x, cy: y, s: o.view.s || 60 }; }
      if (focR) return fitBB(focR.bb, 22);
      if (o.mark) { const [x, y] = proj(o.mark.lat, o.mark.lon); return { cx: x, cy: y, s: 90 }; }
      return fitBB(UZBB, o.sm ? 8 : 18);
    }
    const minS = () => Math.min(W / 1000, H / 657) * .75;
    function clamp(v) { v.s = Math.max(minS(), Math.min(MAXS, v.s)); v.cx = Math.max(-40, Math.min(1040, v.cx)); v.cy = Math.max(-40, Math.min(700, v.cy)); return v; }
    const toS = (x, y) => [(x - view.cx) * view.s + W / 2, (y - view.cy) * view.s + H / 2];
    const toM = (sx, sy) => [(sx - W / 2) / view.s + view.cx, (sy - H / 2) / view.s + view.cy];

    function clusters() {
      const lvl = Math.round(Math.log2(view.s) * 2);
      if (clv === lvl && cls.ok === pts) return;
      clv = lvl; const s = Math.pow(2, lvl / 2), cell = (o.sm ? 34 : 58) / s, g = new Map();
      pts.forEach(p => { if (p.r.id === o.sel) return; const k = Math.floor(p.x / cell) + ":" + Math.floor(p.y / cell); (g.get(k) || g.set(k, []).get(k)).push(p); });
      cls = []; cls.ok = pts;
      g.forEach(a => {
        if (a.length === 1 || s > 60) a.forEach(p => cls.push({ one: p, x: p.x, y: p.y }));
        else { const c = { n: a.length, x: a.reduce((q, p) => q + p.x, 0) / a.length, y: a.reduce((q, p) => q + p.y, 0) / a.length, a }; cls.push(c); }
      });
      const sp = pts.find(p => p.r.id === o.sel); if (sp) cls.push({ one: sp, x: sp.x, y: sp.y, sel: 1 });
      pl.innerHTML = cls.map((c, i) => {
        if (c.one) { const r = c.one.r, cc = CM[r.c], st = c.one.late ? "late" : r.st; return `<button class="fpin p-${st}${c.sel ? " on" : ""}${(cc.urgent && r.st !== "hal") || c.one.late ? " urg" : ""}" data-a="pin" data-id="${r.id}" aria-label="${r.id} ${cc.n}" style="--c:${STC[st]}"><i class="ti ${cc.ic}"></i></button>`; }
        const cnt = {}; c.a.forEach(p => { const k = p.late ? "late" : p.r.st; cnt[k] = (cnt[k] || 0) + 1; });
        let acc = 0; const stops = Object.entries(cnt).sort((a, b) => b[1] - a[1]).map(([k, v]) => { const a0 = acc; acc += v / c.n * 360; return `${STC[k]} ${a0}deg ${acc}deg`; }).join(",");
        const sz = Math.round(30 + Math.min(26, Math.sqrt(c.n) * 3.2));
        return `<button class="fclu" data-cl="${i}" aria-label="${c.n} ta murojaat, yaqinlashtirish" style="--sz:${sz}px;background:conic-gradient(${stops})"><span>${c.n > 999 ? Math.round(c.n / 100) / 10 + "k" : c.n}</span></button>`;
      }).join("");
      [...pl.children].forEach((e, i) => cls[i].e = e);
    }

    function draw() {
      dirty = 0; if (!W) return;
      const s = view.s;
      U.RAS.forEach((r, i) => {
        const im = imgs[i], [x, y] = toS(r.x, r.y), w = r.w * s, h = r.h * s;
        const vis = x < W && y < H && x + w > 0 && y + h > 0;
        let op = 1; if (r.k === "c") op = Math.max(0, Math.min(1, (s - 9) / 9));
        if (!vis || op <= 0) { im.style.display = "none"; return; }
        im.style.display = ""; im.style.opacity = op; im.style.width = w + "px"; im.style.height = h + "px"; im.style.transform = `translate(${x}px,${y}px)`;
      });
      svg.setAttribute("viewBox", `${view.cx - W / 2 / s} ${view.cy - H / 2 / s} ${W / s} ${H / s}`);
      el.style.setProperty("--fs", s);
      el.classList.toggle("zin", s > 7); el.classList.toggle("zdeep", s > 22);
      if (lo) { let cov = false; if (s > 14) { const [a0, b0] = toM(0, 0), [a1, b1] = toM(W, H); cov = U.RAS.some(r => r.k === "c" && r.x < (a0 + a1) / 2 && r.x + r.w > (a0 + a1) / 2 && r.y < (b0 + b1) / 2 && r.y + r.h > (b0 + b1) / 2); } lo.hidden = !(s > 14 && !cov); }
      /* yorliqlar */
      lbs.forEach(l => {
        const [x, y] = toS(l.x, l.y), show = l.reg ? (s < (rid ? 2.6 : 5.5) && (!rid || l.id !== rid || s < 1.6)) : (s > 2.2 && s < 40);
        if (!show || x < -60 || y < -20 || x > W + 60 || y > H + 20) { l.e.style.display = "none"; return; }
        l.e.style.display = ""; l.e.style.transform = `translate(${x}px,${y}px)`;
      });
      clusters();
      cls.forEach(c => { const [x, y] = toS(c.x, c.y); const off = x < -40 || y < -40 || x > W + 40 || y > H + 40; c.e.style.visibility = off ? "hidden" : ""; if (!off) c.e.style.transform = `translate(${x}px,${y}px)`; });
      if (mk && o.mark) { const [x, y] = toS(...proj(o.mark.lat, o.mark.lon)); mk.style.transform = `translate(${x}px,${y}px)`; }
      /* issiqlik */
      const dpr = Math.min(2, devicePixelRatio || 1);
      if (cv.width !== W * dpr) { cv.width = W * dpr; cv.height = H * dpr; }
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, W, H);
      if (o.heat) {
        const im = heatSprite(), rr = Math.max(16, Math.min(90, 10 + Math.sqrt(s) * 7)); ctx.globalCompositeOperation = "lighter";
        pts.forEach(p => { if (p.r.st === "hal") return; const [x, y] = toS(p.x, p.y); if (x < -rr || y < -rr || x > W + rr || y > H + rr) return; const k = rr * (1 + Math.min(10, p.r.joins || 0) * .06); ctx.drawImage(im, x - k, y - k, k * 2, k * 2); });
        ctx.globalCompositeOperation = "source-over";
      }
      /* masshtab chizig'i */
      if (sc) { const lat = unproj(view.cx, view.cy)[0], mpu = 6378137 * Math.cos(lat * RAD) / P.s, m = 90 / s * mpu, n = [5, 10, 20, 50, 100, 200, 500, 1e3, 2e3, 5e3, 1e4, 2e4, 5e4, 1e5, 2e5, 5e5].reduce((a, b) => b <= m ? b : a, 5);
        sc.firstChild.style.width = n / mpu * s + "px"; sc.lastChild.textContent = n >= 1000 ? n / 1000 + " km" : n + " m"; }
      if (key) V[key] = Object.assign({ f: o.focusD || o.focus || "" }, view);
    }
    const req = () => { if (!dirty) { dirty = 1; requestAnimationFrame(draw); } };
    function set(v, keepAnim) { if (!keepAnim) anim = null; view = clamp(v); req(); }
    function fly(to, ms = 650) {
      const a = Object.assign({}, view), t0 = performance.now(), b = clamp(Object.assign({}, to)), la = Math.log(a.s), lb = Math.log(b.s), red = matchMedia("(prefers-reduced-motion: reduce)").matches || document.documentElement.dataset.anim === "0";
      if (red) return set(b);
      const tk = anim = {};
      (function step(t) { if (anim !== tk) return; const k = Math.min(1, (t - t0) / ms), e = k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
        set({ cx: a.cx + (b.cx - a.cx) * e, cy: a.cy + (b.cy - a.cy) * e, s: Math.exp(la + (lb - la) * e) }, true); if (k < 1) requestAnimationFrame(step); })(t0);
    }
    function zoomAt(f, sx, sy, animate) {
      const [mx, my] = toM(sx, sy), s2 = Math.max(minS(), Math.min(MAXS, view.s * f));
      const v = { s: s2, cx: mx - (sx - W / 2) / s2, cy: my - (sy - H / 2) / s2 };
      animate ? fly(v, 380) : set(v);
    }
    const ro = new ResizeObserver(() => { const r = el.getBoundingClientRect(); if (!r.width) return; const first = !W; W = r.width; H = r.height; if (first || !view) view = clamp(initView()); req(); });
    ro.observe(el);
    if (o.static) return;

    /* boshqaruv */
    el.querySelector(".fm-ctl").addEventListener("click", e => {
      const b = e.target.closest("button"); if (!b) return; e.stopPropagation();
      const z = b.dataset.z;
      if (z === "fit") fly(focR ? fitBB(focR.bb, 22) : fitBB(UZBB, 18));
      else if (z === "me") { const p = o.mark || o.pickAt; if (p) { const [x, y] = proj(p.lat, p.lon); fly({ cx: x, cy: y, s: 110 }); } }
      else zoomAt(z === "1" ? 2 : .5, W / 2, H / 2, true);
    });
    const ptr = new Map(); let drag = null, moved = 0, pinch = null;
    st.addEventListener("pointerdown", e => {
      if (e.button !== 0 && e.pointerType === "mouse") return;
      ptr.set(e.pointerId, { x: e.clientX, y: e.clientY }); moved = 0; anim = null;
      if (ptr.size === 1) drag = { x: e.clientX, y: e.clientY, cx: view.cx, cy: view.cy };
      if (ptr.size === 2) { const [a, b] = [...ptr.values()]; pinch = { d: Math.hypot(a.x - b.x, a.y - b.y), s: view.s }; }
    });
    st.addEventListener("pointermove", e => {
      if (ptr.has(e.pointerId)) {
        ptr.set(e.pointerId, { x: e.clientX, y: e.clientY });
        if (ptr.size === 2 && pinch) { const [a, b] = [...ptr.values()], d = Math.hypot(a.x - b.x, a.y - b.y), r = el.getBoundingClientRect(); zoomAt(pinch.s * d / pinch.d / view.s, (a.x + b.x) / 2 - r.left, (a.y + b.y) / 2 - r.top); moved = 9; return; }
        if (drag) { const dx = e.clientX - drag.x, dy = e.clientY - drag.y; if (Math.abs(dx) + Math.abs(dy) > 4) { moved = 9; if (!st.hasPointerCapture(e.pointerId)) try { st.setPointerCapture(e.pointerId); } catch (x) {} el.classList.add("grab"); } if (moved) set({ s: view.s, cx: drag.cx - dx / view.s, cy: drag.cy - dy / view.s }); }
        return;
      }
      /* hover: hudud nomi */
      if (!tip || e.pointerType !== "mouse") return;
      const p = e.target.closest("path[data-r],path[data-d]");
      if (!p || e.target.closest(".fpin,.fclu")) { tip.hidden = true; return; }
      const r = el.getBoundingClientRect(), id = p.dataset.r || p.dataset.d, R = p.dataset.r ? RM[id] : DM[id];
      const n = p.dataset.r ? (o.counts || {})[id] : (o.dcounts || {})[id];
      tip.hidden = false; tip.innerHTML = `<b>${R.n || R.sh}</b>${n != null ? `<span>${n} ta murojaat</span>` : ""}${o.onRegion ? `<small>Bosing — tanlash</small>` : ""}`;
      tip.style.transform = `translate(${e.clientX - r.left + 14}px,${e.clientY - r.top + 12}px)`;
    });
    const up = e => { ptr.delete(e.pointerId); if (ptr.size < 2) pinch = null; if (!ptr.size) { drag = null; el.classList.remove("grab"); } };
    st.addEventListener("pointerup", up); st.addEventListener("pointercancel", up);
    st.addEventListener("pointerleave", () => tip && (tip.hidden = true));
    st.addEventListener("click", e => {
      if (moved) { e.stopPropagation(); e.preventDefault(); moved = 0; return; }
      const cl = e.target.closest(".fclu");
      if (cl) { e.stopPropagation(); const c = cls[+cl.dataset.cl]; if (!c) return; const xs = c.a.map(p => p.x), ys = c.a.map(p => p.y); const v = fitBB([Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)], 60); v.s = Math.max(v.s, view.s * 2.2); fly(v); return; }
      if (e.target.closest(".fpin")) return;
      const r = el.getBoundingClientRect(), [mx, my] = toM(e.clientX - r.left, e.clientY - r.top);
      if (o.pick) { const [lat, lon] = unproj(mx, my); o.pickAt = { lat, lon }; dispatchEvent(new CustomEvent("fm:pick", { detail: { lat, lon, key } })); return; }
      const p = e.target.closest("path[data-r],path[data-d]");
      if (p && o.onRegion) { e.stopPropagation(); dispatchEvent(new CustomEvent("fm:region", { detail: { r: p.dataset.r || DM[p.dataset.d].r, d: p.dataset.d || null, key } })); }
    }, true);
    st.addEventListener("dblclick", e => { e.preventDefault(); const r = el.getBoundingClientRect(); zoomAt(2, e.clientX - r.left, e.clientY - r.top, true); });
    let ht = 0;
    el.addEventListener("wheel", e => {
      if (o.wheel === "ctrl" && !(e.ctrlKey || e.metaKey)) { const h = el.querySelector(".fm-hint"); h.hidden = false; clearTimeout(ht); ht = setTimeout(() => h.hidden = true, 1300); return; }
      e.preventDefault(); const r = el.getBoundingClientRect(); zoomAt(Math.exp(-e.deltaY * (e.deltaMode ? .05 : .0022)), e.clientX - r.left, e.clientY - r.top);
    }, { passive: false });
    el.fly = to => fly(to);
  }

  /* tashqi yordamchilar */
  function bbOf(id) { return (RM[id] || DM[id] || {}).bb; }
  return { html, proj, unproj, where, randIn, km, R: U.R, D: U.D, RM, DM, bbOf, V };
})();
