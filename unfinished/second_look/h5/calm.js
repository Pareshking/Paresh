const L=require('./lib.js');(async()=>{const o=await L.open('/backtest',+process.argv[3]||1440);const {g}=o;let f=o.f;
for(const t of process.argv[2].split(',')){f=await o.go('/backtest?test='+t);await f.evaluate(()=>{const b=[...document.querySelectorAll('#sheet button')].find(b=>/^Apply/.test(b.innerText.trim()));b&&b.click()});let x='';for(let i=0;i<100;i++){await g.waitForTimeout(500);x=await f.evaluate(()=>{const e=document.querySelector('#o-res');return e?e.innerText:''});if(i>2&&!/Running|Waiting|waits for|Usually about|still the results of/i.test(x.slice(0,260)))break}
console.log('=====',t);console.log(x.replace(/\n+/g,'\n').slice(0,5500))}
await o.b.close()})();
