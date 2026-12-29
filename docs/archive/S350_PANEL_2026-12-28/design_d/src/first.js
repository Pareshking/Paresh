// What fits on the first phone screen, measured without the preview strip: node first.js [width] [height]
const {chromium}=require('playwright');const path=require('path');
(async()=>{const b=await chromium.launch();const f='file://'+path.join(__dirname,'..','dashboard.html');
for(const d of ['today','evening','buying','badweek','late','missing','nomonth','fall6'])for(const l of ['total_market','nifty_1000','smaller_companies']){
 const c=await b.newContext({viewport:{width:+(process.argv[2]||390),height:+(process.argv[3]||844)},isMobile:true,hasTouch:true});const p=await c.newPage();p.on('pageerror',e=>console.log(d,l,e.message));
 await p.goto(`${f}?day=${d}&list=${l}&strip=0`);await p.waitForTimeout(250);
 const r=await p.evaluate(()=>{const bot=s=>{const e=document.querySelector(s);return e&&e.getClientRects().length&&(e.textContent.trim()||e.querySelector('svg'))?Math.round(e.getBoundingClientRect().bottom):null};return{bar:Math.round(document.querySelector('.stops').getBoundingClientRect().top),h1:bot('#h1'),box:bot('.box'),figures:bot('.score table'),days:bot('#days'),fall:bot('.rule4'),page:document.documentElement.scrollHeight}});
 console.log(r.days<=r.bar?'fits  ':'below ',d.padEnd(8),l.padEnd(17),JSON.stringify(r));await c.close()}
await b.close()})();
