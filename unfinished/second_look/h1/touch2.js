const n=await frame.evaluate(()=>[...document.querySelectorAll('input[type=range]')].filter(x=>x.offsetParent).length);
for(let i=0;i<n;i++){const e=(await frame.evaluateHandle(i=>[...document.querySelectorAll('input[type=range]')].filter(x=>x.offsetParent)[i],i)).asElement();
await e.evaluate(x=>x.scrollIntoView({block:'center'}));await page.waitForTimeout(400);const out=[];
for(const f of [.2,.5,.8]){const bb=await e.boundingBox();await page.touchscreen.tap(bb.x+bb.width*f,bb.y+bb.height/2);await page.waitForTimeout(200);out.push((await e.evaluate(x=>x.getAttribute('aria-valuetext'))||'').slice(0,45))}
log(i,(await e.getAttribute('aria-label')).slice(0,40)+' => '+(new Set(out).size>1?'moves':'STILL')+' '+out.join(' ## '))}
