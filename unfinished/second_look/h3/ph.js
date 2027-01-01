// phone: touches
const B=page.url().split('/screener')[0];const P='/tmp/claude-0/s/023438141657/scratchpad/audit2/h3/';
const open=async a=>{await page.goto(B+a,{waitUntil:'domcontentloaded'});await page.waitForTimeout(3500);for(const x of page.frames()){try{if(await x.evaluate(()=>!!document.querySelector('#root,main')&&document.body.innerText.length>900))return x}catch{}}return page.mainFrame()};
let f=await open('/screener');
const ths=await f.evaluate(()=>[...document.querySelectorAll('th')].filter(e=>e.getBoundingClientRect().width>5).map(e=>[e.innerText.replace(/\s+/g,' ').slice(0,30),!!e.querySelector('button')||e.getAttribute('role')||e.tabIndex]));log('heads',JSON.stringify(ths));
for(const t of ['Returns','Rules','Growth','Overview']){await f.tap(`#sets label:has-text("${t}")`).catch(e=>log(t,'tap fail',String(e).slice(0,100)));await page.waitForTimeout(400);
 const n=await f.evaluate(()=>[...document.querySelectorAll('thead th')].map((e,i)=>[i,e.getBoundingClientRect().width>5]).filter(x=>x[1]).map(x=>x[0]));
 for(const i of n.slice(1)){const q=(await f.$$('thead th'))[i];const b=await q.$('button')||q;await b.tap().catch(()=>{});await page.waitForTimeout(250);
  log(t,i,await f.evaluate(i=>{const r=[...document.querySelectorAll('tr.r')].slice(0,3).map(x=>x.innerText.replace(/\s+/g,' ').slice(0,70));return document.querySelectorAll('thead th')[i]?.getAttribute('aria-sort')+' '+r.join(' || ')+' sw'+document.documentElement.scrollWidth},i))}}
