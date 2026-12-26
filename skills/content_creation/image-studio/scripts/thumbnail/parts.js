// Ready-made things: each tag is turned into plain HTML and SVG before page.js places and measures. Colours come from the concept (--accent, --ink, ...).
const stageParts = document.getElementById("stage"), badParts = [];
const attr = (el, name, or = "") => el.getAttribute(name) ?? or;
const list = (el, name) => attr(el, name).split("|").map(t => t.trim()).filter(Boolean);
const esc = t => t.replace(/&/g, "&amp;").replace(/</g, "&lt;");
const oneOf = (el, name, all, or) => { const v = attr(el, name, or); if (all.includes(v)) return v; badParts.push(`<${el.localName} ${name}="${v}">: there is ${all.join(", ")}`); return or; };
const sizeOf = el => { const v = attr(el, "at").trim().split(/[\s,]+/).map(Number); return v.length === 4 && !v.some(isNaN) ? v : [0, 0, 600, 400]; };

// ---- <mannequin pose="point" face="950 300 330">: a wooden figure in the place of a person. Head 200 high, its middle at 0,0
const WOOD = ["#a5824f", "#dcbf8f", "#f3e2c2"];
const limb = (w, ...p) => { const d = "M" + p.map(q => q.join(" ")).join("L"); return [[w, WOOD[0], 0], [w * .84, WOOD[1], -.05], [w * .22, WOOD[2], -.2]].map(([s, c, o]) => `<path d="${d}" stroke="${c}" stroke-width="${s}" transform="translate(${o * w} ${o * w * .4})"/>`).join(""); };
const ball = (x, y, r) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${WOOD[0]}"/><circle cx="${x - r * .12}" cy="${y - r * .1}" r="${r * .84}" fill="${WOOD[1]}"/><circle cx="${x - r * .3}" cy="${y - r * .32}" r="${r * .26}" fill="${WOOD[2]}"/>`;
// a hand that leaves the wrist at x,y; turn 0 points down, 90 to the left, 180 up, 270 to the right; side -1 has the thumb on the other side
const hand = (x, y, turn, kind = "open", side = 1) => {
  const f = { open: [[-26, 100], [-9, 114], [9, 111], [25, 95]], point: [[-24, 132], [-6, 70], [10, 68], [24, 64]], fist: [[-24, 66], [-8, 72], [8, 71], [23, 64]] }[kind];
  const finger = ([a, b]) => `<path d="M${a} 48L${a * 1.12} ${b}" stroke="${WOOD[0]}" stroke-width="19"/><path d="M${a} 48L${a * 1.12} ${b}" stroke="${WOOD[1]}" stroke-width="14"/>`;
  return `<g transform="translate(${x} ${y}) rotate(${turn}) scale(${side} 1)">${f.map(finger).join("")}<path d="M-26 34L${kind === "open" ? "-58 66" : "-34 62"}" stroke="${WOOD[0]}" stroke-width="22"/><path d="M-26 34L${kind === "open" ? "-58 66" : "-34 62"}" stroke="${WOOD[1]}" stroke-width="16"/><rect x="-36" y="0" width="72" height="66" rx="27" fill="${WOOD[0]}"/><rect x="-33" y="2" width="63" height="60" rx="25" fill="${WOOD[1]}"/></g>`;
};
const arm = (a, b, c, w = 62) => limb(w, a, b) + limb(w * .86, b, c) + ball(...a, 42) + ball(...b, 33);
const DOWN = s => arm([150 * s, 214], [188 * s, 440], [172 * s, 640]) + hand(172 * s, 640, 0, "open", -s);
const POSES = {           // [left, right] of what is seen; behind the head, in front of it
  calm: [-260, 260, () => DOWN(-1) + DOWN(1), () => ""],
  back: [-260, 260, () => DOWN(-1) + DOWN(1), () => ""],
  point: [-560, 260, () => DOWN(1), () => arm([-150, 214], [-268, 350], [-400, 190]) + hand(-400, 190, 104, "point", -1)],
  think: [-260, 260, () => "", () => arm([-150, 214], [-196, 440], [40, 470]) + hand(40, 470, 278, "fist") + arm([150, 214], [184, 420], [66, 176]) + hand(66, 176, 150, "fist", -1)],
  hold: [-290, 290, () => "", () => arm([-150, 214], [-240, 420], [-150, 350]) + hand(-150, 350, 236, "open", 1) + arm([150, 214], [240, 420], [150, 350]) + hand(150, 350, 124, "open", -1)],
  shrug: [-440, 440, () => "", () => arm([-150, 214], [-218, 430], [-350, 300]) + hand(-350, 300, 112, "open", -1) + arm([150, 214], [218, 430], [350, 300]) + hand(350, 300, 248, "open", 1)],
};
for (const el of stageParts.querySelectorAll("mannequin, stick, question, trend, trail, dots, silhouette")) if (el.children.length) badParts.push(`<${el.localName}> holds other things; close it at once with </${el.localName}>`);
const heads = [];
for (const el of stageParts.querySelectorAll("mannequin")) {
  const pose = oneOf(el, "pose", Object.keys(POSES), "calm"), v = attr(el, "face").trim().split(/[\s,]+/).map(Number);
  el.removeAttribute("face");
  if (v.length !== 3 || v.some(isNaN)) { badParts.push(`<mannequin face="${v.join(" ")}"> needs 3 numbers: the middle of the head and its height`); continue; }
  v[1] -= v[2] * .165; v[2] *= 1.33;                             // a photo's face reaches from the forehead to the chin; the wooden head has the crown as well
  const [l, r, behind, front] = POSES[pose], k = v[2] / 200, flip = el.hasAttribute("flip"), back = pose === "back";
  Object.assign(el.style, { position: "absolute", left: v[0] + (flip ? -r : l) * k + "px", top: v[1] - 110 * k + "px", width: (r - l) * k + "px", height: 1010 * k + "px" });
  el.innerHTML = `<svg viewBox="${l} -110 ${r - l} 1010" width="100%" height="100%" fill="none" stroke-linecap="round" stroke-linejoin="round"><defs><linearGradient id="wood"><stop stop-color="${WOOD[2]}"/><stop offset=".42" stop-color="${WOOD[1]}"/><stop offset="1" stop-color="${WOOD[0]}"/></linearGradient></defs>
${limb(66, [0, 70], [0, 170])}${ball(0, 138, 40)}${behind()}
<path d="M-150 172Q0 128 150 172Q186 190 176 250L132 470Q0 520-132 470L-176 250Q-186 190-150 172Z" fill="url(#wood)"/>${ball(0, 512, 74)}<path d="M-128 560Q0 510 128 560L158 900H-158Z" fill="url(#wood)"/>
${back ? `<path d="M0 176V470" stroke="${WOOD[0]}" stroke-width="7"/><path d="M-96 236Q-54 300-62 372M96 236Q54 300 62 372" stroke="${WOOD[0]}" stroke-width="7"/>` : `<path d="M-120 262Q0 322 120 262M0 300V462" stroke="${WOOD[0]}" stroke-width="6"/>`}
<path d="M0-100C58-100 80-58 78-8C76 52 44 100 0 100C-44 100-76 52-78-8C-80-58-58-100 0-100Z" fill="url(#wood)"/>${back ? "" : `<path d="M0-98V98M-77-6Q0 22 77-6" stroke="${WOOD[0]}" stroke-width="4.5" opacity=".75"/>`}<ellipse cx="-34" cy="-52" rx="17" ry="25" fill="#fff" opacity=".38" transform="rotate(24 -34 -52)"/>
${front()}</svg>`;
  heads.push([v[0] - v[2] * .39, v[1] - v[2] / 2, v[2] * .78, v[2]].map(Math.round));
}

