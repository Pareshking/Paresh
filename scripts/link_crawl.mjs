#!/usr/bin/env node
// Link crawler (S193 item K; owner, 23 Nov 2026, "Approved"): every page on each system, every link.
// Runs in v1-full-validation after the layout audit (S193 K2); report: docs/archive/S193_ITEM_K_2026-11-23.md.
//   node scripts/link_crawl.mjs [BASE_URL] [--out DIR] [--systems 750,1000,nano] [--pages dashboard,actions]
//        [--stocks RELIANCE,X1000,XNANO] [--cap 25] [--jobs 3] [--no-external]
// For each source page x system it records every link (main page, chart/table frames incl. srcdoc,
// Streamlit page links in the header and menu, clickable table rows) and checks:
//   a) the link opens: no "Page not found", no exception or error box, not an empty page;
//   b) ?sys= is kept when the source had it, and none is added on the 750 (the default);
//   c) a #section link's id exists on the target page, on that system;
//   d) Back returns to the source page (not the target, not a redirect loop); scroll kept is informational;
//   e) the page was read and clicked in full: a frame whose links could not be read, or a link over --cap
//      that was not clicked, is a failure (S264 C11-022: both were dropped silently until 3 Dec 2026).
// The pages are app.py's: one there and not in PAGES, or at another address, stops the run before it starts.
// Systems: the 750, the 1000 and Nano (the > ₹2,000 Cr list, the Ultra Nano Cap list from 30 Dec 2026); Combined only when --systems names it (v1-full-validation's
// nightly and manual runs do, S264 C11-022; a PR run crawls the three).
// Links are deduped by (source page, system, href pattern: symbol, industry and list values masked),
// and capped per page. Trimmed for CI (253-338 s on three systems, 2-4 Dec 2026; S193 K2): the header and menu links are the same on every
// page and carry the system in the session, so they are clicked once in all (the first system's Dashboard)
// and only read elsewhere; a link to a stock page is clicked once per system, not once per page (a page's
// own table row is still clicked on each page: F1's Back loop was page by page). External links are listed
// and checked with curl unless --no-external.
// The new look (S388): a page that stands in static/newlook/pages/ and is drawn in its new form (#nl) is crawled once, on
// the first system only, because which list it shows is kept in the browser and not in the address; for the same reason
// check b is not asked of a link from or to such a page. The page is waited for until it is drawn whole, "the page
// cannot be shown" (#ld-line) is a failure like an error box, the menu is the header, and every fold is opened first.
// Today's pages beside them are crawled as before.
// Writes DIR/links.json (every link seen) and DIR/results.json (every check); exit 1 on a failure: a dead link,
// a lost ?sys=, a missing #section, or Back that does not return.
import { createRequire } from 'node:module';
import { writeFileSync, mkdirSync, readFileSync, readdirSync, existsSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const here = dirname(fileURLToPath(import.meta.url));
const { settle } = await import(resolve(here, '_settle.mjs'));
const { isNewLook, unfold } = await import(resolve(here, '_newlook.mjs'));
// The pages that have a new form, found from their folders, by address: the Dashboard's is "".
const NEW_PAGES = new Set(existsSync(resolve(here, '..', 'static/newlook/pages'))
  ? readdirSync(resolve(here, '..', 'static/newlook/pages')).map(n => (n === 'dashboard' ? '' : n)) : []);
const newAddresses = new Set();   // the addresses seen drawn in the new form
const pathWord = u => { try { return new URL(u).pathname.replace(/^\//, ''); } catch { return ''; } };

const args = process.argv.slice(2);
const opt = (name, dflt) => { const i = args.indexOf(`--${name}`); return i >= 0 ? args[i + 1] : dflt; };
const flag = name => args.includes(`--${name}`);
const BASE = (args.find(a => /^https?:/.test(a)) || 'http://localhost:8501/').replace(/\/?$/, '/');
const OUT = opt('out', '.');
const SYSTEMS = opt('systems', '750,1000,nano').split(',');
const CAP = Number(opt('cap', 25));
const JOBS = Number(opt('jobs', 3));
const PAGES = [
  ['Dashboard', ''], ['Actions', 'actions'], ['Portfolio', 'portfolio'], ['Screener', 'screener'],
  ['Market', 'market'], ['Sectors', 'sectors'], ['Indices', 'indices'], ['Backtest', 'backtest'],
  ['Guide', 'guide'], ['Watchlist', 'watchlist?wl=TCS,RELIANCE'], ['Configuration', 'configuration'],
  ['Data', 'data'],
];
// Checked against app.py's _PAGES (title and url_path; the default page is served at "/").
{
  const app = readFileSync(resolve(here, '..', 'app.py'), 'utf8');
  const block = (app.match(/^_PAGES = \[([\s\S]*?)^\]/m) || [])[1] || '';
  const appPages = [...block.matchAll(/st\.Page\(([^)]*)\)/g)].map(([, a]) => [(a.match(/title="([^"]+)"/) || [])[1],
    /default=True/.test(a) ? '' : (a.match(/url_path="([^"]+)"/) || [])[1]]);
  const ours = new Map(PAGES.map(([n, path]) => [n, path.split('?')[0]]));
  const off = appPages.filter(([t, path]) => ours.get(t) !== path).map(([t, path]) => `${t} (/${path})`);
  if (!appPages.length || off.length || ours.size !== appPages.length) {
    console.error(`PAGES differs from app.py's _PAGES: ${off.join(', ') || `${ours.size} here, ${appPages.length} there`}`);
    process.exit(1);
  }
}
const pageFilter = opt('pages', '');
const NAV_IDS = new Set(['stPageLink-NavLink']);
mkdirSync(OUT, { recursive: true });

const sysQuery = s => (s === '750' ? '' : `sys=${encodeURIComponent(s)}`);
function withSys(path, s) {
  const q = sysQuery(s); if (!q) return BASE + path;
  return BASE + path + (path.includes('?') ? '&' : '?') + q;
}
const rel = u => { try { const x = new URL(u); return x.pathname.replace(/^\//, '') + x.search + x.hash; } catch { return u; } };
const sysOf = u => { try { return new URL(u).searchParams.get('sys'); } catch { return null; } };
const sameDoc = (a, b) => { try { const x = new URL(a), y = new URL(b); return x.pathname === y.pathname && x.search === y.search; } catch { return a === b; } };

// "See it in the Nifty 1000 →" switches system on purpose: its ?sys= is the named system's (none for the 750).
// Nano is named after its newest list's rule (extra_universe.NANO_TERMS): "> ₹2,000 Cr" until the 30 Dec 2026 list, "Ultra Nano Cap"
// from it (S198 (e)). Rehearsal 1 (15 Dec) found the second missing: "See it in Ultra Nano Cap →" read as a lost ?sys=.
const SYS_NAMES = [['Nifty 750', null], ['Nifty 1000', '1000'], ['> ₹2,000 Cr', 'nano'], ['Ultra Nano Cap', 'nano'], ['Combined', 'combined']];
function crossSystem(text) {
  if (!/^See it in /.test(text || '')) return undefined;
  const hit = SYS_NAMES.find(([n]) => text.includes(n));
  return hit ? hit[1] : undefined;
}

function pattern(href) {
  if (!href) return '(empty)';
  if (/^(https?:)?\/\//.test(href) && !href.startsWith(BASE)) { try { return 'ext:' + new URL(href, BASE).host; } catch { return 'ext:' + href; } }
  const [pathq, hash = ''] = href.split('#');
  const [path, q = ''] = pathq.split('?');
  const ps = new URLSearchParams(q);
  const keys = [...ps.keys()].sort().map(k => `${k}=${['stock', 'ind', 'wl'].includes(k) ? '{' + k + '}' : ps.get(k)}`);
  return path + (keys.length ? '?' + keys.join('&') : '') + (hash ? '#' + hash : '');
}

async function load(p, url) {
  await p.goto(url, { waitUntil: 'domcontentloaded', timeout: 180000 });
  await p.waitForSelector('[data-testid="stMainBlockContainer"]', { timeout: 180000 }).catch(() => {});
  await p.waitForTimeout(600);
  await settle(p);
  await noteNew(p);
}
// A page in the new form: its address is kept, and its folds are opened so that the links in them are read.
async function noteNew(p) {
  if (await unfold(p.mainFrame())) newAddresses.add(pathWord(p.url()));
}

// What a page shows: "Page not found", exceptions, error boxes, how much text, which ids.
async function state(p) {
  const main = await p.evaluate(() => {
    const m = document.querySelector('[data-testid="stMainBlockContainer"]');
    const sc = document.querySelector('[data-testid="stMain"]');
    const nl = document.querySelector('#nl'), bad = document.querySelector('#ld-line.bad');
    return {
      url: location.href,
      notFound: /Page not found/i.test(document.body.innerText),
      exceptions: [...document.querySelectorAll('[data-testid="stException"]')].map(e => e.innerText.slice(0, 200)),
      errors: [...document.querySelectorAll('[data-testid="stAlertContentError"]')].map(e => e.innerText.slice(0, 200)).concat(bad ? [bad.innerText.slice(0, 200)] : []),
      newlook: !!nl,
      textLen: m ? m.innerText.trim().length : 0,
      frames: document.querySelectorAll('iframe').length,
      ids: [...document.querySelectorAll('[id]')].map(e => e.id),
      scroll: Math.max(window.scrollY, sc ? sc.scrollTop : 0),
      h1: (document.querySelector('h1') || {}).innerText || '',
    };
  }).catch(e => ({ url: p.url(), err: String(e) }));
  main.frameIds = [];
  for (const f of p.frames()) if (f !== p.mainFrame()) {
    main.frameIds.push(...await f.evaluate(() => [...document.querySelectorAll('[id]')].map(e => e.id)).catch(() => []));
  }
  return main;
}
const opens = s => !s.err && !s.notFound && !s.exceptions?.length && !s.errors?.length && (s.textLen > 150 || s.frames > 0);
const whyNot = s => s.err ? 'page error ' + s.err : s.notFound ? '"Page not found"' : s.exceptions?.length ? 'exception: ' + s.exceptions[0]
  : s.errors?.length ? 'error box: ' + s.errors[0] : 'empty page';

// Every link in every frame. A frame whose links cannot be read goes in `unread`, with the error and whether the
// frame went away meanwhile; readAll reads the page again once when any could not be.
async function collect(p, unread = []) {
  const out = [];
  const frames = p.frames();
  for (let fi = 0; fi < frames.length; fi++) {
    const f = frames[fi];
    const items = await f.evaluate(() => {
      const r = [];
      for (const a of document.querySelectorAll('a[href]')) {
        const box = a.getBoundingClientRect();
        r.push({ kind: 'a', href: a.getAttribute('href'), abs: a.href, target: a.getAttribute('target') || '',
          text: (a.innerText || a.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 60),
          testid: a.getAttribute('data-testid') || '', visible: box.width > 0 && box.height > 0,
          menu: !!a.closest('[data-testid="stPopoverBody"], #nl #menu') });
      }
      const rows = [...document.querySelectorAll('tr[data-stock]')];
      if (rows.length) r.push({ kind: 'row', href: '(row click) ' + rows[0].getAttribute('data-stock'), abs: '',
        text: `table row ${rows[0].getAttribute('data-stock')} (${rows.length} rows)`, sym: rows[0].getAttribute('data-stock'),
        testid: '', visible: true, symbols: rows.map(x => x.getAttribute('data-stock')) });
      return r;
    }).catch(e => { unread.push({ frame: fi === 0 ? 'main' : f.url(), gone: f.isDetached(), why: String(e).split('\n')[0].slice(0, 160) });
      return []; });
    const furl = f.url();
    for (const it of items) out.push({ ...it, frame: fi === 0 ? 'main' : (furl.startsWith('about:srcdoc') ? 'srcdoc' : 'iframe'), fi });
  }
  return out;
}

async function readAll(p) {
  let unread = [], links = await collect(p, unread);
  if (unread.length) { await settle(p); unread = []; links = await collect(p, unread); }
  return { links, unread };
}

// Click one recorded link on the open page, by href + text, in whichever frame holds it now.
async function clickLink(p, l) {
  for (const f of p.frames()) {
    const isMain = f === p.mainFrame();
    if ((l.frame === 'main') !== isMain) continue;
    const h = l.kind === 'row'
      ? await f.$(`tr[data-stock="${l.sym}"]`)
      : await f.evaluateHandle(({ href, text }) => [...document.querySelectorAll('a[href]')].find(a => a.getAttribute('href') === href
          && (a.innerText || a.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 60) === text) || null, l).then(x => x.asElement());
    if (!h) continue;
    await h.scrollIntoViewIfNeeded({ timeout: 3000 }).catch(() => {});
    l.scrollAtClick = await p.evaluate(() => { const sc = document.querySelector('[data-testid="stMain"]');
      return Math.max(window.scrollY, sc ? sc.scrollTop : 0); }).catch(() => 0);
    try { await h.click({ timeout: 5000 }); }
    catch {   // a menu link while the menu is shut: Streamlit's own handler
      // A slow click on CI can time out after it has started the navigation (run 45266330819): the page is
      // then going away, which means the link worked, so the check that follows judges it.
      await h.evaluate(e => e.click()).catch(err => { if (!/context was destroyed|navigat/i.test(String(err))) throw err; });
    }
    return true;
  }
  return false;
}

async function checkClick(p, src, l) {
  const r = { source: src.name, system: src.system, text: l.text, href: l.href, frame: l.frame, kind: l.kind, checks: {} };
  if (!sameDoc(p.url(), src.url)) await load(p, src.url);
  const before = await state(p);
  const framesBefore = p.frames().map(f => f.url());
  const t0 = Date.now();
  if (!(await clickLink(p, l))) {
    await load(p, src.url);
    if (!(await clickLink(p, l))) { r.checks.a = { ok: false, why: 'link not found on the page to click (after a reload)' }; return r; }
  }
  await p.waitForURL(u => !sameDoc(u.toString(), src.url) || (l.href.includes('#') && u.toString().includes('#')), { timeout: 15000 }).catch(() => {});   // CI runs 3-4x slower than a laptop (24 Nov, run 45251578501: Dashboard 74 s); a click that works returns at once
  await p.waitForTimeout(500);
  await settle(p);
  await noteNew(p);
  const after = await state(p);
  r.landed = rel(after.url); r.ms = Date.now() - t0;
  const framed = p.frames().filter(f => f !== p.mainFrame()).map(f => f.url()).filter(u => u.startsWith('http') && !framesBefore.includes(u));
  if (sameDoc(after.url, src.url) && !l.href.startsWith('#') && framed.length) {
    r.checks.a = { ok: false, why: `opened inside its frame (${rel(framed[0])}); the page stayed` };
  } else if (sameDoc(after.url, src.url) && !l.href.startsWith('#') && !(l.kind === 'a' && sameDoc(new URL(l.href, src.url).toString(), src.url))) {
    const under = await p.evaluate(h => { const a = [...document.querySelectorAll('a[href]')].find(x => x.getAttribute('href') === h);
      if (!a) return 'link gone'; const q = a.getBoundingClientRect(); const el = document.elementFromPoint(q.x + q.width / 2, q.y + q.height / 2);
      return `${a.offsetParent ? 'visible' : 'hidden'}, under the pointer: ${el === a || a.contains(el) ? 'the link' : (el && (el.className || el.tagName))}`; }, l.href).catch(() => '?');
    r.checks.a = { ok: false, why: `nothing happened: the page stayed where it was (${under})` };
  } else r.checks.a = opens(after) ? { ok: true } : { ok: false, why: whyNot(after) };
  const cross = crossSystem(l.text);
  const want = cross !== undefined ? cross : (src.system === '750' ? null : src.system);
  const got = sysOf(after.url);
  if (cross !== undefined) r.crossSystem = true;
  if (!before.newlook && !after.newlook) r.checks.b = { ok: got === want, why: got === want ? '' : (want ? `?sys=${want} lost (landed ${r.landed})` : `?sys=${got} added on the 750`) };
  const hash = (l.href.split('#')[1] || '');
  if (hash) {
    const there = after.ids.includes(hash) || after.frameIds.includes(hash);
    r.hashKept = after.url.includes('#' + hash);
    const reached = r.hashKept || after.scroll > 0;
    r.checks.c = { ok: there && reached, why: !there ? `#${hash} not on ${r.landed}${r.hashKept ? '' : ' (and the # was dropped from the address)'}`
      : reached ? '' : `#${hash} is on ${r.landed || '/'}, but the # was dropped on the way, so the page opens at the top` };
  }
  if (!sameDoc(after.url, src.url)) {
    await p.goBack({ timeout: 15000 }).catch(() => {});
    await p.waitForTimeout(500);
    await settle(p);
    await noteNew(p);
    const back = await state(p);
    r.back = rel(back.url);
    const ok = sameDoc(back.url, src.url);
    r.checks.d = { ok, why: ok ? '' : `Back went to ${r.back}, not ${rel(src.url)}` };
    const at = l.scrollAtClick || 0;
    r.scrollKept = at < 40 ? null : Math.abs(back.scroll - at) < 40;   // informational only
    r.scrollBefore = at; r.scrollAfterBack = back.scroll;
  }
  return r;
}

function externalStatus(url) {
  for (const extra of [['-I'], []]) {
    try {
      const code = execFileSync('curl', ['-s', '-o', '/dev/null', '-w', '%{http_code}', '-L', '--max-time', '20', ...extra, url], { encoding: 'utf8' }).trim();
      if (code && code !== '000' && code !== '405') return code;
    } catch { /* blocked or no network */ }
  }
  return 'blocked';
}

const t0 = Date.now();
const browser = await chromium.launch();
const allLinks = [], results = [], external = new Map(), sourceLog = [];
const stockClicked = new Set();   // `${system}|${pattern}`: a stock link is clicked once per system

async function newPage() { const c = await browser.newContext({ viewport: { width: 1400, height: 900 } }); return c.newPage(); }

// A system that has ended (Combined from 1 Jan 2027, S198 (e) D4; the date is src/engine/systems.retired's, tested in
// Python) opens the 750 with one line of its own (systems.retired_line) and drops ?sys= by design. Each system but the
// 750 is opened first: one whose page says it has ended is checked for that (the line, no ?sys=, the page opens) and
// not crawled. A page that drops ?sys= without the line is still crawled, and fails. Rehearsal 1 (15 Dec 2026, its
// clock past midnight on 31 Dec) found the nightly crawl going red on every Combined link from the 1 Jan run.
const ENDED = /(\S[^\n]*?) ended with ([A-Z][a-z]+ \d{4}); its record stays on Portfolio\. The pages show the Nifty 750\./;
{
  const gone = [];
  await Promise.all(SYSTEMS.filter(s => s !== '750').map(async s => {
    const p = await newPage(); const url = withSys('', s);
    await load(p, url);
    const st = await state(p);
    const m = ((await p.evaluate(() => document.body.innerText).catch(() => '')) || '').match(ENDED);
    if (m && SYS_NAMES.some(([n, k]) => n === m[1] && k === s)) {
      const kept = sysOf(st.url || p.url());
      const ok = opens(st) && !kept;
      results.push({ source: 'Dashboard', system: s, text: `(${m[1]} ended with ${m[2]})`, href: rel(url),
        checks: { a: ok ? { ok: true } : { ok: false, why: kept ? `the page says ${m[1]} has ended but kept ?sys=${kept}` : whyNot(st) } } });
      console.log(`${m[1]} ended with ${m[2]}: ?sys=${s} opens the Nifty 750 with its line; not crawled`);
      gone.push(s);
    }
    await p.context().close();
  }));
  for (const s of gone) SYSTEMS.splice(SYSTEMS.indexOf(s), 1);
}

// The three stocks: RELIANCE, then one only the 1000 ranks and one only Nano ranks,
// read from each system's Screener table (every row is sent).
async function pickStocks() {
  const given = opt('stocks', '');
  if (given) return given.split(',');
  const syms = {};
  await Promise.all(SYSTEMS.map(async s => {
    const p = await newPage(); await load(p, withSys('screener', s));
    syms[s] = new Set((await collect(p)).filter(l => l.kind === 'row').flatMap(l => l.symbols));
    await p.context().close();
  }));
  const only = (s, others) => [...(syms[s] || [])].find(x => others.every(o => !(syms[o] || new Set()).has(x)));
  return ['RELIANCE', only('1000', ['750', 'nano']), only('nano', ['750', '1000'])].filter(Boolean);
}
const stocks = await pickStocks();
const pages = PAGES.filter(([n, p]) => !pageFilter || pageFilter.split(',').includes(p.split('?')[0] || 'dashboard'));
if (!pageFilter || pageFilter.includes('stock')) for (const s of stocks) pages.push([`Stock ${s}`, `screener?stock=${s}`]);

const jobs = [];
for (const s of SYSTEMS) for (const [name, path] of pages) jobs.push({ name, path, system: s });

async function worker() {
  const p = await newPage();
  for (let job; (job = jobs.shift());) {
    const ts = Date.now();
    const src = { name: job.name, system: job.system, url: withSys(job.path, job.system) };
    try {
      await load(p, src.url);
      src.url = p.url();    // what the page settled on (the app may write ?sys= or a filter)
      const st0 = await state(p);
      if (st0.newlook && job.system !== SYSTEMS[0]) continue;   // the same page whichever system (above)
      const { links, unread } = await readAll(p);
      const srcRes = { source: src.name, system: src.system, text: '(the page itself)', href: rel(src.url), checks: { a: opens(st0) ? { ok: true } : { ok: false, why: whyNot(st0) } } };
      results.push(srcRes);
      // e) A frame read twice without its links: still on the page, its links were never checked; gone, the page
      // redrew under the crawl and what replaced it was not read either.
      for (const u of unread) results.push({ source: src.name, system: src.system, text: '(links in a frame)', href: rel(u.frame), frame: u.frame,
        checks: { e: { ok: false, why: `links not read${u.gone ? ' (the frame went away while it was read)' : ''}: ${u.why}` } } });
      const seen = new Map();
      for (const l of links) {
        const pat = l.kind === 'row' ? `row:${l.frame}` : pattern(l.href);
        allLinks.push({ source: src.name, system: src.system, frame: l.frame, kind: l.kind, text: l.text, href: l.href, target: l.target, testid: l.testid, pattern: pat });
        if (/^(blob|data):/.test(l.href)) continue;   // a file the new look makes in the browser (S388): no page to open
        if (pat.startsWith('ext:')) { external.set(l.abs || l.href, { text: l.text, source: src.name }); continue; }
        // b) on the link itself: a hand-built href must carry the source's ?sys= (page links rely on the session).
        if (!seen.has(pat)) seen.set(pat, l);
      }
      let clicks = 0; const notClicked = [];
      for (const [pat, l] of seen) {
        if (l.href.startsWith('#') && l.kind === 'a') {           // c) a section link on this page
          const id = l.href.slice(1);
          const ok = st0.ids.includes(id) || st0.frameIds.includes(id);
          results.push({ source: src.name, system: src.system, text: l.text, href: l.href, frame: l.frame, kind: 'a',
            checks: { c: { ok, why: ok ? '' : `#${id} is not on this page` } } });
          continue;
        }
        const nav = NAV_IDS.has(l.testid) || (st0.newlook && l.menu);
        if (nav && !(src.name === 'Dashboard' && src.system === SYSTEMS[0])) continue;   // the header: once in all
        if (l.kind === 'a') {
          const hs = sysOf(new URL(l.href || '', src.url).toString());
          const cross = crossSystem(l.text);
          const want = cross !== undefined ? cross : (src.system === '750' ? null : src.system);
          if (!nav && !st0.newlook && !NEW_PAGES.has(pathWord(new URL(l.href || '', src.url).toString())) && hs !== want) results.push({ source: src.name, system: src.system, text: l.text, href: l.href, frame: l.frame, kind: 'href',
            checks: { b: { ok: false, why: want ? `href has no ?sys=${want}` : `href adds ?sys=${hs}` } } });
        }
        if (l.kind === 'a' && /[?&]stock=\{stock\}/.test(pat)) {   // a stock page: once per system
          if (stockClicked.has(`${src.system}|${pat}`)) continue;
          stockClicked.add(`${src.system}|${pat}`);
        }
        if (clicks++ >= CAP) { notClicked.push(pat); continue; }
        results.push(await checkClick(p, src, l).catch(e => ({ source: src.name, system: src.system, text: l.text, href: l.href, checks: { a: { ok: false, why: 'crawler: ' + String(e).slice(0, 160) } } })));
      }
      // e) Links over the cap: named, and a failure, so a page that outgrew --cap is not reported as checked.
      if (notClicked.length) results.push({ source: src.name, system: src.system, text: `(${notClicked.length} links over --cap ${CAP})`, href: rel(src.url),
        checks: { e: { ok: false, why: `not clicked, over --cap ${CAP}: ${notClicked.join(', ').slice(0, 300)}` } } });
      sourceLog.push({ ...src, links: links.length, patterns: seen.size, clicks: Math.min(clicks, CAP), notClicked: notClicked.length,
        unread: unread.length, s: Math.round((Date.now() - ts) / 1000) });
      console.error(`${src.name} [${src.system}] ${links.length} links, ${seen.size} patterns, ${Math.round((Date.now() - ts) / 1000)} s`
        + (notClicked.length ? `, ${notClicked.length} over --cap ${CAP}` : '') + (unread.length ? `, ${unread.length} frames not read` : ''));
    } catch (e) {
      results.push({ source: src.name, system: src.system, text: '(the page itself)', href: rel(src.url), checks: { a: { ok: false, why: 'crawler: ' + String(e).slice(0, 160) } } });
    }
  }
  await p.context().close();
}
await Promise.all(Array.from({ length: JOBS }, worker));
await browser.close();

const ext = [...external].map(([url, v]) => ({ url, ...v, status: flag('no-external') ? 'not checked' : externalStatus(url) }));
const fails = results.flatMap(r => Object.entries(r.checks).filter(([, c]) => !c.ok).map(([k, c]) => ({ check: k, ...r, why: c.why })));
const counts = {};
for (const r of results) for (const [k, c] of Object.entries(r.checks)) { counts[k] ??= { ok: 0, fail: 0 }; counts[k][c.ok ? 'ok' : 'fail']++; }
const seconds = Math.round((Date.now() - t0) / 1000);
writeFileSync(resolve(OUT, 'links.json'), JSON.stringify({ base: BASE, stocks, links: allLinks, external: ext }, null, 1));
writeFileSync(resolve(OUT, 'results.json'), JSON.stringify({ base: BASE, stocks, seconds, counts, sources: sourceLog, fails, results }, null, 1));
console.log(JSON.stringify({ seconds, stocks, counts, links: allLinks.length, external: ext.length, failures: fails.length }));
for (const f of fails) console.log(`FAIL ${f.check} ${f.source} [${f.system}] "${f.text}" ${f.href} -> ${f.why}`);
process.exit(fails.length ? 1 : 0);
