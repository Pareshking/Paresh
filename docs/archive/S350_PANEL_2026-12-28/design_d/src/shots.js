// The pictures for the panel, as in version 2: today on three lists, each other day on one; top of the page and the whole page. The preview strip is hidden.
const {chromium}=require('playwright');const path=require('path'),fs=require('fs');
(async()=>{const b=await chromium.launch(),f='file://'+path.join(__dirname,'..','dashboard.html'),out=path.join(__dirname,'..','shots');fs.mkdirSync(out,{recursive:true});
const V=[['today','total_market'],['today','nifty_1000'],['today','smaller_companies'],['evening','total_market'],['buying','total_market'],['badweek','total_market'],['late','total_market'],['missing','total_market']];
for(const [n,w,h] of [['desktop',1440,900],['phone',390,844]])for(const [d,l] of V){const phone=n==='phone',c=await b.newContext({viewport:{width:w,height:h},deviceScaleFactor:phone?2:1.5,colorScheme:'light',reducedMotion:'reduce',isMobile:phone,hasTouch:phone}),p=await c.newPage();
 p.on('console',m=>m.type()==='error'&&console.log('ERR',m.text()));p.on('pageerror',e=>console.log('PAGEERR',e.message));await p.goto(`${f}?day=${d}&list=${l}&strip=0`);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
 await p.screenshot({path:path.join(out,`${n}_${d}_${l}_top.png`)});await p.addStyleTag({content:phone?'.stops{position:absolute!important;inset-block:auto 0!important}body{position:relative}':'.bar,.txt{position:static!important}'});await p.waitForTimeout(250);
 await p.screenshot({path:path.join(out,`${n}_${d}_${l}.png`),fullPage:true});console.log(n,d,l,await p.evaluate(()=>[document.documentElement.scrollWidth,document.documentElement.scrollHeight]));await c.close()}
await b.close()})();
