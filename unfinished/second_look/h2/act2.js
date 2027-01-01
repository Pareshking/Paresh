const L=require('./lib.js');(async()=>{
{const {b,g,f}=await L.open('/market',1440);
const R=await f.evaluate(()=>[...document.querySelectorAll('input[type=radio]')].map(i=>[i.name,i.value,i.checked,(i.labels[0]||{}).innerText]));console.log(JSON.stringify(R));
const sec=()=>f.evaluate(()=>{const i=document.querySelector('input[type=radio]');const s=i.closest('section');return s.innerText.replace(/\s+/g,' ').slice(0,1500)});
for(let k=0;k<R.length;k++){await f.evaluate(k=>{const i=document.querySelectorAll('input[type=radio]')[k];(i.labels[0]||i).click()},k);await g.waitForTimeout(500);console.log('--',R[k][3],g.url(),await f.evaluate(k=>{const i=document.querySelectorAll('input[type=radio]')[k];let s=i;for(let n=0;n<6&&s.parentElement;n++){s=s.parentElement;if(s.innerText.length>500)break}return s.innerText.replace(/\s+/g,' ').slice(0,900)},k))}
// header tabs
const tabs=await f.evaluate(()=>[...document.querySelectorAll('a[href^="#"],button')].filter(a=>/^(Today|Money|Shares|Years)$/.test(a.innerText.trim())).map(a=>a.tagName+a.getAttribute('href')+a.innerText));console.log('tabs',tabs);
for(const t of ['Shares','Years','Money','Today']){await f.evaluate(t=>[...document.querySelectorAll('a,button')].find(a=>a.innerText.trim()===t&&a.offsetParent).click(),t);await g.waitForTimeout(1200);console.log(t,g.url(),await f.evaluate(()=>{const e=document.elementFromPoint(400,260);return [e?.innerText?.slice(0,60),Math.round(scrollY)]}))}
const links=await f.evaluate(()=>[...document.querySelectorAll('main a[href], section a[href]')].filter(a=>!a.closest('nav')).map(a=>a.getAttribute('href')+' : '+a.innerText.replace(/\s+/g,' ').slice(0,50)));console.log([...new Set(links)].join('\n'));await b.close()}
})()
