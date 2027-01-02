// all words of each page with every fold open. SITE=... node words.js OUTDIR WIDTH page page ...
const L=require('./lib.js');(async()=>{const [D,W,...P]=process.argv.slice(2);const b=await L.chromium.launch();
for(const pg of P){const t0=Date.now();try{const x=await L.open(b,pg,+W);await L.folds(x.f);await x.p.waitForTimeout(700);
const t=await x.f.evaluate(()=>document.body.innerText.replace(/[ \t]+/g,' ').replace(/\n+/g,'\n'));L.fs.writeFileSync(D+'/'+pg.replace(/\W+/g,'_')+'.txt',t);console.log(pg,t.length,Date.now()-t0,'ms');await x.c?.close?.()}catch(e){console.log(pg,'ERR',String(e).slice(0,120))}}await b.close()})()
