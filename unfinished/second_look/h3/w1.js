const reqs=[];page.on('request',r=>{const u=r.url();if(!/fonts|static\/js|\.css/.test(u))reqs.push(r.method()+' '+u.slice(21,140)+(r.postData()?' BODY '+r.postData().slice(0,200):''))});
page.on('websocket',w=>w.on('framesent',f=>reqs.push('WS '+String(f.payload).slice(0,80))));
const M=()=>frame.evaluate(()=>document.querySelector('main').innerText.replace(/\n{2,}/g,'\n'));
const inp=await frame.evaluate(()=>[...document.querySelectorAll('main input,main textarea,main button')].map(x=>x.tagName+'#'+x.id+'|'+(x.placeholder||x.innerText||x.type)+'|'+JSON.stringify(x.dataset)).join('\n'));log(inp);
