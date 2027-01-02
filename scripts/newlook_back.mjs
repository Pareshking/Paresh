/* Back, and a page's own way back, inside the host's outer page (S433): Screener, a share, its own link back, Back, the menu, Back three times; then
   Market, a reload (a phone does that by itself to a page that lay in the background) and Back.
       node scripts/newlook_host.mjs 8700 http://127.0.0.1:8612 &   node scripts/newlook_back.mjs http://127.0.0.1:8700        (or the real host's address) */
import {createRequire} from 'node:module';
const pw=createRequire(import.meta.url)('playwright'),B=process.env.NEWLOOK_BROWSER||'chromium';/* firefox, webkit: on GitHub (newlook_browsers.yml). Firefox knows no device of a phone: its size and a finger alone */
(async()=>{const A=process.argv[2],b=await pw[B].launch(),c=await b.newContext(B==='firefox'?{viewport:{width:412,height:839},hasTouch:true}:{...pw.devices[B==='webkit'?'iPhone 14':'Pixel 7']}),p=await c.newPage();let bad=0;
const t0=Date.now(),say=(...a)=>console.log(((Date.now()-t0)/1000).toFixed(1),...a);p.on('pageerror',e=>say('ERR',e.message.slice(0,200)));
/* what every step was, told only when one lands wrong: each popstate and each writing of the outer page's history */
await p.addInitScript(()=>{const top=window===window.parent,L=(()=>{try{return window.top.__steps??=JSON.parse(sessionStorage.getItem('walk')||'[]')}catch{return []}})(),put=(k,s)=>{L.push([Math.round(performance.now()),top?'outer':'frame',k,location.pathname+location.search,s?{idx:s.idx,nl:s.nl?.u}:null]);try{sessionStorage.setItem('walk',JSON.stringify(L.slice(-60)))}catch{}};
addEventListener('popstate',e=>put('pop',e.state),true);if(top)for(const k of ['pushState','replaceState','back','go']){const had=History.prototype[k];History.prototype[k]=function(...a){const r=had.apply(this,a);put(k,a[0]&&typeof a[0]==='object'?a[0]:null);return r}}});
const fr=()=>p.frames().find(f=>/\/~\/\+\//.test(f.url()))||p.mainFrame();
const where=()=>fr().evaluate(()=>({path:location.pathname.replace('/~/+','')+location.search,h:[...document.querySelectorAll('h1')].map(x=>x.innerText.replace(/\n/g,' ').slice(0,50)).filter(Boolean).join('|'),y:Math.round(scrollY)})).catch(()=>({}));
const ready=async w=>{for(let i=0;i<90;i++){const q=await where();if(q.h&&(!w||q.path===w||q.path.startsWith(w.replace("*",""))))return q;await p.waitForTimeout(500)}return where()};
const see=async(w,want)=>{const q=await ready(want);await p.waitForTimeout(1500);/* Firefox may load the frame anew within this time: then where it ends counts, not a page half there */let r=await where();for(let i=0;i<30&&!r.h;i++){await p.waitForTimeout(500);r=await where()}const ok=r.path===want||want.endsWith('*')&&r.path?.startsWith(want.slice(0,-1)),top=new URL(p.url());if(!ok||top.pathname+top.search!==r.path){bad++;console.log((await p.evaluate(()=>(window.__steps||[]).slice(-24).map(x=>JSON.stringify(x)).join('\n'))))}say(ok?'ok ':'BAD',w,'want',want,'got',r.path,'top',top.pathname+top.search,'y',r.y,'|',r.h);return r};
const press=async sel=>{const L=fr().locator(sel),k=await L.evaluateAll(a=>a.findIndex(x=>x.offsetParent&&x.getBoundingClientRect().height>5));if(k<0){say('no',sel);bad++;return}await L.nth(k).evaluate(x=>x.scrollIntoView({block:'center'}));await p.waitForTimeout(700);await L.nth(k).tap();await p.waitForTimeout(1500)};
const back=()=>p.evaluate(()=>history.back());
await p.goto(A+'/screener',{waitUntil:'domcontentloaded',timeout:60000});await see('open','/screener');
await press('a[href*="stock?stock="]');const s1=await see('Screener to a share','/stock*'.replace('*','?*'));
await press('#backto');await see('its own way back','/screener');
await press('a[href*="stock?stock="]');await see('a share again','/stock?*');await back();await see('Back','/screener');
await press('a[href*="stock?stock="]');await see('a share','/stock?*');
await fr().evaluate(()=>{const a=[...document.querySelectorAll('#menu a,nav a')].find(x=>/market$/.test(x.getAttribute('href')||''));a.click()});await see('menu to Market','/market');
await fr().evaluate(()=>{const a=[...document.querySelectorAll('#menu a,nav a')].find(x=>/sectors$/.test(x.getAttribute('href')||''));a.click()});await see('menu to Sectors','/sectors');
await back();await see('Back 1','/market');await back();await see('Back 2','/stock?*');await back();await see('Back 3','/screener');
await fr().evaluate(()=>{const a=[...document.querySelectorAll('#menu a,nav a')].find(x=>/market$/.test(x.getAttribute('href')||''));a.click()});await see('menu to Market','/market');
await p.reload({waitUntil:'domcontentloaded'});await see('a reload','/market');await back();await see('Back after the reload','/screener');
await p.evaluate(()=>history.forward());await see('Forward after it','/market');await back();await see('Back once more','/screener');
say(bad?'FAULTS '+bad:'all well');await b.close();process.exit(bad?1:0)})().catch(e=>{console.log('ERR',e.message.slice(0,400));process.exit(1)});
