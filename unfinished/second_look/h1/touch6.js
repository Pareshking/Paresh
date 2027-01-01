const L=page.url().includes('portfolio')?[5,2,4,7,12]:[5];
for(const i of L){const e=(await frame.evaluateHandle(i=>[...document.querySelectorAll('input[type=range]')].filter(x=>x.offsetParent)[i],i)).asElement();
const Y=()=>e.evaluate(x=>{const r=x.getBoundingClientRect();return r.y+r.height/2});
for(let k=0;k<12;k++){const y=await Y();if(y>200&&y<650)break;await page.mouse.move(195,400);await page.mouse.wheel(0,y-420);await page.waitForTimeout(900)}
await page.waitForTimeout(600);
const b=await e.boundingBox();const px=b.x+b.width*.5,py=b.y+b.height*.4;
const st=()=>e.evaluate(x=>({v:x.value,min:x.min,max:x.max,t:(x.getAttribute('aria-valuetext')||'').slice(0,40)}));
const hit=await e.evaluate(x=>{const r=x.getBoundingClientRect();const t=document.elementFromPoint(r.x+r.width/2,r.y+r.height*.4);return t&&(t.tagName+'.'+(t.className.baseVal??t.className))});
const iy=await Y();
log(i,'frameY',Math.round(iy),'pageY',Math.round(b.y+b.height/2),'hit',hit,'before',JSON.stringify(await st()));
await page.touchscreen.tap(px,py);await page.waitForTimeout(400);log('   tap',JSON.stringify(await st()),'y now',Math.round(await Y()));
await page.mouse.click(px,py);await page.waitForTimeout(400);log('   click',JSON.stringify(await st()));
await page.mouse.click(b.x+b.width*.25,py);await page.waitForTimeout(400);log('   click left',JSON.stringify(await st()));
await page.screenshot({path:'h1/touch_'+i+'.png'});}
