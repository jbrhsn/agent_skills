/* diagram-studio: the finished diagram as one <section class="scene"> for a Slide Studio page. Runs only during the check.
   Step 1 here is the opening picture there, so every step number becomes one less. */
window.dgScene = id => {
  const D = document, C = D.getElementById('canvas'), F = JSON.parse((D.getElementById('dg-facts') || {}).textContent || 'null');
  id = (id || D.title || 'diagram').toLowerCase().replace(/[^\p{L}\p{N}]+/gu, '-').replace(/^-|-$/g, '') || 'diagram';
  const box = C.cloneNode(true), less = s => s.replace(/\d+/g, n => Math.max(0, n - 1));
  box.querySelectorAll('script,[data-link],[data-caption]').forEach(e => e.remove());
  box.querySelectorAll('*').forEach(e => {
    e.classList.remove('dg-off', 'dg-dim', 'dg-lit'); if (!e.getAttribute('class')) e.removeAttribute('class');
    const s = e.dataset.step, f = e.dataset.focus;
    if (s != null) { if (/^[01]$/.test(s.trim())) e.removeAttribute('data-step'); else e.dataset.step = less(s); }
    if (f != null) e.dataset.focus = less(f);
    for (const k of ['is', 'a', 'b', 'dir', 'sig', 'words', 'of', 'ok', 'callout', 'tip', 'line', 'arrange', 'put', 'nudge', 'lane', 'head', 'icon']) delete e.dataset[k];
  });
  let css = [...D.querySelectorAll('style')].filter(s => s.id !== 'dg-base' && !/^#canvas\{margin:0!important\}$/.test(s.textContent)).map(s => s.textContent).join('\n').replace(/\/\*[\s\S]*?\*\//g, ''), out = '';
  css = css.replace(/@(keyframes|font-face)[^{]*\{(?:[^{}]|\{[^{}]*\})*\}/g, m => { out += m + '\n'; return ''; }).replace(/#canvas\b/g, ':scope').replace(/(^|[},\s])(?::root|html|body)(?=\s*[{,])/g, '$1:scope');
  const n = window.DG.max, lines = Array.from({ length: n || 1 }, (_, i) => i + 1).join(' | '), esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
  const says = F && F.steps.length ? F.steps.map((s, i) => `     ${i + 1}. ${s.text}`).join('\n').replace(/--/g, '- -') : '     (no sentences in the facts list)';
  return `<!-- Paste this section into the page. data-lines must match the line numbers of the script. Sentences, one per step:\n${says} -->\n<style>\n${out}@scope (#${id}) {\n${css.trim()}\n:where(.dg-say){font-size:var(--dg-px);color:var(--dg-ink);max-width:11em;line-height:1.2;text-align:center;text-wrap:balance;font-weight:600}\n}\n</style>\n<section class="scene" id="${id}" data-lines="${lines}"${n > 1 ? ` data-steps="${n - 1}"` : ''}>\n${box.innerHTML.trim()}\n<aside class="notes">${esc((F && F.question) || '')}</aside>\n</section>`;
};
