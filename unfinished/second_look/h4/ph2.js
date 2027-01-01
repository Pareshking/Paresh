// phone: node ph.js server w dark(0/1) tickers... ; pictures for those with :p
const {chromium}=require('playwright');const [,,B,W,dark,...T]=process.argv;
(async()=>{const w=+W,b=await chromium.launch();const c=await b.newContext({viewport:{width:w,height:w<600?844:900},isMobile:w<600,hasTouch:w<600,colorScheme:dark==='1'?'dark':'light'});
for(const tt of T){const [t,p]=tt.split(':');const g=await c.newPage(),errs=[];g.on('pageerror',e=>errs.push(String(e).slice(0,150)));
await g.goto(B+'/stock?stock='+encodeURIComponent(t),{waitUntil:'domcontentloaded'});
for(let i=0;i<120;i++){await g.waitForTimeout(250);if(await g.evaluate(()=>document.body.innerText.length>1200&&!!document.querySelector('main')).catch(()=>0))break}
await g.waitForTimeout(1500);
const r=await g.evaluate(()=>{const W=innerWidth,out=[];const vis=e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!=='hidden'&&+s.opacity>0.05};
 document.querySelectorAll('details').forEach(d=>d.open=true);
 const sc=e=>{for(let p=e.parentElement;p;p=p.parentElement){const o=getComputedStyle(p).overflowX;if(/auto|scroll/.test(o)&&p.scrollWidth>p.clientWidth+2)return true}return false};
 const over=[],cut=[],small=[];
 for(const e of document.querySelectorAll('body *')){if(!vis(e))continue;const r=e.getBoundingClientRect();const own=[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim());
  if(!own)continue;const s=getComputedStyle(e);const tx=e.textContent.trim().slice(0,50);
  if((r.right>W+1||r.left<-1)&&!sc(e))over.push([tx,Math.round(r.left),Math.round(r.right)]);
  if(e.scrollWidth>e.clientWidth+1&&/hidden|clip/.test(s.overflowX)&&e.clientWidth>0)cut.push([tx,e.clientWidth,e.scrollWidth]);
  if(parseFloat(s.fontSize)<11)small.push([tx,s.fontSize]);}
 const tap=[...document.querySelectorAll('a,button,summary,input,select')].filter(vis).map(e=>{const r=e.getBoundingClientRect();return [(e.textContent||e.ariaLabel||e.placeholder||'').trim().slice(0,30),Math.round(r.width),Math.round(r.height)]}).filter(x=>x[2]<24);
 const scr=[...document.querySelectorAll('body *')].filter(e=>vis(e)&&/auto|scroll/.test(getComputedStyle(e).overflowX)&&e.scrollWidth>e.clientWidth+2).map(e=>[e.className.toString().slice(0,30),e.clientWidth,e.scrollWidth,e.textContent.trim().slice(0,40)]);
 return {doc:[document.documentElement.scrollWidth,W],over:over.slice(0,12),cut:cut.slice(0,12),small:[small.length,...small.slice(0,8)],tap:[tap.length,...tap.slice(0,8)],scr:scr.slice(0,8)}});
console.log('##',t,w,dark==='1'?'night':'day',JSON.stringify(r),'err',errs.length,errs[0]||'');
// overlap of text in svg and elsewhere
const ov=await g.evaluate(()=>{const o=[];for(const s of document.querySelectorAll('svg')){const T=[...s.querySelectorAll('text')].filter(t=>t.getBoundingClientRect().width>0&&getComputedStyle(t).visibility!=='hidden'&&+getComputedStyle(t).opacity>0.1).map(t=>[t.textContent.slice(0,28),t.getBoundingClientRect()]);const S=s.getBoundingClientRect();
 for(let i=0;i<T.length;i++){const a=T[i][1];if(a.right>S.right+2||a.left<S.left-2)o.push(['out',T[i][0],Math.round(a.left-S.left),Math.round(a.right-S.right)]);for(let j=i+1;j<T.length;j++){const q=T[j][1];const x=Math.min(a.right,q.right)-Math.max(a.left,q.left),y=Math.min(a.bottom,q.bottom)-Math.max(a.top,q.top);if(x>2&&y>4)o.push(['lap',T[i][0],T[j][0],Math.round(x),Math.round(y)])}}}return o.slice(0,15)});
console.log('   svg',JSON.stringify(ov));
if(p){await g.evaluate(()=>document.querySelectorAll('details').forEach((d,i)=>d.open=false));await g.waitForTimeout(300);const H=await g.evaluate(()=>{const s=[...document.querySelectorAll('*')].filter(e=>e.scrollHeight>e.clientHeight+40&&/auto|scroll/.test(getComputedStyle(e).overflowY)).sort((a,b)=>b.scrollHeight-a.scrollHeight)[0]||document.documentElement;window.__s=s;return s.scrollHeight});
 let n=0;const h=w<600?844:900;for(let y=0;y<H&&n<14;y+=h-60){await g.evaluate(y=>{__s.scrollTop=y},y);await g.waitForTimeout(300);await g.screenshot({path:`${p}-${++n}.png`})}console.log('   pics',n,H)}
await g.close()}await b.close()})().catch(e=>{console.error(e);process.exit(1)});
