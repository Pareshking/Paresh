const reqs=[];page.on('request',r=>{const u=r.url();if(!/fonts|static\/js|\.css/.test(u))reqs.push(r.method()+' '+u.slice(21,160)+(r.postData()?' BODY '+r.postData().slice(0,200):''))});
const M=()=>frame.evaluate(()=>document.querySelector('main').innerText.replace(/\n{2,}/g,'\n'));
const sec=(t,x)=>log('\n########',t,page.url().slice(21),'\n'+x);
const b=async s=>{await frame.click(s);await page.waitForTimeout(700)};
// one by typing
await frame.type('#q','hdfcb',{delay:20});await page.waitForTimeout(500);sec('typed hdfcb',await frame.evaluate(()=>document.querySelector('#q').parentElement.innerText.slice(0,400)));
await page.keyboard.press('Enter');await page.waitForTimeout(1200);sec('ONE',(await M()).slice(0,3500));
// unknown
await frame.fill('#q','QWERTZ');await page.waitForTimeout(400);sec('unknown typed',await frame.evaluate(()=>document.querySelector('#q').parentElement.parentElement.innerText.slice(0,500)));await page.keyboard.press('Enter');await page.waitForTimeout(800);sec('unknown enter',(await M()).slice(0,900));
log('REQS\n'+reqs.join('\n'));
