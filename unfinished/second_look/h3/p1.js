const P='/tmp/claude-0/s/023438141657/scratchpad/audit2/h3/';
await page.screenshot({path:P+'m_scr1.png'});
log('head',await frame.evaluate(()=>document.querySelector('thead').innerText.replace(/\s+/g,' ')+' // '+[...document.querySelectorAll('tr.r')].slice(0,3).map(x=>x.innerText.replace(/\s+/g,' ')).join(' // ')));
await frame.click('#openf').catch(e=>log(String(e).slice(0,150)));await page.waitForTimeout(600);await page.screenshot({path:P+'m_scr2.png'});
log('filters open',await frame.evaluate(()=>[...document.querySelectorAll('button')].filter(b=>b.offsetParent&&/show|done|close|apply|see/i.test(b.innerText)).map(b=>b.innerText).join(' | ')));
await page.keyboard.press('Escape');await page.waitForTimeout(500);
const r=await frame.$('tr.r[data-s="LAURUSLABS"]');await r.scrollIntoViewIfNeeded();const bb=await r.boundingBox();log('row',JSON.stringify(bb));await page.touchscreen.tap(bb.x+bb.width-60,bb.y+bb.height-12);await page.waitForTimeout(900);await page.screenshot({path:P+'m_scr3.png'});
log('opened',page.url(),await frame.evaluate(()=>{const n=document.querySelector('tr.r[data-s="LAURUSLABS"]')?.nextElementSibling;return n?n.className+' '+n.innerText.slice(0,120):'none'}));
