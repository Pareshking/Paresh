const small=/small/.test(page.url());
const L=small?['MBECL','RELINFRA','ELCIDIN','MANIPALHOS','JAGRAN','RATNAVEER','GRANDOAK']:['HDFCBANK','LICI','BAJAJHLDNG','MILKYMIST','BOSCHLTD','HEGAM','VEDL','MEESHO','ETERNAL','PTC','KOTAKBANK','TMPV','BAGMANE','CUPID'];
await (await frame.$('button:text-matches("^All \\\\d")')).click();await page.waitForTimeout(300);
for(const s of L){const r=await frame.$(`tr.r[data-s="${s}"]`);if(!r){log('NO ROW',s);continue} await (await r.$('td.k-close')).click();await page.waitForTimeout(700);
 const t=await frame.evaluate(s=>{const r=document.querySelector(`tr.r[data-s="${s}"]`);const n=r.nextElementSibling;return r.innerText.replace(/\s+/g,' ')+'\n>> '+(n&&!n.matches('.r')?n.innerText.replace(/\n{2,}/g,'\n'):'(no open row)')+'\nURL '+location.search+location.hash},s);log('\n=====',s,t);
 {const r2=await frame.$(`tr.r[data-s="${s}"] td.k-close`);await r2.click();await page.waitForTimeout(200);}}
