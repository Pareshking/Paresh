const qs=await frame.evaluate(()=>[...document.querySelectorAll('button')].map(b=>b.innerText.trim()).filter(t=>/\?$/.test(t)||/^One at random$|^Coming in|^Leaving|^Any share|^Figures$|^Ask/.test(t)));
log(JSON.stringify(qs));
const main=()=>frame.evaluate(()=>document.querySelector('main').innerText);
let prev=await main();
for(const q of qs.filter(x=>/\?$/.test(x)).slice(0,14)){
  const h=await frame.evaluateHandle(q=>[...document.querySelectorAll('button')].find(b=>b.innerText.trim()===q),q); try{await h.asElement().click({timeout:3000})}catch(e){log('cannot click',q);continue} await page.waitForTimeout(700);
  const now=await main(); const P=new Set(prev.split('\n')); log('\n#### ',q,await frame.evaluate(()=>location.search+location.hash),'\n'+now.split('\n').filter(x=>x.trim()&&!P.has(x)).join('\n').slice(0,2500)); 
}
