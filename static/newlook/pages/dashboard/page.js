const D=FIGURES.data;
/* under ten lakh rupees a day the sum is said in lakh: a few shares trade no more */
const cr=v=>v<.1?`\u20B9${Math.round(v*100)}\u00a0lakh`:'\u20B9'+(v<10?v.toFixed(1):Math.round(v).toLocaleString('en-IN'))+'\u00a0Cr';
/* what the site cannot count yet stands in its own place under these words, never left out in silence */
const LATER='<span class="later">Not here yet:</span> ';
/* the rule on past prices, counted once a week (data/rule_on_past_prices.json): null while the site does not hold it */
const AG=D.rule?.since_1999?.again||null,AG14=AG&&AG.rows.find(r=>r[0].startsWith('2008-01')&&r[2].startsWith('2014-05'));
const WAY=D.rule?.way||null,bestThree=p=>p>=94&&p<=106?'about all of it':p>106?'more than all of it':`about ${Math.round(p)}% of it`,between=([a,b])=>Math.round(a)===Math.round(b)?`${num(Math.round(a))}`:`between ${num(Math.round(a))} and ${num(Math.round(b))}`;
/* one definition for each figure: every place that prints one names it, and check.js fails when two places differ */
const f1=(key,text)=>`<span data-f="${key}">${text}</span>`;

/* ---------- the calendar: trading days, list days ---------- */
const HOL=new Map(D.calendar.shut);
const trades=s=>{const w=dt(s).getUTCDay();return w>0&&w<6&&!HOL.has(s)};
const step=(s,n)=>{const d=dt(s);d.setUTCDate(d.getUTCDate()+n);return iso(d)};
const tradingFrom=(s,n)=>{const a=[];for(;a.length<n;s=step(s,1))if(trades(s))a.push(s);return a};
const SCHED=D.calendar.dates;               // [the check, the close it buys at], the next one first
const DUE='09:00';                          // a day's prices are due by nine the next morning, Indian time (src/core/market_time.py)
const newest=now=>{let s=step(now.slice(0,10),now.slice(11)>=DUE?-1:-2);while(!trades(s))s=step(s,-1);return s};
/* the trading days of the page's month that are over, and all it has */
const [DAYS,MONTHDAYS]=(()=>{let n=0,all=0;const m=D.as_of.slice(0,7);for(let s=m+'-01';s.slice(0,7)===m;s=step(s,1))if(trades(s)){all++;if(s<=D.as_of)n++}return[n,all]})();
const daysLate=(asOf,now)=>{let n=0;for(let s=step(asOf,1);s<=newest(now);s=step(s,1))if(trades(s))n++;return n};
const SHUT='15:30';                         // the market closes: what was due 'today' is over after this
const gone=(d,now)=>d<now.slice(0,10)||(d===now.slice(0,10)&&now.slice(11)>=SHUT);

/* ---------- the day of the prices, read at this hour ----------
   phase: late (a day's prices are overdue), between (before a check), evening (the check is done, its list not yet bought),
   buying (that day), bought (its close is past, its prices not here). wait: the check's close is past, its prices not here */
