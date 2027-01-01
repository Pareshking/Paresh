const L=require('./lib.js'),fs=require('fs');(async()=>{const {b,g,f}=await L.open('/sectors');
await f.evaluate(()=>{for(let i=0;i<4;i++)document.querySelectorAll('details').forEach(d=>d.open=true)});await g.waitForTimeout(1500);await f.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));await g.waitForTimeout(1500);
const t=await f.evaluate(()=>[...document.querySelectorAll('details')].map(d=>[(d.querySelector('summary')||{}).innerText?.slice(0,80),d.innerText.length,d.querySelectorAll('table').length,d.querySelectorAll('tr').length]));console.log(JSON.stringify(t));
const q=await f.evaluate(()=>[...document.querySelectorAll('button,input,select,[role=button],[role=tab],[tabindex]')].map(e=>[e.tagName,e.type||'',e.getAttribute('role')||'',e.className?.toString().slice(0,40),(e.getAttribute('aria-label')||e.innerText||e.value||'').slice(0,50).replace(/\n/g,'|')].join(' ~ ')));console.log(q.slice(0,120).join('\n'));
await b.close()})()
