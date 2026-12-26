/* screenshot-code-studio: lays out pictures, code, tables and their marks. Part of the finished page. */
(() => {
'use strict';
const D = document, all = (q, r = D) => [...r.querySelectorAll(q)], NS = 'http://www.w3.org/2000/svg';
const errors = window.scErrors = [], info = window.scInfo = [], placed = window.scPlaced = [];
const canvas = D.getElementById('canvas'), short = () => Math.min(canvas.offsetWidth, canvas.offsetHeight);
const make = (tag, cls, css) => { const e = D.createElement(tag); if (cls) e.className = cls; if (css) Object.assign(e.style, css); return e; };
const svg = (tag, at) => { const e = D.createElementNS(NS, tag); for (const k in at) e.setAttribute(k, at[k]); return e; };
const px = v => v.toFixed(1) + 'px', num = (e, name, d) => { const v = parseFloat(getComputedStyle(e).getPropertyValue(name)); return isNaN(v) ? d : v; };
const cx = D.createElement('canvas').getContext('2d', { willReadFrequently: true });
const rgb = s => { cx.canvas.width = cx.canvas.height = 1; cx.fillStyle = s; cx.fillRect(0, 0, 1, 1); return [...cx.getImageData(0, 0, 1, 1).data]; };
const lum = c => { const f = c.slice(0, 3).map(v => (v /= 255) <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4); return .2126 * f[0] + .7152 * f[1] + .0722 * f[2]; };
const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
window.scTools = { rgb, lum, ratio };

/* ---------- size of code so that its longest line fits ---------- */
function fit(box) {
  const code = box.querySelector(':scope > .sc-code'); if (!code) return;
  const top = +(box.dataset.max || 0) || short() * .034, c = getComputedStyle(box);
  // A box without a width of its own shrinks around the code; then the free width up to the margin counts.
  code.style.fontSize = '2px'; const thin = box.clientWidth; code.style.fontSize = '60px'; const loose = box.clientWidth - thin > 4;
  if (loose) { const o = canvas.getBoundingClientRect(), r = box.getBoundingClientRect(), flow = c.position !== 'absolute' && box.parentElement !== canvas, end = flow ? box.parentElement.getBoundingClientRect().right : o.right - Math.min(Math.max(0, r.left - o.left), o.width * .06); box.style.width = px(end - r.left); }
  const wide = box.clientWidth - parseFloat(c.paddingLeft) - parseFloat(c.paddingRight);
  const need = s => { code.style.fontSize = px(s); return Math.max(...all('.sc-side', code).map(p => p.scrollWidth), code.scrollWidth); };
  code.style.width = 'max-content'; const w = need(20) + 1; code.style.width = '';
  let size = Math.min(top, 20 * wide / w);
  code.style.fontSize = px(size);
  lower(box, code, size);
  if (loose) box.style.width = '';
}
function lower(box, code, size) {                   // too high for its box: smaller letters, but never unreadable ones
  const over = box.scrollHeight - box.clientHeight, least = Math.min(size, short() * .0245);
  if (over > 1) { const own = code.offsetHeight; size = Math.max(least, size * Math.max(.2, (own - over) / own)); code.style.fontSize = px(size); if (size === least) Object.assign(box.style, { flexShrink: 0, minHeight: 'max-content', maxHeight: 'none' }); }
  box.dataset.size = size.toFixed(1); return over > 1;
}

/* ---------- size of a table without a size of its own ---------- */
function fitTable(box) {
  const t = box.querySelector(':scope > .sc-table'); if (!t || getComputedStyle(t).fontSize !== '16px') return;
  const full = () => t.offsetWidth > box.clientWidth + 1 || canvas.scrollHeight > canvas.clientHeight + 1 || box.scrollHeight > box.clientHeight + 1 || all('tr', t).some(r => r.offsetHeight > 2.9 * parseFloat(getComputedStyle(r).fontSize));
  for (let s = short() * .036; s >= short() * .02; s -= 1) { box.style.fontSize = px(s); if (!full()) return; }
}

/* ---------- pictures that need more room than there is ---------- */
function shrink(img, width) {                       // a narrower picture starts where the title starts, never at a chance place
  const b = img.parentElement, s = getComputedStyle(b), o = b.getBoundingClientRect(), room = b.clientWidth - parseFloat(s.paddingLeft) - parseFloat(s.paddingRight), head = D.querySelector('#canvas h1, #canvas h2');
  img.style.width = px(width); if (width > room - 4) return;
  const r = head && head.getBoundingClientRect(), at = r ? r.left - o.left - parseFloat(s.paddingLeft) : 0, mid = head && getComputedStyle(head).textAlign === 'center';
  if (mid) img.style.margin = '0 auto';
  else if (at > 1 && at < room * .15) { const w = Math.min(width, room - 2 * at); img.style.width = px(w); img.style.marginLeft = px(at); }
  else img.style.margin = '0';
}
function room() {
  const list = all('[data-shot] > img.sc-img').filter(i => !/clip/.test(i.parentElement.dataset.ok || '')), first = list.map(i => i.offsetWidth);
  for (let n = 0; list.length && n < 6; n++) { const over = canvas.scrollHeight - canvas.clientHeight, sum = list.reduce((s, i) => s + i.offsetHeight, 0); if (over < 2) return; list.forEach((i, k) => shrink(i, Math.max(first[k] * .4, i.offsetWidth * Math.max(.5, (sum - over - 1) / sum)))); }
}

/* ---------- words in code, terminal and tables ---------- */
const flat = s => s.replace(/[\s\u2018\u2019\u201c\u201d'"`]+/g, '').toLowerCase();
function wordsAt(row, a, b) {                       // box of the letters a..b of one row
  const r = D.createRange(), w = D.createTreeWalker(row, NodeFilter.SHOW_TEXT); let at = 0, open = false;
  for (let n; (n = w.nextNode());) {
    const end = at + n.data.length;
    if (!open && a < end) { r.setStart(n, a - at); open = true; }
    if (open && b <= end) { r.setEnd(n, b - at); break; }
    at = end;
  }
  return r.getBoundingClientRect();
}
function search(box, words) {
  const rows = all('.sc-tx, td, th', box), want = flat(words), out = [];
  rows.forEach(row => {
    const t = row.textContent, keep = [...t].map((c, i) => [flat(c), i]).filter(p => p[0]), f = keep.map(p => p[0]).join('');
    for (let i = f.indexOf(want); want && i >= 0; i = f.indexOf(want, i + want.length)) {
      let a = keep[i][1], b = keep[i + want.length - 1][1] + 1;
      if (/^['"`]/.test(words) && t[a - 1] === words[0]) a--;
      if (/['"`]$/.test(words) && t[b] === words[words.length - 1]) b++;
      const whole = !(/\w/.test(t[a - 1] || ' ') && /\w/.test(t[a])) && !(/\w/.test(t[b] || ' ') && /\w/.test(t[b - 1]));
      out.push({ row, a, b, whole, full: f === want, n: +(row.closest('[data-n]')?.dataset.n || 0) });
    }
  });
  const pick = out.some(o => o.full) ? out.filter(o => o.full) : out.some(o => o.whole) ? out.filter(o => o.whole) : out;
  return pick;
}
function locate(box, words) {                       // [{rect}] or an error text
  let m;
  if ((m = words.match(/^lines?\s+(\d+)(?:\s*[-–]\s*(\d+))?$/i))) {
    const a = +m[1], b = +(m[2] || a), side = box.querySelector('.sc-new') || box;
    const rows = all('.sc-ln[data-n]', side).filter(r => +r.dataset.n >= a && +r.dataset.n <= b).map(r => r.querySelector('.sc-tx'));
    if (!rows.length) return `"${words}" is not shown; the picture shows ${box.dataset.shown || 'other lines'}`;
    const rs = rows.map(r => wordsAt(r, r.textContent.length - r.textContent.trimStart().length, r.textContent.trimEnd().length || 1)).filter(r => r.width);
    const x = Math.min(...rs.map(r => r.left)), y = Math.min(...rs.map(r => r.top));
    return { left: x, top: y, right: Math.max(...rs.map(r => r.right)), bottom: Math.max(...rs.map(r => r.bottom)) };
  }
  let hits = search(box, words), n = 0;
  if (!hits.length && (m = words.match(/^(.+?)\s*#(\d+)$/))) { hits = search(box, m[1]); n = +m[2]; if (!hits[n - 1]) return `"${m[1]}" stands there ${hits.length} times, so there is no #${n}`; hits = [hits[n - 1]]; }
  if (!hits.length && (m = words.match(/^(.+?)\s+near\s+(.+)$/i))) {
    const line = m[2].match(/^line\s+(\d+)$/i), by = line ? null : search(box, m[2])[0]; hits = search(box, m[1]);
    if (!line && !by) return `"${m[2]}" is not in the picture`;
    const y = line ? 0 : by.row.getBoundingClientRect().top;
    hits = hits.map(h => [line ? Math.abs(h.n - line[1]) : Math.abs(h.row.getBoundingClientRect().top - y), h]).sort((a, b) => a[0] - b[0]).slice(0, 1).map(p => p[1]);
  }
  if (!hits.length) return `"${words}" is not in the picture. Copy the words exactly as they stand in the source`;
  if (hits.length > 1) return `"${words}" stands there ${hits.length} times${hits[0].n ? ' (lines ' + hits.map(h => h.n).join(', ') + ')' : ''}. Write "${words}#1" for the first, or "${words} near OTHER WORDS"`;
  const r = wordsAt(hits[0].row, hits[0].a, hits[0].b);
  return { left: r.left, top: r.top, right: r.right, bottom: r.bottom };
}

/* ---------- where is it busy, so that labels do not cover anything ---------- */
const CELL = 5;
function busyMap(w, h) {
  const W = Math.ceil(w / CELL), H = Math.ceil(h / CELL), v = new Float32Array(W * H); let sum = null;
  const each = (b, f) => { for (let y = Math.max(0, Math.floor(b.y / CELL)); y < Math.min(H, Math.ceil((b.y + b.h) / CELL)); y++) for (let x = Math.max(0, Math.floor(b.x / CELL)); x < Math.min(W, Math.ceil((b.x + b.w) / CELL)); x++) f(y * W + x); };
  return {
    v, W, H,
    room(b, side, max) {                            // free pixels beside a box before the next content
      const row = side === 'left' || side === 'right', a = Math.floor((row ? b.y + b.h * .2 : b.x + b.w * .1) / CELL), z = Math.ceil((row ? b.y + b.h * .8 : b.x + b.w * .9) / CELL);
      const start = side === 'left' ? Math.floor(b.x / CELL) - 1 : side === 'right' ? Math.ceil((b.x + b.w) / CELL) : side === 'above' ? Math.floor(b.y / CELL) - 1 : Math.ceil((b.y + b.h) / CELL), d = side === 'left' || side === 'above' ? -1 : 1;
      for (let i = 0; i * CELL < max; i++) { const c = start + d * i; if (c < 0 || c >= (row ? W : H)) return max; for (let k = Math.max(0, a); k < Math.min(z, row ? H : W); k++) if (v[row ? k * W + c : c * W + k] > .5) return i * CELL + 1; }
      return max;
    },
    fill(b, k) { each(b, i => { v[i] = Math.max(v[i], k); }); sum = null; },
    share(b) {                                      // busy part of a box, 0..1 and more for forbidden places
      if (!sum) { sum = new Float64Array((W + 1) * (H + 1)); for (let y = 0; y < H; y++) for (let x = 0, r = 0; x < W; x++) { r += v[y * W + x]; sum[(y + 1) * (W + 1) + x + 1] = sum[y * (W + 1) + x + 1] + r; } }
      const x0 = Math.max(0, Math.floor(b.x / CELL)), y0 = Math.max(0, Math.floor(b.y / CELL)), x1 = Math.min(W, Math.ceil((b.x + b.w) / CELL)), y1 = Math.min(H, Math.ceil((b.y + b.h) / CELL)); if (x1 <= x0 || y1 <= y0) return 0;
      return (sum[y1 * (W + 1) + x1] - sum[y0 * (W + 1) + x1] - sum[y1 * (W + 1) + x0] + sum[y0 * (W + 1) + x0]) / ((x1 - x0) * (y1 - y0));
    }
  };
}
function busyPicture(map, img, w, h) {
  const k = 2, W = map.W * k, H = map.H * k; cx.canvas.width = W; cx.canvas.height = H;
  cx.imageSmoothingQuality = 'high'; cx.drawImage(img, 0, 0, W * w / (map.W * CELL), H * h / (map.H * CELL));
  let d; try { d = cx.getImageData(0, 0, W, H).data; } catch { return; }
  const g = i => .3 * d[i] + .59 * d[i + 1] + .11 * d[i + 2];
  for (let y = 0; y < map.H; y++) for (let x = 0; x < map.W; x++) {
    let lo = 255, hi = 0; for (let j = -1; j < k + 1; j++) for (let i = -1; i < k + 1; i++) { const X = Math.min(W - 1, Math.max(0, x * k + i)), Y = Math.min(H - 1, Math.max(0, y * k + j)), v = g((Y * W + X) * 4); lo = Math.min(lo, v); hi = Math.max(hi, v); }
    if (hi - lo > 26) map.v[y * map.W + x] = 1;
  }
}

/* ---------- drawing ---------- */
const edge = (b, x, y, gap) => {                    // point on the edge of b towards x, y
  const mx = b.x + b.w / 2, my = b.y + b.h / 2, dx = x - mx, dy = y - my, hw = b.w / 2 + gap, hh = b.h / 2 + gap;
  const k = Math.min(dx ? hw / Math.abs(dx) : 1e9, dy ? hh / Math.abs(dy) : 1e9); return [mx + dx * Math.min(1, k), my + dy * Math.min(1, k)];
};
const near = (v, a, b) => Math.max(a, Math.min(b, v));
function ends(from, to, gap) {                      // short, mostly straight connection between two boxes
  const over = (a0, a1, b0, b1) => Math.min(a1, b1) - Math.max(a0, b0);
  const ox = over(from.x, from.x + from.w, to.x, to.x + to.w), oy = over(from.y, from.y + from.h, to.y, to.y + to.h);
  const inset = Math.min(14, from.h / 3, from.w / 3); let s, e;
  if (oy > 6 && ox < 0) { const y = near(to.y + to.h / 2, from.y + inset, from.y + from.h - inset), right = from.x > to.x; s = [right ? from.x : from.x + from.w, y]; e = [right ? to.x + to.w + gap : to.x - gap, near(y, to.y + 4, to.y + to.h - 4)]; }
  else if (ox > 6 && oy < 0) { const lo = Math.max(from.x + inset, to.x + 6), hi = Math.min(from.x + from.w - inset, to.x + to.w - 6), x = near(to.x + to.w / 2, Math.min(lo, hi), Math.max(lo, hi)), below = from.y > to.y; s = [x, below ? from.y : from.y + from.h]; e = [x, below ? to.y + to.h + gap : to.y - gap]; }
  else { s = edge(from, to.x + to.w / 2, to.y + to.h / 2, 0); e = edge(to, s[0], s[1], gap); s = edge(from, e[0], e[1], 0); }
  return [s, e];
}
function arrow(layer, from, to, el, gap) {
  const w = num(el, '--mark-width', 4), [s, e] = ends(from, to, gap + w), dx = e[0] - s[0], dy = e[1] - s[1], len = Math.hypot(dx, dy); if (len < 6) return null;
  const bow = Math.abs(dx) < 3 || Math.abs(dy) < 3 ? 0 : Math.min(.16 * len, 40), c = [(s[0] + e[0]) / 2 - dy / len * bow, (s[1] + e[1]) / 2 + dx / len * bow];
  const a = Math.atan2(e[1] - c[1], e[0] - c[0]), k = near(w * 3.2, 9, Math.max(9, len * .5)), wing = t => `${(e[0] - k * Math.cos(a + t)).toFixed(1)} ${(e[1] - k * Math.sin(a + t)).toFixed(1)}`;
  const g = svg('g', { fill: 'none', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', class: 'sc-arrow' }); g.style.stroke = getComputedStyle(el).getPropertyValue('--mark') || '#d6246b'; g.style.strokeWidth = w;
  g.append(svg('path', { d: `M${s.map(v => v.toFixed(1)).join(' ')}Q${c.map(v => v.toFixed(1)).join(' ')} ${e.map(v => v.toFixed(1)).join(' ')}` }), svg('path', { d: `M${wing(.5)}L${e.map(v => v.toFixed(1)).join(' ')}L${wing(-.5)}` })); layer.append(g); return g;
}
const layer = (w, h) => { const s = svg('svg', { width: w, height: h, viewBox: `0 0 ${w} ${h}`, class: 'sc-draw' }); return s; };
const step = (e, from) => { const s = from.closest('[data-step]')?.dataset.step; if (s && e) e.dataset.step = s; };

function drawMarks(box, marks) {
  const img = box.querySelector(':scope > img.sc-img'), base = box.getBoundingClientRect(), ref = img ? img.getBoundingClientRect() : base;
  const bl = parseFloat(getComputedStyle(box).borderLeftWidth), bt = parseFloat(getComputedStyle(box).borderTopWidth), w = ref.width, h = ref.height;
  const over = make('div', 'sc-over', { left: px(ref.left - base.left - (img ? bl : bl)), top: px(ref.top - base.top - bt), width: px(w), height: px(h) }); box.append(over);
  const draw = layer(w, h), map = busyMap(w, h), jobs = [];
  const o = canvas.getBoundingClientRect(), side = Math.round(short() * .03), free = { l: 6, t: 6, r: w - 6, b: h - 6 }, others = [];
  let closed = false; for (let e = box; e && e !== canvas; e = e.parentElement) if (getComputedStyle(e).overflow !== 'visible') closed = true;
  if (!closed) {
    Object.assign(free, { l: Math.min(6, o.left + side - ref.left), t: Math.min(6, o.top + side - ref.top), r: Math.max(w - 6, o.right - side - ref.left), b: Math.max(h - 6, o.bottom - side - ref.top) });
    const add = r => { if (r.width && r.height) others.push({ x: r.left - ref.left - 10, y: r.top - ref.top - 10, w: r.width + 20, h: r.height + 20 }); };
    const text = D.createTreeWalker(canvas, NodeFilter.SHOW_TEXT); for (let n; (n = text.nextNode());) if (n.data.trim() && !box.contains(n) && !n.parentElement.closest('.sc-code,.sc-table,.sc-over,[data-shot],style,script')) { const r = D.createRange(); r.selectNodeContents(n); [...r.getClientRects()].forEach(add); }
    all('[data-shot],[data-code],[data-terminal],[data-table],img,svg').forEach(e => { if (!box.contains(e) && !e.contains(box)) add(e.getBoundingClientRect()); });
  }
  const taken = b => others.some(r => b.x < r.x + r.w && r.x < b.x + b.w && b.y < r.y + r.h && r.y < b.y + b.h);
  if (img) busyPicture(map, img, w, h); else { all('.sc-tx, td, th', box).forEach(r => { const t = r.textContent; if (!t.trim()) return; const q = wordsAt(r, t.length - t.trimStart().length, t.trimEnd().length); map.fill({ x: q.left - ref.left, y: q.top - ref.top, w: q.width, h: q.height }, 1); }); all('.sc-no', box).forEach(r => { const q = r.getBoundingClientRect(); map.fill({ x: q.left - ref.left, y: q.top - ref.top, w: q.width, h: q.height }, .6); }); }
  marks.forEach((el, i) => {
    let t; const name = el.dataset.on || el.dataset.at;
    if (el.dataset.box) { const [x, y, a, b] = el.dataset.box.split(' ').map(Number); t = { x: x * w, y: y * h, w: a * w, h: b * h }; }
    else if (img) return;                           // already reported when the page was built
    else { const r = locate(box, el.dataset.on || ''); if (typeof r === 'string') { errors.push(`mark on ${r}.`); el.style.display = 'none'; return; } t = { x: r.left - ref.left - 3, y: r.top - ref.top, w: r.right - r.left + 6, h: r.bottom - r.top }; }
    jobs.push({ el, t, name, kinds: (el.dataset.mark || 'box').split(/[\s,]+/).filter(Boolean), away: !box.contains(el), i });
  });
  if (jobs.some(j => j.kinds.includes('spotlight'))) for (let i = 0; i < map.v.length; i++) map.v[i] *= .55;
  // Marks keep clear of the words next to them: the gap shrinks where there is little room.
  jobs.forEach(j => { const g = num(j.el, '--mark-gap', 5), mw = num(j.el, '--mark-width', 4), full = g + mw; j.gap = {}; ['left', 'right', 'above', 'below'].forEach(s => { const r = /control|numbers/.test(j.el.dataset.note || '') ? 99 : map.room(j.t, s, 40); j.gap[s] = r >= full + 3 ? g : Math.max(-mw * .5, Math.min(g, r - mw - 2)); j.gap[s + 'Room'] = r; }); });
  const real = busyMap(w, h); real.v.set(map.v);      // words and pictures without the space that marks keep free: only these can be covered
  jobs.forEach(j => { real.fill({ x: j.t.x - 3, y: j.t.y, w: j.t.w + 6, h: j.t.h }, 1); const g = num(j.el, '--mark-gap', 5) + num(j.el, '--mark-width', 4) + 3; map.fill({ x: j.t.x - g, y: j.t.y - g, w: j.t.w + 2 * g, h: j.t.h + 2 * g }, 4); });
  let count = 0;
  jobs.sort((a, b) => a.t.y - b.t.y || a.t.x - b.t.x);
  marks.length && jobs.slice().sort((a, b) => a.i - b.i).forEach(j => { if (j.kinds.includes('number')) j.n = j.el.dataset.n || String(++count); });
  jobs.forEach(j => {
    const { el, t, kinds } = j, C = getComputedStyle(el), g = num(el, '--mark-gap', 5), mw = num(el, '--mark-width', 4), colour = C.getPropertyValue('--mark').trim() || '#d6246b';
    if (!C.getPropertyValue('--mark-ink').trim()) { const v = rgb(colour); el.style.setProperty('--mark-ink', ratio(v, [255, 255, 255]) >= ratio(v, [17, 17, 17]) * .75 ? '#fff' : '#111'); }
    const part = (cls, b) => { const e = make('div', 'sc-part ' + cls, { left: px(b.x), top: px(b.y), width: px(b.w), height: px(b.h) }); ['--mark', '--mark-width', '--mark-radius', '--mark-ink'].forEach(k => { const v = getComputedStyle(el).getPropertyValue(k); if (v) e.style.setProperty(k, v); }); step(e, el); over.append(e); return e; };
    const q = j.gap, out = { x: t.x - q.left - mw, y: t.y - q.above - mw, w: t.w + q.left + q.right + 2 * mw, h: t.h + q.above + q.below + 2 * mw };
    { const l = near(out.x, 1, w), u = near(out.y, 1, h); out.w = Math.min(w - 1, out.x + out.w) - l; out.h = Math.min(h - 1, out.y + out.h) - u; out.x = l; out.y = u; }
    if (kinds.includes('fill')) over.prepend(part('sc-fill', { x: t.x - 2, y: t.y - 1, w: t.w + 4, h: t.h + 2 }));
    if (kinds.includes('box')) part('sc-box', out);
    if (kinds.includes('underline')) part('sc-under', { x: t.x, y: Math.min(h - mw, t.y + t.h + (img ? 1 : -1)), w: t.w, h: mw });
    if (kinds.includes('bar')) part('sc-bar', { x: Math.max(0, t.x - 14 - mw), y: t.y, w: mw * 1.5, h: t.h });
    if (kinds.includes('loop')) {
      const L = Math.max(4, Math.min(g + 14, q.leftRoom - mw)), R = Math.max(4, Math.min(g + 14, q.rightRoom - mw)), X = t.x + t.w / 2 + (R - L) / 2, Y = t.y + t.h / 2, a = t.w / 2 * 1.06 + (L + R) / 2, b = t.h / 2 + Math.max(2, Math.min(g + t.h * .14 + 4, q.aboveRoom - mw, q.belowRoom - mw)), p = []; for (let i = 0; i <= 44; i++) { const q = -2.2 + i / 44 * 6.75, r = 1 + .035 * Math.sin(q * 1.7) + (i - 22) * .0016; p.push([X + Math.cos(q) * a * r, Y + Math.sin(q) * b * r]); }
      const e = svg('path', { d: 'M' + p.map(v => v.map(z => z.toFixed(1)).join(' ')).join('L'), fill: 'none', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', class: 'sc-loop' }); e.style.stroke = colour; e.style.strokeWidth = mw; step(e, el); draw.append(e);
    }
    j.out = kinds.some(k => /box|loop/.test(k)) ? out : { x: t.x - 3, y: t.y - 3, w: t.w + 6, h: t.h + 6 };
    if (j.n) {
      const e = part('sc-num', { x: 0, y: 0, w: 1, h: 1 }); e.style.width = e.style.height = ''; e.textContent = j.n; const m = 5, full = [e.offsetWidth, e.offsetHeight, parseFloat(getComputedStyle(e).fontSize)]; let s, S, best;
      for (const k of [1, .86, .74]) {      // between tight lines a smaller number rather than one that covers words
      if (k < 1) { e.style.width = px(full[0] * k); e.style.height = px(full[1] * k); e.style.fontSize = px(full[2] * Math.max(k, .85)); }
      s = e.offsetWidth; S = e.offsetHeight;
      const spots = [[out.x - s - m, t.y + t.h / 2 - S / 2], [out.x + out.w + m, t.y + t.h / 2 - S / 2], [out.x + out.w / 2 - s / 2, out.y - S - m], [out.x + out.w / 2 - s / 2, out.y + out.h + m], [out.x - s * .62, out.y - S * .62], [out.x + out.w - s * .38, out.y - S * .62], ...[1, 2, 3, 5, 8, 12].flatMap(k => [[out.x + out.w + m + k * 14, t.y + t.h / 2 - S / 2], [out.x - s - m - k * 14, t.y + t.h / 2 - S / 2]])];
      best = spots.map(([x, y], i) => ({ x, y, c: map.share({ x, y, w: s, h: S }) * 60 + i + (x < 2 || y < 2 || x + s > w - 2 || y + S > h - 2 ? 80 : 0) })).sort((a, b) => a.c - b.c)[0];
      if (real.share({ x: best.x + 3, y: best.y + 3, w: s - 6, h: S - 6 }) <= .22) break; }
      if (real.share({ x: best.x + 3, y: best.y + 3, w: s - 6, h: S - 6 }) > .22) errors.push(`the number ${j.n} covers other content beside "${j.name}". Give the lines more room (.sc-tx { line-height:1.7 }), show fewer lines, or mark other words.`); e.style.left = px(near(best.x, 2, w - s - 2)); e.style.top = px(near(best.y, 2, h - S - 2)); j.num = { x: best.x, y: best.y, w: s, h: S }; map.fill(j.num, 6); real.fill(j.num, 6);
    }
  });
  jobs.forEach(j => {
    const { el, t, kinds } = j; let where = '';
    if (!j.away) {
      over.append(el); el.classList.add('sc-label');
      if (!el.textContent.trim() && !el.children.length) { el.style.display = 'none'; if (kinds.includes('arrow')) errors.push(`the arrow to "${j.name}" has no label, so it cannot start anywhere and is not drawn. Write the label between <i …> and </i>, or use data-mark="box" or "box number".`); }
      else {
        const lw = el.offsetWidth, lh = el.offsetHeight, want = el.dataset.place, line = kinds.includes('arrow'), goal = line ? near(short() * .045, 26, 60) : 10, from = v => 6 + Math.ceil((v - 6) / 6) * 6; let best = null;
        for (const must of want ? [want, ''] : ['']) { if (best) break; for (let y = from(free.t); y <= free.b - lh; y += 6) for (let x = from(free.l); x <= free.r - lw; x += 6) {
          const b = { x, y, w: lw, h: lh }, dx = Math.max(j.out.x - x - lw, x - j.out.x - j.out.w, 0), dy = Math.max(j.out.y - y - lh, y - j.out.y - j.out.h, 0); if (!dx && !dy) continue;
          const side = dx > dy ? (x > t.x ? 'right' : 'left') : y > t.y ? 'below' : 'above'; if (must && must !== side || taken(b)) continue;
          const d = Math.hypot(dx, dy), busy = map.share({ x: x - 4, y: y - 4, w: lw + 8, h: lh + 8 }); let c = busy * 900 + Math.abs(d - goal) + (dx && dy ? 26 : 0) + (x < 0 || y < 0 || x + lw > w || y + lh > h ? 30 : 0) + Math.abs(dx ? y + lh / 2 - t.y - t.h / 2 : x + lw / 2 - t.x - t.w / 2) * .12;
          if (best && c >= best.c) continue;
          if (line) { const [s, e] = ends(b, j.out, 6), n = Math.max(2, Math.ceil(Math.hypot(e[0] - s[0], e[1] - s[1]) / 8)); for (let i = 1; i < n; i++) { const X = s[0] + (e[0] - s[0]) * i / n, Y = s[1] + (e[1] - s[1]) * i / n; c += Math.min(1.5, map.share({ x: X - 3, y: Y - 3, w: 6, h: 6 })) * 14; } }
          if (!best || c < best.c) best = { c, b, busy, side };
        } }
        if (!best) { errors.push(`the label "${el.textContent.trim().slice(0, 40)}" (${Math.round(lw)}×${Math.round(lh)} px) does not fit beside "${j.name}". Shorten it, set a max-width, or take it out of the picture and point from there with data-in.`); el.style.left = px(near(j.out.x, 6, Math.max(6, w - lw - 6))); el.style.top = px(j.out.y + j.out.h + 10); }
        else {
          el.style.left = px(best.b.x); el.style.top = px(best.b.y); where = best.side; map.fill(best.b, 6); others.push({ x: best.b.x - 8, y: best.b.y - 8, w: lw + 16, h: lh + 16 }); j.busy = best.busy;
          if (best.busy > .16) errors.push(`the label "${el.textContent.trim().slice(0, 40)}" covers other content near "${j.name}". Shorten it, set a max-width, or take it out of the picture: <p data-on="${j.name}" data-in="#PICTURE-ID" data-mark="box arrow">.`);
          if (line) { const a = arrow(draw, best.b, j.out, el, 3); step(a, el); }
        }
      }
    }
    placed.push({ name: j.name, box, img, target: t, el, out: j.out, w, h, kinds, over });
    info.push(`${j.name} → ${el.dataset.note || 'words'} at x ${Math.round(t.x)}, y ${Math.round(t.y)}, ${Math.round(t.w)}×${Math.round(t.h)} px in the picture${where ? ', label ' + where : ''}`);
  });
  if (jobs.some(j => j.kinds.includes('spotlight'))) { const s = svg('path', { 'fill-rule': 'evenodd', class: 'sc-dark' }); draw.prepend(s); const only = jobs.filter(j => j.kinds.includes('spotlight')); (window.scSpots ||= []).push({ s, only, w, h }); }
  over.prepend(draw);
  return jobs.filter(j => j.away);
}

/* ---------- steps of a series ---------- */
const span = s => { const [a, b] = String(s).split('-'); return [+a || 1, b === undefined ? 1e9 : b === '' ? 1e9 : +b]; };
const inLines = (list, n) => list.split(',').some(p => { const [a, b] = p.trim().split(/[-–]/).map(Number); return n >= a && n <= (b || a); });
function lastStep() { let n = 1; all('[data-step]').forEach(e => { const [a, b] = span(e.dataset.step); n = Math.max(n, a, b < 1e9 ? b : 0); }); all('[data-lit]').forEach(e => { n = Math.max(n, e.dataset.lit.split('|').length); }); return n; }
window.scStep = n => {
  D.documentElement.dataset.now = n;
  all('[data-step]').forEach(e => { const [a, b] = span(e.dataset.step); e.classList.toggle('sc-off', n < a || n > b); });
  all('[data-lit]').forEach(box => {
    const parts = box.dataset.lit.split('|'), now = (parts[Math.min(n, parts.length) - 1] || '').trim(), rows = all('.sc-ln[data-n], tr[data-n]', box);
    rows.forEach(r => { if (r.closest('.sc-old')) return; const on = !now || (/^[\d\s,–-]+$/.test(now) ? inLines(now, +r.dataset.n) && !r.closest('.sc-old') : now.split(',').some(k => flat(r.cells?.[0]?.textContent || '') === flat(k))); r.classList.toggle('sc-lit', !!now && on); r.classList.toggle('sc-dim', !!now && !on); });
    if (now && !rows.some(r => r.classList.contains('sc-lit'))) { const t = `data-lit="${now}" lights nothing in ${box.dataset.code || box.dataset.table || box.dataset.terminal}: it shows ${box.dataset.shown || 'other lines'}.`; if (!errors.includes(t)) errors.push(t); }
  });
  (window.scSpots || []).forEach(({ s, only, w, h }) => {
    const on = only.filter(j => !j.el.closest('.sc-off')), r = 8; s.style.display = on.length ? '' : 'none';
    s.setAttribute('d', `M0 0H${w}V${h}H0Z` + on.map(j => { const { x, y, w: a, h: b } = { x: j.t.x - 7, y: j.t.y - 6, w: j.t.w + 14, h: j.t.h + 12 }; return `M${x + r} ${y}h${a - 2 * r}q${r} 0 ${r} ${r}v${b - 2 * r}q0 ${r} ${-r} ${r}h${-(a - 2 * r)}q${-r} 0 ${-r} ${-r}v${-(b - 2 * r)}q0 ${-r} ${r} ${-r}Z`; }).join(''));
  });
};

/* ---------- start ---------- */
window.scReady = (async () => {
  await new Promise(r => D.readyState === 'complete' ? r() : addEventListener('load', r));
  try { await D.fonts.ready; await Promise.all(all('img', canvas).filter(i => !i.complete).map(i => new Promise(r => { i.onload = i.onerror = r; })));  /* never decode(): it runs outside Chrome's virtual clock, so headless Chrome ends first */ } catch { /* measured anyway */ }
  // Turned or scaled parts are measured straight, then turned again.
  const still = make('style'); still.textContent = '#canvas *{transform:none!important;rotate:none!important;scale:none!important;transition:none!important;animation:none!important}'; D.head.append(still);
  all('[data-table]').forEach(fitTable);
  const texts = all('[data-code],[data-terminal],[data-old]'); texts.forEach(fit);
  for (let n = 0; n < 8; n++) if (!texts.filter(b => { const c = b.querySelector(':scope > .sc-code'); return c && lower(b, c, parseFloat(c.style.fontSize)); }).length) break;   // boxes that share the room change each other
  all('[data-shot]').forEach(b => { const i = b.querySelector(':scope > img.sc-img'); if (i && b.scrollHeight > b.clientHeight + 1) { const s = getComputedStyle(b), room = b.clientHeight - parseFloat(s.paddingTop) - parseFloat(s.paddingBottom); shrink(i, room * i.naturalWidth / i.naturalHeight); } });
  room();
  const away = [];
  all('[data-shot],[data-code],[data-terminal],[data-table]').forEach(b => { const mine = all('[data-on],[data-at]').filter(m => m.dataset.in ? D.querySelector(m.dataset.in) === b : m.parentElement.closest('[data-shot],[data-code],[data-terminal],[data-table]') === b); if (mine.length) away.push(...drawMarks(b, mine).map(j => ({ ...j, b }))); });
  still.remove();
  const links = all('[data-link]');
  if (away.length || links.length) {
    const o = canvas.getBoundingClientRect(), top = layer(o.width, o.height); top.classList.add('sc-top'); canvas.append(top);
    const rel = r => ({ x: r.left - o.left, y: r.top - o.top, w: r.width, h: r.height });
    away.filter(j => j.kinds.includes('arrow')).forEach(j => { const host = rel(j.b.querySelector('.sc-over').getBoundingClientRect()), tgt = { x: host.x + j.out.x, y: host.y + j.out.y, w: j.out.w, h: j.out.h }; step(arrow(top, rel(j.el.getBoundingClientRect()), tgt, j.el, 3), j.el); });
    links.forEach(l => {                            // a detail picture tied to its place in the big one
      const big = D.querySelector(l.dataset.link), img = big?.querySelector('img.sc-img'), me = l.querySelector('img.sc-img'); if (!img || !me) return errors.push(`data-link="${l.dataset.link}" must name the id of another picture on the page.`);
      const A = big.dataset.area.split(' ').map(Number), B = l.dataset.area.split(' ').map(Number), i = rel(img.getBoundingClientRect()), m = rel(l.getBoundingClientRect()), k = i.w / A[2];
      const s = { x: i.x + (B[0] - A[0]) * k, y: i.y + (B[1] - A[1]) * k, w: B[2] * k, h: B[3] * k }, g = svg('g', { fill: 'none', class: 'sc-link' }); g.style.stroke = getComputedStyle(l).getPropertyValue('--mark') || '#d6246b'; g.style.strokeWidth = num(l, '--mark-width', 4) * .75;
      g.append(svg('rect', { ...{ x: s.x, y: s.y, width: s.w, height: s.h, rx: 6 } }));
      const down = m.y > s.y + s.h, up = m.y + m.h < s.y, right = m.x > s.x, L = down ? [[s.x, s.y + s.h, m.x, m.y], [s.x + s.w, s.y + s.h, m.x + m.w, m.y]] : up ? [[s.x, s.y, m.x, m.y + m.h], [s.x + s.w, s.y, m.x + m.w, m.y + m.h]] : right ? [[s.x + s.w, s.y, m.x, m.y], [s.x + s.w, s.y + s.h, m.x, m.y + m.h]] : [[s.x, s.y, m.x + m.w, m.y], [s.x, s.y + s.h, m.x + m.w, m.y + m.h]];
      const far = img.getBoundingClientRect(), I = rel(far);   // the joining lines start where the big picture ends, so they cross nothing in it
      L.forEach(v => { const dx = v[2] - v[0], dy = v[3] - v[1], k = Math.min(dx > 0 ? (I.x + I.w - v[0]) / dx : dx < 0 ? (I.x - v[0]) / dx : 9, dy > 0 ? (I.y + I.h - v[1]) / dy : dy < 0 ? (I.y - v[1]) / dy : 9); if (k > 0 && k < 1) { v[0] += dx * k; v[1] += dy * k; } });
      L.forEach(v => g.append(svg('line', { x1: v[0], y1: v[1], x2: v[2], y2: v[3] }))); step(g, l); top.append(g);
    });
  }
  window.scSteps = lastStep(); const ask = +D.documentElement.dataset.now || window.scSteps; window.scStep(ask);
})().catch(e => errors.push('the page could not be laid out: ' + e.message));
})();
