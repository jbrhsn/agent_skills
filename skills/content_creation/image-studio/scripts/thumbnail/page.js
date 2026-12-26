// Places what the concept names, lets words grow into their box, draws arrows and marks, and measures. The findings, JSON, go into #found.
const stage = document.getElementById("stage"), W = innerWidth, H = innerHeight, bad = badParts;
if (["#wordless", "#ontop"].includes(location.hash)) stage.classList.add(location.hash.slice(1));
const nums = (el, name, n) => {
  const v = (el.getAttribute(name) || "").trim().split(/[\s,]+/).map(Number);
  if (v.length !== n || v.some(isNaN)) { bad.push(`<${el.localName} ${name}="${el.getAttribute(name)}"> needs ${n} numbers`); return null; }
  return v;
};
const css = (el, o) => Object.entries(o).forEach(([k, v]) => (el.style[k] = typeof v === "number" ? v + "px" : v));

// <repeat across="15" down="6" gap="10" skip="7,3">one cell</repeat>: the same thing many times, without the places named in skip (column,row)
for (const el of stage.querySelectorAll("repeat")) {
  const a = +el.getAttribute("across") || 1, d = +el.getAttribute("down") || 1, cell = el.innerHTML, gone = (el.getAttribute("skip") || "").split(/\s+/);
  if (a * d > 600) { bad.push(`<repeat> with ${a * d} cells is too much`); continue; }
  el.innerHTML = Array.from({ length: a * d }, (_, i) => `<div>${gone.includes(`${i % a + 1},${Math.floor(i / a) + 1}`) ? "" : cell}</div>`).join("");
  css(el, { display: "grid", gridTemplateColumns: `repeat(${a}, 1fr)`, gridTemplateRows: `repeat(${d}, 1fr)`, gap: +(el.getAttribute("gap") || 0) });
}
for (const el of stage.querySelectorAll("[at]")) {
  const v = nums(el, "at", 4);
  if (v) css(el, { left: v[0], top: v[1], width: v[2], height: v[3] });
}
// A person stands where their face shall be: face="centre-x centre-y height"
for (const el of stage.querySelectorAll("[face]")) {
  if (el.localName !== "img") { bad.push(`face="..." belongs on an <img> or a <mannequin>, not on <${el.localName}>`); continue; }
  const v = nums(el, "face", 3), p = PICTURES[el.getAttribute("src").split("/").pop()];
  if (!v) continue;
  if (!p || !p.face) { bad.push(`${el.getAttribute("src")}: no face is known in it; bring it in with \`pic\`, or place it with at="x y w h"`); continue; }
  const [fx, fy, fw, fh] = p.face, k = v[2] / fh, mirror = el.hasAttribute("flip"), cx = mirror ? p.size[0] - fx - fw / 2 : fx + fw / 2;
  css(el, { left: v[0] - cx * k, top: v[1] - (fy + fh / 2) * k, width: p.size[0] * k, height: p.size[1] * k });
}
for (const el of stage.querySelectorAll("[flip]")) el.style.transform = (el.style.transform || "") + " scaleX(-1)";
for (const el of stage.querySelectorAll("[turn]")) el.style.transform = (el.style.transform || "") + ` rotate(${+el.getAttribute("turn")}deg)`;

