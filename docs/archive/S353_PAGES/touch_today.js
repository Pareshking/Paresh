// node touch_today.js URL : every chart frame on a page of today's site, and whether touching it changes what it prints
const {chromium} = require('playwright');
(async () => {
  const b = await chromium.launch(), p = await (await b.newContext({viewport: {width: 1400, height: 1000}})).newPage();
  await p.goto(process.argv[2], {timeout: 120000}); await p.waitForTimeout(25000);
  // open every expander and walk down the page so that late charts load
  for (const s of await p.$$('details summary')) await s.evaluate(e => { if (!e.parentElement.open) e.click(); });
  const H = await p.evaluate(() => (document.querySelector('[data-testid=stMain]') || document.scrollingElement).scrollHeight);
  for (let y = 0; y < H; y += 700) { await p.evaluate(y => (document.querySelector('[data-testid=stMain]') || window).scrollTo(0, y), y); await p.waitForTimeout(350); }
  let n = 0;
  for (const f of await p.$$('iframe')) {
    const fr = await f.contentFrame(), box = await f.boundingBox(); if (!fr || !box || box.height < 60) continue;
    await f.scrollIntoViewIfNeeded(); await p.waitForTimeout(150); const r = await f.boundingBox();
    const text = () => fr.evaluate(() => document.body.innerText.replace(/\s+/g, ' ').trim());
    const head = await f.evaluate(e => { let x = e, t = ''; for (let i = 0; i < 9 && x && !t; i++) { let s = x.previousElementSibling; while (s && !t) { t = [...s.querySelectorAll('h2,h3,h4,[class*=head]')].pop()?.innerText || ''; s = s.previousElementSibling; } x = x.parentElement; } return t.slice(0, 80); });
    await p.mouse.move(5, 5); await p.waitForTimeout(150); const a = await text(), got = [];
    for (const k of [.35, .6]) { await p.mouse.move(r.x + r.width * k, r.y + r.height * .5); await p.waitForTimeout(150); got.push(await text()); }
    const i = [...got[0]].findIndex((c, j) => c !== a[j]);
    const chips = await fr.evaluate(() => [...document.querySelectorAll('button')].map(x => x.innerText).join(' '));
    console.log(++n, '|', head.replace(/\n/g, ' '), '|', got[0] !== a && got[1] !== got[0] ? 'touch: yes' : 'touch: NO', '| buttons:', chips.slice(0, 60), '| reads:', i < 0 ? '' : got[0].slice(Math.max(0, i - 25), i + 90));
  }
  console.log('charts', n, 'pictures (img)', await p.$$eval('img', e => e.length), 'errors', (await p.locator('body').innerText()).includes('Traceback'));
  await b.close();
})();
