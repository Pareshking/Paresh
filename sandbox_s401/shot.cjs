// node shot.cjs <url|file> <out prefix> <width> [light|dark] [open] [dsf]
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [u,out,w,sch='light',open='',d='1']=process.argv.slice(2);const W=+w;
const b=await chromium.launch();const c=await b.newContext({viewport:{width:W,height:W<600?844:900},colorScheme:sch,isMobile:W<600,hasTouch:W<600,deviceScaleFactor:+d,reducedMotion:'reduce'});
const p=await c.newPage();p.on('pageerror',e=>console.log('ERR',e.message.slice(0,200)));
await p.goto(u);const live=u.startsWith('http');
if(live){await p.waitForFunction(()=>performance.getEntriesByName('newlook-whole').length>0,undefined,{timeout:170000});await p.waitForFunction(()=>!document.querySelector('#ld-line')||document.querySelector('#ld-line').hidden,undefined,{timeout:60000}).catch(()=>console.log('still loading'));}
await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(800);
if(open==='open'){for(let i=0;i<4;i++){await p.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));await p.waitForTimeout(700);}}
if(process.argv[8]){console.log(await p.evaluate(process.argv[8]));await p.waitForTimeout(1500);}const H=await p.evaluate(()=>document.documentElement.scrollHeight);const P=1700;let n=0;
for(let y=0;y<H;y+=P){await p.screenshot({path:`${out}_${String(n).padStart(2,'0')}.png`,fullPage:true,clip:{x:0,y,width:W,height:Math.min(P,H-y)}});n++;}
console.log(out,W,sch,'height',H,'pieces',n,'overflow',await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth));await b.close();})().catch(e=>{console.log('FAIL',e.message.slice(0,300));process.exit(1)});
