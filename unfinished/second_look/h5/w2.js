const L=require('./lib.js');(async()=>{const o=await L.open('/backtest',1440);const {g,f}=o;
console.log(await f.evaluate(()=>[...document.querySelectorAll('#rule button.w')].map(b=>b.outerHTML.slice(0,260)).join('\n')));
for(let i=0;i<5;i++){const a=await f.evaluate(()=>document.body.innerText.split('\n'));await f.evaluate(i=>document.querySelectorAll('#rule button.w')[i].click(),i);await g.waitForTimeout(700);const b=await f.evaluate(()=>document.body.innerText.split('\n'));const A=new Set(a);console.log(i,b.filter(x=>!A.has(x)).join(' / ').slice(0,700),'| dialogs:',await f.evaluate(()=>[...document.querySelectorAll('[aria-expanded=true]')].map(e=>e.innerText.slice(0,20)).join(';')))}
const r=await f.evaluate(()=>{const b=[...document.querySelectorAll('button')].filter(b=>b.getBoundingClientRect().height>0&&b.closest('#rule'));return b.map(b=>b.innerText.replace(/\s+/g,' ').slice(0,40)).join(' ; ')});console.log(r);
// after choosing a change, press all options of word 0
await f.evaluate(()=>document.querySelectorAll('#rule button.w')[0].click());await g.waitForTimeout(500);
console.log(await f.evaluate(()=>{const e=document.querySelector('#rule');return [...e.querySelectorAll('button,input,a')].map(x=>x.tagName+':'+x.className+':'+(x.innerText||x.value||'').replace(/\s+/g,' ').slice(0,30)).join(' ; ')}));
await o.b.close()})();
