// A job may have "still": [second, file]; then a picture of that moment is saved too.
// Opens the page in the renderer's own Chrome and measures it at the moments that matter.
//   node probe.mjs PAGE CHROME PUPPETEER W H  < [{"beat":1,"times":[[0.5,["layers moving then"]]]}]   -> JSON list of findings
import { pathToFileURL } from "node:url";
import { readFileSync } from "node:fs";
const [page_, chrome, lib, W, H] = process.argv.slice(2);
const { default: puppeteer } = await import(pathToFileURL(lib).href);
const jobs = JSON.parse(readFileSync(0, "utf8")), out = [];
const browser = await puppeteer.launch({ executablePath: chrome, headless: "shell", args: ["--allow-file-access-from-files"] });
try {
  const page = await browser.newPage();
  await page.setViewport({ width: +W, height: +H });
  page.on("pageerror", e => out.push({ beat: 0, level: "FIX", text: "script error: " + (e.message || e) }));
  page.on("request", r => { if (!/^(file|data|blob):/.test(r.url())) out.push({ beat: 0, level: "FIX", text: "the page wants something from the internet: " + r.url() }); });
  page.on("requestfailed", r => /ABORTED/.test(r.failure()?.errorText) && /\.(mp4|webm)$/.test(r.url()) || out.push({ beat: 0, level: "FIX", text: "file not found: " + r.url().split("/page/").pop() }));
  await page.goto(pathToFileURL(page_).href, { waitUntil: "load" });
  await page.evaluate(() => document.fonts.ready.then(() => 0));
  if (await page.evaluate(() => !window.__timelines?.main)) { out.push({ beat: 0, level: "FIX", text: "the timeline was not built" }); }
  else for (const { beat, times } of jobs) for (const [t, moving] of times) out.push(...await page.evaluate((beat, t, moving) => {
    window.__timelines.main.seek(t, false);
    const W = innerWidth, H = innerHeight, found = [], say = (name, level, text) => found.push({ beat, level, name, t, text });
    const alpha = el => { let o = 1; for (let e = el; e && e.id !== "root"; e = e.parentElement) { const s = getComputedStyle(e); if (s.visibility === "hidden") return 0; o *= +s.opacity; } return o; };
    const texts = [];
    for (const layer of document.querySelectorAll(`#b${beat} .layer`)) {
      const name = layer.id.replace(/^b\d+-/, ""), text = layer.querySelector(".act > .text");
      const img = layer.querySelector("img"); if (img && !img.naturalWidth) say(name, "FIX", "the picture does not load");
      const part = layer.querySelector('.act > div > svg[class^="part-"]');
      if (part && !moving.includes(name) && alpha(part) > 0.5) {
        const p = part.getBoundingClientRect(), msgs = part.querySelector(".msgs"), slack = 0.006 * H, words = [...part.querySelectorAll("text")].filter(x => alpha(x) > 0.5);
        if (msgs && msgs.scrollHeight > msgs.clientHeight + 2) say(name, "FIX", "the messages do not fit the window; make the box taller or the text smaller");
        const boxes = words.map(x => x.getBoundingClientRect());
        boxes.forEach((x, i) => {
          if (x.left < p.left - slack || x.right > p.right + slack) say(name, "CHECK", `"${words[i].textContent}" is wider than the chart`);
          if (boxes.some((y, k) => k > i && Math.min(x.right, y.right) - Math.max(x.left, y.left) > 4 && Math.min(x.bottom, y.bottom) - Math.max(x.top, y.top) > x.height * 0.4)) say(name, "CHECK", `"${words[i].textContent}" runs into another label of the chart`);
        });
      }
      if (!text || moving.includes(name)) continue;
      const v = [...text.querySelectorAll(".v")].filter(x => alpha(x) > 0.5).pop(); if (!v || !v.textContent.trim()) continue;
      const r = document.createRange(); r.selectNodeContents(v);
      // Width from the letters, height from the lines: a font's own box has empty space above and below.
      const l = r.getBoundingClientRect(), h = v.getBoundingClientRect(), a = new DOMRect(l.left, h.top, l.width, h.height), b = text.getBoundingClientRect(), slack = 0.004 * H;
      const near = document.querySelector(`#b${beat} .view`), whole = !near || getComputedStyle(near).transform === "none" || new DOMMatrix(getComputedStyle(near).transform).a < 1.001; // words may leave a close-up
      const band = document.querySelector("#captions")?.getBoundingClientRect();
      if (band && Math.min(a.right, band.right) - Math.max(a.left, band.left) > 4 && Math.min(a.bottom, band.bottom) - Math.max(a.top, band.top) > 4) say(name, "CHECK", "its words reach into the captions; move the layer, or the box of the camera");
      if (!whole) continue;
      if (a.left < -1 || a.top < -1 || a.right > W + 1 || a.bottom > H + 1) say(name, "FIX", "the words run out of the frame");
      else if (a.width > b.width + slack * 4 || a.height > b.height * 1.06 + slack * 2) say(name, "CHECK", `the words need ${Math.round(a.width)}x${Math.round(a.height)}px, the box is ${Math.round(b.width)}x${Math.round(b.height)}px`);
      texts.push([name, a]);
    }
    texts.forEach(([n, a], i) => texts.slice(i + 1).forEach(([m, b]) => {
      const x = Math.min(a.right, b.right) - Math.max(a.left, b.left), y = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
      if (x > 4 && y > Math.min(a.height, b.height) * 0.3) say(n, "CHECK", `its words run into the words of \`${m}\``);
    }));
    return found;
  }, beat, t, moving));
  for (const { still } of jobs) if (still && await page.evaluate(() => !!window.__timelines?.main)) {
    await page.evaluate(async t => { window.__timelines.main.seek(t, false); await Promise.all([...document.images].map(i => i.decode().catch(() => 0))); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); }, still[0]);
    await page.screenshot({ path: still[1] });
  }
} finally { await browser.close(); }
const seen = new Set();
console.log(JSON.stringify(out.filter(f => { const k = [f.beat, f.name, f.text.replace(/\d+/g, "")].join(); return !seen.has(k) && seen.add(k); })));
