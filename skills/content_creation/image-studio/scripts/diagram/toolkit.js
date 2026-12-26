/* diagram-studio toolkit. dg.py places it in the finished page.
   It turns short data-* tags into SVG: icons, drawing helpers, lines that attach to things by name, labels, callouts, steps.
   Usage of each tag: references/diagram_toolkit.md */
(() => {
'use strict';
const NS = 'http://www.w3.org/2000/svg';
const errors = (window.igErrors = []);
const D = document;
const all = (q, r = D) => [...r.querySelectorAll(q)];
const R = n => Math.round(n * 100) / 100;
const icons = JSON.parse((D.getElementById('ig-icons') || {}).textContent || '{}');

function S(tag, at = {}, parent, text) {
  const e = D.createElementNS(NS, tag);
  for (const k in at) if (at[k] != null) e.setAttribute(k, typeof at[k] === 'number' ? R(at[k]) : at[k]);
  if (text != null) e.textContent = text;
  if (parent) parent.appendChild(e);
  return e;
}
const nums = s => String(s).trim().split(/[\s,]+/).map(Number);
const need = (ok, msg) => { if (!ok) throw new Error(msg); };

/* ---------- icons ---------- */
function iconSvg(name, look, at, parent) {
  const v = icons[name];
  need(v, `icon "${name}" is unknown`);
  const s = S('svg', { viewBox: '0 0 256 256', fill: 'currentColor', class: 'ig-icon', ...at }, parent);
  s.innerHTML = v[look === 'fill' ? 1 : look === 'duotone' ? 2 : 0];
  return s;
}
function doIcon(el) {
  const name = el.dataset.icon, look = el.dataset.look;
  if (el.namespaceURI === NS) {           // <use data-icon x y width height> inside a drawing
    const g = k => el.getAttribute(k);
    const w = +(g('width') || 24), h = +(g('height') || w);
    const s = iconSvg(name, look, { x: g('x') || 0, y: g('y') || 0, width: w, height: h, class: 'ig-icon ' + (g('class') || '') });
    for (const k of ['fill', 'style', 'opacity']) if (g(k)) s.setAttribute(k, g(k));
    if (g('transform')) { const w2 = S('g', { transform: g('transform') }); w2.append(s); el.replaceWith(w2); } else el.replaceWith(s);
  } else {
    el.textContent = '';
    if (getComputedStyle(el).display === 'inline') el.style.display = 'inline-block';
    const w = el.offsetWidth, h = el.offsetHeight, px = w > 2 && h > 2 ? Math.min(w, h) : 0;   // a size set in CSS wins over the text size
    const s = iconSvg(name, look, { width: px || '1em', height: px || '1em', 'aria-hidden': 'true' }, el);
    if (px) { s.style.display = 'block'; s.style.margin = `${(h - px) / 2}px ${(w - px) / 2}px`; }
    if (!el.style.lineHeight) el.style.lineHeight = '1';
  }
}

/* ---------- drawing helpers ---------- */
const polar = (cx, cy, r, deg) => [cx + r * Math.sin(deg * Math.PI / 180), cy - r * Math.cos(deg * Math.PI / 180)];
function arcPath(cx, cy, r0, r1, a0, a1) {
  if (a1 - a0 >= 360) {                    // full circle: two half turns, and the hole runs the other way
    const o = (r, w) => `M${R(cx)} ${R(cy - r)}A${r} ${r} 0 1 ${w} ${R(cx)} ${R(cy + r)}A${r} ${r} 0 1 ${w} ${R(cx)} ${R(cy - r)}Z`;
    return o(r1, 1) + (r0 > 0 ? o(r0, 0) : '');
  }
  const big = a1 - a0 > 180 ? 1 : 0, p = a => a.map(R).join(' ');
  const A = polar(cx, cy, r1, a0), B = polar(cx, cy, r1, a1), C = polar(cx, cy, r0, a1), E = polar(cx, cy, r0, a0);
  return r0 > 0
    ? `M${p(A)}A${r1} ${r1} 0 ${big} 1 ${p(B)}L${p(C)}A${r0} ${r0} 0 ${big} 0 ${p(E)}Z`
    : `M${R(cx)} ${R(cy)}L${p(A)}A${r1} ${r1} 0 ${big} 1 ${p(B)}Z`;
}
function rng(seed) { let s = (seed * 2654435761) >>> 0 || 1; return () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; }

const draw = {
  arc(el) {                                // <path data-arc="cx cy r0 r1 from to">
    const n = nums(el.dataset.arc); need(n.length === 6 && !n.some(isNaN), 'data-arc needs "cx cy r0 r1 from to"');
    el.setAttribute('d', arcPath(...n));
  },
  wave(el) {                               // <path data-wave="x0 x1 y height count bottom">
    const [x0, x1, y, h, c, b] = nums(el.dataset.wave); need(!isNaN(b), 'data-wave needs "x0 x1 y height count bottom"');
    const w = (x1 - x0) / (c * 2); let d = `M${x0} ${b}V${y}`;
    for (let i = 0; i < c * 2; i++) d += `q${R(w / 2)} ${i % 2 ? h : -h} ${R(w)} 0`;
    el.setAttribute('d', d + `V${b}Z`);
  },
  box(el) {                                // <g data-box="x y z w d h" fill> isometric block
    const n = nums(el.dataset.box); need(n.length === 6 && !n.some(isNaN), 'data-box needs "x y z w d h"');
    const root = el.closest('[data-iso]'); need(root, 'data-box needs a parent with data-iso="unit originX originY"');
    const [u, ox = 0, oy = 0] = nums(root.dataset.iso);
    const [x, y, z, w, d, h] = n, C = Math.cos(Math.PI / 6);
    const P = (a, b, c) => [ox + (a - b) * C * u, oy + (a + b) * u / 2 - c * u].map(R).join(',');
    const face = (cls, shade, ...p) => {
      S('polygon', { points: p.join(' '), class: 'ig-' + cls }, el);
      if (shade) S('polygon', { points: p.join(' '), fill: '#000', 'fill-opacity': shade, class: 'ig-shade' }, el);
    };
    face('left', .14, P(x, y + d, z), P(x + w, y + d, z), P(x + w, y + d, z + h), P(x, y + d, z + h));
    face('right', .32, P(x + w, y, z), P(x + w, y + d, z), P(x + w, y + d, z + h), P(x + w, y, z + h));
    face('top', 0, P(x, y, z + h), P(x + w, y, z + h), P(x + w, y + d, z + h), P(x, y + d, z + h));
  },
  copy(el, kind) {                         // grid / ring / scatter copies of the element's content
    const kids = [...el.childNodes].map(k => k.cloneNode(true)); el.textContent = '';
    const put = t => { const g = S('g', { transform: t }, el); kids.forEach(k => g.append(k.cloneNode(true))); };
    const n = nums(el.dataset[kind]);
    need(!n.some(isNaN), `data-${kind} needs numbers only`);
    if (kind === 'grid') { const [c, r, dx, dy = dx] = n; need(dx, 'data-grid needs "columns rows dx dy"'); for (let j = 0; j < r; j++) for (let i = 0; i < c; i++) put(`translate(${R(i * dx)} ${R(j * dy)})`); }
    if (kind === 'ring') { const [c, r, from = 0, to = 360] = n; need(r != null, 'data-ring needs "count radius [from to]"'); const st = to - from >= 360 ? 360 / c : (to - from) / Math.max(1, c - 1); for (let i = 0; i < c; i++) put(`rotate(${R(from + i * st)}) translate(0 ${-r})`); }
    if (kind === 'scatter') {
      const [c, w, h, seed = 1, lo = .6, hi = 1.2] = n; need(h, 'data-scatter needs "count width height [seed minScale maxScale]"');
      const r = rng(seed), pts = [];
      for (let i = 0; i < c; i++) {        // best of 8 tries keeps copies apart
        let best, bd = -1;
        for (let k = 0; k < 8; k++) { const p = [r() * w, r() * h]; const dd = Math.min(1e9, ...pts.map(q => (q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2)); if (dd > bd) { bd = dd; best = p; } }
        pts.push(best);
      }
      pts.sort((a, b) => a[1] - b[1]).forEach(p => put(`translate(${R(p[0])} ${R(p[1])}) scale(${R(lo + r() * (hi - lo))})`));
    }
  }
};

function doFit(el) {                       // grow or shrink text until its longest line fills the width
  const box = el.parentElement, cs = getComputedStyle(box), me = getComputedStyle(el);
  let W = +el.dataset.fit || box.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
  if (!+el.dataset.fit && /absolute|fixed/.test(me.position)) {   // placed by hand: use its own width, else keep the same margin on both sides
    const old = el.style.fontSize; el.style.fontSize = '1px'; const own = el.clientWidth - parseFloat(me.paddingLeft) - parseFloat(me.paddingRight), range = D.createRange(); range.selectNodeContents(el);
    const set = own > range.getBoundingClientRect().width * 1.5 + 4; el.style.fontSize = old; W = set ? own : W - 2 * Math.max(0, Math.min(el.offsetLeft, W * .4));
  }
  need(W > 0, 'data-fit: the parent has no width');
  el.style.whiteSpace = 'nowrap'; el.style.width = 'max-content';
  for (let i = 0; i < 3; i++) { const w = el.getBoundingClientRect().width; if (!w) break; el.style.fontSize = R(parseFloat(getComputedStyle(el).fontSize) * W / w * .998) + 'px'; }
  const max = +(el.dataset.max || 0); if (max && parseFloat(el.style.fontSize) > max) el.style.fontSize = max + 'px';
}

/* ---------- things, by name ---------- */
const slug = s => String(s).trim().toLowerCase().replace(/[^\p{L}\p{N}\p{M}]+/gu, '-').replace(/^-+|-+$/g, '');
const facts = JSON.parse((D.getElementById('dg-facts') || {}).textContent || 'null');
const canvas = () => D.getElementById('canvas');
const rel = r => { const c = canvas().getBoundingClientRect(); return { x: r.left - c.left, y: r.top - c.top, w: r.width, h: r.height }; };
const find = name => { const t = name.trim(); return /^[#.]/.test(t) ? D.querySelector(t) : all('[data-is]').find(e => slug(e.dataset.is) === slug(t)); };
const nameOf = e => e.dataset.is || (e.id ? '#' + e.id : e.tagName);
function ends(text) {                      // "app > cache", "a <> b", "a - b", "#a #b"
  const m = text.match(/^\s*(.+?)\s*(<->|<>|->|→|>|<|\s-\s|—)\s*(.+?)\s*$/) || text.match(/^\s*([#.]\S+)()\s+([#.]\S+)\s*$/);
  need(m, `cannot read "${text}". Write "first thing > second thing"`);
  let [, a, op, b] = m; op = op.trim(); if (op === '<') [a, b, op] = [b, a, '>'];
  const A = find(a), B = find(b); need(A, `nothing has data-is="${a}"`); need(B, `nothing has data-is="${b}"`);
  return { A, B, a: nameOf(A), b: nameOf(B), two: /^<-?>$/.test(op), plain: op === '-' || op === '—' };
}
const isSvg = e => e.namespaceURI === NS;
const clear = c => /^(transparent|none|rgba\(.*, 0\))$/.test(c);
function ink(el) {                         // where is this thing really drawn? {box, on(x, y)}
  const parts = [], c0 = canvas().getBoundingClientRect();
  let X0 = 1e9, Y0 = 1e9, X1 = -1e9, Y1 = -1e9;
  const grow = b => { if (b.w + b.h < 1) return; X0 = Math.min(X0, b.x); Y0 = Math.min(Y0, b.y); X1 = Math.max(X1, b.x + b.w); Y1 = Math.max(Y1, b.y + b.h); };
  const add = b => { grow(b); parts.push((x, y) => x >= b.x && x <= b.x + b.w && y >= b.y && y <= b.y + b.h); };
  for (const e of [el, ...all('*', el)]) {
    if (e.closest('defs,symbol,clipPath,mask,script,style,title,.ig-link,.dg-say')) continue;
    const c = getComputedStyle(e); if (c.display === 'none') continue;
    const b = rel(e.getBoundingClientRect());
    if (isSvg(e)) {
      if (e.tagName === 'text') { const m = e.getScreenCTM(), h = m && Math.abs(m.b) < .01 && !e.querySelector('tspan') ? Math.min(b.h, parseFloat(c.fontSize) * m.d * .95) : b.h; grow(b); parts.push((x, y) => x >= b.x && x <= b.x + b.w && Math.abs(y - b.y - b.h / 2) <= h / 2); continue; }   // the letters, not the tall line around them
      if (!e.isPointInFill || !e.getScreenCTM()) continue;
      const inv = e.getScreenCTM().inverse(), s = !clear(c.stroke), f = !clear(c.fill) && +c.fillOpacity > .15 && !/^rgba\(0, 0, 0, 0?\.[0-2]/.test(c.fill);
      if (!f && !s || +c.opacity < .15) continue;                                        // see-through shadows do not count
      const m = e.getScreenCTM(), t = s ? parseFloat(c.strokeWidth) * Math.hypot(m.a, m.b) / 2 : 0, px = b.w < 2 * t ? t : 0, py = b.h < 2 * t ? t : 0;   // a straight thick stroke has no width of its own
      grow({ x: b.x - px, y: b.y - py, w: b.w + 2 * px, h: b.h + 2 * py }); parts.push((x, y) => { const p = new DOMPoint(x + c0.left, y + c0.top).matrixTransform(inv); return f && e.isPointInFill(p) || s && e.isPointInStroke(p); });
      continue;
    }
    if (/^(IMG|CANVAS|VIDEO)$/.test(e.tagName)) { add(b); continue; }
    if (!clear(c.backgroundColor) || c.backgroundImage !== 'none' || parseFloat(c.borderTopWidth) + parseFloat(c.borderLeftWidth) > 1 || c.boxShadow !== 'none') {
      const v = parseFloat(c.borderTopLeftRadius) || 0, pc = /%/.test(c.borderTopLeftRadius), r = Math.min(pc ? v / 100 * Math.min(b.w, b.h) : v, b.w / 2, b.h / 2), oval = pc && v >= 45;
      grow(b); parts.push(oval ? (x, y) => ((x - b.x - b.w / 2) / (b.w / 2)) ** 2 + ((y - b.y - b.h / 2) / (b.h / 2)) ** 2 <= 1
        : (x, y) => { if (x < b.x || y < b.y || x > b.x + b.w || y > b.y + b.h) return false; const dx = Math.max(b.x + r - x, x - b.x - b.w + r, 0), dy = Math.max(b.y + r - y, y - b.y - b.h + r, 0); return dx * dx + dy * dy <= r * r + .5; });
    } else if ([...e.childNodes].some(n => n.nodeType === 3 && n.data.trim())) { const g = D.createRange(); g.selectNodeContents(e); [...g.getClientRects()].forEach(q => add(rel(q))); }
  }
  const box = X1 > X0 ? { x: X0, y: Y0, w: X1 - X0, h: Y1 - Y0 } : rel(el.getBoundingClientRect());
  return { box, empty: !parts.length, on: parts.length ? (x, y) => parts.some(p => p(x, y)) : (x, y) => x >= box.x && x <= box.x + box.w && y >= box.y && y <= box.y + box.h };
}
const inks = new Map(), inkOf = e => { let v = inks.get(e); if (!v) inks.set(e, v = ink(e)); return v; };
const inside = (a, b, t = 3) => a.x >= b.x - t && a.y >= b.y - t && a.x + a.w <= b.x + b.w + t && a.y + a.h <= b.y + b.h + t;
const holds = (o, a) => o.contains(a) || a.contains(o) || inside(inkOf(a).box, inkOf(o).box);     // o is around a, or a part of it

const sayPx = el => { const v = parseFloat(getComputedStyle(el).fontSize), p = parseFloat(getComputedStyle(el.parentElement).fontSize); return v !== p ? v : Math.max(22, p > 16 ? p : 0, Math.sqrt(canvas().offsetWidth * canvas().offsetHeight) * .025); };     // label size: set on the link itself, else readable by default

/* ---------- arrange ---------- */
const again = [];
function settle() {                        // real lines bend: if they still cross, try the other places the layout offers
  for (const a of again) {
    let best = doLinks(true), k = 0; if (!best) return;
    for (let i = 1; i < a.ways.length && best; i++) { inks.clear(); a.put(a.ways[i]); const n = doLinks(true); if (n < best) { best = n; k = i; } }
    inks.clear(); a.put(a.ways[k]);
  }
}
function doArrange(box) {
  const o = box.dataset, kind = o.arrange || 'right';
  need(window.DGL && [...DGL.KINDS, 'lanes'].includes(kind), `data-arrange="${kind}" is unknown. Known: ${DGL.KINDS.join(' ')} lanes`);
  if (getComputedStyle(box).position === 'static') box.style.position = 'relative';
  const mine = all('[data-is]', box).filter(e => e.closest('[data-arrange]') === box && !(e.parentElement.closest('[data-is]') && box.contains(e.parentElement.closest('[data-is]')) && e.parentElement.closest('[data-is]') !== box));
  need(mine.length, 'found no children with data-is'); need(!mine.some(isSvg), 'places HTML elements only. Put the drawing of each thing in its own <div data-is="…"><svg>…</svg></div>');
  mine.forEach(e => { e.style.position = 'absolute'; });
  const cs = getComputedStyle(box), px = parseFloat(cs.paddingLeft), py = parseFloat(cs.paddingTop), W = box.clientWidth - px - parseFloat(cs.paddingRight), H = box.clientHeight - py - parseFloat(cs.paddingBottom);
  need(W > 60 && H > 60, 'this element has no size. Give it a width and a height');
  const holder = e => { for (; e && e !== box; e = e.parentElement) if (mine.includes(e)) return e; };
  const free = mine.filter(e => !e.dataset.put), id = e => 't' + mine.indexOf(e), links = [], rows = [];
  if (kind === 'lanes') free.forEach(e => { e.style.top = py + 'px'; e.style.height = H + 'px'; });
  all('[data-link]').forEach(l => {
    try {
      const { A, B } = ends(l.dataset.link), a = holder(A), b = holder(B); if (!a || !b || a === b) return;
      const fs = sayPx(l), n = (l.dataset.say || '').length;
      links.push([id(a), id(b), n && Math.min(n * fs * .55, fs * 11) + 22, n ? fs * 1.3 * Math.ceil(n / 20) : 0]); if (l.dataset.at == null) rows.push(l);
    } catch (e) { /* doLinks reports it */ }
  });
  const p = DGL.plan(kind, free.map(e => ({ id: id(e), w: e.offsetWidth, h: e.offsetHeight })), links, W, H);
  const put = pos => free.forEach(e => { const [x, y] = pos[id(e)], [nx = 0, ny = 0] = e.dataset.nudge ? nums(e.dataset.nudge) : []; e.style.left = R(px + x - e.offsetWidth / 2 + nx) + 'px'; if (kind !== 'lanes') e.style.top = R(py + y - e.offsetHeight / 2 + ny) + 'px'; });
  put(p.pos); if (p.others && p.others.length) again.push({ put, ways: [p.pos, ...p.others] });
  mine.filter(e => e.dataset.put).forEach(e => { const [x, y] = nums(e.dataset.put.replace(/%/g, '')); need(!isNaN(y), 'data-put needs "x y": the middle of the thing, in percent of this area'); e.style.left = R(px + W * x / 100 - e.offsetWidth / 2) + 'px'; e.style.top = R(py + H * y / 100 - e.offsetHeight / 2) + 'px'; });
  if (kind === 'lanes') { const lo = +(o.top || 18), hi = +(o.bottom || 8); rows.forEach((l, i) => { l.dataset.at = R(lo + (100 - lo - hi) * (rows.length > 1 ? i / (rows.length - 1) : .5)); l.dataset.lane = '1'; l.dataset.curve = l.dataset.curve || 'straight'; }); }
  if (kind === 'ring') { const c = rel(box.getBoundingClientRect()); all('[data-link]').forEach(l => { try { const { A, B } = ends(l.dataset.link); if (free.includes(holder(A)) && free.includes(holder(B))) l.dgRound = [c.x + px + W / 2, c.y + py + H / 2]; } catch (e) { /* reported later */ } }); }
  need(p.fits, `the things do not fit side by side in this area (${Math.round(W)}×${Math.round(H)} px). Make them smaller, the area larger, or try another arrangement`);
}

/* ---------- lines between things ---------- */
const N = { left: [-1, 0], right: [1, 0], top: [0, -1], bottom: [0, 1] }, SIDES = Object.keys(N);
const lerp = (p, q, t) => [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t];
const plus = (p, v, k = 1) => [p[0] + v[0] * k, p[1] + v[1] * k];
const gap2 = (p, q) => Math.hypot(q[0] - p[0], q[1] - p[1]);
const unit = (p, q) => { const l = gap2(p, q) || 1; return [(q[0] - p[0]) / l, (q[1] - p[1]) / l]; };
const cub = (s, t) => { const u = 1 - t; return [0, 1].map(i => u * u * u * s[0][i] + 3 * u * u * t * s[1][i] + 3 * u * t * t * s[2][i] + t * t * t * s[3][i]); };
const f2 = p => p.map(R).join(' ');
function sample(segs) {                    // points along the line, about 7 px apart
  const raw = [];
  for (const s of segs) { const n = s.length === 2 ? Math.max(2, Math.ceil(gap2(...s) / 7)) : 44; for (let i = raw.length ? 1 : 0; i <= n; i++) raw.push(s.length === 2 ? lerp(s[0], s[1], i / n) : cub(s, i / n)); }
  const out = [raw[0]]; let L = 0, last = 0;
  for (let i = 1; i < raw.length; i++) { L += gap2(raw[i - 1], raw[i]); if (L - last >= 6) { out.push(raw[i]); last = L; } }
  if (out.length > 1 && L - last < 3) out.pop(); out.push(raw[raw.length - 1]); out.len = L; return out;
}
function dOf(segs, round) {
  if (segs.length > 1 && segs.every(s => s.length === 2)) {        // right-angled line with soft corners
    let d = `M${f2(segs[0][0])}`;
    for (let i = 0; i < segs.length - 1; i++) { const [p, c] = segs[i], q = segs[i + 1][1], l1 = gap2(p, c), l2 = gap2(c, q), r = Math.min(round, l1 / 2, l2 / 2); d += r < 1 ? `L${f2(c)}` : `L${f2(lerp(c, p, r / l1))}Q${f2(c)} ${f2(lerp(c, q, r / l2))}`; }
    return d + `L${f2(segs[segs.length - 1][1])}`;
  }
  return `M${f2(segs[0][0])}` + segs.map(s => s.length === 2 ? `L${f2(s[1])}` : `C${f2(s[1])} ${f2(s[2])} ${f2(s[3])}`).join('');
}
function port(e, s, off, gap, at) {        // a point just outside the drawn edge of a thing
  const { box: b, on } = inkOf(e), n = N[s], flat = n[0] !== 0, k = at != null ? (at - .5) * (flat ? b.h : b.w) : off, deep = (flat ? b.w : b.h) * .5;
  const p = [b.x + b.w / 2 + n[0] * b.w / 2 + (flat ? 0 : k), b.y + b.h / 2 + n[1] * b.h / 2 + (flat ? k : 0)];
  for (let i = 0; i <= deep; i += Math.max(1, deep / 120)) { const q = plus(p, n, -i); if (on(...q)) return plus(q, n, gap); }
  return plus(p, n, gap);
}
function aim(e, from, to, gap) {           // where a ray from the middle of a thing leaves it
  const { box: b, on } = inkOf(e), v = unit(from, to), far = Math.min(gap2(from, to), Math.hypot(b.w, b.h));
  for (let i = far; i > 0; i -= Math.max(1, far / 200)) { const q = plus(from, v, i); if (on(...q)) return plus(q, v, gap); }
  return plus(from, v, gap);
}
const sideOf = (b, p) => { const x = (p[0] - b.x - b.w / 2) / b.w, y = (p[1] - b.y - b.h / 2) / b.h; return Math.abs(x) > Math.abs(y) ? (x > 0 ? 'right' : 'left') : y > 0 ? 'bottom' : 'top'; };
function routes(P, s0, Q, s1, curve, bend) {        // possible lines from P, leaving side s0, to Q, arriving at side s1
  const d = gap2(P, Q) || 1, a = N[s0], b = N[s1], out = [];
  if (curve === 'straight') out.push([[P, Q]]);
  else if (curve === 'arc') for (const k of bend != null ? [bend] : [.22, -.22, .4, -.4]) { const m = plus(lerp(P, Q, .5), [-(Q[1] - P[1]) / d, (Q[0] - P[0]) / d], -k * d); out.push([[P, lerp(P, m, 2 / 3), lerp(Q, m, 2 / 3), Q]]); }
  else if (curve === 'elbow') {
    const h0 = a[0] !== 0, h1 = b[0] !== 0, i = h0 ? 0 : 1;
    const poly = (...p) => { const q = p.filter((v, j) => !j || gap2(v, p[j - 1]) > .5); out.push(q.slice(1).map((v, j) => [q[j], v])); };
    const mk = m => h0 ? poly(P, [m, P[1]], [m, Q[1]], Q) : poly(P, [P[0], m], [Q[0], m], Q);
    if (h0 !== h1) { if ((Q[i] - P[i]) * a[i] > 0 && (P[1 - i] - Q[1 - i]) * b[1 - i] > 0) poly(P, h0 ? [Q[0], P[1]] : [P[0], Q[1]], Q);
      for (const o of [34, 60, 110, 190]) for (const r of [34, 80, 150]) {        // no single corner fits: out, across, along, in
        const m = P[i] + a[i] * o, n = Q[1 - i] + b[1 - i] * r;
        h0 ? poly(P, [m, P[1]], [m, n], [Q[0], n], Q) : poly(P, [P[0], m], [n, m], [n, Q[1]], Q);
      } }
    else if (s0 !== s1) { if ((Q[i] - P[i]) * a[i] > 8) (Math.abs(P[1 - i] - Q[1 - i]) < 3 ? [.5] : [.5, .3, .7, .15, .85]).forEach(t => mk(P[i] + (Q[i] - P[i]) * t)); }
    else for (const o of [34, 70, 120, 190]) mk((a[i] > 0 ? Math.max(P[i], Q[i]) : Math.min(P[i], Q[i])) + a[i] * o);
  } else for (const k of bend != null ? [Math.abs(bend)] : [.45, .8, 1.3]) { const t = Math.max(d * k, 14); if (k > .45 && s0 !== s1 && (Q[0] - P[0]) * a[0] + (Q[1] - P[1]) * a[1] > 0) continue; out.push([[P, plus(P, a, t), plus(Q, b, t), Q]]); }
  return out;
}
function textBoxes() {                     // every line of words on the canvas
  const out = [], w = D.createTreeWalker(canvas(), NodeFilter.SHOW_TEXT);
  for (let n; (n = w.nextNode());) {
    const e = n.parentElement; if (!n.data.trim() || e.closest('defs,script,style,title,.ig-link,.dg-say') || getComputedStyle(e).display === 'none') continue;
    const g = D.createRange(); g.selectNodeContents(n);
    for (const r of g.getClientRects()) if (r.width > 1) { const b = rel(r); out.push({ e, b: { x: b.x, y: b.y + b.h * .12, w: b.w, h: b.h * .76 } }); }
  }
  return out;
}
const near = (p, b, m) => p[0] > b.x - m && p[0] < b.x + b.w + m && p[1] > b.y - m && p[1] < b.y + b.h + m;
const crossed = (a, b) => { let n = 0; for (let i = 2; i < a.length; i += 2) for (let j = 2; j < b.length; j += 2) if (DGL.cross(a[i - 2], a[i], b[j - 2], b[j])) n++; return n; };
const mid = b => [b.x + b.w / 2, b.y + b.h / 2];

function doLinks(dry) {                    // dry: draw nothing, only count what a reader would trip over
  const C = canvas(); if (!C) return;
  const CW = C.offsetWidth, CH = C.offsetHeight, texts = textBoxes(), things = all('[data-is]'), done = [], jobs = [];
  (dry ? (q, f) => all(q).forEach(el => { try { f(el); } catch (e) { /* reported when it is drawn */ } }) : each)('[data-link]', el => {
    const o = el.dataset, L = ends(o.link), cs = getComputedStyle(el), sw = parseFloat(cs.strokeWidth) > 1 ? parseFloat(cs.strokeWidth) : 4, curve = o.curve || C.dataset.curve || (el.dgRound ? 'arc' : 'soft');
    for (const k of ['from', 'to']) need(!o[k] || N[o[k]], 'data-from and data-to take left, right, top or bottom');
    need(['soft', 'straight', 'elbow', 'arc'].includes(curve), `data-curve="${curve}" is unknown. Known: soft straight elbow arc`);
    const J = { el, o, ...L, sw, curve, own: holds(L.A, L.B) || holds(L.B, L.A), gap: o.gap != null ? +o.gap : Math.max(5, sw * 1.2), head: o.head === 'none' || L.plain ? 0 : Math.max(Math.min(sw * 4.2, sw * 1.4 + 24), 20), at: o.at != null ? parseFloat(o.at) / 100 : null };
    J.walls = things.filter(t => ![L.A, L.B].some(e => t === e || holds(t, e) || holds(e, t)) && inkOf(t).box.w > 0).map(t => inkOf(t).box);
    J.words = texts.filter(t => !L.A.contains(t.e) && !L.B.contains(t.e)).map(t => t.b); jobs.push(J);
  });
  const twist = p => { let a = 0; for (let i = 4; i < p.length; i += 2) { const u = unit(p[i - 4], p[i - 2]), v = unit(p[i - 2], p[i]); a += Math.abs(Math.atan2(u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1])); } return a * 57.3; };
  const score = (J, segs) => {             // lower is better; hard counts faults a reader would see
    const pts = sample(segs); let c = pts.len / 9 + (pts.len / (gap2(pts[0], pts[pts.length - 1]) + 30) - 1) * 26 + (J.curve === 'elbow' || J.A === J.B ? 0 : Math.max(0, twist(pts) - 190) * 1.6), hard = 0;
    if (!J.o.lane) for (const b of J.walls) { const n = pts.filter(p => near(p, b, 5)).length; if (n) { c += 500 + n * 9; hard++; } else if (pts.some(p => near(p, b, 16))) c += 45; }
    for (const b of J.words) if (pts.some(p => near(p, b, 4))) { c += 300; hard++; }
    if (!J.own) for (const e of [J.A, J.B]) { const k = inkOf(e), n = pts.filter(p => near(p, k.box, -3) && k.on(...p)).length; if (n > 1) { c += 400 + n * 6; hard++; } }
    if (pts.some(p => p[0] < 12 || p[1] < 12 || p[0] > CW - 12 || p[1] > CH - 12)) { c += 700; hard++; }
    for (const d of done) if (d.J !== J) { c += crossed(pts, d.pts) * 170; const n = pts.filter((p, i) => i % 2 && i > 5 && i < pts.length - 5 && d.pts.some(q => Math.abs(p[0] - q[0]) + Math.abs(p[1] - q[1]) < 11)).length; if (n > 6) c += n * 14; }
    return { c, pts, hard };
  };
  const natural = J => {                   // the sides that face each other
    const a = inkOf(J.A).box, b = inkOf(J.B).box, gx = Math.max(b.x - a.x - a.w, a.x - b.x - b.w), gy = Math.max(b.y - a.y - a.h, a.y - b.y - b.h), h = gx >= gy, f = h ? mid(b)[0] > mid(a)[0] : mid(b)[1] > mid(a)[1];
    return h ? (f ? ['right', 'left'] : ['left', 'right']) : f ? ['bottom', 'top'] : ['top', 'bottom'];
  };
  const solve = (J, lock) => {
    const n = natural(J), off = J.offs || [0, 0], S0 = J.o.from ? [J.o.from] : lock ? [J.s0] : SIDES, S1 = J.o.to ? [J.o.to] : lock ? [J.s1] : SIDES; let best = null;
    const P = s => port(J.A, s, off[0], J.gap, J.at), Q = s => plus(port(J.B, s, off[1], J.gap, J.at), N[s], J.head * .8);
    if (J.A === J.B) { const b = inkOf(J.A).box, r = Math.min(70, b.h * .45, b.w * .45), p = port(J.A, 'right', 0, J.gap), q = plus(port(J.A, 'top', b.w * .2, J.gap), N.top, J.head * .8), segs = [[p, plus(p, [r * 1.5, 0]), plus(q, [r * .4, -r * 1.5]), q]]; return { segs, s0: 'right', s1: 'top', pts: sample(segs), c: 0, hard: 0 }; }
    const pen = (s0, s1) => (s0 === n[0] ? 0 : s0 === n[1] ? 42 : 24) + (s1 === n[1] ? 0 : s1 === n[0] ? 42 : 24);
    const tryIt = (segs, s0, s1, extra) => { const r = score(J, segs); r.c += extra; if (!best || r.c < best.c) best = { ...r, segs, s0, s1 }; };
    const every = curve => { for (const s0 of S0) for (const s1 of S1) routes(P(s0), s0, Q(s1), s1, curve, J.o.bend != null ? +J.o.bend : null).forEach((g, i) => tryIt(g, s0, s1, pen(s0, s1) + i * 5)); };
    if (/arc|straight/.test(J.curve) && !J.o.from && !J.o.to && J.at == null) {      // straight lines and arcs point from middle to middle
      const ka = inkOf(J.A).box, kb = inkOf(J.B).box, sh = (s, o) => N[s || 'left'][0] !== 0 ? [0, o] : [o, 0], c0 = plus(mid(ka), sh(J.s0, off[0])), c1 = plus(mid(kb), sh(J.s1, off[1])), d = gap2(c0, c1) || 1, h = lerp(c0, c1, .5), v = [(c1[1] - c0[1]) / d, -(c1[0] - c0[0]) / d];
      for (const k of J.curve === 'straight' ? [0] : J.o.bend != null ? [+J.o.bend] : [.22, -.22, .4, -.4]) {
        const m = plus(h, v, k * d), p = aim(J.A, c0, m, J.gap), q0 = aim(J.B, c1, m, J.gap), q = plus(q0, unit(c1, m), J.head * .8), z = J.el.dgRound;
        tryIt(k ? [[p, lerp(p, m, 2 / 3), lerp(q, m, 2 / 3), q]] : [[p, q]], sideOf(ka, p), sideOf(kb, q0), Math.abs(k) * 20 + (z && gap2(m, z) < gap2(h, z) ? 120 : 0));
      }
    } else every(J.curve);
    if (!best) every('soft');
    if (best.hard && J.curve !== 'elbow' && !J.o.lane) {                 // blocked: go round the corners of what is in the way
      const m = 30, bad = [...J.walls, ...J.words].filter(b => best.pts.some(p => near(p, b, 5)));
      for (const b of bad) for (const w of [[b.x - m, b.y - m], [b.x + b.w + m, b.y - m], [b.x - m, b.y + b.h + m], [b.x + b.w + m, b.y + b.h + m], [b.x + b.w / 2, b.y - m], [b.x + b.w / 2, b.y + b.h + m], [b.x - m, b.y + b.h / 2], [b.x + b.w + m, b.y + b.h / 2]])
        for (const s0 of S0) for (const s1 of S1) { const p = P(s0), q = Q(s1), u = unit(p, q), d1 = gap2(p, w) * .42, d2 = gap2(w, q) * .42; tryIt([[p, plus(p, N[s0], d1), plus(w, u, -d1), w], [w, plus(w, u, d2), plus(q, N[s1], d2), q]], s0, s1, pen(s0, s1) * .6 + 25); }
    }
    return best;
  };
  const keep = (J, b) => { Object.assign(J, { segs: b.segs, pts: b.pts, s0: b.s0, s1: b.s1 }); const i = done.findIndex(d => d.J === J); if (i >= 0) done.splice(i, 1); done.push({ J, pts: b.pts }); };
  const span1 = J => gap2(mid(inkOf(J.A).box), mid(inkOf(J.B).box));
  [...jobs].sort((a, b) => span1(a) - span1(b)).forEach(J => keep(J, solve(J)));
  const twins = new Map();                 // there and back between the same two things: run as a pair, if nothing is in the way
  jobs.forEach(J => { if (J.A !== J.B && !J.own && !J.o.from && !J.o.to && J.at == null && J.o.bend == null && /soft|straight/.test(J.curve)) { const k = [things.indexOf(J.A), things.indexOf(J.B)].sort().join(); if (!twins.has(k)) twins.set(k, []); twins.get(k).push(J); } });
  twins.forEach(v => {                     // try both ways of facing each other, and keep the pair that stays clearest apart
    if (v.length < 2) return; let best = null;
    const n = natural(v[0]), a = mid(inkOf(v[0].A).box), b = mid(inkOf(v[0].B).box), other = N[n[0]][0] ? (b[1] > a[1] ? ['bottom', 'top'] : ['top', 'bottom']) : b[0] > a[0] ? ['right', 'left'] : ['left', 'right'];
    for (const [sides, more] of [[n, 0], [other, 60]]) for (const curve of new Set([v[0].curve, 'straight'])) for (const turn of [1, -1]) {
      const t = v.map((J, i) => { const o = { offs: J.offs, s0: J.s0, s1: J.s1, curve: J.curve }, z = turn * (i * 40 - 20 * (v.length - 1)), sd = J.A === v[0].A ? sides : [sides[1], sides[0]]; Object.assign(J, { offs: [z, z], s0: sd[0], s1: sd[1], curve }); const r = solve(J, true), keepAs = { offs: J.offs, curve }; Object.assign(J, o); return { r, keepAs }; });
      let c = more + (curve === v[0].curve ? 0 : 30) + (turn > 0 ? 0 : 3); t.forEach(q => { c += q.r.c + q.r.hard * 1000; });
      t.forEach((q, i) => t.slice(i + 1).forEach(w => { c += crossed(q.r.pts, w.r.pts) * 900 + q.r.pts.filter(p => w.r.pts.some(z => gap2(p, z) < 20)).length * 12; }));
      if (!best || c < best.c) best = { c, t };
    }
    if (best.t.every(q => !q.r.hard)) v.forEach((J, i) => { Object.assign(J, best.t[i].keepAs, { pair: 1 }); keep(J, best.t[i].r); });
  });
  const slots = new Map();                 // lines that share a side of a thing each get their own place on it
  jobs.forEach(J => { if (J.A !== J.B && J.at == null) [[J.A, J.s0, J.B, 0], [J.B, J.s1, J.A, 1]].forEach(([e, s, z, k]) => { const key = things.indexOf(e) + nameOf(e) + s; if (!slots.has(key)) slots.set(key, []); slots.get(key).push({ J, k, s, e, z }); }); });
  slots.forEach(v => {
    if (v.length < 2) return; const i = N[v[0].s][0] !== 0 ? 1 : 0, b = inkOf(v[0].e).box, room = Math.min((i ? b.h : b.w) * .72 / (v.length - 1), 64);
    const key = x => { const p = x.J.pts, q = p[Math.floor(p.length * .5)]; return q[i] + mid(inkOf(x.z).box)[i] * .5; };
    v.sort((a, c) => key(a) - key(c) || jobs.indexOf(a.J) - jobs.indexOf(c.J)).forEach((x, n) => { (x.J.offs = x.J.offs || [0, 0])[x.k] = (n - (v.length - 1) / 2) * room; });
  });
  jobs.filter(J => J.offs).forEach(J => keep(J, solve(J, true)));
  jobs.forEach(J => { if (J.A === J.B) return; const r = score(J, J.segs); if (!r.hard) return; const alt = solve(J, false); if (alt.c < r.c - 50) keep(J, alt); });
  if (dry) { let n = 0; done.forEach((d, i) => { if (d.J.A !== d.J.B) n += score(d.J, d.J.segs).hard * 2; done.slice(i + 1).forEach(m => { n += crossed(d.pts, m.pts); }); }); return n; }
  jobs.forEach(J => paintLink(J, C));
  const taken = []; jobs.filter(J => J.o.say).forEach(J => putLabel(J, C, CW, CH, texts, done, taken, things));
  each('[data-callout]', el => callout(el, C));
  each('svg [data-line]', handLine);
}
const carry = (from, to) => { for (const k of ['step', 'focus', 'ok']) if (from.dataset[k] != null) to.dataset[k] = from.dataset[k]; };
function headAt(g, tip, dir, hs, fill = 'currentColor') { const b = plus(tip, dir, -hs), n = [-dir[1] * hs * .5, dir[0] * hs * .5]; return S('polygon', { points: [tip, plus(b, n), plus(b, n, -1)].map(v => v.map(R).join(',')).join(' '), class: 'ig-link-head', fill }, g); }
function layer(C, el, cls) {
  const s = S('svg', { class: cls, width: C.offsetWidth, height: C.offsetHeight, style: 'position:absolute;left:0;top:0;overflow:visible;pointer-events:none' }), cs = getComputedStyle(el);
  s.style.color = cs.color; if (cs.zIndex !== 'auto') s.style.zIndex = cs.zIndex; carry(el, s); C.append(s); return s;
}
function paintLink(J, C) {
  const { el, o, sw, pts } = J, s = layer(C, el, 'ig-link'), g = S('g', { class: el.className || null }, s), unsure = o.unsure != null, end = pts[pts.length - 1]; let segs = J.segs;
  Object.assign(s.dataset, { a: J.a, b: J.b, dir: J.plain ? 'none' : J.two ? 'two' : 'one' }); if (unsure) s.dataset.unsure = '1'; if (o.say) s.dataset.words = o.say; if (o.lane) s.dataset.lane = '1';
  if (J.two && J.head) { const tip = segs[0][0], dir = unit(pts[Math.min(3, pts.length - 1)], tip); headAt(g, tip, dir, J.head); segs = [[plus(tip, dir, -J.head * .8), ...segs[0].slice(1)], ...segs.slice(1)]; }
  const dash = o.dash || (unsure ? `${sw * 2.5} ${sw * 2.5}` : ''), path = S('path', { d: dOf(segs, o.round != null ? +o.round : 16), class: 'ig-link-line', fill: 'none', stroke: 'currentColor', 'stroke-width': sw, 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'stroke-dasharray': dash || null });
  g.prepend(path); s.dataset.sig = dash + '/' + sw;
  if (J.head) { const v = J.curve === 'straight' ? unit(pts[0], end) : J.curve === 'arc' ? unit(pts[Math.max(0, pts.length - 4)], end) : N[J.s1].map(z => -z); headAt(g, plus(end, v, J.head * .8), v, J.head); }
  if (o.flow != null) for (let i = 0, n = +o.flow || 3, t = +(o.time || Math.max(1.6, pts.len / 220)); i < n; i++) { const c = S('circle', { r: Math.max(sw * 1.3, 6), class: 'dg-dot', fill: 'currentColor' }, g); S('animateMotion', { dur: t + 's', begin: R(-t * i / n) + 's', repeatCount: 'indefinite', path: path.getAttribute('d') }, c); }
  el.style.display = 'none';
}
function putLabel(J, C, CW, CH, texts, done, taken, things) {        // words beside the middle of their line, where nothing else is
  const { el, o, pts } = J, s = D.createElement('span'), cs = getComputedStyle(el); s.className = ('dg-say ' + (el.className || '')).trim(); s.textContent = o.say + (o.unsure != null && !/\?$/.test(o.say) ? '?' : ''); carry(el, s); s.dataset.of = J.a + ' > ' + J.b;
  const say = cs.getPropertyValue('--say'); s.style.cssText = `position:absolute;left:0;top:0;${say ? 'color:' + say + ';' : ''}--dg-px:${R(sayPx(el))}px;--dg-ink:${getComputedStyle(C).color}`; if (cs.zIndex !== 'auto') s.style.zIndex = cs.zIndex; C.append(s);
  const r = D.createRange(); r.selectNodeContents(s); const w = Math.ceil(Math.max(...[...r.getClientRects()].map(q => q.width))) + 2; if (w < s.offsetWidth - 4) s.style.width = w + parseFloat(getComputedStyle(s).paddingLeft) * 2 + 'px';
  const W = s.offsetWidth, H = s.offsetHeight, own = J.sw / 2 + 8 + Math.min(J.sw * .2, 6); let best = null;
  let wish = null; for (const free of [0, 1]) { if (free) wish = best; if (free && (best && best.c < 700 || !(o.sayAt || o.saySide) || el.dataset.ok)) break;      // the wished place would be a fault: look for a free one
   for (const t of o.sayAt && !free ? [+o.sayAt] : [.5, .42, .58, .34, .66, .26, .74, .18, .82]) for (const sd of [1, -1]) for (const extra of [0, 10, 24]) {
    const i = Math.min(pts.length - 2, Math.max(1, Math.round(t * (pts.length - 1)))), v = unit(pts[i - 1], pts[i + 1]), n = [v[1] * sd, -v[0] * sd];
    if (o.saySide && !free && n[0] * (N[o.saySide] || [0, 0])[0] + n[1] * (N[o.saySide] || [0, 0])[1] < .2) continue;
    const far = Math.abs(n[0]) * W / 2 + Math.abs(n[1]) * H / 2 + own + extra, z0 = (J.two ? 0 : J.head * .4) + (t * (pts.length - 1) - i) * 6.6, b = { x: pts[i][0] + v[0] * z0 + n[0] * far - W / 2, y: pts[i][1] + v[1] * z0 + n[1] * far - H / 2, w: W, h: H };
    const hit = (z, m) => Math.min(b.x + b.w, z.x + z.w) - Math.max(b.x, z.x) > -m && Math.min(b.y + b.h, z.y + z.h) - Math.max(b.y, z.y) > -m;
    let c = Math.abs(t - .5) * 60 + extra * 1.5 + (n[1] > .3 ? 8 : 0);
    if (b.x < 16 || b.y < 16 || b.x + W > CW - 16 || b.y + H > CH - 16) c += 3000;
    for (const e of things) { const around = e !== J.A && e !== J.B ? holds(e, J.A) || holds(e, J.B) : J.own && holds(e, e === J.A ? J.B : J.A); if (!around && hit(inkOf(e).box, 2)) c += 700; else if (!around && hit(inkOf(e).box, 10)) c += 40; }
    for (const z of [...texts.map(q => q.b), ...taken]) if (hit(z, 6)) c += 700; else if (hit({ x: z.x - 30, y: z.y, w: z.w + 60, h: z.h }, 0)) c += 70;      // side by side it would read as one sentence
    if (J.head) for (const [e, q] of [[pts[pts.length - 1], pts[pts.length - 2]], ...(J.two ? [[pts[0], pts[1]]] : [])]) { const m = plus(e, unit(q, e), J.head * .3), r = J.head * .5 + 5; if (hit({ x: m[0] - r, y: m[1] - r, w: r * 2, h: r * 2 }, 0)) c += 120; }
    for (const d of done) { const k = d.pts.filter(p => near(p, b, d.J === J ? 2 : 4)).length; if (k) c += (d.J === J ? 160 : 260) + k * 6; }
    if (!best || c < best.c) best = { c, b };
   }
   if (!best) break;
  }
  if (wish && best.c >= 700) best = wish;
  if (!best) { const side = o.saySide; errors.push(`data-link="${o.link}": data-say-side="${side}" does not suit this line, ${N[side] ? 'which runs that way itself. Use ' + (N[side][0] ? '"top" or "bottom"' : '"left" or "right"') : 'the sides are left, right, top and bottom'}, or leave it out. The words now stand where they fit`); s.remove(); putLabel({ ...J, o: { ...o, saySide: undefined } }, C, CW, CH, texts, done, taken, things); return; }
  s.style.left = R(best.b.x) + 'px'; s.style.top = R(best.b.y) + 'px'; taken.push(best.b);
}
function callout(el, C) {                  // a quiet line from words to the part they name
  const T = find(el.dataset.callout); need(T, `nothing has data-is="${el.dataset.callout}"`);
  const a = inkOf(el).box, k = inkOf(T), b = k.box, cs = getComputedStyle(el), gap = 10; let q = mid(b);
  if (el.dataset.tip) { const [x, y] = nums(el.dataset.tip.replace(/%/g, '')); need(!isNaN(y), 'data-tip needs "x y", in percent of the part'); q = [b.x + b.w * x / 100, b.y + b.h * y / 100]; }
  else if (!k.on(...q)) { let far = 1e9; const m = q; for (let i = 1; i < 16; i++) for (let j = 1; j < 16; j++) { const p = [b.x + b.w * i / 16, b.y + b.h * j / 16]; if (gap2(p, m) < far && k.on(...p)) { far = gap2(p, m); q = p; } } }
  const x = q[0] < a.x ? a.x - gap : q[0] > a.x + a.w ? a.x + a.w + gap : q[0], y = x !== q[0] ? a.y + Math.min(parseFloat(cs.fontSize) * .6, a.h / 2) : q[1] < a.y ? a.y - gap : a.y + a.h + gap;
  const s = layer(C, el, 'ig-link dg-callout'), sw = parseFloat(cs.strokeWidth) > 1 ? parseFloat(cs.strokeWidth) : 2.5; s.dataset.callout = el.dataset.callout; if (el.dataset.lineColor) s.style.color = el.dataset.lineColor;
  S('path', { d: `M${f2([x, y])}L${f2(q)}`, class: 'ig-link-line', fill: 'none', stroke: 'currentColor', 'stroke-width': sw }, s); S('circle', { cx: q[0], cy: q[1], r: sw * 2.2, fill: 'currentColor', class: 'dg-tip' }, s);
}
function handLine(el) {                    // a line the author drew: it only gets its arrowhead
  const L = ends(el.dataset.line), cs = getComputedStyle(el), sw = parseFloat(cs.strokeWidth) || 4, dash = cs.strokeDasharray === 'none' ? '' : cs.strokeDasharray;
  need(el.getTotalLength, 'data-line belongs on a <path>, <line> or <polyline>'); el.classList.add('dg-hand');
  Object.assign(el.dataset, { a: L.a, b: L.b, dir: L.plain ? 'none' : L.two ? 'two' : 'one', sig: dash + '/' + sw });
  if (el.dataset.head === 'none' || L.plain || cs.markerEnd !== 'none') return;
  const len = el.getTotalLength(), pt = d => { const p = el.getPointAtLength(Math.max(0, Math.min(len, d))); return [p.x, p.y]; }, hs = Math.max(Math.min(sw * 4.2, sw * 1.4 + 24), 20), g = S('g', { transform: el.getAttribute('transform'), class: 'dg-hand-head' }); carry(el, g);
  const put = (at, from) => { const v = unit(pt(from), pt(at)); headAt(g, plus(pt(at), v, hs * .35), v, hs, cs.stroke); }; put(len, len - hs); if (L.two) put(0, hs); el.after(g);
}

/* ---------- steps ---------- */
const span = s => String(s).trim().split(/[\s,]+/).map(p => { const m = p.match(/^(\d+)(-)?(\d+)?$/); need(m, `cannot read the step "${s}". Write 2, 2-4 or "1 3-4"`); return [+m[1], m[3] != null ? +m[3] : m[2] ? 1e9 : null]; });
const DG = window.DG = { max: 0, now: 'all', slug, ink, holds, steps: [] };
function autoSteps(F, mode) {              // the facts list says what each step names; put that on things and lines without their own data-step
  const named = new Map(), linkAt = new Map(), lines = all('[data-a]'), things = all('[data-is]'), push = (m, k, v) => { if (!m.has(k)) m.set(k, []); m.get(k).push(v); };
  F.forEach((s, i) => {
    s.names.forEach(n => push(named, slug(n), i + 1));
    s.links.forEach(l => { const fit = lines.filter(t => slug(t.dataset.a) === slug(l.a) && slug(t.dataset.b) === slug(l.b)), exact = fit.filter(t => l.say && slug(t.dataset.words || '') === slug(l.say)); (exact.length ? exact : fit.filter(t => !linkAt.has(t)).slice(0, 1).concat(fit).slice(0, 1)).forEach(t => push(linkAt, t, i + 1)); });
  });
  const say = t => all('.dg-say').filter(s => s.dataset.of === t.dataset.a + ' > ' + t.dataset.b && s.textContent.replace(/\?$/, '') === (t.dataset.words || '').replace(/\?$/, ''));
  const at = new Map();
  things.forEach(t => { const k = slug(t.dataset.is), own = named.get(k) || [], via = lines.filter(l => linkAt.has(l) && [l.dataset.a, l.dataset.b].some(v => slug(v) === k)).map(l => linkAt.get(l)[0]); at.set(t, own.length || via.length ? Math.min(...own.slice(0, 1), ...via) : 0); });
  const first = n => { const t = find(n); return t ? at.get(t) || 0 : 0; };
  lines.forEach(l => at.set(l, linkAt.has(l) ? linkAt.get(l)[0] : Math.max(first(l.dataset.a), first(l.dataset.b))));
  if (mode === 'focus') {
    things.forEach(t => { const n = named.get(slug(t.dataset.is)); if (n && t.dataset.focus == null) t.dataset.focus = n.join(' '); });
    lines.forEach(l => { const n = linkAt.get(l) || (named.get(slug(l.dataset.a)) || []).filter(v => (named.get(slug(l.dataset.b)) || []).includes(v) && !F[v - 1].links.length); if (n.length && l.dataset.focus == null) l.dataset.focus = n.join(' '); });
    things.forEach(t => { const k = slug(t.dataset.is), via = lines.filter(l => linkAt.has(l) && [l.dataset.a, l.dataset.b].some(v => slug(v) === k)).flatMap(l => linkAt.get(l)); if (via.length && (t.dataset.focus == null || t.dataset.focus === (named.get(k) || []).join(' '))) t.dataset.focus = [...new Set([...(named.get(k) || []), ...via])].sort((x, y) => x - y).join(' '); });
  } else at.forEach((n, e) => { if (n && e.dataset.step == null && !e.parentElement.closest('[data-step]')) e.dataset.step = n; });
  lines.forEach(l => { say(l).forEach(s => carry(l, s)); const h = l.nextElementSibling; if (h && h.classList.contains('dg-hand-head')) carry(l, h); });
  all('[data-callout]').forEach(c => { const t = find(c.dataset.callout); if (t && c.dataset.step == null && c.dataset.focus == null) carry(t, c); });
}
function readSteps() {
  const mode = D.documentElement.dataset.steps || 'build', F = (facts && facts.steps) || []; need(['build', 'focus', 'off'].includes(mode), `data-steps="${mode}" is unknown. Known: build focus off`);
  if (F.length && mode !== 'off') autoSteps(F, mode);
  let max = mode === 'off' ? 0 : F.length; const read = k => all(`[data-${k}]`).map(e => { try { const r = span(e.dataset[k]); r.forEach(p => { max = Math.max(max, p[0], p[1] < 1e9 ? p[1] || 0 : 0); }); return { e, r }; } catch (x) { errors.push(`data-${k}: ${x.message}`); } }).filter(Boolean);
  const S0 = read('step'), F0 = read('focus'); if (mode === 'off') max = 0;
  DG.max = max; DG.steps = F.map(s => s.text);
  const dims = [...new Set([...all('[data-is],[data-a],.dg-say,[data-callout],.dg-hand-head'), ...F0.map(f => f.e)])];
  DG.go = n => {
    const still = n === 'all', k = still ? max : Math.max(1, Math.min(max, n)), on = r => r.some(([a, b]) => b == null ? k === a : k >= a && k <= b); DG.now = still ? 'all' : k;
    S0.forEach(({ e, r }) => e.classList.toggle('dg-off', !r.some(([a, b]) => k >= a && (b == null || k <= b))));
    const lit = still ? [] : F0.filter(f => on(f.r)).map(f => f.e);
    dims.forEach(e => { e.classList.toggle('dg-lit', lit.includes(e)); e.classList.toggle('dg-dim', lit.length > 0 && !lit.some(l => l === e || l.contains(e) || e.contains(l))); });
    dims.forEach(e => { if (e.parentElement.closest('.dg-dim')) e.classList.remove('dg-dim'); });
    D.documentElement.dataset.now = DG.now; all('[data-caption]').forEach(c => { c.textContent = still ? c.dataset.caption || '' : DG.steps[k - 1] || c.dataset.caption || ''; });
  };
}
function show() {
  const h = new URLSearchParams(location.hash.slice(1)), still = h.has('still') || window.dgStill, root = D.documentElement, C = canvas();
  if (still) root.classList.add('dg-still');
  if (!DG.max) root.dataset.now = 'all'; else DG.go(h.has('step') ? +h.get('step') : still ? 'all' : 1);
  if (still || !C) return;
  const z = () => { C.style.zoom = ''; const k = Math.min(1, innerWidth / C.offsetWidth, DG.max ? innerHeight / C.offsetHeight : 1); if (k < 1) C.style.zoom = k; }; z(); addEventListener('resize', z);
  if (!DG.max) return;
  const move = d => { const v = (DG.now === 'all' ? DG.max : DG.now) + d; if (v >= 1 && v <= DG.max) DG.go(v); };
  addEventListener('keydown', e => { if (/^(ArrowRight|PageDown| |Enter)$/.test(e.key)) move(1); else if (/^(ArrowLeft|PageUp|Backspace)$/.test(e.key)) move(-1); else if (e.key === 'a') DG.go(DG.now === 'all' ? 1 : 'all'); else return; e.preventDefault(); });
  addEventListener('click', e => { if (!e.target.closest('a,button,input')) move(e.clientX < innerWidth * .25 ? -1 : 1); });
}

function each(q, fn) {
  all(q).forEach(el => { try { fn(el); } catch (e) { const v = el.dataset.link || el.dataset.line || el.dataset.callout || el.dataset.icon || el.dataset.arrange; errors.push(`${q.replace(/^svg |[[\]]/g, '')}${v ? `="${v}"` : ''}${el.id ? ' #' + el.id : ''}: ${e.message}`); } });
}
window.igReady = D.fonts.ready.then(() => Promise.all([...D.fonts].map(f => f.load().catch(() => errors.push('a font file did not load: ' + f.family))))).then(() => {
  for (const kind of ['scatter', 'ring', 'grid']) each(`svg [data-${kind}]`, el => draw.copy(el, kind));
  for (const kind of ['arc', 'wave', 'box']) each(`[data-${kind}]`, el => draw[kind](el));
  each('[data-icon]', doIcon);
  each('[data-fit]', doFit);
  each('[data-arrange]', doArrange);
  try { settle(); doLinks(); } catch (e) { errors.push('drawing the lines failed: ' + e.message); }
  try { readSteps(); show(); } catch (e) { errors.push('reading the steps failed: ' + e.message); }
  D.documentElement.dataset.igReady = '1';
});
})();
