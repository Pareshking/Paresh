// node tone.js FILE OUTDIR : the tabs' and slim bar's colour in every part, light and dark, and the text's contrast on it
const {chromium} = require('playwright'), fs = require('fs');
const [file, out] = process.argv.slice(2);
fs.mkdirSync(out, {recursive: true});
const lum = c => { const v = c.match(/[\d.]+/g).slice(0, 3).map(x => { x /= 255; return x <= .03928 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4; }); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
const con = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return ((x + .05) / (y + .05)).toFixed(1); };
(async () => {
  const b = await chromium.launch();
  let bad = 0;
  for (const scheme of ['light', 'dark']) {
    const p = await (await b.newContext({viewport: {width: 390, height: 844}, deviceScaleFactor: 2, isMobile: true, hasTouch: true, colorScheme: scheme})).newPage();
    await p.goto('file://' + file + '?day=today&strip=0'); await p.waitForTimeout(700);
    const H = await p.evaluate(() => document.documentElement.scrollHeight);
    const spots = await p.evaluate(() => [...document.querySelectorAll('.zone,.foot')].map((e, i) => { const r = e.getBoundingClientRect(); return {n: (e.id || e.className).replace(/\s+/g, '_') + i, top: r.top + scrollY, bottom: r.bottom + scrollY, h: r.height}; }).filter(s => s.h > 40));
    for (const s of spots) {
      const y = Math.max(0, Math.min(H - 844, (s.top + s.bottom) / 2 - 500));
      await p.evaluate(y => window.scrollTo({top: y + 60, behavior: 'instant'}), y); await p.waitForTimeout(120);
      await p.evaluate(y => window.scrollTo({top: y, behavior: 'instant'}), y); await p.waitForTimeout(500);
      const m = await p.evaluate(() => { const g = q => getComputedStyle(document.querySelector(q)), under = (x, y) => { let e = document.elementsFromPoint(x, y).find(e => e.matches('.zone,.foot') || e.closest('.zone,.foot') && !e.closest('.stops,.bar')); e = e && e.closest('.zone,.foot'); let c = 'none'; while (e) { c = getComputedStyle(e).backgroundColor; if (!/, 0\)|\/ 0\)/.test(c)) break; e = e.parentElement; } return c; };
        const st = document.querySelector('.stops'), r = st.getBoundingClientRect(), a = [...document.querySelectorAll('.stops a')], on = a.find(x => x.getAttribute('aria-current')), off = a.find(x => !x.getAttribute('aria-current'));
        return {on: st.dataset.on, bg: g('.stops').backgroundColor, page: under(380, r.top + r.height / 2), ink: on && getComputedStyle(on).color, dim: getComputedStyle(off).color, top: document.querySelector('.bar').dataset.on, topbg: g('.bar').backgroundColor}; });
      const c1 = m.ink ? con(m.ink, m.bg) : '-', c2 = con(m.dim, m.bg), step = m.page === 'none' ? '-' : con(m.page, m.bg);
      if (+c1 < 4.5 || +c2 < 4.5) bad++;
      console.log(scheme, s.n.padEnd(22), 'tabs', m.on, m.bg, '| page', m.page, 'step', step, '| text', c1, c2, '| top', m.top, m.topbg);
      await p.screenshot({path: `${out}/${scheme}_${s.n}.png`});
    }
  }
  console.log('text under 4.5:', bad);
  await b.close();
})();
