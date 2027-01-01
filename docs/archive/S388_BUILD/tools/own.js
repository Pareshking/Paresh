// own.js <width> : the reader's own test, through the page
const {chromium}=require('playwright');const W=+process.argv[2]||1280;
(async()=>{const b=await chromium.launch(),c=await b.newContext({viewport:{width:W,height:W<600?844:900},isMobile:W<600,hasTouch:W<600}),p=await c.newPage();
p.on('pageerror',e=>console.log('ERR',e.message.slice(0,300)));
await p.goto('http://127.0.0.1:8670/backtest?test='+(process.argv[3]||'1~stop_15'));await p.waitForFunction(()=>performance.getEntriesByName('newlook-whole').length>0||!!document.querySelector('#ld-line.bad'),undefined,{timeout:60000});await p.waitForTimeout(500);
console.log('open',await p.evaluate(()=>[document.querySelector('#sheet')?.open,document.querySelector('#o-stat')?.innerText,document.querySelector('#o-state')?.innerText]));
const t=Date.now();await p.click('#o-go');for(let i=0;i<60;i++){await p.waitForTimeout(700);const s=await p.evaluate(()=>[document.querySelector('#o-stat').innerText.replace(/\n/g,' | '),document.querySelector('#o-go').textContent]);if(i<4||s[1]!=='Stop'||i%6===0)console.log(((Date.now()-t)/1000).toFixed(1),s.join(' # '));if(s[1]!=='Stop')break}
console.log((await p.evaluate(()=>document.querySelector('#o-body').innerText)).slice(0,1500));await p.screenshot({path:`own_${W}.png`});await b.close()})();
