// node views.js <out folder> <width> <scale> <light|dark> <view ...>: the first screen (and with FULL=1 the page) of each address
const {chromium}=require('playwright'),path=require('path');(async()=>{const [,,out,W,sc,cs,...V]=process.argv,w=+W,b=await chromium.launch();
for(const v of V){const c=await b.newContext({viewport:{width:w,height:w<700?844:900},deviceScaleFactor:+sc,colorScheme:cs,reducedMotion:'reduce'}),p=await c.newPage();p.on('pageerror',e=>console.log(v,'ERR',e.stack.slice(0,300)));
await p.goto('file://'+path.join(__dirname,'../portfolio.html')+(v==='today'?'':'?'+v));await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(350);
console.log(v,w,cs,await p.evaluate(()=>[document.documentElement.scrollHeight,document.documentElement.scrollWidth,document.querySelector('#c-strip .plot')?.getBoundingClientRect().bottom|0]));
if(process.env.AT){await p.evaluate(s=>document.querySelector(s)?.scrollIntoView(),process.env.AT);await p.waitForTimeout(150)}
await p.screenshot({path:path.join(out,`${process.env.NAME||(w<700?'phone':'computer')}_${v.replace(/.*=/,'')}${cs==='dark'?'_night':''}.png`),fullPage:!!process.env.FULL});await c.close()}await b.close()})();
