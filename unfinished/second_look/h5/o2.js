await frame.evaluate(()=>{[...document.querySelectorAll('button')].find(b=>b.innerText.trim()==='Your own test').click()});
await page.waitForTimeout(1500);
await frame.evaluate(()=>document.querySelectorAll('#o-set details').forEach(d=>d.open=true));await page.waitForTimeout(500);
log(await frame.evaluate(()=>document.querySelector('#o-set').innerText));
log('=====');
log(await frame.evaluate(()=>[...document.querySelectorAll('#o-set input')].map(i=>[i.type,i.name,i.id,i.value,i.min,i.max,i.placeholder].join('|')).join('\n')));
