const L=require('./lib.js');const W=+process.argv[2]||1440;(async()=>{const o=await L.open('/backtest',W);const {g}=o;let f=o.f;
const btns=await f.evaluate(()=>[...document.querySelectorAll('#rule button.w')].map(b=>b.innerText.replace(/\s+/g,' ')));
for(let i=0;i<btns.length;i++){await f.evaluate(i=>document.querySelectorAll('#rule button.w')[i].click(),i);await g.waitForTimeout(700);console.log('WORD',btns[i],'=>',await f.evaluate(()=>document.querySelector('#slot').innerText.replace(/\s+/g,' ').slice(0,900)));
 const sub=await f.evaluate(()=>[...document.querySelectorAll('#slot button,#slot input,#slot a')].map(e=>(e.type||'')+':'+(e.innerText||(e.closest('label')||{}).innerText||e.value||'').replace(/\s+/g,' ').slice(0,30)));console.log('    controls',sub.join(' ; '))}
// slider of start -> pickers?
console.log(await f.evaluate(()=>{const e=[...document.querySelectorAll('input.scrub')].find(e=>/start/.test(e.getAttribute('aria-label'))&&/month/.test(e.getAttribute('aria-label')));e.value=100;e.dispatchEvent(new Event('input',{bubbles:true}));return [document.querySelector('#sm').selectedOptions[0].text,document.querySelector('#sy').selectedOptions[0].text,e.getAttribute('aria-valuetext')]}));
// back from sheet, coming from dashboard
f=await o.go('/');await f.evaluate(()=>{const a=[...document.querySelectorAll('a')].find(a=>a.getAttribute('href')==='backtest');a.click()});await g.waitForTimeout(1500);f=await o.find();
await f.evaluate(()=>[...document.querySelectorAll('#rule button')].find(b=>/Your own test/.test(b.innerText)).click());await g.waitForTimeout(900);
console.log('open?',await f.evaluate(()=>document.querySelector('#sheet').getBoundingClientRect().height),await g.evaluate(()=>location.href));
await g.goBack();await g.waitForTimeout(1500);f=await o.find();console.log('after back:',await g.evaluate(()=>location.href),await f.evaluate(()=>{const s=document.querySelector('#sheet');return [document.querySelector('h1')?.innerText,s?s.getBoundingClientRect().height:'no sheet']}));
await o.b.close()})();
