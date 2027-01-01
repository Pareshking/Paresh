const fs=await import('fs'); const u=JSON.parse(fs.readFileSync('/tmp/claude-0/s/023438141657/scratchpad/audit2/h3/ui1.json'));
let seed=7;const rnd=n=>{seed=(seed*1103515245+12345)%2147483648;return seed%n};
const P=u.filter(x=>!/mine|data-r/.test(x.sel)); let bad=0,n=0; const ex=[];
const click=async x=>{await frame.click('#fa-'+x.t);await page.waitForTimeout(60);await frame.click('.fb button.ch'+x.sel);await page.waitForTimeout(90)};
for(let i=0;i<130;i++){const a=P[rnd(P.length)],b=P[rnd(P.length)];if(a.sel===b.sel)continue;
 const ka=a.sel.match(/data-k="(\w+)"/)[1],kb=b.sel.match(/data-k="(\w+)"/)[1];
 await click(a);await click(b);
 const s=await frame.evaluate(()=>({c:parseInt(document.querySelector('th.cnt').innerText.replace(/,/g,'')),rows:document.querySelectorAll('tr.r').length,ch:document.querySelector('#chosen').innerText.replace(/\s+/g,' ').slice(0,200),empty:document.querySelectorAll('tr.r').length?'':(document.querySelector('#rows')||document.body).innerText.replace(/\s+/g,' ').slice(0,300)}));
 const A=new Set(a.rowsyms),B=b.rowsyms;let w; if(ka===kb&&/size|sector|rule$|ahead/.test(ka)) w= ka==='ahead'||ka==='rule'?null:A.size+B.length; else if(ka===kb) w=null; else w=B.filter(x=>A.has(x)).length;
 n++; if(w!==null&&w!==s.c){bad++;log('BAD',a.tx,'+',b.tx,'page',s.c,'want',w,s.ch)} else if(w===null) log('same key',ka,a.tx,'+',b.tx,'->',s.c,s.ch); if(s.c===0&&ex.length<3){ex.push(1);log('EMPTY',a.tx,b.tx,s.empty)}
 // clear
 const cl=await frame.$('#chosen button:has-text("Clear")'); if(cl) await cl.click(); await page.waitForTimeout(80);
 const c=await frame.evaluate(()=>document.querySelector('th.cnt').innerText.slice(0,10)); if(!/^750 sh/.test(c)){log('not cleared',c,s.ch);}
}
log('pairs',n,'bad',bad);
