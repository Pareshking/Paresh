const {chromium}=require('playwright');const path=require('path');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:390,height:844}});p.on('pageerror',e=>console.log(e.message));const f='file://'+path.join(__dirname,'..','dashboard.html');
for(const n of ['2026-12-27T12:00','2026-12-28T18:00','2026-12-28T19:30','2026-12-30T10:00','2026-12-30T20:00','2026-12-31T10:00','2026-12-31T16:00','2027-01-01T10:00','2027-01-05T10:00','2027-01-27T10:00'])for(const l of ['total_market']){
 await p.goto(`${f}?strip=0&now=${n}&list=${l}`);await p.waitForTimeout(150);
 console.log(n,'|',await p.textContent('#h1'),'|',await p.textContent('#warn'),'|',(await p.innerText('#days')).replace(/\n/g,' '),'| DATES',(await p.innerText('#dates')).replace(/\n/g,' '),'|',await p.textContent('[data-t=next]'))}
await b.close()})();
