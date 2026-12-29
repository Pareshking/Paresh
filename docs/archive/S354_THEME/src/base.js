/* ================= the Dashboard's own data, its calendar and its made-up days. Words, dates, numbers and the chart frame are in theme.js ================= */
const D=JSON.parse(document.getElementById('data').textContent);
/* one definition for each figure: every place that prints one names it, and check.js fails when two places differ */
const f1=(key,text)=>`<span data-f="${key}">${text}</span>`;

/* ---------- the calendar: trading days, list days ---------- */
const HOL=['2026-12-25',D.hol[0]];
const trades=s=>{const w=dt(s).getUTCDay();return w>0&&w<6&&!HOL.includes(s)};
const step=(s,n)=>{const d=dt(s);d.setUTCDate(d.getUTCDate()+n);return iso(d)};
const tradingFrom=(s,n)=>{const a=[];for(;a.length<n;s=step(s,1))if(trades(s))a.push(s);return a};
const SCHED=[[D.act.next_ranked,D.act.next_bought],...D.act.later.map(x=>[x.slice(0,10),x.slice(0,8)+x.slice(-2)])];
const CLOSE_OUT='19:00';                    // closing prices are expected on the page by then, Indian time
const newest=now=>{let s=now.slice(0,10);if(!trades(s)||now.slice(11)<CLOSE_OUT)do s=step(s,-1);while(!trades(s));return s};
const daysLate=(asOf,now)=>{let n=0;for(let s=step(asOf,1);s<=newest(now);s=step(s,1))if(trades(s))n++;return n};
const SHUT='15:30';                         // the market closes: a list due 'today' is only overdue after this
const gone=(d,now)=>d<now.slice(0,10)||(d===now.slice(0,10)&&now.slice(11)>=SHUT);

