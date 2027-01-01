// many.js <server> <outdir> <w> [night] CODE...: each share's whole text with the folds open, its errors, and the widths that matter
const {chromium}=require('playwright'),fs=require('fs');const [,,B,OUT,W,N,...codes]=process.argv,w=+W;
(async()=>{const b=await chromium.launch();fs.mkdirSync(OUT,{recursive:true});
for(const code of codes){const c=await b.newContext({viewport:{width:w,height:w<600?844:900},deviceScaleFactor:1,isMobile:w<600,hasTouch:w<600,colorScheme:N==='night'?'dark':'light'}),g=await c.newPage(),errs=[];
g.on('pageerror',e=>errs.push(String(e).slice(0,200)));g.on('console',m=>{if(m.type()==='error')errs.push('console: '+m.text().slice(0,160))});
await g.goto(B+'/stock?stock='+encodeURIComponent(code),{waitUntil:'domcontentloaded'});let f=null;
let still=0;for(let i=0;i<480&&still<6;i++){await g.waitForTimeout(250);let n=null;for(const x of g.frames()){try{if(await x.evaluate(()=>!!document.querySelector('#h1')?.innerText&&!!document.querySelector('#c-life svg, #ruled.none')))n=x}catch{}}still=n&&n===f?still+1:0;f=n}
await g.waitForTimeout(1200);if(!f){console.log(code,'NOT DRAWN');await c.close();continue}
await f.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));await g.waitForTimeout(700);
for(let y=0;y<12000;y+=700){await f.evaluate(y=>scrollTo(0,y),y);await g.evaluate(y=>{const s=window.__s||(window.__s=[...document.querySelectorAll('*')].filter(e=>e.scrollHeight>e.clientHeight+40&&/auto|scroll/.test(getComputedStyle(e).overflowY)).sort((a,b)=>b.scrollHeight-a.scrollHeight)[0]);if(s)s.scrollTop=y},y);await g.waitForTimeout(25)}
const x=await f.evaluate(()=>document.body.innerText);fs.writeFileSync(`${OUT}/${code}_${w}.txt`,x);
const r=await f.evaluate(()=>({sw:document.documentElement.scrollWidth,iw:innerWidth,bad:/undefined|NaN|\[object|null/.exec(document.body.innerText)?.[0]||''}));console.log(code,x.length,JSON.stringify(r),'errors',errs.length,[...new Set(errs)].slice(0,3).join(' | '));await c.close()}
await b.close()})().catch(e=>{console.error(e);process.exit(1)});
