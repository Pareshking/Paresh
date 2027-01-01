const P='/tmp/claude-0/s/023438141657/scratchpad/audit2/h3/';await page.waitForTimeout(3000);await page.screenshot({path:P+'dt_ch.png'});
for(const y of [200,500,900]){await frame.evaluate(y=>scrollTo(0,y),y);await page.waitForTimeout(600);await page.screenshot({path:P+'dt_ch'+y+'.png'})}
log(await frame.evaluate(()=>{const e=[...document.querySelectorAll('header,nav,.bar,.top')].slice(0,6);return e.map(x=>x.tagName+'.'+x.className+' '+getComputedStyle(x).backgroundColor+' '+getComputedStyle(x).color+' '+getComputedStyle(x).mixBlendMode).join('\n')}));
