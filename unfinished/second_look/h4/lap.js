const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
for(const w of [390,1440]){const c=await b.newContext({viewport:{width:w,height:844},isMobile:w<600,hasTouch:w<600});
for(const t of ['VEDL','HINDWAREAP']){const g=await c.newPage();await g.goto('http://127.0.0.1:8624/stock?stock='+t,{waitUntil:'domcontentloaded'});
await g.waitForFunction(()=>document.body.innerText.length>1200&&document.querySelector('main'),null,{timeout:40000});await g.waitForTimeout(1500);
await g.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));await g.waitForTimeout(500);
const r=await g.evaluate(()=>{const s=[...document.querySelectorAll('svg')].filter(s=>[...s.querySelectorAll('text')].some(t=>t.textContent==='−11.1%'));const e=s[0];if(!e)return 0;e.id='LAP';e.scrollIntoView({block:'center'});return e.closest('details,section')?.querySelector('summary,h2')?.innerText});
console.log(w,t,r);if(r&&w<600){await g.waitForTimeout(400);await g.screenshot({path:`lap_${t}.png`})}
const q=await g.evaluate(()=>{const s=document.getElementById('LAP');return s?[...s.querySelectorAll('text')].map(t=>{const r=t.getBoundingClientRect();return [t.textContent,Math.round(r.left),Math.round(r.top),Math.round(r.bottom)]}):0});console.log(JSON.stringify(q));
await g.close()}await c.close()}await b.close()})()
