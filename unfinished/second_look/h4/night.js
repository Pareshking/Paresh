const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
for(const [w,t,dark] of [[1024,'MBAPL',1],[1024,'GICL',0],[1440,'VEDL',1],[390,'KOTAKBANK',1]]){const c=await b.newContext({viewport:{width:w,height:900},isMobile:w<600,hasTouch:w<600,colorScheme:dark?'dark':'light'});
const g=await c.newPage();await g.goto('http://127.0.0.1:8624/stock?stock='+t,{waitUntil:'domcontentloaded'});
await g.waitForFunction(()=>document.body.innerText.length>1200&&document.querySelector('main'),null,{timeout:40000});await g.waitForTimeout(1500);
await g.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));await g.waitForTimeout(500);
const r=await g.evaluate(()=>{const P=s=>{const m=s.match(/[\d.]+/g);return m?m.map(Number):[0,0,0,0]};const L=c=>{const f=c.slice(0,3).map(v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4});return .2126*f[0]+.7152*f[1]+.0722*f[2]};
const bg=e=>{for(let p=e;p;p=p.parentElement){const s=getComputedStyle(p);if(s.backgroundImage&&s.backgroundImage!=='none')return null;const c=P(s.backgroundColor);if(c.length<4||c[3]>0.95)return c}return [255,255,255]};
const low=[];for(const e of document.querySelectorAll('body *')){if(![...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim()))continue;const r=e.getBoundingClientRect();if(!r.width)continue;if(e.closest('svg'))continue;const s=getComputedStyle(e);if(+s.opacity<.05||s.visibility==='hidden')continue;const B=bg(e);if(!B)continue;const a=L(P(s.color)),q=L(B);const k=(Math.max(a,q)+.05)/(Math.min(a,q)+.05);if(k<4.5)low.push([e.textContent.trim().slice(0,40),k.toFixed(2),s.color,B.join()])}
const over=[...document.querySelectorAll('body *')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())&&(r.right>innerWidth+1)}).map(e=>e.textContent.trim().slice(0,30));
return {bg:getComputedStyle(document.body).backgroundColor,doc:[document.documentElement.scrollWidth,innerWidth],low:[low.length,...low.slice(0,10)],over:over.slice(0,6)}});
console.log('##',w,t,dark?'night':'day',JSON.stringify(r));
await g.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=false));await g.waitForTimeout(300);
if(t==='MBAPL'||t==='VEDL'){const H=await g.evaluate(()=>{const s=[...document.querySelectorAll('*')].filter(e=>e.scrollHeight>e.clientHeight+40&&/auto|scroll/.test(getComputedStyle(e).overflowY)).sort((a,b)=>b.scrollHeight-a.scrollHeight)[0]||document.documentElement;window.__s=s;return s.scrollHeight});let n=0;for(let y=0;y<H&&n<10;y+=840){await g.evaluate(y=>{__s.scrollTop=y},y);await g.waitForTimeout(300);await g.screenshot({path:`n_${t}-${++n}.png`})}console.log('pics',n,H)}
await c.close()}await b.close()})().catch(e=>{console.error(e);process.exit(1)})
