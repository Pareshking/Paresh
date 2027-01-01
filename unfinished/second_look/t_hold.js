const f=await frame.$('#csv')||null;log('input',!!f);await frame.evaluate(()=>document.querySelectorAll('#mine details').forEach(d=>d.open=true));
await (await frame.$('#csv')).setInputFiles('/tmp/claude-0/s/023438141657/scratchpad/audit2/hold.csv');await page.waitForTimeout(1500);
log((await frame.evaluate(()=>document.querySelector('#mine').innerText)).replace(/\s+/g,' ').slice(0,700));