/* ---------- the day being shown: today, the clock, or a made-up day (always marked Example) ---------- */
const VIEWS={
  today:{now:'2026-12-28T09:00'},
  clock:{},
  late:{now:'2026-12-30T20:00',tag:true},
  missing:{now:'2026-12-28T09:00',tag:true,gap:true},
  nomonth:{now:'2026-12-28T09:00',tag:true,noMonth:true},
  nolist:{now:'2026-12-28T09:00',tag:true,none:true},
  evening:{now:'2026-12-30T20:00',tag:true,ex:true,add:[['2026-12-28',.6,.4],['2026-12-29',-.2,-.3],['2026-12-30',.4,.5]]},
  buying:{now:'2026-12-31T10:00',tag:true,ex:true,add:[['2026-12-28',.6,.4],['2026-12-29',-.2,-.3],['2026-12-30',.4,.5]]},
  badweek:{now:'2026-12-29T20:00',tag:true,ex:true,four:{from:'2026-12-22',days:['2026-12-28','2026-12-29'],list:[-10,-7.8],index:[-7.2,-6]}},
  /* for the checks only: a fall of between 5% and 7% chooses other words */
  fall6:{now:'2026-12-29T20:00',tag:true,ex:true,four:{from:'2026-12-22',days:['2026-12-28','2026-12-29'],list:[-8.6,-3.1],index:[-5.8,-2.4]}}
};
const OUT=[['Example Textiles','104th place; the limit is 90th'],['Example Chemicals','23% below its one-year high; the limit is 20%'],['Example Auto Parts','Below its 200-day average'],['Example Finance','97th place; the limit is 90th']];
const IN=[['Example Hospitals','6th place'],['Example Cables','9th place'],['Example Foods','12th place'],['Example Software','15th place']];
const MONTH_BASE='2026-11-30';
function look(id,k){
  const v={id,...VIEWS[id]},L=LISTS[k],U=L.use;
  if(!v.now){const q=new URLSearchParams(location.search).get('now');v.now=q||new Date(Date.now()+198e5).toISOString().slice(0,16)}
  const line=L.line.map(r=>[...r]);v.real=line.length;
  if(v.add)for(const[d,a,b]of v.add){const p=line.at(-1);line.push([d,p[1]*(1+a/100),p[2]*(1+b/100)])}
  if(v.four){const f=v.four,o=line.find(r=>r[0]===f.from),e=[o[1]*(1+f.list[0]/100),o[2]*(1+f.index[0]/100)];line.push([f.days[0],e[0]/(1+f.list[1]/100),e[1]/(1+f.index[1]/100)],[f.days[1],...e])}
  v.asOf=line.at(-1)[0];
  const n=line.length,ch=(i,c)=>(line[n-1][c]/line[n-1-i][c]-1)*100,m0=line.find(r=>r[0]===MONTH_BASE);
  v.listFour=ch(4,1);
  if(v.ex){v.now_=line[n-1][1]-100;v.idx=line[n-1][2]-100;v.mon=(line[n-1][1]/m0[1]-1)*100;v.monIdx=(line[n-1][2]/m0[2]-1)*100;v.four_=ch(4,2);v.one=ch(1,2)}
  else{v.now_=U.list_since_start_pct;v.idx=U.nifty_500_since_start_pct;v.mon=U.list_december_pct;v.monIdx=U.nifty_500_december_pct;v.four_=D.often.today_pct;v.one=D.bad.today.one_day_pct}
  v.dayList=ch(1,1);v.dayIdx=ch(1,2);
  if(v.gap){line[n-1][2]=null;v.idx=v.monIdx=v.four_=v.one=v.dayIdx=null}
  if(v.noMonth)v.mon=null;
  v.line=line;v.late=daysLate(v.asOf,v.now);
  const today=v.now.slice(0,10);
  v.next=SCHED.find(s=>s[1]>v.asOf)||SCHED.at(-1);
  v.phase=v.late?'late':v.next[0]<=v.asOf?(today===v.next[1]?'buying':'evening'):'between';
  /* prices that are late say nothing about now: the page then gives their date */
  v.now1=v.late?'on '+longDay(v.asOf):'now';
  v.days=tradingFrom(v.now.slice(11)>=CLOSE_OUT?step(today,1):today,4);
  return v;
}
/* the words about a fall come from the approved limits, never from the page */
const band=(t,v)=>v==null||v>=0?-1:t.findIndex(b=>-v<(b.below_pct??1/0));
function fallWords(v){
  const f=band(D.bad.four_days,+(v.four_?.toFixed(1)??NaN)||v.four_),o=band(D.bad.one_day,v.one==null?null:+v.one.toFixed(1));
  if(v.four_==null)return null;if(f<0&&o<0)return{rank:-1,say:''};
  if(f<1&&o<1&&v.four_>-1)return{rank:0,say:D.bad.four_days[0].sentence.split('. ')[0]+'.'};
  return f>=o?{rank:f,say:D.bad.four_days[f].sentence}:{rank:o,say:D.bad.one_day[o].sentence};
}
const often=t=>t>=2?`about ${num(t)} times a year`:t>=1?'about once a year':'about once in five years';
/* the words for a gap : level within 1 point, far beyond 10; worked out from the printed figures */
const r1=v=>+v.toFixed(1);
const gapOf=(a,b)=>r1(r1(a)-r1(b));
const versus=(a,b)=>{const g=gapOf(a,b),w=Math.abs(g)>10?'far ':'';return Math.abs(g)<=1?'level with':g>0?w+'ahead of':w+'behind'};

/* ---------- which list ---------- */
const LISTS={
  total_market:{name:'Total Market',from:'750'},
  nifty_1000:{name:'Nifty 1000',from:'1,000'},
  smaller_companies:{name:'Smaller companies',mid:'smaller-companies',from:'405'}
};
for(const k in LISTS){Object.assign(LISTS[k],D.lists[k]);LISTS[k].by=Object.fromEntries(LISTS[k].h.map(h=>[h.s,h]))}
