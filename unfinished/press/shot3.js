const L=require('./lib.js');(async()=>{const b=await L.chromium.launch();const x=await L.open(b,'portfolio',390);await L.folds(x.f);const t=await x.f.evaluate(()=>document.body.innerText.replace(/[ \t]+/g,' '));
for(const w of ['23.8%','41.0%','14.5%','STL','of those that pass','61 of every','first live portfolio']){const i=t.indexOf(w);console.log('==',w,i<0?'NOT THERE':t.slice(Math.max(0,i-230),i+230).replace(/\n/g,' / '))}
for(const W of [320,360,390,1440]){const y=await L.open(b,'portfolio',W);const r=await L.look(y.f);console.log(W,r.faults.slice(0,5));if(W===390)await y.p.screenshot({path:'pics/join_pf_390.png'});if(W===1440)await y.p.screenshot({path:'pics/join_pf_1440.png'})}
const z=await L.open(b,'portfolio?list=nano',390).catch(e=>null);await b.close()})()
