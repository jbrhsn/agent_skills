/* Builds the film's timeline from DATA (written by film.py). Every value a tween starts from is given, so a frame
   looks the same whether the renderer arrives from the frame before or jumps straight to it.

   A layer is nested boxes, so moves never fight over one property:
   .layer (place and size) > .enter > .leave > .act (dim, pulse, shake) > content */
(() => {
  const { W, H, fps, total, colors, beats } = DATA;
  // Flat transforms: as separate graphics layers, moving words are now and then drawn from a stretched old copy.
  gsap.config({ force3D: false });
  const tl = gsap.timeline({ paused: true });
  if (DATA.look === "paper") { // moved by hand between pictures: 12 steps a second
    const plain = tl.fromTo.bind(tl);
    tl.fromTo = (el, from, to, at) => {
      if (!(to.duration > 0.1)) return plain(el, from, to, at);
      const e = gsap.parseEase(to.ease || "power1.out"), n = Math.max(2, Math.round(to.duration * 12));
      return plain(el, from, { ...to, ease: p => e(Math.floor(p * n + 1e-6) / n) }, at);
    };
  }
  const early = 0.0005; // a cue on frame 47 must be there when frame 47 is drawn, whatever the rounding
  const sec = f => Math.max(0, f / fps - early);
  const px = b => ({ left: b[0] * W / 100, top: b[1] * H / 100, width: b[2] * W / 100, height: b[3] * H / 100 });
  const color = n => colors[n] || "transparent";
  const later = (el, from, to, at) => tl.fromTo(el, from, { immediateRender: false, ...to }, at);
  const show = (el, at) => { if (at > 0) tl.fromTo(el, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.0001 }, at); };

  // A marker that follows what is being drawn. where(p) gives its place in the layer, in px, for progress 0-1.
  const marker = DATA.look === "whiteboard";
  const pen = (el, D, T, where) => {
    const k = Math.min(W, H) / 1080, p = document.createElement("div");
    p.className = "pen";
    p.innerHTML = `<svg width="${150 * k}" height="${210 * k}" viewBox="0 0 150 210" overflow="visible"><g transform="rotate(-34)" stroke="${colors.ink}" stroke-width="4" stroke-linejoin="round"><path d="M-3 4L-9 26H9L3 4Z" fill="${colors.ink}"/><rect x="-15" y="26" width="30" height="34" rx="5" fill="${colors.paper || "#fff"}"/><rect x="-18" y="60" width="36" height="122" rx="7" fill="${colors.ink}"/><path d="M-18 84H18" stroke="${colors.ground}"/></g></svg>`;
    el.parentElement.append(p);
    const v = { p: 0 }, go = () => { const [x, y] = where(v.p); p.style.transform = `translate(${x}px, ${y}px)`; };
    tl.fromTo(p, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.0001 }, T);
    later(p, { autoAlpha: 1 }, { autoAlpha: 0, duration: 0.0001 }, T + D);
    tl.fromTo(v, { p: 0 }, { p: 1, duration: D, ease: "none", onUpdate: go }, T);
  };
  const trace = (el, lines, D, T) => { // one line after another, each for as long as it takes to draw
    const long = lines.map(p => Math.max(1, p.getTotalLength())), all = long.reduce((a, b) => a + b), ends = [];
    long.reduce((a, b) => (ends.push((a + b) / all), a + b), 0);
    lines.forEach((p, i) => {
      const from = i ? ends[i - 1] : 0, d = D * (ends[i] - from), at = T + D * from, none = p.getAttribute("stroke") === "none";
      p.setAttribute("pathLength", 1); if (!none) p.setAttribute("stroke-dasharray", "1 1.2");
      tl.fromTo(p, { attr: { "stroke-dashoffset": 1.1 } }, { attr: { "stroke-dashoffset": 0 }, duration: d, ease: "none" }, at);
      tl.fromTo(p, { attr: { "fill-opacity": 0 } }, { attr: { "fill-opacity": 1 }, duration: Math.min(0.12, d) }, at + d - Math.min(0.12, d));
    });
    pen(el, D, T, x => {
      const i = Math.max(0, ends.findIndex(e => x <= e + 1e-9)), from = i ? ends[i - 1] : 0, p = lines[i], c = p.getCTM(), svg = p.ownerSVGElement;
      const q = p.getPointAtLength(long[i] * Math.min(1, Math.max(0, 1.1 * (x - from) / (ends[i] - from) - 0.1))), s = q.matrixTransform(c);
      return [svg.clientLeft + s.x, svg.clientTop + s.y];
    });
  };
  const number = (node, D, T) => {
    if (!node) return;
    const as = node.dataset.as, digits = (as.split(".")[1] || "").length, v = { v: 0 };
    const write = () => { node.textContent = v.v.toLocaleString("en", { useGrouping: as.includes(","), minimumFractionDigits: digits, maximumFractionDigits: digits }); };
    write(); tl.fromTo(v, { v: 0 }, { v: Number(node.dataset.goal), duration: D, ease: "power2.out", onUpdate: write }, T);
  };

  const enter = {
    "cut-in": (el, D, T) => show(el, T),
    "fade-in": (el, D, T) => tl.fromTo(el, { autoAlpha: 0 }, { autoAlpha: 1, duration: D, ease: "power2.out" }, T),
    "rise-in": (el, D, T) => tl.fromTo(el, { autoAlpha: 0, y: 0.06 * H }, { autoAlpha: 1, y: 0, duration: D, ease: "power4.out" }, T),
    "drop-in": (el, D, T) => { tl.fromTo(el, { y: -0.15 * H }, { y: 0, duration: D, ease: "back.out(1.4)" }, T); tl.fromTo(el, { autoAlpha: 0 }, { autoAlpha: 1, duration: D * 0.4 }, T); },
    "pop-in": (el, D, T) => { tl.fromTo(el, { scale: 0.6 }, { scale: 1, duration: D, ease: "back.out(1.7)" }, T); tl.fromTo(el, { autoAlpha: 0 }, { autoAlpha: 1, duration: D * 0.4 }, T); },
    "slide-in-left": (el, D, T) => { show(el, T); tl.fromTo(el, { x: -W }, { x: 0, duration: D, ease: "expo.out" }, T); },
    "slide-in-right": (el, D, T) => { show(el, T); tl.fromTo(el, { x: W }, { x: 0, duration: D, ease: "expo.out" }, T); },
    "speak-in": (el, D, T, e) => { show(el, T); el.querySelectorAll(".v:first-child .w").forEach((w, i) => tl.fromTo(w, { yPercent: 125 }, { yPercent: 0, duration: 0.35, ease: "expo.out" }, T + (e.times[i] || 0))); },
    "lift-in": (el, D, T) => { show(el, T); const w = el.querySelectorAll(".w"); tl.fromTo(w, { yPercent: 125 }, { yPercent: 0, duration: D * 0.6, stagger: w.length > 1 ? D * 0.4 / (w.length - 1) : 0, ease: "expo.out" }, T); },
    "wipe-in": (el, D, T) => {
      show(el, T);
      if (marker) { // the pen rides on the edge of the wipe, up and down over the lines of the text
        const ease = gsap.parseEase("power2.inOut"), v = el.querySelector(".v") || el;
        pen(el, D, T, p => { const w = el.offsetWidth, x = w * (1.1 * ease(p) - 0.05), a = v === el ? 0 : v.offsetLeft, b = v === el ? w : a + v.offsetWidth;
          return [Math.min(b, Math.max(a, x)), el.offsetHeight / 2 + Math.sin(p * D * 28) * v.offsetHeight * 0.3]; });
      } tl.fromTo(el, { clipPath: "inset(-20% 105% -20% -5%)" }, { clipPath: "inset(-20% -5% -20% -5%)", duration: D, ease: "power2.inOut" }, T); },
    "draw-in": (el, D, T) => {
      const lines = [...el.querySelectorAll("path,line,circle,ellipse,rect,polyline,polygon")].filter(p => !(marker && p.closest("[data-item]"))); // items are drawn when they are added
      if (!lines.length) return enter["wipe-in"](el, D, T);
      show(el, T);
      if (marker) return trace(el, lines, D, T);
      lines.forEach(p => { p.setAttribute("pathLength", 1); p.setAttribute("stroke-dasharray", "1 1.2"); });
      tl.fromTo(lines, { attr: { "stroke-dashoffset": 1.1 } }, { attr: { "stroke-dashoffset": 0 }, duration: D * 0.7, stagger: lines.length > 1 ? D * 0.3 / (lines.length - 1) : 0, ease: "power1.inOut" }, T);
      tl.fromTo(lines, { attr: { "fill-opacity": 0 } }, { attr: { "fill-opacity": 1 }, duration: D * 0.4 }, T + D * 0.6);
    },
    "type-in": (el, D, T) => { show(el, T); const c = el.querySelectorAll(".c"); tl.fromTo(c, { opacity: 0 }, { opacity: 1, duration: 0.001, stagger: D / c.length }, T); },
    "words-in": (el, D, T) => { show(el, T); const w = el.querySelectorAll(".w"); tl.fromTo(w, { opacity: 0, filter: "blur(6px)" }, { opacity: 1, filter: "blur(0px)", duration: 0.13, stagger: D / w.length }, T); },
    "grow-up": (el, D, T) => { show(el, T); tl.fromTo(el, { scaleY: 0, transformOrigin: "50% 100%" }, { scaleY: 1, duration: D, ease: "power4.out" }, T); },
    "grow-down": (el, D, T) => { show(el, T); tl.fromTo(el, { scaleY: 0, transformOrigin: "50% 0%" }, { scaleY: 1, duration: D, ease: "power4.out" }, T); },
    "grow-right": (el, D, T) => { show(el, T); tl.fromTo(el, { scaleX: 0, transformOrigin: "0% 50%" }, { scaleX: 1, duration: D, ease: "power4.out" }, T); },
    "count-up": (el, D, T) => {
      show(el, T);
      number(el.querySelector(".n"), D, T);
    },
  };
  const leave = {
    "cut-out": (el, D, T) => later(el, { autoAlpha: 1 }, { autoAlpha: 0, duration: 0.0001 }, T),
    "fade-out": (el, D, T) => later(el, { autoAlpha: 1 }, { autoAlpha: 0, duration: D, ease: "power2.in" }, T),
    "lift-out": (el, D, T) => { later(el.querySelectorAll(".m"), { yPercent: 0 }, { yPercent: -30, duration: D, ease: "power3.in" }, T); later(el, { autoAlpha: 1, clipPath: "inset(-20% -5% -20% -5%)" }, { autoAlpha: 0, clipPath: "inset(-20% -5% 120% -5%)", duration: D, ease: "power3.in" }, T); },
    "slide-out-left": (el, D, T) => { later(el, { x: 0 }, { x: -W, duration: D, ease: "power3.in" }, T); leave["cut-out"](el, 0, T + D); },
    "slide-out-right": (el, D, T) => { later(el, { x: 0 }, { x: W, duration: D, ease: "power3.in" }, T); leave["cut-out"](el, 0, T + D); },
    "drop-out": (el, D, T) => { later(el, { y: 0 }, { y: H, duration: D, ease: "power3.in" }, T); leave["cut-out"](el, 0, T + D); },
    "shrink-out": (el, D, T) => later(el, { autoAlpha: 1, scale: 1 }, { autoAlpha: 0, scale: 0.4, duration: D, ease: "power3.in" }, T),
  };
  const pass = { // how a beat arrives: now = the new scene, old = the inside of the one before
    crossfade: (now, old, D, S) => tl.fromTo(now, { opacity: 0 }, { opacity: 1, duration: D, ease: "none" }, S),
    "push-left": (now, old, D, S) => { later(old, { xPercent: 0 }, { xPercent: -100, duration: D, ease: "power3.inOut" }, S); tl.fromTo(now, { xPercent: 100 }, { xPercent: 0, duration: D, ease: "power3.inOut" }, S); },
    "push-up": (now, old, D, S) => { later(old, { yPercent: 0 }, { yPercent: -100, duration: D, ease: "power3.inOut" }, S); tl.fromTo(now, { yPercent: 100 }, { yPercent: 0, duration: D, ease: "power3.inOut" }, S); },
    "wipe-left": (now, old, D, S) => tl.fromTo(now, { clipPath: "inset(0 0 0 100%)" }, { clipPath: "inset(0 0 0 0%)", duration: D, ease: "power2.inOut" }, S),
    "zoom-through": (now, old, D, S) => { later(old, { scale: 1, opacity: 1 }, { scale: 2.5, opacity: 0, duration: D, ease: "power3.in" }, S); tl.fromTo(now, { scale: 0.7, opacity: 0 }, { scale: 1, opacity: 1, duration: D, ease: "power3.out" }, S); },
    "color-flood": (now, old, D, S) => tl.fromTo(now, { clipPath: "circle(0% at 50% 50%)" }, { clipPath: "circle(75% at 50% 50%)", duration: D, ease: "power2.inOut" }, S),
    dip: (now, old, D, S) => { const ink = document.getElementById("dip"); later(ink, { autoAlpha: 0 }, { autoAlpha: 1, duration: D / 2, ease: "none" }, S - D / 2); later(ink, { autoAlpha: 1 }, { autoAlpha: 0, duration: D / 2, ease: "none" }, S); },
  };

  const pose = (act, from, to, D, T, ease = "power2.inOut") => act.querySelectorAll("[data-joint]").forEach(j => {
    const k = j.dataset.joint, a = k === "mouth" ? "d" : "transform";
    if (to[k] && from[k] !== to[k]) later(j, { attr: { [a]: from[k] } }, { attr: { [a]: to[k] }, duration: D, ease }, T);
  });
  const add = (item, D, T, into) => { // one item of a chart or chat
    const bar = item.querySelector(".bar"), step = item.querySelector(".step"), spot = item.querySelector(".spot");
    const marks = [...item.querySelectorAll(".mark, .step")], late = item.querySelector(".late");
    if (marker && item.matches(".msg")) { // written from left to right
      const box = item.closest("foreignObject");
      show(item, T); tl.fromTo(item, { clipPath: "inset(0 100% 0 0)" }, { clipPath: "inset(0 0% 0 0)", duration: D, ease: "none" }, T);
      pen(into, D, T, p => [item.offsetLeft + item.offsetWidth * p, +box.getAttribute("y") + item.offsetTop + item.offsetHeight * (0.5 + 0.22 * Math.sin(p * D * 28))]);
    } else if (marker && marks.length) {
      show(item, T); trace(into, marks, D, T);
      tl.fromTo(late || spot, { opacity: 0 }, { opacity: 1, duration: 0.15 }, T + D);
    } else if (bar) {
      const down = bar.dataset.from === "0", tall = +bar.getAttribute("height");
      show(item, T); number(item.querySelector(".n"), D, T);
      tl.fromTo(bar, { scaleY: 0, transformOrigin: `50% ${bar.dataset.from}%` }, { scaleY: 1, duration: D, ease: "power4.out" }, T);
      tl.fromTo(item.querySelector(".value"), { y: down ? -tall : tall }, { y: 0, duration: D, ease: "power4.out" }, T);
    } else if (spot) {
      show(item, T);
      if (step) { step.setAttribute("pathLength", 1); step.setAttribute("stroke-dasharray", "1 1.2"); tl.fromTo(step, { attr: { "stroke-dashoffset": 1.1 } }, { attr: { "stroke-dashoffset": 0 }, duration: D * 0.7, ease: "power1.inOut" }, T); }
      tl.fromTo(spot, { autoAlpha: 0 }, { autoAlpha: 1, duration: D * 0.3 }, T + (step ? D * 0.6 : 0));
    } else enter["pop-in"](item, D, T);
  };
  const view = b => { const z = Math.min(100 / b[2], 100 / b[3]); return { scale: z, x: W / 2 - z * (b[0] + b[2] / 2) * W / 100, y: H / 2 - z * (b[1] + b[3] / 2) * H / 100, transformOrigin: "0 0" }; };

  const q = (n, name) => document.getElementById("b" + n + "-" + name);

  beats.forEach((b, i) => {
    const scene = document.getElementById("b" + b.n), S = sec(b.first), next = beats[i + 1];
    if (b.first > 0) tl.fromTo(scene, { visibility: "hidden" }, { visibility: "visible", duration: 0.0001 }, S);
    // The old picture stays under the new one until the transition is over.
    if (next) later(scene, { visibility: "visible" }, { visibility: "hidden", duration: 0.0001 }, sec(next.first) + next.enterSec);
    if (pass[b.enter] && i) pass[b.enter](scene, document.getElementById("b" + beats[i - 1].n).firstElementChild, b.enterSec, S);

    const lens = scene.querySelector(".view");
    if (lens) {
      let now = b.view; gsap.set(lens, view(now));
      for (const e of b.camera) { later(lens, view(now), { ...view(e.box), duration: e.sec, ease: "power2.inOut" }, sec(e.frame)); now = e.box; }
    }

    for (const l of b.layers) {
      const box = q(b.n, l.name), into = box.firstElementChild, out = into.firstElementChild, act = out.firstElementChild, body = act.firstElementChild;
      const now = { box: l.box, fill: l.fill, o: l.dim ? 0.3 : 1, text: 0, joints: l.joints };
      if (l.shown) for (const i of box.querySelectorAll("[data-item]")) if (!l.shown.includes(+i.dataset.item)) i.style.visibility = "hidden";
      for (const e of l.events) {
        const T = sec(e.frame), D = e.sec, n = e.name;
        if (enter[n]) enter[n](into, D, T, e);
        else if (leave[n]) leave[n](out, D, T);
        else if (n === "move-to") { later(box, px(now.box), { ...px(e.box), duration: D, ease: "power2.inOut" }, T); now.box = e.box; }
        else if (n === "add") add([...box.querySelectorAll("[data-item]")].find(x => x.dataset.item === String(e.item)), D, T, into);
        else if (n === "pose-to") { pose(act, now.joints, e.joints, D, T); now.joints = e.joints; }
        else if (n === "walk-to") {
          later(box, px(now.box), { ...px(e.box), duration: D, ease: "none" }, T); now.box = e.box;
          const steps = Math.max(2, Math.round(D * 3)), rest = now.joints;
          for (let i = 0, from = rest; i < steps; i++) { const to = i === steps - 1 ? rest : { ...rest, ...e.swing[i % 2] }; pose(act, from, to, D / steps, T + i * D / steps, "sine.inOut"); from = to; }
        }
        else if (n === "color-to") { const p = l.kind === "text" ? "color" : "backgroundColor"; later(body, { [p]: color(now.fill) }, { [p]: color(e.fill), duration: D, ease: "power2.inOut" }, T); now.fill = e.fill; }
        else if (n === "text-to") {
          const v = body.querySelectorAll(".v");
          later(v[now.text], { opacity: 1 }, { opacity: 0, duration: D / 2 }, T);
          tl.fromTo(v[++now.text], { opacity: 0 }, { opacity: 1, duration: D / 2 }, T + D / 2);
        }
        else if (n === "dim" || n === "undim") { const o = n === "dim" ? 0.3 : 1; later(act, { opacity: now.o }, { opacity: o, duration: D, ease: "power2.out" }, T); now.o = o; }
        else if (n === "strike") tl.fromTo(act.querySelectorAll(".strike"), { scaleX: 0 }, { scaleX: 1, duration: D, ease: "power3.out" }, T);
        else if (n === "highlight") tl.fromTo(act.querySelectorAll(".bar-behind"), { scaleX: 0 }, { scaleX: 1, duration: D, ease: "power3.out" }, T);
        else if (n === "pulse") { later(act, { scale: 1 }, { scale: 1.08, duration: D / 2, ease: "power2.out" }, T); later(act, { scale: 1.08 }, { scale: 1, duration: D / 2, ease: "power2.inOut" }, T + D / 2); }
        else if (n === "shake") [0, -10, 9, -6, 4, 0].forEach((x, k, all) => { if (k) later(act, { x: all[k - 1] * W / 1920 }, { x: x * W / 1920, duration: D / 5, ease: "sine.inOut" }, T + (k - 1) * D / 5); });
      }
    }

    const custom = (window.CUSTOM || {})[b.n];
    if (custom) custom({
      tl, gsap, W, H, color, scene, start: S, end: b.last / fps, seconds: (b.last - b.first) / fps,
      layer: name => { const el = q(b.n, name); if (!el) throw new Error(`beat ${b.n} has no layer "${name}"`); return el; },
      find: css => scene.querySelectorAll(css),
      // at(0.5): half a second into the beat. at("test"): when that word is spoken. Both give a time for the timeline.
      at: (when, plus = 0) => {
        if (typeof when === "number") return Math.max(0, S + when + plus);
        const w = b.words.find(x => x[0].toLowerCase().replace(/[^\p{L}\p{N}']/gu, "") === when.toLowerCase());
        if (!w) throw new Error(`"${when}" is not spoken in beat ${b.n}`);
        return Math.max(0, w[1] - early + plus);
      },
    });
  });
  document.querySelectorAll("#captions .caption").forEach((c, i) => {
    const times = DATA.captions[i], words = c.querySelectorAll("span"), end = times[times.length - 1][1], plain = getComputedStyle(c).getPropertyValue("--words");
    show(c, sec(times[0][0])); if (times[0][0] === 0) c.style.visibility = "visible";
    if (end < total) later(c, { autoAlpha: 1 }, { autoAlpha: 0, duration: 0.0001 }, sec(end));
    if (DATA.kinetic) { // the group stands there as a whole, so it is always centred; each word lights up and pops when it is spoken
      words.forEach((w, k) => tl.fromTo(w, { opacity: k ? 0.4 : 0, scale: k ? 0.94 : 0.8 }, { opacity: 1, scale: 1, duration: 0.13, ease: "back.out(2.2)" }, sec(times[k][0])));
      return;
    }
    words.forEach((w, k) => { later(w, { color: plain }, { color: DATA.mark, duration: 0.0001 }, sec(times[k][0])); if (k + 1 < words.length) later(w, { color: DATA.mark }, { color: plain, duration: 0.0001 }, sec(times[k][1])); });
  });
  tl.set({}, {}, total / fps);
  window.__timelines = window.__timelines || {};
  window.__timelines.main = tl;
})();
