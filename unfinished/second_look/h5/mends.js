const L=require('./lib2.js');const W=+process.argv[2]||1440;(async()=>{const o=await L.open('/backtest',W);const {g}=o;let f=o.f;
const T=(s,n=900)=>f.evaluate(([s,n])=>{const e=document.querySelector(s);return e?e.innerText.replace(/\s+/g,' ').slice(0,n):null},[s,n]);
const click=s=>f.evaluate(s=>document.querySelector(s).click(),s);
const load=async r=>{await g.evaluate(()=>0);f=await o.go('/backtest?test='+r);await g.waitForTimeout(400)};
const wait=async re=>{for(let i=0;i<160;i++){await g.waitForTimeout(500);if(await f.evaluate(re=>new RegExp(re).test(document.querySelector('#sheet').innerText),re))return true}return false};
// 15
await f.evaluate(()=>{for(let d=document.querySelector('#find2').closest('details');d;d=d.parentElement.closest('details'))d.open=true});
for(const q of ['qqq','stop','sector',''])console.log('15',q,await f.evaluate(q=>{const i=document.querySelector('#find2');i.value=q;i.dispatchEvent(new Event('input',{bubbles:true}));const r=[...document.querySelectorAll('#t-tries tbody tr')];return [r.length,r[0]?.innerText.replace(/\s+/g,' ')]},q));
// 10
await load('1~list_n750');console.log('10 chips',await T('#o-chips'),'|',await T('#o-state'),'|',await T('#o-stat'));
await click('#o-go');await wait('Your result');console.log('10 result',await T('#o-body .kick2'),'|',await T('#o-body .verd'),'|',await T('.onotes'),'|',await T('.otab',300),'|',await T('#o-stat'));
await click('.ochip[data-off="shares"]');console.log('10 back to 20',await T('#o-chips'),await T('#o-state'));
await click('#o-go');await wait('Your result: [^]*Total Market|Your result');await g.waitForTimeout(1200);console.log('10 at 20',await T('#o-body .kick2'),'|',await T('.onotes'),'|',await T('.otab',300));
await click('.ochip[data-off="list"]');console.log('10 list back',await T('#o-chips'),await T('#o-state'));
console.log('10 option',await f.evaluate(()=>[...document.querySelectorAll('[data-o^="list:"]')].map(e=>e.innerText.replace(/\s+/g,' '))));
// 9
await load('1~parts_calm');console.log('9 calm alone',await T('#o-chips'));await click('#o-go');await wait('Your result');console.log('  ',await T('.verd'),'|',await T('.why'),'|',await T('.otab',260),await f.evaluate(()=>!!document.querySelector('#sheet .odds2')));
console.log('9 option',await f.evaluate(()=>[...document.querySelectorAll('[data-o^="parts:"]')].map(e=>e.innerText.replace(/\s+/g,' '))));
await load('1~parts_calm~maxshare_10');await click('#o-go');await wait('Your result');console.log('9 calm at 10%',await T('#o-chips'),'|',await T('.verd'),'|',await T('.why'),'|',await T('.otab',330),await f.evaluate(()=>!!document.querySelector('#sheet .odds2')));
// 11
for(const r of ['1~shares_1','1~sector_s1','1~review_d1','1~skip_1','1~nogain_1','1~hold_1','1~wait_1','1~trail_20~buybacks_1','1~trail_20~buybacks_0','1~sectors_1','1~rise_5-1','1~stop_v1','1~shares_1~place_0']){await load(r);console.log('11',r,'=>',await T('#o-chips'),'|',(await T('#o-stat')).slice(0,140))}
// 8
console.log('8',await f.evaluate(()=>document.querySelector('[data-id="buyavg"] .fine').textContent));
console.log(o.errs);await o.b.close()})();
