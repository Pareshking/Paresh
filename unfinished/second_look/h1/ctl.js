const r=await frame.evaluate(()=>{const o=[];document.querySelectorAll('button,a,[role=tab],input,select,summary,[role=button]').forEach(e=>{const b=e.getBoundingClientRect();o.push([e.tagName,(e.innerText||e.getAttribute('aria-label')||e.type||'').replace(/\s+/g,' ').slice(0,60),e.getAttribute('href')||'',e.id||'',b.width|0,b.height|0].join('|'))});return o});
log(frame.url());log(r.join('\n'));
