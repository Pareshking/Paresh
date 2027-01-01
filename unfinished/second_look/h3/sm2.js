for(const t of ['times','traded','rules']){
 await page.goto(page.url().split('?')[0]+'?list=small',{waitUntil:'domcontentloaded'});await page.waitForTimeout(3500);
 let f=page.frames().length?null:null;for(const x of page.frames()){try{if(await x.evaluate(()=>!!document.querySelector('tr.r')))f=x}catch{}}
 await f.click('#fa-'+t);await page.waitForTimeout(300);
 const sels=await f.evaluate(()=>[...document.querySelectorAll('.fb button.ch')].map(b=>[Object.entries(b.dataset).map(x=>`[data-${x[0]}="${x[1]}"]`).join(''),b.innerText.replace(/\s+/g,' '),b.disabled,b.getAttribute('aria-pressed')]));
 for(const [s,tx,dis,pr] of sels){ if(dis){log(t,tx,'DISABLED');continue}
  await f.click('.fb button.ch'+s);await page.waitForTimeout(250);
  const all=await f.$('button:text-matches("^All \\\\d")'); if(all){try{await all.click();await page.waitForTimeout(250)}catch{}}
  const r=await f.evaluate(s=>({p:document.querySelector('.fb button.ch'+s)?.getAttribute('aria-pressed'),open:!!document.querySelector('.fb button.ch'+s),cnt:document.querySelector('th.cnt')?.innerText.replace(/\s+/g,' ').slice(0,40),rows:document.querySelectorAll('tr.r').length,ch:document.querySelector('#chosen')?.innerText.replace(/\s+/g,' ').slice(0,80)}),s);
  log(t,tx,JSON.stringify(r));
  const b=await f.$('.fb button.ch'+s); if(b){await b.click();await page.waitForTimeout(200)} else {await f.click('#fa-'+t);await page.waitForTimeout(200);const b2=await f.$('.fb button.ch'+s);if(b2)await b2.click()}
  await page.waitForTimeout(150);const o=await f.evaluate(()=>document.querySelector('th.cnt')?.innerText.replace(/\s+/g,' ').slice(0,30)); if(!/^469/.test(o||''))log('   after unpress',o);
 }}