function look(k){
  const L=LISTS[k],U=L.use,v={now:new Date(Date.now()+198e5).toISOString().slice(0,16),asOf:D.as_of,line:L.line,none:L.none},today=v.now.slice(0,10),I=D.index;
  v.late=FIGURES._busy?0:daysLate(v.asOf,v.now);v.old=v.late||!NIGHTOF(v.asOf,v.now)/* no longer today's prices */;v.next=SCHED.find(s=>s[1]>v.asOf)||SCHED.at(-1);
  const[W,B]=v.next;v.phase=v.late?'late':W>v.asOf?'between':gone(B,v.now)?'bought':today===B?'buying':'evening';v.wait=v.phase==='between'&&gone(W,v.now);
  /* prices that are late say nothing about now: the page then gives their date */
  v.now1=v.late?'on '+longDay(v.asOf):'now';
  v.days=tradingFrom(v.now.slice(11)>=SHUT?step(today,1):today,4);
  if(v.none)return v;
  const n=v.line.length,ch=(i,c)=>{const a=v.line[n-1]?.[c],b=v.line[n-1-i]?.[c];return a==null||b==null?null:(a/b-1)*100};
  v.listFour=ch(4,1);v.now_=U.list_since_start_pct;v.idx=U.index_since_start_pct;v.mon=U.list_month_pct;v.monIdx=U.index_month_pct;
  v.four_=I?.four_sessions_pct??null;v.one=I?.one_day_pct??null;v.dayList=ch(1,1);v.dayIdx=ch(1,2);v.idxFour=ch(4,2);
  v.gap=v.idx==null||!I;v.noMkt=!I/* the market's own close, for what is said of the market alone */;v.noMonth=v.mon==null;v.M=L.month.name;v.Mo=L.month.whole?v.M:v.M+' so far';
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
const MKT='Nifty Total Market';
const LISTS={
  total_market:{name:'Total Market',word:'total'},
  nifty_1000:{name:'Nifty 1000',word:'nifty1000',sys:'1000'},
  nifty_500:{name:'Nifty 500',word:'nifty500',sys:'500'},
  smaller_companies:{name:'Smaller companies',mid:'smaller-companies',word:'small',sys:'nano'}
};
for(const k in LISTS){const L=Object.assign(LISTS[k],D.lists[k]?.reading?{reading:1,lost:1,none:1}:D.lists[k]||{lost:1,none:1});if(L.none)continue;L.by=Object.fromEntries(L.h.map(h=>[h.s,h]));L.from=L.of.toLocaleString('en-IN');
  /* the index beside a list: the market itself (the Nifty Total Market), NSE's Nifty 1000 for its list from January 2027, or for the smaller companies the nearest there is. n: its full name; s: in a picture; w: in a
     sentence. a, h, p: the same for a result since the list began: in a sentence, over a column, on the phone. Since the Nifty 1000 list began its index has changed once (lib/yardstick.py): on [the day, the one before, the line that says so] */
  const n=L.index,on=L.joined,s=n.replace(/^Nifty (?!\d)/,'');L.ix=n===MKT?{n,s:'The market',p:'Market',w:'the market',a:'the '+n,h:'The market'}:{n,s,p:on||k==='nifty_500'?'Index':n.replace(/^Nifty | \d+$/g,''),w:'its index',a:on?'its index':'the '+n,h:on?'Its index':s,own:1,on}}
const KEYS=Object.keys(LISTS);
/* ================= today: where the list stands, must anything be done, when ================= */
let first=true;
/* the same list on another page: list= for the new pages, sys= for the ones still in today's form; the Total Market opens by itself */
const toList=(page,k,part)=>page+(LISTS[k].sys?`?list=${LISTS[k].word}&sys=${LISTS[k].sys}`:'')+'#'+part;
const CASH=L=>100-L.h.reduce((a,h)=>a+(h.w||0),0);   // the part of a list's money that is in no share, in percent
const leaves=(a,b)=>`${num(a)} ${a===1?'leaves':'leave'}, ${num(b)} ${b===1?'comes':'come'} in`,shares=n=>`${num(n)} share${n===1?'':'s'}`;
/* a share taken out of the index a portfolio chooses from; the smaller companies are chosen by what they are worth, not by an index */
const goneFrom=(L,n)=>L.word==='small'?'no longer among the companies it chooses from':`no longer in ${n===1?'its':'their'} index`;
const soonDay=(s,v)=>{const n=(dt(s)-dt(v.now))/864e5;return n<7&&n>0?wday(s):longDay(s)};
const age=(a,b)=>{const m=(dt(b)-dt(a))/2629746e3;return m<2?'under two months':m<12?`${num(Math.round(m))} months`:`${num(Math.floor(m/12))} year${m<24?'':'s'}`},span=(a,b)=>cap(age(a,b))+' is';
/* a share that hardly trades any more: on the last day less than a fifth of its usual day */
const dry=h=>h.tl!=null&&h.t!=null&&h.tl<h.t/5;
const lower=(h,L)=>un(h.hi,Math.round(-h.hi)===L.rules.price?1:0),past=(h,L)=>h.st==='off'?h.off:h.rule==='close'?`No close of ${day(D.as_of)}`:h.rule==='place'?`${ord(h.p[2])} place; the limit is ${L.rules.place}th`:h.rule==='price'?`${lower(h,L)} below its one-year high; the limit is ${L.rules.price}%`:`Below its ${L.rules.average}-day average`;
/* who leaves and who joins, by name. Many for one reason stand in one line; of many who join, the first six have a line each */
function swap(L){
  const li=(a,b)=>`<li><b>${a}</b><span>${b}</span></li>`,off=new Map(),own=L.leaving.filter(g=>g.off?(off.set(g.off,[...(off.get(g.off)||[]),g]),0):1),J=L.joining,first=J.length>7?6:J.length,pl=g=>g.p==null?'':ord(g.p);
  return [own.map(g=>li(g.n,past(L.by[g.s],L))).join('')+[...off].map(([why,a])=>a.length<3?a.map(g=>li(g.n,why)).join(''):li(`${cap(shares(a.length))}`,`${why}: ${and(a.map(g=>g.z))}`)).join(''),
    J.slice(0,first).map(g=>li(g.n,g.p==null?'':pl(g)+' place')).join('')+(J.length>first?li(`${J.length-first} more`,J.slice(first).map(g=>`${g.z} ${pl(g)}`).join(', ')):'')].map(t=>t||li('Nobody',''));
}
function hero(v,k,L){
  const tm=k==='total_market',fw=v.none?null:fallWords(v),date=day(v.asOf),W=v.next[0],B=v.next[1],out=L.leaving?.length??0,come=L.joining?.length??0,same=!out&&!come;
  /* no portfolio yet, or a list that could not be read: one sentence and two ways on, nothing else (inventory D51) */
  $$('[data-if="list"]').forEach(e=>e.hidden=!!v.none);$$('[data-if="nolist"]').forEach(e=>e.hidden=!v.none);$('#stops').hidden=!!v.none;$('.pick').hidden=KEYS.every(q=>LISTS[q].none&&!LISTS[q].lost);
  if(v.none){put('kick',L.lost?'Paper portfolio: '+L.name:'Dashboard');$('#h1').textContent=L.reading?`The ${L.mid||L.name} portfolio is being read.`:L.lost?`The ${L.mid||L.name} portfolio could not be read just now.`:L.empty?`The ${L.mid||L.name} portfolio holds no share now.`:'There is no paper portfolio yet.';
    put('intro',L.reading?'It comes in a few seconds. The first visit after an update of the site takes longer.':L.lost?'Its prices or its shares did not arrive with the others. Nothing saved is lost; the other portfolios above are not touched.':L.empty?`${INCASH(L.empty)} The next check is at the close of ${day(D.calendar.dates[0][0],{wd:1})}.`:'It forms once the system has about 18 months of prices. Until then there is no result, no share and no date to show.');$('#warn').innerHTML='';$('#band').classList.remove('lit');$('#asof').innerHTML='';document.title=$('#h1').textContent.replace(/\.$/,'');return}
  put('kick',`Paper portfolio: ${L.name}, ${L.h.length} of ${L.from}<span class="wide"> shares</span>`);
  $('#asof').innerHTML=`<a href="#ages"${v.late?' class="old"':''}>${v.late?ico('care'):''}<span class="wide">Prices to the close of </span><span class="slim">Close of </span><b><time datetime="${v.asOf}">${day(v.asOf,{wd:1})}<span class="wide">\u00a0${v.asOf.slice(0,4)}</span></time></b></a>`;
  document.title=`Dashboard: ${L.name}, close of ${day(v.asOf,{y:1})}`;
  /* the headline carries the chart's two colours; the band is lit on list evening and buying day only */
  $('#band').classList.toggle('lit',v.phase==='evening'||v.phase==='buying');
  $('#h1').innerHTML=HEAD(v.phase==='late'?`These prices are <em class="date">${num(v.late)} trading day${v.late>1?'s':''} late.</em>`
    :v.phase==='evening'?(out||come?`${v.now.slice(0,10)===W?'Decided tonight':'Decided'}: ${leaves(out,come)}.`:'The portfolio stays as it is: no share leaves.')
    :same&&v.phase!=='between'?`No share ${v.phase==='buying'?'leaves the portfolio at today\u2019s close':'left the portfolio at '+(v.now.slice(0,10)===B?'today\u2019s close':'the close of '+day(B,{wd:1}))}.`
    :v.phase==='buying'?'The portfolio changes at today\u2019s close.'
    :v.phase==='bought'?`The portfolio changed at ${v.now.slice(0,10)===B?'today\u2019s close':'the close of '+day(B,{wd:1})}.`
    :`<span>The <em class="li">portfolio</em> is ${v.idx==null?`${v.now_<0?'down':'up'} ${un(v.now_)} since ${longDay(L.start)}`:`${versus(v.now_,v.idx)} ${L.ix.own?'its <em class="mk">index</em>':'the <em class="mk">market</em>'}`}.</span> <span>No trades before ${soonDay(B,v)}.</span>`);
  const way=`<a href="${toList('actions',k,'tonight')}">Actions</a>`;
  put('intro',same&&v.phase!=='late'&&v.phase!=='between'?`The same shares stay until the next check, on <b>${day((SCHED[SCHED.indexOf(v.next)+1]||v.next)[0],{wd:1})}</b>.`
    :v.phase==='evening'?`It changes at the close of <b>${day(B,{wd:1})}</b>.`
    :v.phase==='buying'||v.phase==='bought'?`${cap(shares(out))} ${v.phase==='buying'?`leave${out===1?'s':''} and ${num(come)} come${come===1?'s':''} in`:`left and ${num(come)} came in`}. The names are on ${way}.${v.phase==='bought'?' The figures below are still those from before it.':''}`
    :`<span class="wide">Once a month a fixed rule ranks shares by how strongly and steadily they have risen, and picks 20. <a class="how" href="guide#made">How the rule works, in the <span class="nb">Guide${ico('right')}</span></a> This page follows them on paper: no real money is in them. No advice: shares can lose you money.</span><span class="slim">Once a month a fixed rule ranks shares by how strongly and steadily they have risen, and picks 20: on paper, with no real money. No advice: shares can lose you money. <a class="how" href="guide#made">How the rule works, in the <span class="nb">Guide${ico('right')}</span></a></span>`);
  /* one box, most urgent line first */
  const box=[];
  if(v.phase==='late')box.push(`<b>Everything below is from ${day(v.asOf,{wd:1})}.</b> ${gone(B,v.now)?`The portfolio was due to change on ${day(B,{wd:1})}; this is still the old one.`:v.now.slice(0,10)===B?'The portfolio is due to change at today\u2019s close. We cannot show it until the prices arrive.':gone(W,v.now)?`The next check was due at the close of ${day(W,{wd:1})}. We cannot show it until the prices arrive.`:'We cannot say what has happened since.'}`);
  if(v.gap)box.push(L.ix.own&&v.noMkt?`<b>One file has not arrived:</b> the index closes of ${date}. Wherever one is needed you will see \u201c${NA}\u201d, and we compare nothing with it.`:`<b>One figure has not arrived:</b> the ${L.ix.n}\u2019s close of ${date}. Wherever it is needed you will see \u201c${NA}\u201d, and we compare nothing with it.`);
  if(v.noMonth)box.push(`<b>One figure has not arrived:</b> what the portfolio made in ${v.M}. Wherever it is needed you will see \u201c${NA}\u201d. The other figures stand.`);
  if(fw&&fw.rank>=2)box.push(`<b>${fw.say.split('. ')[0]}.</b> ${fw.say.split('. ').slice(1).join('. ')}`);
  const bad=L.h.filter(h=>h.st==='sell'&&h.rule!=='close'),mute=L.h.filter(h=>h.st==='sell'&&h.rule==='close'),off=L.h.filter(h=>h.st==='off'),stuck=[...bad,...off].filter(dry);
  if(stuck.length)box.push(`<b>${and(stuck.map(h=>h.z))} may be hard to sell.</b> On ${date} ${stuck.length>1?'they traded ':''}${and(stuck.map(h=>cr(h.tl)))}${stuck.length>1?'':' of it changed hands'}, against ${and(stuck.map(h=>cr(h.t)))} on a usual day.`);
  if((bad.length||off.length||mute.length)&&(v.phase==='between'||v.phase==='late')){
    const dec=v.phase==='late'?'':v.wait?`The close of ${longDay(W)} decides, and its prices are not here yet.`:`${soonDay(W,v)===longDay(W)?'The close of '+longDay(W):soonDay(W,v)+'\u2019s close'} decides.`;
    if(bad.length)box.push(`<b>${cap(shares(bad.length))} ${bad.length===1?'is past its selling limit':'are past their selling limits'}:</b> ${and(bad.map(h=>`<a href="${toShare(h.s)}">${h.z}</a>`))}. ${off.length||mute.length?'':dec}`);
    if(mute.length)box.push(`<b>${cap(shares(mute.length))} ${mute.length===1?'has':'have'} no close of ${date}:</b> ${and(mute.map(h=>h.z))}. A share without a close on the day of the check is sold. ${off.length?'':dec}`);
    if(off.length)box.push(`<b>${cap(shares(off.length))} ${off.length===1?'is':'are'} ${goneFrom(L,off.length)}:</b> ${and(off.map(h=>h.z))}. ${dec}`)}
  $('#warn').innerHTML=box.length?`<div class="box">${ico('care')}<div>${box.map(t=>`<p>${t}</p>`).join('')}</div></div>`:'';
  /* two warnings on the first screen: on the phone the explanations give way, so that the four days stay in sight */
  const tight=box.length>1,short=$('[data-t=intro] .slim');$('.score').classList.toggle('tight',tight);if(tight&&short)short.firstChild.textContent='A fixed rule picks 20 shares a month, on paper, with no real money. No advice: shares can lose you money. ';
  const[go,in_]=v.phase==='evening'?swap(L):[];
  $('#swap').innerHTML=v.phase!=='evening'||!out&&!come?'':`<div class="swap"><div><h2>Leaves</h2><ul>${go}</ul></div><div><h2>Comes in</h2><ul>${in_}</ul></div></div><p class="out"><a href="${toList('actions',k,'tonight')}">The plan, share by share, on Actions ${ico('right')}</a></p><p class="fine">Place: a share\u2019s rank for how strongly and steadily it has risen. The average: its average price over ${L.rules.average} trading days.</p>`;
  /* two by two: the list and the index always over the same days */
  const cell=(key,x)=>`<td>${f1(key,sg(x))}</td>`;
  const small=(l,a,b)=>`<tr class="lite"><th scope="row">${l}</th>${a}${b}</tr>`;
  /* the months a list had before this site kept a record of it: said once, in this line (S446) */
  const PASTLY=L.past?`, calculated from past prices${L.past.length?` to ${MON[+L.past[0].slice(5,7)-1]} ${L.past[0].slice(0,4)}`:''}`:'';
  /* the index beside the list is explained once, here */
  const what=L.ix.on?[L.ix.on[2],L.ix.on[2]]:k==='nifty_500'?[`The ${L.ix.n} is the index this portfolio chooses its shares from.`,`${L.ix.n}: the index it chooses from.`]:L.ix.own?[`The ${L.ix.n} is the nearest index there is: most of these companies are smaller still.`,`${L.ix.n}, the nearest there is: most of these companies are smaller still.`]
    :k==='nifty_1000'?[`The market is the ${L.ix.n}, 750 companies: the Nifty 1000\u2019s own index has a history only from January 2027.`,`The market: ${L.ix.n}, until the Nifty 1000 has a history of its own (January 2027).`]
    :[`The market is the ${L.ix.n}, 750 Indian companies: the larger one is, the more it counts.`,`The market: ${L.ix.n}, 750 companies.`];
  /* two figures of ten or more need more room: they stand a little smaller where there is little */
  $('#score').classList.toggle('two-digit',[v.now_,v.idx].some(x=>Math.abs(x)>=9.95));
  $('#score').innerHTML=`<div class="push"><table class="num"><caption class="vh">The portfolio beside ${L.ix.a}, over the same days</caption><thead><tr><td></td><th scope="col"><i class="key yours"></i>Portfolio</th><th scope="col"><i class="key mkt"></i>${L.ix.h.replace(/ (?=\d)/,'<span class="b3"> </span>')}</th></tr></thead><tbody>
    <tr><th scope="row">Since ${monthFrom(L.start)||day(L.start)}<small>${step(L.start,monthFrom(L.start)?4:0).slice(0,4)}</small></th>${cell('list_since',v.now_)}${cell('idx_since',v.idx)}</tr>
    ${/* on the first trading day of a month the month and the day are one and the same */DAYS===1&&!v.noMonth?small(`${v.Mo}<small>one day, ${day(v.asOf,{wd:1})}</small>`,cell('list_month',v.mon),cell('idx_month',v.monIdx)):small(v.Mo,cell('list_month',v.mon),cell('idx_month',v.monIdx))+small(`On ${day(v.asOf,{wd:1})} alone`,cell('list_day',v.dayList),cell('idx_day',v.dayIdx))}</tbody></table></div>
    <p class="fine"><span class="wide">After trading costs, before tax${PASTLY}. ${what[0]}</span><span class="slim">After costs, before tax${PASTLY}. ${what[1]}</span></p>`;
  ruler(v,k,fw);
  const R=D.rule,E9=R.since_1999;
  sure('sure1',`${span(L.start,v.asOf)} too short to judge.${R.fell_pct==null?'':`${tm?' On past prices today\u2019s rule':k==='nifty_500'&&E9?` On past prices today\u2019s rule, with shares of the Nifty\u00a0500, fell ${un(E9.pct,0)} at worst since ${E9.since.slice(0,4)}${E9.other_days&&E9.other_days[1]>Math.abs(E9.pct)+.5?` (bought on other days of the month, up to ${un(E9.other_days[1],0)})`:''}. <a href="backtest">All years, on Backtest</a>`:` This portfolio was never tested on past prices${k==='smaller_companies'?`, and smaller companies can fall further. Little money fits in it${(q=>q?`: ${q.z} changes hands for ${cr(q.t)} on a usual day`:'')(L.h.filter(h=>h.t!=null).sort((a,b)=>a.t-b.t)[0])}`:''}. Only the Total Market portfolio\u2019s rule was tested: it`}${k==='nifty_500'&&E9?'':` ${E9&&Math.abs(E9.pct)>R.fell_pct+.5?`fell ${un(E9.pct,0)} at worst since ${E9.since.slice(0,4)} with the shares of the Nifty\u00a0500${E9.other_days&&E9.other_days[1]>Math.abs(E9.pct)+.5?` (bought on other days of the month, up to ${un(E9.other_days[1],0)})`:''}, ${un(R.fell_pct,0)} since ${R.since.slice(0,4)} with the 750`:`fell ${un(R.fell_pct,0)} at worst since ${mY(R.since)}`}. <a href="#long-run">See that fall</a>`}`}`);
  put('next',v.phase==='late'?`<span class="wideonly">We do not know until the prices arrive. The check, when the rule ranks again, ${gone(W,v.now)?'was':'is'} due at the close of <b class="nb">${day(W,{wd:1})}</b>; it ${gone(B,v.now)?'was to buy and sell':'buys and sells'} at the close of <b class="nb">${day(B,{wd:1})}</b>.</span>`
    :v.wait?`The check was at the close of <b class="nb">${day(W,{wd:1})}</b>. Its prices are not here yet: they come late in the evening, or by nine the next morning. It buys and sells at the close of <b class="nb">${day(B,{wd:1})}</b>.`
    :v.phase==='between'?`<span class="wideonly">The next check, when the rule ranks again, is at the close of <b class="nb">${day(W,{wd:1})}</b>; it buys and sells at the close of <b class="nb">${day(B,{wd:1})}</b>.</span> ${out?'':`<span class="wide">By the closes of ${longDay(v.asOf)} <b>no share is past its selling limit</b>.</span><span class="slim">By the closes of ${longDay(v.asOf)} no share is past its selling limit.</span>`}`
    :same?'':`<span class="wideonly">The portfolio ${v.phase==='bought'?'changed':'changes'} at the close of <b>${day(B,{wd:1})}</b>.${v.phase==='bought'?' Its first prices are not here yet.':''} The next check is on <b>${day((SCHED[SCHED.indexOf(v.next)+1]||v.next)[0],{wd:1})}</b>.</span>`);
  $('#days').innerHTML=v.days.map(d=>{const s=SCHED.find(x=>x.includes(d)),told=(L.results||[]).filter(([q,c])=>q===d&&L.by[c]).map(([,c])=>L.by[c].z),t=!s?told.length?`Results: ${told.length<3?and(told):num(told.length)+' shares'}`:'Nothing due':v.phase==='late'?(s[0]===d?(gone(d,v.now)?'The check was due':'The check is due'):gone(d,v.now)?'The trades were due':'Trades due at the close'):s[0]===d?'<span class="wide">Next check at the close</span><span class="slim">Next check: the rule ranks again</span>':v.phase==='between'?'<span class="wide">Trades at the close</span><span class="slim">It buys and sells at the close</span>':'It buys and sells at the close';
    return `<div${s?' class="on"':''}><span class="d">${WD[dt(d).getUTCDay()].slice(0,3)} <b>${dt(d).getUTCDate()}</b></span><span class="w">${t}</span></div>`}).join('');
  put('stop1',v.late?'<b>That is all we know</b> until new prices arrive.':'<b>That is today.</b> You can stop here.');
  put('done',`<b>That is everything.</b> The next reason to open this page is ${v.phase==='late'||v.phase==='bought'||v.wait?'the arrival of new prices':v.phase==='between'?(soonDay(W,v)===longDay(W)?'the close of '+longDay(W):wday(W)+'\u2019s close'):'the close of '+day(B,{wd:1})}.`);
  liveChart(v,L);
}
/* how rare is this fall: four-day falls only, one count everywhere */
function ruler(v,k,fw){
  const lf=v.listFour==null?null:r1(v.listFour),i4=v.four_==null?null:r1(v.four_);
  const zones=[['ordinary',0,3,'under 3%'],['bad',3,5,'3 to 5%'],['rare',5,7,'5 to 7%'],['extreme',7,9,'7% or more']],put2=x=>x==null||x>=0?-1:Math.min(-x,8.9),zoneOf=x=>zones.find(z=>-x>=z[1]&&-x<z[2]||z[1]===7)[0];
  /* the scale is of the market's falls: what the portfolio lost is placed on it, and the words say so. A portfolio with an index of its own is told beside that one too (S372) */
  const ix=LISTS[k].ix,own=ix?.own&&v.idxFour!=null?r1(v.idxFour):null,both=ix?.on&&v.line.at(-5)[0]<ix.on[0]/* four days over the change of index */,zl=lf==null||lf>=0?'':zoneOf(lf);
  const list=lf==null?'':lf===0?'The portfolio stood still.':lf>0?'':`On ${i4!=null&&i4<0?'the same':'the market\u2019s'} scale the portfolio\u2019s fall is ${zl}${i4!=null&&i4<0&&zl===zoneOf(i4)?' too':''}${zl==='ordinary'?'':'; how often it falls this much is not counted'}.`;
  const tail=own==null||lf==null?'':`Its index${both?'':`, the ${ix.n},`} ${Math.abs(own)<.05?'did not move':(own<0?'fell ':'rose ')+un(own)}.`;
  const word=i4==null?'':fw.rank<0?`The market ${i4>0?'rose':'did not fall'}.`:fw.rank>=2?`${fw.say.split('.')[0]}. ${v.one<=-1.5?`On the last day alone: ${sg(v.one)}.`:''}`:fw.rank===0?fw.say.replace(/^[^.]*\./,'Ordinary for the market.'):fw.say;
  const on=put2(i4);let at2=put2(lf);/* two marks that would lie on one another stand side by side */if(on>=0&&at2>=0&&Math.abs(at2-on)<.5)at2=at2>on||at2===on&&on<8.4?Math.min(8.9,on+.5):Math.max(.1,on-.5);
  const mark=(x,c)=>x<0?'':`<i class="at ${c}" style="left:clamp(.7rem,${(x/9*100).toFixed(1)}%,100% - .7rem)"></i>`;
  $('#four').innerHTML=`<h2 class="q">${v.late?`Four trading days to ${day(v.asOf)}`:'The last four trading days'}</h2>
    <p class="fourfig num"><span><i class="key yours"></i>Portfolio <b>${f1('list_four',sg(lf))}</b></span><span><i class="key mkt"></i>${MKT} <b>${f1('idx_four',sg(i4))}</b></span></p>
    <div class="push"><div class="rule4" role="img" aria-label="${i4==null?`The ${MKT}\u2019s fall cannot be placed: its close is missing.`:`Falls over four trading days: under 3% ordinary, 3 to 5% bad, 5 to 7% rare, 7% or more extreme. ${i4<0?`This one, ${un(i4)}, is ${zones.find(z=>-i4>=z[1]&&-i4<z[2]||z[1]===7)[0]}.`:'The market did not fall.'}`}${lf==null||lf>=0?'':` The portfolio\u2019s fall, ${un(lf)}, stands at ${zl}.`}">
      ${mark(on,'mk')}${mark(at2,'yo')}${zones.map(z=>`<span class="${on>=z[1]&&on<z[2]?'in':''}" style="flex:${z[2]-z[1]}"><b>${z[0]}</b><small>${z[3]}</small></span>`).join('')}</div></div>
    <p class="say">${[i4==null?'The index\u2019s close is missing.':word,list,tail].filter(Boolean).join(' ')}</p>`;
}
function liveChart(v,L){
  const rows=v.line.map(r=>[r[0],r[1]-100,r[2]==null?null:r[2]-100]),n=rows.length;
  const all=rows.flatMap(r=>[r[1],r[2]]).filter(x=>x!=null),lo=Math.min(...all)-.8,hi=Math.max(...all)+.8;
  const intro=first?' class="draw"':'';first=false;
  /* the widest gap is found by the data; check.js compares it with the facts */
  let wi=0;rows.forEach((r,i)=>{if(r[2]!=null&&Math.abs(r[1]-r[2])>Math.abs(rows[wi][1]-rows[wi][2]))wi=i});
  const wg=r1(rows[wi][1]-rows[wi][2]),side=wg<0?'behind':'ahead',now=v.idx==null?null:gapOf(v.now_,v.idx);
  const head=now==null?`${pt(wg)} points ${side} at the widest`:`${pt(wg)} points ${side} on ${longDay(rows[wi][0])}, ${Math.abs(now)<=1?'level '+v.now1:wi===n-1?'the widest so far':`${pt(now)}\u00a0${now<0?'behind':'ahead'} ${v.now1}`}`;
  const host=$('#c-live');
  frame(host,{n,read:'Read the chart day by day',
    label:`The portfolio and ${L.ix.a} each day since ${day(L.start)}. On ${day(v.asOf)}: the portfolio ${sg(v.now_)}, ${L.ix.on?L.ix.a:L.ix.n} ${v.idx==null?'missing':sg(v.idx)}. The widest gap was ${pt(wg)} points, the portfolio ${side}, on ${day(rows[wi][0])}.`,
    tip:i=>({h:`${day(rows[i][0],{wd:1})}, since ${dayY(L.start)}`,r:[['var(--yours)',sg(rows[i][1]),'The portfolio'],['var(--mkt)',rows[i][2]==null?NA:sg(rows[i][2]),L.ix.h,'thin']]}),
    cap:`orange between the lines: the portfolio leads. Blue: ${L.ix.w} does.`,
    table:{head:['Close of','The portfolio',L.ix.on?L.ix.h:L.ix.n],rows:rows.map((r,i)=>[day(r[0],{y:1}),sg(r[1]),r[2]==null?NA:sg(r[2])]).reverse()},
    draw(w,g){
      const sm=w<560,h=sm?272:Math.min(360,Math.max(280,innerHeight*.36)),l=sm?g+40:44,r=sm?g+66:L.ix.own?98:92,t=10,b=sm?44:46;
      const x=i=>l+(w-l-r)*i/(n-1),y=q=>t+(h-t-b)*(hi-q)/(hi-lo);
      let s='';for(let q=Math.ceil(lo/5)*5;q<=hi;q+=5)s+=sm?H(0,w,y(q),q===0?'base':'grid')+T(g,y(q)-4,q===0?'0%':sg(q,0),'num'):H(l,w-r,y(q),q===0?'base':'grid')+T(l-8,y(q)+5,q===0?'0%':sg(q,0),'num','end');
      let at=l+17;/* a month is named where there is room for it: twelve of them printed over each other on a phone */rows.forEach(([d],i)=>{if(i>5&&i<n-(sm?11:7)&&d.slice(0,7)!==rows[i-1][0].slice(0,7)&&x(i)-at>=46&&x(n-1)-x(i)>=46){at=x(i);s+=T(at,h-b+20,day(d),'','middle')}});
      s+=T(l,h-b+20,day(rows[0][0]))+T(x(n-1),h-b+20,day(rows[n-1][0]),'n','middle');
      /* the last four days: a bracket under the chart, no band */
      if(n>4)s+=`<path d="M${x(n-5).toFixed(1)} ${h-b+27}v5H${x(n-1).toFixed(1)}v-5" style="fill:none;stroke:var(--ink2);stroke-width:1.5"/>`+T(x(n-1),h-b+46,v.late?'four days to '+day(v.asOf):'last four days','','end');
      const A=rows.map((q,i)=>[x(i),y(q[1])]),M=rows.map((q,i)=>q[2]==null?null:[x(i),y(q[2])]);
      /* the gap, filled by who leads; crossings worked out */
      const runs=[];let run=null;
      for(let i=0;i<n-1;i++){if(!M[i]||!M[i+1])break;const d0=rows[i][1]-rows[i][2],d1=rows[i+1][1]-rows[i+1][2],s0=Math.sign(d0)||Math.sign(d1),s1=Math.sign(d1)||s0;
        const open=g=>{run={g,a:[],m:[]};runs.push(run)};if(!run||run.g!==s0){open(s0);run.a.push(A[i]);run.m.push(M[i])}
        if(s1!==s0){const f=d0/(d0-d1),c=[A[i][0]+(A[i+1][0]-A[i][0])*f,A[i][1]+(A[i+1][1]-A[i][1])*f];run.a.push(c);run.m.push(c);open(s1);run.a.push(c);run.m.push(c)}
        run.a.push(A[i+1]);run.m.push(M[i+1])}
      s+=`<g${intro}>`+runs.map(q=>`<path d="${pathOf([...q.a,...q.m.reverse()])}Z" style="fill:${q.g>0?'var(--yours)':'var(--mkt)'};opacity:${q.g>0?'var(--tint1)':'var(--tint2)'}"/>`).join('');
      const line=(P,c,wd)=>`<path d="${pathOf(P)}" style="fill:none;stroke:${c};stroke-width:${wd};stroke-linejoin:round;stroke-linecap:round"/>`;
      s+=line(M.filter(Boolean),'var(--mkt)',2.25)+line(A,'var(--yours)',3.5)+'</g>';
      /* the widest gap, named and dated */
      const gx=x(wi),ya=A[wi][1],ym=M[wi][1],low=Math.max(ya,ym),up=Math.min(ya,ym),mid=(ya+ym)/2,F=sm?15:17;
      /* its words go to the first place where they cross neither line: under it, inside the gap, over it */
      const two=[`${pt(wg)} points ${side}`,`widest, ${day(rows[wi][0])}`],tri=[`${pt(wg)} points`,`${side} on`,day(rows[wi][0])],wide=L=>Math.max(L[0].length*F*.455,...L.slice(1).map(q=>q.length*6.6))+3;
      const hits=([x0,x1,y0,y1])=>x0<(sm?0:l)||x1>w-r+4||y1>h-b-1||y0<t-6?99:[A,M].reduce((c,P)=>{for(let i=0;i<n-1;i++){if(!P[i]||!P[i+1])continue;for(let f=0;f<1;f+=.1){const X=P[i][0]+(P[i+1][0]-P[i][0])*f,Y=P[i][1]+(P[i+1][1]-P[i][1])*f;if(X>x0&&X<x1&&Y>y0&&Y<y1)c++}}return c},0);
      const spots=[[two,'middle',gx,low+6],...[mid-20,y(0)+7,y(0)-44].flatMap(Y=>[[two,'start',gx+9,Y],[two,'end',gx-9,Y]]),...[mid-29,y(0)+7,y(0)-62].flatMap(Y=>[[tri,'start',gx+9,Y],[tri,'end',gx-9,Y]]),[two,'middle',gx,up-46]].map(([L,an,X,Y],i)=>{const W=wide(L),x0=an==='middle'?X-W/2:an==='end'?X-W:X;return{L,an,X,Y,c:hits([x0,x0+W,Y,Y+6+L.length*17])+(y(0)>Y&&y(0)<Y+6+L.length*17?.5:0)+i*.01}}).sort((p,q)=>p.c-q.c)[0];
      const cap2=()=>`style="stroke:var(--ink);stroke-width:1.75"`;
      s+=`<g class="note">${VL(gx,up,low,'stroke:var(--ink);stroke-width:1.75')}${[ya,ym].map(q=>H(gx-5,gx+5,q).replace('class="grid"',cap2())).join('')}${spots.c>=1?'':spots.L.map((q,i)=>T(spots.X,spots.Y+F-1+i*17,q,i?'n':'v',spots.an,`style="${i?'':`font-size:var(${sm?'--pic-name':'--picx-17'});`}${HALO(3)}"`)).join('')}</g>`;
      const a=A.at(-1),m=M.filter(Boolean).at(-1);s+=tip(...m,'var(--mkt)')+tip(...a,'var(--yours)');
      const gap=18;let la=a[1],lb=m[1];if(Math.abs(la-lb)<gap){const c=(la+lb)/2,u=la<=lb?-1:1;la=c+u*gap/2;lb=c-u*gap/2}
      s+=T(x(n-1)+10,la+5,'Portfolio','v','start','style="fill:var(--yours-t)"')+T(x(n-1)+10,lb+5,sm?L.ix.p:L.ix.h,'n','start','style="font-size:var(--pic-name);fill:var(--mkt-t);font-weight:var(--w-name)"')+'<g class="cur"></g>';
      return{h,svg:s,x,top:t-6,bot:h-b,cur:i=>VL(x(i),t-6,h-b)+(rows[i][2]==null?'':tip(x(i),y(rows[i][2]),'var(--mkt)'))+tip(x(i),y(rows[i][1]),'var(--yours)')};
    }});
  const hd=el('h2','live-head',head+'.');host.prepend(hd);
}

/* ================= the list: how it did, where it came from, what would change, what stands behind it ================= */
/* in the order of MOMENTUM (lib/book_figures.py); the first is the one with a mark of its own */
const FIVE=['Nifty 500 Momentum 50','Nifty 200 Momentum 30','Nifty Midcap 150 Momentum 50','Nifty Smallcap 250 Momentum Quality 100','Nifty Total Market Momentum Quality 50'];
function results(v,k,L){
  const res=L.res.map(r=>({...r,a:v.noMonth&&r.k==='month'&&!r.done?null:r.a,b:v.gap&&!r.done?null:r.b}));
  const both=(a,b)=>`<span class="wide">${a}</span><span class="slim">${b}</span>`,say=r=>r.k==='since'?(m=>m?both(`Since ${agoM(r.from)>10?monthYear(r.from):m}`,`Since ${m.slice(0,3)}${agoM(r.from)>10?' \u2019'+monthYear(r.from).slice(-2):''}`):`Since ${agoM(r.from)>10?monthYear(r.from):day(r.from)}`)(monthFrom(r.from)):r.done?`${r.l}${r.from?`<small>from ${dayY(r.from)}</small>`:''}`:/ so far$/.test(r.l)?both(r.l,`${r.l.slice(0,3)} so far`):r.l;
  /* headline: worked out from the same rows, by the same words for a gap as the first screen */
  const part=res.find(r=>r.k==='month'&&!r.done),over=L.month.whole&&part?.a!=null&&part.b!=null/* the month is over though not recorded yet: it is counted with the others */,done=[...over?[{...part,l:v.M}]:[],...res.filter(r=>r.done)],S0=res[0],W0=L.ix.w,so=L.month.whole?'':'so far ',on=and(done.map(r=>r.l).reverse()),back=done.filter(r=>r.a<r.b).map(r=>r.l).reverse(),fore=done.filter(r=>r.a>r.b).map(r=>r.l).reverse(),even=done.filter(r=>r.a===r.b).map(r=>r.l).reverse(),side=r=>!r||r.a<r.b?'behind':r.a>r.b?'ahead':'level',pw=same=>{const w=side(part);return w===same?'and again':w};let h;
  const months=`${back.length?`Behind ${W0} in ${and(back)}`:''}${back.length&&fore.length?', ahead':fore.length?'Ahead of '+W0:''}${fore.length?` in ${and(fore)}`:''}${!even.length?'':back.length||fore.length?`, level in ${and(even)}`:`Level with ${W0} in ${and(even)}`}`;
  if(v.gap||v.noMonth)h=months?`${months}. ${v.M} cannot be compared yet.`:`${v.M} cannot be compared yet.`;
  else if(Math.abs(gapOf(S0.a,S0.b))>10||!done.length)h=`${cap(versus(S0.a,S0.b))} ${W0} since ${longDay(L.start)}.`;
  else if(over)h=`${months}.`;
  else h=even.length?`${months}; ${side(part)} ${so}in ${v.M}.`:!fore.length?`Behind ${W0} in ${on}, ${pw('behind')} ${so}in ${v.M}.`:!back.length?`Ahead of ${W0} in ${on}, ${pw('ahead')} ${so}in ${v.M}.`:back.length+fore.length>2?`${months}; ${side(part)} ${so}in ${v.M}.`:`Behind ${W0} in ${and(back)}, ${pw('behind')} ${so}in ${v.M}.`;
  /* the table holds the last three finished months: when more have gone by, the sentence says which ones it speaks of */
  const s0=dt(L.start),e0=dt(D.as_of),lived=(e0.getUTCFullYear()-s0.getUTCFullYear())*12+e0.getUTCMonth()-s0.getUTCMonth()+(s0.getUTCDate()<25?1:0)-(part&&!over?1:0);
  if(done.length>2&&lived>done.length&&/^(Behind|Ahead|Level)/.test(h)&&!h.includes(' since '))h=`The last ${num(done.length)} months: ${h[0].toLowerCase()}${h.slice(1)}`;
  $('#h-list').textContent=h;
  put('listOne',L.avg==null?'':`The average share it can choose from ${Math.abs(L.avg)<.05?'<b>did not move</b>':`${L.avg<0?'fell':'rose'} <b>${un(L.avg)}</b>`} since ${dayY(L.start)}${v.idx==null?'':`; the index, ${L.ix.own&&L.ix.n!=='Nifty 1000'&&k!=='nifty_500'?'of larger companies':'in which the largest companies weigh most'}, ${Math.abs(v.idx)<.05?'did not move':`${v.idx<0?'fell':'rose'} ${un(v.idx)}`}`}.${CASH(L)<10?'':` <b>${un(CASH(L),0)} of its money is cash:</b> ${L.h.length?`it holds ${shares(L.h.length)}, and only they move with prices.`:'it holds no share.'}`}`);
  const all=res.flatMap(r=>[r.a,r.b,r.m,...(r.r||[])]).filter(q=>q!=null),lo=Math.min(-11,...all.map(q=>q-1)),hi=Math.max(13,...all.map(q=>q+1)),at=q=>((q-lo)/(hi-lo)*100).toFixed(2)+'%';
  const strip=r=>`<span class="strip${r.a!=null&&r.b!=null&&Math.abs(r.a-r.b)<1.2?' both':''}" aria-hidden="true"><i class="zero" style="left:${at(0)}"></i>${r.r?`<i class="rng" style="left:${at(r.r[0])};width:${((r.r[1]-r.r[0])/(hi-lo)*100).toFixed(2)}%"></i>`:''}${r.m==null?'':`<i class="mom" style="left:${at(r.m)}"></i>`}${r.b!=null?`<i class="ix" style="left:${at(r.b)}"></i>`:''}${r.a==null?'':`<i class="li" style="left:${at(r.a)}"></i>`}</span>`;
  const mom=r=>r.r?`<span class="rg">${sg(r.r[0])===sg(r.r[1])?sg(r.r[1]):sg(r.r[0]).replace('%','')+' to '+sg(r.r[1])}</span><small class="wide">one: ${sg(r.m)}</small>`:NA;
  const key=(r,w)=>r.k==='since'?w+'_since':!r.done?w+'_month':null,cell=(r,w,x)=>key(r,w)?f1(key(r,w),sg(x)):sg(x);
  /* on the phone the strip stands under its row, the full width of the screen; on the computer beside it */
  $('#res').innerHTML=`<div class="push"><table class="res num${res.some(r=>Math.max(Math.abs(r.a),Math.abs(r.b))>=9.95&&(L.ix.own||r.r&&Math.min(...r.r.map(Math.abs))>=9.95))?' two-digit':''}"><caption class="vh">The portfolio beside ${L.ix.a} and NSE\u2019s momentum indices</caption><thead><tr><td></td><th scope="col"><i class="key yours"></i>Portfolio</th><th scope="col"><i class="key mkt"></i>${L.ix.h}</th><th scope="col"><span class="wide">Five NSE momentum indices</span><span class="slim">5 momentum indices</span></th><td class="s" aria-hidden="true"></td></tr></thead><tbody>
    ${res.map(r=>`<tr><th scope="row">${say(r)}</th><td><b>${cell(r,'list',r.a)}</b></td><td>${cell(r,'idx',r.b)}</td><td>${mom(r)}</td><td class="s" aria-hidden="true">${strip(r)}</td></tr><tr class="under-row" aria-hidden="true"><td colspan="4">${strip(r)}</td></tr>`).join('')}</tbody>${L.was.length?`<tfoot><tr><td colspan="5">Nifty 500, as recorded: ${L.was.map(q=>`${q[0]} ${sg(q[1])}`).join(', ')}.</td></tr></tfoot>`:''}</table></div>
    ${capt(`right of the upright line is a gain. Orange: the portfolio. Blue: ${L.ix.own&&!L.ix.on?'the '+L.ix.s:L.ix.w}. Grey: the range of the five momentum indices; the dark tick is the Nifty 500 Momentum 50.${L.ix.on?' '+L.ix.on[2]:''}`)}
    ${v.gap?`<p class="fine">${L.ix.s} ${NA}: its close of ${day(v.asOf)} is missing.</p>`:v.noMonth?`<p class="fine">The portfolio ${NA}: its ${v.M} figure has not arrived.</p>`:''}${oddMonth(L)}`;
  const U=L.use,ixf=U.index_same_days_pct;
  $('#facts').innerHTML=[
    ['Its deepest fall since '+(monthFrom(L.start)||day(L.start)),f1('list_worst',sg(U.worst_fall_pct)),U.worst_fall_pct<0?`From ${dayY(U.fell_from)} to ${dayY(U.worst_on)}.${ixf==null?'':` ${cap(L.ix.w)} ${Math.abs(ixf)<.05?'did not move':`${ixf<0?'fell':'rose'} ${un(ixf)}`} over the same days.`}`:'It has not closed below its first day.'],
    ['Below its own high '+v.now1,f1('list_below',sg(U.list_below_its_high_pct)),`The high was on ${day(U.high_on)}`]
  ].map(f=>`<div><dt>${f[0]}<small>${f[2]}</small></dt><dd>${f[1]}</dd></div>`).join('');
  put('listFive',`Five of NSE\u2019s momentum indices also hold strong shares${k==='smaller_companies'?', but of larger companies':''}. The one marked on each strip is the Nifty 500 Momentum 50<span class="slim">: ${sg(S0.m)} since ${dayY(L.start)}</span>. The others: ${and(FIVE.slice(1))}.`);
  put('listOut',`All of these leave out dividends and tax; the portfolio is after trading costs.${k==='smaller_companies'?' Some shares could not be sold on some days.':''} ${WAY?`On past prices a gap of 5 points or more, up or down, came in ${WAY.gaps[0]} of ${WAY.gaps[1]} months${k==='total_market'?'':', by the Total Market portfolio\u2019s rule'}.`:`${LATER}how often a month\u2019s gap is 5 points or more on past prices.`}`);
}
/* a month whose recorded figure is not what its shares give: said under the table of months. What is known of the cause comes with the month (figures/dashboard.py, WHY_RESTATED) */
const oddMonth=L=>{const O=L.odd_month,W=O?.why;if(!O)return'';const n=Math.max(1,Math.round(Math.abs(O.printed_pct-O.own_shares_pct)));
  return `<p class="fine">${W?`When ${O.month} was recorded, one of its 20 shares, ${W.share}, had no prices here and was left out; it fell ${W.fell_pct}% that month. With it ${O.month} gives ${sg(O.own_shares_pct)} before costs; the ${sg(O.printed_pct)} recorded stays.`:`${O.month} (${sg(O.printed_pct)}) is about ${n} point${n>1?'s':''} ${O.printed_pct>O.own_shares_pct?'better':'worse'} than its own shares give now; the recorded figure stays.`}</p>`};
/* what is particular to this portfolio: a part of its own, only for the two that have one */
function know(k,L){
  const n1=k==='nifty_1000'&&D.twins,F=L.fell,h=F&&L.by[F.s],sc=k==='smaller_companies'&&h&&h.c<=-15;$('#p-know').hidden=!n1&&!sc;
  if(n1){const n=D.twins.shared,N=L.h.length;put('knowHead',n>=N/2?'It is nearly the Total Market portfolio.':`It shares ${shares(n)} with the Total Market portfolio.`);put('knowOne',`They share <b>${n} of ${N}</b> shares${D.twins.link>=.8?` and mostly rise and fall on the same days: following both does not spread the risk.`:'.'}${D.twins.made?.every(v=>v!=null)?` Since ${dayY(D.twins.since)} the Total Market portfolio made ${sg(D.twins.made[0])}, this one ${sg(D.twins.made[1])}.`:''}`);
    $('#know').innerHTML=`<div class="twins" role="img" aria-label="${n} of ${N} shares are in both portfolios">${'<i></i>'.repeat(n)}${'<i class="no"></i>'.repeat(N-n)}</div>${capt('filled: in both portfolios. Open: only in this one.')}`}
  if(sc){/* the falling closes in a row at the end, when they are most of it; else the move since it was bought or the month's start */
    let i=F.days.length-1;while(i>0&&F.days[i][2]<0)i--;const run=F.days.length-1-i,dn=run>1?100*(F.days.at(-1)[1]/F.days[i][1]-1):0;
    put('knowHead',dn<=-10?`How ${h.z} fell ${un(dn,0)} in ${num(run)} days`:`How ${h.z} fell ${un(F.c??h.c,0)} this month`);put('knowOne',dry(h)?`Trading shrank to ${cr(h.tl)} a day from ${cr(h.t)} on a usual day, so an order to sell may not go through.`:h.t==null?'':`On a usual day ${cr(h.t)} of it changes hands.`);
    $('#know').innerHTML=`<div class="push"><table class="stuck num"><thead><tr><th scope="col">Close of</th><th scope="col">Price</th><th scope="col">Day</th><th scope="col">Traded</th></tr></thead><tbody>${F.days.map(r=>`<tr><td>${day(r[0])}</td><td>\u20B9${Math.round(r[1]).toLocaleString('en-IN')}</td><td>${sg(r[2])}</td><td>${r[3]==null?NA:cr(r[3])}</td></tr>`).join('')}</tbody></table></div>
      ${capt(`the last ${num(F.days.length)} closes.`)}<p class="fine">${LATER}whether it stood all day at its lowest allowed price. That needs each day\u2019s highest and lowest price.</p>`}
}

/* ---------- where the month came from: 20 steps ---------- */
function steps(v,k,L){
  const V0=L.stepv,none=v.noMonth||!V0;$('#c-steps').hidden=none;
  if(none){put('stepHead',`${v.M} has no steps yet.`);put('stepOne',v.noMonth?'They are drawn from what the portfolio made in the month, and that figure has not arrived.':L.steplate?'They are drawn from the closing price of every share it held, and some of those have not arrived.':'They begin once it has bought for the month.');['stepRest','stepUsual'].forEach(n=>put(n,''))}
  /* the month's list; on the day the next one is bought some of its shares are held no more */
  const co=s=>L.by[s]||(L.stepnames[s]&&{n:L.stepnames[s][0],z:L.stepnames[s][1]});
  const R=L.steps,n=R.length,N=R.filter(r=>co(r[0])).length,tot=V0?.total,on=L.stepon&&day(L.stepon),nm=i=>R[i][0]==='SOLD'?`${cap(shares(L.soldn))} sold on ${on}`:R[i][0]==='COSTS'?'Trading costs':co(R[i][0]).n;
  const Y2=D.asked.best_two;put('stepTwo',Y2?`<b>A few shares carry a year.</b> The 20 strongest shares beat the Nifty 500 in ${Y2.beat} of ${Y2.years} years since 2010; without their best two, in ${Y2.without_best_two}. Nobody knows beforehand which two. That is plain history, not the portfolio\u2019s rule.`:'');
  if(none)return;
  const best=R.slice(0,Math.min(3,N)),worst=R.slice(Math.max(0,N-3),N).reverse(),full=a=>and(a.map(r=>co(r[0]).n)),same3=q=>pt(q)===pt(tot),M=v.M,p1=q=>`${pt(q)} point${pt(q)==='1.0'?'':'s'}`,rest=q=>`${q>=0?'added':'took away'} ${Math.abs(q)>.4&&Math.abs(q)<.5?'just under half a point':p1(q)}`,others='Everything else, with sales and costs, ',few=N<4/* three shares or fewer: the best are the worst, and there is no other */;
  const[head,one,more]=pt(V0.best_three)==='0.0'&&pt(V0.worst_three)==='0.0'?[`Hardly a share has moved in ${M}.`,few?`${full(best)} added or took less than a tenth of a point.`:'The best three together added less than a tenth of a point, the worst three took less than that.','']
    :Math.abs(tot)<.05?few?[`In ${M} the gains and the losses cancelled out.`,`${full(best)} ${V0.best_three<0?'took':'added'} <b>${p1(V0.best_three)}</b>.`,`Sales and costs ${rest(V0.the_rest)}.`]:[`In ${M} the gains and the losses cancelled out.`,`The best three added <b>${p1(V0.best_three)}</b>: ${full(best)}. The worst three took <b>${p1(V0.worst_three)}</b>: ${full(worst)}.`,'']
    :tot>0?V0.best_one>tot?[`One share added ${same3(V0.best_one)?'as much as':'more than'} the month\u2019s whole gain.`,`${full(best.slice(0,1))} added <b>${p1(V0.best_one)}</b>; the portfolio gained ${pt(tot)}.`,others+rest(V0.without_best_one)+'.']
      :V0.best_three>tot?[`${cap(shares(best.length))} added ${same3(V0.best_three)?'as much as':'more than'} the month\u2019s whole gain.`,`${full(best)} added <b>${p1(V0.best_three)}</b>; the portfolio gained ${pt(tot)}.`,others+rest(V0.the_rest)+'.']
      :V0.best_three>=tot/2?[`${cap(shares(best.length))} made ${pt(V0.best_three)===pt(tot)?'all':'most'} of ${M}\u2019s gain.`,`${full(best)} added <b>${pt(V0.best_three)} of the ${pt(tot)} points</b>.`,`${N>3?`The other ${N-3}, sales and costs together`:'Sales and costs'} ${rest(V0.the_rest)}.`]
      :few?[`Sales and costs made most of ${M}\u2019s gain.`,`${full(best)} ${rest(V0.best_three)}; the portfolio gained ${pt(tot)}.`,'']:[`Many shares made ${M}\u2019s gain.`,`The best three, ${full(best)}, added <b>${pt(V0.best_three)} of the ${pt(tot)} points</b>.`,`The other ${N-3}, sales and costs together ${rest(V0.the_rest)}.`]
    :V0.worst_three<tot?[`${cap(shares(worst.length))} took ${same3(V0.worst_three)?'as much as':'more than'} the portfolio lost.`,`${full(worst)} took <b>${p1(V0.worst_three)}</b>; the portfolio lost ${pt(tot)}.`,others+rest(V0.without_worst_three)+'.']
      :V0.worst_three<=tot/2?[`${cap(shares(worst.length))} made ${pt(V0.worst_three)===pt(tot)?'all':'most'} of ${M}\u2019s loss.`,`${full(worst)} took <b>${pt(V0.worst_three)} of the ${pt(tot)} points</b>.`,others+rest(V0.without_worst_three)+'.']
      :few?[`Sales and costs made most of ${M}\u2019s loss.`,`${full(best)} ${rest(V0.worst_three)}; the portfolio lost ${pt(tot)}.`,'']:[`Many shares made ${M}\u2019s loss.`,`The worst three, ${full(worst)}, took <b>${pt(V0.worst_three)} of the ${pt(tot)} points</b>.`,others+rest(V0.without_worst_three)+'.'];
  /* the count behind it is of months with a gain */const few3=Math.abs(tot)>=.05&&(tot>0?V0.best_three:-V0.worst_three)>=Math.abs(tot)/2;
  put('stepHead',DAYS<5?`So far ${DAYS===1?'one day':num(DAYS)+' days'}: ${head[0].toLowerCase()}${head.slice(1)}`:head);put('stepOne',one);put('stepRest',more);put('stepUsual',`${DAYS<5?`That is ${DAYS===1?'one day':num(DAYS)+' days'}, not a pattern.`:'That is one month, not a pattern.'} The steps are exact, from closing prices. ${DAYS<5?'':WAY&&WAY.step_usual?`${few3?(tot>0?'It is usual: in':'Gains are like that too: in'):'In'} the ${WAY.step_usual.months} past months since 2010 with a gain of 2% to 4%, the best three of 20 made ${bestThree(WAY.step_usual.best_three_pct)} (the rule run on past prices, with the shares of the Nifty 500).`:`${LATER}how much of a month\u2019s gain the best three usually make, on past prices.`}`);
  const pp=q=>(Math.abs(q)<.005?'0.00':(q<0?'\u2212':'+')+Math.abs(q).toFixed(2));
  frame($('#c-steps'),{n,near:true,read:'Read the steps one by one',rest:{h:`${v.Mo}, in ${num(N)} share${N===1?'':'s'}`,r:[['',sg(tot),'in all']]},
    label:`How each of the ${N} shares moved the portfolio in ${v.M}, in points. ${R.map((r,i)=>`${i<N?co(r[0]).z:nm(i)} ${pp(r[1])}`).join('; ')}. In all ${sg(tot)}.`,
    tip:i=>({h:nm(i),r:[['',pp(R[i][1]),'points'],['',sg(+R[i][3].toFixed(1)),'the portfolio, up to this step']]}),
    how:'each step is one share, best first, in points of the month\u2019s result. Pale steps take away. The last line is the month\u2019s result. '+POINT+' a step for its name.',
    table:{head:['Step','Points added','Running total'],rows:R.map((r,i)=>[nm(i),pp(r[1]),pp(r[3])])},
    draw(w,g){const sm=w<560,h=sm?336:404,l=sm?g+24:34,r=sm?g+50:66,t=sm?24:28,b=sm?40:48,cw=(w-l-r)/(n+1)/* the month's own line is the last column */,hi=Math.max(...R.map(q=>Math.max(q[2],q[3]))),lo=Math.min(0,...R.map(q=>Math.min(q[2],q[3]))),end=R[n-1][3],
        /* room under the lowest step in px, whatever a day or a month has moved: more where the words of the last steps stand under it */below=end-lo<(hi-lo)*.12?26:8,y=q=>t+(h-t-b-below)*(hi-q)/(hi-lo||1),x=i=>l+cw*i;
      let s='';/* a month of \u221237% had 38 lines, one on the other */const by=[1,2,5,10,20].find(k=>(hi-lo)/k<=14)||50;for(let q=Math.ceil(lo/by)*by;q<=hi;q+=by){const L=q===0?'0':(q>0?'+':'\u2212')+Math.abs(q);s+=sm?H(0,w,y(q),q?'grid':'base')+T(g,y(q)-4,L,'num'):H(l,w-r,y(q),q?'grid':'base')+T(l-6,y(q)+5,L,'num','end')}
      const pts=[],box=(X,a,ww,hh,st)=>`<rect x="${X.toFixed(1)}" y="${a.toFixed(1)}" width="${ww.toFixed(1)}" height="${hh.toFixed(1)}" style="${st}"/>`;
      R.forEach((q,i)=>{const a=y(Math.max(q[2],q[3])),e=y(Math.min(q[2],q[3])),hh=Math.max(e-a,2.5),up=q[1]>=0,c=i>=N?'var(--ink2)':'var(--yours)',X=x(i)+1,ww=cw-2;
        /* a rise is full, a fall is pale with a full edge where it lands */
        s+=up?box(X,a,ww,hh,'fill:'+c):box(X,a,ww,hh,`fill:${c};opacity:var(--pale)`)+box(X,a+hh-2,ww,2,'fill:'+c);
        s+=`<line x1="${(X+ww).toFixed(1)}" x2="${(x(i+1)+1).toFixed(1)}" y1="${y(q[3]).toFixed(1)}" y2="${y(q[3]).toFixed(1)}" style="stroke:var(--ink2);stroke-width:1"/>`;
        pts.push([x(i)+cw/2,(a+e)/2]);
        if(i<N)s+=ring(q[0],x(i)+cw/2,h-b+(sm?11:11),sm?4:5)});
      /* the best three and the worst three, named */
      const fs=`style="${HALO()}"`,fin=q=>co(q[0]).z+` <tspan style="font-weight:650;fill:var(--ink)">${pp(q[1])}</tspan>`;
      const topY=best.map(q=>y(q[3])+14);for(let i=topY.length-2;i>=0;i--)topY[i]=Math.max(topY[i],topY[i+1]+17);/* a long name on a narrow phone would run into a step on its right: lower down there is more room */topY.forEach((_,i)=>{const X=x(i)+cw+(sm?4:6),W=(co(R[i][0]).z.length+6)*6.4,to=i?topY[i-1]-17:y(0)-4,hit=Y=>R.some((q,j)=>j>2&&x(j)+1<X+W&&x(j)+cw>X&&y(Math.max(q[2],q[3]))<Y+4&&y(Math.min(q[2],q[3]))>Y-12);let Y=topY[i];while(hit(Y)&&Y<to)Y+=2;if(!hit(Y))topY[i]=Y});best.forEach((q,i)=>s+=N<3?T(x(i)+cw/2,y(Math.max(q[2],q[3]))-6,fin(q),'n','middle',fs)/* one or two wide steps: the name on its own */:T(x(i)+cw+(sm?4:6),topY[i],fin(q),'n','start',fs));
      /* a lower name that would run into an upper one (narrow phones) steps under it */
      const wide=q=>(co(q[0]).z.length+6)*7.4,low=i=>{let Y=y(R[i][3])+(sm?0:-2);/* from the highest of the upper names down: a name that steps under one may meet the next */[2,1,0].filter(j=>j<best.length).forEach(j=>{const q=R[j],B=topY[j];if(Math.abs(Y-B)<16&&x(j)+cw+(sm?4:6)+wide(q)>x(i)-(sm?4:6)-wide(R[i]))Y=B+18});return Y};
      let last=-99,near=[];[N-3,N-2,N-1].filter(i=>i>2)/* named above already */.forEach(i=>{last=Math.max(low(i),last+17);/* stepped down under the name before it, it may meet an upper one again, or the line of zero: on, until it is free of both */for(let f=0;f<8;f++){const was=last,j=best.findIndex((q,j)=>Math.abs(last-topY[j])<16&&x(j)+cw+(sm?4:6)+wide(q)>x(i)-(sm?4:6)-wide(R[i]));if(j>=0)last=topY[j]+18;if(last-12<y(0)&&last+3>y(0))last=y(0)+15;if(last===was)break}near.push([x(i)-4,last]);s+=T(x(i)-(sm?4:6),last,fin(R[i]),'n','end',fs)});
      const e=y(end),ex=w-(sm?g:0);s+=`<line x1="${(x(n)+1).toFixed(1)}" x2="${w-r+(sm?2:3)}" y1="${e.toFixed(1)}" y2="${e.toFixed(1)}" style="stroke:var(--yours);stroke-width:3.5"/>`+T(ex,e+6,sg(tot),'v num','end',`style="font-size:var(${sm?'--pic-fig':'--picx-19'});${HALO(5)}"`)+T(ex,Math.min(e-(sm?14:17),.../* never across the bars under it: the grey one of the costs stands there */R.map((q,i)=>[x(i)+cw,y(Math.max(q[2],q[3])),y(Math.min(q[2],q[3]))]).filter(q=>q[0]>ex-61&&q[1]<e-10&&q[2]>e-30).map(q=>q[1]-6)),'the month','','end',fs);
      /* what is no share says so under its own step; where the words are longer than the step is wide they end at the edge, under the month's figure, and step below a name they would meet */
      const tail=n-N,said=[R.some(q=>q[0]==='SOLD')?'shares sold':'',R.some(q=>q[0]==='COSTS')?'costs':''].filter(Boolean).join(', then '),W=said.length*6.8,mid=x(N)+cw*tail/2,edge=mid+W/2>ex,left=edge?ex-W:mid-W/2,foot=Math.max(e,...R.slice(N).map(q=>y(Math.min(q[2],q[3]))));
      const under=near.reduce((Y,[X,N_])=>X>left-2&&Math.abs(Y-N_)<16?N_+17:Y,Math.max(foot+18,edge||mid+W/2>ex-46?e+26:0)),low_=under>h-b+2;if(tail&&low_)s+=`<line x1="${mid.toFixed(1)}" x2="${mid.toFixed(1)}" y1="${(foot+6).toFixed(1)}" y2="${h-20}" style="stroke:var(--ink2);stroke-width:1"/>`;
      s+=T(edge?ex:mid,low_?h-5:under,said,'',edge?'end':'middle',fs)+'<g class="cur"></g>';
      return{h,svg:s,pts,top:0,bot:h-b+10,cur:i=>`<rect x="${x(i).toFixed(1)}" y="${(y(Math.max(R[i][2],R[i][3]))-3).toFixed(1)}" width="${cw.toFixed(1)}" height="${(Math.max(2,y(Math.min(R[i][2],R[i][3]))-y(Math.max(R[i][2],R[i][3])))+6).toFixed(1)}" rx="2" style="fill:none;stroke:var(--ink);stroke-width:2"/>`}}});
}

/* ---------- the 20 as beads: the same bead travels from one question to the next ---------- */
let ask='sell',beadAt=null;
const none0=n=>n?num(n):'none';
const ends=(R,did)=>did?[Math.min(-10,...R.map(h=>h.c))-2,Math.max(12,...R.map(h=>h.c))+2]:[Math.max(.01,Math.min(...R.map(h=>h.t)))*.8,Math.max(...R.map(h=>h.t))*1.3];
/* piles: the shares that carry a name are laid last, so each stands on top of its pile, under its own name */
const settle=(R,x,r,top=[])=>{const out=[],put1=o=>{const X=x(o);let y=0;const near=out.filter(q=>Math.abs(q.x-X)<2*r+1.5).sort((a,b)=>a.y-b.y);for(const q of near){const need=Math.sqrt(Math.max(0,(2*r+1.5)**2-(q.x-X)**2));if(Math.abs(q.y-y)<need)y=q.y+need}out.push({h:o,x:X,y})};
  const s=[...R].sort((a,b)=>x(a)-x(b));s.filter(h=>!top.includes(h)).forEach(put1);
  top.slice().sort((a,b)=>x(a)-x(b)).forEach(o=>{const X=x(o);let y=0;out.filter(q=>Math.abs(q.x-X)<2*r+1.5).forEach(q=>{y=Math.max(y,q.y+Math.sqrt(Math.max(0,(2*r+1.5)**2-(q.x-X)**2)))});out.push({h:o,x:X,y})});return out};
/* names: beside their own dot where there is room, else at the end of a thin line that leads to it. box: what is already there */
const perms=a=>a.length<2?[a]:a.flatMap((x,i)=>perms([...a.slice(0,i),...a.slice(i+1)]).map(p=>[x,...p]));
function place(P,box,o){
  if(P.length<6&&!o.once){let m=null;for(const q of perms(P)){const r=place(q,[...box],{...o,once:1,cost:1});if(!m||r.c<m.c-1e-6)m=r;if(m.c<.05)break}return m.s}
  const fs=o.fs||14,hit=(a,c)=>a[0]<c[2]&&a[2]>c[0]&&a[1]<c[3]&&a[3]>c[1],cuts=(x1,y1,x2,y2,c)=>{for(let f=0;f<=1;f+=.08){const X=x1+(x2-x1)*f,Y=y1+(y2-y1)*f;if(X>c[0]&&X<c[2]&&Y>c[1]&&Y<c[3])return true}return false};let s='',sum=0;
  P.forEach(p=>{const tw=p.t.length*fs*.53,R=p.r,own=p.own,near={right:[p.x+R+5,p.y+5,'start'],left:[p.x-R-5,p.y+5,'end'],up:[p.x,p.y-R-6,'middle'],down:[p.x,p.y+R+fs,'middle']},C=(o.up?['up','right','left']:['right','left','up','down']).map(k=>near[k]);
    for(const d of [12,22,34,48,64,82,104])for(const A of o.up?[-90,-65,-115,-45,-135]:[-90,-60,-120,-30,-150,30,150,60,120,90,-75,-105,-45,-135,165,-165,135,45,75,105]){const c=Math.cos(A*Math.PI/180),q=Math.sin(A*Math.PI/180),X=p.x+c*(R+d),Y=p.y+q*(R+d);C.push([X+(Math.abs(c)<.5?0:c>0?4:-4),Y+(Math.abs(c)<.5?(q<0?-3:fs):5),Math.abs(c)<.5?'middle':c>0?'start':'end',[p.x+c*(R+2),p.y+q*(R+2),X,Y],d])}
    let best=null,bc=1e9;
    for(let i=0;i<C.length;i++){let[X,Y,a,ld,far=0]=C[i];if(a==='middle'){X=Math.max(o.x0+tw/2,Math.min(o.x1-tw/2,X))}const x0=a==='start'?X:a==='end'?X-tw:X-tw/2,q=[x0,Y-fs+2,x0+tw,Y+3];if(x0<o.x0-1||x0+tw>o.x1+1||q[1]<o.y0||q[3]>o.y1)continue;
      /* a name on another name is worst, then a line through another dot, then a name on a dot; a short line is better than a long one */
      let n=far*.0005;box.forEach((c,j)=>{if(j===own)return;if(hit(q,c))n+=c.soft||(c.name?9:6);if(ld&&cuts(...ld,c))n+=c.soft||4});if(n<bc){bc=n;best=[X,Y,a,q,ld]}if(n<.05)break}
    if(!best||bc>.05&&!p.must)return;sum+=bc;const[X,Y,a,q,ld]=best;q.name=1;box.push(q);if(ld)for(let f=.2;f<1;f+=.2){const X=ld[0]+(ld[2]-ld[0])*f,Y=ld[1]+(ld[3]-ld[1])*f,b=[X-1,Y-1,X+1,Y+1];b.name=1;box.push(b)}
    if(ld)s+=`<line x1="${ld[0].toFixed(1)}" y1="${ld[1].toFixed(1)}" x2="${ld[2].toFixed(1)}" y2="${ld[3].toFixed(1)}" style="stroke:var(--ink);stroke-width:1"/>`;
    s+=T(X,Y,p.t,'n',a,`style="font-size:var(--pic-word);${p.bold??p.must?'font-weight:var(--w-name);':''}${HALO()}"`)});
  return o.cost?{s,c:sum}:s;
}
/* the month's change as it is printed; one that is printed 0.0% keeps its sign, as the count of those that are up has it (`cw`, src/newlook/figures/dashboard.py) */
const mon=h=>h.cw&&!h.c?(h.cw>0?'+':'\u2212')+'0.0%':sg(h.c);
function beads(v,k,L,travel){
  const B=L.bead,did=ask==='did',E=B.easy_to_sell,H0=v.noMonth?{...B.how_did_they_do,list_pct:null}:B.how_did_they_do,R=L.h.filter(h=>h.t!=null&&h.c!=null),N=L.h.length,jammed=h=>h.k>0,since='since '+day(L.month.bought);
  $('#c-beads').hidden=R.length<2;if(R.length<2){turns($('#beadOne'),[`${LATER}how much each share trades.`],0);put('beadMore','');return}
  /* both answers stand in the page, one unseen: the picture keeps its place when the question changes */
  turns($('#beadOne'),[`<b>${E.under_30_crore_a_day===N&&N>1?`All ${num(N)}`:`${cap(none0(E.under_30_crore_a_day))} of the ${N}`}</b> trade${E.under_30_crore_a_day<2?'s':''} less than \u20B930\u00a0Cr on a usual day${E.under_30_crore_a_day?`, ${none0(E.under_10_crore_a_day)} less than \u20B910\u00a0Cr`:''}.`,`<b>${H0.up===N&&N>1?`All ${num(N)}`:`${H0.up||'None'} of the ${N}`}</b> ${H0.up<2?'is':'are'} up this month${v.gap||H0.beat_the_index==null?'':` and ${H0.beat_the_index||'none'} did better than the ${L.ix.own?L.ix.s:'market'}`}.`],did?1:0);
  /* a list with a share that hardly trades spans too much for marks three times apart */
  const sums=R.map(h=>Math.max(.01,h.t)),far=Math.max(...sums)/Math.min(...sums)>2000;
  const named1=` ${POINT} a dot for its name.`,HOW=[howto(`filled: \u20B930\u00a0Cr a day or more. Open: less.${R.some(jammed)?' Crossed: stuck this month, one price all day.':''} Each mark on the scale is ${far?'ten':'about three'} times the one before.${named1}`),howto('filled: up this month. Open: down.'+named1)];
  const stuckOnes=L.h.filter(h=>h.k>0),atEnd=L.h.filter(h=>!h.k&&h.kc>0),when1=longDay(L.month.bought),told=L.h.every(h=>h.k==null)?`${LATER}which of them stood a whole day at the lowest allowed price, where nobody can sell.`
    :`${stuckOnes.length?`Stuck at the lowest allowed price on at least one day since ${when1}: ${and(stuckOnes.map(h=>h.z))}.`:''}${atEnd.length?`${stuckOnes.length?' Only closed there: ':`Closed at its lowest allowed price on a day since ${when1}, but not stuck: `}${and(atEnd.map(h=>h.z))}.`:''}`||`None of them closed at its lowest allowed price since ${when1}.`;
  put('beadMore',`Thin trading hurts on bad days, when everyone sells. ${told} Under \u201CHow did they do?\u201D a share bought on ${longDay(L.month.bought)} counts from that day.`);
  const jam=h=>!did&&jammed(h),val=(h,d=did)=>d?h.c:Math.max(.01,h.t),big=did?h=>(h.cw||h.c)>0:h=>h.t>=30,order=[...R].sort((a,b)=>val(a)-val(b)),lx=Math.log,REST=d=>({h:d?'Change this month':'Rupees traded on a usual day',r:[]});
  const tipOf=(h,d)=>({h:h.n,r:[['',d?mon(h):cr(h.t),d?(h.nw?since:'this month'):'on a usual day'],...(!d&&jammed(h)?[['',`${h.k} day${h.k>1?'s':''}`,'stuck at its lowest price']]:!d&&h.kc?[['',`${h.kc} day${h.kc>1?'s':''}`,'closed at its lowest price']]:[]),['',sg(-h.w).slice(1),'of the portfolio\u2019s money']]});
  const named=d=>{const s=[...R].sort((a,b)=>val(a,d)-val(b,d));return [...new Set([s[0],s.at(-1),...(d?[]:R.filter(jammed))])]};
  frame($('#c-beads'),{n:R.length,near:true,read:'Read the shares one by one',rest:REST(did),also:[REST(!did),...R.map(h=>tipOf(h,!did))],
    label:did?`Change of each share this month. ${order.map(h=>`${h.z} ${mon(h)}`).join('; ')}.${H0.list_pct==null?'':` The portfolio ${sg(H0.list_pct)}`}${v.gap?'':`, the ${L.ix.n} ${sg(H0.index_pct)}`}.`:`Rupees traded on a usual day. ${order.map(h=>`${h.z} ${cr(h.t)}`).join('; ')}.`,
    tip:i=>tipOf(order[i],did),turns:HOW,on:did?1:0,
    table:{head:['Share','This month','Traded a day'],rows:order.map(h=>[h.n,mon(h),cr(h.t)+(h.k?`, stuck ${h.k} day${h.k>1?'s':''}`:'')+(h.kc?`, closed at its limit ${h.kc} day${h.kc>1?'s':''}`:'')]).reverse()},
    draw(w,g){const sm=w<560,r=sm?9.5:12,pad=g+r+3,scale=d=>{const e=ends(R,d),f=d?q=>q:lx;return q=>pad+(f(q)-f(e[0]))/(f(e[1])-f(e[0]))*(w-2*pad)},x=scale(did),X2=scale(!did),ds=ends(R,did),P=settle(R,h=>x(val(h)),r,named(did)),
        /* one height for both questions */
        top=Math.max(...P.map(p=>p.y),...settle(R,h=>X2(val(h,!did)),r,named(!did)).map(p=>p.y)),lab=sm?74:64,h=lab+top+2*r+34,base=h-34;
      let s='';const by=ds[1]-ds[0]>95?20:ds[1]>30||ds[0]<-32?10:5,ticks=did?Array.from({length:61},(_,i)=>(i-30)*by).filter(q=>q>ds[0]&&q<ds[1]):(far?[.1,1,10,100,1000]:[.1,.3,1,3,10,30,100,300,1000]).filter(q=>q>ds[0]&&q<ds[1]);
      ticks.filter(q=>x(q)>g+14&&x(q)<w-g-14).forEach(q=>s+=`<line x1="${x(q).toFixed(1)}" x2="${x(q).toFixed(1)}" y1="${base+3}" y2="${base+9}" class="base"/>`+T(x(q),h-5,did?(q?sg(q,0):'0'):q<1?`\u20B9${q*100} lakh`:'\u20B9'+q.toLocaleString('en-IN')+' Cr','num','middle'));
      s+=H(0,w,base+3,'base');
      /* the lines to compare with are named at the top; the names of the shares stay below those words */
      const say=(X,t,c,side)=>(sm&&c?[t.slice(0,t.lastIndexOf(' ')),t.slice(t.lastIndexOf(' ')+1)]:[t]).map((q,i)=>T(X+(side<0?-6:6),14+i*16,q,'n',side<0?'end':'start',`style="font-weight:600;${c?'fill:'+c:''}"`)).join('');
      if(did){const a=v.gap?null:x(H0.index_pct),b=H0.list_pct==null?null:x(H0.list_pct),ord=a==null||b==null||a<=b;s+=(a==null?'':VL(a,3,base+3,'stroke:var(--mkt);stroke-width:2')+say(a,`${L.ix.s} ${sg(H0.index_pct)}`,'var(--mkt-t)',ord?-1:1))+(b==null?'':VL(b,3,base+3,'stroke:var(--yours);stroke-width:2')+say(b,`Portfolio ${sg(H0.list_pct)}`,'var(--yours-t)',ord?1:-1))}
      else s+=VL(x(30),3,base+3,'stroke:var(--ink);stroke-width:1.5;stroke-dasharray:4 4')+(x(30)-g<40?'':say(x(30),sm||x(30)-g<106?'thin':'thinly traded','',-1))+(x(30)+150<w-g?say(x(30),'\u20B930 Cr a day or more','',1):x(30)+66>w-g?'':['\u20B930 Cr','or more'].map((q,i)=>T(x(30)+6,14+i*16,q,'n','start','style="font-weight:600"')).join(''));
      const pts=new Map(),box=[];
      P.forEach(p=>{const cy=base-p.y-r,f=big(p.h)&&!jam(p.h);pts.set(p.h.s,[p.x,cy]);box.push([p.x-r-1,cy-r-1,p.x+r+1,cy+r+1]);s+=`<g class="bead" data-s="${p.h.s}">${ring(p.h.s,p.x,cy,r+(sm?2:3))}<circle cx="${p.x.toFixed(1)}" cy="${cy.toFixed(1)}" r="${f?r:r-1.25}" style="${f?'fill:var(--yours)':'fill:var(--bg);stroke:var(--yours);stroke-width:2.5'}"/>${jam(p.h)?`<path class="x" d="M${(p.x-r*.4).toFixed(1)} ${(cy-r*.4).toFixed(1)}l${(r*.8).toFixed(1)} ${(r*.8).toFixed(1)}m0 ${(-r*.8).toFixed(1)}l${(-r*.8).toFixed(1)} ${(r*.8).toFixed(1)}"/>`:''}</g>`});
      const N=named(did);s+=place(N.map(o=>({x:pts.get(o.s)[0],y:pts.get(o.s)[1],r,t:o.z,must:true,own:P.findIndex(p=>p.h===o)})),box,{fs:14,up:true,x0:g,x1:w-g,y0:sm?34:20,y1:base+2});
      s+='<g class="cur"></g>';
      return{h,svg:s,pts:order.map(o=>pts.get(o.s)),map:pts,top:0,bot:h,cur:i=>{const p=pts.get(order[i].s);return `<circle cx="${p[0].toFixed(1)}" cy="${p[1].toFixed(1)}" r="${r+3.5}" style="fill:none;stroke:var(--ink);stroke-width:2.5"/>`}}},
    painted(svg,g){if(travel&&beadAt&&!calm.matches)$$('.bead',svg).forEach(e=>{const a=beadAt.get(e.dataset.s),b=g.map.get(e.dataset.s);if(a&&b)e.animate([{transform:`translate(${a[0]-b[0]}px,${a[1]-b[1]}px)`},{transform:'none'}],{duration:650,easing:'cubic-bezier(.3,.1,.2,1)'})});travel=false;beadAt=g.map}});
}

/* ---------- the 20 rows ---------- */
let order='room',all20=false;
function trail(p,to){
  const w=84,h=34,X=[5,52,78],y=q=>6+Math.min(q,170)/170*(h-12),pts=p.map((q,i)=>q==null?null:[X[i],y(q)]);
  let s=`<line x1="0" x2="${w}" y1="${y(to)}" y2="${y(to)}" style="stroke:var(--ink2);stroke-width:1;stroke-dasharray:3 3"/>`;
  for(let i=1;i<3;i++)if(pts[i-1]&&pts[i])s+=`<path d="${pathOf([pts[i-1],pts[i]])}" style="fill:none;stroke:var(--yours);stroke-width:2"/>`;
  pts.forEach((q,i)=>{if(q)s+=`<rect x="${(q[0]-(i<2?1.5:2.5)).toFixed(1)}" y="${(q[1]-(i<2?4:6)).toFixed(1)}" width="${i<2?3:5}" height="${i<2?8:12}" rx="1.5" style="fill:var(--yours)"/>`});
  return `<svg viewBox="0 0 ${w} ${h}" width="${w}" height="${h}">${s}</svg>`;
}
/* what the words beside a name mean, said under the rows and in an opened one */
const DLVIS='what is bought must be taken, and not sold again on the same day; what one holds can be sold';
function rows(k,L,travel){
  const Q=L.rules,LIMIT={price:Q.price,average:Q.price,place:Q.place},TO={price:`to the ${Q.price}%\u00a0line`,average:`to the average\u00a0line`,place:`places to ${Q.place}th`},PD=L.place_days.map(d=>d?day(d):NA),bought='since '+day(L.month.bought);
  const host=$('#rows'),opened=new Set(host.dataset.k===k?$$('.row.open[data-s]',host).map(r=>r.dataset.s):[]),was=travel&&!calm.matches?new Map($$('.row[data-s]',host).map(r=>[r.dataset.s,r.offsetTop])):null;host.replaceChildren();
  const hd=el('div','row hd');hd.setAttribute('role','row');
  [['Mine','c-tick'],['Share','c-name'],['Room to the nearest selling limit','c-room'],['','c-places'],[`Dashed: ${Q.place}th`,'c-trail'],['This month','c-move'],['Part of the money','c-w r'],['Traded a day','c-t r']].forEach(([t,c])=>{const d=el('div',c,t);d.setAttribute('role','columnheader');hd.append(d)});
  $('.c-places',hd).innerHTML=`<em>Place on</em><span>${PD[0]}</span><span>${PD[1]}</span><b>${PD[2]}</b>`;
  host.append(hd);
  const M=Math.max(...L.h.map(h=>h.c),0),m=Math.min(...L.h.map(h=>h.c),0),span=M-m,z=-m/span*100;
  const R=order==='room'?L.h:[...L.h].sort((a,b)=>b.c-a.c||(b.cw||0)-(a.cw||0));
  /* the phone starts with the five that have least room, every share that meets or nears a rule, and any the reader ticked */
  const near=new Set([...L.h.slice(0,5),...L.h.filter(h=>h.st!=='clear'||mine.has(h.s))]);host.classList.toggle('all',all20);
  R.forEach(h=>{
    const r=el('div','row'+(near.has(h)?'':' extra'));r.setAttribute('role','row');r.dataset.s=h.s;
    const cell=(c,html,role='cell')=>{const d=el('div',c);d.setAttribute('role',role);d.innerHTML=html;r.append(d);return d};
    const tk=cell('c-tick',`<label class="tick"><input type="checkbox"${mine.has(h.s)?' checked':''}><span></span><em>I hold it</em></label>`);$('input',tk).setAttribute('aria-label','I hold '+h.n);if(phone.matches)$('.c-tick',r).insertAdjacentHTML('beforeend',`<a class="on-link" href="${toShare(h.s)}" aria-label="${h.n}: its own page">Its own page ${ico('right')}</a>`);
    $('input',tk).addEventListener('change',e=>{e.target.checked?mine.add(h.s):mine.delete(h.s);keepMine(D.as_of);$$(`[data-mine="${h.s}"]`).forEach(c=>c.classList.toggle('on',mine.has(h.s)));held(L)});
    const DLV=D.limited?.[h.s],flag=dry(h)?['hardly traded',`hardly traded on ${day(D.as_of)}`]:DLV?['delivery only',`delivery only since ${day(DLV)}`]:null;
    const two=`<span class="nn">${h.n}</span><small${flag?' class="flag"':''}><span class="ind">${h.i}${flag?'; ':''}</span>${flag?`<b>${flag[1]}</b>`:''}</small>`,nm=cell('c-name nm',phone.matches?two:`<a class="nl" href="${toShare(h.s)}">${two}</a>`,'rowheader');
    const op=el('button','opn');op.type='button';op.setAttribute('aria-expanded','false');op.setAttribute('aria-label',`More on ${h.n}`);op.innerHTML=ico('chev');nm.prepend(op);op.addEventListener('click',()=>op.setAttribute('aria-expanded',r.classList.toggle('open')));if(opened.has(h.s)){r.classList.add('open');op.setAttribute('aria-expanded',true)}
    const out=h.st==='sell',off=h.st==='off';
    /* the nearest rule is the one with least of its own room; the fall to the price line is told beside it where one bad day reaches it, and first where an ordinary one does (`od`, half of its days move more) */
    const fall=h.hi==null?null:(1-(1-Q.price/100)/(1+(h.hx??h.hi)/100))*100,oneDay=fall<=h.od,also=!out&&!off&&h.room!=null&&h.rule!=='price'&&fall>0&&(fall<3||oneDay),toLine=`<b>${fall<.05?'under 0.1%':un(fall)}</b> ${TO.price}`;
    cell('c-room',out||off||h.room==null?`<div class="lol past">${out||off?ico('care'):''}<span>${off?`<b>${cap(goneFrom(L,1)).split(' in ')[0].split(' among ')[0]}</b> ${goneFrom(L,1).slice('no longer '.length)}`:!out?'Not known':h.rule==='close'?`<b>No close</b> of ${day(D.as_of)}`:h.rule==='place'?`<b>${f1('place_'+h.s,ord(h.p[2]))}</b> place; limit ${Q.place}th`:h.rule==='price'?`<b>${lower(h,L)}</b> below its high; limit ${Q.price}%`:`Below its <b>${Q.average}-day average</b>`}${flag?`<span class="brief"> \u00B7 ${flag[0]}</span>`:''}</span></div>`
      :`<div class="lol${also?' two':''}" style="--w:${Math.min(1,h.room/LIMIT[h.rule]).toFixed(3)}"><i></i><u></u><span>${(a=>also?oneDay?[toLine,a].join('; '):[a,toLine].join(', '):a)(`${h.rule==='place'&&h.p[2]!=null?`<span class="slim">${ord(h.p[2])}, </span>`:''}<b>${h.rule==='place'?h.room:h.room>=0&&h.room<.05?'under 0.1%':un(h.room)}</b> ${TO[h.rule]}`)}${flag?`<span class="brief"> \u00B7 ${flag[0]}</span>`:''}</span></div>`);
    cell('c-places num',h.p.map((q,j)=>{const t=q==null?`<abbr title="Did not pass the filters that day"><span class="wide">${NA}</span><span class="slim">did not pass the filters</span></abbr>`:q;const d=`<small>${j?'':'place on '}${PD[j]}</small>`;return j<2?`<span>${d}${t}</span>`:`<b>${d}${t}</b>`}).join(''));
    const tr=cell('c-trail',trail(h.p,Q.place));tr.setAttribute('aria-hidden','true');
    const wd=Math.abs(h.c)/span*100;
    cell('c-move num',`<span class="mv" aria-hidden="true"><i class="${h.c<0?'dn':''}" style="left:${(h.c<0?z-wd:z).toFixed(1)}%;width:${wd.toFixed(1)}%"></i><u style="left:${z.toFixed(1)}%"></u></span><b>${f1('move_'+h.s,mon(h))}</b><small${h.nw?' class="nw"':''}> ${h.nw?bought:'this month'}</small>`);
    cell('c-w r num',`<small>${h.i} \u00B7 weight\u00a0</small>${un(h.w)}`);
    cell('c-t r num',h.t==null?flag&&h.tl!=null?`<b class="thin">${cr(h.tl)}</b><small class="on"><span class="tr"> traded</span> on ${day(D.as_of)}</small>`:NA:flag&&h.tl!=null?`${h.t<30?`<b class="thin">${cr(h.t)}</b>`:cr(h.t)}<small class="on"><span class="tr"> traded a day,</span> ${cr(h.tl)} on ${day(D.as_of)}</small>`:`${h.t<30?`<b class="thin">${cr(h.t)}</b>`:cr(h.t)}<small> traded a day</small>`);
    const notes=[off?h.off+'.':'',also&&oneDay?`On half of its days it moves more than ${un(h.od)}: one such day down brings it past the ${Q.price}%\u00a0line.`:'',DLV?`<b>Delivery only:</b> ${DLVIS}.`:''].filter(Boolean);if(notes.length)cell('c-note',notes.join(' '));
    host.append(r);
    if(was?.has(h.s)){const d=was.get(h.s)-r.offsetTop;if(d)r._d=d}
  });host.dataset.k=k;
  if(was)$$('.row[data-s]',host).forEach(r=>{const d=was.get(r.dataset.s)-r.offsetTop;if(d)r.animate([{transform:`translateY(${d}px)`},{transform:'none'}],{duration:480,easing:'cubic-bezier(.3,.1,.2,1)'})});
  const bt=$('#all20');bt.setAttribute('aria-expanded',all20);bt.textContent=all20?'Show only the closest to a rule':`Show all ${L.h.length} shares`;
  held(L);
}
function held(L){const n=L.h.filter(h=>mine.has(h.s)).length;$('#mine-say').innerHTML=(n?`You ticked <b>${n} of these ${L.h.length}</b>: ${n===1?'it is ringed in every picture that shows it':'they are ringed in every picture that shows them'}.`:'<span class="wide">Tick the shares you hold and they are ringed in every picture that shows them.</span><span class="slim">Open a row to tick a share you hold. It is then always shown here, and ringed in every picture of the portfolio.</span>')+' The ticks stay on this device.'}
/* what is so at the last closes, never what "would" be: who is past a selling limit, who has no close, who is no longer in its index */
const pastNow=(L,v)=>{const G=L.leaving,off=G.filter(g=>g.off).length,mute=G.filter(g=>!g.off&&L.by[g.s]?.rule==='close').length,p=G.length-off-mute,A=[p?`${shares(p)} ${p===1?'is past its selling limit':'are past their selling limits'}`:'',mute?`${p?num(mute):shares(mute)} ${mute===1?'has':'have'} no close of ${longDay(v.asOf)}`:'',off?`${p||mute?num(off):shares(off)} ${off===1?'is':'are'} ${goneFrom(L,off)}`:''].filter(Boolean);return A.length?cap(A.join(', ')):'No share is past its selling limit'};
/* of which closes that speaks, and on which closes selling is decided: a day to come, today, or one whose prices are not here */
const decided=(v,known)=>{const W=v.next[0],d=`${WD[dt(W).getUTCDay()].slice(0,3)} ${longDay(W)}`,past=v.wait||v.late&&gone(W,v.now);return known?`Decided on the closes of ${d}`:`By the closes of ${longDay(v.asOf)}. Selling ${past?`was due to be decided on the closes of ${d}, which are not here yet`:W===v.now.slice(0,10)?`is decided on today\u2019s closes, ${d}`:`is decided on the closes of ${d}`}`};
/* fewer than 20 pass the filters: the places nobody takes hold cash */
const places=(L,out,in_,stay)=>{const e=20-(L.h.length-out+in_);return e>0?` ${cap(num(e))} of the 20 places ${stay==='stay'&&e===1?'stays':stay} empty: no other share fits the rules, and that money is cash.`:''};
const namesOf=a=>and(a.map(g=>g.z+(g.p==null?'':` (${ord(g.p)})`)));
const nextIn=(come,n)=>n?`If ${n===1?'it leaves':n===2?'both leave':`all ${num(n)} leave`}, ${come.length?`${namesOf(come)} ${come.length===n?n===1?'takes its place':'take their places':come.length===1?'comes in':'come in'}`:'no share comes in'}.`:come.length?`First in line for the free place${come.length===1?'':'s'}: ${namesOf(come)}.`:'None comes in unless one leaves.';
function next(v,k,L){
  const n=L.leaving.length,come=L.joining,Q=L.rules,[W,B]=v.next,off=L.leaving.filter(g=>g.off).length,known=W<=v.asOf,E=D.early,C=L.changed;
  $('#h-next').textContent=v.phase==='bought'?`${cap(shares(n))} left at the close of ${day(B)}.`:known&&!v.late?`${n?cap(shares(n)):'No share'} leave${n<2?'s':''} at the close of ${day(B)}.`:`${pastNow(L,v)}.`;
  put('nextOne',`${decided(v,known)}: ${known||n<1?'a share leaves':n===1?'it leaves':'each leaves'} if ${known?'it is ':'it is then '}past <b>${Q.place}th</b> place, more than <b>${Q.price}%</b> below its one-year high, or below its <b>${Q.average}-day average</b>.${L.counted!=null&&L.counted<=Q.place?` Only ${L.able} pass both filters, so the place sells none now.`:''}${off?` ${cap(num(off))} go${off===1?'es':''} because ${off===1?'it is':'they are'} ${goneFrom(L,off)}.`:''}`);
  put('nextSub',`${!known||v.late?nextIn(come,n):come.length?`${cap(num(come.length))} other${come.length===1?'':'s'} ${come.length===n?`${v.phase==='bought'?'took':n===1?'takes':'take'} ${n===1?'its place':'their places'}`:v.phase==='bought'?'came in':`come${come.length===1?'s':''} in`}: ${namesOf(come)}.`:`No share ${v.phase==='bought'?'came':'comes'} in.`}${places(L,n,come.length,known&&!v.late?v.phase==='bought'?'stayed':'stay':'would stay')} ${known?`The close of ${day(W,{wd:1})} decided.`:`All of this can change until the check.`}`);
  put('placeWhat',`A place is a share\u2019s rank for strength among those that pass both filters: above their ${Q.buy}-day average and at most ${Q.price}% below their one-year high. Shares of the portfolio that are past no other selling limit count too, so a place here can be a little better than on the Screener, which counts all ${L.from}. The average of ${Q.average} days is a share\u2019s average price over about ${Q.average} trading days; recent days count more.`);
  /* the count is Actions' own (src/newlook/figures/dashboard.py, early_plan) */
  put('nextSure',known?'':!E?`${LATER}how often a share past a limit before the check is sold at it.`:`On past prices, ${E.checks} checks${k==='total_market'?'':' of the Total Market portfolio\u2019s rule'}: of 100 shares past a limit ${num(E.days)} evenings before the check, ${E.left} were sold; of 100 that were sold, ${E.unseen} had not been past one then. <a href="actions#early">Other evenings, on Actions</a>`);
  put('newRule',`At the monthly check a share is sold if it is past ${Q.place}th place, more than ${Q.price}% below its one-year high, or below its ${Q.average}-day average. <a href="guide#changed">Have the rules changed?</a>`);
  put('change',`${C.sold?L.h.length<20?`${cap(shares(C.sold))} ${C.sold===1?'was':'were'} sold`:`${cap(num(C.sold))} of the ${L.h.length} changed`:'No share changed'} on ${day(C.on)}. ${WAY?`Usually it is about ${num(Math.round(WAY.change.usual))}, ${between(WAY.change.half)} in half of all checks, on past prices${k==='total_market'?'':', in the Total Market portfolio; for this one it is not counted'}.`:`${LATER}how many usually change, on past prices.`}${k==='smaller_companies'&&C.on==='2026-12-31'?` ${SMALLPOOL} Most of those sold left for that alone.`:''}`);
  put('placeNote',`The ${Q.price}%\u00a0line: ${Q.price}% below the one-year high. The bar: what is left of ${Q.place} places, or of that ${Q.price}%.${L.h.some(h=>h.nw)?` This month: a share bought on ${day(L.month.bought)} counts from that day.`:''}${L.h.some(h=>h.p.includes(null))?`<span class="wide"> ${NA}: did not pass the filters that day.</span>`:''}${L.h.some(h=>h.t<30&&h.t!=null)?'<span class="wide"> Traded a day, in bold: under \u20B930\u00a0Cr.</span>':''}${L.h.some(h=>D.limited?.[h.s]&&!dry(h))?`<span class="wide"> Delivery only: ${DLVIS}.</span>`:''}`);
}
/* 17 of 100 is told as 1 share in 6, where that is within half a share of 100; 19.5 stays 19 in 100 */
const inHundred=v=>{const n=Math.round(100/v);return Math.abs(100/n-v)<.5?`1 share in ${n}`:`${Math.round(v)} shares in 100`};
function dates(v,k,L){
  const J=D.jolt,out=[],to=SCHED.find(s=>!gone(s[0],v.now)&&s!==v.next)?.[0]||'9';
  SCHED.forEach(([r,b])=>{if(out.length>1||gone(b,v.now))return;
    out.push(gone(r,v.now)?[b,v.late||r>v.asOf?'The trades are due':'It buys and sells',1]:[r,`${out.length?'The check after, trades':'Next check, trades'} ${day(b)}`,1])});
  const res=(L.results||[]).filter(([d,s])=>L.by[s]&&!gone(d,v.now));res.slice(0,8).forEach(([d,s])=>out.push([d,`${L.by[s].n} results`]));
  D.calendar.shut.forEach(([d,name])=>{if(d<=to&&!gone(d,v.now))out.push([d,`Market holiday, ${name}`])});
  $('#dates').innerHTML=out.sort((a,b)=>a[0]<b[0]?-1:1).map(r=>`<li${r[2]?' class="l"':''}><b>${day(r[0],{wd:1})}</b><span>${r[1]}</span></li>`).join('');
  put('datesNote',`${res.length>8?`${num(res.length-8)} more shares of the portfolio have named a results date; <a href="${toList('actions',cur,'dates')}">all are on Actions</a>.`:D.ages.results_old&&L.results?`${res.length?'No other share in the portfolio':'No share in the portfolio'} had named a results date by ${longDay(D.ages.results_old)}. What was announced since is not here yet.`:res.length?'No other share in the portfolio has named a results date.':L.results?'We know of no results date ahead for this portfolio.':LATER+'the dates of the next results of these shares.'} ${J?`On a results day ${inHundred(J.moved)} moved more than 5% against the Nifty 500; on any other day ${Math.round(J.other)} in 100 did (${J.since} to ${J.to.slice(0,4)}).`:`${LATER}how much more a share moves on its results day than on an ordinary one.`}`);
}

/* ---------- what stands behind the 20 prices ---------- */
const quarter=()=>{const m=+D.ages.quarter.slice(5,7);return `${MON[(m+9)%12]} to ${MON[m-1]}`};
function back(k,L){
  const B=L.back,Q=L.dear,R=L.h,N=R.length,edge=R.filter(h=>h.dr==='edge'),none=R.filter(h=>h.pe==null),dark=R.filter(h=>h.pe!=null&&h.dr!=='edge'&&h.g==null)/* no growth to draw: a loss in both quarters, too small a profit or a loss a year ago, or one of the two not here */,P=R.filter(h=>h.pe!=null),noPct=h=>h.dr==='edge'||h.g==null/* growth that no per cent can tell: it stands in the grey strip */,few=B.cost_less_than_middle_of_range,lossN=none.filter(h=>h.loss).length,priced=Math.min(N,B.costs_known+lossN)/* a share with a loss has results, and no price in times of profit */,G=D.growers,lack=L.no_results/L.of;
  $('#c-back').hidden=P.length<2;
  const seen=R.filter(h=>h.xq!=null&&h.xa!=null).length;
  if(D.ages.quarter===null){/* the file of results is not here */put('backHead','What these companies earned is not here yet.');put('backOne',`${LATER}the companies\u2019 results. The rule looks at none of them.`);['backDear','backNot'].forEach(i=>put(i,''));sure('sure5','');return}
  put('backHead',`${seen<N?seen&&B.earned_more_of_20===seen?seen===1?'The one whose results we have':`Of the ${num(seen)} whose results we have, all`:`Of the ${seen} whose results we have, ${B.earned_more_of_20}`:`${B.earned_more_of_20} of ${N}`} earned more${R.some(h=>h.xq<0&&h.xa<h.xq)?', or lost less,':''} last quarter than a year ago.${B.cost_over_100_times?` ${cap(num(B.cost_over_100_times))} cost${B.cost_over_100_times===1?'s':''} over 100 times profit without other income.`:''}`);
  put('backOne',B.middle_growth_of_list_pct==null?'The rule looks at none of this.':`Without other income (interest, investments, one-off gains) the middle one earned <b>${un(B.middle_growth_of_list_pct,0)} ${B.middle_growth_of_list_pct<0?'less':'more'}</b>, against ${(B.middle_growth_of_range_pct<0?'\u2212':'')+un(B.middle_growth_of_range_pct,0)} among the ${L.from} it is chosen from. The rule looks at none of this.`);
  put('backDear',Q.list_middle==null||Q.range_middle==null?'':`${Q.list_middle>Q.range_middle?'You pay for it: the':'The'} middle share of the portfolio costs <b>${Q.list_middle} times</b> its yearly profit without other income, against ${Q.range_middle} for the middle one of the ${L.from}; a loss counts as the dearest. ${few?`Only ${num(few)} of the ${priced<N?`${num(priced)} whose results we have`:N} cost${few===1?'s':''}`:`None of ${priced<N?`the ${num(priced)} whose results we have`:'them'} costs`} less than that.${lossN?` ${cap(num(lossN))} lost money, so ${lossN===1?'it has':'they have'} no price in times of profit.`:''}${priced<N?` Of the other ${num(N-priced)} the price for profit is not known.`:''}${G&&Q.list_middle>Q.range_middle?` Fast growth explains ${G.fastest_fifth>G.rest?'only part of it':'none of it'}: of the 750${k==='smaller_companies'?' larger companies':''} with a profit a year ago, the fastest-growing fifth cost ${G.fastest_fifth} times, the others ${G.rest}.`:''}${Q.list_middle>Q.range_middle?' A high price leaves more room to fall if profits slip.':''}`);
  const notes=[],own=R.filter(h=>h.ps&&h.dr==='dot');const blank=none.filter(h=>h.xq==null);if(blank.length)notes.push(`Of ${and(blank.map(h=>h.z))} we have no results, so ${blank.length===1?'it is':'they are'} not drawn.`);const late=none.filter(h=>h.xq!=null&&!h.why&&!h.loss);if(late.length)notes.push(`Of ${and(late.map(h=>h.z))} we have no price in times of profit just now, so ${late.length===1?'it is':'they are'} not drawn.`);none.filter(h=>h.xq!=null&&!late.includes(h)).forEach(h=>notes.push(h.why?`${h.z}\u2019s price in times of profit is not clear without other income, so it is not drawn: ${h.why}.`:h.xq>0?`${h.z} lost money over the last four quarters, other income left out, so it has no price in times of profit and is not drawn.`:`Other income left out, ${h.z} lost \u20B9${Math.round(-h.xq)}\u00a0Cr in the quarter${h.xa<h.xq?`, less than the \u20B9${Math.round(-h.xa)}\u00a0Cr of a year ago, so it counts among the ${B.earned_more_of_20}`:''}. Over the last four quarters it lost money too, so it has no price in times of profit and is not drawn.`));
  if(own.length)notes.push(`${and(own.map(h=>h.z))} ${own.length>1?'are':'is'} drawn by profit per share, other income left out: part of the group\u2019s result belongs to outside owners, and the two went different ways.`);if(edge.length)notes.push([[edge.filter(h=>!(h.xa<0)),'almost nothing'],[edge.filter(h=>h.xa<0),'a loss']].filter(([a])=>a.length).map(([a,t])=>`${and(a.map(h=>h.z))} grew from ${t}`).join('; ')+', so no per cent can be given.');
  const lost=dark.filter(h=>h.xq<0&&h.xa<0),taxed=dark.filter(h=>h.dr==='not compared'),little=dark.filter(h=>h.xq!=null&&!lost.includes(h)&&!taxed.includes(h)),cr=v=>Math.abs(v)<1?'almost nothing':`\u20B9${Math.round(Math.abs(v)).toLocaleString('en-IN')}\u00a0Cr`/* no per cent is no loss: each is told with its two amounts */;
  if(taxed.length)notes.push(`${and(taxed.map(h=>h.z))} paid a tax under 0 or over 60 of 100 in the quarter or in the same one a year ago. Such profits are not compared, so ${taxed.length===1?'it stands':'they stand'} in the grey strip.`);
  if(little.length)notes.push(`${and(little.map(h=>h.xq<=-1?`${h.z} lost ${cr(h.xq)} after earning ${cr(h.xa)}`:`${h.z} earned ${cr(h.xq)} against ${h.xa<=-1?'a loss of ':''}${cr(h.xa)}`))} a year ago, other income left out: from ${[little.some(h=>h.xa>-1)&&'so little',little.some(h=>h.xa<=-1)&&'a loss'].filter(Boolean).join(' or ')} we count no per cent, so ${little.length===1?'it stands':'they stand'} in the grey strip.`);
  [[lost,a=>`${and(a.map(h=>h.z))} lost money in the quarter and in the same one a year ago, other income left out, so there is no growth to tell and ${a.length===1?'it stands':'they stand'} in the grey strip.`],[dark.filter(h=>h.xq==null),a=>`Of ${and(a.map(h=>h.z))} we do not have both quarters, so ${a.length===1?'it stands':'they stand'} in the grey strip.`]].forEach(([a,w])=>a.length&&notes.push(w(a)));
  put('backNot',notes.join(' '));
  sure('sure5',`Growth is one quarter, ${quarter()}, against the same quarter a year ago: one good quarter is not a trend. The middle one is counted among those with a profit a year ago.${lack>.02?` Results of ${L.no_results} of the ${L.from} companies are missing.`:''}`);
  if(P.length<2)return;
  /* why a share stands in the grey strip, in a few words */const whyNot=h=>h.dr==='edge'?h.xa<0?'after a loss':'from almost nothing':h.dr==='not compared'?'not compared: an odd tax':h.xq==null?'one of the quarters is not here':h.xa<=-1?'after a loss':'from almost nothing';
  const gone1=none.filter(h=>h.loss),gone2=none.filter(h=>!h.loss),notHere=[gone1.length?`${and(gone1.map(h=>h.z))}, which lost money over the year`:'',gone2.length?`${gone2.length>3?num(gone2.length)+' others':and(gone2.map(h=>h.z))}, without a clear price in times of profit`:''].filter(Boolean).join('; ');
  const cr0=v=>sg(v,Math.abs(v)<10&&(+v).toFixed(1)%1?1:0).replace('+','').replace('%',''),XR=[-100,Math.max(250,...P.map(h=>noPct(h)?0:h.g))],gx=h=>noPct(h)?null:h.g,ord2=[...P].sort((a,b)=>(gx(a)??999)-(gx(b)??999));
  frame($('#c-back'),{n:P.length,near:true,read:'Read the companies one by one',rest:{h:POINT+' a dot for its name',r:[]},
    label:`Profit against a year ago, and price in times of yearly profit, both without other income. ${ord2.map(h=>`${h.z}: ${noPct(h)?whyNot(h):sg(h.g,0)}, ${h.pe.toFixed(0)} times`).join('; ')}. The middle share of the ${L.from} costs ${Q.range_middle} times.`,
    tip:i=>{const h=ord2[i];return{h:h.n,r:[['',noPct(h)?whyNot(h):sg(h.g,0),noPct(h)?'':'profit against a year ago'],['',h.pe.toFixed(0),'times a year\u2019s profit, without other income'],['',`${cr0(h.pa)} \u2192 ${cr0(h.pq)}`,`\u20B9 Cr with other income, a year ago and now${!noPct(h)&&h.pa>0&&h.pq>0&&h.pq/h.pa<=11?`: ${sg((h.pq/h.pa-1)*100,0)}`:''}`]]}},
    how:'further right, profit grew faster. Higher up, the share costs more times its yearly profit; each step up is a doubling. Both without other income.'+(P.some(noPct)?' Grey strip: no per cent can be given.':'')+(P.some(h=>h.pe>=100)?' Bold: over 100 times profit.':'')+(notHere?` Not drawn: ${notHere}.`:''),
    table:{head:['Company','Profit v a year ago','Price in times of profit, without other income','Profit as filed, \u20B9 Cr'],rows:[...ord2.map(h=>[h.n,noPct(h)?whyNot(h):sg(h.g,0),h.pe.toFixed(0),`${cr0(h.pa)} \u2192 ${cr0(h.pq)}`]),...none.map(h=>[h.n,h.dr==='edge'?'from almost nothing':NA,h.why?'not clear':h.xq==null?NA:'loss',`${cr0(h.pa)} \u2192 ${cr0(h.pq)}`])]},
    draw(w,g){const sm=w<560,h=sm?480:520,l=sm?g+30:38,r=sm?g:8,t=24,b=sm?46:48,ew=sm?66:92,lg=Math.log2,lo=Math.min(20,...P.map(p=>p.pe))*.8,hi=Math.max(...P.map(p=>p.pe))*1.18;
      const x=q=>l+(sm?8:0)+(q-XR[0])/(XR[1]-XR[0])*(w-l-r-ew-(sm?8:0)),y=q=>t+(h-t-b)*(lg(hi)-lg(q))/(lg(hi)-lg(lo)),R0=sm?7.5:11;let s='';const box=[],soft=(a,n=.3)=>{a.soft=n;box.push(a)};
      const pts=ord2.map(p=>[noPct(p)?w-r-ew/2+2:x(p.g),y(p.pe)]);/* two of the strip that would lie on one another stand side by side */ord2.forEach((p,i)=>{if(noPct(p)&&ord2.some((q,j)=>j<i&&noPct(q)&&Math.hypot(pts[j][0]-pts[i][0],pts[j][1]-pts[i][1])<2*R0))pts[i][0]+=(i%2?1:-1)*R0*1.9});pts.forEach(p=>box.push([p[0]-R0-1,p[1]-R0-1,p[0]+R0+1,p[1]+R0+1]));
      const ym=y(Q.range_middle);[6.25,12.5,25,50,100,200,400,800,1600,3200].filter(q=>q>lo&&q<hi).forEach(q=>{const n=q<10?6:q,ty=y(q)+(ym>y(q)-20&&ym<y(q)+2?15:-4);s+=sm?H(0,w,y(q))+T(g,ty,n,'num'):H(l,w-r,y(q))+T(l-7,y(q)+5,n,'num','end');if(sm)box.push([g,ty-12,g+28,ty+3])});
      s+=VL(x(0),t-6,h-b,'stroke:var(--ink2);stroke-width:1.25');soft([x(0)-1.5,t,x(0)+1.5,h-b],.2);
      (XR[1]>260?[-100,0,...(sm?[]:[100]),200,400,600,800,1000].filter(q=>q<XR[1]):sm?[-50,0,100,200]:[-100,-50,0,50,100,150,200]).forEach(q=>s+=T(x(q),h-b+19,q?sg(q,0):'0','num','middle'));
      s+=T((x(-100)+x(200))/2,h-5,'profit against a year ago','','middle')+T(sm?g:l-7,13,sm?'times yearly profit without other income':'price, in times of yearly profit without other income','','start');
      if(P.some(noPct))s+=`<rect x="${(w-r-ew+4).toFixed(1)}" y="${t-6}" width="${ew-4+(sm?g:0)}" height="${(h-t-b+6).toFixed(1)}" style="fill:var(--soft)"/>`+T(w-r-ew/2+2,h-b+19,'no','','middle')+T(w-r-ew/2+2,h-b+35,'per cent','','middle');
      s+=`<line x1="${sm?0:l}" x2="${sm?w:w-r}" y1="${ym.toFixed(1)}" y2="${ym.toFixed(1)}" style="stroke:var(--mkt);stroke-width:2.5"/>`;
      ord2.forEach((p,i)=>{s+=ring(p.s,...pts[i],R0+(sm?2.5:3.5))+`<circle cx="${pts[i][0].toFixed(1)}" cy="${pts[i][1].toFixed(1)}" r="${R0}" style="fill:var(--yours);stroke:var(--bg);stroke-width:1.5"/>`});
      const fs=14,hit=(a,c)=>a[0]<c[2]&&a[2]>c[0]&&a[1]<c[3]&&a[3]>c[1];let mx=null;
      for(const ml of [`Middle of the ${L.from}: ${Q.range_middle}`,`Middle: ${Q.range_middle}`]){const mw=ml.length*fs*.5;const Xs=[w-r-ew-mw-6,x(0)+8,x(60),x(85),l+30];for(let X=l+2;X+mw<w-(sm?4:r);X+=6)Xs.push(X);for(const X of Xs)for(const dy of [-6,fs+3]){const q=[X,ym+dy-fs,X+mw,ym+dy+3];if(mx==null&&X>l&&X+mw<w-(sm?2:r)&&!box.some(c=>!c.soft&&hit(q,c))){mx=[X,ym+dy,ml];q.name=1;box.push(q)}}}
      if(mx)s+=T(mx[0],mx[1],mx[2],'n','start',`style="font-size:var(--pic-word);font-weight:var(--w-name);fill:var(--mkt-t);${HALO()}"`);
      soft([l,ym-1,w-r,ym+1],.5);
      /* every share above 100 times profit and every one whose profit fell carries its name; the others where there is room */
      const must=p=>p.pe>=100||p.g!=null&&p.g<0||noPct(p),far=p=>Math.abs(p.g??300)+lg(p.pe/50)**2*60,pri=[...ord2.keys()].sort((a,c)=>must(ord2[c])-must(ord2[a])||far(ord2[c])-far(ord2[a]));
      s+=place(pri.map(i=>({x:pts[i][0],y:pts[i][1],r:R0,t:ord2[i].pe>=100?`${ord2[i].z} ${Math.round(ord2[i].pe)}`:ord2[i].z,must:true,bold:ord2[i].pe>=100,own:i})),box,{fs,x0:sm?g:l,x1:w-(sm?4:0),y0:t-10,y1:h-b});
      s+='<g class="cur"></g>';
      return{h,svg:s,pts,top:0,bot:h-b,cur:i=>`<circle cx="${pts[i][0].toFixed(1)}" cy="${pts[i][1].toFixed(1)}" r="${R0+3}" style="fill:none;stroke:var(--ink);stroke-width:2.5"/>`}}});
}

/* ---------- the leaders keep changing: 50 places, 14 dates, three sectors ---------- */
function leaders(k,L){
  const S=L.sector,sn=S[0]==='Capital goods'?'Capital goods (machines and equipment)':S[0],G=D.lead,sm=k==='smaller_companies',on=V.old?'on '+day(V.asOf):'today';
  put('dotsHead',L.h.length===1?'Its one share':`The ${L.h.length||20} shares`);
  put('sector',S?`${sn} is the portfolio\u2019s largest sector: <b>${un(S[1],0)}</b> of its money${S[2]==null?'':`, against ${un(S[2],0)} of ${k==='total_market'?'the market':`the ${L.from} it can choose from`}`}. At the check no sector may pass ${D.limit}%.`:'');
  const A2=D.led_again;put('leadNo',`${A2?`In ${A2.years} years since ${A2.from_year} the best sector index of a year led again ${A2.times?A2.times===1?'once':A2.times===2?'twice':num(A2.times)+' times':'not once'}; chance alone would give about ${Math.round(A2.by_chance)}.`:`${LATER}in how many years the year\u2019s best sector led again.`}${sm?' The 50 are counted among the 750 larger companies, so none of this portfolio\u2019s shares can be one of them.':''}`);
  $('#c-lead').hidden=$('#three-h').hidden=!G;if(!G){put('leadHead','Which sectors lead?');put('leadOne',`${LATER}the closes of past months could not be read.`);return}
  const[a,b,c]=G.sectors,hi=b.n.indexOf(Math.max(...b.n)),R=G.days.map((d,i)=>[d,...G.sectors.map(s=>s.n[i])]),n=R.length,P=G.sectors.map((s,i)=>[s.name,i+1]),mm=s=>MON[+s.slice(5,7)-1].slice(0,3)+' '+s.slice(0,4),low=s=>s==='IT'?s:s[0].toLowerCase()+s.slice(1);
  put('leadHead',G.leads_now===a.name?`${a.name} leads, as it did a year ago.`:'The leaders keep changing.');
  put('leadOne',`Of the 50 strongest shares, <b>${a.n[0]}</b> were in ${low(a.name)} a year ago, <b>${b.n[hi]}</b> in ${low(b.name)} ${hi===n-1?on:`in ${MON[+G.days[hi].slice(5,7)-1]}${G.days[hi].slice(0,4)===V.asOf.slice(0,4)?'':' '+G.days[hi].slice(0,4)}`}${V.late?';':', and'} <b>${c.n[n-1]}</b> are in ${low(c.name)} ${on}. This is no guide to what leads next.`);
  frame($('#c-lead'),{n,near:true,read:'Read the dates one by one',rest:{h:'The 50 strongest of the 750, month by month',r:[]},
    label:`How many of the 50 strongest shares each sector held at ${n} dates. ${P.map(p=>`${p[0]}: ${R.map(r=>r[p[1]]).join(', ')}`).join('. ')}.`,
    tip:i=>({h:`${day(R[i][0],{y:1})}, of the 50 strongest`,r:P.map(p=>['',String(R[i][p[1]]),p[0].toLowerCase()])}),
    cap:'one dot is one of the 50 on that date. On top, the highest month; below, a year ago and now.',
    table:{head:['Date',...P.map(p=>p[0]),'All others'],rows:R.map(r=>[day(r[0],{y:1}),r[1],r[2],r[3],50-r[1]-r[2]-r[3]].map(String)).reverse()},
    draw(w,e){const sm=w<560,gp=sm?14:36,pw=(w-2*e-2*gp)/3,p=pw/n,r=p/2-(sm?.6:1.2),mx=Math.max(24,...G.sectors.flatMap(s=>s.n)),hp=sm?p*1.5:p,t=sm?42:54,h=t+mx*hp+46,base=h-46;let s='';const pts=[],at=g=>e+g*(pw+gp);
      P.forEach(([name,c],g)=>{const x0=at(g),v=R.map(q=>q[c]),hi=v.indexOf(Math.max(...v));
        s+=T(x0,sm?14:18,name,'v','start',`style="font-size:var(${sm?'--pic-name':'--picx-18'})"`)+H(x0,x0+pw,base+2,'base');
        v.forEach((q,i)=>{for(let j=0;j<q;j++)s+=`<circle cx="${(x0+(i+.5)*p).toFixed(1)}" cy="${(base-(j+.5)*hp).toFixed(1)}" r="${(sm?p/2+.4:r).toFixed(1)}" style="fill:var(--mkt)"/>`;});
        /* the highest month above its column; a year ago and now under theirs, with the date */if(hi&&hi<n-1)s+=T(x0+(hi+.5)*p,base-v[hi]*hp-6,v[hi],'v num','middle');
        s+=T(x0,base+21,v[0],'v num')+T(x0+pw,base+21,v[n-1],'v num','end');
        s+=T(x0,h-4,sm?mm(G.days[0]).replace(' 20',' \u2019'):mm(G.days[0]),'num')+T(x0+pw,h-4,sm&&!V.late?'now':mm(G.days[n-1]),'num','end')});
      P.forEach((_,g)=>R.forEach((q,i)=>pts.push([at(g)+(i+.5)*p,base-40])));
      s+='<g class="cur"></g>';
      return{h,svg:s,top:0,bot:h-20,pts,cur:i=>P.map((_,g)=>`<rect x="${(at(g)+i*p-.5).toFixed(1)}" y="${t-6}" width="${(p+1).toFixed(1)}" height="${(base-t+8).toFixed(1)}" style="fill:none;stroke:var(--ink);stroke-width:1.5"/>`).join('')}}});
}

/* ---------- where all 50 are, by sector or by index, month by month: first of all, before the picture of three (the user, 2 January, 17:19: “It still shows 3 sectors”; S445) ---------- */
let parted='sectors';
/* what the reader sees, from the figures alone. S, I: [name, a count for each day, the count of an even spread]; of: how many on the last day */
function whereSays(S,I,of,on){
  const z=S[0][1].length-1,low=s=>s[0].toLowerCase()+s.slice(1),had=i=>S.filter(r=>r[1][i]).length,top=i=>S.map(r=>r[1][i]).sort((a,b)=>b-a).slice(0,3).reduce((a,b)=>a+b,0),three=S.slice(0,3).filter(r=>r[1][z]),a=had(z),b=had(0);
  const even=(v,w='')=>`an even spread${w} would give about ${Math.round(v)}`,most=I&&I.filter(r=>r[2]!=null).sort((p,q)=>q[1][z]-p[1][z])[0],two=i=>I[0][1][i]+I[1][1][i];
  return[`The ${of} strongest shares are in <b>${a}</b> sector${a===1?'':'s'} ${on}; a year ago they were in ${b===a?'as many':b}. ${cap(and(three.map(r=>low(r[0]))))} ${three.length===1?'has':'have'} <b>${top(z)}</b> of them; a year ago the three largest had ${top(0)}.`,
    ...I?[`The ${I[0][0]} and the ${I[1][0]} together have <b>${two(z)}</b> of the ${of} strongest shares ${on} and had ${two(0)} a year ago; ${even(I[0][2]+I[1][2],' over the 750 companies')}. The ${most[0]} has the most, <b>${most[1][z]}</b>; ${even(most[2])}.`]:[]];
}
function where50(k){
  const A=D.lead?.all;for(const e of ['#where','#where-by','#where-one'])$(e).hidden=!A;if(!A)return;
  const Z=D.lead.days,z=Z.length-1,of=D.lead.of,S=A.sectors,I=A.sizes,bySize=parted==='sizes'&&!!I,R=bySize?I:S,at=bySize?1:0,whole=d=>longDay(d)+'\u00a0'+d.slice(0,4),max=Math.max(...R.flatMap(r=>r[1]));
  $('#where-by').hidden=!I;turns($('#where-one'),whereSays(S,I,of,V.old?'on '+day(V.asOf):'today'),at);
  /* a phone names every second month (with letters half as large again it shows no other); each column keeps its whole date for the ear */
  const peak=Math.max(...[...Array(z).keys()].slice(3).filter(i=>R.some(r=>r[1][i]===max)),-9)/* the column of the largest figure: its month is named, and the two beside it give way */,kind=i=>i===z?'now':!i?'first':i===peak?'':i<3||Math.abs(i-peak)===1||(z-i)%2?'alt':'',head=(d,i)=>`<th scope="col" aria-label="${whole(d)}" class="${kind(i)}"><span>${i===z&&!V.late?'now':`<i>${dt(d).getUTCDate()}</i> ${MON[dt(d).getUTCMonth()].slice(0,3)}${i?'':`<em> \u2019${d.slice(2,4)}</em>`}`}</span></th>`;
  const cell=(v,i)=>`<td class="${kind(i)}"${v?` style="--v:${(v/max).toFixed(2)}"`:' data-o'}>${v}</td>`,even=(t,h='td')=>bySize?`<${h} class="even">${t}</${h}>`:'';
  const t=$('#where-t');t.classList.toggle('sizes',bySize);
  t.innerHTML=`<caption class="vh">How many of the ${of} strongest shares were in each ${bySize?'index':'sector'}, from ${whole(Z[0])} to ${whole(Z[z])}</caption><thead><tr><th scope="col"><span class="vh">${bySize?'Index':'Sector'}</span></th>${Z.map(head).join('')}${even('even<span class="wide"> spread</span>','th')}</tr></thead>
    <tbody>${R.map(r=>`<tr><th scope="row">${r[0]}</th>${r[1].map(cell).join('')}${even(r[2]==null?'':r[2].toFixed(1))}</tr>`).join('')}</tbody><tfoot><tr><th scope="row">All</th>${A.n.map((v,i)=>`<td class="${kind(i)}">${v}</td>`).join('')}${even(of)}</tr></tfoot>`;
  const same=k==='total_market'?'':` Whichever portfolio is chosen, these are the ${of} strongest of the 750.`;
  turns($('#where-how'),[`a figure is how many of the ${of} were in that sector at that day\u2019s close; the stronger the blue, the more. A dot is none.`,...I?[`a figure is how many of the ${of} were in that index at that day\u2019s close, by the companies it had then. \u201CEven\u201D is how many it would have by its number of companies alone.`]:[]].map(q=>howto(q+same)),at);
  /* the line over the table: the day and the name of a cell pointed at or touched */
  /* on the phone a reading has two lines: the second one is there from the start, so that nothing moves */const rest=`<b>The ${of} strongest of the 750, month by month</b><span class="slim">Touch a figure for its day</span>`,line=$('#where-rd');line.innerHTML=rest;
  t._say=c=>{$('.on',t)?.classList.remove('on');if(!c){line.innerHTML=rest;return}c.classList.add('on');const i=c.cellIndex-1,all=!!c.closest('tfoot'),r=c.parentNode.cells[0].textContent,name=all?'in all':`in ${bySize?'the '+r:r[0].toLowerCase()+r.slice(1)}`;
    line.innerHTML=`<b>${i>z?'An even spread over the 750':day(Z[i],{y:1})}</b><span><strong>${c.textContent}</strong> ${name}${all||i>z?'':`, of the ${A.n[i]} strongest`}</span>`};
}

/* ================= the market ================= */
function market(v,k,L){
  const on=v.old?longDay(v.asOf):null;
  good(v);usual(v,on);lift(k,L);ways(v,L);pe(v);money();hang(v,k,L);
}
/* foreign money, by trading day: the running month, then the year before it */
function money(){
  const q=D.foreign;if(!q){put('flow',`${LATER}the file of foreign money could not be read.`);put('flowShort','Not here just now.');return}
  const crore=n=>{const a=Math.abs(n);return a>=1e5?`\u20B9${(a/1e5).toFixed(2)} lakh\u00a0Cr`:`\u20B9${(Math.round(a/100)*100).toLocaleString('en-IN')}\u00a0Cr`},did=n=>n<0?'sold':'bought',mo=s=>MON[+s.slice(5,7)-1],[y,m]=q.month.split('-').map(Number),d=+q.to.slice(8),X=q.last_month,T1=q.month_crore,big=X&&(X.largest_buying?'buying':X.largest_selling?'selling':'');
  put('flow',`${d>1?`From 1 to ${longDay(q.to)}`:`On ${longDay(q.to)}`} foreign investors ${did(T1)} Indian shares worth <b>${crore(T1)}</b>, net, counted by trading day${q.new_share_sales_crore>0?T1>0&&q.new_share_sales_crore<T1?`; ${crore(q.new_share_sales_crore)} of it was new share sales`:`; they bought ${crore(q.new_share_sales_crore)} in new share sales`:''}.${q.months_before?` ${q.months_before>1?`From January to ${MON[m-2]}`:'In January'}${y<+D.as_of.slice(0,4)?' '+y:''} they ${did(q.year_before_crore)} <b>${crore(q.year_before_crore)}</b>, net${big?`${(q.year_before_crore<0)===(big==='buying')?', although':':'} ${mo(X.month)} was their largest ${big} month since ${q.from_year}`:''}.`:''}${D.noguide?' Heavy foreign buying has told us nothing about whether strong shares will beat other shares next month.':''}`);
  put('flowShort',`${crore(T1)} ${did(T1)} in ${mo(q.month)}, net.`);
}
/* how often, in words: 74 in 100 is about 3 times in 4 */
const times=p=>Math.abs(p-75)<2.5?'about 3 times in 4':Math.abs(p-50)<2.5?'about half the time':`about ${Math.round(p/10)} times in 10`;
/* ---------- the question asked most opens this part ---------- */
function good(v){
  /* how a year went after a fall of this size: the words follow the size of the fall on show */
  const f=v.four_==null?0:-v.four_,p=f>=7?7:f>=5?5:3,A=D.after[p],y0=D.invest?.from_year??2000;
  put('after',A?`Since ${y0}, a year after a fall of ${p}% or more in four trading days the Nifty 500 was higher ${times(A.higher_pct)}. ${times(A.higher_pct)===times(A.any_day_pct)?'So it was after any other day.':`After any day it was, ${times(A.any_day_pct)}.`}${p>3?' Such falls came in clusters, so this is no guide.':''}`:'');
  const I=D.invest;$('#c-invest').hidden=!I;if(!I){put('investOne',`${LATER}the long history of the Nifty 500 could not be read.`);put('investOut','');return}
  const Rs=I.lakh,Y=I.pct_a_year,IN=I.years,N3=[['Dearest day',Y.worst_day,Rs.worst_day],['A little monthly',Y.monthly,Rs.monthly],['Cheapest day',Y.best_day,Rs.best_day]],lk=q=>`\u20B9${Math.round(q)} lakh`;
  put('investOne',`\u20B91 lakh a year in the Nifty 500 since ${y0}, <b>\u20B9${IN} lakh in all</b>, became \u20B9${Math.round(Rs.worst_day)} to ${lk(Rs.best_day)}, by the day picked each year: its dearest or its cheapest.`);
  put('investOut',`${D.index_500_to<v.asOf?`The sums are counted to ${day(D.index_500_to)}, because the last close is missing. `:''}This is the Nifty 500, not the portfolio: the ${MKT} began in October 2021. One long rise lies behind all of it; dividends, costs and tax are left out. Nobody can hit either end ${IN} times. It shows what the day was worth, not what comes next. Saving for a single year often ended in a loss: <a href="market#kept">Market</a> counts how often.`);
  frame($('#c-invest'),{label:`\u20B91 lakh a year for ${IN} years, \u20B9${IN} lakh put in. `+N3.map(r=>`${r[0]}: ${r[1]}% a year, became ${lk(r[2])}`).join('; '),
    draw(w,g){const sm=w<560,W=w-2*g,x=q=>g+q/Math.max(285,Rs.best_day*1.023)*(W-(sm?26:36)),y=74,h=sm?142:150;let s=H(sm?0:g,sm?w:w-g,y,'base');
      s+=`<rect x="${x(0)}" y="${y-7}" width="${(x(IN)-x(0)).toFixed(1)}" height="14" style="fill:var(--ink2)"/>`+T(x(0),y-34,'put in','')+T(x(0),y-15,lk(IN),'v num');
      s+=`<rect x="${x(N3[0][2]).toFixed(1)}" y="${y-7}" width="${(x(N3[2][2])-x(N3[0][2])).toFixed(1)}" height="14" style="fill:var(--mkt);opacity:var(--tint2)"/>`;
      N3.forEach((r,i)=>{const X=x(r[2]),up=i!==1,yr=`${r[1].toFixed(1)}% a year`,a=i===2?'end':i===0&&sm?'end':'middle',Q=i===2?X+(sm?26:30):i===0&&sm?X+22:X;s+=`<rect x="${(X-2).toFixed(1)}" y="${y-14}" width="4" height="28" rx="1.5" style="fill:var(--mkt)"/>`;
        s+=up?T(Q,y-(yr?53:36),r[0],'n',a)+(yr?T(Q,y-36,yr,'num',a):'')+T(Q,y-19,lk(r[2]),'v num',a):T(X,y+31,lk(r[2]),'v num','middle')+T(X,y+(yr?48:48),r[0],'n','middle')+(yr?T(X,y+65,yr,'num','middle'):'')});
      return{h,svg:s}}});
}
/* ---------- today beside a usual day. The worse side is always on the left, and says so ---------- */
/* one day in how many */
const oneDay=(n,of)=>{const x=of/Math.max(n,.5);return x<1.5?'most days':`about one day in ${num(x<12?Math.round(x):x<95?Math.round(x/5)*5:Math.round(x/50)*50)}`};
function usual(v,on){
  const M=D.dots.v,A=D.above200||{},whole=v=>v==null?v:Math.round(v)/* a count that ends in a five is sent a hair above it: 45.01 */,W={...D.lows,now:whole(D.lows?.now),usual:whole(D.lows?.usual)},of=M.of,to=D.breadth_to,late=to&&to<v.asOf?to:''/* the file of averages and lows ends before the prices: its two readings carry their own day */,lo=late?longDay(late):on;
  /* share: how many days in 100 were as weak as this one or weaker; a third of the days on either side is not usual any more */
  const Q=[[`<span>Middle share of the ${of} below its <span style="white-space:nowrap">one-year</span> high</span>`,'mid_below',M.middle,M.usual_middle,M.lo,M.hi,1,'%',M.as_far_on_pct_of_days,M.since],
    ['Shares above their 200-day average','above200',A.now,A.usual,A.lo,A.hi,0,'%',A.as_low_on_pct_of_days,A.since,0,late],
    [`New one-year lows, of ${of} shares`,'lows',W.now,W.usual,W.lo,W.hi,1,'',W.days?100*W.as_many_or_more/W.days:null,W.since,0,late]].filter(q=>q[2]!=null&&q[3]!=null&&q[5]>q[4]);
  const weak=Q.filter(q=>q[8]<=33),strong=Q.filter(q=>q[8]>=67),rest=Q.filter(q=>q[8]>33&&q[8]<67),day1=on||'today';
  const Z=D.fear,low=Z&&Z.as_low_on_pct_of_days<=33,high=Z&&Z.as_low_on_pct_of_days>=67,zl=Z?.to&&Z.to<v.asOf?Z.to:''/* the fear index's last close can be a day behind the prices: it then carries its own day */,zd=zl?longDay(zl):on;
  put('usualHead',(Q.length-(late?Q.filter(q=>q[11]).length:0)<2?'Only a part of this is known today.':weak.length>=2?'Many shares are weak.':strong.length>=2?'Many shares are strong.':'Shares are about as strong as usual.')+(low?' The fear index is calm.':high?' The fear index is high.':''));
  put('usualOne',W.now==null?`${LATER}how many shares are at a one-year low.`:`${lo?`On ${lo}`:'Today'} <b>${f1('lows',W.now)} of the ${of}</b> shares ${lo?'were':'are'} at or within 0.1% of their one-year low, against ${W.usual} on a usual day: ${W.now>W.usual?`that many or more ${lo?'came':'come'} on ${oneDay(W.as_many_or_more,W.days)}.`:'no more than usual.'}`);
  put('fear',Z?`The fear index is what traders pay to insure against swings. At ${Z.now.toFixed(1)}${zl?` on ${zd}`:''} it expects the Nifty 50 to end the next month within about <b>${Math.round(Z.range_pct)}%</b> of ${zd||'today'}, up or down.${Z.held_of_10==null?'':` When it was about this ${low?'low':high?'high':'level'}, that held about ${Z.held_of_10} times in 10.`}`:`${LATER}the fear index, what traders pay to insure against swings, and how far it expects the Nifty 50 to move in a month.`);
  put('usualNo',`This describes ${day1}${late||zl?` (${[late?`the averages and the lows: ${lo}`:'',zl?`the fear index: ${zd}`:''].filter(Boolean).join('; ')})`:''} and says nothing about what follows.${Z?' The fear index gave no warning before past falls.':''}`);
  const fm=(q,x)=>q[10]?x.toFixed(q[10]):Math.round(x)+q[7];
  const line=(q,first)=>{const[t,key,a,u,lw,hi,bad,,,from]=q,at=z=>{const s=(z-lw)/(hi-lw);return Math.max(5,Math.min(95,8+84*(bad?1-s:s))).toFixed(1)},[L,R]=bad?[hi,lw]:[lw,hi],X=at(a),U=at(u);
    return `<li><p class="un">${t}<small>since ${MON[+from.slice(5,7)-1].slice(0,3)} ${from.slice(0,4)}</small></p><div class="ut num"><b style="--x:${X}%"><span>${f1(key,fm(q,a))} ${q[11]?'on '+day(q[11]):on?'on '+day(v.asOf):'today'}</span></b><i class="dia" style="left:${X}%"></i><i class="tk" style="left:${U}%"></i><em style="--x:${U}%"><span>${first||U>19&&U<81.5/* clear of the ends' figures on a phone */?'usual ':''}${fm(q,u)}</span></em><small class="lo">${fm(q,L)}</small><small class="hi">${fm(q,R)}</small></div></li>`};
  const box=(t,l,r,rows,say)=>`<div class="ug"><h3>${t}</h3><p class="sides" aria-hidden="true"><span>${ico('left')}${l}</span><span>${r}${ico('right')}</span></p><ul class="us" aria-label="${say}">${rows}</ul></div>`,group=(t,a)=>a.length?box(t,'weaker','stronger',a.map((q,i)=>line(q,!i)).join(''),`${t}: ${day1} beside a usual day`):'';
  $('#c-usual').innerHTML=group('Weaker than usual',weak)+group('Stronger than usual',strong)+group('About as usual',rest)
    +(Z?box(low?'Calmer than usual':high?'More fear than usual':'About as calm as usual','more fear','calmer',line(['The fear index','fear',Z.now,Z.usual,Z.lo,Z.hi,1,'',0,Z.since,1,zl],1),`The fear index: ${zd||'today'} beside a usual day`)
      :box('Fear','more fear','calmer','<li><p class="un">The fear index<small>since Jul 2010</small></p><div class="ut num yet"><span>Not here yet</span></div></li>','The fear index: not here yet'))
    +howto(`8 days in 10 lie in the grey bar. Blue mark: ${day1}${late||zl?', or the day it names':''}. Upright line: a usual day. The first line can get better though no share has risen: a high older than a year no longer counts.${D.ways12.middle_share_pct==null?'':` So look at the prices too: the middle one of the ${D.ways12.of||of} shares of a year ago costs ${un(D.ways12.middle_share_pct)} ${D.ways12.middle_share_pct<0?'less':'more'} than then.`}`);
}
/* ---------- sizes: twin bars, the portfolio beside the market, for the money and for the move ---------- */
/* the sizes by NSE's own names, as on every page (the keys are those of src/newlook/lib/book_figures.py) */
const SIZE={'Nifty 50':'the Nifty 50','next 50':'the Next 50','150 middle-sized':'the Midcap 150','250 small':'the Smallcap 250','250 micro':'the Microcap 250'};
function lift(k,L){
  const Z=L.sizes,R=Z.rows,sc=k==='smaller_companies',at=n=>R.find(r=>r.n===n)||{},big=at('Nifty 50'),small=at('250 small'),mic=at('250 micro'),n1=k==='nifty_1000',n5=k==='nifty_500'/* none of its shares can be in the Microcap 250 */,few=R.filter(r=>(n5?/ small$/:/small|micro|still/).test(r.n)),sum=few.reduce((a,r)=>a+(r.now||0),0),of=few.reduce((a,r)=>a+(r.m||0),0),mv=q=>q==null?`moved ${NA}`:Math.abs(q)<.05?'did not move':`${q<0?'fell':'rose'} <b>${un(q)}</b>`;
  /* the list's record begins with a close (0% on that day), the young lists' with their first trades */const fromClose=L.month&&(k==='total_market'||k==='nifty_500');
  const five=R.filter(r=>r.i!=null&&SIZE[r.n]),top=five.length===Object.keys(SIZE).length/* the best of all of them, or none is named */?five.reduce((a,b)=>b.i>a.i?b:a):null,mkt=L.ways.index_pct;
  put('liftHead',!top?'Which companies did the lifting?':top===big?(mkt>0?'Large companies did the lifting.':'Large companies held up best.'):`${cap(SIZE[top.n])} did best.`);
  put('liftFrom',fromClose?`Since the close of ${longDay(Z.since)} ${Z.since.slice(0,4)}`:`Since the portfolio\u2019s first trades, ${longDay(Z.since)}`);
  put('liftOne',big.i==null&&mic.i==null?`How far each size moved is not known: the closes of their indices of ${day(D.as_of)} are missing.`:`The Nifty 50 ${mv(big.i)}${big.p==null?'':` and is ${big.p}% of the market\u2019s money, as the index weighs it`}; the Microcap 250 ${mv(mic.i)}.`);
  /* what each size added, so that the parts make the whole. They are counted without costs and without the cash, and the result has both */
  const parts=R.filter(r=>r.pts!=null),whole=parts.reduce((a,r)=>a+r.pts,0),pv=v=>Math.abs(v)<.05?'0.0':(v<0?'\u2212':'+')+pt(v),nameIn=r=>SIZE[r.n]||'companies smaller still';
  put('liftOwn',sc?`None of the shares of this portfolio is among these 750 companies, so no size index covers them and only the market\u2019s side is drawn.`:
    `<b>${un(sum,0)}</b> of the portfolio\u2019s money is in ${n5?'the Smallcap 250':n1?'the Smallcap 250, the Microcap 250 and companies smaller still':'the Smallcap 250 and the Microcap 250'}${few.some(r=>r.m)?`, which ${n5?'is':'are'} ${un(of,0)} of the market`:''}.${parts.length?` <b>What each size added, in points:</b> ${and(parts.map(r=>`${nameIn(r)} ${pv(r.pts)}`))}. ${Z.all?`Together ${pv(Z.all.shares)}; costs took ${pt(Z.all.costs)}${Math.abs(Z.all.rest)<.05?'':`, prices corrected later ${Z.all.rest<0?'took':'added'} ${pt(Z.all.rest)}`}; the portfolio made ${sg(V.now_)}, all rounded`:`Together that is ${pv(whole)} before costs; after them the portfolio made ${sg(V.now_)}`}.`:''}`);
  put('liftSum',sc?'Why the portfolio is not drawn here':'What each size added to the portfolio');
  const YS=Object.entries(D.size_year).filter(q=>q[1]!=null).sort((a,b)=>b[1]-a[1]),Y=YS.length===Object.keys(SIZE).length?YS[0]:null;
  put('liftYear',`${Y?`Over a whole year ${top===big&&/small|micro/.test(Y[0])?'it was the other way round: ':''}${SIZE[Y[0]]} did best, ${sg(Y[1])}. `:''}The moves are exact, on closing prices${sc?'':' and before costs'}${fromClose?' (only the portfolio\u2019s first day, 1\u00a0October, is estimated)':''}${sc?'':`; ${age(L.start,V.asOf)} is too short to call it skill`}.`);
  const name=r=>SIZE[r.n]?SIZE[r.n].slice(4):cap(r.n),one=r=>{if(r.mostly)return{n:L.h.find(h=>h.n===r.mostly[0])?.z||r.mostly[0],v:r.mostly[1]};if(!r.one)return null;const[n,held]=r.one.split(', held ');return{n:L.h.find(h=>h.n===n)?.z||n,held:held&&held.replace(/^(since \d+ [A-Z][a-z]{2})[a-z]*/,'$1')}};
  frame($('#c-lift'),{label:`Company sizes: share of the money, and the move since ${day(Z.since)}. `+R.map(r=>`${name(r)}: the market ${r.m==null?NA:un(r.m)}, moved ${r.i==null?NA:sg(r.i)}${sc?'':`; the portfolio ${un(r.now)}, its own shares ${r.own==null?NA:sg(r.own)}`}`).join('. ')+'.',
    cap:sc?'blue: the 750 larger companies, by NSE\u2019s size indices.':'orange: the portfolio. Blue: the market, by NSE\u2019s size indices. Where the portfolio holds one share, or held only one until its last purchase, that share is named: one share is not a size group.',
    table:{head:['Company size','Market\u2019s money','Its index','Portfolio\u2019s money','Its own shares','Shares held','Points added'],rows:R.map(r=>[name(r),un(r.m),sg(r.i),r.now==null?NA:un(r.now),r.own==null?NA:sg(r.own),r.c==null?NA:String(r.c),r.pts==null?NA:pv(r.pts)])},
    draw(w,g){const sm=w<560,W=w-2*g,nw=sm?0:Math.min(190,W*.24),gap=sm?14:44,aw=(W-nw-gap)*(sm?.44:.48),a0=g+nw,b0=a0+aw+gap,b1=w-g,bh=sm?13:16,bg=3,twin=sc?1:2,rh=(sm?24:0)+twin*bh+(twin-1)*bg+(sm?15:22),t=sm?28:32,M=Math.max(...R.map(r=>Math.max(r.m||0,r.now||0))),xm=q=>q/M*(aw-(sm?40:50));
      const lo=Math.min(0,...R.map(r=>Math.min(r.i??0,r.one||r.mostly?0:r.own??0))),hi=Math.max(...R.map(r=>Math.max(r.i??0,r.one||r.mostly?0:r.own??0))),pl=lo<0?(sm?46:52):0,u=(b1-b0-pl-(sm?50:66))/((hi-lo)||1)/* no index has its close */,z=b0+pl-lo*u,fs=`style="font-size:var(${sm?'--pic-word':'--pic-name'})"`;let s='';
      s+=T(a0,14,'of the money')+T(b0,14,'move since '+day(Z.since));
      R.forEach((r,i)=>{const y0=t+i*rh,y=y0+(sm?22:0);
        s+=H(sm?0:g,sm?w:w-g,y0-(sm?6:9))+T(g,sm?y0+13:y+(twin*bh+(twin-1)*bg)/2+(r.c==null?5:-3),name(r),'n','start','style="font-size:var(--pic-fig);font-weight:var(--w-name)"');
        if(r.c!=null)s+=sm?T(w-g,y0+13,r.c?`${r.c} of the ${L.h.length}`:`none of the ${L.h.length}`,'num','end'):T(g,y+(twin*bh+(twin-1)*bg)/2+15,r.c?`${r.c} of the ${L.h.length}`:`none of the ${L.h.length}`,'num');
        const pair=(j,m,mvv,c,ct,single)=>{const Y=y+j*(bh+bg),B=Y+bh-2,tx=`style="font-size:var(${sm?'--pic-word':'--pic-name'});font-weight:var(--w-strong);fill:${ct}"`;
          if(m)s+=`<rect x="${a0.toFixed(1)}" y="${Y.toFixed(1)}" width="${Math.max(1.5,xm(m)).toFixed(1)}" height="${bh}" style="fill:${c}"/>`;
          s+=T(a0+(m?xm(m)+6:0),B,m==null?'no index':m?un(m):'0%','num','start',tx);
          if(single)s+=T(b0,B,`${single.n} ${sg(single.v??mvv)}${single.held?(sm?', ':' ')+single.held:''}`,'num','start',tx);
          else if(mvv!=null){const X=mvv*u;s+=`<rect x="${(X<0?z+X:z).toFixed(1)}" y="${Y.toFixed(1)}" width="${Math.max(1.5,Math.abs(X)).toFixed(1)}" height="${bh}" style="fill:${c}"/>`+T(X<0?z+X-6:z+X+6,B,sg(mvv),'num',X<0?'end':'start',tx)}
          if(!single)s+=VL(z,Y-1.5,Y+bh+1.5,'stroke:var(--ink);stroke-width:1.25')};
        let j=0;if(!sc)pair(j++,r.now,r.own,'var(--yours)','var(--yours-t)',r.own==null?null:one(r));
        pair(j,r.m,r.i,'var(--mkt)','var(--mkt-t)',null)});
      return{h:t+R.length*rh-(sm?6:10),svg:s}}});
}
function ways(v,L){
  const gap=v.noMkt,a=L.ways,b=D.ways12,A=x=>gap?NA:x,pc=x=>x==null?NA:Math.round(x)+'%',W=[[MKT,A(f1('mkt_since',sg(a.index_pct))),A(sg(b.index_pct))],['The average share',sg(a.average_share_pct),sg(b.average_share_pct)],['The middle share',sg(a.middle_share_pct),sg(b.middle_share_pct)],['Shares that beat the index',A(pc(a.beat_the_index_pct)),A(pc(b.beat_the_index_pct))]];
  put('waysHead',gap||a.middle_share_pct==null?'What the usual share did':a.index_pct-a.middle_share_pct>1?'The index is not the usual share':a.middle_share_pct-a.index_pct>1?'The usual share did better than the index':'The usual share did about as well as the index');
  put('waysOne',gap||a.beat_the_index==null?'':`Since ${longDay(a.since)} <b>${a.beat_the_index} of its ${a.of} shares</b> did better than the index.`);
  $('#c-ways').innerHTML=`<div class="push"><table class="ways tbl num"><thead><tr><td></td><th scope="col">Since ${dayY(a.since)}</th><th scope="col">1Y</th></tr></thead><tbody>${W.map(r=>`<tr><th scope="row">${r[0]}</th><td>${r[1]}</td><td>${r[2]}</td></tr>`).join('')}</tbody></table></div>
    ${capt(`half of the shares did better than the middle one, half worse.${gap?` ${NA}: the index\u2019s close is missing.`:''}`)}`;
}
/* ---------- price against profit: said once, here ---------- */
function pe(v){
  $('#c-pe').hidden=!D.pev;if(!D.pev){put('peShort','Not here yet.');put('peSay',`${LATER}what the ${MKT} costs for a year\u2019s profit.`);return}/* the older part of the index file is missing: nothing is usual */
  const mid_=D.lists.total_market?.dear?.range_middle,E=D.pev,gap=v.noMkt||!E.known,P=D.pe,pn=P.length,p1=x=>x.toFixed(1),now=E.now,use=E.usual,lo8=p1(E.lo),hi8=p1(E.hi),yr=(dt(D.as_of)-dt(E.since))/31556952e3,Y=Math.floor(yr),long=yr-Y<.35?`just over ${num(Y)} years`:yr-Y>.75?`almost ${num(Y+1)} years`:`about ${num(Y)} and a half years`;
  put('peShort',gap?`As filed: today ${NA}, usual ${p1(use)}.`:`As filed: ${p1(now)} times, usual ${p1(use)}.`);
  put('peSay',gap?'Today\u2019s figure needs the index\u2019s close, which is missing.':`The ${MKT} costs <b>${f1('pe',p1(now))} times</b> its yearly profit, as filed; the usual figure is ${p1(use)}. It was ${(q=>q<1?'almost never lower':q>99?'almost always lower':'lower')(Math.round(E.lower_on_pct_of_days))} than ${v.late?'this':'now'}${(q=>q<1||q>99?'':` on ${q}% of days`)(Math.round(E.lower_on_pct_of_days))} since October 2021. ${mid_==null?'':`That is the index, led by its largest companies; the middle share of the ${LISTS.total_market.from} costs ${mid_} times, other income left out. `}The index began then, so nothing earlier can be compared: this covers ${long}. ${p1(now)===p1(use)?'Usual is not the same as cheap or dear.':now<use?'Below usual is not the same as cheap.':'Above usual is not the same as dear.'}`);
  frame($('#c-pe'),{n:pn,read:'Read the chart week by week',label:`Price of the ${MKT} in times of its yearly profit, weekly since October 2021. Now ${gap?'missing':p1(now)}, usually ${p1(use)}; 8 days in 10 between ${lo8} and ${hi8}. Lowest ${p1(E.lowest)}, highest ${p1(E.highest)}.`,
    tip:i=>({h:day(P[i][0],{y:1}),r:[['var(--mkt)',P[i][1].toFixed(1),'times a year\u2019s profit','thin']]}),cap:`8 days in 10 lie in the grey band, ${lo8} to ${hi8}.`,
    table:{head:['Week to','Times a year\u2019s profit'],rows:P.map(r=>[day(r[0],{y:1}),r[1].toFixed(1)]).reverse()},
    draw(w,g){const sm=w<480,h=sm?230:220,l=sm?g+24:28,r=sm?g+48:56,t=10,b=24,lo=Math.min(18,E.lowest-1),hi=Math.max(31,E.highest+1),x=i=>l+(w-l-r)*i/(pn-1),y=q=>t+(h-t-b)*(hi-q)/(hi-lo);let s=`<rect x="${l}" y="${y(E.hi).toFixed(1)}" width="${w-l-(sm?0:r)}" height="${(y(E.lo)-y(E.hi)).toFixed(1)}" style="fill:var(--ink);opacity:.1"/>`;
      for(let q=Math.ceil(lo/5)*5;q<hi;q+=5)s+=sm?H(0,w,y(q))+T(g,y(q)-4,q,'num','start',`style="${HALO(3)}"`):H(l,w-r,y(q))+T(l-8,y(q)+5,q,'num','end');
      s+=`<line x1="${l}" x2="${w-r}" y1="${y(use).toFixed(1)}" y2="${y(use).toFixed(1)}" style="stroke:var(--ink);stroke-width:1.5"/>`;
      const A=P.map((q,i)=>[x(i),y(q[1])]);s+=`<path d="${pathOf(A)}" style="fill:none;stroke:var(--mkt);stroke-width:2.5;stroke-linejoin:round"/>`+(gap?'':tip(...A.at(-1),'var(--mkt)'));
      const yn=Math.max(y(now)+8,y(use)+20);s+=T(w-r+9,y(use)+3,'usual','n')+(gap?'':T(w-r+9,yn,v.late?day(v.asOf):'now','v'));
      /* a year that has just begun has no room for its name yet */P.forEach((q,i)=>{if(i&&q[0].slice(0,4)!==P[i-1][0].slice(0,4)&&x(i)<w-(sm?14:20))s+=T(x(i),h-4,sm?'\u2019'+q[0].slice(2,4):q[0].slice(0,4),'num','middle')});
      s+='<g class="cur"></g>';return{h,svg:s,x,top:t,bot:h-b,cur:i=>VL(x(i),t,h-b)+tip(x(i),y(P[i][1]),'var(--mkt)')}}});
}

/* ---------- one depth scale: the shares hang from their own highs; below them the rule's own fall hangs on the same scale ---------- */
const rowOf=(q,per)=>q===0?-1:Math.ceil(q*per/5-1e-9)-1;/* row 0 is just under the high; a share standing exactly on a line hangs above it */
const heap=(A,per)=>A.reduce((m,q)=>{const r=rowOf(q,per);m[r]=(m[r]||0)+1;return m},{});
/* k: pixels for one point of fall. On the phone the rows are one point each and the dots stand wider apart than they are deep, so that the shares and the fall each fill about a screen */
function depthScale(w,L){
  const wide=w>=1000,sm=w<560,g=sm?16:0,per=wide||!sm?3:5,step=5/per,cols=Math.max(3,...Object.values(heap(L.h.map(deepOf),per))),heapM=heap(DEPTH,per),mk=Math.max(...Object.values(heapM));
  const nameW=wide?128:sm?56:36,right=wide?64:sm?30:44,fit=(w-2*g-nameW-right)/(cols+mk),k=sm?10.4:wide?Math.min(24,(w-2*g-nameW-right)/42)/2.5:Math.min(24,fit)/step,p=wide?Math.min(k*step,fit):Math.min(24,fit);
  return{p,per,step,k,cols,g,sm,x0:g+cols*p+nameW,wide,heap:heapM};
}
/* the picture ends at 62.5%: what hangs lower stands in its last row, counted under '60% or more' */
const DEPTH=D.depth.map(q=>Math.min(q,62.4)),deepOf=h=>Math.min(-(h.hi??0),62.4);
const BANDS=[['at its high',0,0],['under 5%',0,5],['5 to 10%',5,10],['10 to 20%',10,20],['20 to 30%',20,30],['30 to 40%',30,40],['40 to 50%',40,50],['50 to 60%',50,60],['60% or more',60,65]];
function hang(v,k,L){
  const Q=D.dots.v,gap=v.noMkt,I=D.index,near=I&&-I.below_record_pct<=5,cnt=[...D.dots.rows].reverse().map(r=>r[1]),low=L.h.filter(h=>h.hi<-20||h.hi===-20&&h.st==='sell').length/* 19.98% is sent as 20 and has not crossed the line */,N=L.h.length,B=D.asked.beaten_down,half=Q.down_20_pct>50,u=Q.usual_down_20_pct;
  put('dotHead',gap?`${half?'More than half':'About '+un(Q.down_20_pct,0)+' of'} the shares are 20% or more below their highs.`:Q.middle<=10?'The index is near its record, and so are most shares.':near?'The index is near its record. Most shares are not.':-I.below_record_pct<Q.middle?`The index is ${un(I.below_record_pct,0)} below its record. The usual share is further down.`:`The index is ${un(I.below_record_pct,0)} below its record.`);
  put('dotOne',`${gap?'':`The index closed ${Math.abs(I.below_record_pct)<.05?'at its record':`${un(I.below_record_pct)} below its record of ${mY(I.record_date)}`}. `}Of ${Q.measured} ${MKT} shares, <b>${Q.down_20_or_more}</b> are 20% or more below their one-year high${u==null?'':`; on a usual day ${u>=45&&u<=50?'nearly half':'about '+Math.round(u)+'%'} are`}.`);
  put('dotList',`${gap?`The ${MKT}\u2019s close of ${day(v.asOf)} is missing. `:`The ${MKT} closed at ${Math.round(I.close).toLocaleString('en-IN')}, ${Math.abs(I.below_record_pct)<.05?'at its record':`${un(I.below_record_pct)} below its record of ${mY(I.record_date)}`}. `}${low?`Of the portfolio\u2019s ${N}, <b>${num(low)} ${low>1?'are':'is'}</b> 20% or more down. The rule buys only within 20% of the high${low<=N/4?', so most hang near the top. That is mostly by design and no sign of skill':', so these fell after they were bought'}.`:`<b>None of the portfolio\u2019s ${N}</b> is 20% or more down. That is mostly by design and no sign of skill: the rule buys only within 20% of the high.`}`);
  $('#bargain').hidden=!B;if(B)put('bargain',`<span class="wide">Not by itself. </span>Since 2010, <b>${Math.round(B.far_fell)} of every 100</b> Nifty 500 shares that were 40% or more below their high lost another 30% within a year. Of shares near their high, about ${Math.round(B.near_fell)} did. ${Math.abs(B.far_rose-B.near_rose)<4?`The chance of a 30% gain was about the same for both: ${Math.abs((B.far_rose+B.near_rose)/2-33)<4?'about one in three':`about ${Math.round((B.far_rose+B.near_rose)/2)} in 100`}.`:`A 30% gain came to ${Math.round(B.far_rose)} in 100 of the first and ${Math.round(B.near_rose)} in 100 of the second.`} In 2007 and 2008, before and in the great crash, it was the other way round: shares near their highs fell more often (our count of December 2026).`);
  const often=k=>k===1?'most days':`about 1 day in ${k}`,wide=[Q.gap_one_day_in?`since October 2021 on ${often(Q.gap_one_day_in)}`:'',D.gap500?`in the Nifty 500 since 2010 on ${often(D.gap500)}`:''].filter(Boolean);
  put('again',`A recovered index is not recovered shares. ${AG?`When the Nifty 500 is back at an old high, usually only <b>${Math.round(AG.usual)} shares in 100</b> are (${AG.most.map(Math.round).join(' to ')}, 8 times in 10, since 1999).${AG14?` In May 2014, back at the peak of 2008, it was ${Math.round(AG14[3])}.`:''}`:`${LATER}how many shares are back at an old high when the index is.`} ${gap||!wide.length?'':`A gap as wide as today\u2019s between the market and its middle share came ${wide.join('; ')}. `}How many shares are far below their highs does not tell you where the index goes next.`);
  const own=[...L.h].sort((a,b)=>b.hi-a.hi);
  frame($('#c-dots'),{n:N,near:true,read:'Read the portfolio\u2019s shares one by one',rest:{h:'How far each share is below its own one-year high',r:[]},
    label:`Each dot is one share, hung by how far it is below its own one-year high. ${MKT}: ${BANDS.map((b,i)=>`${b[0]} ${cnt[i]}`).join('; ')}. The portfolio: ${own.map(h=>`${h.z} ${un(h.hi,0)}`).join('; ')}.`,
    tip:i=>({h:own[i].n,r:[['var(--yours)',own[i].hi>=-.1?'at its high':un(own[i].hi),own[i].hi>=-.1?'':'below its one-year high','sq']]}),
    how:'one dot is one share. The further down it hangs, the further it is below its own one-year high. Each number counts the shares between two lines. Dark blue: 20% or more below.',
    table:{head:['Below its one-year high','Shares of the '+MKT,'The portfolio\u2019s shares'],rows:BANDS.map((b,i)=>[b[0],String(cnt[i]),own.filter(h=>i===0?h.hi>=-.1:h.hi<-.1&&-h.hi>=b[1]&&-h.hi<(i===8?1e3:b[2])).map(h=>h.z).join(', ')||NA])},
    draw(w){
      const S=depthScale(w,L),{p,k:kk,step:st,per,x0,wide,sm,g,cols,heap:M}=S,r=Math.min(p,kk*st)/2-Math.max(.6,p*.06),rh=kk*st,y0=wide?p+34:sm?rh+44:p+26,y=q=>y0+q*kk,h=y(62.5)+12;let s='';Object.assign($('#c-dots').dataset,{per,k:kk});
      /* the ruler: the same steps run on into the fall below */
      const at=gap?null:-D.index.below_record_pct;/* on the phone the index stands on the ruler: a step it covers gives up its figure */
      for(let q=10;q<=60;q+=10)if(q!==20)s+=`<line x1="${wide?0:sm?0:x0-6}" x2="${w}" y1="${y(q).toFixed(1)}" y2="${y(q).toFixed(1)}" class="grid"/>`+(wide?T(-14,y(q)+5,`\u2212${q}%`,'num','end'):sm&&at!=null&&Math.abs(y(at)+5-(y(q)-3))<15?'':T(x0-7,y(q)+(sm?-3:4),`\u2212${q}%`,'num','end'));
      s+=H(0,w,y0,'base');
      const c=(x,yy,f)=>`<circle cx="${x.toFixed(1)}" cy="${yy.toFixed(1)}" r="${r.toFixed(1)}" style="${f}"/>`,cyOf=j=>j<0?y0-rh/2-2:y((j+.5)*st),end=j=>x0+(M[j]||0)*p;
      /* every share in its own row: the ragged edge is the data */
      Object.keys(M).map(Number).sort((a,b)=>a-b).forEach(j=>{for(let q=0;q<M[j];q++)s+=c(x0+(q+.5)*p,cyOf(j),j*st>=20-1e-9?'fill:var(--mkt)':'fill:var(--mktl)')});
      s+=T(end(-1)+7,wide?cyOf(-1)+5:y0-4,cnt[0],'v num')+T(end(-1)+(wide?34:28),wide?cyOf(-1)+5:y0-4,wide||w-end(-1)>116?'at their high':w-end(-1)>80?'at high':'');
      [[0,cnt[1]+cnt[2]],...cnt.slice(3).map((n,i)=>[(i+1)*10,n])].forEach(([q,n])=>s+=T(w-g,y(q===60?61.25:q+5)+5,n,'v num','end'));
      /* the list's 20, each at its own depth */
      const fill={},pts=[];own.forEach(q=>{const rw=rowOf(deepOf(q),per),i=fill[rw]=(fill[rw]??-1)+1,cx=g+(i+.5)*p,cy=cyOf(rw);pts.push([cx,cy]);s+=ring(q.s,cx,cy,r+(sm?1.6:2.6))+c(cx,cy,'fill:var(--yours)')});
      own.forEach((q,i)=>{const same=own.filter((o,j)=>Math.abs(pts[j][1]-pts[i][1])<1);if(wide&&-q.hi>=10&&same.at(-1)===q&&same.length<3)s+=T(pts[i][0]+r+7,pts[i][1]+5,same.map(o=>o.z).join(', '),'n','start')});
      const hy=y0-rh-(wide?14:sm?16:9);s+=T(g,hy,wide?`The portfolio\u2019s ${N}`:'Portfolio','v','start','style="fill:var(--yours-t)"')+T(x0,hy,wide?`${Q.measured} shares of the ${MKT}`:`${Q.measured} of the ${Q.of}`,'v','start','style="fill:var(--mkt-t)"');
      /* the selling line runs across both */
      for(const [a,b] of wide?[[-10,w]]:[[0,x0-(sm?50:43)],[x0-3,w]])s+=`<line x1="${a}" x2="${b}" y1="${y(20).toFixed(1)}" y2="${y(20).toFixed(1)}" style="stroke:var(--ink);stroke-width:2;stroke-dasharray:${wide?'7 5':'5 3.5'}"/>`;
      if(wide)s+=T(-14,y(20)+5,'\u221220%','v num','end','style="font-size:var(--pic-word)"')+T(w,y(20)-8,'Below this line, at the check, the rule sells a share.','n','end');
      else{
        /* the words of the selling line keep off the shares: above it or below it, the short ones where neither side has room for the long */
        const free=(len,a)=>Object.keys(M).every(j=>{const d=cyOf(+j)-(y(20)+(a?-11:10));return Math.abs(d)>r+6||end(j)<w-g-len-4}),tries=[...(w<360?[]:[['Below it: sold, if held',140]]),['Sold, if held',80]].flatMap(q=>[[...q,1],[...q,0]]),[words,,up]=tries.find(q=>free(q[1],q[2]))||tries[0];
        s+=T(x0-7,y(20)+5,'\u221220%','v num','end','style="font-size:var(--pic-word)"')+T(w-g,y(20)+(up?-6:15),words,'n','end',`style="${HALO()}"`)}
      /* the index itself: a diamond, never a dot. On the phone it stands on the ruler between the two groups */
      if(!gap){const q=-D.index.below_record_pct,ix=sm?x0-10:Math.max(end(rowOf(q,per)),end(rowOf(q,per)-1),end(rowOf(q,per)+1))+(wide?24:9),iy=y(q),z=wide?7:5.5;
        s+=`<rect x="${(ix-z).toFixed(1)}" y="${(iy-z).toFixed(1)}" width="${2*z}" height="${2*z}" transform="rotate(45 ${ix.toFixed(1)} ${iy.toFixed(1)})" style="fill:var(--ink)"/>`+(wide?T(ix+17,iy+5,'the index','n'):sm?T(ix-11,iy+5,'index','n','end',`style="${HALO(3)}"`):'')}
      s+='<g class="cur"></g>';
      return{h,svg:s,pts,top:0,bot:h,S,y,end,cur:i=>`<circle cx="${pts[i][0].toFixed(1)}" cy="${pts[i][1].toFixed(1)}" r="${(r+3).toFixed(1)}" style="fill:none;stroke:var(--ink);stroke-width:2.5"/>`}},
    painted(svg,g){const b=$('#bargain'),box=svg.parentNode,on=g.S.wide&&!matchMedia('(max-width:70em)').matches/* with larger letters it is higher than its place, and lay on the words under the picture (S464) */;b.classList.toggle('in',on);if(on){/* beside the longest row it stands next to */const M=g.S.heap;b.style.left=(Math.max(...Object.keys(M).filter(j=>+j>=g.S.per*8-1).map(j=>g.end(+j)),g.end(g.S.per*8))+40)+'px';b.style.top=(box.offsetTop+g.y(40)+16)+'px'}else b.style.left=b.style.top=''}});
}

/* ================= the fall: the pale page hangs into the dark in the shape of the market's own fall, on the scale of the dots above.
   The rule is the edge of the page, as drawn, once a week is counted for it (src/newlook/lib/past_prices.py); without it the market is, and how far the rule fell at worst is a line across ================= */
/* S441: a day more than ten months back says its year: in October 2027 \u201csince 30 Oct\u201d would be read as a few days */
/* a record that begins with a month's last close is since the next month: 'October' for the close of 30 September; '' for a day inside a month */
const monthFrom=s=>{const n=step(s,4);return+s.slice(8)>26&&n.slice(5,7)!==s.slice(5,7)?MON[+n.slice(5,7)-1]:''},monthYear=s=>monthFrom(s)?monthFrom(s)+' '+step(s,4).slice(0,4):day(s,{y:1});
const dayY=s=>day(s,{y:agoM(s)>10}),agoM=s=>(+D.as_of.slice(0,4)-+s.slice(0,4))*12+ +D.as_of.slice(5,7)-+s.slice(5,7);
const mY=s=>MON[+s.slice(5,7)-1]+' '+s.slice(0,4);
/* without the weekly count the market is the edge, and how far the rule fell at worst a line across it */
function marketFall(k,L,left,mine_){
  const R=D.rule,G=D.deep,P=R.fell_pct,rs=n=>'\u20B9'+n.toLocaleString('en-IN');
  const Z=[...new Map([...G.index.map(r=>[r[0],[r[0],null,r[1]]]),...G.live.map(r=>[r[0],[r[0],r[1],G.index.find(q=>q[0]===r[0])?.[1]??null]])]).values()].sort((a,b)=>a[0]<b[0]?-1:1),n=Z.length;$('#c-fall').hidden=n<3;
  if(n>2){
  const t0=+dt(Z[0][0]),t1=+dt(Z[n-1][0]),I=G.index_worst,X0=G.live_worst,end=Math.max(40,Math.ceil(P??0)+3);
  frame($('#c-fall'),{n,read:'Read the chart week by week',
    label:`How far below its high each was, weekly since December 2021. The ${MKT} was at worst ${un(I.pct,0)} below its record, on ${day(I.date,{y:1})}.${P==null?'':` In the backtest the Total Market portfolio\u2019s rule was at worst ${un(P,0)} below its high; its path is not here yet.`}${X0?` The portfolio itself, from ${day(G.from,{y:1})}, was at worst ${un(X0.pct)} below its high.`:''}`,
    tip:i=>({h:`${day(Z[i][0],{y:1})}, below its own record`,r:[...(Z[i][1]==null?[]:[['var(--yours)',sg(Z[i][1]),mine_]]),['var(--mkt)',sg(Z[i][2]),'The market','thin']]}),
    how:`the edge of the page is the market: it hangs lower the further it had fallen.${P==null?'':' The level line is how far the rule was below its high at worst, in the backtest.'}`,
    table:{head:['Day',mine_,MKT],rows:Z.map(r=>[day(r[0],{y:1}),sg(r[1]),sg(r[2])]).reverse()},
    draw(w){const S=depthScale($('#c-dots').clientWidth||w,L),sm=!S.wide,g=S.g,kk=S.k,b=30,h=end*kk+b,y=q=>-q*kk,xs=s=>(+dt(s)-t0)/(t1-t0)*w,x=i=>xs(Z[i][0]),tens=[10,20,30,40,50,60].filter(q=>q<=end);let s='';
      tens.forEach(q=>{s+=`<line x1="0" x2="${w}" y1="${y(-q).toFixed(1)}" y2="${y(-q).toFixed(1)}" style="stroke:var(--hair)"/>`});
      const A=Z.map((q,i)=>[x(i),q[2]]).filter(p=>p[1]!=null).map(p=>[p[0],y(p[1])]),Lv=Z.map((q,i)=>q[1]==null?null:[x(i),y(q[1])]).filter(Boolean);
      s+=`<path d="M0 -2L${A.map(p=>p[0].toFixed(1)+' '+p[1].toFixed(1)).join('L')}L${w} -2Z" style="fill:var(--z3)"/><path d="${pathOf(A)}" style="fill:none;stroke:var(--mkt);stroke-width:${sm?2.25:3};stroke-linejoin:round"/>`;
      if(P!=null)s+=`<line x1="0" x2="${w}" y1="${y(-P).toFixed(1)}" y2="${y(-P).toFixed(1)}" style="stroke:var(--yours);stroke-width:${sm?2.25:3.5}"/>`;
      if(Lv.length>1)s+=`<path d="${pathOf(Lv)}" style="fill:none;stroke:var(--yours);stroke-width:${sm?3:4.5};stroke-linejoin:round;stroke-linecap:round"/>`;
      if(!sm)tens.forEach(q=>{s+=T(-14,y(-q)+5,`\u2212${q}%`,'num','end')});else tens.filter(q=>q<end-5).forEach(q=>{s+=T(xs(w<310?'2024-06-20':'2024-03-10'),y(-q)-4,`\u2212${q}%`,'num','middle')});
      for(let yr=2022;yr<=+D.as_of.slice(0,4)&&xs(yr+'-01-01')<w-(sm?14:20);yr++)s+=T(xs(yr+'-01-01'),h-8,sm?'\u2019'+String(yr).slice(2):yr,'num',yr===2022?'start':'middle',yr===2022&&g?`dx="${g}"`:'');
      const lx=Math.max(sm?70:150,Math.min(w-(sm?70:150),xs(I.date)));
      /* under the lowest point, and under the ruler's line where that would run through the words */
      const under=y(I.pct)+(sm?19:26),cut=tens.map(q=>y(-q)).find(q=>q>under-14&&q<under+4);
      s+='<g class="note">'+T(lx,cut==null?under:cut+(sm?16:21),sm?`market ${un(I.pct,0)} down`:`The market: ${un(I.pct,0)} down, on ${day(I.date,{y:1})}`,'v','middle',`style="font-size:var(${sm?'--pic-name':'--picx-17'})"`);
      if(P!=null){
        s+=T(sm?w-g:w-6,y(-P)-8,sm?`the rule at worst: ${un(P,0)} down`:`The rule at its worst: ${un(P,0)} down`,'v','end',`style="font-size:var(${sm?'--pic-name':'--picx-17'})"`);
        /* the fall in rupees, said inside the fall */
        const L3=sm?['At the worst point,','\u20B91 lakh would have',`been about ${rs(left)}.`]:['At the worst point,',`\u20B91 lakh would have been about ${rs(left)}.`],fz=sm?16:Math.min(42,w/29),y3=sm?y(-21.5)+(w<340?18:10):y(-29.2)-3.1*kk-fz*.82;
        L3.forEach((t,q)=>s+=T(g,sm?y3+q*20:y3+(q?.31*10*kk+fz*.82:.24*10*kk),t,'v','start',`style="font-size:${sm?'var(--pic-fig)':q?fz.toFixed(1)+'px':'var(--picx-20)'};${q&&!sm?'font-weight:var(--w-big);font-stretch:88%;letter-spacing:-.01em;':''}paint-order:stroke;stroke:var(--z4);stroke-width:7px;stroke-linejoin:round"`))}
      if(Lv.length>1){const vx=xs(G.from),ly=sm?-25:-27;s+=VL(vx,0,y(ly),`stroke:var(--ink);stroke-width:1.5`)+sinceMark(w,y(ly),sm)}
      s+='</g><g class="cur"></g>';
      return{h,svg:s,x,top:0,bot:h-b,lies:[['deep',y(-4),h]],cur:i=>`<line x1="${x(i)}" x2="${x(i)}" y1="0" y2="${h-b}" style="stroke:var(--ink);stroke-width:1;mix-blend-mode:difference"/>`+[[Z[i][1],'var(--yours)'],[Z[i][2],'var(--mkt)']].filter(q=>q[0]!=null).map(q=>`<rect x="${(x(i)-3).toFixed(1)}" y="${(y(q[0])-8).toFixed(1)}" width="6" height="16" rx="2" style="fill:${q[1]};stroke:var(--rim);stroke-width:2;paint-order:stroke"/>`).join('')}}})}
}
/* where the line is the portfolio itself and no longer the rule on past prices: said at the upright line, on a phone in two short lines beside the fall */
const sinceMark=(w,y,sm)=>{const m=monthFrom(D.deep.from);return sm?T(w-5,y+16,'from','','end','style="font-size:var(--pic-name)"')+T(w-5,y+32,m?m.slice(0,3):day(D.deep.from),'v','end','style="font-size:var(--pic-name)"'):T(w,y+20,'Portfolio,','v','end','style="font-size:var(--pic-name)"')+T(w,y+38,'since '+(m||day(D.deep.from)),'','end')};
/* the rule's own way on past prices, a week at a time, to the day the portfolio's record begins; from there the portfolio. The market is a thin line */
function ruleFall(k,L,left){
  const G=D.deep,F=WAY.fall,I=G.index_worst,X0=G.live_worst,tm=k==='total_market',cut=G.from||'9999',rs=n=>'\u20B9'+n.toLocaleString('en-IN'),mk=new Map(G.index),mine_=tm?'The portfolio':'Total Market portfolio';
  const Z=[...WAY.deep.filter(r=>r[0]<cut).map(r=>[r[0],r[1],null,mk.get(r[0])??null]),...(F.low<cut&&!WAY.deep.some(r=>r[0]===F.low)?[[F.low,F.pct,null,WAY.low_index_pct]]:[]),...G.live.map(r=>[r[0],null,r[1],mk.get(r[0])??null])].sort((a,b)=>a[0]<b[0]?-1:1),n=Z.length;$('#c-fall').hidden=n<3;if(n<3)return;
  const t0=+dt(Z[0][0]),t1=+dt(Z[n-1][0]),li=Z.findIndex(r=>r[0]===F.low),nl=Z.findIndex(r=>r[1]==null),end=Math.max(40,Math.ceil(-F.pct)+3);
  frame($('#c-fall'),{n,read:'Read the chart week by week',
    label:`How far below its high each was, weekly since December 2021. In the backtest the Total Market portfolio\u2019s rule was ${un(F.pct,0)} below its high on ${day(F.low,{y:1})}. ${X0?`From ${day(G.from,{y:1})} it is the portfolio itself, at worst ${un(X0.pct)} below its high. `:''}The ${MKT} was at worst ${un(I.pct,0)} below its record.`,
    tip:i=>({h:`${day(Z[i][0],{y:1})}, below its own record`,r:[Z[i][1]!=null?['var(--yours)',sg(Z[i][1]),'The rule']:['var(--yours)',sg(Z[i][2]),mine_],['var(--mkt)',sg(Z[i][3]),'The market','thin']]}),
    how:`the line is the rule on past prices${nl>=0&&n-nl>1?`; from ${monthYear(G.from)} on it is the portfolio`:''}. The lower it hangs, the further it had fallen from its high.`,
    table:{head:['Day','The rule, backtest',mine_,MKT],rows:Z.map(r=>[day(r[0],{y:1}),sg(r[1]),sg(r[2]),sg(r[3])]).reverse()},
    draw(w){const S=depthScale($('#c-dots').clientWidth||w,L),sm=!S.wide,g=S.g,kk=S.k,b=30,h=end*kk+b,y=q=>-q*kk,xs=s=>(+dt(s)-t0)/(t1-t0)*w,x=i=>xs(Z[i][0]),tens=[10,20,30,40,50,60].filter(q=>q<=end);let s='';
      tens.forEach(q=>{s+=`<line x1="0" x2="${w}" y1="${y(-q).toFixed(1)}" y2="${y(-q).toFixed(1)}" style="stroke:var(--hair)"/>`});
      const A=Z.map((q,i)=>[x(i),y(q[1]??q[2])]),nr=nl<0?n:nl,M=pathOf(Z.map((q,i)=>q[3]==null?null:[x(i),y(q[3])]).filter(Boolean)),area=`M0 -2L${A.map(p=>p[0].toFixed(1)+' '+p[1].toFixed(1)).join('L')}L${w} -2Z`;
      s+=`<path d="${M}" style="fill:none;stroke:var(--mkt);stroke-width:2;stroke-linejoin:round"/><path d="${area}" style="fill:var(--z3)"/><clipPath id="hang"><path d="${area}"/></clipPath><path clip-path="url(#hang)" d="${M}" style="fill:none;stroke:var(--page-mkt);stroke-width:2;stroke-linejoin:round"/>`;
      s+=`<path d="${pathOf(A.slice(0,nr))}" style="fill:none;stroke:var(--yours);stroke-width:${sm?2.25:3.5};stroke-linejoin:round"/>`+(n-nr>1?`<path d="${pathOf(A.slice(nr))}" style="fill:none;stroke:var(--yours);stroke-width:${sm?3:4.5};stroke-linejoin:round;stroke-linecap:round"/>`:'');
      if(!sm)tens.forEach(q=>{s+=T(-14,y(-q)+5,`\u2212${q}%`,'num','end')});else tens.filter(q=>q<end-5).forEach(q=>{s+=T(xs(w<310?'2024-06-20':'2024-03-10'),y(-q)-4,`\u2212${q}%`,'num','middle')});
      for(let yr=2022;yr<=+D.as_of.slice(0,4)&&xs(yr+'-01-01')<w-(sm?14:20);yr++)s+=T(xs(yr+'-01-01'),h-8,sm?'\u2019'+String(yr).slice(2):yr,'num',yr===2022?'start':'middle',yr===2022&&g?`dx="${g}"`:'');
      const half=sm?40:120,lx=li<0?w/2:Math.max(half,Math.min(w-half,x(li))),ly=y(F.pct);
      s+=`<g class="note">`+T(lx,ly+(sm?17:24),sm?`${un(F.pct,0)} down`:`${un(F.pct,0)} down, on ${day(F.low,{y:1})}`,'v','middle',`style="font-size:var(${sm?'--pic-name':'--picx-17'})"`);
      const L3=sm?['At the worst point,','\u20B91 lakh would have',`been about ${rs(left)}.`]:['At the worst point,',`\u20B91 lakh would have been about ${rs(left)}.`],fz=sm?16:Math.min(42,w/29);
      L3.forEach((t,q)=>s+=T(g,sm?y(-30)+22+q*20:y(-30)+(q?.31*10*kk+fz*.82:.24*10*kk),t,'v','start',`style="font-size:${sm?'var(--pic-fig)':q?fz.toFixed(1)+'px':'var(--picx-20)'};${q&&!sm?'font-weight:var(--w-big);font-stretch:88%;letter-spacing:-.01em;':''}paint-order:stroke;stroke:var(--z4);stroke-width:7px;stroke-linejoin:round"`));
      if(n-nr>1){const vx=xs(G.from),vy=sm?-25:-19;s+=VL(vx,0,y(vy),`stroke:var(--ink);stroke-width:1.5`)+sinceMark(w,y(vy),sm)}
      s+=`<text x="${xs('2025-09-19').toFixed(1)}" y="${y(sm?-15.5:-13.2).toFixed(1)}" text-anchor="middle" style="fill:var(--page-ink);font-size:var(${sm?'--pic-word':'--pic-fig'});font-weight:var(--w-name)">${sm?'the rule':'The rule'}</text><text x="${xs(sm?'2025-07-01':'2025-08-01').toFixed(1)}" y="${y(sm?-1.9:-1.6).toFixed(1)}" text-anchor="middle" style="fill:var(--page-mkt);font-size:var(${sm?'--pic-word':'--pic-name'});font-weight:var(--w-name)">The market</text></g><g class="cur"></g>`;
      return{h,svg:s,x,top:0,bot:h-b,lies:[['deep',y(-4),h]],cur:i=>`<line x1="${x(i)}" x2="${x(i)}" y1="0" y2="${h-b}" style="stroke:var(--ink);stroke-width:1;mix-blend-mode:difference"/>`+[[Z[i][1]??Z[i][2],'var(--yours)'],[Z[i][3],'var(--mkt)']].filter(q=>q[0]!=null).map(q=>`<rect x="${(x(i)-3).toFixed(1)}" y="${(y(q[0])-8).toFixed(1)}" width="6" height="16" rx="2" style="fill:${q[1]};stroke:var(--rim);stroke-width:2;paint-order:stroke"/>`).join('')}}});
}
/* a count that begins on the last day of a month begins with the next one */
const since9=E=>E.since.slice(8)>'20'?step(E.since,15):E.since;
/* a picture of the rule on past prices says so once, above it, with the way to the page that tests it (S453) */
const FROMTEST='<b>From the <a href="backtest">backtest</a>:</b>';
function fall(v,k,L){
  const tm=k==='total_market',R=D.rule,G=D.deep,P=R.fell_pct,rs=n=>'\u20B9'+n.toLocaleString('en-IN'),left=P==null?null:Math.round(100-P)*1000,mine_=tm?'The portfolio':'Total Market portfolio';
  put('fallTag',WAY?`${FROMTEST} today\u2019s rule${tm?'':' of the Total Market portfolio'} on past prices, drawn on the same scale as the dots.`:`${FROMTEST} how far today\u2019s rule${tm?'':' of the Total Market portfolio'} fell at worst on past prices. ${LATER}its way there, week by week. Drawn on the same scale as the dots.`);
  if(WAY)ruleFall(k,L,left);else marketFall(k,L,left,mine_);
  const W2=WAY&&WAY.fall,ix=W2&&W2.index_pct,past1=W2&&`The ${MKT} ${ix<0?'lost':'rose'} ${un(ix,0)} over the same days.`;
  put('fallOne',W2?`Between ${mY(W2.from)} and ${mY(W2.low)} ${tm?'today\u2019s rule':'today\u2019s rule of the <b>Total Market portfolio</b>'}, run on past prices of its 750 companies, lost <b>${un(W2.pct,0)}</b>. ${past1}${k==='smaller_companies'?' The smaller companies were never tested.':''}`:P==null?`${LATER}how far the rule fell on past prices.`:`Run on past prices since ${mY(R.since)}, ${tm?'today\u2019s rule':'today\u2019s rule of the <b>Total Market portfolio</b>'} was <b>${un(P,0)}</b> below its high at worst. The ${MKT} was ${un(R.index_fell_pct,0)} below its own at worst in those years.`);
  const NOTYOURS=k==='nifty_500'?' It is not the portfolio you chose: the falls of that one\u2019s rule since 1999 are on Backtest.':' It is not the portfolio you chose; we hold no such picture for that one.';
  put('fallMore',W2?`Portfolio counts this fall with the selling limits in force until December 2026, and Backtest with the shares of the Nifty\u00a0500: so each has its own figure. In the index \u20B91 lakh would have been about ${rs(Math.round(100+ix)*1000)} that day. To get back, the rule had to rise ${Math.round(100/(1+W2.pct/100)-100)}%. ${W2.back?`It was back ${+W2.back.slice(8)>20?`only at the end of ${mY(W2.back)}`:`in ${mY(W2.back)}`}; next time it may not be.`:`It was not back yet at the end of ${mY(WAY.to)}, ${un(WAY.fall.short_now_pct)} short.`}${tm?'':NOTYOURS}`:P==null?'':`To get back from there, the rule had to rise ${Math.round(100/(1-P/100)-100)}%; next time it may not. In the index \u20B91 lakh would have been about ${rs(Math.round(100-R.index_fell_pct)*1000)} at its own worst. ${LATER}when the rule was back at its high.${tm?'':NOTYOURS}`);
  const OD=WAY&&WAY.other_days?[...WAY.other_days.map(r=>-r[1]),-W2.pct]:null,E9=R.since_1999;
  sure('sure10',`The rule was chosen knowing how these years ended. Shares that cannot be sold can make it worse. From ${W2?W2.from.slice(0,4)>'2021'?'2021':W2.from.slice(0,4):'2021'} on it never met a year like 2008${E9?'; on older prices it did':''}.${OD&&E9?'':` ${LATER}${[OD?'':'the same rule bought on other days of the month',E9?'':'the same rule on older prices, since 1999'].filter(Boolean).join(', and ')}.`}`);
  /* how deep at worst, every count of it in one place */
  const span_=([a,b])=>a===b?a+'%':`${a} to ${b}%`,deepest=[E9&&[`Since ${E9.since.slice(0,4)}, shares of the Nifty\u00a0500`,un(E9.pct,0),E9.other_days?span_(E9.other_days.map(Math.round)):NA,E9.at_once==null?NA:un(E9.at_once,0)],W2&&[`Since ${R.since.slice(0,4)}, the 750`,un(W2.pct,0),OD?span_([Math.round(Math.min(...OD)),Math.round(Math.max(...OD))]):NA,NA]].filter(Boolean);
  $('#worst').hidden=!deepest.length;$('#worst').innerHTML=`<caption>How far ${tm||k==='nifty_500'?'the rule':'the Total Market portfolio\u2019s rule'} fell at worst, by the day of the month it buys on</caption><thead><tr><td></td><th scope="col">As tested</th><th scope="col">Bought on other days</th><th scope="col">If all could be sold</th></tr></thead><tbody>${deepest.map(q=>`<tr><th scope="row">${q[0]}</th>${q.slice(1).map((c,i)=>`<td>${i?c:`<b>${c}</b>`}</td>`).join('')}</tr>`).join('')}</tbody>`;
  $('.then>.sit').hidden=P==null;if(P==null)return;const deeper=!!E9&&Math.abs(E9.pct)>P+.5,DP=deeper?Math.abs(E9.pct):P;
  const Y=[['a quarter',25],['half',50],['all',100]].map(([t,p])=>({t,p,lost:Math.round(DP*p/100)}));
  put('save',`${deeper?`This is what the ${un(DP,0)} since ${E9.since.slice(0,4)}`:'What that fall'} would have taken from all of a person\u2019s savings, if the rest had stayed level. It is arithmetic, not a suggestion.${tm||k==='nifty_500'&&deeper/* that fall is its own rule with its own shares */?'':k==='nifty_500'?' It is the Total Market portfolio\u2019s.':' It is the Total Market portfolio\u2019s rule; the one you chose was never tested.'}`);
  frame($('#c-save'),{label:Y.map(r=>`With ${r.t} of all savings in the portfolio, ${r.lost}% of all savings lost`).join('; '),cap:'the whole bar is all the savings. Dim: the part in the portfolio. Bright: what was lost.',
    draw(w,g){const sm=w<480,l=(sm?80:104)+g,r=(sm?82:92)+g,rh=sm?48:50,b=sm?28:28,h=Y.length*rh+22,W=Math.max(0,w-l-r);let s=T(g,13,'put in')+T(l,13,'all the savings')+T(w-g,13,'of all savings','','end');
      Y.forEach((q,i)=>{const yy=i*rh+24,m=yy+b/2+5;s+=T(g,m,cap(q.t),'n')+`<rect x="${l}" y="${yy}" width="${W}" height="${b}" rx="3" style="fill:none;stroke:var(--ink2);stroke-width:1.25"/><rect x="${l}" y="${yy}" width="${(W*q.p/100).toFixed(1)}" height="${b}" rx="3" style="fill:var(--yours);opacity:.32"/><rect x="${l}" y="${yy}" width="${(W*q.lost/100).toFixed(1)}" height="${b}" rx="3" style="fill:var(--yours)"/>`+T(w-g,m,`${q.lost}% <tspan style="font-weight:var(--w-text);font-size:var(--pic-name)">lost</tspan>`,'v num','end','style="font-size:var(--picx-19)"')});
      return{h,svg:s}}});
}
function longRun(v,k,L){
  const tm=k==='total_market',Q=D.asked,B=Q.bad_months;
  /* one bet: 20 dots, 20 shares */
  $('#c-bet').hidden=!B;put('betOne',B?`In a bad month usually <b>${B.half_at_least} of the 20</b> strongest shares fall with the market.`:`${LATER}how many of the 20 strongest shares fall in a bad month.`);
  put('betMore',B?`Counted over the ${B.months} months since 2010 in which the Nifty 500 fell 5% or more: in half of them at least ${B.half_at_least} of the 20 fell, in a quarter ${B.quarter_at_most} or fewer. ${Math.abs(B.any_20-B.half_at_least)<3?'Any 20 shares did much the same.':`Of any 20 shares, ${B.any_20} did.`}`:'');
  if(B)frame($('#c-bet'),{label:`In half of the bad months at least ${B.half_at_least} of the 20 strongest shares fell.`,how:'a filled dot is a share that fell: in half of those months at least this many did.',draw(w,g){const sm=w<560,c=sm?10:20,p=Math.min((w-2*g)/c,sm?34:24),r=p/2-(sm?3:3);let s='';
    for(let i=0;i<20;i++)s+=`<circle cx="${(g+(i%c+.5)*p).toFixed(1)}" cy="${((Math.floor(i/c)+.5)*p).toFixed(1)}" r="${r.toFixed(1)}" style="fill:${i<B.half_at_least?'var(--mkt)':'none'};stroke:var(--mkt);stroke-width:2"/>`;
    return{h:p*20/c,svg:s}}});
  /* long waits: the 50 strongest shares and the rule, month by month */
  const H50=D.strong,Z=H50?.behind||[],zn=Z.length,mm=s=>MON[+s.slice(5,7)-1].slice(0,3)+' '+s.slice(0,4);$('#c-waits').hidden=zn<3;
  const RW=WAY?new Map(WAY.waits):null,W1=WAY&&WAY.longest[0],W5=WAY?WAY.longest_500.map(q=>q.months):[];
  put('waitsTag',WAY?`${FROMTEST} today\u2019s rule on past prices, and the 50 strongest shares, each behind its best lead over the Nifty 500.`:`The 50 strongest shares, behind their best lead over the Nifty 500. ${LATER}the same for today\u2019s rule.`);
  if(!H50){put('strongOne',`${LATER}the monthly count of strong shares could not be read.`);['strongTwo','waits'].forEach(q=>put(q,''))}
  else{const l=H50.two_years_lead,far=x=>x<-5?'far behind':x<-1?'behind':x<=1?'level':x<=5?'ahead':'far ahead';
    put('strongOne',`In <b>${H50.years_ahead} of ${H50.years} years</b> since ${H50.since}${H50.to.slice(5,7)==='12'?'':` (${H50.to.slice(0,4)} up to ${MON[+H50.to.slice(5,7)-1]})`} the 50 strongest beat the Nifty 500; over the last two they were ${Math.abs(l)<.5?'level with it':`${Math.abs(l)<3?'only ':''}about ${Math.round(Math.abs(l))} point${Math.round(Math.abs(l))===1?'':'s'} ${l<0?'behind':'ahead'}`}.`);
    put('strongTwo',`Both are before costs. ${H50.running?`The two years end in ${MON[+H50.to.slice(5,7)-1]} ${H50.to.slice(0,4)}: they were`:`Over the two years to ${MON[+H50.to.slice(5,7)-1]} ${H50.to.slice(0,4)} they were`} ${and([...H50.last_years.map(q=>`${far(q[1])} in ${q[0]}`),...H50.running?[`${far(H50.running[1])} in ${H50.running[0]} up to then`]:[]])}.`);
    const ruleWait=W1?`On past prices ${tm?'the portfolio\u2019s rule':'the Total Market portfolio\u2019s rule'} ${W1.to?'once trailed':'has trailed'} the ${MKT} for <b>${W1.months} months</b>${W1.to?`, to ${mY(W1.to)}`:', and still does'}.${W5.length>1?` Tried on the shares of the Nifty 500 since 2010, the same rule took ${W5.join(' and ')} months.`:''} Counted by weeks; the next one can be longer.`:'';
    /* the longest stretch below the best lead, and how far below it went at worst */
    let run=null,top=null;Z.forEach((r,i)=>{if(r[1]<0){run??={a:i,b:i,low:0};run.b=i;run.low=Math.min(run.low,r[1]);if(!top||run.b-run.a>top.b-top.a)top=run}else run=null});
    put('waits',top?`The 50 strongest once trailed their best lead for <b>${top.b-top.a+(top.b===zn-1?1:2)} months</b>, to ${top.b===zn-1?'now':mY(Z[top.b+1][0])}, and were ${un(top.low,0)} behind at worst: the longest wait since ${H50.since}, counted at month ends. ${ruleWait||`${LATER}how long the rule itself has trailed the market.`}`:ruleWait)}
  const rw=i=>RW?.get(Z[i][0].slice(0,7))??null;
  if(zn>2)frame($('#c-waits'),{n:zn,read:'Read the chart month by month',label:`How far the 50 strongest shares were behind their best lead over the Nifty 500, month by month since ${Z[0][0].slice(0,4)}; ${un(Math.min(...Z.map(q=>q[1])),0)} behind at worst.${RW?` The rule, in the backtest since 2021, was ${un(Math.min(...RW.values()),0)} behind at worst.`:''}`,
    tip:i=>({h:`${mm(Z[i][0])}, behind its best lead`,r:[['var(--mkt)',sg(Z[i][1]),'50 strongest','band'],...(rw(i)==null?[]:[['var(--yours)',sg(rw(i)),'The rule']])]}),
    how:'0% is the best lead so far, counted at month ends.',
    table:{head:['Month end',...(RW?['The rule, backtest']:[]),'The 50 strongest'],rows:Z.map((r,i)=>[mm(r[0]),...(RW?[rw(i)==null?NA:sg(rw(i))]:[]),sg(r[1])]).reverse()},
    draw(w,g){const sm=w<560,h=sm?300:320,l=sm?g+36:46,t=sm?20:6,b=26,K=Z.map((q,i)=>rw(i)).map((v,i)=>v==null?null:[i,v]).filter(Boolean),lowest=Math.min(...Z.map(q=>q[1])),D0=Math.max(20,Math.ceil(-Math.min(lowest,...K.map(q=>q[1]))/10)*10),x=i=>l+(w-l-(sm?0:4))*i/(zn-1),y=q=>t+(h-t-b)*(-q)/D0,ten=[0,10,20,30,40,50].filter(q=>q<=D0);let s='';
      ten.forEach(q=>s+=sm?H(0,w,y(-q),q?'grid':'base')+'':H(l,w,y(-q),q?'grid':'base')+T(l-8,y(-q)+5,q?`\u2212${q}%`:'0%','num','end'));
      const marks=sm?ten.map(q=>T(g,y(-q)-4,q?`\u2212${q}%`:'0%','num','start',`style="${HALO(3)}"`)).join(''):'',S=Z.map((q,i)=>[x(i),y(q[1])]);
      s+=`<path d="M${S[0][0]} ${y(0)}L${S.map(p=>p.map(c=>c.toFixed(1)).join(' ')).join('L')}L${S.at(-1)[0]} ${y(0)}Z" style="fill:var(--mkt);opacity:.28"/><path d="${pathOf(S)}" style="fill:none;stroke:var(--mkt);stroke-width:1.75;stroke-linejoin:round"/>`;
      Z.forEach((q,i)=>{const yr=+q[0].slice(0,4);if(q[0].slice(5)==='01'&&yr%(sm?3:2)===0)s+=T(x(i),h-4,sm?'\u2019'+String(yr).slice(2):yr,'num','middle')});
      if(K.length>1)s+=`<path d="${pathOf(K.map(q=>[x(q[0]),y(q[1])]))}" style="fill:none;stroke:var(--yours);stroke-width:${sm?2.25:3};stroke-linejoin:round"/>`;
      const kl=K.length?K.reduce((a,b)=>b[1]<a[1]?b:a):null,early=Z.map((q,i)=>i).filter(i=>!K.length||i<K[0][0]-6),li=K.length?early.reduce((a,i)=>Z[i][1]<Z[a][1]?i:a,early[0]):Z.findIndex(q=>q[1]===lowest),X=Math.min(x(li)-12,w-g);
      s+=marks+(kl?T(x(kl[0])-(sm?14:22),y(kl[1])+4,'The rule','v','end',`style="${HALO()}"`)+T(x(li),y(Z[li][1])+18,'The 50 strongest','n','middle',`style="font-weight:600;${HALO()}"`):T(Math.max(X,l+190),y(lowest)+4,'The 50 strongest','n','end',`style="font-weight:600;${HALO()}"`))+'<g class="cur"></g>';
      return{h,svg:s,x,top:t,bot:h-b,cur:i=>VL(x(i),t,h-b)+tip(x(i),y(Z[i][1]),'var(--mkt)')+(rw(i)==null?'':tip(x(i),y(rw(i)),'var(--yours)'))}}});
  const E=D.weather,RB=D.weather_rule,ledBy=x=>Math.abs(x)<.05?'0.0':(x<0?'\u2212':'+')+pt(x),near1=x=>Math.abs(x)<.3?'had no lead':`beat the average share by about ${Math.abs(x)<1.5?'1 point':pt(x)+' points'}`.replace('beat',x<0?'trailed':'beat');
  $('#p-when').hidden=!E;if(E){put('trendShort',E.after_above>.3?`After months above the 200-day average, by about ${Math.round(E.after_above)||1} point${E.after_above<1.5?'':'s'}.`:'Not after one kind of month more than another.');
    put('trend',`Since ${E.since}, after months when the Nifty 500 ended above its 200-day average, the strongest 100 shares ${near1(E.after_above)} the next month. After other months they ${near1(E.after_below)}.${RB?` The rule\u2019s own lead over the Nifty 500, with that index\u2019s shares, was ${ledBy(RB.long[0])} points in the month after such a month and ${ledBy(RB.long[1])} after the others; since ${mY(RB.near_from)} ${ledBy(RB.near[0])} and ${ledBy(RB.near[1])}.`:''} Moving to cash in those other months helped before 2010 and cost about 6 points a year since, tried in December 2026 with the shares of the Nifty 500. The rule does not use this reading.`)}
  /* skill or luck: the finished months of the portfolio's own record, one box each */
  const c=L.month.whole&&L.done.running?{finished:L.done.finished+1,running:0}:L.done/* on its last evening the month is over, though not recorded yet */,nth=['a first','a second','a third','a fourth','a fifth','a sixth'];
  $('#months').innerHTML=`<div class="months" role="img" aria-label="${c.finished} month${c.finished===1?'':'s'} finished${c.running?' and one running':''}">${'<i class="y"></i>'.repeat(c.finished)}${`<i class="h" style="--h:${Math.round(100*DAYS/Math.max(1,MONTHDAYS))}%"></i>`.repeat(c.running)}</div>`;
  const ND=WAY&&WAY.needed.needed,TELL=D.tell/* the sum behind Backtest\u2019s own sentence, from that page\u2019s file (lib/past_prices.py, years_to_tell) */;
  put('recRead',`One box is one month: filled when it is finished. ${ND?`If its whole past lead goes on, it takes about ${ND} months, some ${Math.round(ND/12)} years, to tell skill from luck.${TELL?'':' With a smaller lead it takes far longer.'}`:WAY?'On past prices the rule did not lead, so no number of months can be given.':`${LATER}how many months it takes to tell skill from luck.`}`);
  $('#rec-long').hidden=!(ND&&TELL);if(ND&&TELL){put('recLongSum',`Why Backtest says about ${TELL.years} years`);put('recLong',`Backtest expects less than half of that lead, and asks to be surer that it is not luck. Both make the wait longer: about ${TELL.years} years instead of ${Math.round(ND/12)}.`)}
  put('recLive',`${c.finished?`${cap(num(c.finished))} month${c.finished>1?'s are':' is'} finished since ${monthYear(L.start)}`:`No month is finished since ${monthYear(L.start)}`}${c.running?` and ${nth[c.finished]||'another'} is running`:''}.`);
  put('recHead','Skill or luck? That takes years to tell.');
  /* jumpy: losses to the left, gains to the right */
  const J=Q.jumpy;$('#p-jumpy').hidden=!J;
  if(J){const n=L.swings.filter(s=>s>=J.above_pct).length,N=L.h.length;
  put('jumpyOne',`In a year, <b>${J.jumpy_lost} in 100</b> of them lost 30% or more; of the calmest, ${J.calm_lost}. ${Math.abs(J.jumpy_gained-J.calm_gained)<3?'A 30% gain was equally likely.':`A 30% gain came to ${J.jumpy_gained} in 100, and to ${J.calm_gained} of the calmest.`}`);
  put('jumpyMore',`<b>${n===L.measured&&n>1?'All':cap(none0(n))} of ${L.measured<N?`the ${L.measured} shares</b> of this portfolio that can be measured`:`this portfolio\u2019s ${N}</b>`} ${n<2?'is':'are'} of the jumpiest kind today. Counted since 2010, held for a year. Jumpiest: the fifth of the Nifty 500 with the largest daily swings; calmest, the fifth with the smallest. The jumpiest did double more often: ${Math.round(J.jumpy_doubled)} in 100, against ${Math.floor(J.calm_doubled)===Math.round(J.calm_doubled)?Math.round(J.calm_doubled):`${Math.floor(J.calm_doubled)} or ${Math.ceil(J.calm_doubled)}`}.`);
  const JR=[['The jumpiest',J.jumpy_lost,J.jumpy_gained],['The calmest',J.calm_lost,J.calm_gained]];
  frame($('#c-jumpy'),{label:JR.map(r=>`${r[0]}: ${r[1]} in 100 lost 30% or more in a year, ${r[2]} in 100 gained 30% or more`).join('; '),cap:'each bar counts shares out of 100.',table:{head:['Shares','Lost 30% or more','Gained 30% or more'],rows:JR.map(r=>[r[0],r[1]+' in 100',r[2]+' in 100'])},draw(w,g){
    const sm=w<560,m=w/2,W=m-g-(sm?32:46),u=W/Math.max(28,...JR.flat().filter(q=>q>0)),rh=sm?78:84,t=30,b=sm?38:40;let s=T(m-8,14,'lost 30% or more','','end')+T(m+8,14,'gained 30% or more','','start');
    JR.forEach((r,i)=>{const y=t+i*rh+20;s+=T(m-u*28,y-7,r[0],'v','start')+`<rect x="${(m-u*r[1]).toFixed(1)}" y="${y}" width="${(u*r[1]-1.5).toFixed(1)}" height="${b}" rx="2" style="fill:var(--mkt)"/><rect x="${(m+1.5).toFixed(1)}" y="${y}" width="${(u*r[2]-1.5).toFixed(1)}" height="${b}" rx="2" style="fill:none;stroke:var(--mkt);stroke-width:2"/>`
      +T(m-u*r[1]-8,y+b/2+7,r[1],'v num','end',`style="font-size:var(${sm?'--picx-18':'--pic-big'})"`)+T(m+u*r[2]+8,y+b/2+7,r[2],'v num','start',`style="font-size:var(${sm?'--picx-18':'--pic-big'})"`)});
    const h=t+JR.length*rh+4;return{h,svg:s+VL(m,22,h-6,'stroke:var(--ink);stroke-width:1.5')}}})}
  beliefs();
  put('cant1',`Nobody can say yet: ${num(c.finished)} finished month${c.finished===1?'':'s'}.`);
}
/* four beliefs, all open */
function beliefs(){
  const h=D.asked.halved,m=D.asked.how_many,t=D.asked.top_places,B=(id,o)=>frame($(id),o);
  if(!h||!m||!t){['b1','b2','b3'].forEach(q=>put(q,FIGURES._busy?'Being counted; it comes in a few seconds.':`${LATER}the long file of past prices could not be read.`));['#c-b1','#c-b2','#c-b3'].forEach(q=>$(q).hidden=true);slices();return}
  put('b1',`<span class="wide">Rarely soon. </span>${h.back_1y===10?'One in ten':h.back_1y+' in 100'} was back at its old price within a year. In three years <b>${h.back_3y} in 100</b> were back, and <b>${h.again_3y}</b> had halved again. It depends on the times: ${h.early}% of the falls that began in 2010 to 2015 were made good in three years, ${h.late}% of the later ones.`);
  const hb=(R,mx,u,lw=132)=>(w,g)=>{const rh=34,l=g+(w<340?Math.min(lw,118):lw),x=q=>(w-g-l-46)*q/mx;let s='';R.forEach((r,i)=>{const y=i*rh+2;s+=T(g,y+17,r[0],'n')+`<rect x="${l}" y="${y}" width="${Math.max(2,x(r[1])).toFixed(1)}" height="24" rx="2" style="fill:${r[2]?'none;stroke:var(--mkt);stroke-width:2':'var(--mkt)'}"/>`+T(l+x(r[1])+8,y+18,r[1]+(u||''),'v num')});return{h:R.length*rh+2,svg:s+VL(l,0,R.length*rh-4,'stroke:var(--ink2);stroke-width:1.25')}};
  B('#c-b1',{label:`Of 100 shares that had halved: back within one year ${h.back_1y}, within three ${h.back_3y}, within five ${h.back_5y}; halved again within three years ${h.again_3y}`,cap:'out of every 100 shares that had halved. Open bar: fell by half again.',draw:hb([['Back in 1 year',h.back_1y],['Back in 3 years',h.back_3y],['Back in 5 years',h.back_5y],['Halved again in 3',h.again_3y,1]],Math.max(50,h.back_5y,h.again_3y))});
  put('b2',`<span class="wide">About 20 does most of the work. </span><span class="slim">That many</span><span class="wide">It</span> <span class="slim">spread</span><span class="wide">spreads</span> the risk of <b>one company</b>, not the market\u2019s. With one share picked at random you trailed the Nifty 500 by 10 points or more in ${m[1]}% of years; with 20, in ${m[20]}%.`);
  B('#c-b2',{label:`How often you trailed the index by 10 points or more: 1 share ${m[1]}%, 5 shares ${m[5]}%, 10 shares ${m[10]}%, 20 shares ${m[20]}%, 50 shares ${m[50]}%`,cap:'how often a random set of shares trailed the Nifty 500 by 10 points or more in a year, since 2010.',draw:hb([['1 share',m[1]],['5 shares',m[5]],['10 shares',m[10]],['20 shares',m[20]],['50 shares',m[50]]],Math.max(50,m[1]),'%',86)});
  put('b3','<span class="wide">Not if you want to hold the strongest: the</span><span class="slim">The</span> top places <b>do not last</b>.');
  const TR=[['Today',20],['A month on',Math.round(t.after_1)],['3 months on',Math.round(t.after_3)],['A year on',Math.round(t.after_12)]];
  B('#c-b3',{label:'Of 20 top-ranked shares, still in the top 20: '+TR.slice(1).map(r=>`${r[0]} ${r[1]}`).join('; '),how:'filled: still in the top 20. The average since December 2021.',draw(w,g){const l=g+(w<340?82:96),p=Math.min((w-g-l-34)/20,19),r=p/2-1.3,rh=34;let s='';TR.forEach((q,i)=>{const y=i*rh+15;s+=T(g,y+5,q[0],'n');for(let j=0;j<20;j++)s+=`<circle cx="${(l+(j+.5)*p).toFixed(1)}" cy="${y}" r="${(j<q[1]?r:r-.7).toFixed(1)}" style="${j<q[1]?'fill:var(--mkt)':'fill:none;stroke:var(--mkt);stroke-width:1.4;opacity:.6'}"/>`;s+=T(l+20*p+9,y+6,q[1],'v num')});return{h:TR.length*rh,svg:s}}});
  slices();
}
/* a price means little without the number of shares behind it. While the numbers of shares are not here: the same squares, unfilled */
function slices(){
  const z=D.slice;
  if(z){const ix=z.shares_crore_now/z.shares_crore_then,N0=v=>Math.round(v).toLocaleString('en-IN'),v1=z.value_times;
    put('b4',`<span class="wide">Look at the number of shares first. </span>Vodafone Idea is worth ${v1.toFixed(1)} times what it was in December 2018, yet one share went from \u20B9${Math.round(z.price_then)} to <b>\u20B9${Math.round(z.price_now)}</b>. The company is now cut into about ${Math.round(ix)} times as many slices.`);
    frame($('#c-b4'),{label:`Vodafone Idea had ${N0(z.shares_crore_then)} crore shares in December 2018 and has ${N0(z.shares_crore_now)} crore now`,cap:`one square is ${N0(z.shares_crore_then)} crore shares.`,draw(w,e){const l=e+60,g=4,a=Math.min(34,(w-e-l-6*g)/7),yy=[4,4+a+22],n=Math.ceil(ix),rows=Math.ceil(n/7);let s='';const sq=(x,y,f)=>`<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${(a*f).toFixed(1)}" height="${a.toFixed(1)}" rx="2" style="fill:var(--mkt)"/>`;
      s+=T(e,yy[0]+a/2+5,'2018','n')+sq(l,yy[0],1)+T(l+a+10,yy[0]+a/2+6,`${N0(z.shares_crore_then)} crore shares`,'v num')+T(e,yy[1]+a/2+5,'Now','n');
      for(let i=0;i<n;i++)s+=sq(l+(i%7)*(a+g),yy[1]+Math.floor(i/7)*(a+g),Math.min(1,ix-i));
      const y2=yy[1]+(rows-1)*(a+g);s+=T(l,y2+a+22,`${N0(z.shares_crore_now)} crore shares`,'v num');return{h:y2+a+28,svg:s}}});return}
  put('b4',`<span class="wide">Look at the number of shares first. </span>A company can issue many new shares. Each old one is then a smaller slice of it, so one share can stay far below an old high even when the whole company is worth more. ${LATER}a company to show it by, with its number of shares then and now.`);
  frame($('#c-b4'),{label:'The number of shares a company had once and has now: not here yet',cap:'every square would stand for the same number of shares.',draw(w,e){const l=e+60,g=4,a=Math.min(34,(w-e-l-6*g)/7),yy=[4,4+a+22];let s='';const sq=(x,y)=>`<rect x="${(x+.75).toFixed(1)}" y="${(y+.75).toFixed(1)}" width="${(a-1.5).toFixed(1)}" height="${(a-1.5).toFixed(1)}" rx="2" style="fill:none;stroke:var(--ink2);stroke-width:1.5;stroke-dasharray:3 3"/>`;
    s+=T(e,yy[0]+a/2+5,'Then','n')+sq(l,yy[0])+T(l+a+10,yy[0]+a/2+6,'Not here yet','v')+T(e,yy[1]+a/2+5,'Now','n');for(let i=0;i<7;i++)s+=sq(l+i*(a+g),yy[1]);
    return{h:yy[1]+a+8,svg:s}}});
}
function ages(v,L){
  const A=D.ages,E9=D.rule?.since_1999,y=s=>day(s,{y:1}),R=[['Prices, the portfolio, the index',`Close of ${day(v.asOf,{wd:1,y:1})}${v.late?`, ${num(v.late)} trading day${v.late>1?'s':''} late`:''}`],['The shares it holds',`Bought or kept on ${y(L.changed.on)}`],['Company profits',A.quarter?`Quarter to ${y(A.quarter)}`:'Not here just now'],['Results dates',A.results_known?`As announced by ${y(A.results_known)}`:'Not known'],['Foreign money',D.foreign?`By trading day, to ${y(D.foreign.to)}`:'Not here just now'],['The portfolio\u2019s result',`Since ${y(L.start)}`],['The backtest of today\u2019s rule',D.rule.to?`With the 750, from ${mY(D.rule.since)} to ${mY(D.rule.to)}${E9?`; with the shares of the Nifty 500, from ${mY(since9(E9))} to ${mY(E9.to)}`:''}; counted once a week`:'Not here just now'],['Past patterns',`Each says from which year${E9?`, the oldest from ${mY(since9(E9))}`:''}; counted again with every new long file of prices`]];
  put('ageShort',`Prices of ${day(v.asOf)}${v.late?', late':''}. Profits ${A.quarter?'to '+day(A.quarter):'not here just now'}.`);
  $('#age').innerHTML=`<tbody>${R.map(r=>`<tr><th scope="row">${r[0]}</th><td>${r[1]}</td></tr>`).join('')}</tbody>`;
}

/* ================= wire up ================= */
let cur='total_market',V=null;
function render(){
  const L=LISTS[cur];V=look(cur);hero(V,cur,L);if(V.none)return;
  /* the two ways on open the list being read; the young lists have no picture of moves and no table of months there: they open at the top part */
  $('#to-actions').href=toList('actions',cur,LISTS[cur].sys?'tonight':'moves');put('toActions',LISTS[cur].sys?'<span class="wide">What the rules would change, on Actions</span><span class="slim">Actions: the plan</span>':'<span class="wide">How the best 20 places changed, on Actions</span><span class="slim">Actions: the best 20 places</span>');$('#to-trades').hidden=!!LISTS[cur].sys;/* Portfolio lists the purchases and sales of the Total Market alone */$('#to-trades').href=toList('portfolio',cur,'trades');$('#to-portfolio').href=toList('portfolio',cur,LISTS[cur].sys?'result':'months');
  results(V,cur,L);know(cur,L);steps(V,cur,L);next(V,cur,L);beads(V,cur,L);rows(cur,L);dates(V,cur,L);back(cur,L);leaders(cur,L);where50(cur);market(V,cur,L);fall(V,cur,L);longRun(V,cur,L);ages(V,L);
}
/* the list the address names, by the word every page writes (total, nifty1000, small), by the older ones or by today's site's (?sys=); else the one chosen last, on any page */
listFirst();
const P0=new URLSearchParams(location.search),named=q=>KEYS.find(k=>q&&(LISTS[k].word===q||k===q||LISTS[k].sys===q||q==={total_market:'tm',nifty_1000:'n1000',nifty_500:'n500'}[k]));
{const k=named(P0.get('list'))||named(P0.get('sys'))||named(store.get('list'));if(k){cur=k;$(`input[name=list][value=${k}]`).checked=true}}
/* what is folded on the phone stands open on a larger screen. One heading, two places: above the fall on the phone, under it on the computer */
const wideNow=folds(w=>$(w?'#slot-wide':'#slot-phone').append($('#fall-words')));
holds('.fall,#res,#know,#rows,#c-usual,#c-ways,.hero>div');
wideNow();render();header();
$$('input[name=list]').forEach(i=>i.addEventListener('change',()=>{cur=i.value;listKeep(listAsked(cur));beadAt=null;change(render,`Now showing the ${LISTS[cur].mid||LISTS[cur].name} portfolio`)}));
$$('input[name=ask]').forEach(i=>i.addEventListener('change',()=>{ask=i.value;beads(V,cur,LISTS[cur],true);$('#say').textContent=ask==='sell'?'The picture shows how easy each share is to sell':'The picture shows how each share did'}));
$$('input[name=where]').forEach(i=>i.addEventListener('change',()=>{parted=i.value;where50(cur);$('#say').textContent=parted==='sizes'?'The table shows the strongest shares by index':'The table shows the strongest shares by sector'}));
['pointerover','pointerdown'].forEach(n=>$('#where-t').addEventListener(n,e=>$('#where-t')._say?.(e.target.closest('td'))));$('#where-t').addEventListener('pointerleave',e=>e.pointerType==='mouse'&&$('#where-t')._say?.());
$$('input[name=order]').forEach(i=>i.addEventListener('change',()=>{order=i.value;rows(cur,LISTS[cur],true);$('#say').textContent=order==='room'?'Rows in order of least room':'Rows in order of the change this month'}));
$('#all20').addEventListener('click',e=>{all20=!all20;const b=e.currentTarget,t=b.getBoundingClientRect().top,row1=()=>$('#rows .row[data-s]').getBoundingClientRect().top,r0=row1();if(!all20&&order!=='room'){order='room';$('input[name=order][value=room]').checked=true}rows(cur,LISTS[cur]);/* opened, the choice of order appears above the rows: the rows stay where they were. Shut, the button does */quiet=performance.now()+300;scrollBy({top:all20?row1()-r0:b.getBoundingClientRect().top-t,behavior:'instant'})});
phone.addEventListener('change',()=>{wideNow();render()});
document.addEventListener('click',e=>{const a=e.target.closest('a[href="#ages"]');if(a)$('#ages').open=true});
slimBar();tabs([['market','.deep']]);
