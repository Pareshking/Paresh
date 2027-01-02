const {chromium,open,frame,folds,look}=require('./lib.js');
(async()=>{const b=await chromium.launch();const out='/tmp/claude-0/s/023438141657/scratchpad/n500/shots461';require('fs').mkdirSync(out,{recursive:true});
for(const s of process.argv.slice(3)){for(const W of [process.argv[2]==='p'?390:1280]){const t=Date.now();try{const r=await open(b,'stock?stock='+s,W);const p=r.p,f=r.f;const l=await look(f);
const tx=await f.evaluate(()=>document.querySelector('main').innerText);const m=tx.match(/The whole company costs[^.]*\./);
console.log(s,W,Date.now()-t,'faults',JSON.stringify(l.faults).slice(0,300),m&&m[0]);
console.log('   ',(tx.match(/[^\n]*(crore shares|times a year|main owners|family that controls|parent company)[^\n]*/g)||[]).slice(0,7).join('\n    '));
await p.screenshot({path:`${out}/${s}_${W}.png`});await p.context().close()}catch(e){console.log(s,W,'ERR',String(e).slice(0,300))}}}
await b.close()})()
