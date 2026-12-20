/* Faol Fuqaro — logotip, suratlar, xarita, grafiklar */
window.ART = (function () {
  let uid = 0;
  const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const pad = n => String(n).padStart(2, "0");
  const fd = t => { const d = new Date(t); return pad(d.getDate()) + "." + pad(d.getMonth() + 1) + " · " + pad(d.getHours()) + ":" + pad(d.getMinutes()); };
  const fday = t => { const d = new Date(t); return pad(d.getDate()) + "." + pad(d.getMonth() + 1) + "." + d.getFullYear(); };
  const ago = (t, now) => { const m = Math.max(0, Math.round((now - t) / 6e4)); if (m < 1) return "hozir"; if (m < 60) return m + " daq oldin"; const h = Math.round(m / 60); if (h < 48) return h + " soat oldin"; return Math.round(h / 24) + " kun oldin"; };
  const num = n => String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, " ");
  const cssv = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();

  /* ---------- LOGOTIP: nuqta-belgi ichida tasdiq, yuqorida «faol» signali ---------- */
  function logo(size = 36, o = {}) {
    const i = "lg" + (uid++);
    return `<svg class="fflogo" width="${size}" height="${size}" viewBox="0 0 64 64" aria-hidden="true"><defs>
<linearGradient id="${i}a" x1="0" y1="0" x2="1" y2="1"><stop offset="0" style="stop-color:var(--brand,#3D5AFE)"/><stop offset="1" style="stop-color:var(--brand-2,#7C3AED)"/></linearGradient>
<linearGradient id="${i}b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#E6EAFF"/></linearGradient></defs>
${o.bare ? "" : `<rect width="64" height="64" rx="19" fill="url(#${i}a)"/><path d="M0 19A19 19 0 0 1 19 0h26a19 19 0 0 1 19 19v7C44 19 20 20 0 29z" fill="#fff" opacity=".13"/><rect x=".75" y=".75" width="62.5" height="62.5" rx="18.25" fill="none" stroke="#fff" stroke-opacity=".22" stroke-width="1.5"/>`}
<path d="M32 55.500S14.500 42.200 14.500 28.300a17.500 17.500 0 0 1 35 0C49.500 42.200 32 55.500 32 55.500z" fill="url(#${i}b)"/>
<path d="M23.600 28.200l6 6 11-12.200" stroke="url(#${i}a)" stroke-width="5.400" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
<circle class="lg-ring" cx="50" cy="13.500" r="6.500" fill="none" stroke="#34D399" stroke-width="2"/>
<circle cx="50" cy="13.500" r="6.500" fill="#22C55E" stroke="#fff" stroke-width="2.600"/></svg>`;
  }
  const brand = (size = 36, sub = "") => `${logo(size)}<span class="wm"><span>Faol<b>Fuqaro</b></span>${sub ? `<small>${sub}</small>` : ""}</span>`;

  /* ---------- SURATLAR (Flow AI bilan yaratilgan namunalar yoki botdan kelgan haqiqiy surat) ---------- */
  function scene(c, after, seed = 1, opt = {}) {
    const im = (window.FF && FF.CM && FF.CM[c] && FF.CM[c].im) || c;
    const src = opt.src || `img/${im}-${after ? 2 : 1}.jpg`;
    const st = opt.src ? "" : `object-position:${[50, 28, 72][Math.abs(seed | 0) % 3]}% 62%;${(seed | 0) % 2 ? "transform:scaleX(-1);" : ""}`;
    let h = `<img src="${esc(src)}" alt="${after ? "Keyingi" : "Oldingi"} holat surati" loading="lazy" draggable="false" style="${st}">`;
    if (opt.stamp !== false) h += `<span class="stamp"><i class="ti ti-map-pin"></i>${after ? "KEYIN" : "OLDIN"}${opt.gps ? " · " + esc(opt.gps) : ""}</span>` + (opt.ai ? `<span class="aiok"><i class="ti ti-sparkles"></i>AI ✓ ${opt.ai}%</span>` : "");
    return h;
  }

  /* ---------- XARITA: js/map.js (butun O'zbekiston, OpenStreetMap + geoBoundaries) ---------- */
  const map = (pins, o = {}) => FMAP.html(pins, o);

  /* ---------- QR KOD (2-versiya, M darajasi, bayt rejimi; 26 baytgacha) ---------- */
  function qrMatrix(text) {
    const N = 25, DATA = 28, ECN = 16, bytes = Array.from(new TextEncoder().encode(text)).slice(0, 26), bits = [];
    const put = (v, n) => { for (let i = n - 1; i >= 0; i--) bits.push((v >> i) & 1); };
    put(4, 4); put(bytes.length, 8); bytes.forEach(b => put(b, 8));
    for (let i = 0; i < 4 && bits.length < DATA * 8; i++) bits.push(0);
    while (bits.length % 8) bits.push(0);
    const cw = []; for (let i = 0; i < bits.length; i += 8) cw.push(parseInt(bits.slice(i, i + 8).join(""), 2));
    for (let k = 0; cw.length < DATA; k++) cw.push(k % 2 ? 0x11 : 0xEC);
    const EXP = new Array(512), LOG = new Array(256); let x = 1;
    for (let i = 0; i < 255; i++) { EXP[i] = x; LOG[x] = i; x <<= 1; if (x & 256) x ^= 0x11D; }
    for (let i = 255; i < 512; i++) EXP[i] = EXP[i - 255];
    const mul = (a, b) => a && b ? EXP[LOG[a] + LOG[b]] : 0;
    let g = [1];
    for (let i = 0; i < ECN; i++) { const ng = new Array(g.length + 1).fill(0); g.forEach((c, j) => { ng[j] ^= c; ng[j + 1] ^= mul(c, EXP[i]); }); g = ng; }
    const rem = cw.concat(new Array(ECN).fill(0));
    for (let i = 0; i < DATA; i++) { const c = rem[i]; if (c) for (let j = 0; j < g.length; j++) rem[i + j] ^= mul(g[j], c); }
    const all = cw.concat(rem.slice(DATA));
    const M = Array.from({ length: N }, () => new Array(N).fill(false)), F = Array.from({ length: N }, () => new Array(N).fill(false));
    const set = (r, c, v) => { M[r][c] = !!v; F[r][c] = true; };
    const finder = (r0, c0) => { for (let r = -1; r <= 7; r++) for (let c = -1; c <= 7; c++) { const rr = r0 + r, cc = c0 + c; if (rr < 0 || cc < 0 || rr >= N || cc >= N) continue; const inn = r >= 0 && r <= 6 && c >= 0 && c <= 6; set(rr, cc, inn && (r === 0 || r === 6 || c === 0 || c === 6 || (r >= 2 && r <= 4 && c >= 2 && c <= 4))); } };
    finder(0, 0); finder(0, N - 7); finder(N - 7, 0);
    for (let i = 8; i < N - 8; i++) { set(6, i, i % 2 === 0); set(i, 6, i % 2 === 0); }
    for (let r = -2; r <= 2; r++) for (let c = -2; c <= 2; c++) set(18 + r, 18 + c, Math.max(Math.abs(r), Math.abs(c)) !== 1);
    const fb = (() => { let rm = 0; for (let i = 0; i < 10; i++) rm = (rm << 1) ^ ((rm >>> 9) * 0x537); return (0 << 10 | rm) ^ 0x5412; })(), bit = i => (fb >> i) & 1;
    for (let i = 0; i <= 5; i++) set(i, 8, bit(i));
    set(7, 8, bit(6)); set(8, 8, bit(7)); set(8, 7, bit(8));
    for (let i = 9; i < 15; i++) set(8, 14 - i, bit(i));
    for (let i = 0; i < 8; i++) set(8, N - 1 - i, bit(i));
    for (let i = 8; i < 15; i++) set(N - 15 + i, 8, bit(i));
    set(N - 8, 8, 1);
    const db = []; all.forEach(b => { for (let i = 7; i >= 0; i--) db.push((b >> i) & 1); });
    let k = 0, up = true;
    for (let c = N - 1; c > 0; c -= 2) {
      if (c === 6) c--;
      for (let i = 0; i < N; i++) { const r = up ? N - 1 - i : i; for (let d = 0; d < 2; d++) { const cc = c - d; if (F[r][cc]) continue; let v = k < db.length ? db[k] : 0; k++; if ((r + cc) % 2 === 0) v ^= 1; M[r][cc] = !!v; } }
      up = !up;
    }
    return M;
  }
  function qr(text, px = 180, col = "#0b1229") {
    const M = qrMatrix(text), N = M.length, q = 3;
    let d = ""; M.forEach((row, r) => row.forEach((v, c) => { if (v) d += `M${c + q} ${r + q}h1v1h-1z`; }));
    return `<svg class="qr" viewBox="0 0 ${N + q * 2} ${N + q * 2}" width="${px}" height="${px}" shape-rendering="crispEdges" role="img" aria-label="QR kod: ${esc(text)}"><rect width="100%" height="100%" fill="#fff"/><path d="${d}" fill="${col}"/></svg>`;
  }

  /* ---------- GRAFIKLAR ---------- */
  function line(series, labels, o = {}) {
    const W = o.w || 640, Hh = o.h || 220, P = { l: 36, r: 10, t: 14, b: 26 };
    const max = Math.max(1, ...series.flatMap(s => s.v)) * 1.15, n = labels.length;
    const X = i => P.l + i * (W - P.l - P.r) / Math.max(1, n - 1), Y = v => P.t + (1 - v / max) * (Hh - P.t - P.b);
    const k = "c" + (uid++);
    let s = `<svg viewBox="0 0 ${W} ${Hh}" class="chart" role="img" aria-label="${esc(o.label || "Grafik")}"><defs>${series.map((sr, i) => `<linearGradient id="${k}${i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${sr.c}" stop-opacity=".28"/><stop offset="1" stop-color="${sr.c}" stop-opacity="0"/></linearGradient>`).join("")}</defs>`;
    for (let j = 0; j <= 4; j++) { const v = max / 1.15 * j / 4, y = Y(v); s += `<path d="M${P.l} ${y}H${W - P.r}" stroke="currentColor" opacity=".08"/><text x="${P.l - 8}" y="${y + 4}" font-size="11" text-anchor="end" fill="currentColor" opacity=".5">${num(v)}</text>`; }
    labels.forEach((l, i) => { if (n < 14 || i % 2 === 0) s += `<text x="${X(i)}" y="${Hh - 6}" font-size="11" text-anchor="middle" fill="currentColor" opacity=".5">${esc(l)}</text>`; });
    series.forEach((sr, i) => {
      const pts = sr.v.map((v, j) => [X(j), Y(v)]);
      const d = pts.map((p, j) => (j ? "L" : "M") + p[0].toFixed(1) + " " + p[1].toFixed(1)).join("");
      if (sr.fill !== false) s += `<path class="ar" d="${d}L${X(n - 1)} ${Hh - P.b}L${X(0)} ${Hh - P.b}Z" fill="url(#${k}${i})"/>`;
      s += sr.dash ? `<path d="${d}" stroke="${sr.c}" stroke-width="2.5" fill="none" stroke-dasharray="5 5" stroke-linecap="round"/>` : `<path class="ln" pathLength="1" d="${d}" stroke="${sr.c}" stroke-width="2.6" fill="none" stroke-linejoin="round" stroke-linecap="round"/>`;
      const lp = pts[pts.length - 1]; s += `<circle class="dotp" cx="${lp[0]}" cy="${lp[1]}" r="4.500" fill="${sr.c}" stroke="#fff" stroke-width="2"/>`;
    });
    return s + "</svg>";
  }
  function donut(parts, o = {}) {
    const R = 54, C = 2 * Math.PI * R, tot = parts.reduce((a, p) => a + p.v, 0) || 1; let off = 0;
    let s = `<svg viewBox="0 0 140 140" class="donut" role="img" aria-label="${esc(o.label || "Ulushlar")}"><circle cx="70" cy="70" r="${R}" fill="none" stroke="currentColor" stroke-opacity=".08" stroke-width="16"/>`;
    parts.forEach(p => { const l = p.v / tot * C; if (l > .5) s += `<circle cx="70" cy="70" r="${R}" fill="none" stroke="${p.c}" stroke-width="16" stroke-dasharray="${Math.max(.5, l - 2)} ${C - l + 2}" stroke-dashoffset="${-off}" transform="rotate(-90 70 70)"/>`; off += l; });
    return s + `<text x="70" y="68" text-anchor="middle" font-size="24" font-weight="800" fill="currentColor">${esc(o.big || "")}</text><text x="70" y="88" text-anchor="middle" font-size="10.500" fill="currentColor" opacity=".6">${esc(o.small || "")}</text></svg>`;
  }
  function ring(p, c, size = 64) {
    const R = 26, C = 2 * Math.PI * R;
    return `<svg viewBox="0 0 64 64" width="${size}" height="${size}" class="ringc" aria-hidden="true"><circle cx="32" cy="32" r="${R}" fill="none" stroke="currentColor" stroke-opacity=".1" stroke-width="7"/><circle class="rg" cx="32" cy="32" r="${R}" fill="none" stroke="${c}" stroke-width="7" stroke-linecap="round" stroke-dasharray="${p / 100 * C} ${C}" transform="rotate(-90 32 32)"/><text x="32" y="37" text-anchor="middle" font-size="16" font-weight="800" fill="currentColor">${p}</text></svg>`;
  }
  function spark(v, c) {
    const W = 120, Hh = 36, mx = Math.max(...v), mn = Math.min(...v);
    const d = v.map((x, i) => (i ? "L" : "M") + (i * W / (v.length - 1)).toFixed(1) + " " + (Hh - 4 - (x - mn) / (mx - mn || 1) * (Hh - 8)).toFixed(1)).join("");
    return `<svg viewBox="0 0 ${W} ${Hh}" class="spark" preserveAspectRatio="none" aria-hidden="true"><path class="ln" pathLength="1" d="${d}" stroke="${c}" stroke-width="2" fill="none" stroke-linecap="round" vector-effect="non-scaling-stroke"/></svg>`;
  }

  return { esc, fd, fday, ago, num, cssv, logo, brand, scene, map, line, donut, ring, spark, qr, qrMatrix };
})();
