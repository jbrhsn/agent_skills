/* cheat-sheet-studio audit. Runs only during the check, never in the finished page.
   Measures the real layout and writes window.igReport = {errors, notes, map}.
   ERRORS are faults a reader would see. NOTES are questions for the designer; ignoring one is fine.
   Opt out on an element (or a parent): data-ok="overlap contrast clip small cover". */
(() => {
'use strict';
const D = document, all = (q, r = D) => [...r.querySelectorAll(q)], R = Math.round;
const errors = [], notes = [];
let P = '';
const push = (list, key, msg) => { key = P + key; msg = P + msg; if (!list.some(x => x.key === key)) list.push({ key, msg }); };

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

const SPEC = window.csSpec || { low: 24, main: 28, w: 1080, h: 1350 };
window.igAudit = () => {
  const pages = all('#sheet .page'), reps = [];
  if (!pages.length) { errors.push({ msg: 'no <section class="page"> inside <main id="sheet">' }); return done({}); }
  pages.forEach((p, i) => {
    P = pages.length > 1 ? `Page ${i + 1}: ` : '';
    if (Math.abs(p.offsetWidth - SPEC.w) > 1 || Math.abs(p.offsetHeight - SPEC.h) > 1) push(errors, 'size', `the page is ${p.offsetWidth}×${p.offsetHeight} px but must be ${SPEC.w}×${SPEC.h}. All pages need the same size. Remove width and height from .page in the CSS.`);
    reps.push(audit(p));
  });
  P = '';
  return done({ pages: reps });
};
function audit(canvas) {
  const CW = canvas.offsetWidth, CH = canvas.offsetHeight, LOW = SPEC.low, MAIN = SPEC.main, short = Math.min(CW, CH), area = CW * CH;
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
    if (out && !ok(e, 'clip')) { push(errors, 'out' + key, `${name} (${sel(e)}) runs ${R(out[1])} px past the ${out[0]} edge of the page. Shorten it, make it smaller, or move what comes before it.`); continue; }
    if (!l.rot && !ok(e, 'clip')) for (let p = e; p && p !== canvas; p = p.parentElement) {
      const c = css(p); if (isSvg(p) ? !(p.tagName === 'svg' && /hidden|clip/.test(c.overflow)) : !/hidden|clip|auto|scroll/.test(c.overflow)) continue;
      const r = rel(p.getBoundingClientRect()), d = Math.max(r.x - b.x, r.y - b.y, b.x + b.w - r.x - r.w, b.y + b.h - r.y - r.h);
      if (d > 2) { l.cut = 1; push(errors, 'clip' + key, `${name} is cut off by ${R(d)} px inside its box (${sel(p)}, ${R(r.w)}×${R(r.h)} px). Give the box more room or use less text.`); break; }
    }
    if (l.size < LOW - .3 && !ok(e, 'small')) push(errors, 'small' + sel(e), `${name} (${sel(e)}) is ${l.size.toFixed(1)} px. The smallest allowed is ${LOW} px, main text ${MAIN} px. Cut words or add a page; do not shrink.`);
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
    const edge = Math.min(b.x, CW - b.x - b.w, b.y, CH - b.y - b.h);
    if (edge < short * .009 && edge > -2 && !ok(e, 'clip')) push(errors, 'edge' + sel(e), `${name} (${sel(e)}) touches the page edge. Leave at least ${R(short * .03)} px.`);
    else if (edge < short * .025 && edge > -1 && !ok(e, 'clip')) push(notes, 'edge' + sel(e), `${name} (${sel(e)}) sits ${R(edge)} px from the page edge. On purpose?`);
  }

  /* ---------- text on text ---------- */
  const byTop = [...lines].sort((a, b) => a.b.y - b.b.y);
  for (let i = 0; i < byTop.length; i++) for (let j = i + 1; j < byTop.length && byTop[j].b.y < byTop[i].b.y + byTop[i].b.h + byTop[i].size * .3; j++) {
    const a = byTop[i], z = byTop[j]; if (a.n === z.n || a.rot || z.rot || ok(a.e, 'overlap') || ok(z.e, 'overlap')) continue;
    const c = cut(a.b, z.b), gap = z.b.y - a.b.y - a.b.h, side = Math.min(a.b.x + a.b.w, z.b.x + z.b.w) - Math.max(a.b.x, z.b.x);
    { const L = a.b.x < z.b.x ? a : z, K = L === a ? z : a, dx = K.b.x - L.b.x - L.b.w, dy = Math.min(a.b.y + a.b.h, z.b.y + z.b.h) - Math.max(a.b.y, z.b.y);   // side by side
      if (dx > -1.5 && dx < Math.min(a.size, z.size) * .2 && dy > Math.min(a.b.h, z.b.h) * .5 && block(a.e) !== block(z.e) && !a.e.closest('svg') && !z.e.closest('svg')) push(errors, 'side' + sel(a.e) + sel(z.e), `${q(L.text)} and ${q(K.text)} run into each other (${R(Math.max(0, dx))} px between them, ${at(K.b)}). Widen the column or the gap.`); }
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
  const grounds = new Map();             // background under the previous line of the same text
  for (const l of lines) {
    const { e, b } = l, c = css(e), fillS = isSvg(e) ? c.fill : c.webkitTextFillColor || c.color;
    if (l.cut || b.x + b.w < 0 || b.y > CH) continue;
    const ink = fillS.includes('url(') || /text/.test(c.backgroundClip + (c.webkitBackgroundClip || '')) ? null : rgba(fillS).slice(); if (ink) ink[3] *= opac(e) * (isSvg(e) ? +c.fillOpacity : 1);
    let worst = 99, bg = null, covered = 0, photo = 0, n = 0; const N = Math.max(7, Math.min(36, R(b.w / (l.size * .75)))), who = new Set(), seenBg = [];
    for (let i = 0; i < N + 4; i++) {        // points along the middle, about one per letter or two, then the four corners
      const mid = i < N, x = b.x + b.w * (mid ? (i + .5) / N : (i - N) % 2 ? .93 : .07), y = b.y + b.h * (mid ? .5 : i - N < 2 ? .06 : .94); if (x < 0 || x > CW || y < 0 || y > CH) continue;
      const st = stack(x, y), xy = [x + OX - scrollX, y + OY - scrollY], ix0 = st.findIndex(s => s === e || e.contains(s) || (isSvg(e) ? s.contains(e) && !!s.closest('text') : s.contains(e) && s !== canvas && !isSvg(s))), ix = ix0 > 0 && st[ix0] !== canvas && st[ix0].contains(canvas) ? 0 : ix0;   /* the letter sticks out of its own box: what lies on top there is its ground, never the page behind the canvas */ if (ix < 0) continue; n++;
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

  all('[data-chart]', canvas).forEach(h => {       // a chart taller or wider than the space it was given
    const g = h.querySelector('.ig-chart'); if (!g || ok(h, 'clip')) return; const r = h.getBoundingClientRect(), v = g.getBoundingClientRect(), d = Math.max(v.bottom - r.bottom, v.right - r.right);
    if (d > 6) push(errors, 'chart' + sel(h) + R(r.top), `the ${h.dataset.chart} chart, ${at(rel(r))}, is ${R(d)} px larger than its box and runs over what follows. Remove the fixed height or give it ${R(v.height)} px.`);
  });

  /* ---------- lines through words, runaway arrowheads ---------- */
  const strokes = all('line,path,polyline,polygon,circle,ellipse', canvas).filter(p => isSvg(p) && !p.closest('defs,symbol,clipPath,mask,pattern,marker,.ig-chart,.ig-link') && css(p).stroke !== 'none' && !css(p).stroke.includes('url('));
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
    const r = rel(p.getBoundingClientRect()), d = Math.max(-r.x, -r.y, r.x + r.w - CW, r.y + r.h - CH); if (d > 1 && d < Math.min(r.w, r.h) * .12 && r.w > short * .04) push(notes, 'round' + sel(p) + R(r.x), `a round shape (${sel(p)}, ${at(r)}) loses only ${R(d)} px at the page edge, which looks like a mistake. Move it inside, or let much more of it run off.`);
  });
  all('line,path,polyline,polygon', canvas).forEach(p => ['markerStart', 'markerMid', 'markerEnd'].forEach(s => {
    const m = D.querySelector(css(p)[s].match(/url\("?[^"#)]*(#[^")]+)/)?.[1] || 'x-x'); if (!m || ok(p, 'cover')) return;
    const w = (m.markerWidth.baseVal.value) * (m.getAttribute('markerUnits') === 'userSpaceOnUse' ? 1 : parseFloat(css(p).strokeWidth)) * Math.hypot(p.getScreenCTM().a, p.getScreenCTM().b);
    if (w > short * .1) push(errors, 'mk' + m.id, `the arrowhead #${m.id} is about ${R(w)} px wide, because an SVG marker grows with the line's thickness. Set markerUnits="userSpaceOnUse" on it and give its size in px, or use data-link.`);
  }));

  /* ---------- fonts, pictures, charts, arrows ---------- */
  const have = new Set([...D.fonts].map(f => f.family.replace(/["']/g, '').toLowerCase())), fams = new Map();
  lines.forEach(l => { const f = css(l.e).fontFamily.split(',')[0].replace(/["']/g, '').trim(); if (!fams.has(f)) fams.set(f, l); });
  for (const [f, l] of fams) if (!have.has(f.toLowerCase())) push(notes, 'font' + f, `the font "${f}" (first used in ${q(l.text)}) is not inside the file, so the HTML can look different on another computer. "cs.py fonts" lists fonts that are.`);
  if (fams.size > 3) push(notes, 'fams', `${fams.size} font families are used. Two usually look more deliberate.`);
  all('img', canvas).forEach(i => { if (!i.naturalWidth) push(errors, 'img' + sel(i), `a picture did not load (${sel(i)}).`); });
  const boxes = all('svg.ig-chart', canvas).map(s => { const r = s.getBoundingClientRect(); return { s, b: rel(r) }; });
  boxes.forEach(({ s, b }) => {
    const d = Math.max(-b.x, -b.y, b.x + b.w - CW, b.y + b.h - CH); if (d > 2) push(errors, 'ch' + sel(s), `a chart (${sel(s.parentElement)}) runs ${R(d)} px outside the page.`);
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
  const share = best.a / (rows * G); if (share > .97) push(errors, 'empty', 'this page is empty. Fill it, or delete its <section class="page">.'); else if (share > .45 && !ok(canvas, 'empty')) push(errors, 'empty', `${R(share * 100)}% of this page is one empty area. Give the blocks more room and size, or cut the least needed facts and drop this page.`); else if (share > .2) push(notes, 'empty', `the largest empty area is ${R(share * 100)}% of the page (${R(best.w * cell)}×${R(best.h * cell)} px at x ${R(best.x * cell)}, y ${R(best.y * cell)}). Good when it isolates the main thing, weak when it is just left over.`);
  const lefts = new Map(); lines.forEach(l => { if (isSvg(l.e) || l.rot || l.up) return; const p = block(l.e), a = css(p).textAlign; if (a === 'center' || a === 'right' || a === 'end') return; const r = rel(p.getBoundingClientRect()), x = r.x + parseFloat(css(p).paddingLeft); if (!lefts.has(p)) lefts.set(p, { x, l }); });
  const L = [...lefts.values()].sort((a, b) => a.x - b.x); let near = 0;
  for (let i = 1; i < L.length && near < 3; i++) { const d = L[i].x - L[i - 1].x; if (d > 1.5 && d < 8 && d > .04 * Math.max(L[i].l.size, L[i - 1].l.size)) { near++; push(notes, 'al' + i, `${q(L[i - 1].l.text)} and ${q(L[i].l.text)} start ${d.toFixed(1)} px apart (x ${R(L[i - 1].x)} and ${R(L[i].x)}). Line them up, or make the difference obvious.`); } }
  const sizes = new Set(lines.map(l => R(l.size))); if (sizes.size > 8) push(notes, 'sizes', `${sizes.size} different text sizes (${[...sizes].sort((a, b) => b - a).join(', ')} px). Fewer steps, further apart, read as clearer order.`);
  const top = Math.max(0, ...lines.map(l => l.size)), med = lines.map(l => l.size).sort((a, b) => a - b)[lines.length >> 1] || 1; if (lines.length > 4 && top / med < 2.6) push(notes, 'flat', `the largest text is only ${(top / med).toFixed(1)}× the middle size. A bigger jump gives the eye a place to start.`);
  const words = lines.filter((l, i, a) => a.findIndex(z => z.n === l.n) === i).reduce((a, l) => a + l.text.trim().split(/\s+/).length, 0);
  for (const v of canvas.querySelectorAll('svg')) {
    const t = v.getScreenCTM && v.getScreenCTM(), sx = t && Math.hypot(t.a, t.b), sy = t && Math.hypot(t.c, t.d);
    if (sx && sy && Math.abs(sx / sy - 1) < .03 && v.viewBox.baseVal && v.viewBox.baseVal.width && v.querySelector('text') && !v.closest('[data-icon],.ig-chart') && !v.parentElement.closest('svg') && !ok(v, 'stretch')) {   // the browser squeezed the box, so the drawing sits small in the middle of it
      const box = v.getBoundingClientRect(), dx = box.width - v.viewBox.baseVal.width * sx, dy = box.height - v.viewBox.baseVal.height * sy;
      if (sx < .97 && Math.max(dx, dy) > short * .02 && /flex|grid/.test(css(v.parentElement).display)) push(notes, 'squeezed' + sel(v), `a drawing (${sel(v)}) was squeezed to ${R(sx * 100)}% of its size, with ${R(Math.max(dx, dy))} px left empty beside it, because the page is too full. Give the svg flex:none and make room.`);
    }
    if (sx && sy && Math.max(sx / sy, sy / sx) > 1.03 && v.querySelector('circle,text,image') && !ok(v, 'stretch')) push(errors, 'stretch', `a drawing (${sel(v)}) is stretched: ${R(sx * 100)}% wide but ${R(sy * 100)}% high, so its circles are not round. Remove preserveAspectRatio="none" and give the svg the same proportions as its viewBox.`);
  }
  const drawn = Math.min(1, all('svg,img', canvas).filter(v => !v.parentElement.closest('svg') && !v.querySelector('.ig-link-line') && !v.closest('[data-icon]')).reduce((n, v) => { const c = cut(rel(v.getBoundingClientRect()), { x: 0, y: 0, w: CW, h: CH }); return n + (c ? c.w * c.h : 0); }, 0) / area);
  const chip = e => { for (; e && e !== canvas; e = e.parentElement) if (e.matches('pre') || (!/^rgba\(0, 0, 0, 0\)|^transparent/.test(css(e).backgroundColor) && e.getBoundingClientRect().width < CW * .6)) return true; return false; };
  const cells = all('*', canvas).filter(e => !isSvg(e) && !e.textContent.trim() && !/^rgba\(0, 0, 0, 0\)/.test(css(e).backgroundColor) && rel(e.getBoundingClientRect()).h > 12).length;
  if (P !== 'Page 2: ' && P !== 'Page 3: ' && P !== 'Page 4: ' && drawn < .15 && cells < 12 && !canvas.querySelector('[data-ok~="plain"]') && !ok(canvas, 'plain')) push(errors, 'plain', `the first page has almost no drawing (${R(drawn * 100)}% of it), so it looks like a document. Draw the thing the answers belong to at 20 to 45% of the page, with answers written on it ("One drawing" in references/cheatsheet_forms.md). Only if one large built thing already does this, put data-ok="plain" on that thing.`);
  const rules = new Set(); all('*', canvas).forEach(e => { if (isSvg(e)) return; const k = css(e), b = rel(e.getBoundingClientRect()); if (b.w < CW * .7) return; if (parseFloat(k.borderTopWidth) > 0 && b.y > 9) rules.add(R(b.y / 9)); if (parseFloat(k.borderBottomWidth) > 0) rules.add(R((b.y + b.h) / 9)); });
  if (rules.size > 5 && drawn < .15 && cells < 12 && !errors.some(x => x.key === P + 'plain')) push(notes, 'list', `this page is mostly a list: ${rules.size} full-width lines and ${R(drawn * 100)}% drawing. Draw the thing the answers belong to and put the answers on it (flows/cheatsheet.md, step 4), or group the rows into two or three blocks of different shape.`);
  const pics = all('svg,img', canvas).filter(v => !v.parentElement.closest('svg')).map(v => rel(v.getBoundingClientRect()));
  const columns = l => new Set(lines.filter(z => !isSvg(z.e) && Math.abs((z.b.y + z.b.h / 2) - (l.b.y + l.b.h / 2)) < l.size * .5).map(z => R(z.b.x / 20))).size;   /* a row of four or more is a table: its columns have to stand apart */
  const far = []; lines.forEach(l => { if (isSvg(l.e) || chip(l.e) || columns(l) > 3) return; let g = 1e9, m; lines.forEach(z => { if (z === l || Math.abs((z.b.y + z.b.h / 2) - (l.b.y + l.b.h / 2)) > l.size * .5) return; const d = z.b.x - l.b.x - l.b.w; if (d > -2 && d < g) { g = d; m = z; } }); if (m && g < 1e9 && g > CW * .26 && !pics.some(v => v.x < m.b.x && v.x + v.w > l.b.x + l.b.w && v.y < l.b.y + l.b.h && v.y + v.h > l.b.y) && !isSvg(m.e) && !chip(m.e)) far.push([l, m, g]); });
  if (far.length > 2) push(notes, 'far', `${far.length} answers sit far from their question, such as ${q(far[0][0].text)} (${sel(far[0][0].e)}, ${at(far[0][0].b)}) and ${q(far[0][1].text)} with ${R(far[0][2])} px of nothing between. Start the answers in one column close to the questions (.rows in references/cheatsheet_forms.md), left-aligned.`);
  const lim = R(area / (MAIN * MAIN) * .125); if (words > lim) push(notes, 'words', `${words} words is a crowded page; about ${lim} or fewer is easier to search. Cut what is looked up least, or add a page.`);

  /* ---------- cheat sheet questions ---------- */
  let few = 0, sum = 0, eg = null;                     // main text large enough?
  lines.forEach(l => { const n = l.text.trim().length * l.box.w / Math.max(1, lines.filter(z => z.n === l.n).reduce((a, z) => a + z.box.w, 0)); if (l.size > MAIN * 1.6 || ok(l.e, 'small')) return; sum += n; if (l.size < MAIN - .4 && !l.e.closest('code,kbd,pre,samp')) { few += n; if (!eg || l.text.length > eg.text.length) eg = l; } });
  if (sum > 60 && few / sum > .35) push(errors, 'main', `${R(few / sum * 100)}% of the text is smaller than ${MAIN} px, such as ${q(eg.text)} (${sel(eg.e)}, ${eg.size.toFixed(0)} px). Main text needs ${MAIN} px or more; only labels and notes may go down to ${LOW}. Cut words or add a page.`);
  const RISK = /\brm\s+-\w*[rf]|--force(?!-with)\b|\bpush\b.*\s-f\b|\breset\s+--hard|\bclean\s+-\w*f|\bbranch\s+-D\b|\bstash\s+(drop|clear)|\bDROP\s+(TABLE|DATABASE|SCHEMA|COLUMN)|\bTRUNCATE\b|\bDELETE\s+FROM\b(?!.*WHERE)|\bmkfs|\bdd\s+if=|\bdel\s+\/|\bRemove-Item\b.*-Recurse|\bchmod\s+-R\s+777|\bsystem\s+prune|\bvolume\s+rm/i;
  all('code,pre,samp,[data-code]', canvas).filter(c => !c.parentElement.closest('code,pre,samp')).forEach(c => {
    const t = c.textContent.trim(), k = css(c);
    if (/uppercase|lowercase|capitalize/.test(k.textTransform)) push(errors, 'case' + sel(c), `${q(t)} is code, but the CSS changes its capital letters. Set text-transform:none on it.`);
    if (RISK.test(t)) { let w = c, found = false; for (let i = 0; i < 4 && w && w !== canvas; i++, w = w.parentElement) if (w.matches('[data-warn]') || w.querySelector('[data-warn]')) { found = true; break; } if (!found) for (let i = 0, w = c.parentElement; i < 2 && w && w !== canvas; i++, w = w.parentElement) { const k = w.cloneNode(true); k.querySelectorAll('code,pre,samp').forEach(z => z.remove()); if (/for good|no way back|cannot be undone|can't be undone|no undo|\b(gone|lost|deletes?|destroys?|erases?|wipes?|overwrites?)\b/i.test(k.textContent)) { found = true; break; } } if (!found && !ok(c, 'risk')) push(errors, 'risk' + q(t), `${q(t)} can destroy work or data. Put a short visible warning right beside it and mark that warning with data-warn.`); }
    if (c.tagName !== 'PRE' && !c.closest('pre')) { const mine = lines.filter(l => c.contains(l.e)).map(l => R(l.box.y / 6)); const rows = new Set(mine).size; if (rows > 1) push(notes, 'wrap' + q(t), `${q(t)} breaks over ${rows} lines. Make its column wider, or break it yourself where a reader can still copy it.`); }
  });
  all('[data-warn]', canvas).forEach(e => { if (!lines.some(l => e.contains(l.e))) push(errors, 'warn' + sel(e), `the warning (${sel(e)}) has no readable words.`); });
  guard.remove(); scrollTo(0, 0);
  return { width: CW, height: CH, words, drawn: +drawn.toFixed(2), cells, map: occ.map(r => r.map(v => v === 0 ? '·' : v === 1 ? '#' : v).join('')).join('\n'), legend };
}
function done(x) {
  const rep = { scripts: window.pageFaults || [], errors: [...(window.igErrors || []).map(m => m), ...errors.map(e => e.msg)], notes: notes.map(n => n.msg), ...x };
  window.igReport = rep;
  const s = D.createElement('script'); s.type = 'application/json'; s.id = 'ig-report'; s.textContent = 'IGREPORT' + btoa(unescape(encodeURIComponent(JSON.stringify(rep)))) + 'IGEND'; D.body.append(s); return rep;
}
const go = () => { try { window.igAudit(); } catch (e) { errors.push({ msg: 'the check itself failed: ' + e.message }); done({}); } };
window.igReady ? window.igReady.then(() => requestAnimationFrame ? setTimeout(go, 60) : go()) : addEventListener('load', go);
})();
