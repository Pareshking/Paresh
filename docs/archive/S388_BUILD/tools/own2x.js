const {chromium}=require('playwright');const W=+process.argv[2]||1280,H=W<600?1050:1000;
(async()=>{const b=await chromium.launch(),c=await b.newContext({viewport:{width:W,height:H},isMobile:W<600,hasTouch:W<600,deviceScaleFactor:2}),p=await c.newPage();
p.on('pageerror',e=>console.log('ERR',e.message.slice(0,300)));
await p.goto('http://127.0.0.1:8670/backtest?test=1~stop_15');await p.waitForFunction(()=>performance.getEntriesByName('newlook-whole').length>0||!!document.querySelector('#ld-line.bad'),undefined,{timeout:70000});await p.waitForTimeout(500);
const t=Date.now();await p.click('#o-go');for(let i=0;i<70;i++){await p.waitForTimeout(700);const s=await p.evaluate(()=>document.querySelector('#o-go').textContent);if(s!=='Stop')break}
console.log(((Date.now()-t)/1000).toFixed(1));console.log((await p.evaluate(()=>document.querySelector('#o-body').innerText)).slice(0,1300));await p.waitForTimeout(600);await p.screenshot({path:`own2x_${W}.png`});await b.close()})();
