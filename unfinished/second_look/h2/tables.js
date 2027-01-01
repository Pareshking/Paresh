const L=require('./lib.js'),fs=require('fs');(async()=>{for(const p of ['market','indices','sectors']){const {b,g,f}=await L.open('/'+p);
for(let i=0;i<4;i++){await f.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));await g.waitForTimeout(800)}
const t=await f.evaluate(()=>[...document.querySelectorAll('table')].map(t=>{const r=t.closest('[role=region]')||t.parentElement;let h=t.closest('section,details')?.querySelector('h2,h3,summary');return{name:r.getAttribute('aria-label')||'',head:(h?.textContent||'').slice(0,80),vis:!!t.offsetParent,rows:[...t.querySelectorAll('tr')].map(r=>[...r.children].map(c=>c.textContent.trim()))}}));
fs.writeFileSync(__dirname+'/'+p+'_tables.json',JSON.stringify(t,null,0));console.log('##',p,t.length);for(const x of t)console.log(x.vis?'V':'-',x.rows.length,'x',(x.rows[1]||[]).length,x.name.slice(0,60),'|',x.head.slice(0,60),'|',(x.rows[0]||[]).join(';').slice(0,120));
await b.close()}})()