// ---- <stick pose="hold" mood="smile" at="..">: a figure drawn with a pen, large head, 200 x 300
const MOOD = {        // eyes, brows and mouth on a head of radius 58 at 100,66
  calm: ["M86 90Q100 94 116 89", ""], smile: ["M78 84Q100 108 122 84", ""], sad: ["M82 98Q100 82 118 98", "M74 44L88 38M126 44L112 38"], angry: ["M84 96Q100 86 118 94", "M72 40L92 50M128 40L108 50"],
  shock: ["O", "M74 36Q82 30 90 36M110 36Q118 30 126 36"], sly: ["M84 92Q106 98 120 80", "M72 42H92M108 46L128 38"], tired: ["M84 94Q92 88 100 94T116 94", "M72 50H92M108 50H128"],
};
const STICK = {       // body and limbs
  stand: ["smile", "M100 124V206M100 206L78 290M100 206L122 290M100 142L68 196M100 142L132 196"], sad: ["sad", "M100 124Q90 164 100 206M100 206L84 290M100 206L116 290M98 144L76 208M98 144L118 208"],
  cheer: ["smile", "M100 124V206M100 206L74 290M100 206L126 290M100 144L40 132L18 72M100 144L160 132L182 72"], point: ["calm", "M100 124V206M100 206L78 290M100 206L122 290M100 146L194 128M100 146L68 200"],
  hold: ["smile", "M100 124V206M100 206L78 290M100 206L122 290M100 146L150 164L186 118M100 146L68 200"], think: ["tired", "M100 124V206M100 206L78 290M100 206L122 290M100 146L150 170L124 126M100 146L66 184L132 188"],
  sit: ["calm", "M92 124V214M92 214H152V290M92 216H138M92 148L156 176M52 222H104M58 222V290"], phone: ["tired", "M100 124Q84 164 96 206M96 206L78 290M96 206L118 290M94 150L132 184L162 156"], walk: ["calm", "M100 124L96 206M96 206L132 240L126 290M96 206L72 246L36 276M99 146L138 178L160 160M99 146L66 180L44 204"],
};
for (const el of stageParts.querySelectorAll("stick")) {
  const pose = oneOf(el, "pose", Object.keys(STICK), "stand"), [own, d] = STICK[pose], [m, brow] = MOOD[oneOf(el, "mood", Object.keys(MOOD), own)];
  el.innerHTML = `<svg viewBox="0 0 200 300" width="100%" height="100%" fill="none" stroke="currentColor" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"><path d="${d}"/>${pose === "phone" ? '<rect x="152" y="112" width="30" height="52" rx="6" fill="var(--accent)" transform="rotate(18 167 138)"/>' : ""}<circle cx="100" cy="66" r="58" fill="var(--body-colour, #fff)"/><g stroke="none" fill="currentColor"><ellipse cx="82" cy="62" rx="6.5" ry="9"/><ellipse cx="118" cy="62" rx="6.5" ry="9"/></g>${m === "O" ? '<ellipse cx="100" cy="94" rx="9" ry="12" fill="currentColor" stroke="none"/>' : `<path d="${m}" stroke-width="7"/>`}${brow ? `<path d="${brow}" stroke-width="7"/>` : ""}</svg>`;
}

