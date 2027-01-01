const x=await frame.evaluate(()=>{const o=[];document.querySelectorAll('[data-tip],[title],[aria-label],[aria-describedby]').forEach(e=>o.push((e.tagName)+': '+(e.getAttribute('aria-label')||e.getAttribute('title')||e.getAttribute('data-tip')||'')));return o});
log([...new Set(x)].join('\n').slice(0,16000));
