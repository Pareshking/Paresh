// node other_data.js: the pictures on other data. Writes two copies of the page into ../tmp: other.html (figures turned round and past every scale) and holes.html (parts of the data missing), and looks at both at 320, 390 and 1280:
// no label outside its picture or on another, no "undefined" or NaN, each printed total is the sum of the data; with holes only the part that lost its figures says so and all others are drawn.
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),at=f=>path.join(__dirname,f);
const html=fs.readFileSync(at('../portfolio.html'),'utf8'),line=/const FACTS=(\{.*\});\n/.exec(html);
const put=(name,fn)=>{const F=JSON.parse(line[1]);fn(F);const f=at('../tmp/'+name);fs.writeFileSync(f,html.replace(line[0],()=>'const FACTS='+JSON.stringify(F)+';\n'));return f};
const other=put('other.html',F=>{
  F.P4.shares_since_30_september.forEach(r=>{if(r[0]==='SAILIFE')r[3]=3.24;else if(r[0]==='EMIL')r[3]=-2.41;else if(r[4]==='held')r[3]=+(r[3]-.9).toFixed(2)});
  const m=F.P2.months_2026.at(-1);m[1]=-14.2;m[2]=5.1;m[3]=-19.3;F.P2.months_2026[4][3]=21.5;
  F.P24.live_by_day.forEach((r,i,a)=>{const k=i/(a.length-1);r[1]=+(100-22*k).toFixed(2);r[2]=+(100-6*k).toFixed(2)});F.P24.january_to_september_by_day.forEach(r=>{r[1]=+(100+(r[1]-100)*1.4).toFixed(2)});
  F.P27.last_20_days.forEach((r,i)=>{r[3]=i%3?-5.4:3.1});
  F.P9.sectors.forEach(r=>{if(r[0]==='Healthcare'){r[2]=-31;r[3]=-14}if(/^Media/.test(r[0])){r[2]=47;r[3]=17}});
  F.P3.years[0][1]=-14.2;F.P3.years[0][2]=-3.2;F.P3.years[1][1]=88.4;F.P3.years[2][1]=9.1;F.P3.fall_table[0][3]=-56.3;
  F.P26.below_high_live.at(-1)[1]=-21.4;F.P12.limits[3][1]=171;F.P12.each_share[0][3]=9;F.P16.versions[1]=61.2;F.P5.sectors_two_parts[0][2]=6.2;F.P5.sectors_two_parts.at(-1)[1]=-5.7;
  F.P6.one_bar_a_share[0][2]=15.9;F.P13.strips[5][2]=-34;F.P13.strips[5][8]=3.2;F.P13.strips[0][8]=.3;F.P10.sector_by_list[0][12]=52;
  F.P32.months.at(-1)[1]=-18.2;F.P32.months.at(-1)[2]=13.4;F.P23.against_other_indices.find(r=>/^The list/.test(r[0]))[1]=-22;});
const holes=put('holes.html',F=>{delete F.P13;F.P5.sectors_two_parts=null;delete F.P31;F.P16={}});
(async()=>{const b=await chromium.launch();let bad=0,n=0;const no=t=>{bad++;console.log('  '+t)};
 for(const [f,LOST] of [[other,[]],[holes,['c-turn','c-luck','c-exact','t-months']]])for(const w of [320,390,1280])for(const Q of f===other?['','?list=small']:['']){const p=await b.newPage({viewport:{width:w,height:w<700?844:900},reducedMotion:'reduce'}),N=path.basename(f)+' '+w+Q;p.on('pageerror',e=>no(N+' SCRIPT '+e.message));
  await p.goto('file://'+f+Q);await p.evaluate(()=>document.fonts.ready);await p.evaluate(()=>document.querySelectorAll('details').forEach(d=>{d.open=true}));await p.waitForTimeout(500);
  const r=await p.evaluate(()=>{const o=[];document.querySelectorAll('.plot svg').forEach(s=>{const id=s.closest('figure').id,B=s.getBoundingClientRect();if(!B.width)return;const T=[...s.querySelectorAll('text')].filter(t=>!t.closest('.cur')&&t.textContent.trim()).map(t=>({t:t.textContent,r:t.getBoundingClientRect()}));if(T.some(a=>/undefined|NaN|null/.test(a.t)))o.push(id+' WORD');if(/undefined|NaN/.test(s.getAttribute('aria-label')+s.innerHTML))o.push(id+' NaN');
     T.forEach((a,i)=>{if(a.r.left<B.left-2||a.r.right>B.right+2||a.r.bottom>B.bottom+3||a.r.top<B.top-3)o.push(id+' OUT '+a.t);T.slice(i+1).forEach(q=>{const x=Math.min(a.r.right,q.r.right)-Math.max(a.r.left,q.r.left),y=Math.min(a.r.bottom,q.r.bottom)-Math.max(a.r.top,q.r.top);if(x>1&&y>5)o.push(id+' HIT '+a.t+' / '+q.t)})})});
     document.querySelectorAll('.sr').forEach(s=>{const R=[...s.querySelectorAll('em,b,small,.sw1 span,.sw2,.hd div')].filter(e=>e.checkVisibility()&&e.textContent.trim()).map(e=>{const g=document.createRange();g.selectNodeContents(e);return[e.textContent,g.getBoundingClientRect()]});R.forEach(([t,a],i)=>{if(a.left<-1||a.right>innerWidth+1)o.push('sector OUT '+t);R.slice(i+1).forEach(([u,q])=>{const x=Math.min(a.right,q.right)-Math.max(a.left,q.left),y=Math.min(a.bottom,q.bottom)-Math.max(a.top,q.top);if(x>1&&y>5&&!t.includes(u)&&!u.includes(t))o.push('sector HIT '+t+' / '+u)})})});
     return{o:[...new Set(o)],lost:[...document.querySelectorAll('.lost')].map(e=>(e.closest('figure,table')||e).id||e.closest('[id]').id),drawn:document.querySelectorAll('.plot svg').length,tot:document.querySelector('#c-who')?.textContent.match(/[+−][\d.]+(?=points from)/g),tabs:!!document.querySelector('.stops [aria-current]')}});
  n++;r.o.forEach(x=>no(N+' '+x));if(r.lost.sort().join()!==LOST.sort().join())no(N+' says it lost: '+r.lost+', should be '+LOST);if(!r.tabs)no(N+' the page did not finish');
  if(f===other&&!Q){const want=await p.evaluate(()=>0),F=JSON.parse(/const FACTS=(\{.*\});\n/.exec(fs.readFileSync(f,'utf8'))[1]).P4.shares_since_30_september,s=k=>{const v=F.filter(q=>q[4]===k).reduce((a,q)=>a+q[3],0);return(v>0?'+':'−')+Math.abs(v).toFixed(1)};if(r.tot?.join()!==[s('held'),s('gone')].join())no(N+' totals '+r.tot+' not '+s('held')+', '+s('gone'))}
  if(process.env.SHOT&&w!==320){for(const id of ['c-strip','c-who','c-year','c-years','c-falls','c-days','c-luck','c-sell','c-turn','c-few','c-small'])if(await p.locator('#'+id).isVisible())await p.locator('#'+id).screenshot({path:process.env.SHOT+path.basename(f,'.html')+'_'+w+'_'+id+'.png'})}
  await p.close()}
 await b.close();console.log(`${n} pages on other data, ${bad} faults`);process.exitCode=bad?1:0})();
