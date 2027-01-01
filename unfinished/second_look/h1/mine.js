const B='http://127.0.0.1:8621';
const go=async u=>{await page.goto('about:blank');await page.goto(B+u);await page.waitForTimeout(4500);for(const x of page.frames()){try{if(await x.evaluate(()=>document.body.innerText.length>1200))return x}catch{}}};
const yours=f=>f.evaluate(()=>{const t=document.body.innerText;const i=t.indexOf('\nYours\n',t.indexOf('nearer the line'));return t.slice(i,i+700).replace(/\n+/g,' ~ ')});
const ticks=f=>f.evaluate(()=>[...document.querySelectorAll('input[aria-label^="I hold"]:checked')].map(x=>x.getAttribute('aria-label')).join(','));
await frame.locator('input[aria-label="I hold Laurus Labs"]').first().click({force:true}); await page.waitForTimeout(500);
let f=await go('/actions'); log('ACT after dash tick:',await yours(f));
await f.evaluate(()=>{const b=[...document.querySelectorAll('button')].find(x=>x.innerText.trim()==='Change your list'&&x.offsetParent);b&&b.click()}); await page.waitForTimeout(400);
log('textarea value',await f.evaluate(()=>{const t=document.querySelector('textarea');return t?[t.value,!!t.offsetParent]:null}));
await f.locator('textarea').first().fill('SIGMAADV 20\nLAURUSLABS 3\nTITAN 5'); await f.locator('#go').click(); await page.waitForTimeout(600);
f=await go('/?list=small'); log('small ticks',await ticks(f)); f=await go('/'); log('dash ticks',await ticks(f));
// untick on dashboard
await f.locator('input[aria-label="I hold Sigma Advanced Systems"]').first().click({force:true}); await page.waitForTimeout(300);
f=await go('/actions'); log('ACT after untick:',await yours(f));
f=await go('/portfolio'); log('PF mention',await f.evaluate(()=>(document.body.innerText.match(/.{0,80}(you hold|ticked|yours).{0,80}/gi)||[]).join(' || ')));
f=await go('/actions'); await f.evaluate(()=>{const b=[...document.querySelectorAll('button')].find(x=>/^Forget/.test(x.innerText.trim())&&x.offsetParent);b&&b.click()}); await page.waitForTimeout(600); log('after forget',await yours(f)); f=await go('/'); log('dash ticks',await ticks(f));
// buy price
f=await go('/actions'); await f.locator('textarea').first().fill('Titan 5 @ 3500\nSBIN 10'); await f.locator('#go').click(); await page.waitForTimeout(600);
await f.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true)); await page.waitForTimeout(300);
log('prices',await f.evaluate(()=>{const d=[...document.querySelectorAll('details')].find(x=>/Your buy prices/.test(x.innerText));return d.innerText.replace(/\n+/g,' ~ ')+' inputs '+[...d.querySelectorAll('input')].map(x=>(x.getAttribute('aria-label')||'')+'='+x.value).join(';')}));
