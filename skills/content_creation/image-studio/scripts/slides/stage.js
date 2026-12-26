/* slide-studio stage. st.py places it in the finished page.
   Runs the scenes, steps, live values, camera and recording tools.
   Usage of every attribute: references/slides_stage.md */
(() => {
'use strict';
const D = document, H = D.documentElement, NS = 'http://www.w3.org/2000/svg';
const all = (q, r) => [...r.querySelectorAll(q)];
const problems = (window.stageErrors = []);
const oops = (where, msg) => { const t = `${where}: ${msg}`; if (!problems.includes(t)) { problems.push(t); console.error('[stage] ' + t); } };
const calm = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
const clamp = (v, a, b) => Math.min(Math.max(v, Math.min(a, b)), Math.max(a, b));
const wake = () => { if (H.hasAttribute('data-check') || frozen) return; still = false; H.classList.remove('st-still'); };
const setups = {}, frozen = /~still$/.test(location.hash), hashed = () => decodeURIComponent(location.hash.slice(1)).replace(/~still$/, '');
let canvas, scenes = [], cur = -1, still = false, scale = 1, zoom = null, sheet = false, tool = '', notesWin = null, began = 0, vt = null;

/* ---------- reading short attribute lists ---------- */
function split(text, sep) {                 // split on sep, but not inside quotes or brackets
  const out = []; let deep = 0, quote = '', part = '';
  for (const c of text) {
    if (quote) { if (c === quote) quote = ''; } else if (/["'`]/.test(c)) quote = c; else if (/[([{]/.test(c)) deep++; else if (/[)\]}]/.test(c)) deep--;
    if (c === sep && !deep && !quote) { out.push(part); part = ''; } else part += c;
  }
  return [...out, part].map(s => s.trim()).filter(Boolean);
}
const pairs = text => split(text, ';').map(s => { const i = s.indexOf(':'); return [s.slice(0, i).trim(), s.slice(i + 1).trim()]; });
function cues(text) {                       // "1: a=1; b=2; 3: c=1"  ->  {1: 'a=1; b=2', 3: 'c=1'}
  const out = {}; let k = null;
  for (const s of split(text || '', ';')) { const m = s.match(/^(\d+)\s*:(?!:)\s*([\s\S]*)$/); if (m) { k = +m[1]; out[k] = m[2]; } else if (k != null) out[k] += '; ' + s; }
  return out;
}
const range = t => { const [a, b] = String(t).split('-'); return [Number(a), b == null ? null : b.trim() ? Number(b) : Infinity]; };   // "0-0" is only the start, "2-" is from 2 on

/* ---------- names that expressions can use ---------- */
const fmt = (n, d = 0) => Number(n).toLocaleString(H.dataset.locale || 'en-IN', { minimumFractionDigits: d, maximumFractionDigits: d });
const tools = {
  fmt, clamp, lerp: (a, b, t) => a + (b - a) * t,
  map: (v, a, b, c, d) => c + (d - c) * clamp((v - a) / (b - a), 0, 1),
  mix: (a, b, t) => `color-mix(in oklab, ${b} ${clamp(t, 0, 1) * 100}%, ${a})`,
  go: (id, s = 0) => Stage.go(id, s), next: () => Stage.next(), reset: () => Stage.reset(),
};
const allowed = new Set('Math Number String Array Object Date JSON parseInt parseFloat isNaN isFinite Infinity NaN undefined Intl Boolean console document window setTimeout Set Map RegExp'.split(' '));

/* ---------- a scene ---------- */
class Scene {
  constructor(el, i) {
    this.el = el; this.i = i; this.id = el.id || (el.id = 'scene-' + (i + 1)); this.html = el.innerHTML; this.clean = true; this.now = -1; this.undo = [];
    this.say = (() => { try { return JSON.parse(el.dataset.say || '[]'); } catch { return []; } })();
    let top = +(el.dataset.steps || 0);
    for (const e of [el, ...all('[data-step],[data-focus],[data-mark]', el)]) {
      if (e.dataset.step) { const [a, b] = range(e.dataset.step); if (isNaN(a)) oops('#' + this.id, `data-step="${e.dataset.step}" is not a number`); else top = Math.max(top, a, b != null && isFinite(b) ? (this.say.length ? b : b + 1) : 0); }
      if (e.dataset.focus) e.dataset.focus.split(/[\s,]+/).forEach(v => (top = Math.max(top, ...range(v).filter(x => x != null && isFinite(x)))));
      if (e.dataset.mark) top = Math.max(top, ...Object.keys(cues(e.dataset.mark)).map(Number));
    }
    // step>0 or step==2 inside a live value also means that such a click exists
    for (const e of [el, ...all('[data-class],[data-style],[data-show],[data-attr],[data-text],[data-html],[data-plot]', el)]) for (const k of ['class', 'style', 'show', 'attr', 'text', 'html', 'plot']) for (const m of (e.dataset[k] || '').matchAll(/\bstep\s*(>=|===?|>)\s*(\d{1,2})\b(?!\.)/g)) top = Math.max(top, +m[2] + (m[1] === '>' ? 1 : 0));
    this.cue = cues(el.dataset.do); this.cam = cues(el.dataset.cam);
    this.last = Math.max(top, this.say.length - 1, ...Object.keys(this.cue).map(Number), ...Object.keys(this.cam).map(Number));
  }
  where(e) { return `#${this.id}` + (e && e !== this.el ? ` <${e.tagName.toLowerCase()}${e.id ? '#' + e.id : e.getAttribute('class') ? '.' + e.getAttribute('class').split(' ')[0] : ''}>` : ''); }

  /* values */
  compile(code, e, what, act) {
    let f; const at = `${this.where(e)} ${what}="${code.length > 60 ? code.slice(0, 58) + '…' : code}"`;
    try { f = new Function('$', '$el', '$event', act ? `with($){${code}}` : `with($){return (${code})}`); }
    catch (x) { oops(at, 'cannot be read. ' + x.message); return () => undefined; }
    return ev => { try { return f.call(e, this.scope, e, ev); } catch (x) { oops(at, x.message); } };
  }
  values() {
    const v = {}, me = this;
    const run = this.compile;
    this.raw = v;
    this.vars = new Proxy(v, { set(t, k, x) { if (typeof x === 'number' && isNaN(x)) oops(me.where(), `the value ${String(k)} became NaN (not a number)`); if (t[k] !== x) { t[k] = x; me.stale(); } return true; } });
    const extra = { to: (name, x, ms) => me.to(name, x, ms), get step() { return Math.max(0, me.now); }, get time() { return me.clock(); } };
    this.scope = new Proxy({}, {
      has: (_, k) => typeof k === 'string' && k !== '$' && k !== '$el' && k !== '$event',
      get: (_, k) => { if (typeof k === 'symbol') return undefined; if (k in v) return v[k]; if (k in extra) return extra[k]; if (k in tools) return tools[k]; if (allowed.has(k)) return window[k]; throw new Error(typeof window[k] === 'function' ? `"${k}" is a function of the page's own script, which an expression does not see by itself. Hand it in: data-vars="${k}=(...a) => window.${k}(...a)"` : `unknown name "${k}". A value: declare it with data-vars="${k}=0". A function of the page's own script: write it as "function ${k}(…)" in the head and hand it in with data-vars="${k}=(...a) => window.${k}(...a)"`); },
      set: (_, k, x) => { if (!(k in v)) throw new Error(`unknown name "${k}". Declare it: data-vars="${k}=0"`); me.drop(k); me.vars[k] = x; return true; },
    });
    /* a value that a control or a click sets needs no declaration: it starts at 0 */
    for (const e of [this.el, ...all('*', this.el)]) for (const [k, c] of Object.entries(e.dataset)) {
      const names = k === 'var' ? [c] : k === 'pull' || k === 'turn' ? [c.trim().split(/\s+/)[0]] : k === 'click' || k === 'do' ? [...c.replace(/'[^']*'|"[^"]*"/g, '').matchAll(/(?:^|[;:|(,?{])\s*([A-Za-z_]\w*)\s*[-+*/]?=(?![=>])/g)].map(m => m[1]).concat([...c.matchAll(/\bto\(\s*['"](\w+)['"]/g)].map(m => m[1])) : [];
      for (const n of names) if (/^[A-Za-z_]\w*$/.test(n) && !(n in extra) && !(n in tools) && !allowed.has(n)) v[n] = 0;
    }
    for (const s of split(this.el.dataset.vars || '', ';')) {
      const m = s.match(/^([A-Za-z_]\w*)\s*=\s*([\s\S]+)$/);
      if (!m) { oops(this.where(), `data-vars: cannot read "${s}". Write name=value; name=value`); continue; }
      if (m[1] in extra || m[1] in tools) { oops(this.where(), `data-vars: "${m[1]}" is already used by the stage. Pick another name.`); continue; }
      v[m[1]] = 0; v[m[1]] = run.call(this, m[2], this.el, 'data-vars')();
    }
  }
  clock() { this.ticks = true; return still ? 1 : (performance.now() - this.born) / 1000; }
  stale() { if (this.queued) return; this.queued = true; queueMicrotask(() => { this.queued = false; this.paint(); }); }
  drop(name) { const m = this.moves && this.moves.get(name); if (m) { m.dead = true; this.moves.delete(name); } }
  to(name, x, ms = 700) {                   // glide a value
    if (!(name in this.raw)) { oops(this.where(), `to('${name}', …): unknown name. Declare it in data-vars.`); return; }
    this.drop(name); const a = +this.raw[name];
    if (still || calm() || !ms) { this.vars[name] = x; return; }
    const m = { dead: false }, t0 = performance.now(); this.moves.set(name, m);
    const go = t => { if (m.dead || !this.live) return; const p = clamp((t - t0) / ms, 0, 1), k = p < .5 ? 4 * p ** 3 : 1 - (-2 * p + 2) ** 3 / 2; this.vars[name] = p < 1 ? a + (x - a) * k : x; if (p < 1) requestAnimationFrame(go); else this.moves.delete(name); };
    requestAnimationFrame(go);
  }
  swing(name, x, secs, lo, hi) {            // let go: back to rest like something that floats or hangs on a spring
    this.drop(name); if (still || calm()) { this.vars[name] = x; return; }
    const m = { dead: false }, a = +this.raw[name] - x, t0 = performance.now(), k = 3.6 / secs, w = Math.PI * 2.6 / secs; this.moves.set(name, m);
    const go = t => { if (m.dead || !this.live) return; const s = Math.max(0, t - t0) / 1000, v = a * Math.exp(-k * s) * (Math.cos(w * s) + k / w * Math.sin(w * s)); if (s > secs * 1.6) { this.vars[name] = x; this.moves.delete(name); return; } this.vars[name] = clamp(x + v, lo, hi); requestAnimationFrame(go); };
    requestAnimationFrame(go);
  }
  paint() { if (this.live) for (const b of this.binds) b(); }
  bind(e, what, code, put) { const f = this.compile(code, e, what); let old = put; this.binds.push(() => { const v = f(); if (v !== old) { old = v; put(v); } }); }

  /* open and close */
  mount() {
    if (!this.clean) this.el.innerHTML = this.html;
    all('svg', this.el).forEach(e => { if (!e.ownerSVGElement && !e.matches('[data-click],[data-pull],[data-turn],[data-drag],[data-compare]') && getComputedStyle(e).pointerEvents === 'auto') e.setAttribute('data-through', ''); });   // empty parts of a drawing let the mouse through to a slider below
    this.clean = false; this.live = true; this.now = -1; this.born = performance.now(); this.binds = []; this.loops = []; this.stepFns = []; this.moves = new Map(); this.ticks = false; this.undo = [];
    this.values(); const el = this.el, W = q => [...(el.matches(q) ? [el] : []), ...all(q, el)];
    W('[data-text]').forEach(e => this.bind(e, 'data-text', e.dataset.text, v => (e.textContent = v ?? '')));
    W('[data-html]').forEach(e => this.bind(e, 'data-html', e.dataset.html, v => (e.innerHTML = v ?? '')));   // several lines, or shapes made from a value
    W('[data-show]').forEach(e => this.bind(e, 'data-show', e.dataset.show, v => flip(e, 'show', !!v)));
    W('[data-class]').forEach(e => pairs(e.dataset.class).forEach(([k, c]) => this.bind(e, 'data-class', c, v => e.classList.toggle(k, !!v))));
    W('[data-style]').forEach(e => pairs(e.dataset.style).forEach(([k, c]) => this.bind(e, 'data-style', c, v => e.style.setProperty(k, v))));
    W('[data-attr]').forEach(e => pairs(e.dataset.attr).forEach(([k, c]) => this.bind(e, 'data-attr', c, v => (v === false || v == null ? e.removeAttribute(k) : e.setAttribute(k, v)))));
    W('[data-var]').forEach(e => this.input(e));
    W('[data-click]').forEach(e => {
      const f = this.compile(e.dataset.click, e, 'data-click', true);
      if (e.tagName !== 'BUTTON') { e.setAttribute('role', 'button'); e.tabIndex = 0; }
      e.addEventListener('click', ev => { ev.stopPropagation(); f(ev); });
    });
    W('[data-stagger]').forEach(e => [...e.children].forEach((c, i) => c.style.setProperty('--wait', i * (+e.dataset.stagger || 90) + 'ms')));
    W('[data-delay]').forEach(e => e.style.setProperty('--wait', e.dataset.delay + 'ms'));
    W('[data-fx~="draw"]').forEach(e => (/^(path|line|polyline|polygon|circle|ellipse|rect)$/.test(e.tagName) ? [e] : all('path,line,polyline,polygon,circle,ellipse,rect', e)).forEach(p => { p.setAttribute('pathLength', 1); p.classList.add('st-draw'); }));
    for (const k in parts) W(`[data-${k}]`).forEach(e => { try { parts[k](e, this); } catch (x) { oops(`${this.where(e)} data-${k}`, x.message); } });
    if (setups[this.id]) try { setups[this.id](this.api()); } catch (x) { oops(`Stage.scene('${this.id}')`, x.message); }
    this.paint();
  }
  close() { this.live = false; this.undo.forEach(f => f()); this.undo = []; this.el.innerHTML = this.html; this.clean = true; this.el.removeAttribute('data-now'); }
  input(e) {
    const k = e.dataset.var; if (!(k in this.raw)) { oops(this.where(e), `data-var="${k}": declare it in data-vars on the scene.`); return; }
    const box = e.type === 'checkbox', num = /range|number/.test(e.type);
    if (e.type === 'range' && isNaN(+this.raw[k])) oops(this.where(e), `data-var="${k}" must start as a number.`);
    if (e.type === 'range' && !e.hasAttribute('step')) e.step = 'any';
    e.addEventListener('input', () => { this.drop(k); this.vars[k] = box ? e.checked : num ? +e.value : e.value; });
    this.binds.push(() => { const v = this.raw[k]; if (box) e.checked = !!v; else if (+e.value !== +v || !num) { if (D.activeElement !== e || num) e.value = v; } if (e.type === 'range') e.style.setProperty('--fill', (e.value - e.min) / ((e.max || 100) - e.min) * 100 + '%'); });
  }
  api() {
    const s = this;
    return {
      el: s.el, vars: s.vars, $: q => s.el.querySelector(q), $$: q => all(q, s.el), to: (n, x, ms) => s.to(n, x, ms), fmt, clamp,
      get step() { return Math.max(0, s.now); }, get still() { return still; },
      loop: f => s.loops.push(f),           // f(seconds, delta) on every frame while the scene is open
      onStep: f => s.stepFns.push(f),       // f(step)
      on: (t, ev, f, o) => { (typeof t === 'string' ? all(t, s.el) : [t]).forEach(x => { x.addEventListener(ev, f, o); s.undo.push(() => x.removeEventListener(ev, f, o)); }); },
      canvas: q => { const c = typeof q === 'string' ? s.el.querySelector(q) : q, w = c.clientWidth || c.width, h = c.clientHeight || c.height, k = clamp(scale * devicePixelRatio, 1, 2.5); c.width = w * k; c.height = h * k; c.style.width = w + 'px'; c.style.height = h + 'px'; const x = c.getContext('2d'); x.scale(k, k); return { ctx: x, w, h }; },
    };
  }
  step(n) {
    const back = n < this.now; if (back) { still = true; H.classList.add('st-still'); this.mount(); }
    const from = this.now; this.now = n; this.el.dataset.now = n;
    all('[data-step]', this.el).forEach(e => { const [a, b] = range(e.dataset.step); flip(e, 'step', n >= a && (b == null || n <= b)); });
    let any = false; const f = all('[data-focus]', this.el), on = e => e.dataset.focus.split(/[\s,]+/).some(v => { const [a, b] = range(v); return b == null ? n === a : n >= a && n <= b; });
    f.forEach(e => (any = any || on(e))); f.forEach(e => e.toggleAttribute('data-dim', any && !on(e)));
    for (let i = from + 1; i <= n; i++) if (this.cue[i]) this.compile(this.cue[i], this.el, `data-do step ${i}`, true)();
    for (let i = n; i >= 0; i--) if (this.cam[i] || i === 0) { if (this.cam[i] || Object.keys(this.cam).length) this.shoot(this.cam[i] || 'all'); break; }
    all('[data-mark]', this.el).forEach(e => { const c = cues(e.dataset.mark), k = Object.keys(c).map(Number).filter(x => x <= n).pop(), set = new Set(); (c[k] || '').split(/[\s,]+/).filter(Boolean).forEach(v => { const [a, b] = range(v); for (let i = a; i <= (b ?? a); i++) set.add(i); }); all('.st-line', e).forEach((l, i) => l.toggleAttribute('data-dim', set.size > 0 && !set.has(i + 1))); });
    this.stepFns.forEach(f => { try { f(n); } catch (x) { oops(`Stage.scene('${this.id}') onStep`, x.message); } });
    this.paint();
    if (back) { void this.el.offsetWidth; requestAnimationFrame(wake); }
  }
  shoot(text) {                             // camera: "#valve 2.4" or "all"
    const w = this.el.querySelector('.world'); if (!w) { oops(this.where(), 'data-cam needs one <div class="world"> around the picture.'); return; }
    const m = text.trim().match(/^(\S+)(?:\s+([\d.]+))?/); if (m[1] === 'all') { w.style.transform = 'none'; return; }
    const t = this.el.querySelector(m[1]); if (!t) { oops(this.where(), `data-cam: nothing matches ${m[1]}`); return; }
    const a = w.getBoundingClientRect(), b = t.getBoundingClientRect(), k = a.width / w.offsetWidth, z = +(m[2] || 2), CW = canvas.offsetWidth, CH = canvas.offsetHeight;
    const cx = (b.left + b.width / 2 - a.left) / k, cy = (b.top + b.height / 2 - a.top) / k;
    w.style.transform = `translate(${clamp(CW / 2 - cx * z, CW - w.offsetWidth * z, 0)}px, ${clamp(CH / 2 - cy * z, CH - w.offsetHeight * z, 0)}px) scale(${z})`;
  }
}
function flip(e, why, on) {                 // an element is visible when its step and its data-show both allow it
  const off = (e._off = e._off || {}); off[why] = !on; const hide = Object.values(off).some(Boolean), was = e.hasAttribute('data-off');
  e.toggleAttribute('data-off', hide); if (was && !hide || !hide && e._type && !e._typed) { e._typed = true; e._type && e._type(); } if (hide) e._typed = false;
}

/* ---------- ready-made parts ---------- */
const S = (tag, at, parent, text) => { const e = D.createElementNS(NS, tag); for (const k in at) e.setAttribute(k, at[k]); if (text != null) e.textContent = text; if (parent) parent.append(e); return e; };
function hold(e, scene, move, up) {         // drag that also works with touch
  e.classList.add('st-grab'); e.style.touchAction = 'none';
  e.addEventListener('pointerdown', d => { if (d.button) return; d.preventDefault(); d.stopPropagation(); try { e.setPointerCapture(d.pointerId); } catch {} e.classList.add('held');
    const mv = m => move(m, d), end = u => { e.classList.remove('held'); e.removeEventListener('pointermove', mv); e.removeEventListener('pointerup', end); e.removeEventListener('pointercancel', end); if (up) up(u, d); };
    e.addEventListener('pointermove', mv); e.addEventListener('pointerup', end); e.addEventListener('pointercancel', end); move(d, d); });
}
const known = (scene, k, what) => { if (!(k in scene.raw)) throw new Error(`"${k}" is not declared in data-vars.`); };
const parts = {
  pull(e, scene) {                          // data-pull="level 0 100 y": a handle that moves along its parent and sets a value; data-back="20 2": let go, and it swings back to 20 in about 2 seconds
    const [k, a, b, axis] = e.dataset.pull.trim().split(/\s+/), lo = +a, hi = +b, y = axis === 'y'; known(scene, k); if (isNaN(hi)) throw new Error('write data-pull="name min max" or "name min max y"');
    const [home, calmIn = 2] = (e.dataset.back || '').trim().split(/\s+/).map(Number); if (e.dataset.back != null && (!e.dataset.back.trim() || !(home >= Math.min(lo, hi) && home <= Math.max(lo, hi)) || !(calmIn > 0))) throw new Error(`write data-back="REST" or "REST SECONDS", with REST between ${a} and ${b}`);
    if (getComputedStyle(e.parentElement).position === 'static') e.parentElement.style.position = 'relative'; e.style.position = 'absolute';
    scene.binds.push(() => { const p = (scene.raw[k] - lo) / (hi - lo) * 100; e.style[y ? 'bottom' : 'left'] = p + '%'; });
    e.style.translate = y ? '0 50%' : '-50% 0';
    e._try = p => { scene.drop(k); scene.vars[k] = lo + (hi - lo) * p; };
    hold(e, scene, m => { const r = e.parentElement.getBoundingClientRect(); e._try(clamp(y ? (r.bottom - m.clientY) / r.height : (m.clientX - r.left) / r.width, 0, 1)); }, e.dataset.back == null ? null : () => scene.swing(k, home, calmIn, Math.min(lo, hi), Math.max(lo, hi)));
  },
  turn(e, scene) {                          // data-turn="heat 0 10": a knob, from -135 to 135 degrees
    const [k, a, b] = e.dataset.turn.trim().split(/\s+/), lo = +a, hi = +b; known(scene, k); if (isNaN(hi)) throw new Error('write data-turn="name min max"');
    scene.binds.push(() => (e.style.rotate = -135 + 270 * (scene.raw[k] - lo) / (hi - lo) + 'deg')); e.classList.add('st-turn');
    e._try = p => { scene.drop(k); scene.vars[k] = lo + (hi - lo) * p; };
    let last, acc;
    hold(e, scene, (m, d) => { const r = e.getBoundingClientRect(), g = Math.atan2(m.clientY - r.top - r.height / 2, m.clientX - r.left - r.width / 2) * 180 / Math.PI; if (m === d) { last = g; acc = (scene.raw[k] - lo) / (hi - lo) * 270; return; } let dg = g - last; dg -= Math.round(dg / 360) * 360; last = g; acc = clamp(acc + dg, 0, 270); e._try(acc / 270); });
  },
  compare(e, scene) {                       // two layers with a divider to drag
    if (e.children.length < 2) throw new Error('needs two children: before and after'); const top = e.children[1], bar = D.createElement('div'); bar.className = 'st-bar'; e.append(bar); e.classList.add('st-compare');
    const set = p => { top.style.clipPath = `inset(0 0 0 ${p * 100}%)`; bar.style.left = p * 100 + '%'; }; set((+e.dataset.compare || 50) / 100); e._try = set;
    hold(e, scene, m => { const r = e.getBoundingClientRect(); set(clamp((m.clientX - r.left) / r.width, 0, 1)); });
  },
  drag(e, scene) {                          // data-drag="name" fits data-drop="name"
    const zones = () => all('[data-drop]', scene.el), k = e.dataset.drag; if (!zones().some(z => z.dataset.drop.split(/\s+/).includes(k))) throw new Error(`no element has data-drop="${k}"`);
    let dx = 0, dy = 0, done = false, x0 = 0, y0 = 0; const put = (x, y) => { dx = x; dy = y; e.style.translate = `${x}px ${y}px`; };
    const land = z => { const a = e.getBoundingClientRect(), b = z.getBoundingClientRect(); put(dx + (b.left + b.width / 2 - a.left - a.width / 2) / scale, dy + (b.top + b.height / 2 - a.top - a.height / 2) / scale); done = true; e.classList.add('right'); z.classList.add('filled'); if (z.dataset.dropped) scene.compile(z.dataset.dropped, z, 'data-dropped', true)(); };
    e._try = () => { if (!done) land(zones().find(z => z.dataset.drop.split(/\s+/).includes(k))); };
    hold(e, scene, (m, d) => { if (done) return; if (m === d) { x0 = dx; y0 = dy; } put(x0 + (m.clientX - d.clientX) / scale, y0 + (m.clientY - d.clientY) / scale); }, m => {
      if (done) return; const z = zones().find(z => { const r = z.getBoundingClientRect(); return m.clientX > r.left && m.clientX < r.right && m.clientY > r.top && m.clientY < r.bottom; });
      if (z && z.dataset.drop.split(/\s+/).includes(k)) land(z); else { e.classList.add('back'); if (z) e.classList.add('wrong'); put(0, 0); setTimeout(() => e.classList.remove('back', 'wrong'), 500); } });
  },
  flow(e, scene) {                          // things that travel along a path
    const p = scene.el.querySelector(e.dataset.flow); if (!p || !p.getTotalLength) throw new Error(`nothing drawable matches ${e.dataset.flow}`);
    const L = p.getTotalLength(), n = +(e.dataset.count || 8), rate = scene.compile(e.dataset.rate || '160', e, 'data-rate'), kids = [...e.children], grow = +(e.dataset.grow || 0); let pos = 0;
    const dots = Array.from({ length: n }, () => { const g = S('g', {}, e); kids.length ? kids.forEach(c => g.append(c.cloneNode(true))) : S('circle', { r: e.dataset.r || 8 }, g); return g; }); kids.forEach(c => c.remove());
    const put = () => dots.forEach((g, i) => { const at = (((pos + i * L / n) % L) + L) % L, q = p.getPointAtLength(at); let r = ''; if (e.dataset.turned != null) { const z = p.getPointAtLength(Math.min(L, at + 1)), y = p.getPointAtLength(Math.max(0, at - 1)); r = ` rotate(${Math.atan2(z.y - y.y, z.x - y.x) * 180 / Math.PI})`; } const k = grow ? 1 + (grow - 1) * at / L : 1; g.setAttribute('transform', `translate(${q.x} ${q.y})${r}${grow ? ` scale(${k})` : ''}`); g.style.opacity = grow ? clamp(at / 24, 0, 1) * (1 - at / L) : clamp(Math.min(at, L - at) / 24, 0, 1); });
    scene.loops.push((t, dt) => { pos += (+rate() || 0) * dt; put(); }); put();
  },
  plot(e, scene) {                          // live curves: data-plot="a*x ; b" data-x="0 30 years" data-y="0 100 ₹"
    const ax = (t, d) => { const m = (t || d).trim().split(/\s+/); return [+m[0], +m[1], m.slice(2).join(' ')]; }, [x0, x1, xn] = ax(e.dataset.x, '0 10'), [y0, y1, yn] = ax(e.dataset.y, '0 10'), code = split(e.dataset.plot, ';');
    const W = e.clientWidth, HH = e.clientHeight; if (!W || HH < 60) throw new Error('give the element a width and a height'); const fs = parseFloat(getComputedStyle(e).fontSize), l = fs * 3.4, b = fs * 2.6, t = fs * 1.7, r = fs * 1.5;
    const X = v => l + (v - x0) / (x1 - x0) * (W - l - r), Y = v => HH - b - (v - y0) / (y1 - y0) * (HH - b - t), s = S('svg', { width: W, height: HH, viewBox: `0 0 ${W} ${HH}`, class: 'st-plot' }, e), T = (a, x, y, an, c = 'st-tick') => S('text', { x, y, 'text-anchor': an, class: c, fill: 'currentColor' }, s, a);
    const nice = v => fmt(v, Math.abs(v) < 10 && v % 1 ? 1 : 0);
    for (let i = 0; i <= 4; i += 2) { const v = y0 + (y1 - y0) * i / 4; S('line', { x1: l, x2: W - r, y1: Y(v), y2: Y(v), class: 'st-grid' }, s); T(nice(v), l - fs * .5, Y(v) + fs * .35, 'end'); const u = x0 + (x1 - x0) * i / 4; T(nice(u) + (i === 4 && xn ? ' ' + xn : ''), i === 4 ? W - r * .3 : X(u), HH - b + fs * 1.4, i === 4 ? 'end' : 'middle'); }
    if (yn) T(yn, l, fs * .95, 'start');
    const id = 'pc' + Math.random().toString(36).slice(2, 8), cl = S('clipPath', { id }, S('defs', {}, s)); S('rect', { x: l, y: t - 6, width: W - l - r + 6, height: HH - b - t + 12 }, cl);
    const ps = code.map((c, i) => ({ f: scene.compile(`(x => (${c}))`, e, 'data-plot'), p: S('path', { class: `st-curve st-curve${i + 1}`, fill: 'none', 'clip-path': `url(#${id})`, style: `stroke:var(--c${i + 1}, ${i ? 'currentColor' : 'var(--accent, currentColor)'})` }, s) }));
    const dot = e.dataset.dot ? scene.compile(e.dataset.dot, e, 'data-dot') : null, line = dot && S('line', { class: 'st-at', y1: t, y2: HH - b }, s), ds = dot ? ps.map((_, i) => S('circle', { r: fs * .38, class: 'st-dot', style: `fill:var(--c${i + 1}, ${i ? 'currentColor' : 'var(--accent, currentColor)'})` }, s)) : [];
    scene.binds.push(() => { const end = dot && 'trace' in e.dataset ? clamp(+dot(), x0, x1) : x1; ps.forEach(q => { const f = q.f(); if (!f) return; let d = ''; try { for (let i = 0; i <= 96; i++) { const x = x0 + (end - x0) * i / 96, y = f(x); d += (d ? 'L' : 'M') + X(x).toFixed(1) + ' ' + clamp(Y(y), -999, 9999).toFixed(1); } } catch (x) { oops(`${scene.where(e)} data-plot`, x.message); } if (/NaN/.test(d)) oops(`${scene.where(e)} data-plot`, 'the curve gives NaN'); else q.p.setAttribute('d', d); q.fn = f; });
      if (dot) { const x = clamp(+dot(), x0, x1); line.setAttribute('x1', X(x)); line.setAttribute('x2', X(x)); ds.forEach((c, i) => { const y = ps[i].fn && ps[i].fn(x); c.setAttribute('cx', X(x)); c.setAttribute('cy', clamp(Y(y), t, HH - b) || 0); }); } });
  },
  code(e) {                                 // code with colour and numbered lines
    const src = e.textContent.replace(/^\n|\s+$/g, ''), kw = /\b(def|class|return|import|from|for|while|if|elif|else|in|not|and|or|with|as|try|except|raise|lambda|None|True|False|const|let|var|function|new|await|async|export|default|null|true|false|public|private|static|void|int|string|SELECT|FROM|WHERE|JOIN|GROUP|ORDER|BY|INSERT|UPDATE|print)\b/;
    const re = new RegExp(`(#[^\\n]*|\\/\\/[^\\n]*|--[^\\n]*)|("(?:[^"\\\\\\n]|\\\\.)*"|'(?:[^'\\\\\\n]|\\\\.)*'|\`[^\`]*\`)|(\\b\\d[\\d._]*\\b)|${kw.source}|([A-Za-z_]\\w*)(?=\\()`, 'g'); e.textContent = '';
    src.split('\n').forEach(l => { const d = D.createElement('span'); d.className = 'st-line'; let i = 0; for (const m of l.matchAll(re)) { d.append(l.slice(i, m.index)); const s = D.createElement('span'); s.className = m[1] ? 'c-note' : m[2] ? 'c-str' : m[3] ? 'c-num' : m[4] ? 'c-key' : 'c-fn'; s.textContent = m[0]; d.append(s); i = m.index + m[0].length; } d.append(l.slice(i) || (i ? '' : ' ')); e.append(d); });
  },
  type(e, scene) {                          // types itself when it appears; its place is reserved from the start
    const full = e.textContent, a = D.createElement('span'), b = D.createElement('span'); b.style.visibility = 'hidden'; e.textContent = ''; e.append(a, b); let run = 0; a.textContent = full;
    e._type = () => { if (still || calm()) { a.textContent = full; b.textContent = ''; return; } const me = ++run, t0 = performance.now(), v = +e.dataset.type || 40, go = t => { if (me !== run || !scene.live) return; const n = Math.min(full.length, Math.floor((t - t0) / 1000 * v)); a.textContent = full.slice(0, n); b.textContent = full.slice(n); if (n < full.length) requestAnimationFrame(go); }; go(t0); };
    if (e.dataset.step == null && e.dataset.show == null) requestAnimationFrame(e._type);
  },
};

/* ---------- moving between scenes ---------- */
function show(i, step) {
  if (cur >= 0 && scenes[cur] !== scenes[i]) scenes[cur].close();
  cur = i; const s = scenes[i]; scenes.forEach((x, j) => x.el.toggleAttribute('data-live', j === i)); H.dataset.scene = s.id;
  s.mount(); all('[data-step]', s.el).forEach(e => flip(e, 'step', false)); clearInk();
  if (step > 0) { const was = still; still = true; H.classList.add('st-still'); s.step(step); void s.el.offsetWidth; if (!was) requestAnimationFrame(wake); }
  else if (still) s.step(0); else { void s.el.offsetWidth; s.step(0); }
  mark(); tell();
}
function mark() { try { history.replaceState(null, '', `#${scenes[cur].id}.${scenes[cur].now}`); } catch {} }
const names = (el, on) => { const seen = new Set(); all('[data-morph]', el).forEach(e => { const n = e.dataset.morph; e.style.viewTransitionName = on && !seen.has(n) && !e.closest('[data-off]') ? n : ''; seen.add(n); }); };
function go(to, step = 0) {
  let i = typeof to === 'number' ? to : scenes.findIndex(s => s.id === to); if (i < 0) { oops(`go('${to}')`, 'no scene has that id'); return; } i = clamp(i, 0, scenes.length - 1);
  if (step === 'last') step = scenes[i].last; step = clamp(step, 0, scenes[i].last); if (sheet) overview(false); if (zoom) { zoom = null; layout(); }
  if (i === cur) { if (step !== scenes[i].now) scenes[i].step(step); mark(); tell(); return; }
  if (vt) try { vt.skipTransition(); } catch {}
  if (still || calm() || cur < 0 || !D.startViewTransition || D.hidden) { show(i, step); return; }
  H.dataset.move = scenes[Math.max(i, cur)].el.dataset.move || H.dataset.moves || 'fade'; H.dataset.way = i > cur ? 'on' : 'back';
  names(scenes[cur].el, true);
  const v = (vt = D.startViewTransition(() => { names(scenes[cur].el, false); show(i, step); names(scenes[i].el, true); }));
  v.ready.catch(() => {}); v.finished.catch(() => {}).finally(() => { if (vt === v) vt = null; if (scenes[i].live) names(scenes[i].el, false); });
}
const next = () => { const s = scenes[cur]; if (s.now < s.last) go(cur, s.now + 1); else if (cur < scenes.length - 1) go(cur + 1); };
const back = () => { const s = scenes[cur]; if (s.now > 0) go(cur, s.now - 1); else if (cur > 0) go(cur - 1, 'last'); };
function reset() { const i = cur; if (!H.hasAttribute('data-check') && !frozen) still = false; show(i, 0); }

/* ---------- fitting the window, overview ---------- */
function layout() {   // for a picture (frozen) the window is a little larger than the stage, and the picture is cut from the top left
  if (H.hasAttribute('data-check')) return; const W = canvas.offsetWidth, HH = canvas.offsetHeight; scale = Math.min(innerWidth / W, innerHeight / HH, frozen ? 1 : 1e9);
  const x = frozen ? 0 : (innerWidth - W * scale) / 2, y = frozen ? 0 : (innerHeight - HH * scale) / 2; let t = `translate(${x}px, ${y}px) scale(${scale})`;
  if (zoom) t = `translate(${x + W * scale / 2 - clamp(zoom.x, W / 4, W * 3 / 4) * scale * 2}px, ${y + HH * scale / 2 - clamp(zoom.y, HH / 4, HH * 3 / 4) * scale * 2}px) scale(${scale * 2})`;
  canvas.style.transform = t;
}
function overview(on, done) {
  if (on === sheet) return; const back = done || [cur, scenes[cur].now]; sheet = on; H.toggleAttribute('data-sheet', on); still = true; H.classList.add('st-still');
  if (on) {
    const n = Math.ceil(Math.sqrt(scenes.length)), rows = Math.ceil(scenes.length / n), tall = frozen && canvas.offsetHeight > canvas.offsetWidth, W = canvas.offsetWidth, HH = canvas.offsetHeight, g = 36, k = Math.min((W - g * (n + 1)) / n / W, (HH - g * (rows + 1)) / rows / HH);
    scenes.forEach((s, i) => { if (!s.live) { s.mount(); s.el.toggleAttribute('data-live', true); } s.step(Math.max(s.last, 0)); const c = i % n, r = Math.floor(i / n); s.el.style.transform = `translate(${g + c * (W * k + g)}px, ${(tall ? g : (HH - rows * (HH * k + g) + g) / 2) + r * (HH * k + g)}px) scale(${k})`; });
  } else { scenes.forEach(s => { s.close(); s.el.style.transform = ''; }); cur = back[0]; show(back[0], back[1]); }
  requestAnimationFrame(() => { if (!sheet) wake(); });
}

/* ---------- recording tools ---------- */
let ink, pen, veil, ring, mouse = [0, 0], idle;
const at = e => { const r = canvas.getBoundingClientRect(), k = r.width / canvas.offsetWidth; return [(e.clientX - r.left) / k, (e.clientY - r.top) / k]; };
function clearInk() { if (ink) ink.textContent = ''; }
function setTool(t) { tool = tool === t ? '' : t; H.dataset.tool = tool; if (tool === 'spot') light(); ring.style.translate = `${mouse[0]}px ${mouse[1]}px`; }
function light() { veil.style.background = `radial-gradient(circle at ${mouse[0]}px ${mouse[1]}px, transparent 0 ${170 * scale}px, rgb(0 0 0 / .72) ${215 * scale}px)`; }
function toolsUp() {
  ink = S('svg', { id: 'st-ink' }, canvas); veil = D.createElement('div'); veil.id = 'st-veil'; ring = D.createElement('div'); ring.id = 'st-ring'; D.body.append(veil, ring);
  addEventListener('pointermove', e => { mouse = [e.clientX, e.clientY]; H.classList.remove('st-idle'); clearTimeout(idle); idle = setTimeout(() => H.classList.add('st-idle'), 2500); if (tool === 'spot') light(); if (tool === 'ring') ring.style.translate = `${mouse[0]}px ${mouse[1]}px`; if (pen) { const [x, y] = at(e); pen.d += `L${x.toFixed(1)} ${y.toFixed(1)}`; pen.p.setAttribute('d', pen.d); } });
  addEventListener('pointerdown', e => { if (tool === 'pen' && !e.button) { e.preventDefault(); e.stopPropagation(); const [x, y] = at(e); pen = { d: `M${x} ${y}L${x + .1} ${y}`, p: S('path', {}, ink) }; } }, true);
  addEventListener('pointerup', e => { if (pen) { pen = null; e.stopPropagation(); } }, true);
}
const busy = 'a,button,input,select,textarea,label,video,audio,[data-click],[data-pull],[data-turn],[data-compare],[data-drag],[data-live-area],[contenteditable]';
const HELP = [['→ or Space, or click an empty place', 'next step'], ['←', 'one step back'], ['Shift + → / ←', 'next / previous scene'], ['R', 'start this scene again, for a retake'], ['N', 'notes window: your script, a clock and what to click'], ['F', 'full screen'], ['O', 'overview of all scenes'], ['D', 'draw on the picture; C clears'], ['S', 'spotlight that follows the mouse'], ['P', 'ring around the mouse'], ['Z', 'zoom in where the mouse is; Z again to go back'], ['I', 'flash everything that can be clicked'], ['H', 'this help']];
function help() { let h = D.getElementById('st-help'); if (h) { h.remove(); return; } h = D.createElement('div'); h.id = 'st-help'; h.innerHTML = '<table>' + HELP.map(([a, b]) => `<tr><th>${a}</th><td>${b}</td></tr>`).join('') + '</table>'; h.onclick = e => { e.stopPropagation(); h.remove(); }; D.body.append(h); }
function key(e) {
  if (e.ctrlKey || e.metaKey || e.altKey || e.target && e.target.matches && e.target.matches('textarea,select,[contenteditable],input:not([type=range]):not([type=checkbox])')) return;
  const k = e.key.length === 1 ? e.key.toLowerCase() : e.key; let ok = true;
  if (k === 'Enter' && e.target.matches?.('[data-click]')) { e.target.click?.(); if (!e.target.click) e.target.dispatchEvent(new MouseEvent('click', { bubbles: true })); }
  else if (e.shiftKey && /Arrow(Right|Down)/.test(k)) go(cur + 1); else if (e.shiftKey && /Arrow(Left|Up)/.test(k)) go(cur - 1);
  else if (/^(ArrowRight|ArrowDown|PageDown| )$/.test(k)) next(); else if (/^(ArrowLeft|ArrowUp|PageUp|Backspace)$/.test(k)) back();
  else if (k === 'Home') go(0); else if (k === 'End') go(scenes.length - 1);
  else if (k === 'f') D.fullscreenElement ? D.exitFullscreen() : H.requestFullscreen?.().catch(() => {});
  else if (k === 'o') overview(!sheet); else if (k === 'r') reset(); else if (k === 'n') notes(); else if (k === 'h' || k === '?') help();
  else if (k === 'd') setTool('pen'); else if (k === 's') setTool('spot'); else if (k === 'p') setTool('ring'); else if (k === 'c') clearInk();
  else if (k === 'z') { zoom = zoom ? null : (([x, y]) => ({ x, y }))(at({ clientX: mouse[0], clientY: mouse[1] })); canvas.classList.add('st-glide'); layout(); setTimeout(() => canvas.classList.remove('st-glide'), 700); }
  else if (k === 'i') { H.classList.add('st-hint'); setTimeout(() => H.classList.remove('st-hint'), 1400); }
  else if (k === 'Escape') { D.getElementById('st-help')?.remove(); if (tool) setTool(tool); if (sheet) overview(false); if (zoom) { zoom = null; layout(); } }
  else ok = false;
  if (ok) e.preventDefault();
}

/* ---------- notes window: only you see it ---------- */
const esc = s => String(s).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
const label = e => (e.getAttribute('aria-label') || e.dataset.tip || e.textContent || e.dataset.var || e.dataset.pull || e.dataset.turn || e.id || '').trim().replace(/\s+/g, ' ').slice(0, 40);
function notes() {
  if (notesWin && !notesWin.closed) { notesWin.focus(); return; } notesWin = window.open('', 'stage-notes', 'width=720,height=640'); if (!notesWin) { alert('The browser blocked the notes window. Allow pop-ups for this page, then press N again.'); return; }
  const d = notesWin.document; d.open(); d.write(`<!doctype html><title>Notes</title><style>body{margin:0;padding:22px 28px;background:#14161a;color:#f2f2ee;font:400 30px/1.45 system-ui,sans-serif}#bar{display:flex;justify-content:space-between;font-size:17px;color:#a9adb5;margin-bottom:16px}.old{color:#767b85}.now{font-size:34px}.box{margin-top:20px;padding:12px 16px;border:1px solid #3a3f49;border-radius:8px;font-size:19px;color:#d6d9df}h4{margin:0 0 4px;font-size:15px;color:#a9adb5;font-weight:500}p{margin:0 0 12px}</style><div id=bar><span id=where></span><span id=clock></span></div><div id=body></div>`); d.close();
  notesWin.addEventListener('keydown', key); began = began || Date.now(); tell();
}
function tell() {
  if (!notesWin || notesWin.closed || cur < 0) return; const s = scenes[cur], d = notesWin.document, say = s.say, side = s.el.querySelector('.notes'), nx = s.now < s.last ? say[s.now + 1] : scenes[cur + 1] && scenes[cur + 1].say[0];
  d.getElementById('where').textContent = `Scene ${cur + 1} of ${scenes.length} · step ${s.now} of ${s.last}`;
  const can = all(busy, s.el).filter(e => !e.closest('[data-off]')).map(label).filter(Boolean);
  d.getElementById('body').innerHTML = say.slice(0, s.now).map(t => `<p class=old>${esc(t)}</p>`).join('') + `<p class=now>${esc(say[s.now] || (side ? side.textContent.trim() : '') || '(no words for this step)')}</p>` + (s.el.dataset.tip ? `<div class=box><h4>Do this</h4>${esc(s.el.dataset.tip)}</div>` : '') + (can.length ? `<div class=box><h4>Can be clicked or dragged now</h4>${can.slice(0, 12).map(esc).join(' · ')}</div>` : '') + (nx ? `<div class=box><h4>Next</h4>${esc(nx)}</div>` : '');
}
setInterval(() => { if (notesWin && !notesWin.closed) { const t = Math.floor((Date.now() - began) / 1000); notesWin.document.getElementById('clock').textContent = `${Math.floor(t / 60)}:${String(t % 60).padStart(2, '0')}`; } }, 500);

/* ---------- start ---------- */
let lastT = 0;
function frame(t) {
  const dt = Math.min(.05, (t - lastT) / 1000 || 0); lastT = t;
  for (const s of scenes) if (s.live) { for (const f of s.loops) try { f((t - s.born) / 1000, dt); } catch (x) { oops(`Stage.scene('${s.id}') loop`, x.message); s.loops = s.loops.filter(g => g !== f); } if (s.ticks) s.paint(); }
  requestAnimationFrame(frame);
}
const Stage = (window.Stage = {
  scene(id, f) { setups[id] = f; }, go, next, back, reset, overview,
  get scenes() { return scenes; }, get at() { return [cur, scenes[cur] && scenes[cur].now]; }, flip,
  still(on) { still = on; H.classList.toggle('st-still', on); }, flush() { scenes.forEach(s => s.live && s.paint()); },
});
addEventListener('error', e => oops('script', e.message + (e.lineno ? ` (line ${e.lineno} of the finished page)` : '')));
D.addEventListener('DOMContentLoaded', () => (window.igReady || Promise.resolve()).then(() => {
  canvas = D.getElementById('canvas'); scenes = all('.scene', canvas).filter(e => e.parentElement === canvas).map((e, i) => new Scene(e, i));
  if (!scenes.length) { oops('page', 'there is no <section class="scene"> directly inside <main id="canvas">'); return; }
  for (const id in setups) if (!scenes.some(s => s.id === id)) oops(`Stage.scene('${id}')`, 'no scene has that id');
  toolsUp(); layout(); addEventListener('resize', layout); addEventListener('keydown', key); addEventListener('hashchange', () => { if (hashed() === 'sheet') { overview(true); return; } const [i, s] = place(); if (i !== cur || s !== scenes[cur].now) go(i, s); });
  let down = null; addEventListener('pointerdown', e => (down = e.target)); addEventListener('click', e => { if (e.button || tool === 'pen' || D.getElementById('st-help')) return; if (sheet) { const s = e.target.closest('.scene'); if (s) go(scenes.findIndex(x => x.el === s)); return; } if (H.dataset.clicks === 'off' || !e.target.closest || e.target.closest(busy) || down && down.closest && down.closest(busy)) return; next(); });
  D.addEventListener('pointerup', () => D.activeElement && D.activeElement.type === 'range' && D.activeElement.blur());
  const place = () => { const [id, n] = hashed().split('.'); const i = scenes.findIndex(s => s.id === id); return [Math.max(0, i), i < 0 ? 0 : clamp(+n || 0, 0, scenes[i].last)]; };
  const sheetFirst = hashed() === 'sheet', [i, s] = place(); if (frozen) { still = true; H.classList.add('st-still'); } show(i, s); requestAnimationFrame(frame); H.dataset.ready = '1'; if (sheetFirst) overview(true); (window.stageGo || (() => {}))();
}));
})();
