// a page as a reader sees it, cut in pieces from top to bottom. SITE=... node slices.js OUTDIR WIDTH page [open] : open = every fold open
const L=require('./lib.js'),fs=require('fs');(async()=>{const[D,W,pg,op]=process.argv.slice(2);fs.mkdirSync(D,{recursive:true});const b=await L.chromium.launch();const x=await L.open(b,pg,+W);if(op==='open')await L.folds(x.f);await x.p.waitForTimeout(800);
const H=+W<700?844:900,step=H-110,h=await x.f.evaluate(()=>document.documentElement.scrollHeight);let n=0;for(let y=0;y<h;y+=step){await x.f.evaluate(y=>scrollTo({top:y,behavior:'instant'}),y);await x.p.waitForTimeout(160);await x.p.screenshot({path:`${D}/${pg.replace(/\W+/g,'_')}_${W}_${String(n++).padStart(2,'0')}.png`})}
console.log(pg,W,'height',h,'pieces',n);await b.close()})();
