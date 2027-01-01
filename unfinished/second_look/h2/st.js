const L=require('./lib.js');(async()=>{const {b,g,f}=await L.open('/sectors',390,false);
const B=f.locator('button:has-text("Figures"),summary:has-text("Figures")');
await B.nth(1).tap();await g.waitForTimeout(600);
console.log(await f.evaluate(()=>{const t=[...document.querySelectorAll('table')].find(t=>t.checkVisibility()&&/^\s*Sector\s+Largest/i.test(t.innerText));if(!t)return [...document.querySelectorAll('table')].filter(t=>t.checkVisibility()).map(t=>t.innerText.slice(0,40));let s=t;while(!(s.scrollWidth>s.clientWidth+4&&/auto|scroll/.test(getComputedStyle(s).overflowX)))s=s.parentElement;t.scrollIntoView({block:'start'});s.scrollLeft=450;return [s.scrollLeft,s.scrollWidth]}));await g.waitForTimeout(500);await g.screenshot({path:__dirname+'/table_390_right.png'});await b.close()})()
