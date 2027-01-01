#!/usr/bin/env node
// Every row of a page's requirements list must be met by the page given:
//   node scripts/check_dashboard_requirements.mjs path/to/page.html [docs/<PAGE>_REQUIREMENTS.md]
// The list defaults to docs/DASHBOARD_REQUIREMENTS.md; its "Order:" line, when present, sets the section order.
// Renders the page in Chromium, reads its text, and checks each row's marker.
// Exit 1 when any row fails, listing them.
// A marker may name what must be done first, read after the page's own text:
//   [click Kite basket] Download basket CSV   -- tap the button or tab with that text, then read
//   [phone] On a wider screen                  -- read the page at 412 px wide
//   [css .qp-kick] Market                      -- read only the elements that selector matches
//     (a word the menu also shows, like a page's name, proves nothing read from the whole page)
//   {date}                                     -- any date as the pages write it ("30 Nov 2026"), so a row
//     does not pin the session it was written on (STOCK row 6 named 20 Nov and failed once data reached 30 Nov)
// A row whose condition the page cannot show today (e.g. an unranked holding) names the test that covers it.
import { readFileSync } from 'node:fs';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
import { settle, appFrame } from './_settle.mjs';
import { unfold } from './_newlook.mjs';   // waits until the run is over, as the Backtest needs (21 Nov 2026)
import { parseRows, seen } from './_requirements.mjs';
const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const docText = readFileSync(resolve(root, process.argv[3] || 'docs/DASHBOARD_REQUIREMENTS.md'), 'utf8');
let rows;
try { rows = parseRows(docText); } catch (err) { console.error(String(err.message || err)); process.exit(2); }
const page = process.argv[2];
if (!page) { console.error('usage: check_dashboard_requirements.mjs <page.html | url>'); process.exit(2); }
const b = await chromium.launch();
const target = /^https?:/.test(page) ? page : 'file://' + resolve(page);
async function read(p) {
  let t = '';
  for (const f of p.frames()) {
    // Collapsed sections count: what a reader can open is on the page.
    try { t += await f.evaluate(() => { document.querySelectorAll('details').forEach(d => { d.open = true; }); return ''; }) + await f.evaluate(() => document.body.innerText + '\n' + [...document.querySelectorAll('summary,button,[aria-label]')].map(e => e.textContent + ' ' + (e.getAttribute('aria-label') || '')).join('\n') + '\n' + [...document.querySelectorAll('input')].map(e => e.value || '').join('\n')) + '\n'; } catch { /* a frame still loading */ }
  }
  return t;
}
async function open(width) {
  const p = await b.newPage({ viewport: { width, height: 900 } });
  await p.goto(target);
  await p.waitForSelector('.site, .dh, #nl, [data-testid="stMainBlockContainer"] h1', { timeout: 180000 }).catch(() => {});
  await settle(p);
  await unfold(await appFrame(p));     // a page of the new look (S388): its folds and "Figures" tables
  return p;
}
const p = await open(1280);
// The page's text and every chart frame's (the Dashboard's charts are frames).
let text = await read(p), extra = {};
for (const r of rows) for (const m of r.marker.matchAll(/\[click ([^\]]+)\]/g)) extra[m[1]] = '';
for (const label of Object.keys(extra)) {
  // Each tap on a fresh page: one tap can change what the next would find (My holdings hides the model book's basket).
  const p = await open(1280);
  try {
    const esc = label.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    const btn = p.getByRole('button', { name: new RegExp(esc) }).or(p.getByRole('tab', { name: new RegExp(esc) })).or(p.getByText(label, { exact: true }));
    await btn.first().waitFor({ timeout: 90000 }); await btn.first().click({ timeout: 8000 }); await settle(p); extra[label] = await read(p); }
  catch (err) { console.error("could not tap", label, String(err).slice(0, 200)); extra[label] = ""; }
}
// Each [css SELECTOR] marker reads only what that selector matches, in every frame.
const css = {};
for (const r of rows) for (const m of r.marker.matchAll(/\[css ([^\]]+)\]/g)) css[m[1]] = '';
for (const sel of Object.keys(css)) for (const f of p.frames()) {
  try { css[sel] += await f.evaluate(q => [...document.querySelectorAll(q)].map(e => e.textContent).join('\n'), sel) + '\n'; } catch { /* a frame still loading */ }
}
let phone = '';
if (rows.some(r => r.marker.includes('[phone]'))) { const q = await open(412); phone = await read(q); }
// An error Streamlit drew, read while the browser is open: read after b.close() every evaluate threw into the
// catch and nothing was ever printed (S264 C10-040).
let shown = '';
for (const f of p.frames()) { try { shown += await f.evaluate(() => [...document.querySelectorAll('[data-testid="stException"], [data-testid="stAlert"]')].map(e => e.innerText).join('\n')) + '\n'; } catch { /* a frame still loading */ } }
await b.close();
// Kickers are upper-cased by CSS, so compare without case.
const low = text.toLowerCase();
// ' + ' joins texts that must all appear; '|' separates alternatives within each.
const has = part => {
  const c = part.match(/^\s*\[click ([^\]]+)\]\s*(.*)$/), ph = part.match(/^\s*\[phone\]\s*(.*)$/);
  const k = part.match(/^\s*\[css ([^\]]+)\]\s*(.*)$/);
  if (k) return k[2].split('|').some(m => seen(m, css[k[1]] || ''));
  if (c) return c[2].split('|').some(m => seen(m, extra[c[1]] || ''));
  if (ph) return ph[1].split('|').some(m => seen(m, phone));
  return part.split('|').some(m => seen(m, low));
};
const fails = rows.filter(r => !r.marker.split(' + ').every(has));
// The seven sections must appear in the agreed order.
const orderLine = docText.split('\n').find(l => l.startsWith('Order:'));
const isDashboard = !process.argv[3] || /DASHBOARD_REQUIREMENTS/.test(process.argv[3]);
// A page whose order is not yet agreed has no Order line: nothing to check (the Dashboard keeps its built-in order).
const order = orderLine ? orderLine.slice(6).split('→').map(x => x.trim().toLowerCase()) : !isDashboard ? [] :
  ['1 · the book this month', '2 · what happens on', '3 · is momentum still working?', '4 · money flows', '5 · size, and where momentum works', '6 · where the book is strong and weak', 'at a glance'];
let pos = 0, inOrder = true;
for (const o of order) { const i = low.indexOf(o, pos); if (i < 0) { inOrder = false; break; } pos = i + o.length; }
if (!inOrder) fails.push({n: 'order', req: 'sections in the agreed order', marker: order.join(' → ')});
console.log(`${rows.length + 1 - fails.length} of ${rows.length + 1} checks met (${rows.length} requirements and the section order)`);
for (const f of fails) console.log(`FAIL ${f.n}: ${f.req}  (marker: ${f.marker})`);
if (fails.length) {
  // Say why, not only what: an error Streamlit drew, and the last words on the page.
  if (shown.trim()) console.log('Page shows:\n' + shown.trim().slice(0, 1500));
  console.log('Page ends: ' + text.trim().slice(-300).replace(/\s+/g, ' '));
}
process.exit(fails.length ? 1 : 0);
