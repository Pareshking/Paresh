const {chromium}=require('playwright');
exports.open=async(addr,w=1440,dark=false)=>{const b=await chromium.launch(),c=await b.newContext({viewport:{width:w,height:w<600?844:900},isMobile:w<600,hasTouch:w<600,colorScheme:dark?'dark':'light',acceptDownloads:true}),g=await c.newPage();
const o={b,c,g,f:null,errs:[]};g.on('pageerror',e=>o.errs.push(String(e).slice(0,200)));
o.find=async()=>{o.f=null;for(let i=0;i<240&&!o.f;i++){await g.waitForTimeout(250);for(const x of g.frames()){try{if(await x.evaluate(()=>!!document.querySelector('#root,main')&&document.body.innerText.length>1200)){o.f=x}}catch{}}}await g.waitForTimeout(800);return o.f};
o.go=async a=>{await g.goto('http://127.0.0.1:8645'+a,{waitUntil:'domcontentloaded'});return o.find()};
await o.go(addr);return o};
