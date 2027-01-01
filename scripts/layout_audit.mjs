// Layout audit for a page of the terminal (owner, 20 Nov 2026: "Why doesn't your audit catch such issues?").
// The requirements check reads text; this one reads geometry, in the main page and in every chart frame:
//   1. a table column whose heading does not line up with its values (right-aligned numbers under a
//      left-aligned heading, or the reverse), measured from where the text is drawn;
//   2. a row label that wraps to three lines or more (the column is too narrow for its words);
//   3. a chart whose drawing leaves more than a fifth of its width empty, or whose readout takes
//      more than a quarter of the frame's height;
//   4. a bar track wider than 520 px (a bar across a whole desktop screen is hard to compare);
//   5. a frame taller than what it draws, an empty band of 48 px or more between blocks, and anything
//      wider than the screen;
//   6. (S193 H5) a time-range chart that opens off the range its spec states (the pressed chip, or the first
//      date drawn), a chart with no readout at rest, and a Streamlit period picker (3M / 12M / 3Y / All
//      buttons on the page: one period picker, and it is in the chart).
// A probe that throws in a frame still on the page is a finding ("probe could not run"), not a clean frame (S264
// C11-022: until 3 Dec 2026 it was counted as no findings). A frame that went away before it was measured is named
// on stderr and counted on the page's last line.
// A page of the new look (S388) stands in the page itself, with no frames: 1, 2 and the sideways scroll are read as
// above, 3 on its own pictures (.plot svg) and "a picture read point by point has a reading line at rest" (.rd with
// words: several say how to ask, so no figure is required of it). Not applied there: frames taller than their drawing (there are none), the period picker (no Streamlit
// buttons) and the empty band (the space between parts is the design's own; scripts/newlook_check.mjs and the approved
// drawings take its place).
// Usage: node scripts/layout_audit.mjs <url> [widths=412,1400] [--open]   exit 1 when anything is found.
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
import { settle, framesStill } from './_settle.mjs';
import { isNewLook, unfold } from './_newlook.mjs';

const url = process.argv[2] || 'http://localhost:8501/portfolio';
const widths = (process.argv.find(a => /^\d+(,\d+)*$/.test(a)) || '412,1400').split(',').map(Number);

