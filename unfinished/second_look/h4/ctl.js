const T = async () => await page.evaluate(() => document.body.innerText);
const errs = [];
page.on('pageerror', e => errs.push(String(e).slice(0, 200)));
await page.evaluate(() => document.querySelectorAll('details').forEach(d => d.open = true));
await page.waitForTimeout(300);
const diff = (x, y) => {
  const A = new Set(x.split('\n'));
  return y.split('\n').filter(l => l.trim() && !A.has(l)).slice(0, 14).join(' | ').slice(0, 700);
};
const radios = await page.$$eval('input[type=radio]', e => e.map((x, i) => [i, x.name, x.value, x.parentElement.innerText, x.parentElement.hidden]));
log(JSON.stringify(radios));
for (const [i, n, v, t, h] of radios) {
  if (h) continue;
  const b = await T();
  await page.evaluate(i => document.querySelectorAll('input[type=radio]')[i].click(), i);
  await page.waitForTimeout(700);
  log('RADIO', n, v, '=>', diff(b, await T()), '| url', page.url().slice(-60));
}
const cb = await page.$$eval('input[type=checkbox]', e => e.map((x, i) => [i, x.name || x.id, x.value, x.parentElement.innerText]));
log(JSON.stringify(cb));
for (const [i, n, v] of cb) {
  const b = await T();
  await page.evaluate(i => document.querySelectorAll('input[type=checkbox]')[i].click(), i);
  await page.waitForTimeout(700);
  log('CHECK', n, v, '=>', diff(b, await T()));
}
for (const s of ['#openres', '#watch', '[popovertarget=moreof]', '#shortlink']) {
  const el = await page.$(s);
  if (!el) { log('none', s); continue; }
  const b = await T();
  try {
    await el.click({ timeout: 3000 });
    await page.waitForTimeout(900);
    log('CLICK', s, '=>', diff(b, await T()), '| url', page.url().slice(-70));
  } catch (e) { log('ERR', s, String(e).slice(0, 160)); }
}
await page.keyboard.press('Escape');
const figs = await page.$$('button.figs');
for (let k = 0; k < figs.length; k++) {
  const b = await T();
  try {
    await figs[k].click({ timeout: 3000 });
    await page.waitForTimeout(250);
    log('FIG', k + 1, diff(b, await T()).slice(0, 260));
    await figs[k].click();
    await page.waitForTimeout(150);
  } catch (e) { log('ERRFIG', k + 1, String(e).slice(0, 120)); }
}
const links = await page.$$eval('#nl a[href], main a[href]', e => [...new Set(e.map(x => x.innerText.trim().slice(0, 40) + ' -> ' + x.getAttribute('href')))]);
log(links.join('\n'));
log('ERRS', JSON.stringify(errs));
