const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const w=process.argv[2].split(',').map(Number);
for(const f of process.argv.slice(3)){for(const W of w){
 const p=await b.newPage({viewport:{width:W,height:W<600?844:900},hasTouch:W<600});await p.goto('file://'+f);await p.waitForTimeout(600);
 const n=await p.evaluate(()=>{window.__c=[...document.querySelectorAll('summary,button[aria-expanded],button.fig,[data-fig]')].filter(e=>e.offsetParent);return __c.length});
 let bad=[],k=0;
 for(let i=0;i<n;i++){const r=await p.evaluate(async i=>{const e=__c[i];if(!e||!e.offsetParent)return null;const raf=()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
   e.scrollIntoView({block:'center',behavior:'instant'});await raf();await raf();const out=[];
   for(const s of ['open','shut']){const y0=e.getBoundingClientRect().top;e.click();await raf();await new Promise(r=>setTimeout(r,40));const y1=e.getBoundingClientRect().top;out.push(Math.round(y1-y0))}
   return {t:(e.innerText||'').slice(0,40).replace(/\n/g,' '),out}},i);
  if(!r)continue;k++;if(r.out.some(x=>Math.abs(x)>1))bad.push(r)}
 console.log(f.split('/').pop(),W,'pressed',k,'moved',bad.length,JSON.stringify(bad.slice(0,8)));await p.close()}}
await b.close()})()
