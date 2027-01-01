// node check_far.js [page]: phone. A touch on every fifth share of the two tall pictures, wherever it stands: its answer must be on the screen at once, name the touched share, and nothing may move; scrolled away or touched elsewhere, the line goes back to its place.
const {chromium}=require('playwright'),path=require('path'),FILE=process.argv[2]||path.join(__dirname,'../portfolio.html');
(async()=>{const b=await chromium.launch();let n=0,bad=0;const no=t=>{bad++;console.log('  '+t)};
 for(const [w,h] of [[390,844],[320,700]]){const c=await b.newContext({viewport:{width:w,height:h},isMobile:true,hasTouch:true,deviceScaleFactor:2,reducedMotion:'reduce'}),p=await c.newPage();p.on('pageerror',e=>no('SCRIPT '+e.message));
  await p.goto('file://'+FILE);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);
  for(const id of ['c-who','c-hold']){const N=await p.evaluate(id=>+document.querySelector('#'+id+' input[type=range]').max+1,id);
   for(let i=0;i<N;i+=5)for(const way of [1,-1]){
    /* the touched share stands at two thirds of the screen, reached from above and from below (then the bar is there) */
    const y=await p.evaluate(([id,i,N,way])=>{const s=document.querySelector('#'+id+' svg').getBoundingClientRect(),H=s.height,top=s.top+scrollY;const at=id==='c-hold'?40+(H-46)*(i+.5)/20:i<20?34+(H-30-68)*(i+.5)/39:H-(H-98)*(39-i-.5)/39;const t=top+at-innerHeight*.66;scrollTo(0,t-way*120);return t},[id,i,N,way]);
    await p.waitForTimeout(90);await p.evaluate(y=>scrollTo(0,y),y);await p.waitForTimeout(260);
    const s0=await p.evaluate(id=>[scrollY,document.querySelector('#'+id+' svg').getBoundingClientRect().top,document.documentElement.scrollHeight],id);
    await p.touchscreen.tap(w*.4,h*.66);await p.waitForTimeout(120);
    const r=await p.evaluate(id=>{const f=document.querySelector('#'+id),q=f.querySelector('.rd').getBoundingClientRect(),k=f.querySelector('.cur rect')?.getBoundingClientRect(),bar=document.querySelector('#bar').getBoundingClientRect().bottom;return{s:[scrollY,f.querySelector('svg').getBoundingClientRect().top,document.documentElement.scrollHeight],top:q.top,bot:q.bottom,bar,cur:k?[k.top,k.bottom]:null,say:f.querySelector('.rd b').textContent,val:+f.querySelector('input[type=range]').value}},id);n++;
    if(r.s.some((v,k)=>Math.abs(v-s0[k])>.5))no(`${w} ${id} ${i}: moved ${s0} -> ${r.s}`);
    if(r.top<r.bar-1||r.bot>h)no(`${w} ${id} ${i}: answer not on the screen ${r.top}..${r.bot}, bar ${r.bar}`);
    if(!r.cur||h*.66<r.cur[0]-1||h*.66>r.cur[1]+1)no(`${w} ${id} ${i}: another share is framed, ${r.val} ${r.cur}`);
    if(r.cur&&r.top<r.cur[1]&&r.bot>r.cur[0])no(`${w} ${id} ${i}: the answer lies on the touched share`);
    if(process.env.SHOT&&i===15&&way>0&&w===390)await p.screenshot({path:process.env.SHOT+id+'.png'})}
   await p.evaluate(()=>scrollBy(0,-1400));await p.waitForTimeout(200);n++;if(await p.evaluate(()=>document.querySelectorAll('.rd-far').length))no(`${w} ${id}: the line stays after the share has gone`)}
  await c.close()}
 await b.close();console.log(`${n} touches on the tall pictures, ${bad} faults`);process.exitCode=bad?1:0})();
