// _k5_shot.js <server> <code> <w> <day|night> <outprefix> selector[:name] ... : pictures of parts of a stock page, folds open; js=FILE runs in the frame and prints
const {chromium}=require('playwright'),fs=require('fs');const [,,B,code,W,N,OUT,...sel]=process.argv,w=+W;
(async()=>{const b=await chromium.launch(),c=await b.newContext({viewport:{width:w,height:w<600?844:900},deviceScaleFactor:1,isMobile:w<600,hasTouch:w<600,colorScheme:N==='night'?'dark':'light'}),g=await c.newPage();g.on('pageerror',e=>console.log('PAGEERROR',String(e).slice(0,300)));
for(const cd of code.split(',')){await g.goto(B+'/stock?stock='+encodeURIComponent(cd),{waitUntil:'domcontentloaded'});let f=null;
let still=0;for(let i=0;i<480&&still<6;i++){await g.waitForTimeout(250);let n=null;for(const x of g.frames()){try{if(await x.evaluate(()=>!!document.querySelector('#h1')?.innerText&&!!document.querySelector('#c-life svg, #ruled.none')))n=x}catch{}}still=n&&n===f?still+1:0;f=n}
await g.waitForTimeout(900);await f.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));await g.waitForTimeout(500);
for(const s of sel){if(s.startsWith('js=')){console.log(cd,JSON.stringify(await f.evaluate('(async()=>{'+fs.readFileSync(s.slice(3),'utf8')+'})()')));continue}
 const [q,n]=s.split('::');const e=await f.$(q);if(!e){console.log(cd,q,'none');continue}try{await e.scrollIntoViewIfNeeded({timeout:3000});await g.waitForTimeout(500);const at=`${OUT}_${cd}_${(n||q).replace(/[^\w-]/g,'')}_${w}${N==='night'?'n':''}.png`;await e.screenshot({path:at,timeout:8000});console.log(at)}catch(x){console.log(cd,q,String(x).slice(0,120))}}}
await b.close()})().catch(e=>{console.error(e);process.exit(1)});