// ---- <silhouette kind="walk" at="..">: one dark shape without a face, in the colour of its text
const SHAPE = {
  walk: ["0 0 240 420", `<ellipse cx="128" cy="40" rx="25" ry="31"/><path d="M116 62H142V88H116Z"/><path d="M96 84Q128 70 158 86L166 214Q130 232 92 214Z"/><g fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round"><path stroke-width="27" d="M154 102L182 164L196 216M102 102L76 160L52 200"/><path stroke-width="37" d="M142 214L170 300L198 382"/><path stroke-width="37" d="M114 214L92 300L44 376"/><path stroke-width="21" d="M200 394H232M42 390L68 404"/></g>`],
  stand: ["0 0 200 420", `<ellipse cx="100" cy="40" rx="26" ry="32"/><path d="M87 62H113V88H87Z"/><path d="M56 92Q100 70 144 92L138 226H62Z"/><g fill="none" stroke="currentColor" stroke-linecap="round"><path stroke-width="27" d="M60 104L46 170L50 230M140 104L154 170L150 230"/><path stroke-width="39" d="M82 220L78 384M118 220L122 384"/><path stroke-width="21" d="M66 398H80M120 398H134"/></g>`],
  head: ["0 0 300 360", `<path d="M66 360C70 316 66 286 46 252C8 190 10 92 74 42C136-6 226 6 256 74C266 98 264 120 270 142C276 160 292 180 292 192C292 204 276 204 272 210C268 218 276 226 272 234C268 240 272 246 268 254C264 262 270 272 262 284C252 298 222 292 204 296C196 300 196 330 200 360Z"/>`],
};
for (const el of stageParts.querySelectorAll("silhouette")) {
  const [view, inner] = SHAPE[oneOf(el, "kind", Object.keys(SHAPE), "stand")];
  el.innerHTML = `<svg viewBox="${view}" width="100%" height="100%" preserveAspectRatio="xMidYMax meet" fill="currentColor">${inner}</svg>`;
}

