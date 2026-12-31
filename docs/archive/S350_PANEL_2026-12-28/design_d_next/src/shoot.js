// pictures of the page: node shoot.js <width> <day> <list> [dark] [out]
const {chromium}=require('playwright'),path=require('path');
(async()=>{const [w,d,l,dk,out]=process.argv.slice(2),b=await chromium.launch(),c=await b.newContext({viewport:{width:+w,height:+w<600?844:900},deviceScaleFactor:+w<600?2:1,colorScheme:dk==='dark'?'dark':'light',reducedMotion:'reduce'}),p=await c.newPage();
p.on('pageerror',e=>console.log('PAGEERR',e.stack.slice(0,400)));p.on('console',m=>m.type()==='error'&&console.log('CON',m.text().slice(0,300)));
await p.goto('file://'+path.join(__dirname,'..','dashboard.html')+`?day=${d}&list=${l}`);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
const h=await p.evaluate(()=>[document.documentElement.scrollHeight,document.documentElement.scrollWidth]);console.log(w,d,l,h);
if(+w<1200)await p.addStyleTag({content:'.stops{position:absolute!important;inset-block-start:calc('+844+'px - 4rem)!important;inset-block-end:auto!important}'});else await p.addStyleTag({content:'.bar,.txt{position:static!important}'});
await p.screenshot({path:out||path.join(__dirname,'tmp',`${w}_${d}_${l}${dk==='dark'?'_dark':''}.png`),fullPage:true});await b.close()})();
