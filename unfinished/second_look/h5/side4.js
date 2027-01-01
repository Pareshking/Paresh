const L=require('./lib.js');(async()=>{for(const q of ['tests=W1siVGVuIHNoYXJlcyIsIjF-c2hhcmVzXzEwIl0sWyJQbGFjZSAxODAiLCIxfnBsYWNlXzE4MCJdXQ']){const o=await L.open('/backtest?'+q,1440);const {g,f}=o;
for(const i of [0,1]){await f.locator('#o-my input[type=checkbox]').nth(i).click({force:true});await g.waitForTimeout(300)}
let t0=Date.now(),last='';for(let k=0;k<75;k++){const x=(await f.evaluate(()=>document.querySelector('#o-my').innerText.replace(/\s+/g,' '))).slice(-460,-280);if(x!==last){console.log(((Date.now()-t0)/1000).toFixed(0)+'s',x);last=x}await g.waitForTimeout(1000)}
console.log(await f.evaluate(()=>document.querySelector('#sheet').innerText.match(/[^\n]*(Running|not run|wait)[^\n]*/gi)));await o.b.close()}})();
