const L=require('./lib.js');(async()=>{const o=await L.open('/backtest',+process.argv[2]||1440);const {g,f}=o;
for(let i=0;i<5;i++){await f.evaluate(i=>{const b=document.querySelectorAll('#rule button.w')[i];if(b.getAttribute('aria-expanded')!=='true')b.click()},i);await g.waitForTimeout(400);
const n=await f.evaluate(()=>document.querySelectorAll('#choose button.opt').length);
for(let k=0;k<n;k++){const open=await f.evaluate(i=>{const b=document.querySelectorAll('#rule button.w')[i];if(b.getAttribute('aria-expanded')!=='true'){b.click();return 0}return 1},i);await g.waitForTimeout(250);const t=await f.evaluate(k=>{const b=document.querySelectorAll('#choose button.opt')[k];b.click();return b.innerText.replace(/\s+/g,' ')},k);await g.waitForTimeout(500);
console.log(i,t,'|',await f.evaluate(()=>{const s=document.querySelector('#rule').innerText.replace(/\s+/g,' ');const a=document.querySelector('#slot').innerText.replace(/\s+/g,' ');return [...document.querySelectorAll('#rule button.w')].map(b=>b.innerText.replace(/\s+/g,' ')).join(', ')+' >> '+a.slice(0,430)}))}
// reset
await f.evaluate(()=>{const b=[...document.querySelectorAll('#rule button')].find(b=>/back|again|today|undo/i.test(b.innerText));b&&b.click()});await g.waitForTimeout(300)}
console.log('errs',o.errs);await o.b.close()})();
