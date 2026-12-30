// node read_all.js [page.html] : JSON of every reading by touch (each step of each slider), every label in a picture, every row under "Figures", for the five states and every choice
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await(await b.newContext({viewport:{width:1280,height:900},reducedMotion:'reduce'})).newPage(),out={},page=process.argv[2]||__dirname+'/../stock.html';
for(const q of ['co=SAILIFE','co=ITC','co=RATNAVEER','state=bank','state=young']){await p.goto('file://'+page+'?'+q);await p.evaluate(()=>document.fonts.ready);
 out[q.split('=')[1]]=await p.evaluate(()=>{const L={},add=(k,t)=>{if(t&&/\d/.test(t))(L[k]=L[k]||new Set()).add(t.replace(/\s+/g,' ').trim())};
  document.querySelectorAll('details').forEach(d=>d.open=true);
  const read=(only,step)=>{for(const s of document.querySelectorAll('figure input[type=range]')){const f=s.closest('figure');if(!f.getClientRects().length||only&&f.id!==only)continue;const n=+s.max-+s.min;for(let v=+s.min;v<=+s.max;v+=n>200?step:1){s.value=v;s.dispatchEvent(new Event('input',{bubbles:true}));add(f.id+' touch',s.getAttribute('aria-valuetext'))}s.value=s.max;s.dispatchEvent(new Event('input',{bubbles:true}));add(f.id+' touch',s.getAttribute('aria-valuetext'));s.dispatchEvent(new Event('blur'))}
   document.querySelectorAll('.figs').forEach(b=>{if(b.getAttribute('aria-expanded')!=='true')b.click()});
   document.querySelectorAll('main tbody tr').forEach(t=>add('table '+((t.closest('figure')||t.closest('[id]')||{}).id||''),[...t.cells].map(c=>c.textContent).join(' | ')));document.querySelectorAll('main svg text').forEach(t=>add('label '+((t.closest('figure')||t.closest('[id]')||{}).id||''),t.textContent))};
  const vis=e=>e&&!e.closest('[hidden]');read(null,7);
  for(const s of ['365','1096','1826','all'])for(const v of ['none','fifty','market','traded']){const a=document.querySelector(`[name=span][value="${s}"]`),c=document.querySelector(`[name=over][value=${v}]`);if(!vis(a)||!vis(c))continue;a.click();c.click();read('c-life',11)}
  for(const y of ['q','y'])for(const v of ['share','net','sales','m']){const a=document.querySelector(`[name=by][value=${y}]`),c=document.querySelector(`[name=what][value=${v}]`);if(!vis(c)||!vis(a)&&y==='y')continue;a.click();c.click();read('c-quarters',1)}
  add('words',document.querySelector('main').innerText.replace(/\n+/g,' ¦ '));add('head',(document.querySelector('header')||document.body).innerText.replace(/\n+/g,' ¦ '));
  return Object.fromEntries(Object.entries(L).map(([k,v])=>[k,[...v]]))})}
console.log(JSON.stringify(out));await b.close()})();
