/* diagram-studio page audit. Runs only during the check, never in the finished page.
   Measures the real layout and writes window.igReport = {errors, notes, map}.
   ERRORS are faults a reader would see. NOTES are questions for the designer; ignoring one is fine.
   Opt out on an element (or a parent): data-ok="overlap contrast clip small cover". */
(() => {
'use strict';
const D = document, all = (q, r = D) => [...r.querySelectorAll(q)], R = Math.round;
const errors = [], notes = []; window.dgStill = true;
const push = (list, key, msg) => { if (!list.some(x => x.key === key)) list.push({ key, msg }); };

/* ---------- colour ---------- */
const cv = D.createElement('canvas'); cv.width = cv.height = 1;
const cx = cv.getContext('2d', { willReadFrequently: true }), cache = new Map();
function rgba(s) {
  if (cache.has(s)) return cache.get(s);
  cx.clearRect(0, 0, 1, 1); cx.fillStyle = '#000'; cx.fillStyle = s; cx.fillRect(0, 0, 1, 1);
  const d = cx.getImageData(0, 0, 1, 1).data, c = [d[0], d[1], d[2], d[3] / 255]; cache.set(s, c); return c;
}
const over = (t, b) => { const a = t[3]; return [0, 1, 2].map(i => t[i] * a + b[i] * (1 - a)).concat(1); };
const lum = c => { const f = c.slice(0, 3).map(v => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }); return .2126 * f[0] + .7152 * f[1] + .0722 * f[2]; };
const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
const hex = c => '#' + c.slice(0, 3).map(v => R(v).toString(16).padStart(2, '0')).join('');
const COL = /(?:rgba?|hsla?|oklch|oklab|lab|lch|color|color-mix)\((?:[^()]|\([^()]*\))*\)|#[0-9a-f]{3,8}/gi;

window.igAudit = () => {
  const canvas = D.getElementById('canvas');
  if (!canvas) { errors.push({ msg: 'no <main id="canvas"> in the page' }); return done({}); }
  const CW = canvas.offsetWidth, CH = canvas.offsetHeight, short = Math.min(CW, CH), area = CW * CH;
  const guard = D.createElement('style'); guard.textContent = '*{pointer-events:auto!important}'; D.head.append(guard);
  scrollTo(0, 0);
  const origin = canvas.getBoundingClientRect(), OX = origin.left + scrollX, OY = origin.top + scrollY;
  const rel = r => ({ x: r.left + scrollX - OX, y: r.top + scrollY - OY, w: r.width, h: r.height });
  const cs = new Map(), css = e => { let c = cs.get(e); if (!c) cs.set(e, c = getComputedStyle(e)); return c; };
  const isSvg = e => e.namespaceURI === 'http://www.w3.org/2000/svg';
  const ok = (e, what) => { for (; e && e !== D; e = e.parentElement) if ((e.dataset?.ok || '').includes(what)) return true; return false; };
  const opac = e => { let o = 1; for (; e && e !== D.body; e = e.parentElement) o *= +css(e).opacity; return o; };
  const sel = e => { for (let p = e; p && p !== canvas; p = p.parentElement) { if (p.id) return (p === e ? '' : 'in ') + '#' + p.id; const c = p.getAttribute('class'); if (c && !/^ig-(label|value)/.test(c)) return (p === e ? '' : 'in ') + '.' + c.trim().split(/\s+/).filter(x => x).slice(0, 2).join('.'); } return e.tagName.toLowerCase(); };
  const at = b => `at x ${R(b.x)}, y ${R(b.y)}`;
  const q = s => { s = s.replace(/\s+/g, ' ').trim(); return '"' + (s.length > 38 ? s.slice(0, 36) + '…' : s) + '"'; };
  const cut = (a, b) => { const w = Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x), h = Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y); return w > 0 && h > 0 ? { w, h } : null; };
  const stack = (x, y) => {                // elements under a canvas point, top first
    let vx = x + OX - scrollX, vy = y + OY - scrollY;
    if (vy < 1 || vy > innerHeight - 2 || vx < 1 || vx > innerWidth - 2) { scrollTo(Math.max(0, x + OX - innerWidth / 2), Math.max(0, y + OY - innerHeight / 2)); vx = x + OX - scrollX; vy = y + OY - scrollY; }
    return D.elementsFromPoint(vx, vy);
  };

  /* ---------- every line of text, as an ink box ---------- */
  const lines = [], walker = D.createTreeWalker(canvas, NodeFilter.SHOW_TEXT);
  for (let n; (n = walker.nextNode());) {
    const e = n.parentElement;
    if (!n.data.trim() || !e || /^(script|style|title|desc|defs)$/i.test(e.tagName) || e.closest('defs,symbol,clipPath,mask')) continue;
    const c = css(e); if (c.visibility !== 'visible' || opac(e) < .04) continue;
    const g = D.createRange(); g.selectNodeContents(n);
    const rects = [...g.getClientRects()].filter(r => r.width > .5 && r.height > .5); if (!rects.length) continue;
    const fs = parseFloat(c.fontSize); cx.font = `${c.fontStyle} ${c.fontWeight} ${fs}px ${c.fontFamily}`;
    const m = cx.measureText(n.data.trim()), full = m.fontBoundingBoxAscent + m.fontBoundingBoxDescent || fs * 1.2;
    let rot = false, up = false;
    for (let p = e; p && p !== canvas; p = p.parentElement) { const t = css(p).transform; if (t && t !== 'none') { const [a, b] = t.match(/-?[\d.e-]+/g).map(Number); if (Math.abs(b) > .02) rot = true; } }
    if (isSvg(e) && e.getScreenCTM) { const t = e.getScreenCTM(); if (Math.abs(t.b) > .02 * Math.abs(t.a)) rot = true; }
    if (/vertical|sideways/.test(c.writingMode)) up = true;
    const merged = [];
    for (const r0 of rects) { const r = rel(r0), l = merged[merged.length - 1]; if (l && Math.abs(l.y - r.y) < 3 && r.x <= l.x + l.w + 3) { const x1 = Math.max(l.x + l.w, r.x + r.w); l.x = Math.min(l.x, r.x); l.w = x1 - l.x; } else merged.push({ ...r }); }
    for (const b of merged) {
      const k = rot || up ? 1 : b.h / full, box = { ...b };
      const real = isSvg(e) && e.getScreenCTM ? fs * Math.hypot(e.getScreenCTM().a, e.getScreenCTM().b) : fs * (rot || up ? 1 : Math.min(k, 1.5) || 1);
      if (!rot && !up) { const base = b.y + m.fontBoundingBoxAscent * k; b.y = base - m.actualBoundingBoxAscent * k; b.h = (m.actualBoundingBoxAscent + m.actualBoundingBoxDescent) * k; }
      lines.push({ e, n, b, box, rot, up, size: real, bold: +c.fontWeight >= 700, text: n.data });
    }
  }
  const block = e => { let p = e; while (p.parentElement && p !== canvas && css(p).display.startsWith('inline')) p = p.parentElement; return p; };
  const heading = (a, z) => { const h = a.e.closest('h1,h2,h3'); return !!h && h === z.e.closest('h1,h2,h3') && Math.abs(a.size - z.size) < 1; };      // two lines of one title

  /* ---------- cut off, too small, near the edge ---------- */
  for (const l of lines) {
    const { e, b } = l, name = q(l.text), key = name + sel(e);
    const out = [['left', -b.x], ['top', -b.y], ['right', b.x + b.w - CW], ['bottom', b.y + b.h - CH]].filter(x => x[1] > 1.5).sort((p, r) => r[1] - p[1])[0];
    if (out && !ok(e, 'clip')) { push(errors, 'out' + key, `${name} (${sel(e)}) runs ${R(out[1])} px past the ${out[0]} edge of the canvas. Shorten it, make it smaller, or move what comes before it.`); continue; }
    if (!l.rot && !ok(e, 'clip')) for (let p = e; p && p !== canvas; p = p.parentElement) {
      const c = css(p); if (isSvg(p) ? !(p.tagName === 'svg' && /hidden|clip/.test(c.overflow)) : !/hidden|clip|auto|scroll/.test(c.overflow)) continue;
      const r = rel(p.getBoundingClientRect()), d = Math.max(r.x - b.x, r.y - b.y, b.x + b.w - r.x - r.w, b.y + b.h - r.y - r.h);
      if (d > 2) { l.cut = 1; push(errors, 'clip' + key, `${name} is cut off by ${R(d)} px inside its box (${sel(p)}, ${R(r.w)}×${R(r.h)} px). Give the box more room or use less text.`); break; }
    }
    if (!l.rot && !l.up && !l.cut && !isSvg(e) && !ok(e, 'clip')) for (let p = e; p && p !== canvas; p = p.parentElement) {   // text that grew out of the box drawn round it
      const c = css(p), side = ['Top', 'Right', 'Bottom', 'Left'].every(s => parseFloat(c['border' + s + 'Width']) > 0 && c['border' + s + 'Style'] !== 'none'), drawn = side || rgba(c.backgroundColor)[3] > .05;
      if (drawn && !c.display.startsWith('inline')) {
        const r = rel(p.getBoundingClientRect()), d = Math.max(r.x - b.x, r.y - b.y, b.x + b.w - r.x - r.w, b.y + b.h - r.y - r.h);
        const line = side ? parseFloat(c.borderTopWidth) : 0;
        if (d > (side ? -line - l.size * .06 : 2) && cut(r, b)) push(errors, 'spill' + sel(p) + key, `${name} ${d > 2 ? `runs ${R(d)} px out of` : 'touches the border of'} its box (${sel(p)}, ${R(r.w)}×${R(r.h)} px). Make the box larger, or the text shorter or smaller. On purpose: data-ok="clip".`);
        break;
      }
      if (/absolute|fixed/.test(c.position)) break;                       // placed on its own, so not the content of that box
    }
    const phone = l.size * 390 / CW, want = Math.ceil(7 * CW / 390);        // size on a phone screen 390 px wide
    if (phone < 5 && !ok(e, 'small')) push(errors, 'small' + sel(e), `${name} (${sel(e)}) is ${l.size.toFixed(1)} px, unreadable on a phone or in a video. Use at least ${Math.ceil(5 * CW / 390)} px; ${want} px or more reads well.`);
    else if (phone < 7 && !ok(e, 'small')) push(notes, 'small' + sel(e), `${name} (${sel(e)}) is only ${l.size.toFixed(1)} px. Fine for a source line; anything the reader needs wants about ${want} px or more.`);
    const edge = Math.min(b.x, CW - b.x - b.w, b.y, CH - b.y - b.h);
    if (edge < short * .009 && edge > -2 && !ok(e, 'clip')) push(errors, 'edge' + sel(e), `${name} (${sel(e)}) touches the canvas edge. Leave at least ${R(short * .03)} px.`);
    else if (edge < short * .025 && edge > -1 && !ok(e, 'clip')) push(notes, 'edge' + sel(e), `${name} (${sel(e)}) sits ${R(edge)} px from the canvas edge. On purpose?`);
  }

  /* ---------- text on text ---------- */
  const byTop = [...lines].sort((a, b) => a.b.y - b.b.y);
  for (let i = 0; i < byTop.length; i++) for (let j = i + 1; j < byTop.length && byTop[j].b.y < byTop[i].b.y + byTop[i].b.h + byTop[i].size * .3; j++) {
    const a = byTop[i], z = byTop[j]; if (a.n === z.n || a.rot || z.rot || ok(a.e, 'overlap') || ok(z.e, 'overlap')) continue;
    const c = cut(a.b, z.b), gap = z.b.y - a.b.y - a.b.h, side = Math.min(a.b.x + a.b.w, z.b.x + z.b.w) - Math.max(a.b.x, z.b.x);
    const beside = Math.max(a.b.x, z.b.x) - Math.min(a.b.x + a.b.w, z.b.x + z.b.w), level = Math.min(a.b.y + a.b.h, z.b.y + z.b.h) - Math.max(a.b.y, z.b.y);
    if (beside >= 0 && beside < Math.min(a.size, z.size) * .25 && Math.max(a.size, z.size) < short * .05 && level > .5 * Math.min(a.b.h, z.b.h) && block(a.e) !== block(z.e) && !a.e.closest('svg,.sc-code,.sc-table') && !ok(a.e, 'overlap')) push(notes, 'side' + q(a.text), `${q(a.text)} and ${q(z.text)} nearly touch side by side (${R(beside)} px between them, ${at(z.b)}).`);
    if (gap >= 0 && gap < Math.min(a.size, z.size) * .12 && side > 8 && !heading(a, z) && block(a.e) !== block(z.e) && !a.e.closest('svg')) push(notes, 'gap' + q(a.text), `${q(a.text)} and ${q(z.text)} nearly touch (${R(gap)} px between them, ${at(z.b)}).`);
    if (side > 8 && gap > -2 && gap < Math.min(a.size, z.size) * .06 && Math.max(a.size, z.size) < short * .06 && !heading(a, z) && block(a.e) !== block(z.e) && !a.e.closest('svg')) { push(errors, 'lap' + q(a.text) + q(z.text), `${q(a.text)} (${sel(a.e)}) and ${q(z.text)} (${sel(z.e)}) touch, ${at(z.b)}. They need about ${R(Math.min(a.size, z.size) * .5)} px between them.`); continue; }
    if (!c || c.w < 2 || c.h < 2) continue;
    if ((block(a.e) === block(z.e) || heading(a, z)) && !a.e.closest("svg") && c.h < .4 * Math.min(a.size, z.size)) continue;
    if (c.w * c.h / Math.min(a.b.w * a.b.h, z.b.w * z.b.h) > .1 || (c.h > 5 && c.w > 5)) push(errors, 'lap' + q(a.text) + q(z.text), `${q(a.text)} (${sel(a.e)}) and ${q(z.text)} (${sel(z.e)}) overlap by ${R(c.w)}×${R(c.h)} px, ${at(z.b)}. Move one, or add space between them.`);
  }

  /* ---------- covered text and contrast ---------- */
  const mix = (ss, t) => { if (t <= ss[0][0]) return ss[0][1]; for (let i = 1; i < ss.length; i++) if (t <= ss[i][0]) { const [a, p] = ss[i - 1], [b, q] = ss[i], k = (t - a) / (b - a || 1); return p.map((v, j) => v + (q[j] - v) * k); } return ss[ss.length - 1][1]; };
  const paint = (e, xy) => {                     // {c: colour} or {many: [...]} or null when it paints nothing
    const c = css(e), o = opac(e); if (o < .02 || c.visibility !== 'visible') return null;
    if (e.tagName === 'CANVAS' && xy) { try { const r = e.getBoundingClientRect(), g = e.getContext('2d'); if (g && r.width && !g.getImageData(R((xy[0] - r.left) / r.width * e.width), R((xy[1] - r.top) / r.height * e.height), 1, 1).data[3]) return null; } catch { /* not readable: judge it as a picture */ } }
    if (/^(img|image|video|canvas)$/i.test(e.tagName)) return { photo: 1 };
    if (c.mixBlendMode !== 'normal' || /url\(/.test(c.filter) && D.querySelector(c.filter.match(/url\("?[^"#)]*(#[^")]+)/)?.[1] || 'x-x')?.querySelector('feTurbulence,feImage')) return { photo: 1, soft: 1 };   // grain or blended ink: colour unknown, covers nothing
    if (isSvg(e)) {
      if (/^(svg|g|text|tspan|textPath|a|use)$/.test(e.tagName)) return null;
      const f = c.fill; if (f === 'none' || e.tagName === 'line' || e.tagName === 'path' && (b => b.width < 1 || b.height < 1)(e.getBBox())) { const s = c.stroke; if (s === 'none') return null; const k = rgba(s).slice(); k[3] *= o * c.strokeOpacity; return s.includes('url(') ? { photo: 1 } : { c: k, line: 1 }; }
      if (f.includes('url(')) { const g = D.querySelector(f.match(/url\("?(#[^")]+)/)?.[1] || 'x-x'); if (g && g.tagName === 'linearGradient' && xy && !g.hasAttribute('gradientTransform')) { const v = (n, d) => { const x = g.getAttribute(n); return x == null ? d : x.endsWith('%') ? parseFloat(x) / 100 : +x; }, user = g.getAttribute('gradientUnits') === 'userSpaceOnUse', m = e.getScreenCTM(), bb = e.getBBox(); let x = (xy[0] - m.e) / m.a, y = (xy[1] - m.f) / m.d; if (!user) { x = (x - bb.x) / bb.width; y = (y - bb.y) / bb.height; } const X1 = v('x1', 0), Y1 = v('y1', 0), dx = v('x2', 1) - X1, dy = v('y2', 0) - Y1, t = ((x - X1) * dx + (y - Y1) * dy) / (dx * dx + dy * dy || 1); const ss = all('stop', g).map(s => { const k = rgba(css(s).stopColor).slice(); k[3] *= css(s).stopOpacity * o * c.fillOpacity; const f = s.getAttribute('offset') || '0'; return [f.endsWith('%') ? parseFloat(f) / 100 : +f, k]; }); if (ss.length) return { c: mix(ss, t) }; }
      const st = g ? all('stop', g).map(s => { const k = rgba(css(s).stopColor).slice(); k[3] *= css(s).stopOpacity * o * c.fillOpacity; return k; }) : []; return st.length ? { many: st } : { photo: 1 }; }
      const k = rgba(f).slice(); k[3] *= o * c.fillOpacity; return k[3] > .02 ? { c: k } : null;
    }
    if (c.backgroundImage !== 'none' && !/text/.test(c.backgroundClip + c.webkitBackgroundClip)) {
      if (/url\(/.test(c.backgroundImage)) return { photo: 1 };
      const st = (c.backgroundImage.match(COL) || []).map(s => { const k = rgba(s).slice(); k[3] *= o; return k; }); const under = rgba(c.backgroundColor);
      const one = c.backgroundImage.match(/^linear-gradient\((?:(-?[\d.]+)deg, )?((?:rgba?\([^)]*\)(?: -?[\d.]+%)?(?:, )?)+)\)$/);
      if (one && xy && c.backgroundSize === 'auto') { const r = e.getBoundingClientRect(), A = (one[1] == null ? 180 : +one[1]) * Math.PI / 180, L = Math.abs(r.width * Math.sin(A)) + Math.abs(r.height * Math.cos(A)), t = ((xy[0] - r.left - r.width / 2) * Math.sin(A) - (xy[1] - r.top - r.height / 2) * Math.cos(A)) / L + .5; const p = [...one[2].matchAll(/(rgba?\([^)]*\))(?: (-?[\d.]+)%)?/g)], ss = p.map((m, i) => [m[2] != null ? m[2] / 100 : i / (p.length - 1), rgba(m[1]).slice()]); if (p.every((m, i) => m[2] != null || !i || i === p.length - 1 || p.every(z => z[2] == null))) { const k = mix(ss, t).slice(); k[3] *= o; return { c: under[3] ? over(k, under) : k }; } }
      return { many: st.map(k => under[3] ? over(k, under) : k) };
    }
    const k = rgba(c.backgroundColor).slice(); k[3] *= o; return k[3] > .02 ? { c: k } : null;
  };
  const page = (() => { const b = rgba(css(D.body).backgroundColor), h = rgba(css(D.documentElement).backgroundColor); return b[3] ? over(b, [255, 255, 255, 1]) : h[3] ? over(h, [255, 255, 255, 1]) : [255, 255, 255, 1]; })();
  const grounds = new Map();             // background under the previous line of the same text
  for (const l of lines) {
    const { e, b } = l, c = css(e), fillS = isSvg(e) ? c.fill : c.webkitTextFillColor || c.color;
    if (l.cut || b.x + b.w < 0 || b.y > CH) continue;
    const ink = fillS.includes('url(') || /text/.test(c.backgroundClip + (c.webkitBackgroundClip || '')) ? null : rgba(fillS).slice(); if (ink) ink[3] *= opac(e) * (isSvg(e) ? +c.fillOpacity : 1);
    let worst = 99, bg = null, covered = 0, photo = 0, n = 0; const N = Math.max(7, Math.min(36, R(b.w / (l.size * .75)))), who = new Set(), seenBg = [];
    for (let i = 0; i < N + 4; i++) {        // points along the middle, about one per letter or two, then the four corners
      const mid = i < N, x = b.x + b.w * (mid ? (i + .5) / N : (i - N) % 2 ? .93 : .07), y = b.y + b.h * (mid ? .5 : i - N < 2 ? .06 : .94); if (x < 0 || x > CW || y < 0 || y > CH) continue;
      const st = stack(x, y), xy = [x + OX - scrollX, y + OY - scrollY], ix0 = st.findIndex(s => s === e || e.contains(s) || (s.contains(e) && s !== canvas && !isSvg(s))), ix = ix0 > 0 && st[ix0] !== canvas && st[ix0].contains(canvas) ? 0 : ix0;   /* the letter sticks out of its own box: what lies on top there is its ground, never the page behind the canvas */ if (ix < 0) continue; n++;
      if (mid) for (const s of st.slice(0, ix)) { if (s.closest('.ig-link') || isSvg(e) && s.closest('text')) continue; const p = paint(s, xy); if (p && !p.line && !p.soft && (p.photo || p.many || p.c[3] > .6)) { covered++; who.add(/^(in |$)/.test(sel(s)) ? `a <${s.tagName.toLowerCase()}> ${sel(s)}`.trim() : sel(s)); break; } }
      if (!ink) continue;
      let cols = null, accs = [[0, 0, 0, 0]];
      const halo = isSvg(e) && c.stroke !== 'none' && c.paintOrder.startsWith('stroke') && parseFloat(c.strokeWidth) >= 3;
      if (halo) cols = [over(rgba(c.stroke), page)];
      else for (const s of st.slice(ix)) {
        const p = paint(s, xy); if (!p || p.line) continue; if (p.photo) { photo = 1; break; }
        accs = accs.flatMap(acc => (p.many || [p.c]).map(z => { const a = acc[3] + z[3] * (1 - acc[3]); return a ? [0, 1, 2].map(k => (acc[k] * acc[3] + z[k] * z[3] * (1 - acc[3])) / a).concat(a) : acc; }));
        if (accs.length > 6) { accs.sort((u, v) => lum(over(u, page)) - lum(over(v, page))); accs = [accs[0], accs[accs.length - 1]]; }
        if (accs.every(v => v[3] > .985)) break;
      }
      if (photo) break; if (!cols) cols = accs.map(v => over(v, page));
      if (cols.length === 1) seenBg.push(cols[0]);
      if (!mid) continue;
      const v = Math.min(...cols.map(k => ratio(over(ink, k), k))); if (cols.length > 1 && Math.max(...cols.map(k => ratio(over(ink, k), k))) >= 3 && v < 4.5) { push(notes, 'grad' + sel(e), `${q(l.text)} (${sel(e)}) lies on a gradient; part of that gradient is too close to the text colour. Look at it.`); continue; }
      if (v < worst) { worst = v; bg = cols.reduce((p, k) => ratio(over(ink, k), k) < ratio(over(ink, p), p) ? k : p); }
    }
    { const v = seenBg.map(lum), lo = Math.min(...v), hi = Math.max(...v); if (v.length > 5 && (hi + .05) / (lo + .05) > 1.45 && l.size < short * .07 && !ok(e, 'edge')) { const low = ink ? Math.min(...seenBg.map(k => ratio(over(ink, k), k))) : 9; low < 1.8 && !ok(e, 'contrast') ? push(errors, 'cross' + sel(e) + q(l.text), `${q(l.text)} (${sel(e)}) crosses the edge of a shape that has nearly its own colour (contrast ${low.toFixed(1)}:1), ${at(b)}, so a part of it cannot be read. Put it fully inside or fully outside, or change a colour.`) : push(notes, 'cross' + sel(e) + q(l.text), `${q(l.text)} (${sel(e)}) crosses the edge of a shape, ${at(b)}. Put it fully inside or fully outside.`); } }
    if (seenBg.length > 3 && !isSvg(e)) { const v = seenBg.map(lum).sort((a, b) => a - b)[seenBg.length >> 1], p = grounds.get(l.n); if (p != null && (Math.max(p, v) + .05) / (Math.min(p, v) + .05) > 1.8 && !ok(e, 'edge')) push(notes, 'cross' + sel(e) + q(l.text), `${q(l.text)} (${sel(e)}) wraps onto another shape, ${at(b)}: its lines lie on different backgrounds. Shorten it or give it more room.`); grounds.set(l.n, v); }
    const key = sel(e) + (l.e.closest('svg') ? q(l.text) : ''), name = `${q(l.text)} (${sel(e)})`;
    if (covered >= 2 && !ok(e, 'cover')) push(errors, 'cover' + key, `${name} is covered by ${[...who].join(', ')}, ${at(b)}. Move it in front (z-index, or later in the SVG) or out of the way.`);
    if (photo && !ok(e, 'contrast')) push(notes, 'photo' + key, `${name} lies on an image, so its contrast was not measured. Look at it.`);
    else if (worst < 99 && ink && !ok(e, 'contrast')) {
      const big = l.size >= short * .03 || (l.bold && l.size >= short * .023);
      const tip = lum(bg) > .3 ? 'Darken the text' : 'Lighten the text';
      if (worst < 3) push(errors, 'con' + key, `${name} is hard to read: contrast ${worst.toFixed(1)}:1, ${hex(over(ink, bg))} on ${hex(bg)}, ${at(b)}. ${tip} or change what is behind it; aim for ${big ? '3' : '4.5'}:1 or more.`);
      else if (worst < 4.5 && !big) push(notes, 'con' + key, `${name}: contrast ${worst.toFixed(1)}:1 is weak for small text, ${hex(over(ink, bg))} on ${hex(bg)}.`);
    }
  }

  /* ---------- lines through words, runaway arrowheads ---------- */
  const strokes = all('line,path,polyline,polygon,circle,ellipse', canvas).filter(p => isSvg(p) && !p.closest('defs,symbol,clipPath,mask,pattern,marker,.ig-chart,.ig-link') && (p.tagName === 'line' || css(p).fill === 'none' || (b => b.width < 1 || b.height < 1)(p.getBBox())) && css(p).stroke !== 'none' && !css(p).stroke.includes('url('));
  strokes.forEach(p => {
    const t = p.getScreenCTM(); if (!t || ok(p, 'overlap')) return; const len = p.getTotalLength(), k = rgba(css(p).stroke).slice(); k[3] *= opac(p) * css(p).strokeOpacity; if (k[3] < .3 || !len) return;
    const wide = parseFloat(css(p).strokeWidth) * Math.hypot(t.a, t.b), hit = new Map(), reach = wide > 8 ? wide / 2 : 0, step = Math.max(3 / (Math.hypot(t.a, t.b) || 1), len / 1500);
    for (let i = 0; i <= len; i += step) { const v = p.getPointAtLength(i), x = v.x * t.a + v.y * t.c + t.e + scrollX - OX, y = v.x * t.b + v.y * t.d + t.f + scrollY - OY; for (const l of lines) if (!l.rot && !l.up && wide < l.size && x > l.b.x + 3 - reach && x < l.b.x + l.b.w - 3 + reach && y > l.b.y + l.b.h * .1 && y < l.b.y + l.b.h * .9) { if (!hit.has(l)) hit.set(l, []); hit.get(l).push([x, y]); } }
    hit.forEach((pts, l) => {
      if (pts.length < 3 || ok(l.e, 'overlap') || isSvg(l.e) && css(l.e).stroke !== 'none' && css(l.e).paintOrder.startsWith('stroke')) return;
      const [x, y] = pts[pts.length >> 1], st = stack(x, y), a = st.indexOf(p); if (a < 0) return;
      if (st.slice(0, a).some(s => { const c = paint(s); return c && !c.line && (c.photo || c.many || c.c[3] > .6); })) return;   // hidden behind something
      let bg = page; for (const s of st.slice(a + 1).reverse()) { const c = paint(s, [x + OX - scrollX, y + OY - scrollY]); if (c && c.c && !c.line) bg = over(c.c, bg); }
      if (ratio(over(k, bg), bg) > 1.45) push(errors, 'line' + q(l.text), `a line (${sel(p)}) runs through ${q(l.text)}, ${at(l.b)}. Move the words or the line, or shorten the text so it does not wrap that far.`);
    });
  });
  all('rect,div,hr,i,b,span,p', canvas).forEach(p => {      // thin bars used as rules
    const r = rel(p.getBoundingClientRect()); if (Math.min(r.w, r.h) > 12 || Math.min(r.w, r.h) < 1 || Math.max(r.w, r.h) < 24 || p.textContent.trim() || p.closest('defs,symbol,pattern,.ig-chart') || ok(p, 'overlap')) return;
    const c = paint(p); if (!c || !c.c || c.line || c.c[3] < .3) return;
    lines.forEach(l => { const k = !l.rot && !l.up && !ok(l.e, 'overlap') && cut(l.b, r), flat = r.w > r.h; if (!k || k.w < 6 || k.h < Math.min(r.h, l.b.h * .5) || (flat ? r.y < l.b.y + l.b.h * .1 || r.y + r.h > l.b.y + l.b.h * .9 : r.x < l.b.x + 3 || r.x + r.w > l.b.x + l.b.w - 3)) return;
      const x = Math.max(l.b.x, r.x) + k.w / 2, y = Math.max(l.b.y, r.y) + k.h / 2, st = stack(x, y), a = st.indexOf(p); if (a < 0) return; let bg = page; for (const s of st.slice(a + 1).reverse()) { const z = paint(s, [x + OX - scrollX, y + OY - scrollY]); if (z && z.c && !z.line) bg = over(z.c, bg); }
      if (st.slice(0, a).some(s => { const z = paint(s); return z && !z.line && (z.photo || z.many || z.c[3] > .6); })) return;
      if (ratio(over(c.c, bg), bg) > 1.45) push(errors, 'line' + q(l.text), `a line (${sel(p)}) runs through ${q(l.text)}, ${at(l.b)}. Move the words or the line, or shorten the text so it does not wrap that far.`); });
  });
  all('circle,ellipse', canvas).forEach(p => {            // round things that only just lose their edge
    if (p.closest('defs,symbol,clipPath,mask,pattern,marker,.ig-chart') || ok(p, 'clip') || css(p).fill === 'none' && css(p).stroke === 'none') return;
    const r = rel(p.getBoundingClientRect()), d = Math.max(-r.x, -r.y, r.x + r.w - CW, r.y + r.h - CH); if (d > 1 && d < Math.min(r.w, r.h) * .12 && r.w > short * .04) push(notes, 'round' + sel(p) + R(r.x), `a round shape (${sel(p)}, ${at(r)}) loses only ${R(d)} px at the canvas edge, which looks like a mistake. Move it inside, or let much more of it run off.`);
  });
  all('line,path,polyline,polygon', canvas).forEach(p => ['markerStart', 'markerMid', 'markerEnd'].forEach(s => {
    const m = D.querySelector(css(p)[s].match(/url\("?[^"#)]*(#[^")]+)/)?.[1] || 'x-x'); if (!m || ok(p, 'cover')) return;
    const w = (m.markerWidth.baseVal.value) * (m.getAttribute('markerUnits') === 'userSpaceOnUse' ? 1 : parseFloat(css(p).strokeWidth)) * Math.hypot(p.getScreenCTM().a, p.getScreenCTM().b);
    if (w > short * .1) push(errors, 'mk' + m.id, `the arrowhead #${m.id} is about ${R(w)} px wide, because an SVG marker grows with the line's thickness. Set markerUnits="userSpaceOnUse" on it and give its size in px, or use data-link.`);
  }));

  /* ---------- fonts, pictures, charts, arrows ---------- */
  const have = new Set([...D.fonts].map(f => f.family.replace(/["']/g, '').toLowerCase())), fams = new Map();
  lines.forEach(l => { const f = css(l.e).fontFamily.split(',')[0].replace(/["']/g, '').trim(); if (!fams.has(f)) fams.set(f, l); });
  for (const [f, l] of fams) if (!have.has(f.toLowerCase())) push(notes, 'font' + f, `the font "${f}" (first used in ${q(l.text)}) is not inside the file, so the HTML can look different on another computer. "dg.py fonts" lists fonts that are.`);
  if (fams.size > 3) push(notes, 'fams', `${fams.size} font families are used. Two usually look more deliberate.`);
  all('img', canvas).forEach(i => { if (!i.naturalWidth) push(errors, 'img' + sel(i), `a picture did not load (${sel(i)}).`); });
  all('.ig-link-line', canvas).forEach(p => { if (p.closest('.dg-off') || ok(p, 'overlap')) return; const len = p.getTotalLength(), t = p.getScreenCTM(), hit = new Set(); for (let i = 0; i <= len; i += 7) { const v = p.getPointAtLength(i), x = v.x * t.a + t.e + scrollX - OX, y = v.y * t.d + t.f + scrollY - OY; lines.forEach(l => { if (!l.rot && x > l.b.x - 2 && x < l.b.x + l.b.w + 2 && y > l.b.y - 2 && y < l.b.y + l.b.h + 2) hit.add(l); }); } hit.forEach(l => push(errors, 'arrow' + q(l.text), `an arrow crosses ${q(l.text)}, ${at(l.b)}. Change data-from, data-to or data-curve, or move the text.`)); });

  const sum = window.dgAudit({ canvas, rel, css, ok, lines, CW, CH, fail: (k, m) => push(errors, k, m), note: (k, m) => push(notes, k, m) });

  /* ---------- composition questions ---------- */
  const G = 24, cell = CW / G, rows = Math.max(4, R(CH / cell)), occ = Array.from({ length: rows }, () => Array(G).fill(0));
  const fill = (b, v = 1) => { for (let y = Math.max(0, Math.floor(b.y / cell)); y < Math.min(rows, Math.ceil((b.y + b.h) / cell)); y++) for (let x = Math.max(0, Math.floor(b.x / cell)); x < Math.min(G, Math.ceil((b.x + b.w) / cell)); x++) if (!occ[y][x] || v !== 1) occ[y][x] = v; };
  all('*', canvas).forEach(e => { if (/^(g|defs|stop|text|tspan|title|script|style)$/i.test(e.tagName) || e.closest('defs')) return; const p = paint(e); const border = !isSvg(e) && parseFloat(css(e).borderTopWidth) > 0; if (!p && !border) return; const b = rel(e.getBoundingClientRect()); if (b.w * b.h > area * .3 || (!isSvg(e) && !/img/i.test(e.tagName) && e.children.length > 1)) return; fill(b); });
  const letters = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ', legend = [], seen = new Map();
  lines.forEach(l => { const p = isSvg(l.e) ? l.e : block(l.e); if (l.e.closest('.ig-chart')) return; if (!seen.has(p)) { seen.set(p, letters[seen.size] || '+'); if (seen.size <= letters.length) legend.push(`${seen.get(p)} = ${q(p.textContent)}`); } fill(l.b, seen.get(p)); });
  let best = { a: 0 }; const hgt = Array(G).fill(0);
  for (let y = 0; y < rows; y++) { for (let x = 0; x < G; x++) hgt[x] = occ[y][x] ? 0 : hgt[x] + 1; for (let x = 0; x < G; x++) { let m = 1e9; for (let w = x; w < G; w++) { m = Math.min(m, hgt[w]); if (!m) break; const a = m * (w - x + 1); if (a > best.a) best = { a, x, y: y - m + 1, w: w - x + 1, h: m }; } } }
  const share = best.a / (rows * G); if (share > .2) push(notes, 'empty', `the largest empty area is ${R(share * 100)}% of the canvas (${R(best.w * cell)}×${R(best.h * cell)} px at x ${R(best.x * cell)}, y ${R(best.y * cell)}). Good when it isolates the main thing, weak when it is just left over.`);
  const lefts = new Map(); lines.forEach(l => { if (isSvg(l.e) || l.rot || l.up) return; const p = block(l.e), a = css(p).textAlign; if (a === 'center' || a === 'right' || a === 'end') return; for (let k = p.parentElement; k && k !== canvas; k = k.parentElement) { const f = css(k); if (/flex|grid/.test(f.display) && /center/.test(f.justifyContent + f.justifyItems + (f.flexDirection.startsWith('column') ? f.alignItems : ''))) return; if (k.dataset?.is) break; } const r = rel(p.getBoundingClientRect()), x = r.x + parseFloat(css(p).paddingLeft); if (!lefts.has(p)) lefts.set(p, { x, l }); });
  const L = [...lefts.values()].sort((a, b) => a.x - b.x); let near = 0;
  for (let i = 1; i < L.length && near < 3; i++) { const d = L[i].x - L[i - 1].x; if (d > 1.5 && d < 8 && d > .04 * Math.max(L[i].l.size, L[i - 1].l.size)) { near++; push(notes, 'al' + i, `${q(L[i - 1].l.text)} and ${q(L[i].l.text)} start ${d.toFixed(1)} px apart (x ${R(L[i - 1].x)} and ${R(L[i].x)}). Line them up, or make the difference obvious.`); } }
  const sizes = new Set(lines.map(l => R(l.size))); if (sizes.size > 8) push(notes, 'sizes', `${sizes.size} different text sizes (${[...sizes].sort((a, b) => b - a).join(', ')} px). Fewer steps, further apart, read as clearer order.`);
  const words = lines.filter((l, i, a) => a.findIndex(z => z.n === l.n) === i).reduce((a, l) => a + l.text.trim().split(/\s+/).length, 0), lim = R(170 * Math.max(1, CH / CW)); if (words > lim) push(notes, 'words', `${words} words is a lot for this size; around ${lim} or fewer is easier to take in. Cut, or split the diagram.`);
  guard.remove(); scrollTo(0, 0);
  return done({ width: CW, height: CH, words, ...sum, scene: window.dgScene ? window.dgScene() : '', map: occ.map(r => r.map(v => v === 0 ? '·' : v === 1 ? '#' : v).join('')).join('\n'), legend });
};
function done(x) {
  const rep = { scripts: window.pageFaults || [], errors: [...(window.igErrors || []).map(m => m), ...errors.map(e => e.msg)], notes: notes.map(n => n.msg), ...x };
  window.igReport = rep;
  const s = D.createElement('script'); s.type = 'application/json'; s.id = 'ig-report'; s.textContent = 'IGREPORT' + btoa(unescape(encodeURIComponent(JSON.stringify(rep)))) + 'IGEND'; D.body.append(s); return rep;
}
const go = () => { try { window.igAudit(); } catch (e) { errors.push({ msg: 'the check itself failed: ' + e.message }); done({}); } };
window.igReady ? window.igReady.then(() => requestAnimationFrame ? setTimeout(go, 60) : go()) : addEventListener('load', go);
})();

/* diagram checks: does the drawing say what the facts list says, and can the lines and steps be followed?
   Called by the page audit below. Opt out on an element: data-ok="through cross stacked overlap ends". */
window.dgAudit = ({ canvas, rel, css, ok, fail, note, lines, CW, CH }) => {
  const D = document, all = (q, r = D) => [...r.querySelectorAll(q)], R = Math.round, DG = window.DG, sl = DG.slug;
  const F = JSON.parse((D.getElementById('dg-facts') || {}).textContent || 'null');
  const T = all('[data-is]', canvas).map(e => ({ e, name: e.dataset.is, k: sl(e.dataset.is), ink: DG.ink(e) }));
  const thing = n => T.find(t => t.k === sl(n)), at = p => `near x ${R(p[0])}, y ${R(p[1])}`, sum = {};
  const L = all('[data-a]', canvas).map(e => {
    const p = e.matches('path,line,polyline') ? e : e.querySelector('.ig-link-line'), m = p.getScreenCTM(), c = canvas.getBoundingClientRect(), len = p.getTotalLength(), pts = [];
    for (let i = 0; i <= len; i += Math.max(1, 6 / Math.hypot(m.a, m.b))) { const v = p.getPointAtLength(i); pts.push([v.x * m.a + v.y * m.c + m.e - c.left, v.x * m.b + v.y * m.d + m.f - c.top]); }
    return { e, p, pts, a: e.dataset.a, b: e.dataset.b, dir: e.dataset.dir, words: e.dataset.words || '', hand: e.matches('.dg-hand'), unsure: e.dataset.unsure != null, name: `${e.dataset.a} > ${e.dataset.b}` };
  });

  /* ---------- facts ---------- */
  if (!F) note('nofacts', 'there is no facts list (NAME.facts beside the page), so the drawing was not compared with anything. Write one: it takes a minute and finds missing and reversed arrows.');
  else {
    const lost = [], page = sl(lines.map(l => l.text).join(' ')); let seen = 0, good = 0;
    F.things.forEach(f => {
      const t = thing(f.name); if (!t) return lost.push(f.name); if (t.ink.empty || t.ink.box.w < 4) return fail('empty' + t.k, `"${f.name}" has a name tag but nothing is drawn there.`); seen++;
      if (f.label && !page.includes(sl(f.label))) note('unnamed' + t.k, `the words "${f.label}" are nowhere on the page. Can a reader tell which thing that is?`);
    });
    lost.forEach(n => fail('lost' + n, `"${n}" is in the facts list but not in the drawing. Draw it and give it data-is="${n}", or take it out of the list.`));
    T.forEach(t => { if (!F.things.some(f => sl(f.name) === t.k)) fail('extra' + t.k, `"${t.name}" is in the drawing but not in the facts list. Is it true? Then add it to the list. If not, remove it.`); });
    const free = new Set(L), same = (f, l, back) => sl(l.a) === sl(back ? f.b : f.a) && sl(l.b) === sl(back ? f.a : f.b), left = [];
    const words = (f, l) => !f.say || !l.words ? 1 : sl(f.say) === sl(l.words) ? 2 : 0, take = (f, back) => [...free].filter(l => same(f, l, back)).sort((x, y) => words(f, y) - words(f, x))[0];
    const name = f => `${f.a} ${f.two ? '<>' : f.plain ? '-' : '>'} ${f.b}${f.say ? ` (${f.say})` : ''}`;
    F.links.forEach(f => { const l = take(f) && words(f, take(f)) === 2 ? take(f) : null; if (l) { free.delete(l); f.l = l; } });
    F.links.forEach(f => { if (f.l) return; const l = take(f) || ((f.two || f.plain) && take(f, true)); if (l) { free.delete(l); f.l = l; } else left.push(f); });
    F.links.forEach(f => {
      const l = f.l; if (!l) return; good++; const want = f.plain ? 'none' : f.two ? 'two' : 'one';
      if (l.dir !== want) { good--; fail('dir' + name(f), `the line for "${name(f)}" has ${{ none: 'no arrowhead', one: 'one arrowhead', two: 'an arrowhead at both ends' }[l.dir]}; the facts list asks for ${{ none: 'none', one: 'one, at ' + f.b, two: 'both ends' }[want]}.`); }
      if (f.say && l.words && sl(f.say) !== sl(l.words)) note('say' + name(f), `the line "${name(f)}" says "${l.words}" in the drawing. Same meaning?`);
      if (f.unsure && !l.unsure) fail('sure' + name(f), `the facts list marks "${name(f)}" as not known, but the drawing shows it as certain. Add data-unsure to that line, or leave the line out and say so.`);
      if (!f.unsure && l.unsure) note('unsure' + name(f), `"${name(f)}" is drawn as uncertain, but the facts list states it.`);
    });
    left.forEach(f => {
      const back = !f.two && !f.plain && take(f, true); if (back) { free.delete(back); return fail('back' + name(f), `reversed arrow: the facts list says "${f.a} > ${f.b}", the drawing shows "${back.name}".`); }
      if (f.unsure) return note('open' + name(f), `"${name(f)}" is not known and is not drawn. Tell the user.`);
      fail('nolink' + name(f), `missing line: "${name(f)}" is in the facts list but not in the drawing. Add <i data-link="${f.a} ${f.two ? '<>' : f.plain ? '-' : '>'} ${f.b}"${f.say ? ` data-say="${f.say}"` : ''}></i>.`);
    });
    free.forEach(l => fail('nofact' + l.name + l.words, `the drawing has a line "${l.name}"${l.words ? ` (${l.words})` : ''} that is not in the facts list. Is it true? Then add it. If not, remove it.`));
    (F.steps || []).forEach((s, i) => s.names.forEach(n => { if (!F.things.some(f => sl(f.name) === sl(n))) fail('stepname' + n, `step ${i + 1} names "${n}", which is not a thing in the facts list.`); }));
    sum.facts = `${seen} of ${F.things.length} things and ${good} of ${F.links.length} lines match the facts list`; { const own = all('[data-line]', canvas).length; if (own) sum.facts += `. ${own} drawn by hand (data-line): only their ends and direction were compared, so read the words beside them yourself`; }
  }
  all('line,path,polyline', canvas).forEach(p => { if (p.closest('defs,symbol,marker,[data-a],.dg-hand,[data-is]') || ok(p, 'ends')) return; const c = css(p); if (c.markerEnd !== 'none' || c.markerStart !== 'none') { const b = rel(p.getBoundingClientRect()); fail('loose' + R(b.x) + R(b.y), `an arrow ${at([b.x, b.y])} does not say what it connects. Write data-line="first > second" on it, or use data-link. If it is only decoration, add data-ok="ends".`); } });

  /* ---------- things ---------- */
  T.forEach((t, i) => T.slice(i + 1).forEach(z => {
    if (t.k === z.k) return note('twice' + t.k, `"${t.name}" is drawn twice. Lines go to the first one only.`);
    const a = t.ink.box, b = z.ink.box; if (DG.holds(t.e, z.e) || DG.holds(z.e, t.e) || ok(t.e, 'overlap') || ok(z.e, 'overlap')) return;
    const x0 = Math.max(a.x, b.x), y0 = Math.max(a.y, b.y), w = Math.min(a.x + a.w, b.x + b.w) - x0, h = Math.min(a.y + a.h, b.y + b.h) - y0; if (w < 3 || h < 3) return;
    if (t.e.closest('svg') && t.e.closest('svg') === z.e.closest('svg') && Math.min(w, h) < Math.max(CW, CH) * .012) return;      // parts of one drawing that join
    let n = 0; for (let j = 0; j < 14; j++) for (let k = 0; k < 14; k++) { const p = [x0 + w * (j + .5) / 14, y0 + h * (k + .5) / 14]; if (t.ink.on(...p) && z.ink.on(...p)) n++; }
    if (n / 196 * w * h > .03 * Math.min(a.w * a.h, b.w * b.h)) fail('things' + t.k + z.k, `"${t.name}" and "${z.name}" lie on top of each other, ${at([x0, y0])}. Move one by about ${R(Math.min(w, h))} px. If one is inside the other on purpose, put data-ok="overlap" on it.`);
  }));

  /* ---------- defaults nobody decided ---------- */
  const flat = T.filter(t => {                // a rectangle with words and nothing drawn
    const k = t.e, c = css(k); if (k.closest('svg')) { const s = all('*', k).filter(x => x.matches('rect,path,circle,ellipse,polygon,line,polyline,use,image')); return s.length === 1 && s[0].matches('rect'); }
    if (k.querySelector('svg,img,canvas,[data-is]') || all('*', k).some(x => !x.textContent.trim() && x.offsetWidth > 8 && x.offsetHeight > 8)) return false;
    return parseFloat(c.borderTopLeftRadius) < k.offsetHeight * .4 && !/%/.test(c.borderTopLeftRadius) && c.clipPath === 'none' && (c.borderTopStyle !== 'none' || c.backgroundColor !== 'rgba(0, 0, 0, 0)');
  });
  if (T.length > 3 && flat.length > T.length * .75 && !ok(canvas, 'boxes')) fail('boxes', `${flat.length} of ${T.length} things are plain boxes with a word. Draw the ones that have a shape: a person, a phone, a bank, a file, a machine. See "dg.py things" and "dg.py icons WORD". If they truly have none, add data-ok="boxes" to #canvas.`);
  const [r, g, b] = (css(canvas).backgroundColor.match(/[\d.]+/g) || [255, 255, 255]).map(Number), hex = '#' + [r, g, b].map(v => R(v).toString(16).padStart(2, '0')).join('').toUpperCase();
  const cream = r > 235 && r >= g && g > b && r - b > 7 && r - b < 36, navy = b > r + 12 && b >= g && b < 80 && r < 40;
  if ((cream || navy) && !ok(canvas, 'ground')) fail('ground', `the ground is ${cream ? 'cream' : 'navy'} (${hex}), the colour that appears when nobody decided. Take it from the subject's own world: its signs, uniform, packaging, place or time of day. Then check the text contrast again. If ${cream ? 'cream' : 'navy'} really belongs to this subject, add data-ok="ground" to #canvas.`);

  /* ---------- lines ---------- */
  const apart = (p, k) => { if (k.on(...p)) return 0; for (let r = 6; r < 400; r += 6) for (let i = 0; i < 24; i++) if (k.on(p[0] + Math.cos(i / 24 * 6.283) * r, p[1] + Math.sin(i / 24 * 6.283) * r)) return r; return 400; };
  L.forEach(l => {
    const A = thing(l.a), B = thing(l.b); if (!A || !B || !l.pts.length) return; const s = l.pts[0], e = l.pts[l.pts.length - 1];
    if (l.hand && !ok(l.e, 'ends')) {
      const lim = Math.max(36, Math.min(CW, CH) * .04), sa = apart(s, A.ink), eb = apart(e, B.ink);
      if (sa > lim && eb > lim && apart(s, B.ink) <= lim && apart(e, A.ink) <= lim) fail('backward' + l.name, `the line you drew for "${l.name}" starts at ${l.b} and ends at ${l.a}, so its arrowhead points the wrong way. Turn the path round.`);
      else { if (sa > lim) fail('start' + l.name, `the line "${l.name}" starts ${sa >= 400 ? 'far' : sa + ' px'} away from ${l.a}, ${at(s)}. Start it at the edge of ${l.a}, or use data-link, which attaches by itself.`); if (eb > lim) fail('end' + l.name, `the arrow "${l.name}" ends in empty space, ${eb >= 400 ? 'far' : eb + ' px'} away from ${l.b}, ${at(e)}. End it at the edge of ${l.b}, or use data-link.`); }
    }
    if (l.e.dataset.lane == null && !ok(l.e, 'through')) T.forEach(t => {
      if (t === A || t === B || [A, B].some(z => DG.holds(t.e, z.e) || DG.holds(z.e, t.e)) || ok(t.e, 'through')) return;
      const hit = l.pts.filter(p => t.ink.on(...p)); if (hit.length > 2) fail('through' + l.name + t.k, `the line "${l.name}" runs through "${t.name}", ${at(hit[hit.length >> 1])}. Move ${t.name}, or set data-from and data-to on the line.`);
    });
  });
  const X = [];
  L.forEach((l, i) => L.slice(i + 1).forEach(m => {
    for (let u = 1, found = false; u < l.pts.length && !found; u++) for (let v = 1; v < m.pts.length; v++) {
      const [p, q, r, s] = [l.pts[u - 1], l.pts[u], m.pts[v - 1], m.pts[v]]; if (!window.DGL.cross(p, q, r, s)) continue;
      const g = Math.abs(Math.atan2(q[1] - p[1], q[0] - p[0]) - Math.atan2(s[1] - r[1], s[0] - r[0])) * 180 / Math.PI % 180; X.push({ l, m, p, angle: Math.min(g, 180 - g), fine: ok(l.e, 'cross') || ok(m.e, 'cross') || l.e.dataset.lane != null && m.e.dataset.lane != null }); found = true; break;
    }
    if (ok(l.e, 'stacked') || ok(m.e, 'stacked')) return;
    const share = [l.a, l.b].filter(n => [m.a, m.b].some(z => sl(z) === sl(n))).map(thing).filter(Boolean).map(t => t.ink.box);
    const run = l.pts.filter(p => !share.some(b => p[0] > b.x - 70 && p[0] < b.x + b.w + 70 && p[1] > b.y - 70 && p[1] < b.y + b.h + 70) && m.pts.some(q => Math.hypot(p[0] - q[0], p[1] - q[1]) < 5)), close = l.pts.filter(p => m.pts.some(q => Math.hypot(p[0] - q[0], p[1] - q[1]) < 3.5));
    if (run.length > 9 || close.length > l.pts.length * .7 && close.length > 5) fail('stack' + l.name + m.name + l.words, `the lines "${l.name}" and "${m.name}" lie on top of each other for about ${R(Math.max(run.length, close.length) * 6)} px, ${at((run.length ? run : close)[0])}. A reader sees one line. Give one of them another side (data-from, data-to) or curve.`);
  }));
  const bad = X.filter(x => !x.fine); sum.crossings = X.length;
  if (bad.length) {
    const ids = T.filter(t => !T.some(z => z !== t && DG.holds(z.e, t.e))), nodes = ids.map(t => ({ id: t.k, w: Math.min(t.ink.box.w, CW * .3), h: Math.min(t.ink.box.h, CH * .3) }));
    const best = window.dagre && nodes.length > 1 ? window.DGL.all(nodes, L.map(l => [sl(l.a), sl(l.b)]), CW * .9, CH * .8).sort((a, b) => a.crossings - b.crossings)[0] : null, list = bad.slice(0, 3).map(x => `"${x.l.name}" and "${x.m.name}" ${at(x.p)}`).join('; ');
    if (best && best.crossings < bad.length) fail('cross', `${bad.length} place${bad.length > 1 ? 's' : ''} where lines cross: ${list}. This can be done with ${best.crossings || 'none'}: move a thing, or see "dg.py suggest" (${best.kind}). If the place is given by reality, add data-ok="cross" to the line.`);
    else note('cross', `${bad.length} place${bad.length > 1 ? 's' : ''} where lines cross: ${list}. Probably unavoidable for these facts; a drawing with fewer things may avoid it.`);
    bad.filter(x => x.angle < 30).slice(0, 2).forEach(x => note('angle' + x.l.name, `"${x.l.name}" and "${x.m.name}" cross at a flat angle (${R(x.angle)}°), which slows readers down. Nearer to 90° is easier.`));
  }
  /* words that a reader would give to the neighbouring line */
  all('.dg-say', canvas).forEach(s => {
    if (ok(s, 'overlap')) return;
    const b = rel(s.getBoundingClientRect()), off = l => Math.min(...l.pts.map(p => Math.hypot(Math.max(b.x - p[0], 0, p[0] - b.x - b.w), Math.max(b.y - p[1], 0, p[1] - b.y - b.h))));
    const ab = s.dataset.of.split(' > ').map(sl), mine = L.filter(l => sl(l.a) === ab[0] && sl(l.b) === ab[1]), rest = L.filter(l => !mine.includes(l) && l.pts.length); if (!mine.length || !rest.length) return;
    const own = Math.min(...mine.map(off)), near = rest.map(l => [off(l), l]).sort((x, y) => x[0] - y[0])[0];
    if (near[0] < own * .8) note('whose' + s.textContent, `the label "${s.textContent}" belongs to "${mine[0].name}" but stands nearer to "${near[1].name}" (${R(near[0])} against ${R(own)} px). Would a reader mix them up? Move it with data-say-side or data-say-at.`);
  });
  /* pipes and cables drawn in pieces that do not quite meet */
  const pipes = [], edge = canvas.getBoundingClientRect(); all('path,line,polyline', canvas).forEach(p => {
    if (p.closest('defs,symbol,marker,pattern,clipPath,mask,.ig-link,.ig-chart,[data-icon],[data-thing]') || ok(p, 'ends') || !p.getTotalLength) return;
    const c = css(p), m = p.getScreenCTM(), w = m && parseFloat(c.strokeWidth) * Math.hypot(m.a, m.b), len = p.getTotalLength(); if (!(w >= 8) || c.stroke === 'none' || c.fill !== 'none' && p.tagName !== 'line' || len * Math.hypot(m.a, m.b) < w * 3) return;
    const pt = d => { const v = p.getPointAtLength(d); return [v.x * m.a + v.y * m.c + m.e - edge.left, v.x * m.b + v.y * m.d + m.f - edge.top]; }, A = pt(0), B = pt(len); if (Math.hypot(A[0] - B[0], A[1] - B[1]) > w) pipes.push({ p, w, c: c.stroke, ends: [[A, pt(Math.min(len, 4))], [B, pt(Math.max(0, len - 4))]] });
  });
  for (let i = 0; i < pipes.length; i++) for (let j = i + 1; j < pipes.length; j++) {
    const a = pipes[i], z = pipes[j]; if (Math.max(a.w, z.w) > Math.min(a.w, z.w) * 1.3) continue;
    for (const [P, P1] of a.ends) for (const [Q, Q1] of z.ends) {
      const d = Math.hypot(P[0] - Q[0], P[1] - Q[1]), un = (u, v) => { const k = Math.hypot(v[0] - u[0], v[1] - u[1]) || 1; return [(v[0] - u[0]) / k, (v[1] - u[1]) / k]; }, g = un(P, Q), u = un(P1, P), v = un(Q1, Q);
      if (d < a.w * .75 || d > a.w * 2.5 || u[0] * g[0] + u[1] * g[1] < .5 && v[0] * g[0] + v[1] * g[1] > -.5) continue;       /* they have to point at each other */
      const mid = [(P[0] + Q[0]) / 2, (P[1] + Q[1]) / 2]; if (T.some(k => !k.e.contains(a.p) && !k.e.contains(z.p) && k.ink.on(...mid))) continue;       /* a thing sits between them */
      note('gap' + R(P[0]) + R(P[1]), `two thick lines end ${R(d)} px apart ${at(mid)}, as if a pipe were broken there. Let them meet, or draw them as one path. On purpose? data-ok="ends".`);
    }
  }
  const tight = new Map();
  all('.dg-say', canvas).forEach(s => { if (ok(s, 'overlap')) return; const b = rel(s.getBoundingClientRect()), ab = s.dataset.of.split(' > ').map(thing); T.forEach(t => { if (ab.some(z => z && z !== t && DG.holds(t.e, z.e))) return; let n = 0; for (let i = 0; i < 40; i++) for (let j = 0; j < 5; j++) if (t.ink.on(b.x + b.w * (i + .5) / 40, b.y + b.h * (.2 + j * .15))) n++; if (n > 5 && !ab.some(z => z && DG.holds(t.e, z.e) && z !== t)) { if (ab.includes(t)) tight.set(s, { t, ab, b }); else fail('sayon' + s.textContent + t.k, `the label "${s.textContent}" lies on "${t.name}", ${at([b.x, b.y])}. Leave more room between the things, or shorten the label.`); } }); });
  const free = !canvas.querySelector('[data-arrange]') && T.filter(t => !t.e.closest('svg')).length > T.length / 2, cramped = [...tight];
  if (cramped.length > 1 && free) fail('tight', `${cramped.length} lines have no room for their words: ${cramped.slice(0, 5).map(([s]) => `"${s.textContent}"`).join(', ')}. The things were placed by hand, too close together. Best cure: take left and top off the things, put them all inside <div data-arrange="right" style="position:absolute;left:80px;top:220px;width:${CW - 160}px;height:${CH - 300}px"> (or "down", "lanes", "hub", "ring") and keep their look. It leaves room for the words. By hand: keep about ${R(Math.max(...cramped.map(([, v]) => v.b.w)) + 90)} px between two things in a row.`);
  else cramped.forEach(([s, v]) => { const [A, B] = v.ab.map(z => z && z.ink.box), gap = A && B ? R(Math.max(A.x - B.x - B.w, B.x - A.x - A.w, A.y - B.y - B.h, B.y - A.y - A.h)) : 0; fail('sayon' + s.textContent + v.t.k, `the label "${s.textContent}" lies on "${v.t.name}", ${at([v.b.x, v.b.y])}.${gap > 0 ? ` Between the two things are ${gap} px; the words are ${R(v.b.w)} px wide.` : ''} Move the things apart, or shorten the label.`); });
  lines.forEach(l => {                     // words half on, half off something
    const e = l.e, b = l.b, tall = l.rot ? b.h : Math.min(b.h, (l.size || b.h) * 1.1), box = (i, j) => [b.x + b.w * (i + .5) / 40, b.y + (b.h - tall) / 2 + tall * (.25 + j * .17)]; if (!e || !e.closest || e.closest('.dg-say') || ok(e, 'overlap')) return;
    T.forEach(t => { if (t.e.contains(e) || e.contains(t.e) || ok(t.e, 'overlap')) return; let n = 0; for (let i = 0; i < 40; i++) for (let j = 0; j < 4; j++) if (t.ink.on(...box(i, j))) n++; if (n > 4 && n < 140) fail('half' + l.text + t.k, `"${t.name}" covers part of the words "${l.text.trim().slice(0, 40)}", ${at([b.x, b.y])}. Move one of them.`); });
    const s = e.closest('svg');
    if (!s) {                              // HTML words that run over the edge of their own box
      if (l.rot) return; let k = e, c; while (k && k !== canvas && (c = css(k), !(c.borderTopWidth !== '0px' && c.borderTopStyle !== 'none' || c.backgroundColor !== 'rgba(0, 0, 0, 0)'))) k = k.parentElement;
      if (!k || k === canvas || k === e && c.display === 'inline') return; const u = rel(k.getBoundingClientRect()), cut = b.h * .15, out = Math.max(u.x - b.x, b.x + b.w - u.x - u.w, u.y - b.y - cut, b.y + b.h - cut - u.y - u.h);
      if (out > 3) fail('spill' + l.text, `the words "${e.textContent.trim().slice(0, 40)}" stick out of their box by about ${R(out)} px, ${at([b.x, b.y])}. Make the box larger, or the words shorter or smaller.`); else if (out > -6 && u.w < CW * .6) note('snug' + l.text, `the words "${e.textContent.trim().slice(0, 40)}" almost touch the edge of their box, ${at([b.x, b.y])}. Give them more room.`); return;
    }
    if (e.closest('defs')) return;
    const r0 = canvas.getBoundingClientRect(), y = b.y + b.h / 2 + r0.top, hold = (q, x) => { const m = q.getScreenCTM(); if (!m) return false; const p = new DOMPoint(x + r0.left, y).matrixTransform(m.inverse()); try { return q.isPointInFill(p); } catch (z) { return false; } };
    const under = all('rect,path,circle,ellipse,polygon', s).filter(q => !q.closest('defs,[data-a]') && q.compareDocumentPosition(e) & 4 && css(q).fill !== 'none' && hold(q, b.x + b.w / 2)).pop(); if (!under) return;
    const over = [b.x + 2, b.x + b.w - 2].map(x => hold(under, x)); if (over[0] && over[1]) return; const u = rel(under.getBoundingClientRect()); if (u.w > CW * .45 || u.h < b.h * .9) return;
    let out = 0; for (let i = 0; i < 40; i++) if (!hold(under, b.x + b.w * (i + .5) / 40)) out++; if (out) fail('stick' + l.text, `the words "${l.text.trim().slice(0, 40)}" stick out of the shape behind them by about ${R(Math.max(4, b.w * out / 40))} px, ${at([b.x, b.y])}. Widen the shape, or make the words shorter or smaller.`);
  });
  const kinds = new Map(); L.forEach(l => { const c = css(l.p).stroke, k = l.e.dataset.sig + (l.words ? 'words' + l.words : ''); if (!kinds.has(c)) kinds.set(c, []); kinds.get(c).push({ l, k }); });
  if (kinds.size > 1) { const g = [...kinds.values()], plain = g.filter(v => v.some(x => !x.l.words)); if (plain.length > 1 && new Set(plain.map(v => v[0].l.e.dataset.sig)).size < plain.length) note('colour', `lines come in ${kinds.size} colours, and some differ by colour only. Some readers cannot see that. Add a dash (data-dash), a thickness or a word.`); }

  /* ---------- steps ---------- */
  if (DG.max > 1) {
    const watch = [...new Set([...T.map(t => t.e), ...lines.map(l => l.e), ...all('[data-step]', canvas)])].filter(e => !e.closest('[data-caption]')), look = () => watch.map(e => { const r = rel(e.getBoundingClientRect()); return [r.x, r.y, r.w, r.h]; });
    const seen = () => [...canvas.querySelectorAll('*')].map(e => { const c = getComputedStyle(e); return e.closest('[data-caption]') ? '' : c.visibility[0] + (e.classList.contains('dg-dim') ? 'd' : '') + c.fill + c.color + c.backgroundColor; }).join('|');
    let base, prev; for (let k = 1; k <= DG.max; k++) {
      DG.go(k); const now = look(), v = seen(); if (!base) base = now;
      watch.forEach((e, i) => { const d = Math.max(...now[i].map((x, j) => Math.abs(x - base[i][j]))); if (d > 1.5 && now[i][2] && base[i][2] && !ok(e, 'move')) fail('jump' + (e.dataset.is || e.textContent).slice(0, 30), `"${(e.dataset.is || e.textContent.trim()).slice(0, 40)}" jumps ${R(d)} px at step ${k}. Keep its place: hide things with data-step, not with display:none. If the movement is the point, add data-ok="move".`); });
      if (prev === v) fail('same' + k, `step ${k} shows nothing new. Let something appear (data-step="${k}") or light up (data-focus="${k}"), or join its sentence to the step before.`); prev = v;
      if (F && F.steps.length && k > F.steps.length) fail('mute' + k, `step ${k} has no sentence in the facts list. Add: step ${k}: names "What is said here."`);
      if (F && F.steps[k - 1] && !F.steps[k - 1].text) note('nosay' + k, `step ${k} has no sentence in the facts list.`);
    }
    const caps = all('[data-caption]', canvas), rects = e => { const r = D.createRange(); r.selectNodeContents(e); return [...r.getClientRects()].map(rel).filter(b => b.w > 2); }, meet = (a, b, m = 2) => Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x) > m && Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y) > m;
    if (caps.length) for (let k = 1; k <= DG.max; k++) {      // the sentence of each step, in the picture of that step
      DG.go(k); const shown = e => !e.closest('.dg-off') && css(e).visibility !== 'hidden';
      caps.forEach(c => { if (ok(c, 'overlap')) return; const rs = rects(c), say = `the sentence of step ${k} ("${c.textContent.trim().slice(0, 34)}…")`, inside = b => ({ x: b.x, y: b.y + b.h * .12, w: b.w, h: b.h * .76 });
        const l = L.find(l => shown(l.e) && rs.some(b => l.pts.some(p => p[0] > b.x && p[0] < b.x + b.w && p[1] > b.y + b.h * .1 && p[1] < b.y + b.h * .9))); if (l) fail('capline' + l.name, `the line "${l.name}" runs through ${say}. Move the caption or the line.`);
        const w = [...lines.map(x => x.e), ...all('.dg-say', canvas)].find(e => e && !c.contains(e) && !e.contains(c) && shown(e) && rects(e).some(z => rs.some(b => meet(inside(z), inside(b))))); if (w) fail('capword' + w.textContent, `${say} lies on "${w.textContent.trim().slice(0, 40)}". Give the caption its own room: the longest sentence has to fit.`);
        const t = T.find(t => shown(t.e) && !t.e.contains(c) && rs.some(b => { for (let i = 0; i < 40; i++) for (let j = 1; j < 4; j++) if (t.ink.on(b.x + b.w * (i + .5) / 40, b.y + b.h * j / 4)) return true; })); if (t) fail('capthing' + t.k, `${say} lies on "${t.name}". Move the caption or make it narrower.`);
        if (rs.some(b => b.x < 8 || b.y < 8 || b.x + b.w > CW - 8 || b.y + b.h > CH - 8)) fail('capedge', `${say} runs out of the canvas. Give the caption room for two lines.`); });
    }
    DG.go('all'); sum.steps = DG.max;
  }
  return sum;
};
