for(const id of ['all','steps']){await frame.evaluate(id=>{const d=document.getElementById(id);d.open=true;d.scrollIntoView()},id);await page.waitForTimeout(900);
 log(id,await frame.evaluate(id=>{const s=document.querySelector(id==='all'?'#alltab':'#steptab');return s.scrollWidth+'/'+s.clientWidth+' '+s.querySelector('tbody tr').innerText.replace(/\s+/g,' ')},id));
 await page.screenshot({path:'/tmp/claude-0/s/023438141657/scratchpad/audit2/dat_'+id+'_'+innerW()+'.png'});}
function innerW(){return page.viewportSize().width}
