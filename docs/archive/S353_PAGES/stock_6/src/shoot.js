// node shoot.js 1|2|3|4 : ../shots/ . 1 Sai Life on a computer, 2 on a phone, 3 first screens and changed parts of ITC and Ratnaveer, 4 the bank and the young share, and one by night
const {chromium}=require('playwright'),S=__dirname+'/../shots/';(async()=>{const b=await chromium.launch(),only=process.argv[2];
const go=async(w,q,name,o={})=>{const ph=w<600,h=ph?844:900,c=await b.newContext({viewport:{width:w,height:h},isMobile:ph,hasTouch:ph,deviceScaleFactor:ph?2:1.5,colorScheme:o.night?'dark':'light',reducedMotion:'reduce'}),p=await c.newPage();await p.goto('file://'+__dirname+'/../stock.html?'+q);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(250);
 if(o.part){await p.addStyleTag({content:'.stops{display:none!important}.bar{position:static!important}'});for(const [s,n] of o.part)await p.locator(s).first().screenshot({path:`${S}${name}_${n}.png`})}
 else{const H=await p.evaluate(()=>document.documentElement.scrollHeight),st=h-(ph?70:90);let k=1;for(let y=0;y<H-120&&k<=(o.max||99);y+=st,k++){await p.evaluate(y=>scrollTo({top:y,behavior:'instant'}),y);await p.waitForTimeout(80);await p.screenshot({path:`${S}${name}_${String(k).padStart(2,'0')}.png`})}}
 await c.close()};
if(only==='1')await go(1440,'co=SAILIFE','computer');
if(only==='2')await go(390,'co=SAILIFE','phone');
if(only==='3')for(const [q,n,parts] of [['co=ITC','itc',[['#c-life','price'],['#own','place'],['#paid','paid'],['#owners','owners']]],['co=RATNAVEER','ratnaveer',[['#c-life','price'],['#own','place'],['#result','result'],['#paid','paid'],['#owners','owners']]]]){await go(1440,q,'computer_'+n,{max:1});await go(390,q,'phone_'+n,{max:1});await go(390,q,'phone_'+n,{part:parts})}
if(only==='4'){for(const [q,n,parts] of [['state=bank','bank',[['#result','result'],['#paid','paid'],['#money','money']]],['state=young','young',[['#own','place'],['#result','result'],['#paid','paid'],['#money','money']]]]){await go(1440,q,'computer_'+n,{max:1});await go(390,q,'phone_'+n,{max:1});await go(390,q,'phone_'+n,{part:parts})}
 await go(1440,'co=SAILIFE','night_computer',{max:2,night:1});await go(390,'co=SAILIFE','night_phone',{max:2,night:1})}
await b.close()})();