const draw = (el, inner) => { el.innerHTML = `<svg viewBox="0 0 ${W} ${H}" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round">${inner}</svg>`; };
for (const el of stage.querySelectorAll("arrow")) {
  const a = nums(el, "from", 2), b = nums(el, "to", 2), w = +(el.getAttribute("width") || 16), bend = +(el.getAttribute("bend") || .25);
  if (!a || !b) continue;
  css(el, { left: 0, top: 0, width: W, height: H });
  const dx = b[0] - a[0], dy = b[1] - a[1], c = [(a[0] + b[0]) / 2 - dy * bend, (a[1] + b[1]) / 2 + dx * bend];
  const t = Math.atan2(b[1] - c[1], b[0] - c[0]), s = w * 3.1, p = q => [b[0] - s * Math.cos(t + q), b[1] - s * Math.sin(t + q)], end = [b[0] - s * .55 * Math.cos(t), b[1] - s * .55 * Math.sin(t)];
  draw(el, `<path d="M${a} Q${c} ${end}" stroke-width="${w}"/><path d="M${p(.56)} L${b} L${p(-.56)} Z" fill="currentColor" stroke-width="${w * .5}"/>`);
}
for (const el of stage.querySelectorAll("ring, cross, tick")) {
  const v = nums(el, "at", 4), w = +(el.getAttribute("width") || 14);
  if (!v) continue;
  const [x, y, a, b] = v, pt = (p, q) => `${x + p * a},${y + q * b}`;
  css(el, { left: 0, top: 0, width: W, height: H });
  draw(el, el.localName === "ring" ? `<path stroke-width="${w}" d="M${pt(.62, .03)} C${pt(.2, -.05)} ${pt(-.04, .28)} ${pt(.01, .55)} C${pt(.06, .92)} ${pt(.4, 1.03)} ${pt(.62, .99)} C${pt(.95, .92)} ${pt(1.05, .6)} ${pt(.98, .4)} C${pt(.9, .1)} ${pt(.6, -.03)} ${pt(.36, .08)}"/>`
    : el.localName === "cross" ? `<path stroke-width="${w}" d="M${pt(0, 0)} L${pt(1, 1)} M${pt(1, 0)} L${pt(0, 1)}"/>`
    : `<path stroke-width="${w}" d="M${pt(0, .55)} L${pt(.36, .95)} L${pt(1, .05)}"/>`);
}

