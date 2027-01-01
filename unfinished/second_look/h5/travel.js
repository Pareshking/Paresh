const L=require('./lib.js');(async()=>{const o=await L.open('/');const {g}=o;
const state=async f=>f.evaluate(()=>{const c=[...document.querySelectorAll('input[type=radio]:checked')].map(i=>i.name+'='+i.value).slice(0,4);return [location.pathname+location.search,document.documentElement.dataset.theme||document.documentElement.className.slice(0,40),c.join(' '),document.querySelector('h1')&&document.querySelector('h1').innerText]});
const clickHref=async(f,h)=>{await f.evaluate(h=>{const a=[...document.querySelectorAll('a[href]')].find(a=>a.getAttribute('href')===h||a.getAttribute('href').startsWith(h));a.closest('details')&&(a.closest('details').open=true);a.click()},h);await g.waitForTimeout(1500);return o.find()};
// data -> configuration
let f=await o.go('/data');f=await clickHref(f,'configuration');console.log('CONFIG by click',await state(f),(await f.evaluate(()=>document.body.innerText)).slice(150,500).replace(/\n+/g,' / '));
for(const start of ['/','/actions','/portfolio','/screener']){f=await o.go(start);
 const r=await f.evaluate(()=>{const i=[...document.querySelectorAll('input[type=radio],button,a')].filter(e=>/Smaller/.test((e.closest('label')||e.parentElement).innerText||e.innerText)&&/Smaller/.test((e.closest('label')||e).innerText||''))[0];if(!i)return 'none';i.click();return i.outerHTML.slice(0,150)});await g.waitForTimeout(3500);f=await o.find();console.log('START',start,r,await state(f));
 for(const t of ['actions','portfolio','screener','./','guide','indices','./']){try{f=await clickHref(f,t);console.log('   ->',t,await state(f))}catch(e){console.log('  err',t,String(e).slice(0,100))}}}
await o.b.close()})();
