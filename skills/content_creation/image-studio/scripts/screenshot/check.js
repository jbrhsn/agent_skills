/* screenshot-code-studio: checks that belong to pictures, code, tables and marks. Used only during the check. */
window.scCheck = ({ canvas, lines, rel, push, errors, notes, css, sel, q, at, cut, ok, short, CW, CH }) => {
  const all = (s, r = canvas) => [...r.querySelectorAll(s)], R = Math.round, T = window.scTools, min = R(short * .0185), good = R(short * .024);
  const hidden = e => e.closest('.sc-off'), cx = document.createElement('canvas').getContext('2d', { willReadFrequently: true });
  /* pictures: true to the original, big enough to read */
  all('img.sc-img').forEach(i => {
    if (hidden(i)) return; const b = i.parentElement, n = b.dataset.shot, r = rel(i.getBoundingClientRect()), c = css(i), k = i.offsetWidth / i.naturalWidth, shape = (i.offsetWidth / i.offsetHeight) / (i.naturalWidth / i.naturalHeight);
    if (Math.abs(shape - 1) > .012 && c.objectFit === 'fill') push(errors, 'str' + n, `${n} is stretched. Give the picture only a width, never a width and a height that do not belong together.`);
    if (c.objectFit === 'cover') push(errors, 'cov' + n, `${n} is cut by object-fit: cover, so the marks are in the wrong place. Use data-crop.`);
    if (/blur|contrast|saturate|hue|invert|sepia|brightness/.test(c.filter + css(b).filter)) push(errors, 'fil' + n, `${n} has a CSS filter on it. A blur can be undone and colours must stay true: hide with "sc.py hide", dim with data-mark="spotlight".`);
    const d = Math.max(-r.x, -r.y, r.x + r.w - CW, r.y + r.h - CH); if (d > 2 && !ok(b, 'clip')) push(errors, 'off' + n, `${n} runs ${R(d)} px off the canvas. Make it narrower or crop it (data-crop).`);
    const t = +b.dataset.letters * k;
    if (t && t < min && !ok(b, 'small')) push(errors, 'let' + n, `the words inside ${n} are only about ${t.toFixed(0)} px high on the canvas; nobody can read them. Crop closer: data-crop="WORDS | OTHER WORDS" keeps only the part around those words; for the two ends of a wide row write data-crop="ROW NAME || VALUE", which leaves the middle out. If it is only an overview beside a close-up, add data-ok="small".`);
    else if (t && t < good && !ok(b, 'small')) push(notes, 'let' + n, `the words inside ${n} are about ${t.toFixed(0)} px high. ${good} px or more reads well on a phone; a closer crop would do it.`);
    if (k > 2.6) push(notes, 'big' + n, `${n} is enlarged ${k.toFixed(1)}×, so it can look soft. A larger original would be sharper.`);
  });
  /* page text on a picture hides the source, or cannot be read on it */
  all('img.sc-img').forEach(i => {
    if (hidden(i)) return; const b = i.parentElement, r = rel(i.getBoundingClientRect());
    lines.forEach(l => { if (hidden(l.e) || l.e.closest('.sc-over,.sc-label') || ok(l.e, 'cover')) return; const c = cut(l.b, r); if (c && c.w > 8 && c.h > l.b.h * .15) push(errors, 'on' + l.e.tagName + l.e.className, `${q(l.text)} (${sel(l.e)}) and the picture ${b.dataset.shot} lie on each other by ${R(c.w)}×${R(c.h)} px. Let title, picture and text follow each other in a column (display:flex or grid with a gap) instead of fixed top and bottom values.`); });
  });
  /* a percentage needs something to be compared with */
  const said = lines.filter(l => !l.e.closest('.sc-over,.sc-code,.sc-table')).map(l => l.text).join(' ').replace(/\s+/g, ' '), claim = said.match(/\b(?:up|down|rose|fell|dropped|grew|by)\s+\d+(?:\.\d+)?\s?%|\d+(?:\.\d+)?\s?%\s+(?:more|less|fewer|faster|slower|better|worse|higher|lower)/i);
  if (claim) push(notes, 'pct', `"${claim[0]}": of what, and compared with when? Say it, and check with the source that it means what you wrote.`);
  const pairs = {}; all('[data-pair]').forEach(b => (pairs[b.dataset.pair] ||= []).push(b));
  Object.values(pairs).forEach(p => { if (p.length < 2) return; const k = p.map(b => { const i = b.querySelector('img.sc-img'); return i ? i.offsetWidth / i.naturalWidth : 1; }), w = p.map(b => b.offsetWidth); if (Math.max(...k) / Math.min(...k) > 1.02) push(errors, 'pair', `before and after are shown at different sizes (${k.map(v => v.toFixed(2)).join(' and ')}×), which is unfair. Give both the same width and a crop of the same size.`); });
  /* code and tables */
  all('[data-code],[data-terminal]').forEach(b => {
    if (hidden(b)) return; const s = +b.dataset.size, n = b.dataset.code || b.dataset.terminal; if (!s) return;
    if (s < min && !ok(b, 'small')) push(errors, 'cs' + n, `${n} is set at ${s.toFixed(0)} px so that it fits; that is too small. Show fewer lines (data-lines), or break long lines with data-wrap="60", or give it more width.`);
    else if (s < good && !ok(b, 'small')) push(notes, 'cs' + n, `${n} is ${s.toFixed(0)} px. ${good} px or more reads well on a phone: fewer lines, data-wrap, or more width.`);
    const inner = b.querySelector('.sc-code'), c = css(b), room = b.clientHeight - parseFloat(c.paddingTop) - parseFloat(c.paddingBottom); if (room > inner.offsetHeight * 1.9 && room - inner.offsetHeight > short * .2) push(notes, 'room' + n, `${n} fills only ${R(inner.offsetHeight / room * 100)}% of the height of its box. Let the box be as high as its content, or make the code bigger.`);
    if (all('.sc-tx', b).some(t => css(t).textTransform !== 'none')) push(errors, 'tt' + n, `CSS changes the letters of ${n} (text-transform). Code must stay exactly as it is.`);
    if (/italic/.test(css(inner).fontStyle)) push(notes, 'it' + n, `${n} is slanted as a whole. On purpose?`);
  });
  all('[data-table] .sc-table').forEach(t => { const b = t.parentElement, d = t.offsetWidth - b.clientWidth; if (d > 2) push(errors, 'tw', `the table ${b.dataset.table} is ${R(d)} px wider than its place. Show fewer columns (data-cols) or a smaller text.`); });
  all('.sc-lit .sc-barred').forEach(d => { const bar = T.rgb(css(d).getPropertyValue('--bar') || '#b9bcc2'), bgs = [d, d.parentElement].map(e => T.rgb(css(e).backgroundColor)).filter(c => c[3] > 200), bg = bgs[0]; if (bg && T.ratio(bar, bg) < 1.35) push(errors, 'bar', 'the bar in the lit row has the colour of that row, so the most important bar cannot be seen. Give it another colour: .sc-lit .sc-barred { --bar:… }.'); });
  /* marks */
  const per = new Map();
  all('*').concat(canvas).forEach(e => ['--mark-width', '--mark-radius'].forEach(k => { const v = css(e).getPropertyValue(k).trim(), wide = k === '--mark-width'; if (v && (wide ? !/^\d*\.?\d+$/.test(v) : !/^\d*\.?\d+(px|%|r?em)$|^0$/.test(v))) push(errors, k, `${k}: ${v} does not work, so the marks lose their line. ${wide ? 'Write a plain number without a unit, such as --mark-width:6' : 'Write a length with its unit, such as --mark-radius:10px'}.`); }));
  (window.scPlaced || []).forEach(p => {
    if (hidden(p.el)) return; per.set(p.box, (per.get(p.box) || 0) + 1);
    const { target: t, w, h } = p, out = Math.max(-t.x, -t.y, t.x + t.w - w, t.y + t.h - h);
    if (out > Math.max(6, t.h * .4)) push(errors, 'mo' + p.name, `"${p.name}" lies outside the part you show. Change data-crop so that it is in the picture.`);
    if (t.w * t.h > w * h * .6 && !/spotlight/.test(p.kinds)) push(notes, 'mb' + p.name, `the mark on "${p.name}" covers most of the picture, so it points at nothing. Mark less, or crop closer.`);
    if (p.img && p.kinds.some(k => /box|loop|underline|bar/.test(k))) {
      const k = p.img.naturalWidth / w, o = p.out, W = Math.max(1, R(o.w * k)), H = Math.max(1, R(o.h * k)); cx.canvas.width = 40; cx.canvas.height = 40; cx.drawImage(p.img, o.x * k, o.y * k, W, H, 0, 0, 40, 40);
      const d = cx.getImageData(0, 0, 40, 40).data, m = T.rgb(getComputedStyle(p.el).getPropertyValue('--mark') || '#d6246b'); let low = 0, n = 0; for (let y = 0; y < 40; y++) for (let x = 0; x < 40; x++) if (x < 2 || y < 2 || x > 37 || y > 37) { const i = (y * 40 + x) * 4, c = [d[i], d[i + 1], d[i + 2]], far = Math.hypot(c[0] - m[0], c[1] - m[1], c[2] - m[2]); n++; if (T.ratio(c, m) < 1.5 && far < 110) low++; }
      if (low / n > .5) push(errors, 'mc' + p.name, `the mark on "${p.name}" has nearly the colour of what is around it. Choose another --mark colour.`);
    }
  });
  per.forEach((n, b) => { if (n > 5) push(notes, 'mn' + b.dataset.area, `${n} marks on one picture. The eye follows about three; make a series (data-step) or cut.`); });
  (window.scPlaced || []).forEach(p => { if (hidden(p.el)) return; const n = p.el.textContent.trim().split(/\s+/).length; if (n > 14) push(errors, 'ln' + p.name, `the label on "${p.name}" has ${n} words. A label has about six; put the rest under the picture or leave it out.`); });
  /* labels that only say again what they point at */
  const plain = s => s.toLowerCase().match(/[\p{L}\p{N}]+/gu)?.map(w => w.replace(/(ing|ed|s)$/, '')) || [], filler = new Set(plain('here this the a an your you to click press tap button on it is go find use'));
  (window.scPlaced || []).forEach(p => { if (hidden(p.el)) return; const say = plain(p.el.textContent), of = plain(p.name.replace(/#\d+$| near .*/, '')); if (say.length && of.length && say.every(w => of.includes(w) || filler.has(w))) push(errors, 'rep' + p.name, `the label ${q(p.el.textContent)} only repeats "${p.name}". Say what the viewer cannot see (what happens, why, when), or leave the label empty and use the mark alone.`); });
  /* how much of the canvas is the source, and the worn-out grounds */
  const kinds = '[data-shot],[data-code],[data-terminal],[data-table]', part = all(kinds).filter(b => !hidden(b)).reduce((s, b) => { const r = b.querySelector('.sc-img,.sc-code,.sc-table')?.getBoundingClientRect(); return s + (r ? r.width * r.height : 0); }, 0) / (CW * CH);
  const wide = all(kinds).some(b => !hidden(b) && (b.querySelector('.sc-img,.sc-code,.sc-table')?.getBoundingClientRect().width || 0) > CW * .78);
  if (part && part < .2 && wide) push(notes, 'part', `the source is a low strip, ${R(part * 100)}% of the canvas, already at full width. Fine when it is one row: give the rest to a large title, or choose a lower canvas.`);
  else if (part && part < .2) push(errors, 'part', `the source takes only ${R(part * 100)}% of the canvas; it is the reason for the picture. Make it larger: a closer or taller crop, the full width, or a smaller title.`);
  const g = T.rgb(getComputedStyle(canvas).backgroundColor), hi = Math.max(g[0], g[1], g[2]), lo = Math.min(g[0], g[1], g[2]);
  if (lo > 205 && hi - lo > 4 && hi - lo < 50 && g[0] >= g[1] && g[1] > g[2]) push(notes, 'paper', `the ground is cream paper, the look that nearly every generated picture has. Take a colour from the subject instead, unless the brand or the user asks for paper.`);
  if (g[3] !== 0 && hi < 75 && g[2] === hi && hi - lo > 8 || /gradient/.test(getComputedStyle(canvas).backgroundImage)) push(notes, 'navy', `the ground is a dark blue or a gradient, the look of every code picture. Take a colour from the subject instead, unless the brand or the user asks for it.`);
  /* words that claim to be from the source */
  const src = (window.scSource || '').replace(/\s+/g, '');
  if (src) all('code,kbd,.code', canvas).forEach(e => { if (e.closest('.sc-code,.sc-table') || e.querySelector('.sc-code,.sc-table')) return; const t = e.textContent.replace(/[\s…]+/g, ''); if (t && !src.includes(t) && !ok(e, 'source')) push(errors, 'co' + t, `${q(e.textContent)} is set as code but does not stand in your source. Copy it exactly, or write it as normal text.`); });
};
