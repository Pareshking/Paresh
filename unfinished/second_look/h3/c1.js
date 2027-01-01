const ctx=page.context(); await ctx.grantPermissions(['clipboard-read','clipboard-write']).catch(()=>{});
const txt=()=>frame.evaluate(()=>({h1:document.querySelector('h1').innerText.replace(/\s+/g,' '),cnt:document.querySelector('th.cnt').innerText.replace(/\s+/g,' '),ch:document.querySelector('#chosen').innerText.replace(/\s+/g,' ').slice(0,250),url:location.search,say:document.querySelector('#say')?.innerText}));
// pair then link, file
await frame.click('#fa-traded');await frame.click('.fb button.ch[data-k="traded"][data-v="30"]');await frame.click('#fa-growth');await frame.click('.fb button.ch[data-k="profit"][data-v="20"]');await frame.click('th button[data-sort="c6"]');await page.waitForTimeout(300);
log(JSON.stringify(await txt()));
await frame.click('.side button[data-do="link"]');await page.waitForTimeout(500);log('clip',await page.evaluate(()=>navigator.clipboard.readText()).catch(e=>String(e)),JSON.stringify(await txt()));
const dl=page.waitForEvent('download',{timeout:5000}).catch(()=>null);await frame.click('.side button[data-do="file"]');const d=await dl;if(d){const p='/tmp/claude-0/s/023438141657/scratchpad/audit2/h3/dl_'+d.suggestedFilename();await d.saveAs(p);log('file',p)}else log('no download');
await frame.click('.side button[data-do="keep"]');await page.waitForTimeout(500);log('keep',JSON.stringify(await txt()),await frame.evaluate(()=>document.querySelector('#notices').innerText),await frame.evaluate(()=>document.querySelector('.fb').innerText.slice(0,400)));
await frame.click('#fa-ready');await page.waitForTimeout(200);log('ready',await frame.evaluate(()=>document.querySelector('.fb').innerText.replace(/\n/g,' / ').slice(0,600)));
await page.goBack();await page.waitForTimeout(1200);log('back',page.url());
