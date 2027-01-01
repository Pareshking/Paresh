const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
const c=await b.newContext({viewport:{width:390,height:844},isMobile:true,hasTouch:true});
for(const t of ['MBAPL','KOTAKBANK','GICL']){const g=await c.newPage();await g.goto('http://127.0.0.1:8624/stock?stock='+t,{waitUntil:'domcontentloaded'});
await g.waitForFunction(()=>document.body.innerText.length>1200&&document.querySelector('main'),null,{timeout:40000});await g.waitForTimeout(1500);
await g.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));await g.waitForTimeout(400);
const n=await g.evaluate(()=>{const S=[...document.querySelectorAll('svg')].filter(s=>{const r=s.getBoundingClientRect();return r.width>250&&r.height>90});S.forEach((s,i)=>s.setAttribute('data-k',i));return S.length});
const near=i=>g.evaluate(i=>{const s=document.querySelector(`svg[data-k="${i}"]`);let p=s;for(let k=0;k<3;k++)p=p.parentElement;return [s.closest('section,details')?.querySelector('h2,h3,summary')?.innerText.replace(/\n/g,' ').slice(0,50),document.body.innerText]},i);
for(let i=0;i<n;i++){const e=await g.$(`svg[data-k="${i}"]`);if(!e)continue;await e.scrollIntoViewIfNeeded().catch(()=>0);await g.evaluate(i=>document.querySelector(`svg[data-k="${i}"]`).scrollIntoView({block:'center'}),i);await g.waitForTimeout(250);const q=await e.boundingBox();if(!q)continue;
const [h,a]=await near(i);await g.touchscreen.tap(q.x+q.width*.35,q.y+q.height*.6);await g.waitForTimeout(350);const [,z]=await near(i);
const A=new Set(a.split('\n'));const d=z.split('\n').filter(l=>l.trim()&&!A.has(l)).slice(0,6).join(' | ').slice(0,160);console.log(t,i,h,Math.round(q.height),'=>',d||'NO CHANGE')}
await g.close()}await b.close()})().catch(e=>{console.error(e);process.exit(1)})
