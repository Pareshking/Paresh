// Pictures for the proof: node shots.js <page.html> <outdir> <part> <of>. Same steps for either page, so the pictures can be compared pixel by pixel.
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const [file,out,part='0',of='1',only='']=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});
const jobs=[],W=[320,390,430,768,1440],TM='total_market',DAYS=['today','buying','badweek','nolist','nomonth'];
const ctx=(w,s,x={})=>({viewport:{width:w,height:w<600?844:900},colorScheme:s,...(w<600?{isMobile:true,hasTouch:true}:{}),...x});
// A. the whole page, folds as they open and everything opened
for(const w of W)for(const s of ['light','dark'])for(const [d,l] of [...DAYS.map(d=>[d,TM]),['today','nifty_1000'],['today','smaller_companies']])for(const open of [0,1])jobs.push({name:`A_${w}_${s}_${d}_${l}_${open?'open':'closed'}`,w,s,q:`?day=${d}&list=${l}&strip=0`,open,kind:'full',x:{reducedMotion:'reduce'}});
// B. the reading line in the middle of five charts
for(const w of W)for(const s of ['light','dark'])jobs.push({name:`B_${w}_${s}`,w,s,q:`?day=today&list=${TM}&strip=0`,kind:'read'});
// C. the tabs in all five parts, on the way down (bar away) and on the way up (slim bar), phone; the header part by part on the other widths
for(const w of W)for(const s of ['light','dark'])jobs.push({name:`C_${w}_${s}`,w,s,q:`?day=today&list=${TM}&strip=0`,kind:'tabs'});
// D. what a still picture of the page does not show: the menu, focus rings, hover, print, forced colours, reduced motion, the preview strip
for(const w of [390,1440])for(const s of ['light','dark'])for(const k of ['menu','focus','hover','print','forced','reduce','strip'])jobs.push({name:`D_${w}_${s}_${k}`,w,s,q:`?day=today&list=${TM}${k==='strip'?'':'&strip=0'}`,kind:k,x:k==='forced'?{forcedColors:'active'}:k==='menu'?{}:{reducedMotion:'reduce'}});
const mine=jobs.filter(j=>!only||new RegExp(only).test(j.name)).filter((j,i)=>i%+of===+part);
const settle=p=>p.evaluate(async()=>{await document.fonts.ready;await Promise.all(document.getAnimations().filter(a=>a.timeline===document.timeline).map(a=>a.finished.catch(()=>{})));await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))});
const log2=[];const same=async(p,o)=>{let a=await p.screenshot(o);for(let i=0;i<6;i++){await p.waitForTimeout(40);const b=await p.screenshot(o);if(a.equals(b))break;a=b}fs.writeFileSync(o.file,a)};const tall=async(p,name)=>{const H=await p.evaluate(()=>document.documentElement.scrollHeight),w=p.viewportSize().width;let i=0;const ys=[];for(let y=0;y<H;y+=6000)ys.push(H>6000?Math.min(y,H-6000):0);for(const y of ys)try{await same(p,{file:path.join(out,`${name}_${i}.png`),fullPage:true,...(H<=6000?{}:{clip:{x:0,y,width:w,height:Math.min(6000,H-y)}})});i++}catch(e){console.log(name,'piece at',y,'of',H,e.message.split('\n')[0]);log2.push(name+' '+y)}return H};
const go=(p,y)=>p.evaluate(y=>scrollTo({top:y,behavior:'instant'}),y);
(async()=>{const b=await chromium.launch({args:['--run-all-compositor-stages-before-draw']}),t0=Date.now(),log=[];
 for(const j of mine){const c=await b.newContext(ctx(j.w,j.s,j.x)),p=await c.newPage();p.on('pageerror',e=>console.log(j.name,'ERR',e.message));
  await p.goto('file://'+path.resolve(file)+j.q);await settle(p);const snap=n=>same(p,{file:path.join(out,`${j.name}${n?'_'+n:''}.png`)});
  if(j.kind==='full'||j.kind==='forced'||j.kind==='reduce'||j.kind==='strip'){
   if(j.open){await p.evaluate(()=>{document.querySelectorAll('details').forEach(x=>x.open=true);const b=document.querySelector('#all20');if(b?.checkVisibility())b.click();document.querySelectorAll('.opn').forEach(x=>x.checkVisibility()&&x.click());document.querySelectorAll('.figs').forEach(x=>x.checkVisibility()&&x.click())});await p.waitForTimeout(150);await go(p,0);await settle(p)}
   log.push(j.name+' '+await tall(p,j.name))}
  if(j.kind==='print'){await p.emulateMedia({media:'print'});await p.waitForTimeout(150);await tall(p,j.name)}
  if(j.kind==='read')for(const id of ['c-live','c-steps','c-back','c-dots','c-fall']){
   await p.evaluate(i=>{const e=document.querySelector('#'+i+' .scrub')||document.querySelector('#'+i);let d=e.closest('details');if(d)d.open=true;e.scrollIntoView({block:'center',behavior:'instant'})},id);await p.waitForTimeout(80);
   const r=await p.evaluate(i=>{const e=document.querySelector('#'+i+' .scrub');if(!e)return null;const q=e.getBoundingClientRect();return[q.left+q.width*.5,q.top+q.height*.5]},id);if(!r){console.log(j.name,id,'no reading line');continue}
   await p.mouse.move(r[0],r[1]);await p.waitForTimeout(60);const live=await p.evaluate(i=>[document.querySelector('#'+i+' .plot').classList.contains('live'),document.querySelector('#'+i+' .rd').textContent],id);if(!live[0])console.log(j.name,id,'NOT LIVE');log.push(j.name+' '+id+' '+live[1]);await settle(p);await snap(id);await p.mouse.move(1,1)}
  if(j.kind==='tabs')for(const [n,s] of [['today','#today'],['list','#list'],['market','#market'],['deep','.deep'],['foot','.foot']]){
   const y=await p.evaluate(s=>{const r=document.querySelector(s).getBoundingClientRect();return r.top+scrollY+Math.min(600,r.height/2)-innerHeight*.4},s);await go(p,Math.max(0,y-400));await p.waitForTimeout(60);await go(p,y);await p.waitForTimeout(420);await settle(p);await snap(n+'_down');await go(p,y-60);await p.waitForTimeout(420);await settle(p);await snap(n+'_up');
   log.push(j.name+' '+n+' '+await p.evaluate(()=>[document.querySelector('.stops').dataset.on,document.querySelector('.bar').dataset.on,document.querySelector('.stops a[aria-current]')?.textContent].join(' ')))}
  if(j.kind==='menu'){const m=await p.$('.menu-btn');if(m&&await m.isVisible())await m.click();await p.waitForTimeout(200);await snap();await p.evaluate(()=>{const s=document.querySelector('.menu a:nth-of-type(1)');});await p.click('.menu li:nth-child(4) a');await p.waitForTimeout(100);await snap('said')}
  if(j.kind==='focus')for(let i=0;i<34;i++){await p.keyboard.press('Tab');await settle(p);await p.waitForTimeout(30);if(i<12||i%3===0)await snap(String(i).padStart(2,'0'))}
  if(j.kind==='hover')for(const s of ['.seg label:nth-child(2)','.stops a:nth-child(2)','.on-link','.chips label:nth-child(2)','.btn','.figs','.row:not(.hd)','.out a','.asof a']){const e=await p.evaluateHandle(s=>[...document.querySelectorAll(s)].find(x=>x.checkVisibility()),s),q=e.asElement();if(!q)continue;await q.scrollIntoViewIfNeeded();await p.waitForTimeout(300);try{await q.hover({force:true})}catch{console.log(j.name,s,"no hover");continue}await settle(p);await snap(s.replace(/[^a-z0-9]+/g,'-'))}
  await c.close()}
 fs.writeFileSync(path.join(out,`log_${part}.txt`),log.join('\n')+'\n');console.log('part',part,'jobs',mine.length,((Date.now()-t0)/1000).toFixed(0)+'s');await b.close()})();
