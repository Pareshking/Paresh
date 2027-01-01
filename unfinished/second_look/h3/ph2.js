const B=page.url().split('/screener')[0];const P='/tmp/claude-0/s/023438141657/scratchpad/audit2/h3/';
const open=async a=>{await page.goto(B+a,{waitUntil:'domcontentloaded'});await page.waitForTimeout(3300);for(const x of page.frames()){try{if(await x.evaluate(()=>!!document.querySelector('#root,main')&&document.body.innerText.length>600))return x}catch{}}return page.mainFrame()};
const inp=f=>f.evaluate(()=>[...document.querySelectorAll('input,textarea,select')].map(e=>[e.tagName,e.type,e.id,e.placeholder||e.getAttribute('aria-label'),Math.round(e.getBoundingClientRect().width)]));
const big=f=>f.evaluate(()=>[...document.querySelectorAll('button,a,[role=button],input,summary')].map(e=>{const r=e.getBoundingClientRect();return [e.innerText?.replace(/\s+/g,' ').slice(0,24)||e.id,Math.round(r.width),Math.round(r.height)]}).filter(x=>x[1]>0&&x[2]<24).slice(0,14));
let f=await open('/watchlist');log('W inputs',JSON.stringify(await inp(f)),'small',JSON.stringify(await big(f)));
const s=await f.$('input[type=search],input[type=text],input:not([type])');await s.tap();await s.fill('infosys');await page.waitForTimeout(700);
log(await f.evaluate(()=>[...document.querySelectorAll('[role=option],.opt,li')].filter(e=>e.getBoundingClientRect().height>5).map(e=>e.innerText.replace(/\s+/g,' ').slice(0,60)).slice(0,5).join(' || ')));
const o=await f.$('[role=option]');if(o){await o.tap();await page.waitForTimeout(1500)}else{await s.press('Enter');await page.waitForTimeout(1500)}
await page.screenshot({path:P+'ph_w1.png'});log('W after',await f.evaluate(()=>document.querySelector('h1')?.innerText),page.url());
f=await open('/guide');log('G inputs',JSON.stringify(await inp(f)),'small',JSON.stringify(await big(f)));
f=await open('/data');log('D inputs',JSON.stringify(await inp(f)),'small',JSON.stringify(await big(f)));
const d=await f.$('input[type=search],input[type=text],input:not([type])');await d.tap();await d.fill('Vedanta');await page.waitForTimeout(700);const od=await f.$('[role=option]');if(od)await od.tap();else await d.press('Enter');await page.waitForTimeout(1200);
log('D after',await f.evaluate(()=>document.querySelector('#split,#answer,h2')?.innerText.slice(0,160)),page.url());await page.screenshot({path:P+'ph_d1.png'});
