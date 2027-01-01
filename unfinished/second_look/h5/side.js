const L=require('./lib.js');(async()=>{for(const W of [390,1440]){const o=await L.open('/backtest?tests=W1siVGVuIHNoYXJlcyIsIjF-c2hhcmVzXzEwIl0sWyJQbGFjZSAxODAiLCIxfnBsYWNlXzE4MCJdXQ',W);const {g,f}=o;
const s=()=>f.evaluate(()=>[...document.querySelectorAll('#o-my input[type=checkbox]')].map(e=>e.checked+(e.disabled?'d':'')).join());
console.log(W,await s());for(const i of [0,1]){await f.locator('#o-my input[type=checkbox]').nth(i).check({force:true,timeout:4000}).catch(e=>console.log('check failed',String(e).slice(0,120)));await g.waitForTimeout(1500);console.log(i,await s(),(await f.evaluate(()=>document.querySelector('#o-my').innerText.replace(/\s+/g,' '))).slice(-700))}
console.log(await f.evaluate(()=>[...document.querySelectorAll('#o-my button')].map(b=>b.innerText.trim()).join(';')));
for(let i=0;i<30;i++){await g.waitForTimeout(1000)}console.log('later',(await f.evaluate(()=>document.querySelector('#o-my').innerText.replace(/\s+/g,' '))).slice(-900));await o.b.close()}})();
