// same browser twice (second visit has the files kept), Guide: when each stage is reached.
const {chromium}=require('playwright');
(async()=>{const base=process.argv[2],b=await chromium.launch();
for(const p of ['guide','market']){const c=await b.newContext({viewport:{width:1440,height:900}});
for(let k=1;k<=2;k++){const g=await c.newPage();const t=Date.now(),s=()=>((Date.now()-t)/1000).toFixed(1);const o={};let kb=0,n=0,slow=[];let ws='';
 g.on('websocket',w=>{o.ws=o.ws||s()});g.on('requestfinished',async r=>{n++;try{const z=await r.sizes();kb+=z.responseBodySize/1024;const q=r.timing();if(q.responseEnd>700)slow.push([Math.round(q.responseEnd),r.url().replace(/https:\/\//,'').slice(0,70)])}catch(e){}});
 await g.goto(base+'/'+p,{waitUntil:'commit'});o.commit=s();
 while(Date.now()-t<30000){let end=false;for(const f of g.frames()){const r=await f.evaluate(()=>({a:!!document.querySelector('[data-testid="stApp"]'),h:!!document.querySelector('[data-testid="stMain"] [data-testid="stMarkdownContainer"],[data-testid="stMain"] [data-testid="stHtml"]'),m:!!document.getElementById('umiya-startup-metrics')})).catch(()=>null);if(!r)continue;if(r.a&&!o.app)o.app=s();if(r.h&&!o.firstElement)o.firstElement=s();if(r.m){o.whole=s();end=true}}if(end)break;await g.waitForTimeout(50)}
 await g.waitForTimeout(300);console.log(p,'visit',k,JSON.stringify(o),Math.round(kb)+' KB',n+' files');console.log('   ',slow.sort((a,b)=>b[0]-a[0]).slice(0,5).map(x=>x.join(' ')).join(' | '));await g.close()}await c.close()}
await b.close()})()
