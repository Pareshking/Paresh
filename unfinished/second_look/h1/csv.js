await frame.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));
await frame.locator('#csv').setInputFiles('h1/hold.csv'); await page.waitForTimeout(1200);
log(await frame.evaluate(()=>{const t=document.body.innerText;const i=t.indexOf('\nYours\n',t.indexOf('nearer the line'));return t.slice(i,i+1500).replace(/\n+/g,' ~ ')}));
log(await frame.evaluate(()=>localStorage.getItem('mt_holdings_v1')+' '+localStorage.getItem('mt_holdings_count_v1')));
