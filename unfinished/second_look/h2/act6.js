const L=require('./lib.js');(async()=>{
let {b,c,g,f}=await L.open('/sectors',1440);
await f.evaluate(()=>{const d=[...document.querySelectorAll('details')].find(d=>/^Power/.test(d.innerText));d.open=true});await g.waitForTimeout(900);await f.evaluate(()=>{document.querySelectorAll('details details').forEach(d=>d.open=true)});await g.waitForTimeout(900);
await f.evaluate(()=>{const t=document.querySelector('[aria-label="All companies of Power"] table');t.querySelector('tbody button').click()});await g.waitForTimeout(700);
console.log(await f.evaluate(()=>{const t=document.querySelector('[aria-label="All companies of Power"] table');return [[...t.querySelectorAll('tbody tr')].slice(0,3).map(r=>r.innerText.replace(/\s+/g,' ').slice(0,700)),[...document.querySelectorAll('dialog[open],[role=dialog]')].map(d=>d.innerText.replace(/\s+/g,' ').slice(0,700)),[...t.querySelectorAll('tbody a')].slice(0,3).map(a=>a.href)]}));
for(const a of ['/stock?stock=PTC','/screener?fresh=high','/screener?fresh=low','/guide#counting']){f=await L.go(g,a);const t=(await f.evaluate(()=>document.body.innerText)).replace(/\n\s*\n+/g,'\n');require('fs').writeFileSync(__dirname+'/o_'+a.replace(/\W+/g,'_')+'.txt',t);console.log(a,g.url(),t.length)}
await b.close()})()
