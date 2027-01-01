const fs=await import('fs'); const nm=(await page.url()).split('/').pop().split('?')[0]||'dash';
fs.writeFileSync('/tmp/claude-0/s/023438141657/scratchpad/audit2/h3/'+nm+'.html',await frame.evaluate(()=>document.documentElement.outerHTML));
log(frame.url(), await frame.evaluate(()=>JSON.stringify([...document.scripts].map(x=>[x.id,x.type,x.src,x.textContent.length]))));
log(await frame.evaluate(()=>JSON.stringify(Object.keys(window).slice(-60))));
