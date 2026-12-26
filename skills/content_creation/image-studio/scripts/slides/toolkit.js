/* slide-studio toolkit (shared with infographic-studio). st.py places it in the finished page.
   It turns short data-* tags into SVG, sized in real pixels from the element's own box.
   Every part has a class (ig-bar, ig-label, ig-value, ig-line ...) so page CSS can restyle it.
   Usage of each tag: references/slides_toolkit.md */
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
    iconSvg(name, look, { width: '1em', height: '1em', 'aria-hidden': 'true' }, el);
    if (getComputedStyle(el).display === 'inline') el.style.display = 'inline-block';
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

/* ---------- charts ---------- */
function parse(el) {
  const raw = el.dataset.values; need(raw, 'data-values is empty');
  return raw.split(/\s*[|\n]\s*/).filter(Boolean).map(s => {
    s = s.trim(); const hi = /\*$/.test(s); s = s.replace(/\s*\*$/, '');
    if (/^-?[\d,]*\.?\d+(\s+-?[\d,]*\.?\d+)+$/.test(s)) s = ': ' + s;
    let m = s.match(/^(.*?):\s*((?:-?[\d,]*\.?\d+\s*)+)$/);
    const N = t => { const v = Number(t.replace(/,/g, '')); need(!isNaN(v), `"${t}" is not a number`); return v; };
    if (m) return { label: m[1], v: m[2].trim().split(/\s+/).map(N), hi };
    m = s.match(/^(.*?)\s*((?:\s-?[\d,]*\.?\d+)+|^-?[\d,]*\.?\d+)$/);
    need(m, `cannot read "${s}". Write "Label 12" or "Label: 12 15 18", split items with |`);
    const v = m[2].trim().split(/\s+/).map(N);
    return { label: m[1].trim(), v, hi, loose: true };
  });
}
/* "Room 12 40": without a colon only the last number is the value */
const single = rows => rows.forEach(r => { if (r.loose && r.v.length > 1) { r.label += ' ' + r.v.slice(0, -1).join(' '); r.v = r.v.slice(-1); } });
function kit(el) {
  const o = el.dataset, cs = getComputedStyle(el);
  const pad = parseFloat(cs.paddingLeft) + parseFloat(cs.paddingRight);
  const W = el.clientWidth - pad; need(W > 40, 'the chart has no width; give it one in CSS');
  const H = el.clientHeight - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom);
  el.textContent = '';
  const fs = parseFloat(cs.fontSize);
  const svg = S('svg', { class: 'ig-chart ig-' + o.chart, role: 'img', width: W, style: 'display:block;overflow:visible' }, el);
  const compact = o.compact != null ? { notation: 'compact', maximumFractionDigits: 1 } : {};
  const dec = o.decimals != null ? { minimumFractionDigits: +o.decimals, maximumFractionDigits: +o.decimals } : {};
  const nf = new Intl.NumberFormat(o.locale || 'en', { maximumFractionDigits: 2, ...compact, ...dec });
  const unit = o.unit ? (/^[a-z]{2,}/i.test(o.unit) ? ' ' + o.unit : o.unit) : '';
  const fmt = v => (v < 0 ? '−' : '') + (o.prefix || '') + nf.format(Math.abs(v)) + unit;
  const T = (s, x, y, cls, anchor = 'start', at = {}, p = svg) => S('text', { x, y, class: cls, 'text-anchor': anchor, fill: 'currentColor', ...at }, p, s);
  const probe = T('', 0, 0, '', 'start', { style: 'white-space:pre' }); 
  const tw = (s, cls = 'ig-label') => { probe.setAttribute('class', cls); probe.textContent = s; const w = probe.getComputedTextLength(); probe.textContent = ''; return w; };
  const size = h => { probe.remove(); svg.setAttribute('height', R(h)); svg.setAttribute('viewBox', `0 0 ${R(W)} ${R(h)}`); };
  const wrap = (s, w, cls = 'ig-label') => { const out = []; let l = ''; for (const x of s.split(' ')) { const t = l ? l + ' ' + x : x; if (l && tw(t, cls) > w) { out.push(l); l = x; } else l = t; } out.push(l); return out; };
  const lines = (arr, x, y, cls, anchor, at) => arr.map((s, i) => T(s, x, y + i * fs * 1.15, cls, anchor, at));
  const anyHi = rows => rows.some(r => r.hi);
  const colour = (rows, i) => rows[i].hi ? 'var(--accent, currentColor)' : anyHi(rows) ? 'var(--mute, color-mix(in srgb, currentColor 32%, transparent))' : 'var(--c1, var(--accent, currentColor))';
  const many = (rows, i) => anyHi(rows) ? colour(rows, i) : `var(--c${i + 1}, color-mix(in srgb, var(--accent, currentColor) ${Math.max(18, 100 - i * 22)}%, transparent))`;
  const tint = (rows, i) => {                 // like many, but quiet parts still differ from each other
    if (!anyHi(rows) || rows[i].hi) return many(rows, i);
    const q = rows.map((x, j) => j).filter(j => !rows[j].hi), n = q.indexOf(i);
    return `color-mix(in srgb, var(--mute, color-mix(in srgb, currentColor 40%, transparent)) ${R(100 - n * 60 / Math.max(3, q.length))}%, ${bg})`;
  };
  const bg = backdrop(el), inkOn = shape => pick(getComputedStyle(shape).fill, [cs.color, bg, '#fff', '#111'], bg);
  const rnd = Math.max(0, +(o.round || 0));
  return { el, o, W, H, fs, svg, fmt, T, tw, size, wrap, lines, colour, many, tint, bg, inkOn, anyHi, rnd };
}
/* solid colour behind an element, and the first readable text colour for a shape */
function backdrop(el) { for (; el; el = el.parentElement) { const c = getComputedStyle(el).backgroundColor; if (!/^(transparent|rgba\(.*, 0\))$/.test(c)) return c; } return '#fff'; }
const pen = D.createElement('canvas').getContext('2d', { willReadFrequently: true });
function lum(...cs) { pen.clearRect(0, 0, 1, 1); cs.forEach(c => { pen.fillStyle = c; pen.fillRect(0, 0, 1, 1); }); const f = [...pen.getImageData(0, 0, 1, 1).data].slice(0, 3).map(v => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }); return .2126 * f[0] + .7152 * f[1] + .0722 * f[2]; }
function pick(fill, list, bg) { const b = lum(bg, fill), q = list.map(c => { const l = lum(bg, c); return (Math.max(l, b) + .05) / (Math.min(l, b) + .05); }), i = q.findIndex(x => x >= 4.5); return list[i < 0 ? q.indexOf(Math.max(...q)) : i]; }
/* push labels apart along one axis, keeping order and staying inside lo..hi */
function spread(ps, gap, lo, hi) {
  const a = ps.map((p, i) => ({ p, i })).sort((x, y) => x.p - y.p);
  for (let k = 0; k < 60; k++) for (let i = 1; i < a.length; i++) { const d = gap - (a[i].p - a[i - 1].p); if (d > 0) { a[i].p += d / 2; a[i - 1].p -= d / 2; } }
  if (a.length) { let s = Math.max(0, lo - a[0].p); a.forEach(x => (x.p += s)); s = Math.max(0, a[a.length - 1].p - hi); a.forEach(x => (x.p -= s)); }
  const out = []; a.forEach(x => (out[x.i] = x.p)); return out;
}
const monotone = p => {                    // smooth line that never overshoots the data
  const n = p.length; if (n < 3) return 'M' + p.map(q => q.map(R).join(' ')).join('L');
  const s = [], m = []; for (let i = 0; i < n - 1; i++) s.push((p[i + 1][1] - p[i][1]) / (p[i + 1][0] - p[i][0]));
  m[0] = s[0]; m[n - 1] = s[n - 2]; for (let i = 1; i < n - 1; i++) m[i] = s[i - 1] * s[i] <= 0 ? 0 : 2 / (1 / s[i - 1] + 1 / s[i]);
  let d = `M${R(p[0][0])} ${R(p[0][1])}`;
  for (let i = 0; i < n - 1; i++) { const h = (p[i + 1][0] - p[i][0]) / 3; d += `C${R(p[i][0] + h)} ${R(p[i][1] + m[i] * h)} ${R(p[i + 1][0] - h)} ${R(p[i + 1][1] - m[i + 1] * h)} ${R(p[i + 1][0])} ${R(p[i + 1][1])}`; }
  return d;
};
/* largest remainder: whole cells that always add up to total */
function apportion(vs, total) {
  const sum = vs.reduce((a, b) => a + b, 0), q = vs.map(v => v / sum * total), f = q.map(Math.floor);
  let left = total - f.reduce((a, b) => a + b, 0);
  q.map((x, i) => [x - f[i], i]).sort((a, b) => b[0] - a[0]).slice(0, left).forEach(x => f[x[1]]++);
  return f;
}
const cats = el => (el.dataset.labels || '').split(el.dataset.labels && el.dataset.labels.includes('|') ? /\s*\|\s*/ : /\s+/).filter(Boolean);