const ready = new Promise(done => document.readyState === "complete" ? done() : addEventListener("load", done));      // not img.decode(): the page's clock can run out before it answers
document.fonts.ready.then(async () => {
  for (const el of stage.querySelectorAll(".words")) {
    const span = document.createElement("span");
    span.append(...el.childNodes); el.append(span);
    if (/[\u0590-\u109f\u1780-\u17ff]/.test(el.textContent)) el.classList.add("tall");
    if (el.getAttribute("font")) el.style.fontFamily = `'${el.getAttribute("font")}'`;
  }
  await Promise.all([...stage.querySelectorAll(".words, .tag")].map(e => { const s = getComputedStyle(e); return document.fonts.load(`${s.fontWeight} 80px ${s.fontFamily}`, e.textContent); }));
  for (const el of stage.querySelectorAll(".words")) {
    const span = el.firstElementChild, w = el.clientWidth, h = el.clientHeight, side = el.getAttribute("align") || "left";
    css(el, { justifyContent: { left: "flex-start", center: "center", right: "flex-end" }[side], textAlign: side, alignItems: { top: "flex-start", middle: "center", bottom: "flex-end" }[el.getAttribute("stand") || "middle"] });
    let lo = 8, hi = +(el.getAttribute("max") || 700);
    while (hi - lo > .5) {
      const mid = (lo + hi) / 2;
      el.style.fontSize = mid + "px";
      span.offsetWidth <= w && span.offsetHeight <= h ? (lo = mid) : (hi = mid);
    }
    el.style.fontSize = lo + "px";
  }
  for (const el of stage.querySelectorAll("flow, sum[names]")) {    // names in a row have one size
    const all = [...el.querySelectorAll(el.localName === "flow" ? ":scope > .node > .words" : ":scope > .words:not([texture])")], least = Math.min(...all.map(e => parseFloat(e.style.fontSize)));
    for (const e of all) e.style.fontSize = least + "px";
  }
  for (const el of stage.querySelectorAll(".tag")) {                // a tag's words keep a margin inside it
    const r = document.createRange(); r.selectNodeContents(el);
    const k = Math.min(1, el.clientWidth * .86 / Math.max(1, r.getBoundingClientRect().width / (el.getBoundingClientRect().width / el.offsetWidth || 1)));
    if (k < 1 && el.clientWidth) el.style.fontSize = parseFloat(getComputedStyle(el).fontSize) * k + "px";
  }
  await ready;
  if (location.hash !== "#measure") return;
  // object-fit: contain leaves room beside the picture; this is the picture itself
  const shownBox = i => {
    const r = i.getBoundingClientRect(), k = Math.min(r.width / i.naturalWidth, r.height / i.naturalHeight);
    return getComputedStyle(i).objectFit !== "contain" ? box(r) : box({ left: r.left + (r.width - i.naturalWidth * k) / 2, top: r.top + (r.height - i.naturalHeight * k) / 2, width: i.naturalWidth * k, height: i.naturalHeight * k });
  };
  const box = r => [r.left, r.top, r.width, r.height].map(Math.round), out = { bad, words: [], pictures: [], main: [], things: 0, heads, small: [], chat: [...stage.querySelectorAll('chat .words')].map(e => e.textContent.trim()) };
  for (const g of stage.querySelectorAll("panels svg")) {               // a drawing lost in the middle of its panel
    const v = g.viewBox.baseVal, b = g.getBBox(), share = v && v.width ? Math.max(b.width / v.width, b.height / v.height) : 1;
    if (share > 0 && share < .6 && !g.querySelector("svg")) out.small.push(["the drawing in a panel", share]);
  }
  out.drawn = stage.querySelectorAll("img, svg, chat, window, question, repeat").length;
  const plates = [...stage.querySelectorAll("sticker, .tag, .card, .board, .node, .note, chat > say")];
  out.laps = [];
  for (const el of stage.querySelectorAll(".words")) for (const p of plates) {      // a label over the letters of other words; its colour can be theirs, so only the place tells
    if (p.contains(el) || !(el.compareDocumentPosition(p) & 4)) continue;
    const r = document.createRange(), q = p.getBoundingClientRect(); r.selectNodeContents(el);
    if ([...r.getClientRects()].some(t => Math.min(t.right, q.right) - Math.max(t.left, q.left) > 14 && Math.min(t.bottom - t.height * .2, q.bottom) - Math.max(t.top + t.height * .2, q.top) > 8)) out.laps.push(el.textContent.trim().replace(/\s+/g, " "));
  }
  out.said = [...stage.querySelectorAll(".words")].map(e => { const c = e.cloneNode(true); for (const b of c.querySelectorAll("br")) b.replaceWith(" "); return c.textContent; });
  for (const el of stage.querySelectorAll("*")) {
    if (el.closest("[texture]") || el.closest("svg") || ["STYLE", "SCRIPT"].includes(el.tagName)) continue;
    for (const n of el.childNodes) if (n.nodeType === 3 && n.textContent.trim()) {
      const r = document.createRange(), s = getComputedStyle(el); r.selectNodeContents(n);
      out.words.push({ text: n.textContent.trim().replace(/\s+/g, " "), box: box(r.getBoundingClientRect()), size: Math.round(parseFloat(s.fontSize)), colour: s.webkitTextFillColor, clip: s.backgroundClip === "text" });
    }
  }
  for (const t of stage.querySelectorAll("svg text")) if (!t.closest("[texture]")) out.words.push({ text: t.textContent.trim(), box: box(t.getBoundingClientRect()), size: Math.round(t.getBoundingClientRect().height * .85), colour: getComputedStyle(t).fill, clip: false });
  for (const i of stage.querySelectorAll("img")) {
    const r = i.getBoundingClientRect(), name = i.getAttribute("src").split("/").pop();
    out.pictures.push({ name, ok: i.naturalWidth > 0, natural: i.naturalWidth, vector: /\.svg$/i.test(name), box: box(r), flat: !i.closest("[turn], .card, .leaf, panels, repeat") && (PICTURES[name] || {}).flat || [], solid: !i.closest("[turn], .card, .leaf, panels, repeat, [texture]") && !!(PICTURES[name] || {}).solid, shown: shownBox(i), mirror: i.hasAttribute("flip") });
  }
  for (const m of stage.querySelectorAll("[main]")) out.main.push(box(m.getBoundingClientRect()));
  out.things = [...stage.children].filter(e => !e.matches(".ground, .vignette, .shade, .grain, style, script, [texture]")).length;
  document.getElementById("found").textContent = JSON.stringify(out).replaceAll("<", "\\u003c");
});
