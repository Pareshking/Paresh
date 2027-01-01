// one gentle reader: each page opened as a fresh visit, one after another. Time to the page's end (startup metrics element, sent when the run is over) and to the first big text.
const {chromium}=require('playwright');
(async()=>{const base=process.argv[2].replace(/\/$/,''),pages=process.argv[3].split(',');const b=await chromium.launch();let last=null;
for(const p of pages){const c=await b.newContext({viewport:{width:1440,height:900}});const g=await c.newPage();const t=Date.now();let first=0,end=0,m=null,err='';
 try{await g.goto(base+'/'+p,{waitUntil:'commit',timeout:30000});
 while(Date.now()-t<70000){for(const f of g.frames()){const r=await f.evaluate(()=>{const e=document.getElementById('umiya-startup-metrics');const a=document.querySelector('[data-testid="stMain"]');return {m:e?e.textContent:null,n:a?a.innerText.length:0}}).catch(()=>null);if(!r)continue;if(!first&&r.n>600)first=(Date.now()-t)/1000;if(r.m){m=r.m;end=(Date.now()-t)/1000}}if(m)break;await g.waitForTimeout(60)}}catch(e){err=String(e).slice(0,120)}
 console.log((p||'dashboard').padEnd(12),'text',first.toFixed(1),'whole',end.toFixed(1),err);if(m)last=m;await c.close()}
 require('fs').writeFileSync(process.argv[4],last||'');await b.close()})()
