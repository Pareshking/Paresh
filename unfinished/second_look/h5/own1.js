const L=require('./lib.js');(async()=>{const o=await L.open('/backtest');const {g}=o;let f=o.f;
await f.evaluate(()=>{[...document.querySelectorAll('button')].find(b=>b.innerText.trim()==='Your own test').click()});await g.waitForTimeout(1200);
const set=(name,val,texts)=>f.evaluate(([n,v,t])=>{const r=[...document.querySelectorAll(`#o-set input[name="o-${n}"]`)].find(i=>i.value===v);r.closest('details')&&(r.closest('details').open=true);r.click();if(t){const row=r.closest('label,li,tr,div');let p=r.parentElement;let ins=[];while(p&&!(ins=[...p.querySelectorAll('input[type=text]')]).length)p=p.parentElement;const id=r.id;ins.forEach((x,i)=>{if(t[i]!==undefined){x.focus();x.value=t[i];x.dispatchEvent(new Event('input',{bubbles:true}));x.dispatchEvent(new Event('change',{bubbles:true}));x.blur()}})}return r.id||r.value},[name,val,texts]);
const res=()=>f.evaluate(()=>document.querySelector('#o-res').innerText);
await set('list','n50');await g.waitForTimeout(300);
console.log(await f.evaluate(()=>document.querySelector('#sheet').innerText.slice(-600)));
await f.evaluate(()=>{[...document.querySelectorAll('#sheet button')].find(b=>/^Apply/.test(b.innerText.trim())).click()});
for(let i=0;i<60;i++){await g.waitForTimeout(1000);const t=await res();if(i<4||i%10==0)console.log(i,t.slice(0,300).replace(/\n/g,' / '));if(!/Stop|waiting|running|second/i.test(t.slice(0,400))&&i>1)break}
console.log(await res());console.log(g.url(),f.url());console.log(o.errs);await g.screenshot({path:'h5/own1.png'});await o.b.close()})();
