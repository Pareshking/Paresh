const L=require('./lib.js');(async()=>{const o=await L.open('/backtest?tests=W1siVGVuIHNoYXJlcyIsIjF-c2hhcmVzXzEwIl0sWyJQbGFjZSAxODAiLCIxfnBsYWNlXzE4MCJdXQ',1440);const {g,f}=o;
for(const i of [0,1]){await f.locator('#o-my input[type=checkbox]').nth(i).check({force:true});await g.waitForTimeout(700)}
console.log(await f.evaluate(()=>[...document.querySelectorAll('#sheet button')].filter(b=>b.getBoundingClientRect().height>0&&!b.closest('#o-set')&&!b.closest('#o-my')).map(b=>b.innerText.replace(/\s+/g,' ')+(b.disabled?'(off)':'')).join(' ; ')));
console.log(await f.evaluate(()=>document.querySelector('#sheet').innerText.replace(/\s+/g,' ').slice(-400)));
await g.screenshot({path:'side.png'});
// run both by Open + Apply
for(const i of [0,1]){await f.evaluate(i=>[...document.querySelectorAll('#o-my button')].filter(b=>/^Open/.test(b.innerText.trim()))[i].click(),i);await g.waitForTimeout(700);const ap=await f.evaluate(()=>{const b=[...document.querySelectorAll('#sheet button')].find(b=>/^Apply/.test(b.innerText.trim()));if(b&&!b.disabled){b.click();return 'applied'}return 'no apply'});for(let k=0;k<60;k++){await g.waitForTimeout(500);const x=await f.evaluate(()=>document.querySelector('#o-res')?.innerText||'');if(k>3&&!/Running|Waiting|waits for|Usually about|still the results of/i.test(x.slice(0,260)))break}console.log(i,ap);await f.evaluate(()=>document.querySelector('#sheet input[value=my]').click());await g.waitForTimeout(600)}
console.log((await f.evaluate(()=>document.querySelector('#o-my').innerText.replace(/\s+/g,' '))).slice(-600),await f.evaluate(()=>[...document.querySelectorAll('#o-my input[type=checkbox]')].map(e=>e.checked).join()));
await o.b.close()})();
