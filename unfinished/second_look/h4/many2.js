// many.js server listfile outdir [w]
const {chromium}=require('playwright'),fs=require('fs');const [,,B,list,out,W]=process.argv;
(async()=>{const w=+(W||1440);const b=await chromium.launch();
for(const l of fs.readFileSync(list,'utf8').split('\n')){const t=l.split('\t')[0].trim();if(!t||fs.existsSync(`${out}/${t}.json`))continue;
 const c=await b.newContext({viewport:{width:w,height:900}}),g=await c.newPage(),errs=[];g.on('pageerror',e=>errs.push(String(e).slice(0,200)));
 const t0=Date.now();try{await g.goto(B+'/stock?stock='+encodeURIComponent(t),{waitUntil:'domcontentloaded'});let f=null;
 for(let i=0;i<240&&!f;i++){await g.waitForTimeout(250);for(const x of g.frames()){try{if(await x.evaluate(()=>!!document.querySelector('#root,main')&&document.body.innerText.length>1200)){f=x}}catch{}}}
 const ok=!!f;f=f||g.mainFrame();await g.waitForTimeout(1000);
 await f.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));await g.waitForTimeout(400);
 fs.writeFileSync(`${out}/${t}.txt`,await f.evaluate(()=>document.body.innerText));fs.writeFileSync(`${out}/${t}.json`,JSON.stringify(await g.evaluate(()=>window.__newlook.S.at.data)||null));
 console.log(t,ok?'ok':'NOTDRAWN',((Date.now()-t0)/1000).toFixed(1),errs.length,errs[0]||'');}catch(e){console.log(t,'ERR',String(e).slice(0,200))}
 await c.close()}
await b.close()})();
