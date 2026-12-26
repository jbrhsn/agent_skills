/* slide-studio check. Runs only in the check page. Walks through every step, moves every
   control to its limits, presses every button, and measures the picture each time. */
(() => {
'use strict';
const D = document, H = D.documentElement, found = { errors: new Map(), notes: new Map() }, wait = ms => new Promise(r => setTimeout(r, ms));
const add = (list, where, msg) => { const m = found[list]; if (!m.has(msg)) m.set(msg, []); if (!m.get(msg).includes(where)) m.get(msg).push(where); };
const CONTROL = '[data-click],input,select,[data-pull],[data-turn],[data-compare],[data-drag]';
const name = e => (e.id ? '#' + e.id : e.getAttribute('aria-label') || e.textContent.trim().replace(/\s+/g, ' ').slice(0, 28) || e.dataset.var || e.dataset.pull || e.dataset.turn || (e.getAttribute('class') || e.tagName).split(' ')[0]);
const kind = e => e.dataset.pull ? 'handle' : e.dataset.turn ? 'knob' : e.dataset.compare != null ? 'divider' : e.dataset.drag ? 'piece' : e.type === 'range' ? 'slider' : e.dataset.click ? 'button' : 'input';
const seen = e => !e.closest('[data-off]') && getComputedStyle(e).visibility === 'visible' && e.getBoundingClientRect().width > 1;
const state = s => s.el.innerHTML.replace(/<text[^>]*><\/text>/g, '') + [...s.el.querySelectorAll('input')].map(i => i.value + i.checked).join() + s.el.getAttribute('style') + s.el.className;
function keepOut() {
  const c = D.getElementById('canvas'), W = c.offsetWidth, T = c.offsetHeight;
  return (H.dataset.keep || '').split('|').map(t => t.trim()).filter(Boolean).map(t => {
    const m = t.match(/^(top|bottom)(?:-(left|right))?\s+(\d+)(?:\s*x\s*(\d+))?$/); if (!m) { add('errors', 'page', `data-keep="${t}" cannot be read. Write "bottom-right 420x300" or "bottom 120".`); return null; }
    const w = m[2] ? +m[3] : W, h = m[2] ? +(m[4] || m[3]) : +m[3]; return { t, x: m[2] === 'right' ? W - w : 0, y: m[1] === 'bottom' ? T - h : 0, w, h };
  }).filter(Boolean);
}
function covers(e) {        // what lies on top of a control, tried at 7 points along it
  const r = e.getBoundingClientRect(), hits = []; let tried = 0; if (e.dataset.compare != null || r.width < 8) return '';
  for (let k = 1; k <= 7; k++) { const x = r.x + r.width * k / 8, y = r.y + r.height / 2, t = D.elementFromPoint(x, y); if (!t) continue; tried++; if (t !== e && !e.contains(t) && !t.contains(e) && !t.closest('label')?.contains(e)) hits.push('.' + ((t.closest('[class]') || t).getAttribute('class') || t.tagName).split(' ')[0]); }
  return tried > 3 && hits.length > tried / 2 ? [...new Set(hits)].slice(0, 2).join(', ') : '';
}
async function run() {
  const thin = []; let demos = 0; const scenes = Stage.scenes, out = [], maps = [], keep = keepOut(); let used = 0;
  const measure = (where, last) => {
    const r = igAudit(); r.errors.forEach(e => add('errors', where, e.msg)); r.notes.forEach(n => { if (last || !/^(empty|flat|al\d|tc|gap)/.test(n.key)) add('notes', where, n.msg); });
    for (const k of keep) for (const b of r.boxes || []) if (!b.ok && b.x < k.x + k.w && b.x + b.w > k.x && b.y < k.y + k.h && b.y + b.h > k.y) add('errors', where, `"${b.t.trim().slice(0, 36)}" lies in the area kept free (${k.t}). Move it out.`);
    if (Stage.at[0] >= 0) { const c = D.getElementById('canvas').getBoundingClientRect(); scenes[Stage.at[0]].el.querySelectorAll('[data-thing]').forEach(e => { if (!seen(e) || /big/.test(e.dataset.ok || '')) return; const b = e.getBoundingClientRect(), k = c.width / D.getElementById('canvas').offsetWidth || 1; if (b.height > c.height * 1.15 && b.width > c.width * .5) add('errors', where, `the ${e.dataset.thing} is ${Math.round(b.width / k)}×${Math.round(b.height / k)} px, larger than the canvas, so nobody can tell what it is. Use a smaller scale, also at the largest value of a slider. If that is the idea: data-ok="big" on it.`); }); }
    return r;
  };
  const code = where => { stageErrors.forEach(m => add('errors', where, m)); stageErrors.length = 0; };
  code('page'); (window.igErrors || []).forEach(m => add('errors', 'page', m));
  for (let i = 0; i < scenes.length; i++) {
    const s = scenes[i], tag = n => `${s.id}.${n}`, controls = []; let old = '', final;
    for (let n = 0; n <= s.last; n++) {
      Stage.still(true); Stage.go(i, n); Stage.flush(); if (!n) await wait(s.loops.length ? 80 : 0); code(tag(n));
      const now = state(s); if (n && now === old) add(s.stepFns.length || s.el.querySelector('canvas') ? 'notes' : 'errors', tag(n), `step ${n} changes nothing on screen, so the click looks broken. Give something data-step="${n}", data-focus, data-do or data-cam, or join its words to the step before.`); old = now;
      const r = measure(tag(n), n === s.last); final = r;
      const fresh = r.words - (n ? s._words : 0); s._words = r.words; if (fresh > 45) add('notes', tag(n), `${fresh} words appear at once. While people read they do not listen. Say it, and show the picture and a few words.`);
      s.el.querySelectorAll(CONTROL).forEach(e => { if (seen(e)) { const hid = covers(e); if (hid) add('errors', tag(n), `${kind(e)} "${name(e)}" lies under ${hid}, so it can hardly be seen or used. Move one of them, or show the control only at its own steps: data-step="0-1".`); const all = [...s.el.querySelectorAll(CONTROL)], k = all.indexOf(e); if (!controls.some(c => c.k === k)) controls.push({ k, n, name: name(e), kind: kind(e) }); } });
    }
    const act = async (c, does, f) => {        // start fresh each time, then do one thing
      Stage.still(true); Stage.reset(); if (c.n) Stage.go(i, c.n); Stage.flush(); const e = s.el.querySelectorAll(CONTROL)[c.k]; if (!e) return true; const before = state(s), where = `${tag(c.n)}, ${c.kind} "${c.name}"${does}`;
      f(e); Stage.flush(); if (e.type === 'range' || !scenes[i].live) await 0; code(where); const changed = state(s) !== before || !s.live || Stage.at[0] !== i; if (s.live && Stage.at[0] === i && c.kind !== 'divider') measure(where, false);   // a divider is meant to hide one side
      if (Stage.at[0] !== i) Stage.go(i, c.n); return changed;
    };
    for (const c of controls.slice(0, 24)) {
      used++; const e0 = s.el.querySelectorAll(CONTROL)[c.k], r = e0 && e0.getBoundingClientRect(), where = `${tag(c.n)}, ${c.kind} "${c.name}"`;
      if (r && c.kind !== 'input' && Math.min(r.width, r.height) < 48 && r.width) add('notes', where, `only ${Math.round(r.width)}×${Math.round(r.height)} px. A target of 60 px or more is easier to hit while you talk.`);
      let any = false;
      if (e0 && e0.type === 'range') for (const p of [0, .5, 1]) any = await act(c, ` at ${['the minimum', 'the middle', 'the maximum'][p * 2]}`, e => { const a = +(e.min || 0), b = +(e.max || 100); e.value = a + (b - a) * p; e.dispatchEvent(new Event('input', { bubbles: true })); if (Math.abs(p - .5) < .1) e.blur(); }) || any;
      else if (e0 && e0._try && c.kind !== 'piece') for (const p of [0, .5, 1]) any = await act(c, ` at ${['its start', 'the middle', 'its end'][p * 2]}`, e => e._try(p)) || any;
      else if (e0 && e0._try) any = await act(c, ' in place', e => e._try());
      else if (e0 && e0.type === 'checkbox') any = await act(c, ' switched', e => e.click());
      else if (e0 && e0.dataset.click) any = await act(c, ' pressed', e => e.dispatchEvent(new MouseEvent('click', { bubbles: true })));
      else any = true;
      if (!any) add(s.stepFns.length || s.loops.length ? 'notes' : 'errors', where, 'using it changes nothing on screen.');
      if (e0 && (e0.type === 'range' || c.kind === 'handle' || c.kind === 'knob')) { const v = e0.dataset.var || (e0.dataset.pull || e0.dataset.turn).split(/\s+/)[0], tied = new RegExp(`\\b${v}\\b`), rest = s.html.replace(/data-(var|pull|turn|vars)="[^"]*"/g, ''); const draw = (rest.match(/\bdata-(?!(?:text|do|click|step|tip|lines|fmt)=)[\w-]+="[^"]*"/g) || []).filter(t => !/^data-html/.test(t) || /(<|&lt;)(g|path|rect|circle|ellipse|line|use|svg|div|i|span|img)\b/.test(t)).join(' '), css = [...D.querySelectorAll('style')].some(t => t.textContent.includes(`--${v}`)), more = new RegExp(`=[^;]*\\b${v}\\b`).test(s.el.dataset.vars || ''); if (!e0.querySelector('svg,img,canvas') && tied.test(rest) && !tied.test(draw) && !css && !more && !s.stepFns.length && !s.loops.length) add('notes', where, `moving it changes only words and numbers; the picture stands still. Tie the drawing to "${v}" too: data-style="--level: ${v} / ${e0.max || 100}" and use var(--level) in its CSS (references/slides_stage.md, Live values).`);
      if (!tied.test(rest) && !s.stepFns.length && !s.loops.length) add('errors', where, `it changes "${v}", but nothing in the scene uses "${v}". Use it in data-style, data-text, data-plot, data-class or data-show.`); }
    }
    Stage.still(true); Stage.reset();
    const big = [...s.el.querySelectorAll('[data-thing]')].some(e => { const r = e.getBoundingClientRect(), c = D.getElementById('canvas').getBoundingClientRect(); return r.width * r.height > c.width * c.height * .1; });   // a ready object counts when it is large
    const own = [...s.el.querySelectorAll('svg path,svg circle,svg ellipse,svg polygon,svg polyline,svg line,svg rect,svg use')].filter(e => !e.closest('[data-chart],[data-plot],defs,symbol,clipPath,mask,pattern,marker')).reduce((n, e) => { const t = e.tagName === 'use' && D.getElementById((e.getAttribute('href') || e.getAttribute('xlink:href') || '').slice(1)); return n + (t ? Math.max(1, t.querySelectorAll('path,circle,ellipse,polygon,polyline,line,rect,use').length) : 1); }, 0) + (big ? 14 : 0);
    if (own < 14 && !s.el.querySelector('canvas,img,video,[data-chart],[data-plot],[data-code],[data-type],[data-compare]')) thin.push(s.id);
    s.el.querySelectorAll('*').forEach(e => { if (!e.closest('pre,code,[data-code],[data-type],script,style') && [...e.childNodes].some(n => n.nodeType === 3 && /<\/?(br|b|i|span|em|strong|p)\b[^>]*>/i.test(n.data))) add('errors', s.id, `the tag itself is visible in "${e.textContent.trim().slice(0, 40)}". data-text writes plain text: use data-html.`); });
    if (s.last) { const lost = [...s.el.querySelectorAll('input[type=range][data-var]')].map(e => e.dataset.var).filter((v, i, a) => a.indexOf(v) === i && !new RegExp(`to\\(\\s*['"\x60]${v}['"\x60]|(^|[;:\\s])${v}\\s*=(?!=)`).test([...s.el.querySelectorAll('[data-do]')].map(e => e.dataset.do).concat(s.el.dataset.do || '').join(' '))); if (lost.length && !s.stepFns.length) add('notes', s.id, `clicks never move ${lost.map(v => `"${v}"`).join(', ')}: only the slider does. If a click reveals the answer, move the picture to it as well: data-do="1: to('${lost[0]}', VALUE, 1200)".`); }
    if (controls.length) demos++;
    out.push({ id: s.id, steps: s.last, controls: controls.length, words: final.words, say: s.say.length }); maps.push({ id: s.id, map: final.map, legend: final.legend, grid: final.grid });
    if (s.say.length && s.say.length <= s.last) add('notes', s.id, `${s.last + 1} states but words for ${s.say.length}. Steps ${s.say.length} to ${s.last} have nothing to say.`);
  }
  if (scenes.length > 3 && thin.length > scenes.length / 3 && !/plain/.test(D.getElementById('canvas').dataset.ok || '')) add('errors', 'page', `too many scenes are words and simple boxes: ${thin.join(', ')} (fewer than 14 drawn shapes each). Draw the real object of the scene, large: outline, light side, dark side, 3 details only it has (references/slides_drawing.md). If plain type is the idea, put data-ok="plain" on the main element.`);
  if (scenes.length > 2 && thin[0] === scenes[0].id && !/plain/.test(scenes[0].el.dataset.ok || '') && !/plain/.test(D.getElementById('canvas').dataset.ok || '')) add('errors', thin[0], 'the opening is only words. It decides if people stay: show the topic itself, drawn large and in motion, next to the question. If type alone is the idea, put data-ok="plain" on the scene.');
  if (scenes.length > 4 && demos === 1) add('notes', 'page', 'only one scene has something to move. Is there a second idea that would click if the speaker could change it?');
  const twins = []; maps.forEach((a, i) => maps.slice(i + 1).forEach(b => { let both = 0, one = 0; a.grid.forEach((r, y) => r.forEach((v, x) => { both += v & b.grid[y][x]; one += v | b.grid[y][x]; })); if (one > 20 && both / one > .72) twins.push(`${a.id} and ${b.id}`); }));
  if (twins.length > 1) add('notes', 'page', `these scenes have nearly the same layout: ${twins.join('; ')}. Change where the main thing sits, its size, or the kind of picture.`);
  if (scenes.length > 2 && !used) add('errors', 'page', 'nothing on this page can be used: no slider, button, handle or piece. A viewer sees a slide show. Choose the one or two ideas that change when something is moved, and let the speaker move it (references/slides_interactions.md).');
  maps.forEach(m => delete m.grid);
  return { scenes: out, maps, controls: used };
}
function finish(x) {
  const flat = m => [...m].map(([msg, w]) => { const more = w.length - 1; return `[${w[0]}${more > 0 ? ` and ${more} more` : ''}] ${msg}`; });
  const rep = (window.igReport = { scripts: window.pageFaults || [], errors: flat(found.errors), notes: flat(found.notes), ...x }), s = D.createElement('script');
  s.type = 'application/json'; s.id = 'ig-report'; s.textContent = 'IGREPORT' + btoa(unescape(encodeURIComponent(JSON.stringify(rep)))) + 'IGEND'; D.body.append(s);
}
let ran = false; const once = () => { if (ran) return; ran = true; setTimeout(() => run().then(finish, e => { add('errors', 'check', 'the check itself stopped: ' + e.message + ' ' + (e.stack || '').split('\n')[1]); finish({}); }), 30); };
window.stageGo = once;
addEventListener('load', () => setTimeout(() => { if (!ran) { ran = true; (window.stageErrors || []).forEach(m => add('errors', 'page', m)); add('errors', 'page', 'the stage did not start. Look for a script error, or a missing <main id="canvas"> or <section class="scene">.'); finish({}); } }, 6000));
})();