// ---- <fan at=".." kind="wall" note="357K views">three to five results</fan>: pictures of what was made, as a curved wall or as a pile
for (const el of stageParts.querySelectorAll("fan")) {
  const [, , W, H] = sizeOf(el), kids = [...el.children], n = kids.length, pile = oneOf(el, "kind", ["wall", "pile"], "wall") === "pile";
  if (n < 2 || n > 5) { badParts.push(`<fan> takes 2 to 5 children, one for each result; it has ${n}`); continue; }
  const w = pile ? Math.min(H * .62, W * .52) : W / n * 1.06;
  kids.forEach((kid, i) => {
    const t = n > 1 ? i / (n - 1) * 2 - 1 : 0, box = document.createElement("div");
    box.className = "leaf";
    Object.assign(box.style, { position: "absolute", width: w + "px", height: H * (pile ? .9 : .82 + .16 * Math.abs(t)) + "px", left: (pile ? (W - w) * (t + 1) / 2 : i * W / n) + "px", top: H * (pile ? .04 + .05 * Math.abs(t) : .08 - .08 * Math.abs(t)) + "px", borderRadius: w * .07 + "px", zIndex: pile ? 9 - Math.round(Math.abs(t) * 4) : 1, transform: pile ? `rotate(${t * 9}deg)` : `perspective(${W * 1.4}px) rotateY(${-t * 24}deg)` });
    kid.replaceWith(box); box.append(kid);
    if (!kid.hasAttribute("at")) Object.assign(kid.style, { width: "100%", height: "100%" }), kid.localName === "img" ? kid.classList.add("cover") : kid.localName === "svg" && kid.setAttribute("preserveAspectRatio", "xMidYMid slice");
  });
  if (attr(el, "note")) { const h = Math.min(H * .17, 96), wide = Math.min(W * .62, attr(el, "note").length * h * .52 + h * .5); el.insertAdjacentHTML("beforeend", `<div class="note" at="${(W - wide) / 2} ${H * .74} ${wide} ${h}" style="z-index:12"><p class="words" align="center" at="${h * .2} ${h * .14} ${wide - h * .4} ${h * .72}">${esc(attr(el, "note"))}</p></div>`); }
}

// ---- <flow at=".." steps="Idea|Agent|Done" hot="3">: two to four boxes with arrows between; children, one for each box, stand above the words
for (const el of stageParts.querySelectorAll("flow")) {
  const [, , W, H] = sizeOf(el), names = list(el, "steps"), kids = [...el.children], n = Math.max(names.length, kids.length), hot = +attr(el, "hot", n), down = el.hasAttribute("down");
  if (n < 2 || n > 4 || names.length && kids.length && names.length !== kids.length) { badParts.push(`<flow> takes 2 to 4 steps="A|B|C", and as many children or none; it has ${names.length} and ${kids.length}`); continue; }
  const gap = (down ? H : W) * (down ? .36 : .24) / n, w = down ? W : (W - gap * (n - 1)) / n, h = down ? (H - gap * (n - 1)) / n : H, s = Math.max(8, Math.min(16, gap * .16));
  let html = "", lines = "";
  for (let i = 0; i < n; i++) {
    const x = down ? 0 : i * (w + gap), y = down ? i * (h + gap) : 0, pic = kids.length > 0;
    html += `<div class="node${i + 1 === hot ? " hot" : ""}" at="${x} ${y} ${w} ${h}">${names.length ? `<p class="words" align="center" at="${w * .06} ${pic ? h * .62 : h * .1} ${w * .88} ${pic ? h * .32 : h * .8}">${esc(names[i])}</p>` : ""}</div>`;
    if (i < n - 1) { const [a, b, c, d] = down ? [w / 2, y + h + s, w / 2, y + h + gap - s] : [x + w + s, h / 2, x + w + gap - s, h / 2], k = s * 1.5; lines += `<path d="M${a} ${b}L${c} ${d}"/><path d="${down ? `M${c - k} ${d - k}L${c} ${d}L${c + k} ${d - k}` : `M${c - k} ${d - k}L${c} ${d}L${c - k} ${d + k}`}"/>`; }
  }
  el.innerHTML = html + `<svg viewBox="0 0 ${W} ${H}" style="position:absolute;inset:0" width="100%" height="100%" fill="none" stroke="currentColor" stroke-width="${s}" stroke-linecap="round" stroke-linejoin="round">${lines}</svg>`;
  kids.forEach((kid, i) => { const node = el.querySelectorAll(":scope > .node")[i]; kid.setAttribute("at", `${w * .14} ${h * .1} ${w * .72} ${h * (names.length ? .5 : .8)}`); node.prepend(kid); });
}

