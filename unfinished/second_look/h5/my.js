const L=require('./lib.js');(async()=>{const o=await L.open('/backtest?test=1~shares_10',390);const {g,c}=o;let f=o.f;await c.grantPermissions(['clipboard-read','clipboard-write']).catch(()=>{});
const q=(fn,a)=>f.evaluate(fn,a);
const apply=async()=>{await q(()=>{const b=[...document.querySelectorAll('#sheet button')].find(b=>/^Apply/.test(b.innerText.trim()));b&&b.click()});for(let i=0;i<80;i++){await g.waitForTimeout(500);const x=await q(()=>document.querySelector('#o-res')?.innerText||'');if(i>2&&!/Running|Waiting|waits for|Usually about|still the results of/i.test(x.slice(0,260)))break}};
const save=async n=>{await q(n=>{const i=[...document.querySelectorAll('#sheet input')].find(i=>/name for this test/i.test((i.getAttribute('aria-label')||'')+(i.labels?.[0]?.innerText||'')+i.placeholder));i.value=n;i.dispatchEvent(new Event('input',{bubbles:true}));[...document.querySelectorAll('#sheet button')].find(b=>/^Save/.test(b.innerText.trim())).click()},n);await g.waitForTimeout(500)};
const my=()=>q(()=>document.querySelector('#o-my').innerText.replace(/\s+/g,' ').slice(0,1500));
await apply();await save('Ten shares');f=await o.go('/backtest?test=1~place_180');await apply();await save('Place 180');
await q(()=>document.querySelector('#sheet input[value=my]').click());await g.waitForTimeout(500);console.log('TWO',(await my()).slice(0,500));
await q(()=>document.querySelectorAll('#o-my input[type=checkbox]').forEach(e=>{if(!e.checked)e.click()}));await g.waitForTimeout(2500);console.log('SIDE',await my());
const p=async t=>{const r=await q(t=>{const b=[...document.querySelectorAll('#o-my button')].find(b=>b.innerText.trim().startsWith(t));if(!b)return 'none';b.click();return 'ok'},t);await g.waitForTimeout(800);return r};
console.log('copy',await p('Copy link'),await g.evaluate(()=>navigator.clipboard.readText()).catch(e=>String(e).slice(0,80)));
console.log('copyall',await p('Copy all'),await g.evaluate(()=>navigator.clipboard.readText()).catch(e=>String(e).slice(0,80)));
console.log('rename',await p('Rename'),(await my()).slice(0,250),await q(()=>[...document.querySelectorAll('#o-my input')].map(i=>i.type+':'+i.value).join(',')));
await q(()=>{const i=[...document.querySelectorAll('#o-my input')].find(i=>i.type!=='checkbox');if(i){i.value='Other name';i.dispatchEvent(new Event('input',{bubbles:true}));i.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true}));const b=[...document.querySelectorAll('#o-my button')].find(b=>/^(Save|Keep|OK|Done)/.test(b.innerText.trim()));b&&b.click()}});await g.waitForTimeout(600);console.log('renamed',(await my()).slice(0,200));
console.log('delete',await p('Delete'),(await my()).slice(0,300));console.log('open',await p('Open'),await g.evaluate(()=>location.search));
const all=await g.evaluate(()=>navigator.clipboard.readText()).catch(()=>null);if(all&&/^http/.test(all)){const u=new URL(all);console.log('host of link',u.host);f=await o.go(u.pathname+u.search);console.log('opened all',await q(()=>document.querySelector('#sheet').innerText.replace(/\s+/g,' ').slice(0,300)))}
console.log('errs',o.errs);await o.b.close()})();
