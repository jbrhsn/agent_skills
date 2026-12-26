/* diagram-studio layout: proposes places for things. Uses Dagre (MIT, scripts/diagram/LICENSE-dagre.txt).
   DGL.plan(kind, nodes, links, W, H) -> {pos:{id:[cx,cy]}, crossings, through, fits}
   nodes [{id,w,h}], links [[a,b,labelW,labelH]]. Nothing here draws. */
(() => {
'use strict';
const KINDS = ['right', 'down', 'left', 'up', 'ring', 'hub'];
const side = (p, q, r) => (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]);
const cross = (a, b, c, d) => side(a, b, c) * side(a, b, d) < -1e-6 && side(c, d, a) * side(c, d, b) < -1e-6;
function hits(p, q, n, c) {               // does the line p-q pass through box n at centre c
  const x0 = c[0] - n.w / 2 + 6, x1 = c[0] + n.w / 2 - 6, y0 = c[1] - n.h / 2 + 6, y1 = c[1] + n.h / 2 - 6;
  for (let i = 1; i < 40; i++) { const x = p[0] + (q[0] - p[0]) * i / 40, y = p[1] + (q[1] - p[1]) * i / 40; if (x > x0 && x < x1 && y > y0 && y < y1) return true; }
  return false;
}
function ringOrder(nodes, links) {         // walk along the links, so neighbours in the loop sit side by side
  const left = new Set(nodes.map(n => n.id)), out = []; let at = nodes[0]?.id;
  while (left.size) {
    if (at == null || !left.has(at)) at = [...left][0];
    out.push(at); left.delete(at);
    at = links.find(l => l[0] === at && left.has(l[1]))?.[1] ?? links.find(l => l[1] === at && left.has(l[0]))?.[0];
  }
  return out;
}
function ellipse(ids, by, W, H, start = -90) {
  const mw = Math.max(...ids.map(i => by[i].w)), mh = Math.max(...ids.map(i => by[i].h)), pos = {};
  ids.forEach((id, i) => { const t = (start + 360 * i / ids.length) * Math.PI / 180; pos[id] = [W / 2 + Math.cos(t) * (W - mw) / 2, H / 2 + Math.sin(t) * (H - mh) / 2]; });
  return pos;
}
function flow(kind, nodes, links, W, H, way = {}) {
  const g = new dagre.graphlib.Graph({ multigraph: true }), flat = kind === 'right' || kind === 'left';
  const lab = Math.max(0, ...links.map(l => (flat ? l[2] : l[3]) || 0));
  g.setGraph({ rankdir: { right: 'LR', left: 'RL', down: 'TB', up: 'BT' }[kind], nodesep: 40, ranksep: Math.max(70, lab + 40), marginx: 0, marginy: 0, ranker: way.ranker || 'network-simplex', ...(way.greedy ? { acyclicer: 'greedy' } : {}) });
  g.setDefaultEdgeLabel(() => ({}));
  (way.turn ? [...nodes].reverse() : nodes).forEach(n => g.setNode(n.id, { width: n.w, height: n.h }));
  links.forEach((l, i) => { if (l[0] !== l[1]) g.setEdge(l[0], l[1], {}, 'e' + i); });
  dagre.layout(g);
  const raw = {}; nodes.forEach(n => { const v = g.node(n.id); raw[n.id] = [v.x, v.y]; });
  const fit = (k, size, key) => {          // use the whole room: move centres apart or together, never resize a thing
    const v = nodes.map(n => raw[n.id][k]), lo = Math.min(...v), hi = Math.max(...v);
    if (hi - lo < 1) return () => size / 2;
    const first = Math.max(...nodes.filter(n => raw[n.id][k] - lo < 1).map(n => n[key])) / 2, last = Math.max(...nodes.filter(n => hi - raw[n.id][k] < 1).map(n => n[key])) / 2;
    if (k === (flat ? 0 : 1)) {            // along the flow: each gap gets the room its own words need, the rest is shared out
      const at = [...new Set(v.map(Math.round))].sort((a, b) => a - b), col = z => at.indexOf(Math.round(z)), wide = at.map(a => Math.max(...nodes.filter(n => Math.round(raw[n.id][k]) === a).map(n => n[key])));
      const want = at.slice(1).map(() => 64); links.forEach(l => { const a = col(raw[l[0]][k]), b = col(raw[l[1]][k]); if (Math.abs(a - b) === 1) want[Math.min(a, b)] = Math.max(want[Math.min(a, b)], ((flat ? l[2] : l[3]) || 0) + 44); });
      const room = size - wide.reduce((a, b) => a + b, 0), sum = want.reduce((a, b) => a + b, 0);
      if (room > 0) { const gaps = want.map(w => room >= sum ? w + (room - sum) / want.length : w * room / sum), mid = []; let x = 0; wide.forEach((w, i) => { mid.push(x + w / 2); x += w + (gaps[i] || 0); }); return z => mid[col(z)]; }
    }
    return z => first + (z - lo) / (hi - lo) * (size - first - last);
  };
  const fx = fit(0, W, 'w'), fy = fit(1, H, 'h'), pos = {};
  nodes.forEach(n => { pos[n.id] = [fx(raw[n.id][0]), fy(raw[n.id][1])]; });
  const k = flat ? 1 : 0, near = Math.min(...nodes.map(n => flat ? n.h : n.w)) * .4; let row = [];      // almost in one row: make it one row
  [...nodes].sort((a, b) => pos[a.id][k] - pos[b.id][k]).concat(null).forEach(n => {
    if (n && row.length && pos[n.id][k] - pos[row[0].id][k] < near) return row.push(n);
    const ends = row.map(m => pos[m.id][k]), v = ends.find(z => row.some(m => pos[m.id][k] === z && (Math.abs(z - (flat ? m.h : m.w) / 2) < 1 || Math.abs((flat ? H : W) - z - (flat ? m.h : m.w) / 2) < 1))) ?? ends.reduce((a, b) => a + b, 0) / (ends.length || 1);
    row.forEach(m => { pos[m.id][k] = v; }); row = [n];
  });
  return pos;
}
function faults(pos, nodes, links) {       // straight lines that cross, or that pass through a thing
  let crossings = 0, through = 0;
  links.forEach((l, i) => {
    const p = pos[l[0]], q = pos[l[1]];
    links.slice(i + 1).forEach(m => { if (![m[0], m[1]].some(v => v === l[0] || v === l[1]) && cross(p, q, pos[m[0]], pos[m[1]])) crossings++; });
    nodes.forEach(n => { if (n.id !== l[0] && n.id !== l[1] && hits(p, q, n, pos[n.id])) through++; });
  });
  return { crossings, through };
}
const clash = (pos, nodes, n) => nodes.some(m => m !== n && Math.abs(pos[n.id][0] - pos[m.id][0]) < (n.w + m.w) / 2 + 24 && Math.abs(pos[n.id][1] - pos[m.id][1]) < (n.h + m.h) / 2 + 24);
function untangle(pos, nodes, links, W, H, flat) {   // move or swap things across the flow while that removes a fault
  const k = flat ? 1 : 0, size = flat ? H : W, key = flat ? 'h' : 'w', val = () => { const f = faults(pos, nodes, links); return f.crossings * 3 + f.through * 2; };
  let now = val();
  for (let round = 0; now > 0 && round < 4; round++) {
    const was = now;
    for (const n of nodes) {
      const home = pos[n.id]; let best = null;
      const spots = [...Array(9)].map((_, i) => n[key] / 2 + (size - n[key]) * i / 8).sort((a, b) => Math.abs(a - home[k]) - Math.abs(b - home[k]));
      for (const s of spots) { pos[n.id] = flat ? [home[0], s] : [s, home[1]]; if (clash(pos, nodes, n)) continue; const v = val(); if (v < (best ? best.v : now)) best = { v, p: pos[n.id] }; }
      pos[n.id] = best ? best.p : home; if (best) now = best.v;
      for (const m of nodes) { if (m === n || Math.abs(pos[m.id][1 - k] - pos[n.id][1 - k]) > 2) continue; const a = pos[n.id], b = pos[m.id]; pos[n.id] = b; pos[m.id] = a; const v = clash(pos, nodes, n) || clash(pos, nodes, m) ? 1e9 : val(); if (v < now) now = v; else { pos[n.id] = a; pos[m.id] = b; } }
    }
    if (now === was) break;
  }
  return now;
}
function bestFlow(kind, nodes, links, W, H) {        // Dagre's first answer is kept unless another start has fewer faults; the rest are offered as other ways
  const flat = kind === 'right' || kind === 'left', k = flat ? 1 : 0, size = flat ? H : W, key = flat ? 'h' : 'w', ways = [], seen = new Set();
  const add = (v, pos, late) => { const s = JSON.stringify(Object.values(pos).map(p => p.map(Math.round))); if (!seen.has(s)) { seen.add(s); ways.push({ v, pos, late }); } };
  for (const way of [{}, { turn: 1 }, { greedy: 1 }, { ranker: 'longest-path' }, { ranker: 'tight-tree', turn: 1 }, { greedy: 1, turn: 1 }]) { const pos = flow(kind, nodes, links, W, H, way); add(untangle(pos, nodes, links, W, H, flat), pos, 0); }
  ways.sort((a, b) => a.v - b.v);
  for (const w of ways.slice(0, 2)) for (const n of nodes) {          // a thing with one or two lines may also sit at the other edge
    if (links.filter(l => l[0] === n.id || l[1] === n.id).length > 2) continue;
    for (const s of [n[key] / 2, size - n[key] / 2]) { const c = w.pos[n.id], pos = { ...w.pos, [n.id]: flat ? [c[0], s] : [s, c[1]] }; if (clash(pos, nodes, n)) continue; const f = faults(pos, nodes, links); add(f.crossings * 3 + f.through * 2, pos, 1); }
  }
  ways.sort((a, b) => a.v - b.v || a.late - b.late);
  return { pos: ways[0].pos, others: ways.slice(1, 14).map(w => w.pos) };
}
function plan(kind, nodes, links, W, H) {
  if (!nodes.length) return { kind, pos: {}, crossings: 0, through: 0, fits: true };
  const by = Object.fromEntries(nodes.map(n => [n.id, n])); links = links.filter(l => by[l[0]] && by[l[1]]);
  let pos, others = [];
  if (kind === 'ring') pos = ellipse(ringOrder(nodes, links), by, W, H);
  else if (kind === 'hub') {
    const deg = n => links.filter(l => l[0] === n.id || l[1] === n.id).length, c = [...nodes].sort((a, b) => deg(b) - deg(a))[0];
    const rest = ringOrder(nodes.filter(n => n !== c), links.filter(l => l[0] !== c.id && l[1] !== c.id));
    pos = rest.length ? ellipse(rest, by, W, H, rest.length === 2 ? 180 : -90) : {}; pos[c.id] = [W / 2, H / 2];
  } else if (kind === 'lanes') {
    const room = W - nodes.reduce((a, n) => a + n.w, 0), gap = nodes.length > 1 ? room / (nodes.length - 1) : 0; let x = nodes.length > 1 ? 0 : room / 2;
    pos = {}; nodes.forEach(n => { pos[n.id] = [x + n.w / 2, H / 2]; x += n.w + gap; });
  } else ({ pos, others } = bestFlow(kind, nodes, links, W, H));
  let fits = true; const { crossings, through } = faults(pos, nodes, links);
  nodes.forEach((n, i) => {
    const c = pos[n.id];
    if (c[0] - n.w / 2 < -1 || c[1] - n.h / 2 < -1 || c[0] + n.w / 2 > W + 1 || c[1] + n.h / 2 > H + 1) fits = false;
    nodes.slice(i + 1).forEach(m => { const d = pos[m.id]; if (Math.abs(c[0] - d[0]) < (n.w + m.w) / 2 + 12 && Math.abs(c[1] - d[1]) < (n.h + m.h) / 2 + 12) fits = false; });
  });
  return { kind, pos, others, crossings, through, fits };
}
const cost = p => (p.fits ? 0 : 1000) + p.crossings * 3 + p.through * 2;
window.DGL = { plan, KINDS, cross, all: (n, l, W, H) => KINDS.map(k => plan(k, n, l, W, H)).sort((a, b) => cost(a) - cost(b)) };
})();
