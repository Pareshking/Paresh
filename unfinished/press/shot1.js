const L=require('./lib.js');(async()=>{const b=await L.chromium.launch();const x=await L.open(b,'backtest',390);await x.p.screenshot({path:'pics/join_bt_390.png'});
const t=await x.f.evaluate(()=>document.body.innerText.replace(/[ \t]+/g,' '));for(const w of ['rules from Jan','Five of ten','The last fall','since 2010 stand','23.5%']){const i=t.indexOf(w);console.log('==',w,i<0?'NOT THERE':t.slice(Math.max(0,i-160),i+260).replace(/\n/g,' / '))}
console.log(x.p.said);await b.close()})()
