log('closed folds holding sliders',await frame.evaluate(()=>[...document.querySelectorAll('input[type=range]')].filter(x=>x.offsetParent).map((x,i)=>x.closest('details:not([open])')?i:null).filter(x=>x!==null).join(',')));
await frame.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));await page.waitForTimeout(1200);
const n=await frame.evaluate(()=>[...document.querySelectorAll('input[type=range]')].filter(x=>x.offsetParent).length);let ok=0;const still=[];
for(let i=0;i<n;i++){const e=(await frame.evaluateHandle(i=>[...document.querySelectorAll('input[type=range]')].filter(x=>x.offsetParent)[i],i)).asElement();
const Y=()=>e.evaluate(x=>{const r=x.getBoundingClientRect();return r.y+r.height/2});
for(let k=0;k<12;k++){const y=await Y();if(y>200&&y<650)break;await page.mouse.move(195,400);await page.mouse.wheel(0,y-420);await page.waitForTimeout(500)}
await page.waitForTimeout(300);const out=[];let hit='';
for(const [fx,fy] of [[.5,.3],[.5,.5],[.5,.7],[.25,.5],[.8,.5]]){const b=await e.boundingBox();const y=b.y+b.height*fy;if(y<110||y>770)continue;hit=await frame.evaluate(([x,y])=>{const t=document.elementFromPoint(x,y);return t&&t.tagName},[b.x+b.width*fx,y]);await page.touchscreen.tap(b.x+b.width*fx,y);await page.waitForTimeout(220);out.push((await e.evaluate(x=>x.getAttribute('aria-valuetext'))||'').slice(0,40))}
if(new Set(out).size>1)ok++;else still.push(i+' '+(await e.getAttribute('aria-label'))+' ['+hit+'] '+out.join(' # '))}
log('MOVES',ok,'of',n,'| STILL',still.join(' || '));