// ---- <sum at=".." names="Camera|Phone">two or three pictures</sum>: this + that
for (const el of stageParts.querySelectorAll("sum")) {
  const [, , W, H] = sizeOf(el), kids = [...el.children], n = kids.length, names = list(el, "names"), sign = attr(el, "sign", "+");
  if (n < 2 || n > 3 || names.length && names.length !== n) { badParts.push(`<sum> takes 2 or 3 pictures, and as many names="A|B" or none; it has ${n} and ${names.length}`); continue; }
  const cell = W / (n + (n - 1) * .38), g = cell * .38, d = Math.min(cell, H * (names.length ? .7 : 1));
  kids.forEach((kid, i) => {
    const x = i * (cell + g);
    kid.setAttribute("at", `${x + (cell - d) / 2} 0 ${d} ${d}`);
    if (i) el.insertAdjacentHTML("beforeend", `<p class="words" align="center" texture at="${x - g} ${d / 2 - g * .6} ${g} ${g * 1.2}">${esc(sign)}</p>`);
    if (names[i]) el.insertAdjacentHTML("beforeend", `<p class="words" align="center" at="${x - g * .3} ${H * .75} ${cell + g * .6} ${H * .25}">${esc(names[i])}</p>`);
  });
}

// ---- <chat at=".."><say me>Don't use "E"</say><say><img src="logo_x.png">Easy peasy</say></chat>: two or three large bubbles
for (const el of stageParts.querySelectorAll("chat")) {
  const [, , W, H] = sizeOf(el), all = [...el.children], n = all.length;
  if (n < 2 || n > 3 || all.some(k => k.localName !== "say")) { badParts.push(`<chat> takes 2 or 3 <say> and nothing else; it has ${n} children`); continue; }
  const row = H / n;
  all.forEach((b, i) => {
    const me = b.hasAttribute("me"), icon = b.querySelector("img, svg"), d = icon ? row * .62 : 0, room = W - (icon ? d + row * .14 : 0);
    if (icon) icon.remove();
    const long = Math.max(3, b.textContent.trim().length), h = Math.min(row * .82, room / (long * .56 + .9) * 1.62), w = Math.min(room, (long * .56 + .9) * h / 1.62), x = me ? W - w : W - room, y = i * row + (row - h) / 2;
    const p = document.createElement("p"); p.className = "words"; p.setAttribute("align", "center"); p.setAttribute("at", `${h * .24} ${h * .15} ${w - h * .48} ${h * .7}`); p.append(...b.childNodes);
    b.replaceChildren(p); b.setAttribute("at", `${x} ${y} ${w} ${h}`); b.style.setProperty("--round", h * .34 + "px");
    if (icon) { icon.setAttribute("at", `0 ${i * row + (row - d) / 2} ${d} ${d}`); el.append(icon); }
  });
}

// ---- <sticker at=".." turn="-4">MAP<br>ANIMATION</sticker>: words on a paper label
for (const el of stageParts.querySelectorAll("sticker")) {
  const [, , W, H] = sizeOf(el), inner = el.innerHTML;
  el.innerHTML = `<p class="words" align="center" at="${Math.min(W, H) * .13} ${Math.min(W, H) * .1} ${W - Math.min(W, H) * .26} ${H - Math.min(W, H) * .2}">${inner}</p>`;
}

