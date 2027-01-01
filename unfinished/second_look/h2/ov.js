const L=require('./lib.js'),fs=require('fs');(async()=>{for(const [w,dk] of [[390,false],[1024,false],[1440,false]])for(const p of ['market','indices','sectors']){const {b,g,f}=await L.open('/'+p,w,dk);
for(let i=0;i<4;i++){await f.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));await g.waitForTimeout(700)}
const r=await f.evaluate(w=>{const out=[];const sc=e=>{for(let x=e.parentElement;x;x=x.parentElement){const o=getComputedStyle(x).overflowX;if(/auto|scroll/.test(o)&&x.scrollWidth>x.clientWidth+1)return x}return null};
const clip=[],over=[],small=[],scr=new Map();
for(const e of document.querySelectorAll('body *')){if(!e.checkVisibility||!e.checkVisibility({opacityProperty:true,visibilityProperty:true}))continue;const r=e.getBoundingClientRect();if(!r.width||!r.height)continue;const own=[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim());if(!own)continue;const t=e.textContent.trim().slice(0,50);const s=sc(e);if(s){scr.set(s,(s.getAttribute('aria-label')||s.className||s.tagName).toString().slice(0,50)+' '+s.clientWidth+'/'+s.scrollWidth);continue}
if(r.right>w+1||r.left<-1)over.push(t+' ['+Math.round(r.left)+','+Math.round(r.right)+']');
const cs=getComputedStyle(e);if(/hidden|clip/.test(cs.overflowX)&&e.scrollWidth>e.clientWidth+2)clip.push(t+' '+e.clientWidth+'/'+e.scrollWidth);
const fs=parseFloat(cs.fontSize);if(fs<11&&!(e instanceof SVGElement))small.push(fs+' '+t)}
return{sw:document.documentElement.scrollWidth,over:over.slice(0,25),no:over.length,clip:clip.slice(0,15),nc:clip.length,small:small.slice(0,8),ns:small.length,scr:[...new Set(scr.values())].slice(0,20)}},w);
console.log('##',p,w,JSON.stringify(r));await b.close()}})()
