// #3 in the address shows slide 3. #measure measures all slides and leaves the findings, a JSON list, in #found.
const where = location.hash.slice(1);
if (where !== "measure") document.getElementById("s" + where).style.visibility = "visible";
else document.fonts.ready.then(() => {
  const H = innerHeight, W = innerWidth, found = [];
  for (const slide of document.querySelectorAll(".slide")) {
    const texts = [], say = (layer, level, text) => found.push({ slide: +slide.id.slice(1), layer, level, text });
    for (const layer of slide.querySelectorAll(".layer")) {
      const name = layer.dataset.name, text = layer.querySelector(".text"), img = layer.querySelector("img"), part = layer.querySelector('svg[class^="part-"]');
      if (img && !img.naturalWidth) say(name, "FIX", "the picture does not load");
      if (part) {
        const p = part.getBoundingClientRect(), msgs = part.querySelector(".msgs"), slack = 0.006 * H, words = [...part.querySelectorAll("text")], boxes = words.map(x => x.getBoundingClientRect());
        if (msgs && msgs.scrollHeight > msgs.clientHeight + 2) say(name, "FIX", "the messages do not fit the window; make the box taller or the text smaller");
        boxes.forEach((x, i) => {
          if (x.left < p.left - slack || x.right > p.right + slack) say(name, "CHECK", `"${words[i].textContent}" is wider than the chart`);
          if (boxes.some((y, k) => k > i && Math.min(x.right, y.right) - Math.max(x.left, y.left) > 4 && Math.min(x.bottom, y.bottom) - Math.max(x.top, y.top) > x.height * 0.4)) say(name, "CHECK", `"${words[i].textContent}" runs into another label of the chart`);
        });
      }
      if (!text || !text.textContent.trim()) continue;
      // Width from the letters, height from the lines: a font's own box has empty space above and below.
      const v = text.firstElementChild, r = document.createRange(); r.selectNodeContents(v);
      const l = r.getBoundingClientRect(), h = v.getBoundingClientRect(), a = new DOMRect(l.left, h.top, l.width, h.height), b = text.getBoundingClientRect(), slack = 0.004 * H;
      if (a.left < -1 || a.top < -1 || a.right > W + 1 || a.bottom > H + 1) say(name, "FIX", "the words run out of the slide; shorten them, or give a smaller `size`");
      else if (a.width > b.width + slack * 4 || a.height > b.height * 1.06 + slack * 2) say(name, "CHECK", `the words need ${Math.round(a.width)}x${Math.round(a.height)}px, the box is ${Math.round(b.width)}x${Math.round(b.height)}px`);
      texts.push([name, a]);
    }
    texts.forEach(([n, a], i) => texts.slice(i + 1).forEach(([m, b]) => {
      const x = Math.min(a.right, b.right) - Math.max(a.left, b.left), y = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
      if (x > 4 && y > Math.min(a.height, b.height) * 0.3) say(n, "CHECK", `its words run into the words of \`${m}\``);
    }));
  }
  document.getElementById("found").textContent = JSON.stringify(found).replaceAll("<", "\\u003c");
});
