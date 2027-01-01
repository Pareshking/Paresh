const n=await frame.evaluate(()=>[...document.querySelectorAll('input[type=range]')].filter(x=>x.offsetParent).length);const still=[];let ok=0;
for(let i=0;i<n;i++){const e=(await frame.evaluateHandle(i=>[...document.querySelectorAll('input[type=range]')].filter(x=>x.offsetParent)[i],i)).asElement();
const settle=async()=>{let a=null;for(let k=0;k<40;k++){const y=await e.evaluate(x=>x.getBoundingClientRect().y);if(a!==null&&Math.abs(y-a)<.5)break;a=y;await page.waitForTimeout(150)}};
await e.evaluate(x=>x.scrollIntoView({block:'center',behavior:'instant'}));await settle();const out=[];
for(const [fx,fy] of [[.5,.25],[.5,.5],[.5,.75],[.25,.5],[.8,.5]]){const b=await e.evaluate(x=>{const r=x.getBoundingClientRect();return [r.x,r.y,r.width,r.height]});const y=b[1]+b[3]*fy;if(y<110||y>770)continue;await page.touchscreen.tap(b[0]+b[2]*fx,y);await settle();out.push((await e.evaluate(x=>x.getAttribute('aria-valuetext'))||'').slice(0,40))}
if(new Set(out).size>1)ok++;else still.push(i+' '+(await e.getAttribute('aria-label'))+' '+out.join(' # '))}
log('MOVES',ok,'of',n,'| STILL',still.join(' || '));
