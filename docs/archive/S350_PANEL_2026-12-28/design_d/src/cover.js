// is any dot hidden under a word? node cover.js [widths]. Every chart, three lists, light
const {chromium}=require('playwright'),path=require('path');
(async()=>{const b=await chromium.launch();let n=0,seen=0;const at={};
for(const w of (process.argv[2]||'320,360,390,412,430,768,1440').split(','))for(const l of ['total_market','nifty_1000','smaller_companies']){const p=await b.newPage({viewport:{width:+w,height:900},reducedMotion:'reduce'});
 await p.goto('file://'+(process.env.FILE||path.join(__dirname,'..','dashboard.html'))+`?day=today&list=${l}&strip=0`);await p.waitForTimeout(300);await p.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));await p.waitForTimeout(400);
 for(const q of ['sell','did']){if(q==='did'){await p.evaluate(()=>document.querySelector('input[name=ask][value=did]').click());await p.waitForTimeout(200)}
 const r=await p.evaluate(q=>{const o=[];let k=0;document.querySelectorAll(q==='did'?'#c-beads svg':'svg').forEach(s=>{const T=[...s.querySelectorAll('text')].filter(t=>t.textContent.trim()&&!t.closest('.cur')).map(t=>[t.textContent,t.getBoundingClientRect()]);
  s.querySelectorAll('circle').forEach(c=>{if(c.closest('.cur'))return;const r=c.getBoundingClientRect();if(r.width<4||getComputedStyle(c).opacity==='0')return;k++;for(const[t,a]of T){const x=Math.min(a.right,r.right)-Math.max(a.left,r.left),y=Math.min(a.bottom-3,r.bottom)-Math.max(a.top+3,r.top);if(x>r.width*.35&&y>r.height*.35)o.push(`${s.closest('figure,[id]')?.id}: “${t}” over a dot, ${x.toFixed(0)} by ${y.toFixed(0)}`)}})});return[k,o]},q);
 seen+=r[0];for(const t of new Set(r[1])){n++;console.log(w,l,q,t)}}
 await p.close()}
console.log('dots looked at',seen,'covered',n);await b.close()})();
