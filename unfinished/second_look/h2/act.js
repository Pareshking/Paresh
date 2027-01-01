const L=require('./lib.js');const W=+(process.argv[2]||1440);(async()=>{
const t=async(f,sel)=>f.evaluate(s=>(document.querySelector(s)?.innerText||'').replace(/\s+/g,' ').slice(0,260),sel);
{const {b,g,f}=await L.open('/sectors',W);const pick=async v=>{await f.evaluate(v=>{const i=[...document.querySelectorAll('input[type=radio]')].find(x=>x.value===v);(i.labels[0]||i).click()},v);await g.waitForTimeout(500);
const o=await f.evaluate(()=>{const s=[...document.querySelectorAll('details')].filter(d=>d.querySelector('summary')&&d.offsetParent).slice(0,6).map(d=>d.querySelector('summary').innerText.replace(/\s+/g,' ').slice(0,110));const h=[...document.querySelectorAll('h2,h3')].filter(x=>/^All /.test(x.innerText)).map(x=>x.innerText);const p=[...document.querySelectorAll('p')].filter(x=>x.offsetParent&&/Points ahead|Of 100|above their|value|fell|15%/i.test(x.innerText)).slice(0,3).map(x=>x.innerText.replace(/\s+/g,' ').slice(0,200));return[h,p,s]});console.log('==',v,g.url(),JSON.stringify(o,null,0))};
for(const v of ['most','one','fell','strong','industry','most','one','fell','sector'])await pick(v);
await b.close()}
})()
