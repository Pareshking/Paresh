const d=await page.evaluate(()=>{const D=window.__newlook.S.at.data.data;const o={};for(const k of Object.keys(D.g.sector))o[k]=[D.g.sector[k].n,D.g.sector[k].sp];return {o,sec:D.sec}});
log('JJ'+JSON.stringify(d));
