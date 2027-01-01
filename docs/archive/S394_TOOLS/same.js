/* the page in the app and as plain files, pressed side by side: after each press the words, the figures and the whole of its HTML are compared */
const {chromium}=require('/opt/node-tools/node_modules/playwright'),crypto=require('crypto');
const A=process.argv[2],P=process.argv[3];
(async()=>{const b=await chromium.launch();let bad=0;
for(const W of [1440,390])for(const colorScheme of ['light','dark']){
 const open=async u=>{const c=await b.newContext({viewport:{width:W,height:W<600?844:900},isMobile:W<600,hasTouch:W<600,colorScheme}),p=await c.newPage();p.on('pageerror',e=>{bad++;console.log('ERR',u,e.message.slice(0,300))});
  const gone=[];await c.route(x=>x.origin==='https://paresh.streamlit.app',r=>{gone.push(r.request().url());r.fulfill({body:'<h1>the site</h1>',contentType:'text/html'})});
  await p.goto(u);await p.waitForFunction(()=>performance.getEntriesByName('newlook-whole').length>0,undefined,{timeout:90000});await p.waitForTimeout(3300);await p.evaluate(()=>{document.documentElement.style.scrollBehavior='auto'});return{c,p,gone}};
 const a=await open(A),q=await open(P);
 const still=async(p,ms)=>{await p.waitForTimeout(ms);await p.evaluate(()=>new Promise(r=>{let y=scrollY,n=0,t=performance.now();const f=()=>{if(scrollY===y)n++;else{n=0;y=scrollY}n>8||performance.now()-t>4000?r():requestAnimationFrame(f)};f()}))};
 const state=p=>p.evaluate(()=>{const R=document.querySelector('#nl'),c=R.cloneNode(true);c.querySelectorAll('link,style').forEach(e=>e.remove());c.querySelectorAll('#menu a').forEach(e=>e.removeAttribute('href'));
  const ranges=[...R.querySelectorAll('input[type=range]')].map(i=>i.value),on=[...R.querySelectorAll('input:checked')].map(i=>i.name+i.value),hrefs=[...R.querySelectorAll('a[href]')].filter(x=>!x.closest('#menu')).map(x=>x.getAttribute('href').replace('https://paresh.streamlit.app/',''));c.querySelectorAll('a[href]').forEach(e=>e.removeAttribute('href'));
  return{words:R.innerText,all:R.textContent,labels:[...R.querySelectorAll('[aria-label]')].map(e=>e.getAttribute('aria-label')).join('|'),html:(()=>{const n=new Map();return c.innerHTML.replace(/\bfig(\d+)\b/g,(t,k)=>{if(!n.has(k))n.set(k,n.size);return 'fig'+n.get(k)}).replace(/class="bar [^"]*" id="bar"/,'')})(),ranges:ranges.join(),on:on.join(),hrefs:hrefs.join(' '),y:Math.round(scrollY),hash:location.hash,tall:document.documentElement.scrollHeight}});
 let n=0,diff=0;const both=async(name,f,wait=60)=>{await f(a.p);await f(q.p);await Promise.all([still(a.p,wait),still(q.p,wait)]);const x=await state(a.p),y=await state(q.p);n++;const d=Object.keys(x).filter(k=>x[k]!==y[k]);if(d.length){diff++;bad++;const k=d[0];let i=0;if(typeof x[k]==='string')while(x[k][i]===y[k][i])i++;console.log('DIFF',W,colorScheme,name,d.join(','),typeof x[k]==='string'?JSON.stringify([x[k].slice(i-40,i+60),y[k].slice(i-40,i+60)]):[x[k],y[k]])}return[x,y]};
 const [x]=await both('as it comes',async()=>{});const num=x.words.match(/\d[\d.,]*/g)||[];
 const shots=await Promise.all([a.p.screenshot({fullPage:true}),q.p.screenshot({fullPage:true})]);const same=shots[0].equals(shots[1]);if(!same){bad++;require('fs').writeFileSync(`out/full_a_${W}_${colorScheme}.png`,shots[0]);require('fs').writeFileSync(`out/full_p_${W}_${colorScheme}.png`,shots[1])}
 console.log(W,colorScheme,'words',x.words.length,'letters,',num.length,'figures; all text',x.all.length,'| picture of the whole page equal:',same);
 const count=(s)=>a.p.evaluate(s=>document.querySelectorAll('#nl '+s).length,s);const made={};
 const press=(s,i,f)=>async p=>{const e=p.locator('#nl '+s).nth(i);if(await e.evaluate(e=>!!e.getClientRects().length))await e.evaluate(f||(e=>e.click()))};
 for(const s of ['main input[type=radio]','summary','button.figs','button:not(.figs):not(.menu-btn)'])for(let i=0,m=made[s]=await count(s);i<m;i++)await both(s+' '+i,press(s,i));
 for(let i=0,m=made.range=await count('input[type=range]');i<m;i++)for(const k of ['Home','ArrowRight','End','ArrowLeft'])await both('slider '+i+' '+k,async p=>{const e=p.locator('#nl input[type=range]').nth(i);if(await e.evaluate(e=>!!e.getClientRects().length)){await e.focus();await p.keyboard.press(k)}},30);
 if(W<600)await both('menu button',async p=>{await p.evaluate(()=>scrollTo(0,0));await p.waitForTimeout(300);await p.locator('.menu-btn').click();await p.waitForTimeout(200);if(!await p.evaluate(()=>document.querySelector('#menu').matches(':popover-open')))throw Error('menu shut');await p.keyboard.press('Escape')});
 for(let i=0,m=made.tabs=await count('.stops a');i<m;i++)await both('tab '+i,async p=>{await p.locator('#nl .stops a').nth(i).evaluate(e=>e.click());await p.waitForTimeout(1500)},600);
 await both('Back',async p=>{await p.goBack();await p.waitForTimeout(1200)},400);
 await both('the date at the top',async p=>{await p.evaluate(()=>{document.querySelector('#ages').open=false;document.querySelector('#asof')?.click?.();document.querySelector('.asof a').click()});await p.waitForTimeout(1500);if(!await p.evaluate(()=>document.querySelector('#ages').open))throw Error('fold shut')},400);
 console.log(W,colorScheme,'presses compared',n,'different',diff,JSON.stringify(made));
 // links to other pages: from the plain page they open the site
 const links=await q.p.evaluate(()=>[...document.querySelectorAll('#nl a[href]')].map((e,i)=>[i,e.getAttribute('href')]).filter(([,h])=>!h.startsWith('#')));const went=[];
 for(const [i,h] of links){const r=await open(P);await r.p.locator('#nl a[href]').nth(i).evaluate(e=>{for(let d=e.closest('details');d;d=d.parentElement.closest('details'))d.open=true;e.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}));e.click()});await r.p.waitForTimeout(250);went.push(h+' -> '+r.p.url().replace(P,'(here) '));await r.c.close();if(W===390||colorScheme==='dark')break}
 if(went.length>1)console.log(went.join('\n'));
 await a.c.close();await q.c.close()}
console.log('faults',bad);await b.close()})()
