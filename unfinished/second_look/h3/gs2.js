// share sum, one at random, coming in / leaving as picture, links
await frame.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));await page.waitForTimeout(600);
const bs=await frame.evaluate(()=>[...document.querySelectorAll('main button')].filter(b=>b.offsetParent).map(b=>(b.id||'')+'|'+b.innerText.replace(/\n/g,' ').slice(0,50)+'|'+(b.disabled?'DIS':'')).join(' ; '));log(bs.slice(0,2500));
const i=await frame.$$('main input');for(const x of i)log(await x.evaluate(e=>[e.id,e.type,e.placeholder,!!e.offsetParent,e.closest('section,details')?.id].join('|')));
