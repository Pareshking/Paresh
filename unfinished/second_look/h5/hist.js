const L=require('./lib2.js');const W=+process.argv[2]||1440;(async()=>{const o=await L.open('/',W);const {g}=o;let f=o.f;
const st=async t=>{await g.waitForTimeout(900);f=g.frames().find(x=>x===f)||f;console.log(t.padEnd(44),JSON.stringify(await f.evaluate(()=>({p:location.pathname+location.search.slice(0,40)+location.hash,open:document.querySelector('#sheet')?.open,v:document.querySelector('#sheet')?.dataset.v,key:history.state?.key??null,len:history.length,y:Math.round(scrollY),h1:document.querySelector('h1')?.innerText.slice(0,18)}))))};
const open=async(t='Your own test')=>{await f.evaluate(t=>[...document.querySelectorAll('[data-open]')].find(b=>b.innerText.includes(t)).click(),t)};
await f.evaluate(()=>[...document.querySelectorAll('a')].find(a=>a.getAttribute('href')==='backtest').click());await g.waitForTimeout(1500);f=await o.find();await st('from the Dashboard');
await f.evaluate(()=>document.querySelector('[data-open]').scrollIntoView({block:'center',behavior:'instant'}));await g.waitForTimeout(400);await st('at the buttons');
await open();await st('opened');await g.goBack();await st('Back');await g.goForward();await st('Forward');await g.keyboard.press('Escape');await st('Esc');
await open('My tests');await st('My tests');await f.evaluate(()=>document.querySelector('#sheet [data-shut]').click());await st('X');
await open();await g.waitForTimeout(300);await f.evaluate(()=>{const s=document.querySelector('#sheet');s.dispatchEvent(new MouseEvent('click',{bubbles:true}))});await st('on the dark part');
await f.evaluate(()=>{document.querySelector('[data-open]').click();document.querySelector('#sheet').close();});await new Promise(r=>setTimeout(r,0));await open();await st('closed and opened at once');
// run a test
await f.evaluate(()=>{const i=document.querySelector('#sheet input[name=o-shares][value="25"]');i.click();document.querySelector('#o-go').click()});
for(let i=0;i<120;i++){await g.waitForTimeout(500);if(await f.evaluate(()=>/Your result/.test(document.querySelector('#o-stat').innerText)))break}
await st('ran 25 shares');await g.goBack();await st('Back');await g.goForward();await st('Forward');await g.reload();f=await o.find();await st('reload');await g.goBack();await st('Back');
await g.goBack();await g.waitForTimeout(1500);f=await o.find();await st('Back to the Dashboard');
f=await o.go('/backtest?test=1~shares_25');await st('by address');await g.keyboard.press('Escape');await st('Esc');await open();await st('opened by hand');await g.goBack();await st('Back');await g.goBack();await g.waitForTimeout(1500);f=await o.find();await st('Back leaves');
console.log(o.errs);await o.b.close()})();
