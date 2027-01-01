// shot.js <address> <w> <prefix> [night=1] sel1 sel2 ... : pictures of parts, folds opened
const {chromium}=require('playwright');const [,,addr,w0,pre,...R]=process.argv,night=R.includes('night=1'),sels=R.filter(x=>x!=='night=1'),w=+w0;
(async()=>{const b=await chromium.launch(),c=await b.newContext({viewport:{width:w,height:w<600?844:900},isMobile:w<600,hasTouch:w<600,colorScheme:night?'dark':'light'}),g=await c.newPage();
g.on('pageerror',e=>console.log('PAGEERROR',String(e).slice(0,200)));
await g.goto('http://127.0.0.1:8643'+addr,{waitUntil:'domcontentloaded'});let f=null;
for(let i=0;i<360&&!f;i++){await g.waitForTimeout(250);for(const x of g.frames()){try{if(await x.evaluate(()=>!!document.querySelector('#root,main')&&document.body.innerText.length>1200)){f=x}}catch{}}}
await g.waitForTimeout(1500);
for(const s of sels){const h=await f.evaluateHandle(s=>{let e=document.querySelector(s);for(let d=e&&e.closest('details');d;d=d.parentElement.closest('details'))d.open=true;return e},s);await g.waitForTimeout(500);const e=h.asElement();if(!e){console.log('none',s);continue}
 await e.scrollIntoViewIfNeeded();await g.waitForTimeout(400);const n=pre+'_'+s.replace(/[^a-z0-9]/gi,'')+'_'+w+(night?'n':'')+'.png';await e.screenshot({path:'/tmp/claude-0/s/023438141657/scratchpad/audit2/k3/'+n});console.log(n)}
await b.close()})().catch(e=>{console.error(e);process.exit(1)});
