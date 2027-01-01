page.on('request',r=>{if(!/\.(css|js|woff)/.test(r.url())&&r.method()!=='GET')log('REQ',r.method(),r.url().slice(0,140))});
await frame.evaluate(()=>{[...document.querySelectorAll('button')].find(b=>b.innerText.trim()==='Your own test').click()});
await page.waitForTimeout(2500);
const vis=await frame.evaluate(()=>{const d=[...document.querySelectorAll('dialog,[role=dialog],.op,.sheet')].filter(e=>e.getBoundingClientRect().width>0).map(e=>e.tagName+'#'+e.id+'.'+e.className+' '+JSON.stringify(e.getBoundingClientRect()));return d});log(vis.join('\n'));
await page.screenshot({path:'h5/o1.png'});
const t=await frame.evaluate(()=>{const e=document.querySelector('#o-set');return (e.closest('dialog')||e.parentElement).innerText});log(t.slice(0,6000));
