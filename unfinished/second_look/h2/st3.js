const L=require('./lib.js');(async()=>{const {b,g,f}=await L.open('/sectors',390,false);
const s=f.locator('details.it > summary').first();await s.scrollIntoViewIfNeeded();await s.tap();await g.waitForTimeout(1800);await s.evaluate(e=>{e.scrollIntoView({block:'start'});window.scrollBy(0,-70)});await g.waitForTimeout(500);
console.log(JSON.stringify(await f.evaluate(()=>[document.querySelectorAll('details.it')[0].innerText.slice(0,500)])));await g.screenshot({path:__dirname+'/sec_390_open.png'});await b.close()})()
