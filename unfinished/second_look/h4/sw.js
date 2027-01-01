// sw.js <server> <w> <out> <tickers,comma> [pics]: overlaps of words in pictures, script errors, all words
const {chromium}=require('playwright'),fs=require('fs');const [,,B,W,out,list,pics]=process.argv;
(async()=>{const w=+W,b=await chromium.launch();
for(const t of list.split(',')){const c=await b.newContext({viewport:{width:w,height:w<600?844:900},isMobile:w<600,hasTouch:w<600}),g=await c.newPage(),errs=[];g.on('pageerror',e=>errs.push(String(e).slice(0,200)));
 const t0=Date.now();try{await g.goto(B+'/stock?stock='+encodeURIComponent(t),{waitUntil:'domcontentloaded'});let f=null;
 for(let i=0;i<480&&!f;i++){await g.waitForTimeout(250);for(const x of g.frames()){try{if(await x.evaluate(()=>!!document.querySelector('#root,main')&&document.body.innerText.length>1200)){f=x}}catch{}}}
 const ok=!!f;f=f||g.mainFrame();await g.waitForTimeout(1000);
 await f.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));await g.waitForTimeout(700);
 const r=await f.evaluate(()=>{const out=[],bx=e=>e.getBoundingClientRect();
  const all=[...document.querySelectorAll('svg text')].filter(e=>bx(e).width>1).map(e=>[e,bx(e)]);
  for(let i=0;i<all.length;i++)for(let j=i+1;j<all.length;j++){const a=all[i][1],b=all[j][1],x=Math.min(a.right,b.right)-Math.max(a.left,b.left),y=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);if(x>2&&y>5)out.push(`${(all[i][0].closest('figure,.viz,[id]')||{}).id||''}: "${all[i][0].textContent}" / "${all[j][0].textContent}" ${x.toFixed(0)}x${y.toFixed(0)}`)}
  for(const [e,a] of all)if(a.right>innerWidth+1||a.left<-1)out.push('edge: '+e.textContent+' '+a.left.toFixed(0)+'..'+a.right.toFixed(0));
  return{out,sw:document.documentElement.scrollWidth-innerWidth}});
 fs.writeFileSync(`${out}/${t}_${w}.txt`,await f.evaluate(()=>document.body.innerText));
 console.log(t,w,ok?'ok':'NOTDRAWN',((Date.now()-t0)/1000).toFixed(1),'sideways',r.sw,'errors',errs.length,errs[0]||'',r.out.length?'\n   '+[...new Set(r.out)].slice(0,8).join('\n   '):'');
 if(pics)for(const q of pics.split(',')){const e=await f.$(q);if(e&&await e.isVisible()){await e.scrollIntoViewIfNeeded();await e.screenshot({path:`${out}/${t}_${w}_${q.replace(/\W/g,'')}.png`}).catch(()=>{})}}
 }catch(e){console.log(t,'ERR',String(e).slice(0,200))}
 await c.close()}
await b.close()})();