// ---- <panels at=".." labels="LOW|HIGH|MAX" slant="40" vs="VS" main-one="3">one child for each panel</panels>: steps, versus, before and after
for (const el of stageParts.querySelectorAll("panels")) {
  const [, , W, H] = sizeOf(el), kids = [...el.children], n = kids.length, names = list(el, "labels"), s = +attr(el, "slant", 40), big = +attr(el, "main-one", 0), low = el.hasAttribute("low");
  if (n < 2 || n > 5) { badParts.push(`<panels> takes 2 to 5 children, one for each panel; it has ${n}`); continue; }
  if (names.length && names.length !== n) badParts.push(`<panels> has ${n} panels and ${names.length} labels`);
  const part = kids.map((_, i) => i + 1 === big ? 1.35 : 1), sum = part.reduce((a, b) => a + b), g = 5;
  let x = 0;
  kids.forEach((kid, i) => {
    const w = W * part[i] / sum, l = i ? x - s / 2 : 0, r = i < n - 1 ? x + w + s / 2 : W, box = document.createElement("div");
    box.className = "panel";
    // slanted sides: the top leans to the right by `slant`
    Object.assign(box.style, { position: "absolute", left: l + "px", top: 0, width: r - l + "px", height: "100%", overflow: "hidden", clipPath: `polygon(${i ? s + g : 0}px 0, ${i < n - 1 ? r - l - g : r - l}px 0, ${i < n - 1 ? r - l - s - g : r - l}px 100%, ${i ? g : 0}px 100%)` });
    kid.replaceWith(box); box.append(kid);
    if (kid.localName === "img" && !kid.hasAttribute("at")) kid.classList.add("cover"), Object.assign(kid.style, { width: "100%", height: "100%" });
    if (kid.localName === "svg" && !kid.hasAttribute("at")) Object.assign(kid.style, { position: "absolute", left: "8%", top: names.length && !low ? "26%" : "6%", width: "84%", height: names.length ? (low ? "70%" : "66%") : "88%" });
    if (names[i]) {
      const h = Math.min(H * .19, 110), wide = (w - s) * .86, mid = (l + r) / 2 - (i ? 0 : s / 4) + (i === n - 1 ? s / 4 : 0) + s * (low ? -.3 : .3);
      el.insertAdjacentHTML("beforeend", `<div class="plate${i + 1 === big ? " hot" : ""}" at="${mid - wide / 2} ${low ? H - h - H * .05 : H * .05} ${wide} ${h}"><p class="words" align="center" at="${wide * .06} ${h * .12} ${wide * .88} ${h * .76}">${esc(names[i])}</p></div>`);
    }
    x += w;
  });
  if (attr(el, "vs")) { const d = Math.min(W, H) * .26, at = W * part[0] / sum; el.insertAdjacentHTML("beforeend", `<div class="versus" at="${at - d / 2} ${H * (names.length && !low ? .58 : .46) - d / 2} ${d} ${d}"><p class="words" align="center" at="${d * .16} ${d * .2} ${d * .68} ${d * .6}">${esc(attr(el, "vs"))}</p></div>`); }
}

// ---- <tiers at=".."><row name="S">things</row>..</tiers>
const TIER = ["#ff5a52", "#ffa53d", "#ffd93d", "#7ddc5a", "#4fb7ff"];
for (const el of stageParts.querySelectorAll("tiers")) {
  const rows = [...el.children].filter(r => r.localName === "row"), [, , , H] = sizeOf(el), h = H / Math.max(1, rows.length);
  if (rows.length < 3 || rows.length > 5) badParts.push(`<tiers> takes 3 to 5 <row name="S">; it has ${rows.length}`);
  rows.forEach((r, i) => {
    r.style.height = h - 8 + "px";
    for (const c of r.children) Object.assign(c.style, { height: h * .78 + "px", width: c.style.width || h * .78 + "px", flex: "none", objectFit: "contain" });
    r.insertAdjacentHTML("afterbegin", `<div class="tier" texture style="width:${h * 1.05}px;font-size:${h * .66}px;background:${TIER[i]}">${esc(attr(r, "name", "?"))}</div>`);
  });
}

// ---- <window kind="terminal" title=".." at="..">content</window>: a program window; a <p class="words"> without `at` fills it
for (const el of stageParts.querySelectorAll("window")) {
  const [, , W, H] = sizeOf(el), dark = oneOf(el, "kind", ["terminal", "app"], "app") === "terminal", bar = Math.max(34, Math.min(H * .13, 64)), pad = Math.min(W, H) * .06, kids = [...el.childNodes];
  el.classList.add("card"); if (dark) el.classList.add("dark");
  el.innerHTML = `<div class="bar" texture style="height:${bar}px;font-size:${bar * .46}px;gap:${bar * .24}px;padding:0 ${bar * .4}px">${["#ff5f57", "#febc2e", "#28c840"].map(c => `<u style="width:${bar * .32}px;height:${bar * .32}px;background:${c}"></u>`).join("")}<span>${esc(attr(el, "title"))}</span></div><div class="inside" at="0 ${bar} ${W} ${H - bar}"></div>`;
  const inside = el.lastElementChild; inside.append(...kids);
  for (const w of inside.querySelectorAll(":scope > .words:not([at])")) { w.setAttribute("at", `${pad} ${pad} ${W - 2 * pad} ${H - bar - 2 * pad}`); if (dark && !w.hasAttribute("font")) w.setAttribute("font", "JetBrains Mono"); }
}