function probe() {
  const out = [];
  const txt = el => (el.innerText || '').trim().replace(/\s+/g, ' ').slice(0, 40);
  const box = el => { const rs = []; const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);   // text hidden for screen readers is skipped
    for (let n = w.nextNode(); n; n = w.nextNode()) { if (!n.textContent.trim() || n.parentElement.closest('.vh')) continue;
      const r = document.createRange(); r.selectNodeContents(n); rs.push(...[...r.getClientRects()].filter(q => q.width > 0)); }
    if (!rs.length) return null; return { l: Math.min(...rs.map(q => q.left)), r: Math.max(...rs.map(q => q.right)) }; };
  const visible = el => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(el).visibility !== 'hidden'; };
  // 1, 2: tables
  for (const t of document.querySelectorAll('table')) {
    if (!visible(t)) continue;
    const head = t.tHead && t.tHead.rows[t.tHead.rows.length - 1]; if (!head) continue;
    const body = [...(t.tBodies[0]?.rows || [])].filter(r => r.cells.length === head.cells.length);
    [...head.cells].forEach((th, j) => {
      if (!txt(th) || th.colSpan > 1) return;
      const cells = body.map(r => r.cells[j]).filter(c => txt(c) && txt(c) !== '—' && txt(c) !== '–');
      if (cells.length < 2) return;
      const hb = box(th), cb = cells.map(box).filter(Boolean); if (!hb || !cb.length) return;
      const al = c => { const a = getComputedStyle(c).textAlign; return a === 'right' || a === 'end' ? 'right' : a === 'center' ? 'center' : 'left'; };
      const kinds = cells.map(al), side = kinds.filter(k => k === 'right').length * 2 > kinds.length ? 'right' : kinds.filter(k => k === 'center').length * 2 > kinds.length ? 'center' : 'left';
      const rs = cb.map(b => b.r), ls = cb.map(b => b.l);
      if (side === 'right' && Math.abs(hb.r - Math.max(...rs)) > 3) out.push(['heading not over its numbers', `${txt(th)}: heading ends ${Math.round(hb.r)}, values end ${Math.round(Math.max(...rs))}`]);
      if (side === 'left' && Math.abs(hb.l - Math.min(...ls)) > 3) out.push(['heading not over its column', `${txt(th)}: heading starts ${Math.round(hb.l)}, values start ${Math.round(Math.min(...ls))}`]);
      if (side === 'center' && Math.abs((hb.l + hb.r) / 2 - (Math.min(...ls) + Math.max(...rs)) / 2) > 4) out.push(['heading not centred on its column', txt(th)]);
      if (side === 'left' && cells.length >= 3 && cells.filter(c => /^[−+\-#\d₹.,% ]+%?$/.test(txt(c))).length * 2 > cells.length)
        out.push(['numbers set left', `${txt(th)}: figures should line up on the right`]);
    });
    for (const r of body) { const c = r.cells[0]; if (!c) continue; const lh = parseFloat(getComputedStyle(c).lineHeight) || 18;
      // A name with a note of its own under it (<small>, as on Actions) is two labels: each is counted by itself.
      const note = c.querySelector('small'), own = note && note.previousElementSibling;
      for (const part of own ? [own, note] : [c.firstChild || c]) {
        // The words' own boxes: an element inside adds a box of its own a pixel or two off the line, which is no line.
        const tops = [], w = document.createTreeWalker(part, NodeFilter.SHOW_TEXT);
        for (let n = part.nodeType === 3 ? part : w.nextNode(); n; n = part.nodeType === 3 ? null : w.nextNode()) {
          if (!n.textContent.trim()) continue; const b = document.createRange(); b.selectNodeContents(n); tops.push(...[...b.getClientRects()].map(q => q.top)); }
        const lines = tops.sort((a, b) => a - b).filter((t, i) => !i || t - tops[i - 1] > 4).length;
        if (lines >= 3) out.push(['row label wraps', `${txt(c)} takes ${lines} lines`]); } }
  }
  // 3: charts in this document
  for (const svg of document.querySelectorAll('.chart svg, #nl .plot > svg')) {
    if (!visible(svg)) continue; const sb = svg.getBoundingClientRect();
    // A new-look picture draws with dots, lines and words too: all of them are its drawing.
    const marks = [...svg.querySelectorAll(svg.closest('#nl') ? 'path,rect,circle,line,text' : 'path,rect')].map(e => e.getBoundingClientRect()).filter(q => q.width > 0);
    if (!marks.length) continue;
    const used = Math.max(...marks.map(q => q.right)) - Math.min(...marks.map(q => q.left));
    if (used / sb.width < 0.8) out.push(['chart leaves width empty', `drawing uses ${Math.round(used)} of ${Math.round(sb.width)} px`]);
  }
  const ro = document.querySelector('.readout'), card = document.getElementById('c');
  if (ro && card && visible(ro) && document.querySelector('.chart svg') && ro.getBoundingClientRect().height > 0.25 * card.getBoundingClientRect().height)
    out.push(['readout crowds the chart', `${Math.round(ro.getBoundingClientRect().height)} of ${Math.round(card.getBoundingClientRect().height)} px`
      // What wrapped, so a failure on a runner is readable from its log: each line's text and width, the readout's width.
      + ` (readout ${Math.round(ro.getBoundingClientRect().width)} px wide: `
      + [...ro.querySelectorAll('*')].filter(e => !e.children.length && e.textContent.trim())
          .map(e => `"${e.textContent.trim()}" ${Math.round(e.getBoundingClientRect().width)}x${Math.round(e.getBoundingClientRect().height)}`).join(' | ') + ')']);
  for (const rd of document.querySelectorAll('#nl .rd[aria-hidden]')) if (visible(rd) && !rd.closest('.rd-all') && !rd.innerText.trim())
    out.push(['chart has no readout at rest', `"${txt(rd)}"`]);
  // 4: bar tracks
  for (const el of document.querySelectorAll('.pf-ibar, .dh-ibar, .tt')) if (visible(el) && el.getBoundingClientRect().width > 520)
    out.push(['bar track too wide', `${Math.round(el.getBoundingClientRect().width)} px`]);
  // 5: wider than the screen
  const sw = document.documentElement.scrollWidth; if (sw > innerWidth + 1) out.push(['wider than the screen', `${sw} > ${innerWidth}`]);
  return out;
}

// 6. In a chart frame, before any pointer or key: the range it opened on, and its readout.
function chartProbe(kind) {
  const out = [];
  const el = document.getElementById('c') || document.getElementById('root'); if (!el) return out;
  const d = el.dataset;
  if (d.rangeDefault) {
    const want = String(d.rangeDefault).toLowerCase();
    const pressed = [...document.querySelectorAll('[aria-label="Period"] .chip[aria-pressed="true"], .rg button[aria-pressed="true"]')].map(b => b.textContent.trim().toLowerCase());
    if (pressed.length && !pressed.includes(want)) out.push(['chart opens off its stated range', `${kind}: the pressed chip is ${pressed.join(',')}, the spec says ${d.rangeDefault}`]);
    const m = /^(\d+)([MY])$/i.exec(d.rangeDefault), n = m ? (+m[1]) * (m[2].toUpperCase() === 'Y' ? 12 : 1) : 0;
    let ok = true, why = '';
    if (!n) { ok = d.rangeFrom === d.rangeFirst; why = `draws from ${d.rangeFrom}, its data from ${d.rangeFirst}`; }
    else { const [y, mo, dd] = d.rangeTo.split('-').map(Number); let k = (mo - 1) - n, yy = y + Math.floor(k / 12); k = ((k % 12) + 12) % 12;
      const target = Date.UTC(yy, k, Math.min(dd, new Date(Date.UTC(yy, k + 1, 0)).getUTCDate()));
      const from = Date.parse(d.rangeFrom + 'T00:00:00Z'), first = Date.parse(d.rangeFirst + 'T00:00:00Z');
      ok = Math.abs(from - target) <= 7 * 864e5 || (first > target && d.rangeFrom === d.rangeFirst);
      why = `draws from ${d.rangeFrom}, ${d.rangeDefault} before ${d.rangeTo} is ${new Date(target).toISOString().slice(0, 10)}`; }
    if (!ok) out.push(['chart opens off its stated range', `${kind}: ${why}`]);
  }
  if (['holdings', 'history', 'stable'].includes(kind)) return out;
  const vis = e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && !e.closest('[hidden]'); };
  const reads = kind === 'lw' ? [...document.querySelectorAll('.lg')].slice(0, 1) : [...el.querySelectorAll('.readout, .ph')].filter(vis);
  for (const r of reads) { const t = (r.innerText || '').trim();
    // The month chart at rest reads the book's row. On the night a book is bought the book has no month yet, so the
    // readout names the book and reads "–" (PAGE_DESIGN rule 5). It used to carry a digit only because it printed a
    // made-up "−5.2 pts" there (S264 C07-017). Any other chart, or a readout without the book named, still needs a figure.
    const noMonthYet = kind === 'month' && /The book/.test(t) && /(^|\s)–(\s|$)/.test(t);
    if ((!/\d/.test(t) && !noMonthYet) || (kind === 'lw' && !/(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)/.test(t)))
      out.push(['chart has no readout at rest', `${kind}: "${t.slice(0, 40)}"`]); }
  return out;
}
// S273: a table's verdict column, headed "Status", is read without a sideways drag. Tables may scroll inside their
// own box (PAGE_DESIGN §3), so nothing above caught it: the owner's phone screenshot (4 Dec 2026) showed
// Configuration's dates and never a Behind or Current.
function tableProbe() {
  const out = [];
  for (const box of document.querySelectorAll('.saas-table-wrapper, .dt-box')) {
    const b = box.getBoundingClientRect();
    for (const th of box.querySelectorAll('thead th')) {
      if (!/^(status|checked)$/i.test(th.innerText.trim()) || getComputedStyle(th).display === 'none') continue;
      const r = th.getBoundingClientRect();
      if (r.right > b.right + 1) out.push(['status column out of view', `ends at ${Math.round(r.right - b.left)} px in a ${Math.round(b.width)} px box`]);
    }
  }
  return out;
}
const pickers = () => [...document.querySelectorAll('[data-testid="stButtonGroup"]')].map(g => [...g.querySelectorAll('button')].map(b => b.innerText.trim()))
  .filter(t => t.length > 1 && t.every(x => /^(\d+[MY]|All)$/.test(x))).map(t => ['period picker outside the chart', t.join(' · ')]);

const b = await chromium.launch(); let bad = 0;
for (const w of widths) {
  const p = await b.newPage({ viewport: { width: w, height: 900 } });
  await p.goto(url); await p.waitForSelector('.dh, .qp-head, .scr-head, #nl', { timeout: 240000 }); await settle(p);
  const newlook = await isNewLook(p.mainFrame());
  if (newlook) await unfold(p.mainFrame());
  if (process.argv.includes('--open')) { for (const s of await p.locator('[data-testid="stExpander"] summary').all()) await s.click(); await settle(p); }
  const H = await p.evaluate(() => (document.querySelector('[data-testid="stMain"]') || document.scrollingElement).scrollHeight);
  await p.setViewportSize({ width: w, height: Math.min(H + 50, 16000) }); await framesStill(p);
  const found = []; let gone = 0;
  for (const f of p.frames()) {
    const html = f === p.mainFrame() ? '' : await f.content().catch(() => '');
    const where = f === p.mainFrame() ? 'page' : ((html.match(/render\("(\w+)"/) || [])[1] || (/const ONE_LINE=/.test(html) ? 'lw' : null)
      || (/class="saas-table"/.test(html) ? 'table' : null));
    if (!where) continue;
    const run = (fn, arg) => f.evaluate(fn, arg).catch(e => {
      if (f.isDetached()) { gone++; console.error(`${w} ${where}: frame went away before it was measured`); return []; }
      return [['probe could not run', String(e).split('\n')[0].slice(0, 160)]]; });
    if (where === 'table') { for (const [k, d] of await run(tableProbe)) found.push([where, k, d]); continue; }
    if (where !== 'lw') for (const [k, d] of await run(probe)) found.push([where, k, d]);
    for (const [k, d] of await run(where === 'page' ? pickers : chartProbe, where)) found.push([where, k, d]);
    if (where === 'lw') continue;
    if (f !== p.mainFrame()) { const fe = await f.frameElement();
      // A frame is sized by Streamlit from its first drawing, which can be in the fallback font; it shrinks
      // once the web font has loaded. Measure again after a pause before calling it too tall.
      const spare = async () => { const fb = await fe.boundingBox();
        const inner = await f.evaluate(() => Math.round(document.getElementById('c').getBoundingClientRect().bottom));
        return fb ? Math.round(fb.height - inner) : 0; };
      let sp = await spare();
      // Twice, the second for longer: on 24 Dec 2026 a Market frame read 26 px after one pause and passed unchanged on the re-run.
      for (const same of [3, 12]) if (sp > 24) { await framesStill(p, { same }); sp = await spare(); }
      if (sp > 24) found.push([where, 'frame taller than its drawing', `${sp} px spare`]); }
  }
  const gaps = newlook ? [] : await p.evaluate(() => {
    const main = document.querySelector('[data-testid="stMainBlockContainer"]') || document.querySelector('[data-testid="stMain"]');
    const els = [...main.querySelectorAll('.dh *, iframe, [data-testid="stExpander"], [data-testid="stButtonGroup"], [data-testid="stDownloadButton"], [data-testid="stHtml"] > * > *, [data-testid="stElementContainer"], [data-testid="stPopover"]')]
      .filter(e => !e.checkVisibility || e.checkVisibility())   // a closed expander's contents are measured but not seen
      .map(e => e.getBoundingClientRect()).filter(r => r.height > 0 && r.width > 0).map(r => [r.top + scrollY, r.bottom + scrollY]);
    const top = Math.min(...els.map(e => e[0])), bot = Math.max(...els.map(e => e[1]));
    const cover = new Uint8Array(Math.ceil(bot) + 2); for (const [t, b] of els) for (let y = Math.floor(t); y < Math.ceil(b); y++) cover[y] = 1;
    const out = []; let s = -1;
    for (let y = Math.floor(top); y <= bot; y++) { if (!cover[y] && s < 0) s = y; if (cover[y] && s >= 0) { if (y - s >= 48) out.push(`${y - s} px empty at y=${s}`); s = -1; } }
    const end = main.getBoundingClientRect().bottom + scrollY - bot; if (end > 80) out.push(`${Math.round(end)} px empty after the last block`);
    return out; });
  for (const g of gaps) found.push(['page', 'empty band', g]);
  const seen = new Set();
  for (const f of found) { const k = f.join('|'); if (seen.has(k)) continue; seen.add(k); console.log(w, ...f); bad++; }
  console.log(w, (found.length ? `${seen.size} layout findings` : 'clean')
    + (gone ? `; ${gone} frame probes not run, the frame went away` : ''));
  await p.close();
}
await b.close(); process.exit(bad ? 1 : 0);
