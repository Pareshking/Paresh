// list all filters: open each tab and print the choices
for(const t of ['ready','size','sector','place','high','change','ahead','growth','times','traded','rules']){
 await frame.click('#fa-'+t); await page.waitForTimeout(250);
 log('--',t, await frame.evaluate(()=>[...document.querySelectorAll('.fb button,.fb input,.fb select')].map(b=>b.tagName[0]+':'+Object.entries(b.dataset).map(x=>x.join('=')).join(',')+':'+(b.innerText||b.placeholder||b.value||'').replace(/\s+/g,' ')+(b.getAttribute('aria-pressed')?'['+b.getAttribute('aria-pressed')+']':'')).join(' | ')));
 log('   text:', await frame.evaluate(()=>document.querySelector('.fb').innerText.replace(/\n/g,' / ').slice(0,900)));
}
