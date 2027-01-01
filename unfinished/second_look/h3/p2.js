const P='/tmp/claude-0/s/023438141657/scratchpad/audit2/h3/';
await frame.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));await page.waitForTimeout(500);
await frame.evaluate(()=>document.querySelector('#alltab').scrollIntoView({block:'start'}));await page.waitForTimeout(500);await page.evaluate(()=>{});await page.screenshot({path:P+'m_dat1.png'});
await frame.evaluate(()=>document.querySelector('#steptab').scrollIntoView({block:'start'}));await page.waitForTimeout(500);await page.screenshot({path:P+'m_dat2.png'});
