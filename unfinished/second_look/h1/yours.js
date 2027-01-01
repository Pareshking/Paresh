const shot=async n=>page.screenshot({path:'h1/y_'+n+'.png'});
const get=()=>frame.evaluate(()=>{const s=document.querySelector('#yours')?.closest('section')||document.querySelector('#yours');return (s?s.innerText:'none').replace(/\n+/g,' ~ ').slice(0,4200)});
const ta=frame.locator('textarea').first(); log('textarea',await ta.count());
await ta.fill('Titan 5 @ 3500\nSHYAMMETL 10\nSigma Advanced 20 @ 1000\nGujarat Gas 3\nFoobar 4\nEICHERMOT 2\nAnand Rathi\nBafna 10\nHDFC 7\nCupid 50\nReliance -3\nTCS 1,000');
await frame.locator('#go').click(); await page.waitForTimeout(1200); log(await get()); log(page.url());
await frame.evaluate(()=>document.querySelector('#yours').scrollIntoView()); await page.waitForTimeout(400); await shot('a');
log('LS',await frame.evaluate(()=>JSON.stringify(Object.fromEntries(Object.entries(localStorage))).slice(0,900)));
log('BUTTONS',await frame.evaluate(()=>[...document.querySelectorAll('button')].filter(b=>b.offsetParent&&b.innerText.trim()!=='Figures').map(b=>b.innerText.trim()+'#'+b.id).join(' | ')));
