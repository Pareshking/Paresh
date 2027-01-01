const st=()=>frame.evaluate(()=>[...document.querySelectorAll('button[aria-pressed="true"]')].map(b=>b.innerText.replace(/\s+/g,' ')).slice(0,14));
const tabs=await frame.evaluate(()=>[...document.querySelectorAll('[role=tab],#ftabs button,.ftab')].map(b=>(b.id||b.className)+':'+b.innerText.replace(/\s+/g,' ')));
log('tabs',JSON.stringify(tabs).slice(0,900));
log('pressed',JSON.stringify(await st()));
log('hideBtn',await frame.evaluate(()=>{const h=document.querySelector('#hide');return h?[h.innerText,h.getBoundingClientRect().width,getComputedStyle(h).display]:null}));
