const B=page.url().split('/screener')[0];const all={};
for(const a of ['/screener?open=BOSCHLTD','/screener?list=small','/watchlist','/guide','/data']){await page.goto(B+a,{waitUntil:'domcontentloaded'});await page.waitForTimeout(3300);
 for(const x of page.frames()){try{const L=await x.evaluate(()=>{document.querySelectorAll('details').forEach(d=>d.open=true);return document.body.innerText.length>900?[...document.querySelectorAll('a[href]')].map(e=>[e.getAttribute('href'),e.innerText.replace(/\s+/g,' ').slice(0,40)]):[]});for(const [h,t] of L){(all[h]??=[a,t])}}catch{}}}
const ks=Object.keys(all);const ext=ks.filter(k=>/^https?:/.test(k)&&!k.includes('127.0.0.1')),hash=ks.filter(k=>k.startsWith('#')),int=ks.filter(k=>!/^https?:/.test(k)&&!k.startsWith('#')&&!/^mailto|^data:|^javascript/.test(k));
log('links',ks.length,'ext',ext.length,ext.slice(0,12).map(u=>{try{return new URL(u).host}catch{return 'bad'}}).join(' '),'hash',hash.slice(0,20).join(' '));
const seen={};const pick=[];for(const k of int){const p=k.split(/[?#]/)[0];seen[p]=(seen[p]||0)+1;if(seen[p]<=(/stock/.test(p)?3:6))pick.push(k)}
log('paths',JSON.stringify(seen));
log('pick',JSON.stringify(pick.slice(0,60).map(k=>[k,all[k]])));
