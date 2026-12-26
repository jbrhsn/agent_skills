/* slide-studio audit. Runs only during the check, never in the finished page.
   window.igAudit() measures what is visible now; check.js calls it for every step and control.
   ERRORS are faults a reader would see. NOTES are questions for the designer; ignoring one is fine.
   Opt out on an element (or a parent): data-ok="overlap contrast clip small cover". */
(() => {
'use strict';
const D = document, all = (q, r = D) => [...r.querySelectorAll(q)], R = Math.round;
const errors = [], notes = [];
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
  errors.length = notes.length = 0;
  const canvas = D.getElementById('canvas');
  if (!canvas) { errors.push({ msg: 'no <main id="canvas"> in the page' }); return done({}); }
  const CW = canvas.offsetWidth, CH = canvas.offsetHeight, short = Math.min(CW, CH), area = CW * CH;
  const every = (q, r = D) => [...r.querySelectorAll(q)], all = (q, r = D) => r === canvas ? every(q, r).filter(e => getComputedStyle(e).visibility === 'visible') : every(q, r);   // only what is on screen now
  const guard = D.createElement('style'); guard.textContent = '*{pointer-events:auto!important}'; D.head.append(guard);
  scrollTo(0, 0);
  const origin = canvas.getBoundingClientRect(), OX = origin.left + scrollX, OY = origin.top + scrollY;
  const rel = r => ({ x: r.left + scrollX - OX, y: r.top + scrollY - OY, w: r.width, h: r.height });
  const cs = new Map(), css = e => { let c = cs.get(e); if (!c) cs.set(e, c = getComputedStyle(e)); return c; };
  const isSvg = e => e.namespaceURI === 'http://www.w3.org/2000/svg';
  const ok = (e, what) => { for (; e && e !== D; e = e.parentElement) if ((e.dataset?.ok || '').includes(what) || what === 'clip' && e.classList?.contains('world') && !/^(none|)$/.test(e.style.transform)) return true; return false; };
  const opac = e => { let o = 1; for (; e && e !== D.body; e = e.parentElement) o *= e.hasAttribute('data-dim') ? 1 : +css(e).opacity; return o; };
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
    if (!n.data.trim() || !e || /^(script|style|title|desc|defs)$/i.test(e.tagName) || e.closest('defs,symbol,clipPath,mask,.filled')) continue;   // .filled: a piece now lies on this place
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
    const pct = l.size / short * 100;
    if (pct < 2 && !ok(e, 'small')) push(errors, 'small' + sel(e), `${name} (${sel(e)}) is ${l.size.toFixed(1)} px, unreadable in a video on a phone. Use at least ${Math.ceil(short * .026)} px; ${R(short * .033)} px or more reads well.`);
    else if (pct < 2.55) push(notes, 'small' + sel(e), `${name} (${sel(e)}) is only ${l.size.toFixed(1)} px. Fine for a source line; for a phone, ${R(short * .033)} px or more.`);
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
    if (/^(img|image|video|canvas)$/i.test(e.tagName)) return { photo: 1 };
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
  /* ---------- a drawing that runs through a headline ---------- */
  const stands = (s, x, y) => {                // does the shape stand out from what lies under it?
    const st = stack(x, y), k = st.indexOf(s); if (k < 0) return false; const own = paint(s, [x + OX - scrollX, y + OY - scrollY]); if (!own?.c) return false;
    for (const u of st.slice(k + 1)) { const p = paint(u, [x + OX - scrollX, y + OY - scrollY]); if (p?.c && p.c[3] > .9 && !p.line) return ratio(over(own.c, p.c), p.c) > 1.5; if (p && !p.line) return true; }
    return ratio(over(own.c, page), page) > 1.5;
  };
  const big = lines.filter(l => l.size > short * .045 && !l.rot && !l.up && !isSvg(l.e) && /\p{L}{2}/u.test(l.text) && !ok(l.e, 'overlap'));
  if (big.length) for (const s of all('path,circle,ellipse,rect,line,polyline,polygon', canvas).slice(0, 2500)) {
    if (s.closest('defs,clipPath,mask,symbol,pattern,marker,.ig-chart') || ok(s, 'overlap')) continue;
    const box = rel(s.getBoundingClientRect()), hit = big.filter(l => { const c = cut(box, l.b); return c && c.w > 5 && c.h > 5; }); if (!hit.length) continue;
    const c = css(s), fill = c.fill !== 'none' && s.tagName !== 'line', col = fill ? c.fill : c.stroke; if (c.visibility !== 'visible' || col === 'none') continue;
    if (opac(s) * (fill ? c.fillOpacity : c.strokeOpacity) * (col.includes('url(') ? 0 : rgba(col)[3]) < .3) continue;      // a soft gradient is ground, not a thing
    const m = s.getScreenCTM(); let len = 0; try { len = s.getTotalLength(); } catch { continue; } if (!m || !len) continue;
    const n = Math.min(500, Math.ceil(len * Math.hypot(m.a, m.b) / 5)), seen = new Map();
    for (let i = 0; i <= n; i++) { const p = s.getPointAtLength(len * i / n), x = p.x * m.a + p.y * m.c + m.e + scrollX - OX, y = p.x * m.b + p.y * m.d + m.f + scrollY - OY; for (const l of hit) { const d = l.size * .1; if (x > l.b.x + d && x < l.b.x + l.b.w - d && y > l.b.y + d && y < l.b.y + l.b.h - d && stands(s, x, y)) seen.set(l, (seen.get(l) || 0) + 1); } }
    seen.forEach((k, l) => { if (k > 2) push(notes, 'through' + q(l.text), `a drawn shape (${sel(s)}) runs through the headline ${q(l.text)}, ${at(l.b)}. Look there: move the shape or the words, unless it is only calm background. Fine as it is: data-ok="overlap" on the headline.`); });
  }

  const grounds = new Map();             // background under the previous line of the same text
  for (const l of lines) {
    const { e, b } = l, c = css(e), fillS = isSvg(e) ? c.fill : c.webkitTextFillColor || c.color;
    if (l.cut || b.x + b.w < 0 || b.y > CH) continue;
    const ink = fillS.includes('url(') || /text/.test(c.backgroundClip + (c.webkitBackgroundClip || '')) ? null : rgba(fillS).slice(); if (ink) ink[3] *= opac(e) * (isSvg(e) ? +c.fillOpacity : 1);
    let worst = 99, bg = null, covered = 0, photo = 0, n = 0; const N = Math.max(7, Math.min(36, R(b.w / (l.size * .75)))), who = new Set(), seenBg = [];
    for (let i = 0; i < N + 4; i++) {        // points along the middle, about one per letter or two, then the four corners
      const mid = i < N, x = b.x + b.w * (mid ? (i + .5) / N : (i - N) % 2 ? .93 : .07), y = b.y + b.h * (mid ? .5 : i - N < 2 ? .06 : .94); if (x < 0 || x > CW || y < 0 || y > CH) continue;
      const st = stack(x, y), xy = [x + OX - scrollX, y + OY - scrollY], ix0 = st.findIndex(s => s === e || e.contains(s) || (s.contains(e) && s !== canvas && !isSvg(s))), ix = ix0 > 0 && st[ix0] !== canvas && st[ix0].contains(canvas) ? 0 : ix0;   /* the letter sticks out of its own box: what lies on top there is its ground, never the page behind the canvas */ if (ix < 0) continue; n++;
      if (mid) for (const s of st.slice(0, ix)) { if (s.closest('.ig-link') || isSvg(e) && s.closest('text')) continue; const p = paint(s); if (p && !p.line && (p.photo || p.many || p.c[3] > .6)) { covered++; who.add(/^(in |$)/.test(sel(s)) ? `a <${s.tagName.toLowerCase()}> ${sel(s)}`.trim() : sel(s)); break; } }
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
      const v = Math.min(...cols.map(k => ratio(over(ink, k), k))); if (cols.length > 1 && Math.max(...cols.map(k => ratio(over(ink, k), k))) >= 3 && v < 4.5) { push(notes, 'grad' + sel(e), `${q(l.text)} (${sel(e)}) lies on a gradient; part of that gradient is too close to the text colour. Look at it. Thin ruled lines behind large text are fine.`); continue; }
      if (v < worst) { worst = v; bg = cols.reduce((p, k) => ratio(over(ink, k), k) < ratio(over(ink, p), p) ? k : p); }
    }
    for (const f of [.3, .75]) {             // a box over only the upper or lower half of the letters
      if (covered >= 2 || l.rot) break; let half = 0;
      for (let i = 0; i < N; i++) { const x = b.x + b.w * (i + .5) / N, y = b.y + b.h * f; if (x < 0 || x > CW || y < 0 || y > CH) continue; const st = stack(x, y), ix = st.findIndex(s => s === e || e.contains(s) || (s.contains(e) && s !== canvas && !isSvg(s))); for (const s of st.slice(0, ix < 0 ? st.length : ix)) { if (s === canvas || s.contains(e) || s.closest('.ig-link') || isSvg(e) && s.closest('text')) continue; const p = paint(s); if (p && !p.line && (p.photo || p.many || p.c[3] > .6)) { half++; who.add(/^(in |$)/.test(sel(s)) ? `a <${s.tagName.toLowerCase()}> ${sel(s)}`.trim() : sel(s)); break; } } }
      if (half >= 2 && half > N * .2) covered = half;
    }
    for (const side of [0, 1]) {             // only the first or the last letter is hidden
      if (covered >= 2 || l.rot) break; let end = 0;
      for (const d of [.06, .16, .26, .36, .46]) { const x = side ? b.x + b.w - l.size * d : b.x + l.size * d, y = b.y + b.h * .5; if (l.size * d > b.w || x < 0 || x > CW || y < 0 || y > CH) continue; const st = stack(x, y), ix0 = st.findIndex(s => s === e || e.contains(s) || (s.contains(e) && s !== canvas && !isSvg(s))), ix = ix0 > 0 && st[ix0] !== canvas && st[ix0].contains(canvas) ? 0 : ix0;   /* the letter sticks out of its own box: what lies on top there is its ground, never the page behind the canvas */ if (ix < 0) continue; for (const s of st.slice(0, ix)) { if (s === canvas || s.contains(e) || s.closest('.ig-link') || isSvg(e) && s.closest('text')) continue; const p = paint(s); if (p && !p.line && (p.photo || p.many || p.c[3] > .6)) { end++; who.add(/^(in |$)/.test(sel(s)) ? `a <${s.tagName.toLowerCase()}> ${sel(s)}`.trim() : sel(s)); break; } } }
      if (end >= 3) covered = end;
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
  for (const [f, l] of fams) if (!have.has(f.toLowerCase())) push(notes, 'font' + f, `the font "${f}" (first used in ${q(l.text)}) is not inside the file, so the HTML can look different on another computer. "st.py fonts" lists fonts that are.`);
  if (fams.size > 3) push(notes, 'fams', `${fams.size} font families are used. Two usually look more deliberate.`);
  all('img', canvas).forEach(i => { if (!i.naturalWidth) push(errors, 'img' + sel(i), `a picture did not load (${sel(i)}).`); });
  const boxes = all('svg.ig-chart', canvas).map(s => { const r = s.getBoundingClientRect(); return { s, b: rel(r) }; });
  boxes.forEach(({ s, b }) => {
    const d = Math.max(-b.x, -b.y, b.x + b.w - CW, b.y + b.h - CH); if (d > 2) push(errors, 'ch' + sel(s), `a chart (${sel(s.parentElement)}) runs ${R(d)} px outside the canvas.`);
    const faint = all('.ig-bar,.ig-bubble', s).filter(p => { const r = p.getBoundingClientRect(), v = rel(r); if (r.width < 6 || r.height < 6) return false; const c = paint(p); if (!c || !c.c || c.line) return false; const st = stack(v.x + v.w / 2, v.y + v.h / 2), a = st.indexOf(p); if (a < 0) return false; let bg = page; for (const z of st.slice(a + 1).reverse()) { const k = paint(z); if (k && k.c && !k.line) bg = over(k.c, bg); } return ratio(over(c.c, bg), bg) < 1.35; }).length;
    if (faint && !ok(s.parentElement, 'contrast')) push(errors, 'faint' + sel(s), `${faint} bar(s) of the chart ${sel(s.parentElement)} can hardly be seen on their background. Set --mute (bars without a star) or --c1 on this scene to a colour that stands out.`);
    const h = s.parentElement.dataset; if (h.hidden) push(notes, 'hid' + sel(s), `no room for these values inside the bar (${sel(s.parentElement)}): ${h.hidden}. Write them in the text, or make the bar bigger.`);
    if (h.cut) push(notes, 'cut' + sel(s), `the axis of ${sel(s.parentElement)} starts at ${h.cut}, not zero. Fine for a line; say so near the chart.`);
    lines.forEach(l => { if (s.contains(l.e) || ok(l.e, 'overlap') || s.contains(l.e.closest('svg'))) return; const c = cut(l.b, b); if (c && c.w * c.h > .15 * l.b.w * l.b.h && c.h > 4) push(notes, 'tc' + q(l.text), `${q(l.text)} lies inside the area of the chart ${sel(s.parentElement)}, ${at(l.b)}. On purpose?`); });
  });
  all('.ig-link-line', canvas).forEach(p => { const len = p.getTotalLength(), t = p.getScreenCTM(), hit = new Set(); for (let i = 0; i <= len; i += 7) { const v = p.getPointAtLength(i), x = v.x * t.a + t.e + scrollX - OX, y = v.y * t.d + t.f + scrollY - OY; lines.forEach(l => { if (!l.rot && x > l.b.x - 2 && x < l.b.x + l.b.w + 2 && y > l.b.y - 2 && y < l.b.y + l.b.h + 2) hit.add(l); }); } hit.forEach(l => push(errors, 'arrow' + q(l.text), `an arrow crosses ${q(l.text)}, ${at(l.b)}. Change data-from, data-to or data-curve, or move the text.`)); });

  /* ---------- composition questions ---------- */
  const G = 24, cell = CW / G, rows = Math.max(4, R(CH / cell)), occ = Array.from({ length: rows }, () => Array(G).fill(0));
  const fill = (b, v = 1) => { for (let y = Math.max(0, Math.floor(b.y / cell)); y < Math.min(rows, Math.ceil((b.y + b.h) / cell)); y++) for (let x = Math.max(0, Math.floor(b.x / cell)); x < Math.min(G, Math.ceil((b.x + b.w) / cell)); x++) if (!occ[y][x] || v !== 1) occ[y][x] = v; };
  all('*', canvas).forEach(e => { if (/^(g|defs|stop|text|tspan|title|script|style)$/i.test(e.tagName) || e.closest('defs')) return; const p = paint(e); const border = !isSvg(e) && parseFloat(css(e).borderTopWidth) > 0; if (!p && !border) return; const b = rel(e.getBoundingClientRect()); if (b.w * b.h > area * .3 || (!isSvg(e) && !/img/i.test(e.tagName) && e.children.length > 1)) return; fill(b); });
  const letters = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ', legend = [], seen = new Map();
  boxes.forEach(({ s, b }, i) => { fill(b, String(i + 1)); legend.push(`${i + 1} = chart ${sel(s.parentElement)}`); });
  lines.forEach(l => { const p = isSvg(l.e) ? l.e : block(l.e); if (l.e.closest('.ig-chart')) return; if (!seen.has(p)) { seen.set(p, letters[seen.size] || '+'); if (seen.size <= letters.length) legend.push(`${seen.get(p)} = ${q(p.textContent)}`); } fill(l.b, seen.get(p)); });
  let best = { a: 0 }; const hgt = Array(G).fill(0);
  for (let y = 0; y < rows; y++) { for (let x = 0; x < G; x++) hgt[x] = occ[y][x] ? 0 : hgt[x] + 1; for (let x = 0; x < G; x++) { let m = 1e9; for (let w = x; w < G; w++) { m = Math.min(m, hgt[w]); if (!m) break; const a = m * (w - x + 1); if (a > best.a) best = { a, x, y: y - m + 1, w: w - x + 1, h: m }; } } }
  const share = best.a / (rows * G); if (share > .5) push(notes, 'empty', `the largest empty area is ${R(share * 100)}% of the canvas (${R(best.w * cell)}×${R(best.h * cell)} px at x ${R(best.x * cell)}, y ${R(best.y * cell)}). Good when it isolates the main thing, weak when it is just left over.`);
  const lefts = new Map(); lines.forEach(l => { if (isSvg(l.e) || l.rot || l.up) return; const p = block(l.e), a = css(p).textAlign; if (a === 'center' || a === 'right' || a === 'end') return; const r = rel(p.getBoundingClientRect()), x = r.x + parseFloat(css(p).paddingLeft); if (!lefts.has(p)) lefts.set(p, { x, l }); });
  const L = [...lefts.values()].sort((a, b) => a.x - b.x); let near = 0;
  for (let i = 1; i < L.length && near < 3; i++) { const d = L[i].x - L[i - 1].x; if (d > 1.5 && d < 8 && d > .04 * Math.max(L[i].l.size, L[i - 1].l.size)) { near++; push(notes, 'al' + i, `${q(L[i - 1].l.text)} and ${q(L[i].l.text)} start ${d.toFixed(1)} px apart (x ${R(L[i - 1].x)} and ${R(L[i].x)}). Line them up, or make the difference obvious.`); } }
  const words = lines.filter((l, i, a) => a.findIndex(z => z.n === l.n) === i).reduce((a, l) => a + l.text.trim().split(/\s+/).length, 0);
  guard.remove(); scrollTo(0, 0);
  return done({ boxes: lines.map(l => ({ ...l.b, t: l.text, s: l.size, ok: ok(l.e, 'keep') })), grid: occ.map(r => r.map(v => v ? 1 : 0)), width: CW, height: CH, words, map: occ.map(r => r.map(v => v === 0 ? '·' : v === 1 ? '#' : v).join('')).join('\n'), legend });
};
function done(x) { return { errors: errors.slice(), notes: notes.slice(), ...x }; }
})();
