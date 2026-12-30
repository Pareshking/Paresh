// node folds.js W [q] [scheme]: one picture per opened fold, pasted into sheets at ../tmp/f<W>_n.png
const {chromium}=require('/opt/node-tools/node_modules/playwright'),path=require('path');
(async()=>{const W=+process.argv[2]||1440,b=await chromium.launch(),p=await b.newPage({viewport:{width:W,height:900},deviceScaleFactor:W<700?1.6:1.05,colorScheme:process.argv[3]||'light',reducedMotion:'reduce'});
p.on('pageerror',e=>console.log('ERR',e.stack.slice(0,300)));
await p.goto('file://'+path.join(__dirname,'../market.html')+(process.argv[2+0]?'':''));await p.evaluate(()=>document.fonts.ready);await p.evaluate(()=>{document.querySelectorAll('.ask').forEach(d=>d.open=true);document.querySelector('#bar').style.display='none'});await p.waitForTimeout(500);
const A=await p.$$('.ask');let i=0;for(const a of A){i++;await a.screenshot({path:path.join(__dirname,`../tmp/fold${W}_${String(i).padStart(2,'0')}.png`)})}console.log(A.length);await b.close()})();
