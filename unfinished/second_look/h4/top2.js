const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const T=process.argv.slice(2);const N={};
const c=await b.newContext({viewport:{width:1024,height:900}});
for(const t of T){const g=await c.newPage();await g.goto('http://127.0.0.1:8624/stock?stock='+encodeURIComponent(t),{waitUntil:'domcontentloaded'});
await g.waitForFunction(()=>document.body.innerText.length>1200&&document.querySelector('main'),null,{timeout:40000}).catch(()=>0);await g.waitForTimeout(800);
for(const w of [1024,1100,1280,1440]){await g.setViewportSize({width:w,height:900});await g.waitForTimeout(500);
const r=await g.evaluate(()=>{const Q=[];const tw=document.createTreeWalker(document.body,4);while(tw.nextNode()){const n=tw.currentNode;if(!n.textContent.trim())continue;const e=n.parentElement,s=getComputedStyle(e);if(s.visibility==='hidden'||+s.opacity<.1)continue;const R=document.createRange();R.selectNodeContents(n);for(const r of R.getClientRects())if(r.width>1)Q.push([n.textContent.trim().slice(0,26),r,n])}
const m=Q.filter(x=>/^the middle/.test(x[0])&&x[1].top<1000);const o=[];for(const a of m)for(const q of Q){if(q[2]===a[2])continue;const x=Math.min(a[1].right,q[1].right)-Math.max(a[1].left,q[1].left),y=Math.min(a[1].bottom,q[1].bottom)-Math.max(a[1].top,q[1].top);if(x>2&&y>4)o.push([a[0],q[0],Math.round(x)])}return o});
if(r.length){N[w]=(N[w]||0)+1;console.log(t,w,JSON.stringify(r.slice(0,3)))}}
await g.close()}console.log('pages',T.length,JSON.stringify(N));await b.close()})()
