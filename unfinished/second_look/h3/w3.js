const M=()=>frame.evaluate(()=>document.querySelector('main').innerText.replace(/\n{2,}/g,'\n'));
const cut=(x,a,b)=>{const i=x.indexOf(a),j=x.indexOf(b,i);return x.slice(i<0?0:i,j<0?undefined:j)};
await frame.click('#paste');await page.waitForTimeout(400);
await frame.fill('#pasted','ITC, Cupid; RATNAVEER\nBosch\nHEG, TATAMOTORS, Raymond, zomato, SUZLON, MILKYMIST, ELCIDIN, FOOBAR, CIGNITITEC, DIVISLAB, HINDWAREAP, GRANDOAK, KAPSTON');await frame.click('#addall');await page.waitForTimeout(1800);
let t=await M();log('#### TEN\n'+cut(t,'Watchlist\nYou','Why 10%?').slice(0,9000));
for(const r of ['Month','Year']){await frame.click(`label:has-text("${r}")`);await page.waitForTimeout(700);t=await M();log('#### '+r+' '+page.url().slice(21)+'\n'+cut(t,'This site’s lists','Add a share by').slice(0,3800))}