const charts = {
  bar(el) {
    const k = kit(el), { W, fs, fmt, T, tw, svg, o } = k, rows = parse(el); single(rows);
    const above = o.place === 'above';
    const lw = above ? 0 : Math.min(W * .45, Math.max(...rows.map(r => tw(r.label))));
    const gap = above || !lw ? 0 : fs * .7;
    const hi = Math.max(0, ...rows.map(r => r.v[0]), +(o.max || 0)), lo = Math.min(0, ...rows.map(r => r.v[0]));
    const vw = Math.max(...rows.map(r => tw(fmt(r.v[0]), 'ig-value'))) + fs * .45;
    const x0 = lw + gap + (lo < 0 ? vw : 0), span = W - x0 - vw, sc = span / (hi - lo || 1), zero = x0 - lo * sc;
    need(span > 30, 'no room for bars; widen the chart, shorten the labels or use data-place="above"');
    const step = k.H > rows.length * fs * 1.2 ? k.H / rows.length : fs * (above ? 3 : 2.2);
    const th = Math.min(step * .94, +(o.thick || (above ? step - fs * 1.75 : step * .66)));
    rows.forEach((r, i) => {
      const y = i * step, v = r.v[0], by = above ? y + fs * 1.35 : y + (step - th) / 2, x = v < 0 ? zero + v * sc : zero;
      const g = S('g', { class: 'ig-row' + (r.hi ? ' ig-hi' : '') }, svg), mid = by + th / 2 + fs * .35;
      S('rect', { x, y: by, width: Math.max(Math.abs(v) * sc, v ? 1 : 0), height: th, rx: k.rnd, class: 'ig-bar', fill: k.colour(rows, i) }, g);
      if (above) T(r.label, x0, y + fs, 'ig-label', 'start', {}, g);
      else { const ls = k.wrap(r.label, lw + 1); ls.forEach((s, j) => T(s, lw, mid + (j - (ls.length - 1) / 2) * fs * 1.1, 'ig-label', 'end', {}, g)); }
      T(fmt(v), v < 0 ? x - fs * .4 : x + v * sc + fs * .4, mid, 'ig-value', v < 0 ? 'end' : 'start', {}, g);
    });
    if (lo < 0) S('line', { x1: zero, x2: zero, y1: 0, y2: step * rows.length, class: 'ig-axis', stroke: 'currentColor' }, svg);
    k.size(step * rows.length);
  },
  column(el) {
    const k = kit(el), { W, fs, fmt, T, tw, svg, o } = k, rows = parse(el); single(rows);
    const H = k.H > fs * 6 ? k.H : W * .5, step = W / rows.length, th = Math.min(step * .96, +(o.thick || step * .7));
    const labs = rows.map(r => k.wrap(r.label, step * .96)), lh = Math.max(...labs.map(l => l.length)) * fs * 1.15 + fs * .5;
    const hi = Math.max(0, ...rows.map(r => r.v[0]), +(o.max || 0)), lo = Math.min(0, ...rows.map(r => r.v[0]));
    const top = fs * 1.5, bot = H - lh - (lo < 0 ? fs * 1.4 : 0), sc = (bot - top) / (hi - lo || 1), zero = top + hi * sc;
    rows.forEach((r, i) => {
      const v = r.v[0], cx = step * (i + .5), y = v < 0 ? zero : zero - v * sc, g = S('g', { class: 'ig-row' + (r.hi ? ' ig-hi' : '') }, svg);
      S('rect', { x: cx - th / 2, y, width: th, height: Math.max(Math.abs(v) * sc, v ? 1 : 0), rx: k.rnd, class: 'ig-bar', fill: k.colour(rows, i) }, g);
      if (!(o.only === 'hi' && !r.hi)) T(fmt(v), cx, v < 0 ? y - v * sc + fs * 1.05 : y - fs * .4, 'ig-value', 'middle', {}, g);
      labs[i].forEach((s, j) => T(s, cx, H - lh + fs * 1.35 + j * fs * 1.15, 'ig-label', 'middle', {}, g));
    });
    S('line', { x1: 0, x2: W, y1: zero, y2: zero, class: 'ig-axis', stroke: 'currentColor' }, svg);
    k.size(H);
  },
  line(el, area) {
    const k = kit(el), { W, fs, fmt, T, tw, svg, o } = k, rows = parse(el), xs = cats(el), H = k.H > fs * 6 ? k.H : W * .5;
    if (rows.length === 1 && !rows[0].label.trim()) rows[0].label = '';
    const n = Math.max(...rows.map(r => r.v.length)); need(n > 1, 'a line needs two or more numbers: "Name: 3 5 9"');
    need(!xs.length || xs.length === n, `data-labels has ${xs.length} labels for ${n} points (split labels that contain spaces with |)`);
    const V = rows.flatMap(r => r.v), min0 = Math.min(...V);
    const lo = o.min != null ? +o.min : area ? Math.min(0, min0) : min0 >= 0 ? 0 : min0, hi = Math.max(...V, +(o.max || -Infinity));
    need(!area || lo <= 0, 'an area chart starts at zero; use data-chart="line" for a cut axis');
    need(lo <= min0, 'data-min is higher than the lowest value');
    const ends = rows.map(r => (r.label && rows.length > 1 ? r.label + ' ' : '') + fmt(r.v[r.v.length - 1]));
    const rw = Math.max(...ends.map(e => tw(e, 'ig-value'))) + fs * .8, top = fs * 1.4, bot = H - (xs.length ? fs * 1.9 : fs * .4);
    const l0 = Math.max(xs.length ? tw(xs[0]) / 2 : 0, o.start != null ? Math.max(...rows.map(r => tw(fmt(r.v[0]), 'ig-value'))) + fs * .6 : 0, 6);
    const X = i => l0 + i * (W - rw - l0) / (n - 1), Y = v => bot - (v - lo) / (hi - lo || 1) * (bot - top);
    for (const g of (o.guides || '').split(/[\s|]+/).filter(Boolean).map(Number)) {
      S('line', { x1: l0, x2: X(n - 1), y1: Y(g), y2: Y(g), class: 'ig-guide', stroke: 'currentColor', 'stroke-opacity': .22 }, svg);
      T(fmt(g), l0, Y(g) - fs * .3, 'ig-label ig-guide-label');
    }
    const sy = spread(rows.map(r => Y(r.v[0])), fs * 1.15, fs * .6, bot), ey = spread(rows.map(r => Y(r.v[r.v.length - 1])), fs * 1.15, fs * .6, bot);
    rows.map((r, i) => i).sort((a, b) => rows[a].hi - rows[b].hi).forEach(i => {
      const r = rows[i], c = rows.length > 1 ? k.many(rows, i) : 'var(--accent, currentColor)', p = r.v.map((v, j) => [X(j), Y(v)]);
      const d = o.smooth != null ? monotone(p) : 'M' + p.map(q => q.map(R).join(' ')).join('L');
      if (area) S('path', { d: d + `L${R(p[p.length - 1][0])} ${R(Y(0))}L${R(p[0][0])} ${R(Y(0))}Z`, class: 'ig-area', fill: c, 'fill-opacity': rows.length > 1 ? .55 : .85 }, svg);
      S('path', { d, class: 'ig-line', fill: 'none', stroke: c, 'stroke-width': r.hi || rows.length === 1 ? fs * .2 : fs * .12, 'stroke-linejoin': 'round', 'stroke-linecap': 'round' }, svg);
      const e = p[p.length - 1]; S('circle', { cx: e[0], cy: e[1], r: fs * .26, class: 'ig-dot', fill: c }, svg);
      T(ends[i], e[0] + fs * .55, ey[i] + fs * .35, 'ig-value' + (r.hi ? ' ig-hi' : ''), 'start', rows.length > 1 && !(k.anyHi(rows) && !r.hi) ? { fill: `var(--c${i + 1}-text, currentColor)` } : {});
      if (o.start != null) T(fmt(r.v[0]), p[0][0] - fs * .5, sy[i] + fs * .35, 'ig-value', 'end');
    });
    if (xs.length) { let last = -1e9; const wLast = tw(xs[n - 1]); xs.forEach((s, i) => { const w = tw(s), x = X(i); if (i !== n - 1 && (x - w / 2 < last + fs * .6 || x + w / 2 > X(n - 1) - wLast / 2 - fs * .6)) return; T(s, x, H - fs * .35, 'ig-label', 'middle'); last = x + w / 2; }); }
    S('line', { x1: l0, x2: X(n - 1), y1: bot, y2: bot, class: 'ig-axis', stroke: 'currentColor', 'stroke-opacity': .4 }, svg);
    if (lo !== 0 && min0 >= 0) el.dataset.cut = lo;   // audit reports an axis that does not start at zero
    k.size(H);
  },
  area(el) { charts.line(el, true); },
  slope(el) {
    const k = kit(el), { W, fs, fmt, T, tw, svg, o } = k, rows = parse(el), h = cats(el), H = k.H > fs * 6 ? k.H : W * .9;
    rows.forEach(r => need(r.v.length === 2, `slope needs two numbers for "${r.label}"`));
    const V = rows.flatMap(r => r.v), lo = Math.min(...V), hi = Math.max(...V), top = h.length ? fs * 2.4 : fs, bot = H - fs;
    const Y = v => bot - (v - lo) / (hi - lo || 1) * (bot - top), L = rows.map(r => fmt(r.v[0])), Rr = rows.map(r => fmt(r.v[1]) + '  ' + r.label);
    const xl = Math.max(...L.map(s => tw(s, 'ig-value'))) + fs * .7, xr = W - Math.max(...Rr.map(s => tw(s, 'ig-value'))) - fs * .7;
    need(xr - xl > 40, 'no room between the two sides; shorten labels or widen the chart');
    const yl = spread(rows.map(r => Y(r.v[0])), fs * 1.15, top, bot), yr = spread(rows.map(r => Y(r.v[1])), fs * 1.15, top, bot);
    rows.map((r, i) => i).sort((a, b) => rows[a].hi - rows[b].hi).forEach(i => {
      const r = rows[i], c = k.many(rows, i), g = S('g', { class: 'ig-row' + (r.hi ? ' ig-hi' : '') }, svg);
      S('line', { x1: xl, x2: xr, y1: Y(r.v[0]), y2: Y(r.v[1]), class: 'ig-line', stroke: c, 'stroke-width': r.hi ? fs * .22 : fs * .13, 'stroke-linecap': 'round' }, g);
      [[xl, r.v[0]], [xr, r.v[1]]].forEach(([x, v]) => S('circle', { cx: x, cy: Y(v), r: fs * .27, class: 'ig-dot', fill: c }, g));
      T(L[i], xl - fs * .55, yl[i] + fs * .35, 'ig-value', 'end', {}, g); T(Rr[i], xr + fs * .55, yr[i] + fs * .35, 'ig-value', 'start', { style: 'white-space:pre' }, g);
    });
    if (h.length === 2) { T(h[0], xl, fs, 'ig-label', 'middle'); T(h[1], xr, fs, 'ig-label', 'middle'); }
    k.size(H);
  },
  dumbbell(el) {
    const k = kit(el), { W, fs, fmt, T, tw, svg, o } = k, rows = parse(el), h = cats(el);
    rows.forEach(r => need(r.v.length === 2, `dumbbell needs two numbers for "${r.label}"`));
    const V = rows.flatMap(r => r.v), lo = o.min != null ? +o.min : Math.min(0, ...V), hi = Math.max(...V, +(o.max || -Infinity));
    const lw = Math.max(...rows.map(r => tw(r.label))) + fs, vw = Math.max(...V.map(v => tw(fmt(v), 'ig-value'))) + fs * .8, top = h.length ? fs * 1.8 : 0;
    const step = k.H > rows.length * fs * 1.5 ? (k.H - top) / rows.length : fs * 2.3, X = v => lw + vw + (v - lo) / (hi - lo || 1) * (W - lw - vw * 2);
    need(W - lw - vw * 2 > 40, 'no room; shorten labels or widen the chart');
    rows.forEach((r, i) => {
      const y = top + step * (i + .5), [a, b] = r.v, g = S('g', { class: 'ig-row' + (r.hi ? ' ig-hi' : '') }, svg), left = Math.min(a, b);
      T(r.label, 0, y + fs * .35, 'ig-label', 'start', {}, g);
      S('line', { x1: X(a), x2: X(b), y1: y, y2: y, class: 'ig-line', stroke: k.colour(rows, i), 'stroke-width': fs * .28, 'stroke-opacity': .45 }, g);
      S('circle', { cx: X(a), cy: y, r: fs * .42, class: 'ig-dot ig-from', fill: 'var(--c2, var(--mute, currentColor))' }, g);
      S('circle', { cx: X(b), cy: y, r: fs * .42, class: 'ig-dot ig-to', fill: 'var(--c1, var(--accent, currentColor))' }, g);
      [a, b].forEach(v => T(fmt(v), X(v) + (v === left ? -1 : 1) * fs * .75, y + fs * .35, 'ig-value', v === left ? 'end' : 'start', {}, g));
      if (!i && h.length === 2) { const xs = spread([X(a), X(b)], (tw(h[0]) + tw(h[1])) / 2 + fs, 0, W); h.forEach((s, j) => T(s, xs[j], fs, 'ig-label', 'middle')); }
    });
    k.size(top + step * rows.length);
  },
  stack(el) {
    const k = kit(el), { W, fs, fmt, T, tw, svg, o } = k; let rows = parse(el), keys = cats(el), multi = keys.length > 0;
    if (!multi) { single(rows); keys = rows.map(r => r.label); }
    const hiKey = multi ? -1 : rows.findIndex(r => r.hi), data = multi ? rows : [{ label: '', v: rows.map(r => r.v[0]) }];
    data.forEach(d => { need(d.v.length === keys.length, `"${d.label}" has ${d.v.length} numbers for ${keys.length} labels`); need(d.v.every(v => v >= 0), 'stack cannot show negative values'); });
    const keyRows = keys.map((s, i) => ({ hi: i === hiKey })), col = i => k.tint(keyRows, i);
    const most = o.share != null || !multi ? null : Math.max(...data.map(d => d.v.reduce((a, b) => a + b, 0)));
    let kx = 0, ky = fs, y = 0; const all1 = rows.reduce((a, r) => a + r.v[0], 0), direct = !multi && rows.every(r => tw(r.label) + fs * .3 < r.v[0] / all1 * W);
    if (direct) { let x = 0; rows.forEach(r => { T(r.label, x, ky, 'ig-label'); x += r.v[0] / all1 * W; }); }
    else keys.forEach((s, i) => { const w = fs * 1.2 + tw(s) + fs * 1.2; if (kx + w - fs > W && kx) { kx = 0; ky += fs * 1.5; } S('rect', { x: kx, y: ky - fs * .8, width: fs * .85, height: fs * .85, rx: Math.min(k.rnd, fs * .4), class: 'ig-key', fill: col(i) }, svg); T(s, kx + fs * 1.2, ky, 'ig-label'); kx += w; });
    y = ky + fs * .8;
    const lw = multi ? Math.max(...data.map(d => tw(d.label))) + fs * .7 : 0, th = +(o.thick || (k.H > y + data.length * fs * 2 ? (k.H - y) / data.length * .82 : fs * 2.4)), step = data.length > 1 ? th / .82 : th;
    data.forEach(d => {
      const sum = d.v.reduce((a, b) => a + b, 0), sc = (W - lw) / (most || sum); let x = lw;
      if (multi) T(d.label, lw - fs * .7, y + th / 2 + fs * .35, 'ig-label', 'end');
      d.v.forEach((v, i) => { const w = v * sc; if (!v) return; const bar = S('rect', { x, y, width: Math.max(w - (i < d.v.length - 1 ? 2 : 0), .5), height: th, class: 'ig-bar', fill: col(i) }, svg);
        const s = fmt(v); if (tw(s, 'ig-value') + fs * .6 < w) T(s, x + w / 2, y + th / 2 + fs * .35, 'ig-value', 'middle', { fill: k.inkOn(bar) });
        else (el._hidden = el._hidden || []).push(`${keys[i]} ${s}`); x += w; });
      y += step;
    });
    if (el._hidden) el.dataset.hidden = el._hidden.join(', ');
    k.size(y);
  },
  donut(el) {
    const k = kit(el), { W, fs, fmt, T, tw, wrap, svg, o } = k, rows = parse(el); single(rows);
    need(rows.every(r => r.v[0] >= 0), 'donut cannot show negative values');
    const sum = rows.reduce((a, r) => a + r.v[0], 0), txt = rows.map(r => [...wrap(r.label, W * .24), fmt(r.v[0])]);
    const lw = Math.max(...txt.flat().map(s => tw(s, 'ig-value'))) + fs, H = k.H > fs * 6 ? k.H : W * .62;
    const r1 = Math.min(H / 2 - fs * 1.9, W / 2 - lw - fs * .4), r0 = r1 * (o.hole != null ? +o.hole : .6), cx = W / 2, cy = H / 2;
    need(r1 > fs * 1.5, 'no room for the ring; widen the chart or shorten labels');
    let a = +(o.from || 0); const pos = [];
    rows.forEach((r, i) => { const b = a + r.v[0] / sum * 360; S('path', { d: arcPath(cx, cy, r0, r1, a, b), class: 'ig-slice' + (r.hi ? ' ig-hi' : ''), fill: k.tint(rows, i), stroke: k.bg, 'stroke-width': 3 }, svg); const m = (a + b) / 2; pos.push({ m, right: Math.sin(m * Math.PI / 180) >= 0, p: polar(cx, cy, r1 + fs * 1.05, m) }); a = b; });
    for (const side of [true, false]) { const ix = pos.map((p, i) => i).filter(i => pos[i].right === side); const ys = spread(ix.map(i => pos[i].p[1]), fs * 1.15 * Math.max(...txt.map(t => t.length)) + fs * .3, fs * 1.2, H - fs * 1.2);
      ix.forEach((i, j) => { const t = txt[i], x = pos[i].p[0], y = ys[j] - (t.length - 1) * fs * .575 + fs * .35; t.forEach((s, q) => T(s, x, y + q * fs * 1.15, q === t.length - 1 ? 'ig-value' : 'ig-label', side ? 'start' : 'end')); }); }
    if (o.center) { const c = o.center.split('|'), g = S('g', { class: 'ig-center' }, svg); c.forEach((s, i) => T(s.trim(), cx, cy + (i ? r0 * .16 + i * fs * 1.15 : r0 * .1), i ? 'ig-label' : 'ig-big', 'middle', i ? {} : { style: `font-size:${R(Math.min(r0 * .62, r0 * 1.5 / Math.max(1, s.trim().length) * 1.7))}px` }, g)); }
    k.size(H);
  },
  waffle(el) {
    const k = kit(el), { W, fs, fmt, T, tw, svg, o } = k, rows = parse(el); single(rows);
    const cols = +(o.cols || 10), total = +(o.cells || 100), n = apportion(rows.map(r => r.v[0]), total), rws = Math.ceil(total / cols);
    const cell = Math.min(W / cols, k.H > fs * 6 ? k.H / rws : 1e9), gap = +(o.gap || cell * .14); let c = 0;
    rows.forEach((r, i) => { for (let j = 0; j < n[i]; j++, c++) { const x = c % cols * cell, y = Math.floor(c / cols) * cell, s = cell - gap;
      if (o.icon) { const v = iconSvg(o.icon, o.look || 'fill', { x, y, width: s, height: s }, svg); v.style.color = k.tint(rows, i); } else S('rect', { x, y, width: s, height: s, rx: k.rnd, class: 'ig-cell', fill: k.tint(rows, i) }, svg); } });
    k.size(rws * cell - gap);
  },
  icons(el) {                              // "7/10" or rows "Cars 12 | Bikes 5" with data-per
    const k = kit(el), { W, fs, fmt, T, tw, svg, o } = k; need(o.icon, 'icons needs data-icon'); const m = el.dataset.values.match(/^\s*([\d.]+)\s*(?:\/|of)\s*(\d+)\s*$/i);
    let id = 0; const uid = 'igc' + (kit.n = (kit.n || 0) + 1);
    const put = (x, y, s, part, on, off) => { if (part < 1 && off) iconSvg(o.icon, o.look || 'fill', { x, y, width: s, height: s, class: 'ig-icon ig-off', style: `color:${off}` }, svg);
      if (part > 0) { const v = iconSvg(o.icon, o.look || 'fill', { x, y, width: s, height: s, class: 'ig-icon ig-on', style: `color:${on}` }, svg); if (part < 1) { const q = `${uid}-${id++}`; const cp = S('clipPath', { id: q }, svg); S('rect', { x: 0, y: 0, width: 256 * part, height: 256 }, cp); const g = S('g', { 'clip-path': `url(#${q})` }); g.append(...v.childNodes); v.append(g); } } };
    const off = 'var(--mute, color-mix(in srgb, currentColor 20%, transparent))';
    if (m) { const v = +m[1], n = +m[2], cols = +(o.cols || Math.min(n, 10)), s = Math.min(W / cols, k.H > fs * 3 ? k.H / Math.ceil(n / cols) : 1e9); need(v <= n, 'the first number is larger than the second');
      for (let i = 0; i < n; i++) put(i % cols * s, Math.floor(i / cols) * s, s * .9, Math.max(0, Math.min(1, v - i)), 'var(--accent, currentColor)', off); k.size(Math.ceil(n / cols) * s); return; }
    const rows = parse(el); single(rows); const per = +(o.per || 1), lw = Math.max(...rows.map(r => tw(r.label))) + fs * .8, vw = Math.max(...rows.map(r => tw(fmt(r.v[0]), 'ig-value'))) + fs * .6, most = Math.max(...rows.map(r => Math.ceil(r.v[0] / per)));
    need(most <= 60, `that is ${most} icons in one row; raise data-per`);
    const step = k.H > rows.length * fs * 1.5 ? k.H / rows.length : 1e9, s = Math.min((W - lw - vw) / most, step * .9, fs * 3); need(s > 6, 'icons are too small; raise data-per');
    const st = Math.min(step, s * 1.25); rows.forEach((r, i) => { const y = i * st, q = r.v[0] / per; T(r.label, 0, y + s / 2 + fs * .35, 'ig-label'); for (let j = 0; j < q; j++) put(lw + j * s, y, s * .9, Math.min(1, q - j), k.colour(rows, i)); T(fmt(r.v[0]), lw + Math.ceil(q) * s + fs * .3, y + s / 2 + fs * .35, 'ig-value'); }); k.size(rows.length * st);
  },
  bubbles(el) {                            // area is proportional to value
    const k = kit(el), { W, fs, fmt, T, tw, svg, o } = k, rows = parse(el); single(rows); need(rows.every(r => r.v[0] >= 0), 'bubbles cannot show negative values');
    const q = rows.map(r => Math.sqrt(r.v[0])), gap = fs * .8, labs = rows.map(r => k.wrap(r.label, W / rows.length * .95)), lh = Math.max(...labs.map(l => l.length)) * fs * 1.15 + fs * 1.8;
    const wid = f => q.map((x, i) => Math.max(2 * x * f, tw(fmt(rows[i].v[0]), 'ig-value'), ...labs[i].map(s => tw(s)))); let f = 1e9 / Math.max(...q);
    const H = k.H > fs * 6 ? k.H : 0, sum = a => a.reduce((x, y) => x + y, 0) + gap * (rows.length - 1); let a = 0, b = W / Math.max(...q); for (let i = 0; i < 40; i++) { f = (a + b) / 2; if (sum(wid(f)) > W || (H && 2 * Math.max(...q) * f + lh > H)) b = f; else a = f; } f = a;
    need(f * Math.max(...q) > 8, 'no room; shorten labels or widen the chart');
    const w = wid(f), big = 2 * Math.max(...q) * f, extra = (W - sum(w)) / Math.max(1, rows.length - 1); let x = 0;
    rows.forEach((r, i) => { const cx = x + w[i] / 2, rad = q[i] * f; S('circle', { cx, cy: big - rad, r: rad, class: 'ig-bubble' + (r.hi ? ' ig-hi' : ''), fill: k.colour(rows, i) }, svg); T(fmt(r.v[0]), cx, big + fs * 1.4, 'ig-value', 'middle'); k.lines(labs[i], cx, big + fs * 2.6, 'ig-label', 'middle'); x += w[i] + gap + extra; });
    k.size(big + lh);
  },
  flow(el) {                               // "Coal > Power 40 | Power > Homes 25"
    const k = kit(el), { W, fs, fmt, T, tw, svg, o } = k, H = k.H > fs * 6 ? k.H : W * .6, N = new Map();
    const node = s => { if (!N.has(s)) N.set(s, { name: s, i: [], o: [], d: 0 }); return N.get(s); };
    const rows = parse(el); single(rows); const links = rows.map(r => { const p = r.label.split(/\s*(?:->|→|>)\s*/); need(p.length === 2, `write flows as "From > To 12", not "${r.label}"`); need(r.v[0] > 0, 'a flow must be larger than zero'); const l = { a: node(p[0]), b: node(p[1]), v: r.v[0], hi: r.hi }; l.a.o.push(l); l.b.i.push(l); return l; });
    const nodes = [...N.values()]; for (let r = 0; r <= nodes.length; r++) { let ch = 0; links.forEach(l => { if (l.b.d < l.a.d + 1) { l.b.d = l.a.d + 1; ch = 1; } }); need(!(ch && r === nodes.length), 'the flow runs in a circle; a flow chart cannot show that'); if (!ch) break; }
    const depth = Math.max(...nodes.map(n => n.d)); nodes.forEach(n => { if (!n.o.length) n.d = depth; n.v = Math.max(n.i.reduce((a, l) => a + l.v, 0), n.o.reduce((a, l) => a + l.v, 0)); });
    const cols = Array.from({ length: depth + 1 }, (_, d) => nodes.filter(n => n.d === d)), nw = +(o.thick || fs * .7), gapY = fs * 1.5;
    const sc = Math.min(...cols.map(c => (H - gapY * (c.length - 1)) / c.reduce((a, n) => a + n.v, 0))); need(sc > 0, 'no height for the flow; make the chart taller');
    const name = n => `${n.name}  ${fmt(n.v)}`, lw = Math.max(...cols[0].map(n => tw(name(n), 'ig-label'))) + fs * .6, rw = Math.max(...cols[depth].map(n => tw(name(n), 'ig-label'))) + fs * .6;
    const X = d => lw + d / depth * (W - lw - rw - nw); need(X(1) - X(0) > nw * 3, 'no room; shorten the names or widen the chart');
    cols.forEach((c, d) => { if (d) c.sort((p, q) => { const b = n => n.i.reduce((a, l) => a + (l.a.y + l.a.v * sc / 2) * l.v, 0) / (n.i.reduce((a, l) => a + l.v, 0) || 1); return b(p) - b(q); }); const h = c.reduce((a, n) => a + n.v * sc, 0) + gapY * (c.length - 1); let y = (H - h) / 2; c.forEach(n => { n.y = y; y += n.v * sc + gapY; }); });
    nodes.forEach(n => { n.o.sort((p, q) => p.b.y - q.b.y); n.i.sort((p, q) => p.a.y - q.a.y); let y = n.y; n.o.forEach(l => { l.y0 = y; y += l.v * sc; }); y = n.y; n.i.forEach(l => { l.y1 = y; y += l.v * sc; }); });
    const any = links.some(l => l.hi); links.sort((a, b) => a.hi - b.hi).forEach(l => { const x0 = X(l.a.d) + nw, x1 = X(l.b.d), m = (x0 + x1) / 2, h = l.v * sc; S('path', { d: `M${R(x0)} ${R(l.y0)}C${R(m)} ${R(l.y0)} ${R(m)} ${R(l.y1)} ${R(x1)} ${R(l.y1)}v${R(h)}C${R(m)} ${R(l.y1 + h)} ${R(m)} ${R(l.y0 + h)} ${R(x0)} ${R(l.y0 + h)}Z`, class: 'ig-flow' + (l.hi ? ' ig-hi' : ''), fill: l.hi ? 'var(--accent, currentColor)' : `var(--c${cols[0].includes(l.a) && !any ? cols[0].indexOf(l.a) + 1 : 9}, var(--mute, currentColor))`, 'fill-opacity': l.hi ? .85 : .38 }, svg); });
    nodes.forEach(n => { const x = X(n.d), last = n.d === depth, first = n.d === 0, y = n.y + n.v * sc / 2 + fs * .35; S('rect', { x, y: n.y, width: nw, height: Math.max(n.v * sc, 1), class: 'ig-node', fill: 'currentColor' }, svg); const at = { style: 'white-space:pre' }; if (first) T(name(n), x - fs * .5, y, 'ig-label', 'end', at); else if (last) T(name(n), x + nw + fs * .5, y, 'ig-label', 'start', at); else T(name(n), x + nw / 2, n.y - fs * .4, 'ig-label', 'middle', at); });
    svg.setAttribute('data-inset', '1'); k.size(H);
  }
};

