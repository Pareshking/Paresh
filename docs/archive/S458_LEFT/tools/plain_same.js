/* Whether a page shows the same from plain files and through Streamlit: every piece of text, every name for who listens, every link, every line drawn, the height and each point of the picture.
     NODE_PATH=$(npm root -g) node plain_same.js http://127.0.0.1:8793 http://127.0.0.1:8791 market guide / */
const {chromium} = require('playwright'), [A, B, ...pages] = process.argv.slice(2);
const SIZES = {phone: {viewport: {width: 390, height: 844}, isMobile: true, hasTouch: true}, computer: {viewport: {width: 1440, height: 900}}};
/* runs in the page: everything in it, its folds open */
const all = () => {
  const n = document.getElementById('nl'), w = document.createTreeWalker(n, NodeFilter.SHOW_TEXT), text = [];
  while (w.nextNode()) if (!w.currentNode.parentElement.closest('style,script')) {const t = w.currentNode.textContent.replace(/\s+/g, ' ').trim(); if (t) text.push(t)}
  const of = (sel, get) => [...n.querySelectorAll(sel)].map(get);
  return {text, seen: n.innerText.split('\n'), names: of('[aria-label],[title],[alt]', e => e.getAttribute('aria-label') || e.title || e.alt), links: of('a', a => a.getAttribute('href').replace(location.origin, '')),
    drawn: of('svg :is(path,rect,circle,line,polyline,polygon)', e => e.outerHTML), height: [document.documentElement.scrollHeight], title: [document.title]};
};
(async () => {
  const b = await chromium.launch(); let bad = 0;
  for (const page of pages) for (const size in SIZES) {
    const got = [];
    for (const base of [A, B]) {
      const c = await b.newContext({...SIZES[size], reducedMotion: 'reduce'}), p = await c.newPage(); await p.goto(`${base}/${page.replace('/', '')}`);
      await p.waitForFunction(() => performance.getEntriesByName('newlook-whole').length, null, {timeout: 90000}); await p.waitForTimeout(1500);
      const picture = await p.screenshot({fullPage: true}); await p.evaluate(() => document.querySelectorAll('#nl details').forEach(d => d.open = true)); await p.waitForTimeout(1000);
      got.push({...await p.evaluate(all), picture: [picture.toString('base64')]}); await c.close();
    }
    const [x, y] = got, other = Object.keys(x).filter(k => JSON.stringify(x[k]) !== JSON.stringify(y[k])); bad += other.length;
    console.log(page, size, ...Object.keys(x).filter(k => x[k].length > 1).map(k => `${k} ${x[k].length}/${y[k].length}`), '|', other.length ? 'NOT the same: ' + other.join(', ') : 'all the same');
    for (const k of other) if (k !== 'picture') {const i = x[k].findIndex((v, i) => v !== y[k][i]); console.log('   ', k, i, x[k][i], '|', y[k][i])}
  }
  await b.close(); process.exit(bad ? 1 : 0);
})();
