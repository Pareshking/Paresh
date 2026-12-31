// node press_under.js : the choices under the price picture stand still when pressed: their place on the page and on the screen, for every company, span and choice, at 320, 390 and 1280
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();let n=0,bad=0;
for(const w of (process.argv[2]||'320,390,1280').split(',').map(Number)){const ph=w<600,c=await b.newContext({viewport:{width:w,height:844},isMobile:ph,hasTouch:ph,reducedMotion:'reduce'}),p=await c.newPage();p.on('pageerror',e=>{bad++;console.log('ERR',e.message)});
 for(const co of (process.argv[3]||'SAILIFE,ITC,RATNAVEER,KOTAKBANK,YOUNG,renamed,new,left,limited,unclear,unranked,noprice,missing').split(',')){await p.goto('file://'+__dirname+'/../stock.html'+(/^[a-z]/.test(co)?'?state=':'?co=')+co);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(350);
  const spans=await p.evaluate(()=>[...document.querySelectorAll('[name=span]')].filter(e=>!e.parentElement.hidden).map(e=>e.value));
  for(const s of spans){await p.evaluate(s=>{document.querySelector(`[name=span][value="${s}"]`).click()},s);await p.waitForTimeout(60);await p.evaluate(()=>document.querySelector('.over').scrollIntoView({block:'center',behavior:'instant'}));await p.waitForTimeout(40);
   const at=()=>p.evaluate(()=>{const r=document.querySelector('.over').getBoundingClientRect();return[r.top+scrollY,r.top]});let a=await at();
   for(const v of ['fifty','market','traded','none']){if(await p.evaluate(v=>document.querySelector(`[name=over][value=${v}]`).parentElement.hidden,v))continue;await p.evaluate(v=>document.querySelector(`[name=over][value=${v}]`).click(),v);await p.waitForTimeout(60);const q=await at();n++;const d=Math.max(Math.abs(q[0]-a[0]),Math.abs(q[1]-a[1]));if(d>.6){bad++;console.log(w,co,s,v,'moved',d.toFixed(1))}a=q}}}
 await c.close()}
console.log('presses',n,'moved',bad);await b.close()})();