// ---- <question at=".." text="Delete everything?" buttons="Cancel | !Delete">: a dialog box; ! marks the button that is pressed
for (const el of stageParts.querySelectorAll("question")) {
  const [, , W, H] = sizeOf(el), b = list(el, "buttons"), bh = H * .27, bw = (W * .88 - (b.length - 1) * W * .04) / Math.max(1, b.length);
  if (!attr(el, "text")) badParts.push('<question> needs text="..."');
  el.classList.add("card");
  el.innerHTML = `<p class="words" align="center" at="${W * .06} ${H * .08} ${W * .88} ${H * (b.length ? .5 : .84)}">${esc(attr(el, "text")).replace(/\\n/g, "<br>")}</p>` + b.map((t, i) => `<div class="button${t[0] === "!" ? " hot" : ""}" texture at="${W * .06 + i * (bw + W * .04)} ${H * .65} ${bw} ${bh}" style="font-size:${Math.min(bh * .5, bw / (t.length * .62))}px">${esc(t.replace(/^!/, ""))}</div>`).join("");
}

// ---- <phone at=".."><say>Hello</say><say me>Hi</say></phone>: a telephone; other content fills its screen
for (const el of stageParts.querySelectorAll("phone")) {
  const [, , W] = sizeOf(el), edge = W * .04, kids = [...el.childNodes];
  Object.assign(el.style, { padding: edge + "px", borderRadius: W * .15 + "px" });
  el.innerHTML = `<div class="screen" style="border-radius:${W * .115}px;font-size:${attr(el, "size", W * .115)}px"><i style="width:${W * .3}px;height:${W * .07}px;top:${W * .03}px"></i></div>`;
  el.firstElementChild.append(...kids);
}

// ---- <trend at=".." points="2 3 5 9 1" fall>: a line that rises or falls, without axes; the last point is marked
for (const el of stageParts.querySelectorAll("trend")) {
  const [, , W, H] = sizeOf(el), v = attr(el, "points").trim().split(/[\s,]+/).map(Number), w = +attr(el, "width", 16);
  if (v.length < 3 || v.some(isNaN)) { badParts.push('<trend points=".."> needs at least 3 numbers'); continue; }
  const lo = Math.min(...v), k = Math.max(...v) - lo || 1, p = v.map((y, i) => [w + i * (W - w * 3.4) / (v.length - 1), w * 1.6 + (1 - (y - lo) / k) * (H - w * 3.2)]), d = "M" + p.map(q => q.map(Math.round).join(" ")).join("L"), e = p[p.length - 1];
  el.innerHTML = `<svg viewBox="0 0 ${W} ${H}" width="100%" height="100%" fill="none" stroke="currentColor" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"><path d="${d}L${Math.round(e[0])} ${H}L${w} ${H}Z" fill="currentColor" stroke="none" opacity=".16"/><path d="${d}"/><circle cx="${e[0]}" cy="${e[1]}" r="${w * 1.15}" fill="var(--ink)"/></svg>`;
}

// ---- <trail points="80,560 360,420 640,500" gap="980,300">: a glowing way from clue to clue that ends at an empty ring; numbers of the stage
for (const el of stageParts.querySelectorAll("trail")) {
  const pts = attr(el, "points").trim().split(/\s+/).map(q => q.split(",").map(Number)), g = attr(el, "gap").split(",").map(Number), w = +attr(el, "width", 12), r = +attr(el, "ring", 90);
  if (pts.length < 2 || pts.some(q => q.length !== 2 || q.some(isNaN)) || g.length !== 2 || g.some(isNaN)) { badParts.push('<trail> needs points="x,y x,y .." and gap="x,y"'); continue; }
  if (Math.hypot(pts[pts.length - 1][0] - g[0], pts[pts.length - 1][1] - g[1]) < r + w * 4) badParts.push("<trail>: its last point lies in or at the ring; end the points earlier, so that a gap is seen");
  const l = pts[pts.length - 1], a = Math.atan2(g[1] - l[1], g[0] - l[0]);
  Object.assign(el.style, { position: "absolute", left: 0, top: 0, width: "100%", height: "100%" });
  el.innerHTML = `<svg viewBox="0 0 ${innerWidth} ${innerHeight}" width="100%" height="100%" fill="none" stroke="currentColor" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"><path d="M${pts.map(q => q.join(" ")).join("L")}"/><path d="M${l.join(" ")}L${g[0] - Math.cos(a) * (r + w)} ${g[1] - Math.sin(a) * (r + w)}" stroke-dasharray="2 ${w * 2.4}"/>${pts.map(q => `<circle cx="${q[0]}" cy="${q[1]}" r="${w * 1.7}" fill="currentColor" stroke="none"/>`).join("")}<circle cx="${g[0]}" cy="${g[1]}" r="${r}" stroke-dasharray="${r * .42} ${r * .366}" stroke="var(--ink)"/></svg>`;
}

