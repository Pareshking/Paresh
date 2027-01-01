const L=require('./lib.js');(async()=>{
let {b,c,g,f}=await L.open('/sectors',1440);
// my share search
const inp=await f.evaluate(()=>[...document.querySelectorAll('input')].filter(i=>/search|text/.test(i.type)).map(i=>[i.type,i.placeholder,i.getAttribute('aria-label')]));console.log(inp);
const q=f.locator('input[placeholder*="code"]').first();
for(const s of ['PTC','Vedanta','HDFC Bank','XYZQ','RELINFRA','TIMEX','Trent']){await q.fill(s);await g.waitForTimeout(500);const opts=await f.evaluate(()=>[...document.querySelectorAll('[role=option],datalist option,.hits button,.hits li')].filter(x=>x.offsetParent||x.tagName==='OPTION').slice(0,5).map(x=>x.innerText||x.value));await q.press('Enter');await g.waitForTimeout(600);console.log(s,'=>',opts,'|',await f.evaluate(()=>{const i=[...document.querySelectorAll('input')].find(x=>/code/.test(x.placeholder||''));return i.closest('section').innerText.replace(/\s+/g,' ').slice(150,640)}),g.url())}
// pick a sector select
for(const s of ['Power','Textiles']){await f.evaluate(s=>{const e=document.querySelector('select');e.value=[...e.options].find(o=>o.text===s).value;e.dispatchEvent(new Event('change',{bubbles:true}))},s);await g.waitForTimeout(500);console.log(s,await f.evaluate(()=>document.querySelector('select').closest('section').innerText.replace(/\s+/g,' ').slice(100,1000)))}
console.log('errs',g.errs.filter(x=>!/404/.test(x)));
// company row
await f.evaluate(()=>{const d=[...document.querySelectorAll('details')].find(d=>/^Power/.test(d.innerText));d.open=true});await g.waitForTimeout(900);await f.evaluate(()=>{document.querySelectorAll('details details').forEach(d=>d.open=true)});await g.waitForTimeout(900);
console.log(await f.evaluate(()=>{const t=document.querySelector('[aria-label="All companies of Power"] table');const b=[...t.querySelectorAll('thead button')].map(x=>x.innerText);t.querySelectorAll('thead button')[7].click();return b.join('|')}));await g.waitForTimeout(300);
console.log(await f.evaluate(()=>{const t=document.querySelector('[aria-label="All companies of Power"] table');return [...t.querySelectorAll('tbody tr')].slice(0,3).map(r=>r.innerText.replace(/\s+/g,' '))}));
await f.evaluate(()=>{const t=document.querySelector('[aria-label="All companies of Power"] table');(t.querySelector('tbody button')||t.querySelector('tbody a')).click()});await g.waitForTimeout(2500);console.log('after company press',g.url(),await f.evaluate(()=>document.body.innerText.slice(0,200)).catch(e=>'nav'));
await g.goBack().catch(()=>{});await g.waitForTimeout(2500);console.log('back',g.url());
await b.close()})()
