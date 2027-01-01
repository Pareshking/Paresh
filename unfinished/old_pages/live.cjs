// node live.cjs <path> [width]: opens a page of the live site and prints its state and first words; reads only
const {chromium}=require('/opt/node22/lib/node_modules/playwright');(async()=>{const [,,path='',W='1280']=process.argv;const b=await chromium.launch(),p=await b.newPage({viewport:{width:+W,height:900}});
const bad=[];p.on('response',r=>{if(r.status()>=400)bad.push(r.status()+' '+r.url().slice(0,120))});p.on('pageerror',e=>bad.push('error '+e.message.slice(0,120)));
const t=Date.now();const r=await p.goto('https://paresh.streamlit.app/'+path,{timeout:60000}).catch(e=>({status:()=>e.message.slice(0,200)}));console.log('status',r.status());
let txt='';for(let i=0;i<40;i++){await p.waitForTimeout(1500);txt='';for(const f of p.frames())txt+=await f.evaluate(()=>document.body?.innerText||'').catch(()=>'');if(txt.length>1500)break}
console.log('seconds',(Date.now()-t)/1000,'letters',txt.length,'\n',txt.replace(/\n+/g,' | ').slice(0,500));console.log('bad',JSON.stringify([...new Set(bad)].slice(0,8)));await b.close()})();
