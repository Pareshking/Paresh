#!/usr/bin/env node
// A new page in the frame (S388), looked at as a reader's browser does, against a running site with NEW_LOOK=on:
//   node scripts/newlook_check.mjs http://127.0.0.1:8501 market [--shapes static/newlook/pages/market]
// Says what is wrong and ends with 1 when anything is. With --shapes it also writes shapes.json, the page's grey places
// for a first visit, measured on the page itself; run that whenever the page's layout changed.
// With --folds only this is tried, on the phone and on a computer: does every fold of the page hold something once it is open?
import { createRequire } from 'node:module';
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { exactHalves } from './newlook_exact.mjs';
// NEWLOOK_BROWSER: chromium (default), webkit (Safari's engine) or firefox; .github/workflows/newlook_browsers.yml runs all three.
const engine = process.env.NEWLOOK_BROWSER || 'chromium', kit = createRequire(import.meta.url)('playwright')[engine];
const [base, page, flag, folder] = process.argv.slice(2);
if (!base || !page || (flag && !['--shapes', '--folds'].includes(flag))) { console.error('usage: newlook_check.mjs <site> <page?query> [--shapes <folder> | --folds]'); process.exit(2); }
const url = base.replace(/\/$/, '') + '/' + (page === 'dashboard' ? '' : page), name = page.split('?')[0];
const b = await kit.launch(), bad = [], fault = t => { bad.push(t); console.log('FAULT ' + t); };
async function open(width, scheme = 'light', first = null) {
  const c = await b.newContext({ viewport: { width, height: width < 600 ? 844 : 900 }, colorScheme: scheme, ...(engine === 'firefox' ? {} : { isMobile: width < 600 }), hasTouch: width < 600 }), p = await c.newPage();
  p.on('pageerror', e => fault(`${width} ${scheme}: ${e.message.slice(0, 200)}`));
  // Streamlit itself asks for /_stcore under a page's own address first and is told 404: not the page's fault.
  p.on('console', m => { if (m.type() === 'error' && !(m.location()?.url || '').includes('/_stcore/')) fault(`${width} ${scheme}: the console says ${m.text().slice(0, 200)}`); });
  if (first) await p.addInitScript(...first);
  p.on('websocket', w => w.on('framereceived', () => { p.heard = (p.heard || 0) + 1; }));
  await p.goto(url);
  await p.waitForFunction(() => performance.getEntriesByName('newlook-whole').length > 0 || !!document.querySelector('#ld-line.bad'), undefined, { timeout: 120000 });
  await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(600);
  const said = await p.evaluate(() => document.querySelector('#ld-line.bad')?.innerText || ''); if (said) fault(`${width} ${scheme}: the page says "${said.replace(/\s+/g, ' ')}"`);
  return p;
}
// Every fold opened, and those inside them: one that holds nothing but its own headline (S396: "What if the months counted otherwise?" of the
// Screener opened empty, because what it shows was never asked for). What a fold asks for when it is opened has four seconds to come. A heading that
// only repeats the fold's line on a wide screen is no content.
async function folds(p) {
  await p.waitForFunction(() => document.querySelector('#ld-line').hidden, undefined, { timeout: 120000 }).catch(() => fault('two minutes on, the rest of the page has not come'));
  return p.evaluate(async () => {
    const holds = d => [...d.children].some(c => {
      if (c.tagName === 'SUMMARY') return false;
      const q = c.cloneNode(true); q.querySelectorAll('.deskhead').forEach(e => e.remove());
      return !!q.textContent.trim() || [...c.querySelectorAll('svg,img,canvas,input,select')].some(e => e.getBoundingClientRect().height > 1); });
    const line = d => d.querySelector('summary')?.innerText.replace(/\s+/g, ' ').trim().slice(0, 70) || d.id, tried = new Set(), empty = [];
    for (let turn = 0; turn < 6; turn++) {
      const now = [...document.querySelectorAll('#nl details')].filter(d => !tried.has(d)); if (!now.length) break;
      now.forEach(d => { tried.add(d); d.open = true; });
      for (let i = 0; i < 40 && now.some(d => d.isConnected && !holds(d)); i++) await new Promise(r => setTimeout(r, 100));
      empty.push(...now.filter(d => d.isConnected && d.getClientRects().length && !holds(d)).map(d => `the fold "${line(d)}"${d.id ? ` (#${d.id})` : ''} opens empty`));
    }
    return { tried: tried.size, said: [...new Set(empty)] };
  });
}
// Every fold opened: a part that says it is not drawn or shows a word no reader should see, and a wrapper of words
// (span[data-t], which must look like what holds it) that a page's rule for `span` has caught.
async function parts(p) {
  await p.evaluate(() => document.querySelectorAll('#nl details').forEach(d => { d.open = true; }));
  await p.waitForTimeout(1500);
  return p.evaluate(() => {
    // Spans a page styles on purpose (Market: the evening's lines stand one under another; the words beside a big figure); a chip's word, which
    // the theme draws as the button itself.
    const meant = ['dayline', 'deepOn'];
    const said = [...document.querySelector('#nl').innerText.matchAll(/.{0,60}(?:part is missing|picture is not drawn|\bundefined\b|\bNaN\b|\[object|\bInfinity\b|\$\{).{0,40}/g)].map(m => `a part says "${m[0]}"`);
    for (const e of document.querySelectorAll('#nl :not(summary) > span[data-t]:not([class])')) {
      if (!e.innerText.trim() || meant.includes(e.dataset.t) || e.closest('.chips label')) continue;
      const a = getComputedStyle(e), z = getComputedStyle(e.parentElement);
      const d = ['fontSize', 'color', 'fontWeight', 'whiteSpace', 'textTransform', 'letterSpacing'].filter(k => a[k] !== z[k]);
      if (!/inline$/.test(a.display) && !/flex|grid/.test(z.display)) d.push('display');
      if (a.paddingLeft !== '0px' || a.borderLeftWidth !== '0px') d.push('box');
      if (d.length) said.push(`the words "${e.innerText.slice(0, 40)}" (${e.dataset.t}) are styled by a rule meant for another span: ${d.join(', ')}`);
    }
    return [...new Set(said)];
  });
}
// The phone's tabs wear the colour of what lies under them (S356): also over a picture with a ground of its own (`lies`, theme.js), coming from above
// and from below.
const grounds = p => p.evaluate(async () => {
  const bar = document.querySelector('.stops'), said = new Set(); if (!bar) return [];
  for (const [n, e] of [...document.querySelectorAll('#nl .lies')].entries()) for (const from of [-900, 900]) {
    const r = e.getBoundingClientRect(), y = r.top + scrollY + r.height / 2 - innerHeight * .965; if (r.height < 20) continue;
    for (const top of [y + from, y]) { scrollTo({ top, behavior: 'instant' }); await new Promise(f => requestAnimationFrame(() => setTimeout(f, 120))); }
    if (Math.abs(scrollY - y) < 2 && bar.dataset.on !== e.dataset.tone) said.add(`the tabs wear "${bar.dataset.on}" over the ${e.dataset.tone} ground of #${e.closest('figure')?.id} (strip ${n}, from ${from < 0 ? 'above' : 'below'})`);
  }
  scrollTo({ top: 0, behavior: 'instant' }); return [...said];
});
// The host lays its own marks over the bottom right of every page, 137 x 46 px for a visitor, 139 x 41 for the owner. On 2 January 2027 the button that
// runs a test of one's own stood under them, and no check here had looked (S431): at the page's end and in every sheet nothing to press may stand there,
// and no words either, for neither can be scrolled away.
const corner = p => p.evaluate(async () => {
  const said = [], look = (where, root) => {
    for (const e of root.querySelectorAll('a[href],button,input,select,summary,label')) {
      if (e.disabled || !e.checkVisibility() || getComputedStyle(e).visibility === 'hidden') continue;
      for (const r of e.getClientRects()) {
        const x = Math.max(r.left, innerWidth - 140), y = Math.max(r.top, innerHeight - 46), w = Math.min(r.right, innerWidth) - x, h = Math.min(r.bottom, innerHeight) - y;
        if (w <= 3 || h <= 3) continue;
        const t = document.elementFromPoint(x + w / 2, y + h / 2); if (!t || !(e.contains(t) || t.contains(e))) continue;
        said.push(`"${(e.innerText || e.ariaLabel || e.id).replace(/\s+/g, ' ').trim().slice(0, 40)}" ${where} stands under the host's marks at the bottom right (${Math.round(w)} x ${Math.round(h)} px)`); break;
      }
    }
  };
  const words = (where, root) => {
    for (const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT); w.nextNode();) {
      const t = w.currentNode, e = t.parentElement; if (!t.data.trim() || !e.checkVisibility() || getComputedStyle(e).visibility === 'hidden') continue;
      const r = document.createRange(); r.selectNodeContents(t);
      for (const q of r.getClientRects()) {
        const x = Math.max(q.left, innerWidth - 140), y = Math.max(q.top, innerHeight - 46), w1 = Math.min(q.right, innerWidth) - x, h = Math.min(q.bottom, innerHeight) - y;
        if (w1 <= 3 || h <= 3) continue;
        const seen = document.elementFromPoint(x + w1 / 2, y + h / 2); if (!seen || !(e.contains(seen) || seen.contains(e))) continue;
        said.push(`the words "${t.data.replace(/\s+/g, ' ').trim().slice(0, 40)}" ${where} stand under the host's marks at the bottom right`); break;
      }
    }
  };
  const was = scrollY;      // a page that grows while it is read (the Screener's rows) has its end only when it grows no more
  for (let i = 0, h = 0; i < 20 && h !== document.documentElement.scrollHeight; i++) { h = document.documentElement.scrollHeight; scrollTo({ top: h, behavior: 'instant' }); await new Promise(f => setTimeout(f, 500)); }
  look('at the end of the page', document); words('at the end of the page', document.querySelector('#nl'));
  for (const d of document.querySelectorAll('#nl dialog')) { if (d.open) continue; d.showModal(); await new Promise(f => setTimeout(f, 400)); look(`in the sheet #${d.id}`, d); d.querySelectorAll('footer,.ofoot,.shfoot').forEach(f => words(`in the sheet #${d.id}`, f)); d.close(); await new Promise(f => setTimeout(f, 300)); }
  scrollTo({ top: was, behavior: 'instant' }); return said;
});
const done = async () => { await b.close(); console.log(bad.length ? `${bad.length} faults` : 'no fault'); process.exit(bad.length ? 1 : 0); };
for (const width of [390, 1280]) {
  const p = await open(width), r = await folds(p); r.said.forEach(t => fault(`${width}: ${t}`));
  console.log(`${width}: ${r.tried} folds opened`); await p.context().close();
}
if (flag === '--folds') await done();
for (const width of [320, 390, 768, 1280]) for (const scheme of ['light', 'dark']) {
  const p = await open(width, scheme), r = await p.evaluate(() => {
    const t = document.querySelector('.stops')?.getBoundingClientRect();
    return { wide: document.documentElement.scrollWidth - document.documentElement.clientWidth, tabs: t ? document.documentElement.clientWidth - t.right : null, twice: [...document.querySelectorAll('#nl [id]')].map(e => e.id).filter((x, i, a) => a.indexOf(x) !== i) };
  });
  if (r.wide > 0) fault(`${width} ${scheme}: scrolls sideways by ${r.wide} px`);
  if (width < 768 && r.tabs !== null && r.tabs < 140) fault(`${width}: only ${Math.round(r.tabs)} px beside the tabs, the cloud's banner needs 140`);
  // The widths of most Android phones and the larger iPhones too: on 2 January 2027 Indices slid by 13 px at 360 and by none at 390.
  if (scheme === 'light' && width === 390) for (const w of [345, 360, 375, 412, 430]) {
    await p.setViewportSize({ width: w, height: 844 }); await p.waitForTimeout(400);
    // A page with many pictures draws them one after another: what still sticks out after three seconds is a fault, and the part is named.
    const over = () => p.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
    for (let i = 0; i < 9 && await over() > 0; i++) await p.waitForTimeout(300);
    if (await over() > 0) fault(`${w}: scrolls sideways by ${await over()} px; ${await p.evaluate(() => [...document.querySelectorAll('#nl *')].map(e => [e, e.getBoundingClientRect()]).filter(([e, r]) => r.width && r.right > document.documentElement.clientWidth + 1 && !e.closest('.scroll')).slice(0, 6).map(([e, r]) => `${e.tagName.toLowerCase()}${e.id ? '#' + e.id : ''}.${String(e.className?.baseVal ?? e.className).split(' ')[0]} to ${Math.round(r.right)}`).join(', '))}`);
    await p.setViewportSize({ width, height: 844 }); await p.waitForTimeout(200);
  }
  if (r.twice.length) fault(`${width} ${scheme}: ids used twice: ${r.twice.slice(0, 5)}`);
  if (scheme === 'light' && width === 390) for (const t of await grounds(p)) fault(`${width}: ${t}`);
  if (scheme === 'light' && (width === 390 || width === 1280)) for (const t of [...await parts(p), ...await corner(p)]) fault(`${width}: ${t}`);
  await p.context().close();
}
{ // one reader: every tab lands on its part, a second run with the same figures changes nothing, away and back is the same place
  // Firefox brings a reader back by itself as well, and softly (html{scroll-behavior:smooth}): on a slow machine its way and the page's own jump
  // add up, 4 to 759 px too far, once in ten runs (1 Jan 2027: dashboard, data, market, indices, sectors). Here every browser does so, each time,
  // as long as the page leaves it to the browser. The wish to be left alone belongs to an address, and Safari forgets it with every tap on a tab: so the
  // address he rests on here begins without it in every browser.
  const softly = () => addEventListener('popstate', () => { if (history.scrollRestoration === 'manual') return; let n = 0; const t = setInterval(() => { scrollBy({ top: 12, behavior: 'instant' }); if (++n > 40) clearInterval(t); }, 40); }, { capture: true, once: true });
  const p = await open(390), other = await p.evaluate(n => [...document.querySelectorAll('#menu a')].map(a => a.getAttribute('href')).find(h => { const w = h === './' ? 'dashboard' : h; return w !== n && window.__newlook.S.set.pages[w]; }), name);
  // A first visit may show a first part; what follows is about the whole page. The rest, and newer figures, come under a reader who stands somewhere.
  await p.waitForFunction(() => document.querySelector('#ld-line').hidden, undefined, { timeout: 120000 }).catch(() => fault('two minutes on, the rest of the page has not come'));
  for (const hash of await p.evaluate(() => [...document.querySelectorAll('.stops a')].map(a => a.hash))) {
    await p.evaluate(h => { document.documentElement.style.scrollBehavior = 'auto'; document.querySelector(`.stops a[href="${h}"]`).click(); }, hash); await p.waitForTimeout(500);
    const off = await p.evaluate(h => { const e = document.querySelector(h); return e ? Math.round(e.getBoundingClientRect().top - parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop)) : null; }, hash);
    const end = await p.evaluate(() => scrollY + innerHeight >= document.documentElement.scrollHeight - 2 || scrollY < 2);
    if (off === null || (Math.abs(off) > 2 && !end)) fault(`the tab ${hash} lands ${off} px off its part`);
  }
  await p.evaluate(() => { history.scrollRestoration = 'auto'; scrollTo({ top: 1500, behavior: 'instant' }); }); await p.waitForTimeout(500);
  await p.evaluate(() => { window.__n = []; window.__d = performance.getEntriesByName('newlook-drawn').length; new MutationObserver(m => { for (const x of m) if (window.__n.length < 4) { const e = x.target.nodeType === 1 ? x.target : x.target.parentElement; window.__n.push(`${e?.closest('[id]')?.id || ''} ${e?.className?.baseVal ?? e?.className ?? ''}: ${(e?.textContent || '').trim().slice(0, 50)}`); } }).observe(document.querySelector('#nl'), { subtree: true, childList: true, characterData: true }); const { S } = window.__newlook, at = location.href;
    history.replaceState(history.state, '', location.pathname + location.search); S.telling = true;      // Streamlit runs nothing for an address with a part
    dispatchEvent(new PopStateEvent('popstate', { state: history.state })); S.telling = false; history.replaceState(history.state, '', at); });
  const heard = p.heard; await p.waitForTimeout(6000);
  if (p.heard === heard) fault('the second run did not take place, so nothing is known of it');
  const said = await p.evaluate(() => window.__n.length && { again: performance.getEntriesByName('newlook-drawn').length - window.__d, at: window.__n });
  if (said) fault(`a second run with the same figures ${said.again ? 'drew the page again: do its figures hold a time or a random order?' : 'changed a part of the page'} (${said.at.join(' | ')})`);
  const stands = () => p.evaluate(() => { const e = document.elementFromPoint(120, 380), r = e.closest('tr,li,p,h2,h3,figure') || e; return [r.textContent.trim().slice(0, 40), Math.round(r.getBoundingClientRect().top)]; });
  const [was, at0] = await stands();
  await p.evaluate(() => { const { S, figures } = window.__newlook, [page, ...asked] = S.key.split('|'); return figures({ data: new TextEncoder().encode(JSON.stringify({ page, asked, v: 'the same under another name' }) + '\n') }); });
  await p.waitForTimeout(1500); const [is, at1] = await stands(); if (is !== was || Math.abs(at1 - at0) > 2) fault(`newer figures moved the reader: "${was}" at ${at0} px, now "${is}" at ${at1} px`);
  if (other) {
    const y = await p.evaluate(() => scrollY), [part, top] = await stands(); await p.evaluate(h => [...document.querySelectorAll('#menu a')].find(a => a.getAttribute('href') === h).click(), other);
    await p.waitForTimeout(3000); await p.evaluate(softly); await p.goBack(); await p.waitForFunction(() => !document.querySelector('#nl').className, undefined, { timeout: 60000 });
    await p.waitForFunction(() => !window.__newlook.S.stay, undefined, { timeout: 15000 }); await p.waitForTimeout(500);      // the page puts him there again while it still grows, three seconds long: read after that (Firefox on a busy machine was 6 and 69 px off before)
    const z = await p.evaluate(() => scrollY), [now, at] = await stands();      // the same words at the same height, or at least the same height of the page
    if (Math.abs(z - y) > 2 && (now !== part || Math.abs(at - top) > 2)) fault(`away and Back: at ${z} px instead of ${y}, "${now}" instead of "${part}"`);
  } else console.log('no other new page yet: away and Back not tried');
  await p.context().close();
}
{ // rounded once (S388, tests/test_s388_rounded_once.py): a figure that was cut so that it ends in a five (−32.152 to −32.15) stands on the border of a page that prints
  // one decimal less, and reads −32.1. The page is drawn twice, every such figure a hair up and a hair down: what is printed must stay the same. Prices are left
  // out: ₹361.50 was not cut. A sample: tonight's figures, every fold open, no hover and no other choice.
  const hair = by => {
    const one = v => {
      if (typeof v === 'number') { const five = String(v).match(/\.(\d{0,2}5)$/); return five ? +(v + by * 10 ** -(five[1].length + 2)).toFixed(five[1].length + 2) : v; }
      if (v && typeof v === 'object') for (const k of Object.keys(v)) v[k] = k === 'r' && Array.isArray(v.f) ? v.r.map(r => r.map((x, i) => v.f[i] === 'close' ? x : one(x))) : one(v[k]);      // r, f: the Screener's rows and what their columns are
      return v;
    }, read = Response.prototype.json;
    Response.prototype.json = function () { return read.call(this).then(one); };
  };
  const exact = exactHalves(readFileSync(new URL('../data/nse_indices_recent.csv', import.meta.url), 'utf8'));      // an index's own close on the border is not cut either
  const [up, down] = await Promise.all([1, -1].map(async by => {
    const p = await open(1280, 'light', [hair, by]); await p.evaluate(() => document.querySelectorAll('#nl details').forEach(d => { d.open = true; })); await p.waitForTimeout(1500);
    const t = await p.evaluate(() => { const w = document.createTreeWalker(document.querySelector('#nl'), NodeFilter.SHOW_TEXT), out = []; while (w.nextNode()) out.push(w.currentNode.data.trim()); return out; });
    await p.context().close(); return t; })), figures = t => t.match(/\u20B9?[\d,]*\.?\d+(?: (?:Cr|lakh|crore))?/g) || [];
  if (up.length !== down.length) fault(`rounded once: ${up.length} texts with the figures a hair up, ${down.length} a hair down`);
  else up.forEach((t, i) => { const z = figures(down[i]); figures(t).forEach((f, j) => {
    if (f !== z[j] && exact.get(f) !== z[j] && !/^\u20B9[\d,.]+$/.test(f) && !(f.split('.')[1]?.length > 3)) fault(`rounded once: ${f} or ${z[j]}? The figure sent ends in a five: send it with to_show() or number(\u2026, 4). "${t.slice(0, 60)}" after "${up.slice(Math.max(0, i - 2), i).join(' / ').slice(-60)}"`); }); });
}
if (name === 'backtest') { // a test of the reader's own runs to its result: on 1 January 2027 none did for an evening, and no other check here presses Apply
  const p = await open(1280); await p.evaluate(() => { location.assign(location.pathname + '?test=1~set_bestmix'); }); await p.waitForTimeout(1500);
  await p.waitForFunction(() => performance.getEntriesByName('newlook-whole').length > 0 && document.querySelector('#o-go')?.offsetWidth, undefined, { timeout: 120000 });
  await p.click('#o-go'); 
  await p.waitForFunction(() => document.querySelector('#o-go').dataset.o !== 'stop', undefined, { timeout: 300000 }).catch(() => {});
  const [end, got] = await p.evaluate(() => [['#o-state', '#o-res'].map(q => document.querySelector(q).innerText.replace(/\s+/g, ' ').slice(0, 150)).join(' / '), /save|my/.test(document.querySelector('#o-go').dataset.o) && !!document.querySelector('#o-save')]);
  console.log(`own test: ${end}`);
  if (!got && !/prices are not loaded|cannot run now/.test(end)) fault(`a test of the reader's own gave no result: "${end}"`);
  await p.context().close();
}
if (folder) {
  const all = [];
  for (const width of [360, 390, 768, 1024, 1280, 1440]) {
    const p = await open(width), s = JSON.parse(await (await p.waitForFunction(k => localStorage.getItem(k), 'newlook_shape_' + name, { timeout: 60000 })).jsonValue());
    delete s.v; all.push(s); await p.context().close();
  }
  writeFileSync(join(folder, 'shapes.json'), JSON.stringify(all)); console.log('shapes.json: ' + all.map(s => `${s.w} px ${s.r.length} places`).join(', '));
}
await done();
