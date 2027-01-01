const L=require('./lib.js');(async()=>{const o=await L.open('/backtest',1440);const {g}=o;
for(const [a,b] of [['1~set_december','1~set_middle'],['1~set_december','1~shares_10'],['1~cost_1.0','1~from_246'],['1~list_n750','1~rsi_0-70']]){const q=Buffer.from(JSON.stringify([['A',a],['B',b]])).toString('base64url');await o.c.clearCookies();const f=await o.go('/backtest?tests='+q);const n=await f.evaluate(()=>document.querySelectorAll('#o-my input[type=checkbox]').length);
// tick the two newest (this link's): find by content
await f.evaluate(()=>{});for(const i of [n-2,n-1]){await f.locator('#o-my input[type=checkbox]').nth(i).click({force:true}).catch(()=>{});await g.waitForTimeout(400)}
console.log(a,b,n,(await f.evaluate(()=>document.querySelector('#o-my').innerText.replace(/\s+/g,' '))).split('Side by side,')[1]?.slice(0,330));
await f.evaluate(()=>{[...document.querySelectorAll('#o-my input[type=checkbox]:checked')].forEach(()=>{});try{for(const k of Object.keys(localStorage))if(/test|own|bt/i.test(k))localStorage.removeItem(k)}catch{}})}
await o.b.close()})();
