const L=require('./lib2.js');(async()=>{for(const [w,dk] of [[1440,false],[1024,true],[390,false]]){const {b,g,f}=await L.open('/sectors',w,dk);
const P=async t=>{await f.locator('label').filter({hasText:new RegExp('^\\s*'+t+'\\s*$')}).first().click();await g.waitForTimeout(700)};
const box=async n=>{const e=f.locator('#list');await e.screenshot({path:__dirname+`/m_${n}_${w}.png`})};
console.log('##',w,await f.evaluate(()=>document.querySelector('#order').innerText));await P('Largest');await box('sec_largest');
console.log(await f.evaluate(()=>document.querySelector('#lh').innerText.replace(/\n/g,' | ')),'//',await f.evaluate(()=>[...document.querySelectorAll('#list .sy')].slice(0,4).map(e=>e.innerText)));
await P('Industries');await box('ind_largest');console.log(await f.evaluate(()=>document.querySelector('#lh').innerText.replace(/\n/g,' | ')));await P('Strength');await box('ind_strength');
console.log(await f.evaluate(()=>document.querySelector('#order').innerText));console.log(await f.evaluate(()=>[...document.querySelectorAll('.nm')].map(e=>e.innerText.replace(/\n/g,' ')).filter(t=>/of them in/.test(t))));
console.log(await f.evaluate(()=>document.querySelector('#c-one').innerText.slice(0,200).replace(/\n/g,' ')),g.errs.filter(e=>!/404/.test(e)));
await f.locator('#c-one').screenshot({path:__dirname+`/m_one_${w}.png`});await b.close()}})()