/* ---------- layout helpers ---------- */
function doScale(el) {                     // children with data-at sit at their true place on a scale
  const [a, b] = nums(el.dataset.scale), y = el.dataset.dir === 'y'; need(b !== a && !isNaN(b), 'data-scale needs "from to"');
  if (getComputedStyle(el).position === 'static') el.style.position = 'relative';
  all('[data-at]', el).forEach(c => { const v = +c.dataset.at; need(!isNaN(v) && v >= Math.min(a, b) && v <= Math.max(a, b), `data-at="${c.dataset.at}" is outside the scale ${a} to ${b}`); c.style.position = 'absolute'; c.style[y ? 'top' : 'left'] = R((v - a) / (b - a) * 100) + '%'; });
}
function doFit(el) {                       // grow or shrink text until its longest line fills the width
  const room = (el.dataset.fit || '').match(/^(\d+)\s*x\s*(\d+)$/);
  if (room) {                              // "900x300": as big as possible inside this box, wrapping as usual
    const [w, h] = [+room[1], +room[2]], top = +(el.dataset.max || 220); el.style.width = w + 'px'; let lo = 12, hi = top;
    const ok = s => { el.style.fontSize = s + 'px'; return el.scrollHeight <= h + s * .12 && el.scrollWidth <= w + 1; };
    if (!ok(hi)) { for (let i = 0; i < 12; i++) { const m = (lo + hi) / 2; if (ok(m)) lo = m; else hi = m; } el.style.fontSize = Math.floor(lo) + 'px'; }
    return;
  }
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
function doLink(el) {                      // arrow between two elements, measured after layout
  const o = el.dataset, ids = o.link.trim().split(/[\s,>-]+(?=[#.])/); need(ids.length === 2, 'data-link needs "#from #to"');
  const canvas = D.getElementById('canvas'), c = canvas.getBoundingClientRect(), [A, B] = ids.map(q => { const e = D.querySelector(q); need(e, `data-link: nothing matches ${q}`); const r = e.getBoundingClientRect(); return { x: r.left - c.left, y: r.top - c.top, w: r.width, h: r.height }; });
  const mid = r => [r.x + r.w / 2, r.y + r.h / 2], [ax, ay] = mid(A), [bx, by] = mid(B);
  const gx = Math.max(B.x - A.x - A.w, A.x - B.x - B.w), gy = Math.max(B.y - A.y - A.h, A.y - B.y - B.h), horiz = gx >= gy;
  const s0 = o.from || (horiz ? (bx > ax ? 'right' : 'left') : by > ay ? 'bottom' : 'top'), s1 = o.to || (horiz ? (bx > ax ? 'left' : 'right') : by > ay ? 'top' : 'bottom');
  const cs = getComputedStyle(el), sw = parseFloat(cs.strokeWidth) > 1 ? parseFloat(cs.strokeWidth) : 4, gap = +(o.gap || sw * 2), N = { left: [-1, 0], right: [1, 0], top: [0, -1], bottom: [0, 1] };
  need(N[s0] && N[s1], 'data-from and data-to take left, right, top or bottom');
  const at = (r, s, g) => [r.x + r.w / 2 + N[s][0] * (r.w / 2 + g), r.y + r.h / 2 + N[s][1] * (r.h / 2 + g)];
  const hs = o.head === 'none' ? 0 : sw * 3.2, P = at(A, s0, gap), Q0 = at(B, s1, gap), Q = [Q0[0] + N[s1][0] * hs * .8, Q0[1] + N[s1][1] * hs * .8], p = a => a.map(R).join(' ');
  const dist = Math.hypot(Q[0] - P[0], Q[1] - P[1]); let d, dir = N[s1].map(v => -v);
  const curve = o.curve || 'soft';
  if (curve === 'straight') { d = `M${p(P)}L${p(Q)}`; dir = [Q[0] - P[0], Q[1] - P[1]].map(v => v / (dist || 1)); }
  else if (curve === 'arc') { const b = +(o.bend || .25) * dist, mx = (P[0] + Q[0]) / 2 + (P[1] - Q[1]) / dist * -b, my = (P[1] + Q[1]) / 2 + (Q[0] - P[0]) / dist * -b; d = `M${p(P)}Q${p([mx, my])} ${p(Q)}`; const l = Math.hypot(Q[0] - mx, Q[1] - my); dir = [(Q[0] - mx) / l, (Q[1] - my) / l]; }
  else if (curve === 'elbow') { const h0 = N[s0][0] !== 0, h1 = N[s1][0] !== 0; if (h0 && h1) { const m = (P[0] + Q[0]) / 2; d = `M${p(P)}H${R(m)}V${R(Q[1])}H${R(Q[0])}`; } else if (!h0 && !h1) { const m = (P[1] + Q[1]) / 2; d = `M${p(P)}V${R(m)}H${R(Q[0])}V${R(Q[1])}`; } else d = h0 ? `M${p(P)}H${R(Q[0])}V${R(Q[1])}` : `M${p(P)}V${R(Q[1])}H${R(Q[0])}`; }
  else { const t = Math.max(dist * .45, 12); d = `M${p(P)}C${p([P[0] + N[s0][0] * t, P[1] + N[s0][1] * t])} ${p([Q[0] + N[s1][0] * t, Q[1] + N[s1][1] * t])} ${p(Q)}`; }
  const svg = S('svg', { class: 'ig-link', width: canvas.clientWidth, height: canvas.clientHeight, style: 'position:absolute;left:0;top:0;overflow:visible;pointer-events:none' });
  svg.style.color = cs.color; svg.style.zIndex = cs.zIndex; const g = S('g', { class: el.className }, svg);
  S('path', { d, class: 'ig-link-line', fill: 'none', stroke: 'currentColor', 'stroke-width': sw, 'stroke-linecap': 'round', 'stroke-dasharray': o.dash || null }, g);
  if (hs) { const [ux, uy] = dir, t = [Q[0] + ux * hs * .8, Q[1] + uy * hs * .8], b = [t[0] - ux * hs, t[1] - uy * hs], n = [-uy * hs * .5, ux * hs * .5]; S('polygon', { points: [t, [b[0] + n[0], b[1] + n[1]], [b[0] - n[0], b[1] - n[1]]].map(v => v.map(R).join(',')).join(' '), class: 'ig-link-head', fill: 'currentColor' }, g); }
  const own = el.closest('.world') || el.closest('.scene') || canvas, src = el.closest('[data-step],[data-show],[data-focus]');   // slide-studio: the arrow stays in its scene and keeps its step
  if (src && own.contains(src) && src !== own) for (const k of ['step', 'show', 'focus', 'delay', 'fx']) if (src.dataset[k] != null) svg.dataset[k] = src.dataset[k]; if (el.dataset.fx) svg.dataset.fx = el.dataset.fx;
  own.append(svg); el.style.display = 'none';
}

function each(q, fn) {
  all(q).forEach(el => { try { fn(el); } catch (e) { const id = el.id ? '#' + el.id : ''; errors.push(`${q.replace(/[[\]]/g, '')}${el.dataset.chart ? '="' + el.dataset.chart + '"' : ''}${id}: ${e.message}`); } });
}
window.igReady = D.fonts.ready.then(() => Promise.all([...D.fonts].map(f => f.load().catch(() => errors.push('a font file did not load: ' + f.family))))).then(() => {
  for (const kind of ['scatter', 'ring', 'grid']) each(`svg [data-${kind}]`, el => draw.copy(el, kind));
  for (const kind of ['arc', 'wave', 'box']) each(`[data-${kind}]`, el => draw[kind](el));
  { const w = D.createTreeWalker(D.getElementById('canvas') || D.body, NodeFilter.SHOW_TEXT);      // keep a number and its unit on one line
    for (let n; (n = w.nextNode());) if (/\d /.test(n.data) && !n.parentElement.closest('script,style')) n.data = n.data.replace(/(\d) (?=(?:°[CF]|%|[kcmµ]?m|k?g|mg|[kM]?W|kWh|ml|psi|bar|h|s|min|[KMG]B)(?![\w]))/g, '$1\u00a0'); }
  each('[data-icon]:not([data-chart])', doIcon);
  each('[data-fit]', doFit);
  each('[data-chart]', el => { const f = charts[el.dataset.chart]; need(f, `unknown chart. Known: ${Object.keys(charts).join(', ')}`); f(el); });
  each('[data-scale]', doScale);
  each('[data-link]', doLink);
  D.documentElement.dataset.igReady = '1';
});
})();
