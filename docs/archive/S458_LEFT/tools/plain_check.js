/* What a reader does on a page made by scripts/plain_pages.py, on a phone: the tabs, a chart's answer to a touch, its choices, the links, the lists, Back, and figures that do not come.
     NODE_PATH=$(npm root -g) node plain_check.js http://127.0.0.1:8793 http://127.0.0.1:8794
   The first address: a folder with market, guide and dashboard. The second: market alone, with the figures of two days in it. Nothing is asked of the live site: the addresses are caught. */
const {chromium} = require('playwright'), [three, two] = process.argv.slice(2), LIVE = 'https://paresh.streamlit.app/';
let bad = 0; const ok = (what, is, more = '') => {if (!is) bad++; console.log(is ? 'ok  ' : 'NOT ', what, more)};
(async () => {
  const browser = await chromium.launch();
  const open = async (address, {block = [], at} = {}) => {
    const c = await browser.newContext({viewport: {width: 390, height: 844}, isMobile: true, hasTouch: true, reducedMotion: 'reduce'}), p = await c.newPage(); p.live = []; p.faults = [];
    p.on('pageerror', e => p.faults.push(String(e)));
    await c.route(LIVE + '**', r => {p.live.push(r.request().url()); r.fulfill({contentType: 'text/html', body: 'the live site'})}); for (const b of block) await c.route(b, r => r.fulfill({status: 404, body: ''}));
    if (at) await p.clock.install({time: new Date(at)}); await p.goto(address); return p;
  };
  const whole = (p, n = 1) => p.waitForFunction(n => performance.getEntriesByName('newlook-whole').length >= n, n, {timeout: 30000});
  const p = await open(three + '/market'); await whole(p); await p.waitForTimeout(600);
  for (const part of ['shares', 'years', 'money']) {await p.tap(`#stops a[href="#${part}"]`); await p.waitForTimeout(900);
    const r = await p.evaluate(id => ({top: Math.round(document.getElementById(id).getBoundingClientRect().top), on: document.querySelector('#stops [aria-current=true]').getAttribute('href'), hash: location.hash}), part);
    ok(`the tab ${part}`, Math.abs(r.top) < 80 && r.on === '#' + part && r.hash === '#' + part, JSON.stringify(r))}
  const chart = p.locator('#c-breadth'), read = () => chart.evaluate(f => f.textContent.replace(/\s+/g, ' ')); await chart.scrollIntoViewIfNeeded(); await p.waitForTimeout(500);
  const before = await read(), box = await chart.locator('.scrub').boundingBox(); await p.touchscreen.tap(box.x + box.width * .3, box.y + box.height / 2); await p.waitForTimeout(300); const after = await read();
  ok('a chart answers a touch', before !== after, '"' + after.slice(0, 90) + '"');
  const near = await chart.evaluate(f => {const s = f.querySelector('.scrub'); return [s.value, s.max]}); ok('and the touch picked a day at its place', Math.abs(near[0] / near[1] - .3) < .12, near.join(' of '));
  await p.locator('label:has(input[name=avg][value="50"])').tap(); await p.waitForTimeout(500); ok('a choice stands in the address', new URL(p.url()).searchParams.get('avg') === '50', p.url());
  await p.reload(); await whole(p); ok('and is there after loading again', await p.evaluate(() => document.querySelector('input[name=avg]:checked').value === '50'));
  for (const [css, to] of [['main a[href*="fresh=high"]', 'screener?fresh=high'], ['#menu a[href$="actions"]', 'actions'], ['#menu li:first-child a', '']]) {
    const q = await open(two + '/'); await whole(q); await q.evaluate(c => document.querySelector(c).click(), css); await q.waitForURL(LIVE + '**'); ok(`link to ${to || 'the Dashboard'} leads to the live site`, q.live.at(-1) === LIVE + to, q.live.at(-1)); await q.context().close()}
  await p.evaluate(() => {window.same = 1; document.querySelector('#menu a[href="guide"]').click()}); await p.waitForFunction(() => /^Guide/.test(document.title) && document.querySelector('#nl').className === '', null, {timeout: 20000});
  ok('a page that is here opens without loading again', await p.evaluate(() => window.same === 1 && location.pathname === '/guide')); await p.waitForTimeout(600);
  await p.goBack(); await p.waitForFunction(() => /^Market/.test(document.title) && document.querySelector('#nl').className === ''); ok('Back leads to Market, its choice kept', await p.evaluate(() => location.pathname === '/market' && document.querySelector('input[name=avg]:checked').value === '50'));
  ok('no fault in the scripts', !p.faults.length, p.faults.join(' ')); await p.context().close();

  const d = await open(three + '/'); await whole(d); const lists = await d.$$eval('input[name=list]', e => e.map(i => i.value)); console.log('     the lists of the switch:', lists.join(', '));
  for (const [i, l] of lists.entries()) {await d.evaluate(v => {const e = document.querySelector(`input[name=list][value=${v}]`); if (!e.checked) e.click()}, l); await d.waitForTimeout(700);
    const word = ['total', 'nifty1000', 'small', 'nifty500'][i] , r = await d.evaluate(() => ({q: new URLSearchParams(location.search).get('list'), t: document.title, a: (() => {const a = document.querySelector('#menu a[href*="screener"]'); a.dispatchEvent(new Event('pointerdown', {bubbles: true})); return a.href})()}));
    ok(`the list ${l}`, i === 0 || r.q === word, JSON.stringify(r)); ok('  goes along to the live site', i === 0 || new URL(r.a).searchParams.get('list') === word)}
  await d.goto(three + '/?list=nifty1000'); await d.waitForTimeout(1500); ok('an address with a list opens it', /1000/.test(await d.title()), await d.title());
  ok('no fault in the scripts', !d.faults.length, d.faults.join(' ')); await d.context().close();

  const list = await (await fetch(two + '/list.json')).json(), at = list.market.map(h => '**/' + h.at), line = q => q.evaluate(() => document.querySelector('#ld-line').hidden ? '' : document.querySelector('#ld-line').innerText.replace(/\s+/g, ' ')), day = q => q.evaluate(() => document.querySelector('#asof')?.textContent.trim());
  let q = await open(two + '/'); await whole(q); ok('the newest day', /1\sJan\s2027$/.test(await day(q)) && !await line(q), await day(q)); await q.context().close();
  q = await open(two + '/', {block: at.slice(0, 1)}); await whole(q); ok('the newest file does not come: the last good day', /31\sDec\s2026/.test(await day(q)) && /last good figures, of 31 December/.test(await line(q)), `${await day(q)} | ${await line(q)}`);
  await q.evaluate(() => [...document.querySelectorAll('#ld-line a')].at(-1)?.click()); await q.waitForURL(LIVE + '**'); ok('its "old page" is the live site\u2019s', q.live.at(-1) === LIVE + 'market?look=today', q.live.at(-1)); await q.context().close();
  q = await open(two + '/', {block: at}); await q.waitForFunction(() => document.querySelector('#nl').className === 'ld none'); ok('neither comes: a sentence, no figures', /so none are shown/.test(await line(q)), await line(q)); await q.context().close();
  q = await open(two + '/', {at: '2027-01-07T12:00:00+05:30'}); await q.waitForFunction(() => document.querySelector('#nl').className === '' && document.querySelector('#asof').textContent.trim()); await q.clock.runFor(3000);
ok('no new figures since: the page says how late it is', /days late/.test(await day(q)), await day(q)); await q.context().close();
  await browser.close(); console.log(bad ? `${bad} not as they should be` : 'all as they should be'); process.exit(bad ? 1 : 0);
})();
