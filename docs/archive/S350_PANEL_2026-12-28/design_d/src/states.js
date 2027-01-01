// first phone screen of every day and list side by side, or one selector: node states.js out.png <w> [dark|light] [sel] [list,list] [day,day] ; ACT='tap:<selector>' acts first
const {chromium}=require('playwright'),path=require('path');
(async()=>{const [out,w='390',dk='light',sel='',ls='total_market',ds='today,evening,buying,badweek,late,missing,nomonth,nolist']=process.argv.slice(2),b=await chromium.launch(),im=[];let i=0;
for(const l of ls.split(','))for(const d of ds.split(',')){const c=await b.newContext({viewport:{width:+w,height:+w<600?844:900},deviceScaleFactor:+w<600?2:1,isMobile:+w<600,hasTouch:+w<600,colorScheme:dk,reducedMotion:'reduce'}),p=await c.newPage();p.on('pageerror',e=>console.log('PAGEERR',d,l,e.stack.slice(0,400)));
 await p.goto('file://'+(process.env.FILE||path.join(__dirname,'..','dashboard.html'))+`?day=${d}&list=${l}&strip=0`);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(250);
 for(const a of (process.env.ACT||'').split(';').filter(Boolean)){const [k,s]=[a.slice(0,3),a.slice(4)];if(k==='tap')await p.locator(s).first().click({timeout:4000});if(k==='all')await p.evaluate(s=>document.querySelectorAll(s).forEach(e=>e.open!==undefined?e.open=true:e.click()),s);if(k==='rem')await p.evaluate(s=>document.querySelectorAll(s).forEach(e=>e.remove()),s);await p.waitForTimeout(400)}
 const f=path.join(__dirname,'tmp',`st_${i++}.png`);if(sel){await p.addStyleTag({content:'.stops,.bar{position:static!important}'});await (await p.$(sel)).screenshot({path:f})}else await p.screenshot({path:f});im.push(f);await c.close()}
await b.close();require('child_process').execFileSync('python3',['-c',`
import sys
from PIL import Image
m=[Image.open(f).convert('RGB') for f in sys.argv[2:]]
s=float(${process.env.S||.6})
m=[q.resize((int(q.width*s),int(q.height*s)),Image.LANCZOS) for q in m]
n=int(${process.env.N||4});rows=[m[i:i+n] for i in range(0,len(m),n)]
W=max(sum(q.width+14 for q in r) for r in rows);H=sum(max(q.height for q in r)+14 for r in rows)
o=Image.new('RGB',(W,H),'#c33');y=0
for r in rows:
  x=0
  for q in r:o.paste(q,(x,y));x+=q.width+14
  y+=max(q.height for q in r)+14
o.save(sys.argv[1]);print(o.size)`,out,...im],{stdio:'inherit'})})();
