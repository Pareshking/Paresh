const fs=await import('fs'); const nm=(await page.url()).split('/').pop().split('?')[0]||'dash';
fs.writeFileSync('/tmp/claude-0/s/023438141657/scratchpad/audit2/h3/fig_'+nm+'.json',await frame.evaluate(()=>JSON.stringify(window.__newlook.S.at.data)));
