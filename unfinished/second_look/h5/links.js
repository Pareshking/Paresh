const L=require('./lib.js'),fs=require('fs');(async()=>{const o=await L.open('/');const {g}=o;const out={};
for(const p of ['/','/actions','/screener','/portfolio','/market','/indices','/sectors','/watchlist','/backtest','/data','/guide','/stock?stock=DIVISLAB','/stock?stock=KOTAKBANK','/stock?stock=BANKBARODA']){const f=await o.go(p);await f.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));await g.waitForTimeout(500);
out[p]=await f.evaluate(()=>[...document.querySelectorAll('a[href]')].map(a=>[a.getAttribute('href'),a.innerText.replace(/\s+/g,' ').trim().slice(0,70)]));
out[p+' ids']=await f.evaluate(()=>[...document.querySelectorAll('[id]')].map(e=>e.id))}
fs.writeFileSync('h5/links.json',JSON.stringify(out));await o.b.close()})();
