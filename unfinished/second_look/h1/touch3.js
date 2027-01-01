const S=i=>frame.evaluateHandle(i=>[...document.querySelectorAll('input[type=range]')].filter(x=>x.offsetParent)[i],i);
const n=await frame.evaluate(()=>[...document.querySelectorAll('input[type=range]')].filter(x=>x.offsetParent).length);
for(let i=0;i<n;i++){const e=(await S(i)).asElement();await e.evaluate(x=>x.scrollIntoView({block:'center'}));await page.waitForTimeout(350);
const info=await e.evaluate(x=>{const r=x.getBoundingClientRect(),p=x.parentElement,q=p.getBoundingClientRect();const t=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return {cls:x.className,box:[r.x,r.y,r.width,r.height].map(Math.round),par:p.tagName+'.'+p.className,pbox:[q.x,q.y,q.width,q.height].map(Math.round),hit:t?t.tagName+'.'+(t.className.baseVal??t.className):null,pe:getComputedStyle(x).pointerEvents}});
const out=[];const big=info.box[3]>=20?info.box:info.pbox;
for(const [fx,fy] of [[.5,.15],[.5,.5],[.5,.85],[.2,.5],[.8,.5]]){await e.evaluate(x=>x.scrollIntoView({block:'center'}));await page.waitForTimeout(80);const y=big[1]+big[3]*fy;if(y<100||y>775)continue;await page.touchscreen.tap(big[0]+big[2]*fx,y);await page.waitForTimeout(200);out.push((await e.evaluate(x=>x.getAttribute('aria-valuetext'))||'').slice(0,28))}
log(i,(await e.getAttribute('aria-label')).slice(0,34)+' => '+(new Set(out).size>1?'moves':'STILL')+' '+JSON.stringify(info)+' '+out.join(' # '))}
