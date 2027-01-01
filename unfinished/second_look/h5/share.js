const L=require('./lib.js');(async()=>{const o=await L.open('/stock?stock=DIVISLAB');const {g}=o;let f=o.f;
const txt=async(re,n=6)=>f.evaluate(([re,n])=>{const r=new RegExp(re,'i');return document.body.innerText.split('\n').filter(l=>r.test(l)).slice(0,n).map(l=>l.slice(0,180))},[re,n]);
await f.evaluate(()=>{[...document.querySelectorAll('button')].find(b=>/Add to watchlist/.test(b.innerText)).click()});await g.waitForTimeout(1500);console.log('stock after add',await txt('watchlist|your list|on your'));
f=await o.go('/watchlist');console.log('WATCH',await txt('Divi|held|hold',12));
console.log(JSON.stringify(await f.evaluate(()=>[...document.querySelectorAll('button,input')].filter(e=>/hold|held|tick|have/i.test([e.innerText,e.getAttribute('aria-label'),e.title,e.className,(e.closest('label')||{}).innerText].join(' '))).map(e=>[e.tagName,e.type,e.className,e.getAttribute('aria-label'),(e.closest('label')||e).innerText]).slice(0,8))));
await f.evaluate(()=>{const e=[...document.querySelectorAll('input[type=checkbox],button')].find(e=>/hold|held|i have/i.test([e.innerText,e.getAttribute('aria-label'),(e.closest('label')||{}).innerText].join(' ')));e&&e.click()});await g.waitForTimeout(1500);
console.log('store',await g.evaluate(()=>JSON.stringify(Object.entries(localStorage)).slice(0,600)),await f.evaluate(()=>{try{return JSON.stringify(Object.entries(localStorage)).slice(0,600)}catch(e){return String(e)}}));
for(const p of ['/screener','/actions','/','/portfolio','/stock?stock=DIVISLAB','/stock?stock=KOTAKBANK']){f=await o.go(p);await f.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));console.log(p,await txt('my shares|your list|you hold|held|on your watch|in your watch|ringed',8))}
await o.b.close()})();
