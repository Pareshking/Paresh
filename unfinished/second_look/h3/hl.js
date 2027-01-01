const P='/tmp/claude-0/s/023438141657/scratchpad/audit2/h3/';
for(const [u,sel] of [['','h1 [data-do=lists]'],['','h1 [data-g=size]'],['','h1 [data-g=order]']]){
 const q=await frame.$(sel);await q.click();await page.waitForTimeout(900);
 const w=await page.evaluate(()=>innerWidth);
 log(sel,JSON.stringify(await frame.evaluate(()=>({y:scrollY,act:document.activeElement?.innerText?.slice(0,60),open:[...document.querySelectorAll('details[open]')].map(d=>d.querySelector('summary')?.innerText.slice(0,40)),vis:[...document.querySelectorAll('.menu,.pop,dialog[open],[role=dialog],[role=listbox],.ov')].filter(e=>e.getBoundingClientRect().height>10).map(e=>e.className+':'+e.innerText.replace(/\s+/g,' ').slice(0,120)),tab:document.querySelector('[id^=fa-][aria-expanded=true],[id^=fa-][aria-selected=true]')?.innerText}))));
 await page.screenshot({path:P+'hl_'+sel.replace(/\W+/g,'')+'_'+w+'.png'});await page.keyboard.press('Escape');await page.waitForTimeout(300);await frame.evaluate(()=>scrollTo(0,0));}
