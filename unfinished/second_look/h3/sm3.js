await frame.click('#fa-times');await page.waitForTimeout(400);
log(await frame.evaluate(()=>document.querySelector('.fb').innerText.slice(0,700)));
await page.screenshot({path:'/tmp/claude-0/s/023438141657/scratchpad/audit2/h3/sm3a.png'});
await frame.click('.fb button.ch:nth-of-type(2)');await page.waitForTimeout(500);
await page.screenshot({path:'/tmp/claude-0/s/023438141657/scratchpad/audit2/h3/sm3b.png'});
log('fb after',await frame.evaluate(()=>[...document.querySelectorAll('.fb')].map(x=>x.innerText.slice(0,200)+'|'+x.getBoundingClientRect().height)));
