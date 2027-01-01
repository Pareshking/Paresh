const B='http://127.0.0.1:8623';
const go=async u=>{await page.goto(B+u,{waitUntil:'domcontentloaded'});for(let i=0;i<50;i++){await page.waitForTimeout(250);if((await page.evaluate(()=>document.body.innerText.length))>1500)break}await page.waitForTimeout(1500)};
await page.click('#paste');await page.fill('#pasted','ITC, DIVISLAB, HDFCBANK, RATNAVEER, BHEL');await page.click('#addall');await page.waitForTimeout(1500);
log(await page.evaluate(()=>{const c=[...document.querySelectorAll('main input[type=checkbox]')];return c.map(x=>x.outerHTML.slice(0,160)+' :: '+(x.closest('li,tr,div')?.innerText||'').replace(/\n/g,' ').slice(0,60)).join('\n')}));
const c=await page.$$('main input[type=checkbox]');for(const i of [1,2,3]){await c[i].click({force:true}).catch(e=>log(String(e).slice(0,200)));await page.waitForTimeout(200)}
await page.click('button[data-keep]');await page.waitForTimeout(800);
log('LS',await page.evaluate(()=>localStorage.watch+' mine '+localStorage.mine));
for(const s of ['DIVISLAB','ITC','RATNAVEER']){await go('/stock?stock='+s);log('STOCK',s,await page.evaluate(()=>[...document.querySelectorAll('button,a,p,span')].filter(x=>/watchlist|on your list|hold/i.test(x.innerText||'')&&(x.innerText||'').length<160).map(x=>x.tagName+':'+x.innerText.replace(/\n/g,' ')).slice(0,12).join(' // ')))}
await go('/screener?mine=1');log('SCR',await page.evaluate(()=>document.querySelector('h1').innerText.replace(/\s+/g,' ')+' '+[...document.querySelectorAll('tr.r')].map(r=>r.dataset.s).join()));
await go('/actions');log('ACT',await page.evaluate(()=>[...document.querySelectorAll('textarea')].map(x=>x.value).join('|')+document.body.innerText.split('\n').filter(x=>/HDFC|ITC|your/i.test(x)).slice(0,16).join(' // ')));
await go('/');log('DASH',await page.evaluate(()=>document.body.innerText.split('\n').filter(x=>/you hold|ring/i.test(x)).slice(0,10).join(' // ')));
