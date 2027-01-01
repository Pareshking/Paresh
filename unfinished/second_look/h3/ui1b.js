const fs=await import('fs');
const location_=()=>/small/.test(page.url())?"small":"n1000";
const tabs=['ready','size','sector','place','high','change','ahead','growth','times','traded','rules'];
const st=()=>frame.evaluate(()=>({cnt:document.querySelector('th.cnt')?.innerText.replace(/\s+/g,' '),rows:[...document.querySelectorAll('tr.r')].length,chosen:document.querySelector('#chosen')?.innerText.replace(/\s+/g,' ').slice(0,300),url:location.href}));
const btns=()=>frame.evaluate(()=>[...document.querySelectorAll('.fb button.ch')].map(b=>Object.entries(b.dataset).map(x=>`[data-${x[0]}="${x[1]}"]`).join('')+'@@'+(b.innerText||'').replace(/\s+/g,' ')));
const out=[];
for(const t of tabs){await frame.click('#fa-'+t);await page.waitForTimeout(150);
 for(const b of await btns()){const [sel,tx]=b.split('@@');await frame.click('.fb button.ch'+sel);await page.waitForTimeout(200);
  const all=await frame.$('button:text-matches("^All \\\\d")'); if(all){await all.click();await page.waitForTimeout(250)}
  const s=await st(); s.rowsyms=await frame.evaluate(()=>[...document.querySelectorAll('tr.r')].map(x=>x.dataset.s)); out.push({t,sel,tx,...s}); {const nn=parseInt((s.cnt||"").replace(/,/g,""));const tag=tx.replace(/, usually.*/,"").replace(/,/g,"");if(nn!==s.rows||!tag.endsWith(String(nn)))log("DIFF",t,tx,s.cnt,s.rows,s.chosen,s.url.slice(22));}
  // back: press again
  const pressed=await frame.$('.fb button.ch'+sel+'[aria-pressed="true"]'); if(pressed){await pressed.click();await page.waitForTimeout(150)} else log('   NOT PRESSED after click');
  const s2=await st(); if(!/^(1,000|469|750) /.test(s2.cnt||'')) {log('   after unpress:',s2.cnt,s2.chosen); await frame.click('#fa-'+t)}
 }}
fs.writeFileSync('/tmp/claude-0/s/023438141657/scratchpad/audit2/h3/ui1_'+(location_())+'.json',JSON.stringify(out));
log("done",out.length)
