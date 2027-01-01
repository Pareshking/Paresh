const L=require('./lib.js');(async()=>{const o=await L.open('/market');const {g}=o;let f=o.f;
console.log('STUCK:',await f.evaluate(()=>{const e=document.getElementById('stuck');document.querySelectorAll('details').forEach(d=>d.open=true);return e.innerText.slice(0,2500)}));
console.log('today stuck words:',await f.evaluate(()=>(document.body.innerText.match(/[^\n]*(stuck|lowest allowed|at its limit|at their limit)[^\n]*/gi)||[]).join('\n')));
f=await o.go('/guide');console.log(JSON.stringify(await f.evaluate(()=>{document.querySelectorAll('details').forEach(d=>d.open=true);return [...document.querySelectorAll('a[href]')].slice(14).map(a=>[a.getAttribute('href'),a.innerText.trim(),(a.closest('li,details,div,p,dd')||a).innerText.replace(/\s+/g,' ').slice(0,90)])})));
const r=await g.goto('http://127.0.0.1:8625/configuration');await g.waitForTimeout(4000);console.log('CONFIG',g.url(),(await g.evaluate(()=>document.body.innerText)).slice(0,600));
await o.b.close()})();
