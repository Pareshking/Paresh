const B='http://127.0.0.1:8621';
const order=()=>frame.evaluate(()=>[...document.querySelectorAll('input[aria-label^="I hold"]')].filter(x=>x.offsetParent).map(x=>x.getAttribute('aria-label').slice(7,20)).join(','));
const radio=async t=>{await frame.evaluate(t=>{const r=[...document.querySelectorAll('input[type=radio]')].find(x=>((x.closest('label')||document.querySelector('label[for="'+x.id+'"]')||x.parentElement).innerText||'').trim()===t);r.click()},t);await page.waitForTimeout(500)};
log('A',await order()); await radio('Change this month'); log('B',await order()); 
await radio('Mine').catch(e=>log('no radio Mine'));
// tick
await frame.locator('input[aria-label="I hold Laurus Labs"]').first().click({force:true}); await page.waitForTimeout(300);
log('mine',await frame.evaluate(()=>localStorage.getItem('mine')+' '+localStorage.getItem('mt_holdings_v1')));
log('ring',await frame.evaluate(()=>document.querySelectorAll('.ring,[class*=ring],[class*=mine]').length));
await radio('How did they do?'); log('pic2',await frame.evaluate(()=>{const s=[...document.querySelectorAll('svg')].map(x=>x.getAttribute('aria-label')||'').filter(x=>/month|since 31|did/i.test(x));return s.join(' || ').slice(0,900)}));
log(await frame.evaluate(()=>{const h=[...document.querySelectorAll('h2,h3')].find(x=>/one dot each/.test(x.innerText));const s=h.closest('section');return s.innerText.replace(/\n+/g,' ~ ').slice(0,900)}));
// nav anchors
for(const t of ['#list','#market','#today']){await frame.evaluate(t=>{const a=[...document.querySelectorAll('a[href="'+t+'"]')].find(x=>x.offsetParent);a.click()},t);await page.waitForTimeout(900);log(t,page.url(),await frame.evaluate(t=>{const e=document.querySelector(t);return e?Math.round(e.getBoundingClientRect().top):'none'},t))}
await page.goBack();await page.waitForTimeout(800);log('back',page.url());
for(const u of ['/?list=small#market','/?list=nifty1000#list','/actions?list=small#moves','/portfolio?list=small#hold','/portfolio#record','/actions#early','/actions#moves','/portfolio#months','/?list=bogus']){await page.goto('about:blank');await page.goto(B+u);await page.waitForTimeout(5000);let f=null;for(const x of page.frames()){try{if(await x.evaluate(()=>document.body.innerText.length>1200))f=x}catch{}};const id=u.split('#')[1];log(u,'->',page.url(),await f.evaluate(id=>{const e=id&&document.getElementById(id);return [document.querySelector('h1').innerText.slice(0,60),e?Math.round(e.getBoundingClientRect().top):'-',e?(e.innerText||e.id).slice(0,50).replace(/\n/g,' '):'', document.documentElement.scrollTop, [...document.querySelectorAll('input[type=radio]:checked')].map(x=>(x.closest('label')||x.parentElement).innerText.trim()).join('/')]},id))}