// ---- <dots at=".." count="1000" lit="14" free="140 200 300 200">: exactly so many dots, some of them lit; none is lit inside `free`, where words stand
for (const el of stageParts.querySelectorAll("dots")) {
  const [, , W, H] = sizeOf(el), n = +attr(el, "count"), lit = +attr(el, "lit", 0), f = attr(el, "free").trim().split(/\s+/).map(Number);
  if (!(n >= 2 && n <= 5000) || !Number.isInteger(n) || !Number.isInteger(lit) || lit < 0 || lit > n) { badParts.push('<dots> needs count="2 to 5000" and lit="no more than that"'); continue; }
  const few = n <= 24, wish = Math.max(1, Math.sqrt(n * W / H)), whole = Array.from({ length: n }, (_, i) => i + 1).filter(k => n % k === 0), across = few ? whole.sort((x, y) => Math.abs(Math.log(x / wish)) - Math.abs(Math.log(y / wish)))[0] : Math.round(wish), down = Math.ceil(n / across), a = W / across, b = H / down; let r = Math.min(a, b) * (few ? .42 : .36), big = few ? r : lit < n / 8 ? Math.min(r * 2.2, Math.min(W, H) * .06) : r;
  const at = Array.from({ length: n }, (_, i) => [(i % across + .5) * a, (Math.floor(i / across) + .5) * b]);
  if (f.length === 4 && !few) {                                     // the same number of dots, closer together, around the empty place
    for (let c = across; c < across * 4; c++) {
      const s = W / c, all = [];
      for (let y = 0; y < Math.floor(H / s); y++) for (let x = 0; x < c; x++) { const p = [(x + .5) * s, (y + .5) * s]; if (p[0] < f[0] - s / 2 || p[0] > f[0] + f[2] + s / 2 || p[1] < f[1] - s / 2 || p[1] > f[1] + f[3] + s / 2) all.push(p); }
      if (all.length >= n) { at.splice(0, n, ...all.slice(0, n)); r = s * .36; big = lit < n / 8 ? Math.min(r * 2.2, Math.min(W, H) * .06) : r; break; }
    }
  }
  let seed = 7; const chance = () => (seed = seed * 16807 % 2147483647) / 2147483647;
  const order = at.map((q, i) => [few ? i : chance(), i]).sort((x, y) => x[0] - y[0]).map(x => x[1]), open = order.filter(i => f.length !== 4 || at[i][0] < f[0] - big || at[i][0] > f[0] + f[2] + big || at[i][1] < f[1] - big || at[i][1] > f[1] + f[3] + big), on = [];
  for (const apart of few ? [0] : [big * 3, big * 2.2, 0]) for (const i of open) if (on.length < lit && !on.includes(i) && on.every(j => Math.hypot(at[i][0] - at[j][0], at[i][1] - at[j][1]) >= apart)) on.push(i);
  if (on.length < lit) badParts.push(`<dots>: only ${on.length} of ${lit} lit dots find room beside \`free\`; make that smaller`);
  const is = new Set(on), dot = (i, s) => `<circle cx="${at[i][0].toFixed(1)}" cy="${at[i][1].toFixed(1)}" r="${s.toFixed(1)}"/>`;
  el.innerHTML = `<svg viewBox="0 0 ${W} ${H}" width="100%" height="100%"><g fill="currentColor">${at.map((_, i) => is.has(i) ? "" : dot(i, r)).join("")}</g><g fill="var(--accent)">${on.map(i => dot(i, big)).join("")}</g></svg>`;
}
