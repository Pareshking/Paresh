const d=await page.evaluate(()=>{const D=window.__newlook.S.at.data.data;const o={keys:Object.keys(D),sh:D.sh.GLAND,all:D.all};for(const k of Object.keys(D)){const v=D[k];if(v&&typeof v==='object'&&!['sh','names','all'].includes(k))o['k_'+k]=JSON.stringify(v).slice(0,500)}return o});
log(JSON.stringify(d,null,1))
