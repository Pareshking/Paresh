// every phone screen as the reader sees it: node screens.js <outdir> [w=390] [list] [day] [dark|light] [until=selector] [open] ; one PNG a screen at 2x
const {chromium}=require('playwright'),path=require('path'),fs=require('fs');
(async()=>{const [out,w='390',l='total_market',d='today',dk='light',until='',open='']=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});const b=await chromium.launch(),c=await b.newContext({viewport:{width:+w,height:844},deviceScaleFactor:2,isMobile:true,hasTouch:true,colorScheme:dk==='dark'?'dark':'light',reducedMotion:'reduce'}),p=await c.newPage();
p.on('pageerror',e=>console.log('PAGEERR',e.stack.slice(0,500)));p.on('console',m=>['error','warning'].includes(m.type())&&console.log('CON',m.text().slice(0,300)));
await p.goto('file://'+(process.env.FILE||path.join(__dirname,'..','dashboard.html'))+`?day=${d}&list=${l}&strip=0`);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
if(open){await p.evaluate(()=>document.querySelectorAll('details').forEach(x=>x.open=true));await p.waitForTimeout(400)}
const [H,W,E]=await p.evaluate(u=>{const e=u&&document.querySelector(u);return[document.documentElement.scrollHeight,document.documentElement.scrollWidth,e?e.getBoundingClientRect().bottom+scrollY:0]},until);console.log(w,d,l,dk,'height',H,'width',W,'until',Math.round(E));
let y=0,i=1;const end=E||H;for(;y<end;){await p.evaluate(y=>scrollTo({top:y,behavior:'instant'}),y);await p.waitForTimeout(90);await p.screenshot({path:path.join(out,String(i).padStart(2,'0')+'.png')});i++;if(y+844>=H)break;y+=i===2?740:740}
await b.close()})();
