const L=require('./lib.js');(async()=>{const o=await L.open('/backtest');const {g}=o;
for(const t of process.argv.slice(2)){const t0=Date.now();await o.go('/backtest?test='+t);const f=o.f;let txt='';
const read=()=>f.evaluate(()=>{const e=document.querySelector('#o-res');return e?e.innerText:''});
const ok=await f.evaluate(()=>{const b=[...document.querySelectorAll('#sheet button')].find(b=>/^Apply/.test(b.innerText.trim()));if(!b||b.disabled)return false;b.click();return true});await g.waitForTimeout(500);
for(let i=0;i<200;i++){await g.waitForTimeout(600);txt=await read();if(!/Running|Waiting|waits for|Usually about|still the results of/i.test(txt.slice(0,260))&&i>1)break}
console.log('#### '+t+'  '+((Date.now()-t0)/1000).toFixed(0)+'s apply='+ok);const a=txt.replace(/\n+/g,'\n');const i=a.indexOf('What ₹1 lakh became\n'),j=a.indexOf('What luck could do');console.log(a.slice(0,i));console.log('...',j>0?a.slice(j,j+500).split('Save it')[0]:'NO LUCK PART')}
console.log(o.errs);await o.b.close()})();
