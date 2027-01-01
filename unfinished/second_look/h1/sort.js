await frame.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true)); await page.waitForTimeout(600);
await frame.evaluate(()=>{window.__t=[...document.querySelectorAll('table')].find(x=>x.tHead&&x.tHead.querySelectorAll('button').length>10)});
const heads=await frame.evaluate(()=>[...__t.tHead.rows[__t.tHead.rows.length-1].cells].map(c=>c.textContent.trim())); log(heads.join('|'));
const col=async i=>frame.evaluate(i=>[...__t.tBodies[0].rows].map(r=>r.cells[0].textContent.trim().slice(0,8)+':'+r.cells[i].textContent.trim()).join(' ')+' sort='+__t.tHead.rows[__t.tHead.rows.length-1].cells[i].getAttribute('aria-sort'),i);
for(const i of [0,2,4,8,10,12,14,18,19]){for(const k of [1,2]){await frame.evaluate(i=>__t.tHead.rows[__t.tHead.rows.length-1].cells[i].querySelector('button').click(),i);await page.waitForTimeout(150);if(k==1||i==19)log(i,heads[i],(await col(i)).slice(0,420))}}
