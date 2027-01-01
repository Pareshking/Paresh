const L=require('./lib.js');const W=+process.argv[2]||1440;(async()=>{const o=await L.open('/backtest',W);const {g}=o;let f=o.f;
const T=(s,n=300)=>f.evaluate(([s,n])=>{const e=document.querySelector(s);return e?e.innerText.replace(/\s+/g,' ').slice(0,n):null},[s,n]);
const diff=async(act,sec)=>{const a=await f.evaluate(s=>document.querySelector(s).innerText,sec);await act();await g.waitForTimeout(450);const b=await f.evaluate(s=>document.querySelector(s).innerText,sec);const A=new Set(a.split('\n')),B=b.split('\n').filter(l=>!A.has(l));return B.join(' / ').slice(0,420)};
await f.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));await g.waitForTimeout(800);
const click=(re,sec)=>()=>f.evaluate(([re,sec])=>{const e=[...document.querySelectorAll(sec+' button,'+sec+' label')].find(b=>new RegExp(re).test(b.innerText.trim()));if(!e)return console.log('no '+re);e.click()},[re,sec]);
console.log('VIEW old:',await diff(()=>f.evaluate(()=>{document.querySelector('input[value=old]').click()}),'#stMain,body'));
console.log(' addr',await g.evaluate(()=>location.href));
console.log('VIEW jan:',(await diff(()=>f.evaluate(()=>{document.querySelector('input[value=jan]').click()}),'body')).slice(0,200));
for(const l of ['After tax|After','Before'])console.log('LINE '+l,await diff(click('^('+l+')','#line'),'#line'));
for(const l of ['March 2000','October 2008','March 2020','off'])console.log('HOLD '+l,await diff(click('^'+l+'$','#line'),'#line'));
const n=await f.evaluate(()=>document.querySelectorAll('input.scrub').length);
for(let i=0;i<n;i++){const info=await f.evaluate(i=>{const e=document.querySelectorAll('input.scrub')[i];return [e.getAttribute('aria-label'),e.max,e.closest('section').id]},i);const out=[];
for(const v of [0,Math.round(info[1]/2),+info[1]]){const r=await f.evaluate(([i,v])=>{const e=document.querySelectorAll('input.scrub')[i];const sec=e.closest('section');const a=sec.innerText.split('\n');e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));return [a,e.getAttribute('aria-valuetext')]},[i,v]);await g.waitForTimeout(250);const b=await f.evaluate(i=>{const e=document.querySelectorAll('input.scrub')[i];return [e.closest('section').innerText.split('\n'),e.getAttribute('aria-valuetext')]},i);const A=new Set(r[0]);out.push(v+': '+(b[1]||'')+' || '+b[0].filter(l=>!A.has(l)).join(' / ').slice(0,260))}
console.log('SCRUB',i,info.join('|'));out.forEach(x=>console.log('    ',x))}
console.log('errs',o.errs);await o.b.close()})();
