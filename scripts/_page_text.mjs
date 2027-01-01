// One page read for the text audits (S205 step 2, 23 Nov 2026): number_format_audit.mjs and glossary_audit.mjs
// read the same nine pages at the same two widths. The number audit saves what it read (--save DIR) and the
// glossary audit reads it back (--cache DIR) instead of loading each page a second time.
import { mkdirSync, readFileSync, writeFileSync, existsSync } from 'node:fs';
import { join } from 'node:path';
import { settle, appFrame } from './_settle.mjs';
import { unfold } from './_newlook.mjs';

// The page's text in every frame, collapsed sections opened. Two copies:
//   raw       document text as shown (the number audit's input);
//   glossary  the same with the cells of a column headed "NSE index" emptied, the one place the short form of
//             an index name is allowed (glossary 3). Columns are counted on the header's last row, colspans
//             included (the Screener has a group row above it).
// emCells: table cells holding "—" alone (number rule 5).
// frames: each frame's text as shown and, for a chart, the last date of its spec ("dates", lightweight-charts
//         "time"); frames[0] is the main document (the date audit, _page_dates.mjs, S164).
//   skipped: the frames that could not be read, each "url: error" (S264 C10-001: an empty catch dropped them, so a
//         frame's text, its "—" cells and its chart's end went unaudited and nothing said so). A frame is tried
//         twice; one that was detached in between has left the page and is not counted.
export async function readPageText(browser, url, width) {
  const p = await browser.newPage({ viewport: { width, height: 900 } });
  await p.goto(url);
  await p.waitForSelector('.site, .dh, [data-testid="stMainBlockContainer"] h1', { timeout: 180000 }).catch(() => {});
  await settle(p);                 // Streamlit's run over, fonts in, frames still (S205)
  const newlook = await unfold(await appFrame(p));
  const read = await readFrames(p.frames(), ms => p.waitForTimeout(ms));
  if (newlook) read.newlook = true;
  await p.close();
  return read;
}

// What one frame shows, run inside it: [text as shown, text with "NSE index" cells emptied, "—" cells, spec end].
function readFrame() {
  document.querySelectorAll('details').forEach(d => { d.open = true; });
  const cells = [...document.querySelectorAll('td')].filter(td => td.innerText.trim() === '—').length;
  const before = document.body.innerText;
  const at = (tr, col) => { let i = 0; for (const c of tr.children) { i += c.colSpan || 1; if (i > col) return c; } return null; };
  for (const table of document.querySelectorAll('table')) {
    const rows = table.querySelectorAll('thead tr');
    if (!rows.length) continue;
    let col = -1, i = 0;
    for (const c of rows[rows.length - 1].children) {
      if (c.innerText.replace(/[↕↑↓]/g, '').trim() === 'NSE index') { col = i; break; }
      i += c.colSpan || 1;
    }
    if (col < 0) continue;
    for (const tr of table.querySelectorAll('tbody tr')) { const c = at(tr, col); if (c) c.textContent = ''; }
  }
  // A chart's spec is JSON in its frame: its last date, the latest of every "dates" list's last item and
  // every lightweight-charts "time". The main document holds no spec.
  let specEnd = null;
  if (window.top !== window) {
    const h = document.documentElement.innerHTML;
    for (const m of h.matchAll(/"dates":\[[^\]]*?"(\d{4}-\d\d-\d\d)"\]/g)) if (!specEnd || m[1] > specEnd) specEnd = m[1];
    for (const m of h.matchAll(/"time":\s*"(\d{4}-\d\d-\d\d)"/g)) if (!specEnd || m[1] > specEnd) specEnd = m[1];
  }
  return [before, document.body.innerText, cells, specEnd];
}

const frameName = f => { try { return f.url() || 'a frame'; } catch { return 'a frame'; } };
const gone = f => { try { return f.isDetached(); } catch { return false; } };

// The read of every frame, in page order. `wait(ms)` is the pause before a frame's second try.
export async function readFrames(frameList, wait = ms => new Promise(r => setTimeout(r, ms))) {
  let raw = '', glossary = '', emCells = 0;
  const frames = [], skipped = [];
  for (const f of frameList) {
    let r = null, err = null;
    for (let k = 0; k < 2 && !r; k++) {
      try { r = await f.evaluate(readFrame); } catch (e) {
        err = e;
        if (gone(f)) break;
        if (k === 0) await wait(1500);        // a frame still loading: once more after a pause
      }
    }
    if (!r) {
      if (!gone(f)) skipped.push(`${frameName(f)}: ${String((err && err.message) || err).split('\n')[0]}`);
      continue;
    }
    raw += r[0] + '\n'; glossary += r[1] + '\n'; emCells += r[2];
    frames.push({ text: r[0], specEnd: r[3] });
  }
  return { raw, glossary, emCells, frames, skipped };
}

// The line a caller prints when frames went unread, or null: an unread frame is never a silent pass.
export function skippedLine(read) {
  const s = (read && read.skipped) || [];
  return s.length ? `  ${s.length} frame(s) not read, so not audited: ${s.slice(0, 3).join(' | ')}${s.length > 3 ? ` (+${s.length - 3})` : ''}` : null;
}

const file = (dir, url, width) => join(dir, `${encodeURIComponent(url)}@${width}.json`);

export function savePageText(dir, url, width, text) {
  mkdirSync(dir, { recursive: true });
  writeFileSync(file(dir, url, width), JSON.stringify(text));
}

// The saved read of this page at this width, or null when there is none (then the caller loads the page).
export function cachedPageText(dir, url, width) {
  if (!dir) return null;
  const f = file(dir, url, width);
  return existsSync(f) ? JSON.parse(readFileSync(f, 'utf8')) : null;
}
