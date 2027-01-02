// the site as a visitor sees it, inside its real host's page.  node eye.js PAGE SIZE NAME STEP STEP ...
// PAGE  dashboard actions screener portfolio market indices sectors watchlist backtest data guide  or  stock?stock=TCS  (a # part or ?question may follow)
// SIZE  phone (390 x 844), small (360 x 740), desk (1440 x 900); add -dark for a dark screen
// STEPS, done in order:
//   all            scrolls through the page and saves it as pictures of three screens side by side
//   shot           saves the screen as it stands
//   press:WORDS    presses the first visible thing with these words (a part of them is enough);  press:WORDS@2 the second one
//   css:SELECTOR   presses the first visible match
//   type:WORDS     types into the field that has the focus;  key:Enter
//   find:WORDS     scrolls to the first visible place with these words
//   back, forward, reload     the browser's own buttons
//   wait:SECONDS   open   (opens every fold)   words (prints all words on the page)   where (prints the address)   time (prints how long the page took)
const {real,chromium,H}=require('./host.js');const fs=require('fs');const {execFileSync}=require('child_process');
(async()=>{const [PAGE,SIZE='phone',NAME='x',...STEPS]=process.argv.slice(2);const b=await chromium.launch();const V={phone:[390,844],small:[360,740],desk:[1440,900]}[SIZE.replace('-dark','')];
const mob=!/desk/.test(SIZE);const{c,p}=await real(b,'http://127.0.0.1:8660','',{viewport:{width:V[0],height:V[1]},deviceScaleFactor:1,isMobile:mob,hasTouch:mob,colorScheme:/dark/.test(SIZE)?'dark':'light'});const fr=p.fr,D=__dirname+'/shots/';
const t0=Date.now();let stood=0;const drawn=async()=>{let last='',same=0;for(let i=0;i<300;i++){const k=await fr().evaluate(()=>{const m=document.querySelector('main');return m&&m.innerText.length>800?document.documentElement.scrollHeight+' '+document.querySelectorAll('button,a,input,summary').length:''}).catch(()=>'');if(k&&k===last){if(++same>3)return 1}else{same=0;stood=Date.now()}last=k;await p.waitForTimeout(250)}return 0};
await p.goto(H+'/'+PAGE,{waitUntil:'domcontentloaded',timeout:60000});if(!await drawn())console.log('NOT DRAWN after 75 s:',await fr().evaluate(()=>document.body.innerText.slice(0,300)).catch(e=>e.message));const took=((stood-t0)/1000).toFixed(1);await p.waitForTimeout(1200);let n=0;
const shot=async()=>{const f=D+NAME+'_'+String(++n).padStart(2,'0')+'.png';await p.screenshot({path:f});console.log('picture',f)};
for(const s of STEPS){const[k,...r]=s.split(':'),v=r.join(':');try{
 if(k==='shot')await shot();
 else if(k==='all'){const h=await fr().evaluate(()=>{scrollTo(0,0);return document.documentElement.scrollHeight}),T=[];let y=0;await p.waitForTimeout(300);while(y<h&&T.length<90){await fr().evaluate(y=>scrollTo(0,y),y);await p.waitForTimeout(120);const f=D+'.t'+process.pid+'_'+T.length+'.png';await p.screenshot({path:f});T.push(f);y+=V[1]-110}
  const out=execFileSync(process.env.PY,['-c',`import sys
from PIL import Image
out,k,*fs=sys.argv[1:];k=int(k);I=[Image.open(f) for f in fs]
for i in range(0,len(I),k):
    q=I[i:i+k];o=Image.new('RGB',(sum(x.width for x in q)+12*(len(q)-1),q[0].height),'#888');x=0
    for a in q:o.paste(a,(x,0));x+=a.width+12
    n='%s_all_%02d.png'%(out,i//k+1);o.save(n);print('picture',n)`,D+NAME,mob?'3':'1',...T]).toString();T.forEach(f=>fs.unlinkSync(f));console.log(out.trim())}
 else if(k==='press'||k==='find'){let[w,i]=v.split('@');i=+(i||1);const q=await fr().evaluateHandle(([w,i,k])=>{const on=e=>e.checkVisibility&&e.checkVisibility({visibilityProperty:true})&&e.getBoundingClientRect().width>1;const a=[...document.querySelectorAll(k==='find'?'body *':'a,button,summary,label,[role=button],[role=tab],select,input,tr,[tabindex]')].filter(e=>on(e)&&((e.innerText||e.getAttribute('aria-label')||e.value||'')+' '+(e.getAttribute('aria-label')||'')).replace(/\s+/g,' ').toLowerCase().includes(w.toLowerCase()));const d=a.filter(e=>!a.some(z=>z!==e&&e.contains(z)));return d[i-1]||null},[w,i,k]);const e=q.asElement();if(!e){console.log('no such words:',v);continue}
  await e.evaluate(e=>e.scrollIntoView({block:'center'}));await p.waitForTimeout(350);if(k==='press'){await(mob?e.tap({timeout:4000}):e.click({timeout:4000}));await p.waitForTimeout(1800);await drawn()}}
 else if(k==='css'){const L=fr().locator(v),i=await L.evaluateAll(a=>a.findIndex(x=>x.checkVisibility()));await L.nth(i).evaluate(x=>x.scrollIntoView({block:'center'}));await(mob?L.nth(i).tap({timeout:4000}):L.nth(i).click({timeout:4000}));await p.waitForTimeout(1500)}
 else if(k==='type')await p.keyboard.type(v,{delay:60}),await p.waitForTimeout(900);else if(k==='key')await p.keyboard.press(v),await p.waitForTimeout(1500);
 else if(k==='back'||k==='forward'){await p.evaluate(k=>history[k](),k);await p.waitForTimeout(2500);await drawn()}
 else if(k==='reload'){await p.reload({waitUntil:'domcontentloaded'});await drawn();await p.waitForTimeout(1200)}
 else if(k==='wait')await p.waitForTimeout(1000*v);else if(k==='open')await fr().evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true)),await p.waitForTimeout(1200);
 else if(k==='words')console.log(await fr().evaluate(()=>document.body.innerText.replace(/\n{2,}/g,'\n')));
 else if(k==='where')console.log('address',p.url().replace(H,''));else if(k==='time')console.log('the page stood after',took,'s');
 else console.log('unknown step',s)}catch(e){console.log('step',s,'failed:',e.message.split('\n')[0].slice(0,200))}}
await b.close()})().catch(e=>{console.log('ERR',e.message.slice(0,300));process.exit(1)});
