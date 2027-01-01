const L=require('./lib.js');(async()=>{const o=await L.open('/screener');const {g}=o;let f=o.f;
// what theme control exists
console.log('theme controls',JSON.stringify(await f.evaluate(()=>[...document.querySelectorAll('button,a,input')].filter(e=>/night|dark|day|light|theme/i.test((e.innerText||'')+(e.getAttribute('aria-label')||'')+(e.name||'')+(e.className||''))).map(e=>[e.tagName,e.className,e.name,(e.innerText||e.getAttribute('aria-label')||'').slice(0,40)]).slice(0,10))));
await o.b.close()})();
