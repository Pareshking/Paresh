const views=[];
log(views.join('\n'));
const num=s=>{s=s.replace(/−/g,'-').replace(/[,+%₹]/g,'').trim();return /^-?[\d.]+$/.test(s)?+s:null};
for(const v of ['Overview','Returns','The rules','Growth']){
 await frame.click('#sets label:has-text("'+v+'")');await page.waitForTimeout(300);
 const keys=await frame.evaluate(()=>[...document.querySelectorAll('th button[data-sort]')].map(b=>b.dataset.sort));
 log('##',v,keys.join(','));
 for(const k of keys){for(let t=0;t<3;t++){await frame.click(`th button[data-sort="${k}"]`);await page.waitForTimeout(200);
  const all=await frame.$('button:text-matches("^All \\\\d")'); if(all){await all.click();await page.waitForTimeout(200)}
  const r=await frame.evaluate(k=>({th:document.querySelector(`th button[data-sort="${k}"]`).closest('th').getAttribute('aria-sort'),c:[...document.querySelectorAll('tr.r')].map(t=>t.querySelector(`td.k-${k}`)?.innerText??t.querySelector('th').innerText),n:document.querySelectorAll('tr.r').length}),k);
  const n=r.c.map(num);let up=0,dn=0,last=null,nonMid=0,firstNon=-1,lastNon=-1;r.c.forEach((x,i)=>{if(n[i]===null){if(firstNon<0)firstNon=i;lastNon=i}});for(const x of n){if(x===null)continue;if(last!==null){if(x>last)up++;if(x<last)dn++}last=x}
  const kinds={};r.c.forEach((x,i)=>{if(n[i]===null)kinds[x]=(kinds[x]||0)+1});
  log(k,t,r.th,'rows',r.n,'up',up,'down',dn,'first',r.c.slice(0,3).join(';').replace(/\n/g,' '),'last',r.c.slice(-2).join(';').replace(/\n/g,' '),'nonnum',firstNon,lastNon,JSON.stringify(kinds).slice(0,260),await frame.evaluate(()=>location.search));
 }}}
