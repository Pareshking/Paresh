import { createRequire } from 'module'; import fs from 'fs';
import { settle, appFrame } from '/tmp/claude-0/s/023438141657/scratchpad/p6b/scripts/_settle.mjs';
const require = createRequire('/tmp/'); const { chromium } = require('playwright');
const D='/tmp/claude-0/s/023438141657/scratchpad/oldp';
const [which, width, scheme, ...pages] = process.argv.slice(2);
const port = which==='A'?8611:8612;
const grab = () => { const out=[]; const w=document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
  while(n=w.nextNode()){ const p=n.parentElement; if(!p||/^(SCRIPT|STYLE|NOSCRIPT)$/.test(p.tagName)) continue; const t=n.textContent.replace(/\s+/g,' ').trim(); if(t) out.push(t);} 
  document.querySelectorAll('a[href]').forEach(a=>out.push('LINK '+a.getAttribute('href').replace(/:86\d\d/,'')));
  document.querySelectorAll('[aria-label],[alt],[title],[placeholder]').forEach(a=>{for(const k of ['aria-label','alt','title','placeholder']){const v=a.getAttribute(k); if(v) out.push(k+' '+v.replace(/\s+/g,' '));}});
  return out; };
const b = await chromium.launch();
for (const pg of pages) { const t0=Date.now(); const name=(pg.replace(/[^a-zA-Z0-9]+/g,'_')||'dashboard')+`_${width}_${scheme}`;
  const c = await b.newContext({viewport:{width:+width,height:1200},colorScheme:scheme}); const p = await c.newPage(); const errs=[];
  p.on('pageerror',e=>errs.push(String(e).slice(0,200))); p.on('response',r=>{if(r.status()>=400&&!/_stcore/.test(r.url()))errs.push(r.status()+' '+r.url().slice(0,120))});
  try { await p.goto(`http://127.0.0.1:${port}/${pg==='dashboard'?'':pg}`,{timeout:240000}); await settle(p); const f=await appFrame(p);
    const h = await f.evaluate(()=>{const m=document.querySelector('[data-testid="stMain"]')||document.scrollingElement;return m.scrollHeight});
    await p.setViewportSize({width:+width,height:Math.min(h+40,14000)}); await settle(p); 
    let txt = await f.evaluate(grab); let k=0; for(const fr of p.frames()){ if(fr===f) continue; const t=await fr.evaluate(grab).catch(()=>[]); txt.push(`== frame ${++k}`,...t);} 
    const sizes = await f.evaluate(()=>[...document.querySelectorAll('iframe')].map(x=>Math.round(x.getBoundingClientRect().width)+'x'+Math.round(x.getBoundingClientRect().height)));
    fs.writeFileSync(`${D}/txt/${name}.${which}.txt`, txt.join('\n')); await p.screenshot({path:`${D}/shots/${name}.${which}.png`});
    console.log(which,name,'height',h,'lines',txt.length,'frames',k,((Date.now()-t0)/1000).toFixed(0)+'s',errs.length?JSON.stringify([...new Set(errs)].slice(0,4)):'', sizes.join(' ').slice(0,200));
  } catch(e){ console.log(which,name,'FAILED',String(e).slice(0,200)); } await c.close(); }
await b.close();
