const L=require('./lib.js');(async()=>{
let {b,c,g,f}=await L.open('/indices',1440);
await f.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));await g.waitForTimeout(900);
await f.evaluate(()=>{const i=document.querySelector('input[type=search]');i.value='zzz';i.dispatchEvent(new Event('input',{bubbles:true}))});await g.waitForTimeout(400);console.log('zzz:',await f.evaluate(()=>document.querySelector('input[type=search]').closest('details').innerText.replace(/\s+/g,' ').slice(250,700)));
await f.evaluate(()=>{const i=document.querySelector('input[type=search]');i.value='';i.dispatchEvent(new Event('input',{bubbles:true}))});
// is it dear links
const D=await f.evaluate(()=>[...document.querySelectorAll('a,button')].filter(a=>/^Is it dear\?/.test(a.innerText.trim())).map(a=>a.tagName+' '+a.getAttribute('href')));console.log('dear',D);
for(const k of [3,5]){await f.evaluate(k=>{[...document.querySelectorAll('a,button')].filter(a=>/^Is it dear\?/.test(a.innerText.trim()))[k].click()},k);await g.waitForTimeout(1500);console.log(k,g.url(),await f.evaluate(()=>{const s=document.querySelector('select');return [s.options[s.selectedIndex].text,Math.round(s.getBoundingClientRect().top),s.closest('section').innerText.match(/\d+\.\d times\n[^]*?\n[^]*?A year ago[^\n]*/)?.[0].replace(/\s+/g,' ').slice(0,300)]}))}
// sort
const th=await f.evaluate(()=>[...document.querySelectorAll('[aria-label="Every index"] th button')].map(b=>b.innerText.replace(/\s+/g,' ')));console.log(th.length);
for(let i=0;i<0;i++)for(let r=0;r<2;r++){await f.evaluate(i=>document.querySelectorAll('[aria-label="Every index"] th button')[i].click(),i);await g.waitForTimeout(150);console.log(th[i],r,await f.evaluate(i=>{const t=document.querySelector('[aria-label="Every index"] table');const R=[...t.querySelectorAll('tbody tr')].filter(r=>r.cells.length>5);return [R[0],R[1],R[R.length-1]].map(r=>r.cells[0].innerText.replace(/\s+/g,' ').slice(0,26)+' '+r.cells[i].innerText.slice(0,16)).join(' ; ')},i))}
// open a row
await f.evaluate(()=>{const t=document.querySelector('[aria-label="Every index"] table');(t.querySelector('tbody tr button')||t.querySelector('tbody tr')).click()});await g.waitForTimeout(700);console.log('row open:',await f.evaluate(()=>{const t=document.querySelector('[aria-label="Every index"] table');return [...t.querySelectorAll('tbody tr')].slice(0,3).map(r=>r.innerText.replace(/\s+/g,' ').slice(0,500))}),g.url());
// download
const [d]=await Promise.all([g.waitForEvent('download',{timeout:8000}).catch(e=>null),f.evaluate(()=>{const a=[...document.querySelectorAll('a,button')].find(a=>/Save the file/.test(a.innerText));a.click()})]);if(d){await d.saveAs(__dirname+'/pe.csv');console.log('file',d.suggestedFilename())}else console.log('no download');
const ids=await f.evaluate(()=>[...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href')).filter(h=>/^#/.test(h)).map(h=>h+':'+!!document.getElementById(h.slice(1))));console.log([...new Set(ids)]);
console.log('errs',g.errs.filter(x=>!/404/.test(x)));await b.close()})()
