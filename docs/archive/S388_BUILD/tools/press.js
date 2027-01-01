// press.js : on 390 and 1280, every control is pressed; how far it (or the page) moves under the finger; text that leaves its box; pictures' words outside
const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();for(const W of [390,1280]){const c=await b.newContext({viewport:{width:W,height:W<600?844:900},isMobile:W<600,hasTouch:W<600}),p=await c.newPage();
p.on('pageerror',e=>console.log('ERR',W,e.message.slice(0,200)));await p.goto('http://127.0.0.1:8670/backtest');
await p.waitForFunction(()=>performance.getEntriesByName('newlook-whole').length>0,undefined,{timeout:60000});
const r=await p.evaluate(async()=>{const out=[],wait=ms=>new Promise(r=>setTimeout(r,ms)),root=document.querySelector('#nl');document.documentElement.style.scrollBehavior='auto';
 const all=[...root.querySelectorAll('main button,main label:has(input[type=radio]),main summary,section#trust summary,footer summary,#whose label')].filter(e=>e.offsetParent&&!e.closest('dialog')&&!e.dataset.file);
 let n=0,worst=[];for(const e of all){if(!e.isConnected||!e.offsetParent)continue;e.scrollIntoView({block:'center'});await wait(40);const y0=e.getBoundingClientRect().top,k=(e.innerText||e.getAttribute('aria-label')||e.id).trim().slice(0,40).replace(/\n/g,' ');
  e.click();await wait(170);n++;const d=document.querySelector('dialog[open]');if(d){const cl=d.querySelector('[data-shut]');cl&&cl.click();await wait(60);out.push(['dialog',k])}
  if(!e.isConnected){out.push(['gone after press',k]);continue}const dy=Math.round((e.getBoundingClientRect().top-y0)*10)/10;if(Math.abs(dy)>1)worst.push([k,dy]);}
 root.querySelectorAll('details').forEach(d=>d.open=true);await wait(1500);
 const cut=[];root.querySelectorAll('main *,#trust *,footer *').forEach(e=>{if(!e.offsetParent||!e.childNodes.length||e.closest('.vh,.scroll,svg,.off'))return;const own=[...e.childNodes].some(x=>x.nodeType===3&&x.data.trim());if(own&&e.scrollWidth>e.clientWidth+2&&getComputedStyle(e).display!=='inline')cut.push([e.tagName+'.'+e.className,e.innerText.slice(0,40),e.scrollWidth-e.clientWidth])});
 const words=[];root.querySelectorAll('figure svg').forEach(s=>{const R=s.getBoundingClientRect();if(!R.width)return;s.querySelectorAll('text').forEach(t=>{const q=t.getBoundingClientRect();if(q.width&&(q.left<R.left-2||q.right>R.right+2))words.push([s.closest('figure').id,t.textContent.slice(0,30),Math.round(Math.max(R.left-q.left,q.right-R.right))])})});
 return{n,worst,out,cut:cut.slice(0,12),words:words.slice(0,12)}});
console.log(W,JSON.stringify(r));await c.close()}await b.close()})();
