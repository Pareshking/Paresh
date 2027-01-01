const W=[2,3,4,5,7,8,11,12,16,17];const L=page.url().includes('portfolio')?W:[5];
for(const i of L){const e=(await frame.evaluateHandle(i=>[...document.querySelectorAll('input[type=range]')].filter(x=>x.offsetParent)[i],i)).asElement();
const Y=()=>e.evaluate(x=>{const r=x.getBoundingClientRect();return r.y+r.height/2});let tr=[];
for(let k=0;k<8;k++){const y=await Y();tr.push(Math.round(y));if(y>200&&y<650)break;await page.mouse.move(195,400);await page.mouse.wheel(0,y-420);await page.waitForTimeout(700)}
const out=[];for(const [fx,fy] of [[.5,.3],[.5,.5],[.5,.7],[.25,.5],[.8,.5]]){const b=await e.evaluate(x=>{const r=x.getBoundingClientRect();return [r.x,r.y,r.width,r.height]});const y=b[1]+b[3]*fy;if(y<110||y>770)continue;await page.touchscreen.tap(b[0]+b[2]*fx,y);await page.waitForTimeout(300);out.push((await e.evaluate(x=>x.getAttribute('aria-valuetext'))||'').slice(0,32))}
log(i,new Set(out).size>1?'MOVES':'STILL',tr.join(','),out.join(' # '))}
