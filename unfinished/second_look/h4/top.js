const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const T=process.argv.slice(2);const N={};
const c=await b.newContext({viewport:{width:1024,height:900}});
for(const t of T){const g=await c.newPage();await g.goto('http://127.0.0.1:8624/stock?stock='+encodeURIComponent(t),{waitUntil:'domcontentloaded'});
await g.waitForFunction(()=>document.body.innerText.length>1200&&document.querySelector('main'),null,{timeout:40000}).catch(()=>0);await g.waitForTimeout(1000);
for(const w of [1024,1200,1440]){await g.setViewportSize({width:w,height:900});await g.waitForTimeout(700);
const r=await g.evaluate(()=>{const X=[...document.querySelectorAll('svg text,section *,main *')].filter(e=>[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())).filter(t=>{const r=t.getBoundingClientRect(),s=getComputedStyle(t);return r.width>0&&s.visibility!=='hidden'&&+s.opacity>.1}).map(t=>[t.textContent.slice(0,30),(()=>{const n=[...t.childNodes].find(n=>n.nodeType===3&&n.textContent.trim());const R=document.createRange();R.selectNode(n);return R.getBoundingClientRect()})(),t.tagName+'.'+(t.className.baseVal||t.className)]).filter(x=>x[1].top+scrollY<1000);const o=[];
for(let i=0;i<X.length;i++)for(let j=i+1;j<X.length;j++){const a=X[i][1],q=X[j][1],x=Math.min(a.right,q.right)-Math.max(a.left,q.left),y=Math.min(a.bottom,q.bottom)-Math.max(a.top,q.top);if(x>3&&y>4)o.push([X[i][0],X[j][0],Math.round(x)])}return o});
if(r.length){N[w]=(N[w]||0)+1;console.log(t,w,JSON.stringify(r.slice(0,4)))}}
await g.close()}console.log('pages',T.length,JSON.stringify(N));await b.close()})()
