const {chromium}=require('playwright'),fs=require('fs');
exports.open=async(addr,w=1440,dark=false,h)=>{const b=await chromium.launch(),c=await b.newContext({viewport:{width:w,height:h||(w<600?844:900)},deviceScaleFactor:1,isMobile:w<600,hasTouch:w<600,colorScheme:dark?'dark':'light',acceptDownloads:true}),g=await c.newPage();g.errs=[];g.on('pageerror',e=>g.errs.push(String(e).slice(0,200)));g.on('console',m=>{if(m.type()==='error')g.errs.push('console: '+m.text().slice(0,160)+' '+(m.location().url||'').slice(0,120))});
const f=await exports.go(g,addr);return{b,c,g,f}};
exports.go=async(g,addr)=>{await g.goto('http://127.0.0.1:8622'+addr,{waitUntil:'domcontentloaded'});return exports.frame(g)};
exports.frame=async g=>{let f=null;for(let i=0;i<200&&!f;i++){await g.waitForTimeout(250);for(const x of g.frames()){try{if(await x.evaluate(()=>!!document.querySelector('#root,main')&&document.body.innerText.length>1200))f=x}catch{}}}await g.waitForTimeout(1200);return f||g.mainFrame()};
