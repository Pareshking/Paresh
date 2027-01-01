// node snap.js QUERY WIDTH out [open] [dark] : the full page as one picture
const {chromium}=require('playwright');(async()=>{const [,,q,W0,out,...o]=process.argv,w=+W0,b=await chromium.launch(),c=await b.newContext({viewport:{width:w,height:w<600?844:900},isMobile:w<600,hasTouch:w<600,deviceScaleFactor:w<600?1.5:1,reducedMotion:'reduce',colorScheme:o.includes('dark')?'dark':'light'}),p=await c.newPage();
p.on('pageerror',e=>console.log('ERR',e.message,(e.stack||'').split('\n')[1]));p.on('console',m=>m.type()==='error'&&console.log('LOG',m.text()));
await p.goto('file://'+__dirname+'/../stock.html?'+q);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
if(o.includes('open'))await p.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));
console.log(q,w,await p.evaluate(()=>[document.documentElement.scrollHeight,document.documentElement.scrollWidth].join(' x ')));
await p.addStyleTag({content:'.stops{display:none!important}.bar{position:static!important}'});await p.waitForTimeout(100);await p.screenshot({path:out+'.png',fullPage:true});await b.close()})();
