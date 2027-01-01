const L=require('./lib.js');(async()=>{for(const W of [1440,390]){const o=await L.open('/backtest?test=1~shares_10',W);const {g}=o;let f=o.f;
const q=(fn,a)=>f.evaluate(fn,a);const apply=async()=>{await q(()=>{const b=[...document.querySelectorAll('#sheet button')].find(b=>/^Apply/.test(b.innerText.trim()));b&&b.click()});for(let i=0;i<80;i++){await g.waitForTimeout(500);const x=await q(()=>document.querySelector('#o-res')?.innerText||'');if(i>2&&!/Running|Waiting|waits for|Usually about|still the results of/i.test(x.slice(0,260)))break}};
await apply();
console.log(W,'save:',await q(()=>{const i=[...document.querySelectorAll('#sheet input[type=text],#sheet input:not([type])')].find(i=>/name for this test/i.test((i.getAttribute('aria-label')||'')+(i.labels?.[0]?.innerText||'')+i.placeholder));if(!i)return 'no name field';i.value='Ten shares';i.dispatchEvent(new Event('input',{bubbles:true}));const b=[...document.querySelectorAll('#sheet button')].find(b=>/^Save/.test(b.innerText.trim()));b.click();return b.innerText}));await g.waitForTimeout(600);
await q(()=>document.querySelector('#sheet input[value=my]').click());await g.waitForTimeout(600);
const my=()=>q(()=>{const s=[...document.querySelectorAll('#sheet section,#sheet .op')].filter(e=>e.getBoundingClientRect().height>0).map(e=>e.id+': '+e.innerText.replace(/\s+/g,' ').slice(0,600));return s});
console.log((await my()).filter(x=>!/^o-set/.test(x)).join('\n   '));
console.log('MYBTN',await q(()=>[...document.querySelectorAll('#sheet button,#sheet a')].filter(e=>e.getBoundingClientRect().height>0&&!e.closest('#o-set')).map(e=>(e.getAttribute('aria-label')||e.innerText).replace(/\s+/g,' ').slice(0,40)).join(' ; ')));
// unapplied change, back, forward
await o.go('/');f=await o.go('/backtest');await q(()=>[...document.querySelectorAll('#rule button')].find(b=>/My tests/.test(b.innerText)).click());await g.waitForTimeout(700);console.log('after reload, My tests:',(await my()).filter(x=>!/^o-set/.test(x)).join(' ').slice(0,300));
await q(()=>[...document.querySelectorAll('#rule button')].find(b=>/Your own test/.test(b.innerText)).click());await g.waitForTimeout(500);
await q(()=>document.querySelector('#sheet input[name=o-shares][value="5"]').click());await g.waitForTimeout(400);console.log('unapplied url',await g.evaluate(()=>location.search));
await g.goBack();await g.waitForTimeout(1500);await g.goForward();f=await o.find();await q(()=>[...document.querySelectorAll('#rule button')].find(b=>/Your own test/.test(b.innerText)).click());await g.waitForTimeout(600);console.log('after back+forward shares=',await q(()=>document.querySelector('#sheet input[name=o-shares]:checked')?.value));
console.log('errs',o.errs);await o.b.close()}})();
