const L=require('./lib.js');(async()=>{const o=await L.open('/backtest');const {g}=o;
for(const t of process.argv.slice(2)){await o.go('/backtest?test='+t);const f=o.f;let txt='';
await f.evaluate(()=>{const b=[...document.querySelectorAll('#sheet button')].find(b=>/^Apply/.test(b.innerText.trim()));b&&b.click()});await g.waitForTimeout(400);
for(let i=0;i<100;i++){await g.waitForTimeout(500);txt=await f.evaluate(()=>{const e=document.querySelector('#o-res');return e?e.innerText:''});if(!/Running|Waiting|waits for|Usually about|still the results of/i.test(txt.slice(0,260))&&i>1)break}
const l=txt.split('\n').filter(x=>/^(A year, before|The same, on av|Deepest fall|Shares sold|Worse|Lower|Higher|Cannot|About|Another|More is|Less is|This cannot)/.test(x)).map(x=>x.replace(/\t/g,' | '));console.log(t,' ## ',l.join(' ## '))}
await o.b.close()})();
