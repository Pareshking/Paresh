/* THE SENTENCES. Every one with a figure is filled from DATA.F and says the opposite when the figures turn. say() runs again when the reader takes the other set of rules */
const D=DATA,F=D.F,OR='var(--yours)',BL='var(--mkt)',INK='var(--ink)',I2='var(--ink2)';
let OLD=false; // false: the rules from January 2027; true: those until December 2026
const NM=['rules from January 2027','rules until December 2026','Nifty 500'],SH=['from January 2027','until December 2026','Nifty 500'];
const ms=s=>Date.UTC(+s.slice(0,4),+s.slice(5,7)-1,+(s.slice(8,10)||1)),T0=ms('1999-06-30'),T1=ms('2026-11-30');
const mon=s=>MON[+s.slice(5,7)-1].slice(0,3)+'\u00a0'+s.slice(0,4),monL=s=>MON[+s.slice(5,7)-1]+'\u00a0'+s.slice(0,4);
const f1=v=>(v<0?'-':'')+(Math.round(Math.abs(v)*10+1e-7)/10).toFixed(1),neg=(v,p=1)=>(v<0?'\u2212':'')+Math.abs(v).toFixed(p)+'%',pc=(v,p=1)=>sg(v,p),p0=v=>Math.abs(v).toFixed(0)+'%',mn=v=>(v<0?'\u2212':'')+Math.abs(v).toFixed(1);
const inr=n=>'\u20B9'+Math.round(n).toLocaleString('en-IN'),big=v=>v>=100?'+'+Math.round(v).toLocaleString('en-IN')+'%':pc(v);
const crore=v=>'\u20B9'+v+' crore',lakh=v=>'\u20B9'+v+' lakh';
/* a loss in a word, where a word fits */
const share=v=>{const a=Math.abs(v);return a>=64&&a<=69?'two thirds':a>=31&&a<=35?'a third':a>=48&&a<=52?'half':a>=24&&a<=27?'a quarter':a.toFixed(0)+'%'};
const than=(a,b,t=.75)=>a-b>t?1:b-a>t?-1:0;
const NN='Nifty\u00a0500';
function say(){
  const P=OLD?F.old:F.jan,f=F.fall,R=OLD?'the old rule':'the rule',lead=P[0][0]-P[0][1],l3=P[2][0]-P[2][1];
  put('kick',`<b>Backtest</b><span class="wide"> 20 shares of the ${NN}, picked once a month by rule. Before tax, without dividends.</span><span class="slim">20 shares, picked once a month by rule</span>`);
  $('#h1').innerHTML=`<span>${lead>3?'Far ahead':lead>.75?'A little ahead':lead<-.75?'Behind the index':'Level with the index'} <em class="paper">on paper</em> since 1999.</span> <span>The last three years: ${Math.abs(l3)<15?'too close to call':l3>0?'ahead as well':'behind'}.</span>`;
  put('intro',`<b>Nobody held it:</b> worked out afterwards, on past prices. ${OLD?'These rules were settled while this history was on the screen, which flatters the result.':'The selling rule was picked on this same history, which flatters the result.'}`);
  $('#pairs').innerHTML=`<caption>What it would have made, % a year</caption><thead><tr><td></td><th scope="col"><i class="key yours"></i>The rule</th><th scope="col"><i class="key mkt"></i>${NN}</th></tr></thead><tbody>`+[['Since July 1999','27 years'],['Since <span class="wide">January</span><span class="slim">Jan</span> 2000','without the first half-year'],['<span class="wide">The last</span><span class="slim">Last</span> three years','to November 2026']].map(([a,b],i)=>`<tr><th scope="row">${a}<small>${b}</small></th><td><b>${f1(P[i][0])}%</b><i style="--v:${P[i][0]/30}"></i></td><td><b>${f1(P[i][1])}%</b><i class="m" style="--v:${P[i][1]/30}"></i></td></tr>`).join('')+'</tbody>';
  const s=AFTER?F.sum[1]:F.sum[0];
  put('lakh',OLD?`<b>₹1 lakh would have become ${AFTER?NA:crore(F.sum[2][0])}${AFTER?'':', in the index '+lakh(F.sum[0][1])}</b>${AFTER?' (not counted after tax for the old rule)':''}, for someone who added nothing, took nothing out and never stopped for 27 years.`:`<b>₹1 lakh would have become ${crore(s[0])}, in the index ${lakh(s[1])},</b> ${AFTER?'after tax, ':''}for someone who added nothing, took nothing out and never stopped for 27 years.`);
  put('fresh',`<b>The page before this one said ${f1(F.fresh[0])}%.</b> Here the same rule from the end of 2009 makes ${f1(F.fresh[1])}% a year: a share locked at its price limit now waits.`);
  /* the fall */
  const dp=OLD?f.old:f.jan,own=D.own,wh=OLD?monL(f.oldd[2]):'January 2005';
  put('fall-h',`Once it lost ${share(dp)}. It was back at that high after ${OLD?Math.round((ms(f.oldd[2])-ms(f.oldd[0]))/864e5/30.44):f.months} months.`);
  put('fall-1',`It lost ${p0(dp)} from March 2000 to September 2001, and was whole again in ${wh}. The ${NN} lost ${p0(f.n)}.`);
  put('often',`It fell by 20% or more <b>${num(f.count[0])} times</b>, the ${NN} <b>${num(f.count[1])} times</b>. ${OLD?`The last fall took ${p0(f.oldlast)}; on 30 November 2026 it stood ${p0(f.oldnow)} below its high.`:`The last fall took ${p0(f.last)}, from September 2024 to March 2026; after ${f.lastm} months it was whole again.`}`);
  put('worst',`${monL(F.worst[0])} alone took <b>${inr(-F.worst[1]*1000)}</b> of every ₹1 lakh. ${cap(num(F.run.months))} losing months in a row, ${MON[+F.run.from.slice(5)-1]} to ${monL(F.run.to)}, took <b>${inr(-F.run.sum*1000)}</b>.`);
  put('otherdays',`<b>Bought on other days of the month,</b> the same rule fell between ${p0(f.days[0])} and ${p0(f.days[1])}. So ${p0(f.jan)} and ${p0(f.n)} do not say who fell less.`);
  const c=D.nine.map(r=>r[3]-r[4]),less=c.filter(v=>v>1.1).length,more=D.nine.filter((r,i)=>c[i]<-1.1);
  put('nine-s',`When the index fell it lost less in ${num(less)} of nine, about as much in ${num(9-less-more.length)}, clearly more in ${num(more.length)}: ${and(more.map(r=>NINE[r[1]]))}.`);
  put('own-h',`The rule’s own ${num(own.length)} falls of 20% or more`);
  put('own-f','The falls that began in March 2000, February 2020 and September 2024 are dated by daily closes, the others by week ends.');
  put('guide37',`Each fall runs from the index’s own high to its own low, which favours the rule. The 37% of the Guide belongs to another list and a shorter time: shares of the Nifty Total Market since October 2021.`);
  const cb=D.lists.filter(r=>r[1]>=20),mx=D.lists.reduce((a,b)=>b[1]>a[1]?b:a);
  put('cash-s',cb.length?'No signal takes it out. Cash came twice, and late.':'No. It was never a fifth in cash.');
  put('cash-1',`When too few shares pass the filters, the money waits in cash. At ${cb.length} of ${D.lists.length} month ends that was 20% or more, at most ${p0(mx[1])} in ${monL(mx[0])}. By the end of September 2008 two fifths were already lost; in March 2020 the whole fall came first.`);
  put('cash-2','From the end of September 2008 to the end of 2009 it was level with the index: +40.0% and +41.5%.');
  /* the years */
  const k=OLD?3:2,wy=D.years.filter(y=>y[0]!==1999&&y[0]!==2026),bad=wy.filter(y=>y[k]<y[4]-.05),w=wy.reduce((a,b)=>b[k]-b[4]<a[k]-a[4]?b:a),lb=bad.at(-1),loss=j=>D.years.filter(y=>y[j]<0).length;
  put('years-h',bad.length?`In ${bad.length} of ${wy.length} whole years the ${NN} did better, last in ${lb[0]}.`:`In none of ${wy.length} whole years did the ${NN} do better.`);
  put('years-1',`${bad.length?`The widest gap was in ${w[0]}: ${neg(w[k])} against ${neg(w[4])}. ${lb===w?'':`In ${lb[0]} it was ${neg(lb[k])} against ${pc(lb[4])}. `}`:''}The rule lost money in ${loss(k)} years, the ${NN} in ${loss(4)}.`);
  put('months-s',`The rule did better in ${F.ahead.all[0]} of ${F.ahead.all[1]} months, in ${F.ahead.last_36[0]} of the last 36.`);
  put('months-1','One square is one month: orange where the rule did better, blue where the index did. The larger, the wider the gap.');
  /* still */
  const Q=D.waits[+OLD],q=Q.at(-1),longest=Q.reduce((a,b)=>b[2]>a[2]?b:a),fresh=q[1]>='2025-11-30',J=F.jan[2];
  put('still-h',fresh?`Nobody can tell yet. For ${q[2]} months the lead did not grow.`:'Nobody can tell from three years.');
  put('still-1',fresh?`From ${monL(q[0])} to ${monL(q[1])} the rule gained nothing more on the index; at the worst ${share(q[3])} of the lead was gone${OLD?'':', in November 2025'}.`:`The last wait of more than a year ended in ${monL(q[1])}.`);
  put('still-2',`It has happened before: ${num(Q.length)} waits of more than a year, this one included. The longest ran from ${monL(longest[0])} to ${monL(longest[1])}.`);
  put('still-3',`<b>Three years are too short.</b> They leave about 15 points a year either way: ${f1(J[0])}% a year, with the rules until December 2026 ${f1(F.old[2][0])}%, the ${NN} ${f1(J[1])}%.`);
  const t=F.times,g=F.gave;
  put('few',`At the end it stood at <b>${Math.round(t.all)} times</b> the index. Without the ${num(30)} best months of ${F.ahead.all[1]} it would be ${f1(t.without_30_best_months_of_lead)} times; without the 30 worst, ${Math.round(t.without_30_worst)}.`);
  put('gave',`Leaving for the index whenever the last twelve months were behind it: <b>${f1(g.gave_up)}% a year</b> since ${monL(g.from)}. Who stayed: ${f1(g.stayed)}%, the index ${f1(g.nifty500)}%. ${g.stayed>g.gave_up?'Staying paid only because the lead went on.':'Leaving paid.'}`);
  put('near-s','In months that began with the index near its record. Since 2010 the difference is too small to tell.');
  put('near-1','In months that began with the Nifty 500 within 10% of its record, the rule did better by 1.7 points on average. When it began further below, they were level. Since 2010: 1.1 against 0.6 points.');
  const h1=F.bl['first half'],h2=F.bl['second half'];
  put('halves-s',`Before March 2013 ${f1(h1[0])}% a year, the index ${f1(h1[1])}%. Since then ${f1(h2[0])}% and ${f1(h2[1])}%.`);
  const y25=D.years.find(y=>y[0]===2025);
  put('two-years',`Two years, two answers. 2025: ${neg(y25[2])} against ${pc(y25[4])}. The twelve months to November 2026: +32.4%, with the old rules +24.4%, against +1.9%.`);
  /* a bad start */
  const S=F.st;
  put('start-h',`The worst start waited ${S.long[0]} months. In the index, ${S.long[1]}.`);
  put('start-1',`Of ${S.n} possible start months, ${S.late[0]} still stood below their start more than a year later; for the ${NN} ${S.late[1]}.`);
  put('roll-s',`After three years ${S.loss[1][0]} of ${S.loss[1][2]} starts stood at a loss, the worst at ${p0(S.worst[1])} a year. The starts overlap.`);
  put('roll-1',`Only about 27, nine and five spans stand apart. After five years no start stood at a loss; the weakest made ${f1(S.worst[2])}% a year. ${S.behind} of ${S.n} starts were still behind the ${NN} more than a year later.`);
  /* luck */
  const L=D.luck;
  put('luck-1',`About ten thousand is how many we have tried on past prices. So compare ${f1(F.jan[0][0])}% a year with the luckiest of 1,000 random picks, ${f1(L.filters.best)}%, not with the usual one.`);
  put('luck-2',`The rule was put together on the years since 2010. The ten before were opened only in December 2026: ${f1(F.open10[0])}% a year, the ${NN} ${f1(F.open10[1])}%, all its shares held equally ${f1(F.open10[2])}%. Since then they are no clean test any more.`);
  /* myself */
  const o=F.ord;
  put('self-h',`About ${o.year} orders a year. ${o.lost>o.busy/2?'The fall comes first, the orders follow.':'Usually '+o.mid+' a month.'}`);
  put('self-1',`Usually ${o.mid} a month. In ${o.busy} months it was 20 or more, and ${o.lost} of those lost money: on average ${o.avg[0]}%, the index ${o.avg[1]}%.`);
  put('tax-h',`After tax ${f1(F.tax[0])}% a year would have been left, of the index ${f1(F.tax[2])}%.`);
  put('tax-1',`Today’s tax rates in every year; the rule pays each year, the index buyer once, at the end. Since 2010 after tax: ${f1(F.tax10[0])}% and ${f1(F.tax10[1])}%. If a sale and its purchase had cost 1.0% instead of 0.3% since then: about ${num(Math.round(F.costs[0]-F.costs[1]))} points a year less, before tax.`);
  const m=F.m30;
  put('m30-h',`NSE’s own Momentum 30 made ${f1(m[0][0])}% a year since August 2020, the ${NN} ${f1(m[0][1])}%.`);
  put('m30-1',`In the last three years ${f1(m[1][0])}% against ${f1(m[1][1])}%. The Nifty200 Momentum 30 is the nearest index a fund follows. ${than(m[0][0],m[0][1])<1?'A ready-made list of strong shares was level with the market.':'It was ahead of the market.'}`);
  put('lock-s',`Mostly. Of ${o.all.toLocaleString('en-IN')} orders ${o.wait[0]} purchases and ${o.wait[1]} sales had to wait for a share locked at its daily limit.`);
  const lk=D.locked,cx=D.case.reduce((a,b)=>b[4]>a[4]?b:a);
  put('lock-1',`The longest wait: ${cx[1]} in ${cx[3].slice(0,4)}, ${cx[4]} trading days. The whole purchase lost ${f1(-cx[5])}%; that is not the cost of the wait.`);
  put('lock-2',`As if nothing were ever locked, ${f1(lk[0].a_year)}% a year instead of ${f1(lk[1].a_year)}%. If only shares stuck at one price all day had to wait, ${f1(lk[2].a_year)}%.`);
  put('yard-s',`With dividends on both sides, since 2010: ${f1(F.div[0])}% a year, the index ${f1(F.div[1])}%.`);
  put('yard-1',`Every share of the list held equally made ${f1(F.eq[0])}% a year since 1999, ${f1(F.eq[1])}% since 2010. The first fund on the ${NN} made ${f1(F.fund[0])}% a year from September 2019, after its fee; the index with dividends ${f1(F.fund[1])}%.`);
  /* purchases */
  const b=F.buys,won=Math.round(b.won/b.n*100);
  put('buys-h',`${won>52?'Yes, a few more than half.':won<40?'No, fewer than half.':'No, about half.'} The best tenth gave nearly all the gain.`);
  put('buys-1',`${won} of 100 made money; the middle one ${b.mid<0?'lost':'made'} ${f1(Math.abs(b.mid))}%. The average winner made ${Math.round(b.win)}%, the average loser lost ${Math.round(-b.loss)}%.`);
  put('buys-2',`<b>Without the ten best purchases ${f1(b.wo[0])}% a year would remain, without the ten worst ${f1(b.wo[1])}%.</b> Nobody could know beforehand which ones.`);
  put('all-s',`${b.n.toLocaleString('en-IN')} sold, ${b.held} still held. Also the sales that proved most wrong, and most right.`);
  const by=F.by;
  put('groups-s',`Place alone closed ${by['place alone']} of ${by.all.toLocaleString('en-IN')}, 20% below the high ${by['20% below the high']}, both ${by.both}, the 200-day average ${by['200-day average']}; ${by['left the index']} left the index.`);
  put('groups-1',`Groups of 30 or more, of the ${b.n.toLocaleString('en-IN')} purchases sold again; before costs and tax. The rule says how a purchase ended, not why it won or lost.`);
  const [a1,a2]=D.sell;
  put('sell-1',`Until February 2013 the shares bought instead rose ${f1(a1[3])}% in three months, the ones sold ${f1(a1[2])}%. Since then ${f1(a2[3])}% and ${f1(a2[2])}%.`);
  put('sell-2',`Sold by the rule, the same purchases would have made ${f1(F.jan[0][0])}% a year; sold at random usually ${f1(L.sales.middle)}%.`);
  put('list-s',`Any of ${D.lists.length} month ends. ${F.diff} different shares were bought in all.`);
  /* before you change a rule */
  const ch=F.ch,rt=ch.rest[0]/ch.rest[1];
  put('chg-h',`The ten changes that looked best before 2010 ${ch.ten/10>rt+.2?'did better than most afterwards.':'did no better afterwards.'}`);
  put('chg-1',`Since 2010, ${num(ch.ten)} of the ten were ahead of the rule; of the other ${ch.rest[1]}, ${ch.rest[0]} were. The twenty that looked worst stayed among the worst.`);
  put('tries-s',`${ch.n} single changes: ${ch.worse} were worse, ${ch.cannot} cannot be told apart, ${ch.pass||'none'} passed.`);
  put('ruleq',OLD?'The rule until December 2026, in words':'The rule, in words');
  put('rest-s','At most 5% in a share when bought, 40% in a sector. No smallest size of trading.');
}
const NINE={'2000-02-21':'2000-01','2006-05-10':'2006','2008-01-04':'2008','2010-11-05':'2011','2015-03-03':'2015-16','2018-01-23':'2018-19','2020-01-17':'2020','2021-10-18':'2022','2024-09-26':'2024-25'};
let AFTER=false; // the long line before or after tax

/* THE PICTURES. A day once held stays held in every picture below: tf() is the theme's frame() for a picture with dates */
const W=D.w.length,P=()=>phone.matches,WD0=D.w.map(ms),NAR=700;
const lin=(a,b,c,d)=>v=>c+(v-a)/(b-a)*(d-c),clampf=(a,v,b)=>Math.max(a,Math.min(b,v));
const hal=(w=4)=>`style="${HALO(w)}"`,who=i=>P()?['from Jan 2027','until Dec 2026','Nifty 500'][i]:NM[i],me=()=>OLD?1:0;
/* names pushed apart so that none lies on another */
const spread=(ys,gap)=>{const o=ys.map((y,i)=>[y,i]).sort((a,b)=>a[0]-b[0]);for(let k=0;k<40;k++)for(let i=1;i<o.length;i++){const q=gap-(o[i][0]-o[i-1][0]);if(q>0){o[i][0]+=q/2;o[i-1][0]-=q/2}}const r=[];o.forEach(([y,i])=>r[i]=y);return r};
/* worked out afterwards: a faint thread under regular dashes, so the dashes keep time even where the line is ragged */
const dashed=(pts,thin)=>`<path class="orange under0" d="${pathOf(pts)}"/><g mask="url(#${thin?'dots':'dash'})"><path class="orange${thin?' old':''}" d="${pathOf(pts)}"/></g>`;
const solid=(pts,s='')=>`<path class="blue" ${s} d="${pathOf(pts)}"/>`;
let sid=0;const stripe=()=>{const id='st'+(++sid);return[`url(#${id})`,`<defs><pattern id="${id}" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(28)"><rect width="7" height="7" style="fill:color-mix(in srgb,var(--yours) 45%,var(--bg))"/><rect width="4.4" height="7" style="fill:var(--yours)"/></pattern></defs>`]};
const R=(x,y,w,h,c,more='')=>`<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${Math.max(0,w).toFixed(1)}" height="${Math.max(0,h).toFixed(1)}" style="fill:${c}" ${more}/>`;
const yearsAt=(X,y,step,from=2000)=>{let s='';for(let v=from;v<2027;v+=step)s+=T(X(ms(v+'-01-01')),y,v,'','middle');return s};
/* ---------- the held day ---------- */
let HELD=null;const timed=[];
const weekAt=d=>{let a=0,b=W-1;while(a<b){const m=(a+b+1)>>1;D.w[m]<=d?a=m:b=m-1}return a};
function hold(d){HELD=d;requestAnimationFrame(()=>timed.forEach(t=>t()));$$('#holdrow button[data-d]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.d===d));const l=$('#letgo');if(l){l.classList.toggle('off',!d);$('#heldday').textContent=d?day(d,{y:1}):''}}
function tf(sel,o){const host=$(sel),base=o.rest;let g=null;
  const idx=()=>HELD?clampf(0,o.at(HELD),o.n-1):-1,mark=()=>{const k=$('.kept',host);if(k&&g)k.innerHTML=HELD?g.cur(idx()):''};
  const o2={...o,rest:null,painted(svg,q){g=q;const e=document.createElementNS(NS,'g');e.setAttribute('class','kept');svg.append(e);mark()}};
  Object.defineProperty(o2,'rest',{get:()=>HELD?o.tip(idx()):base||o.tip(o.n-1)});
  frame(host,o2);const r=$('.scrub',host),own=()=>hold(o.day(+r.value));
  r.addEventListener('pointerup',own);r.addEventListener('pointerdown',()=>requestAnimationFrame(own));r.addEventListener('keyup',e=>e.key==='Escape'?hold(null):/Arrow|Home|End|Page/.test(e.key)&&own());
  if(host._t)timed.splice(timed.indexOf(host._t),1);host._t=()=>{mark();if(!$('.plot',host).classList.contains('live'))r.dispatchEvent(new Event('blur'))};timed.push(host._t)}
$('#holdrow').innerHTML=`<p><b>Hold a day:</b> touch the line or take one of these; every picture below marks it.</p><div class="hb">${[['2000-03-07','March 2000'],['2008-10-31','October 2008'],['2020-03-24','March 2020']].map(([d,t])=>`<button type="button" data-d="${d}" aria-pressed="false">${t}</button>`).join('')}<button type="button" id="letgo" class="off">Let go of <span id="heldday"></span></button></div>`;
$('#holdrow').addEventListener('click',e=>{const b=e.target.closest('button');if(b)hold(b.id==='letgo'||b.dataset.d===HELD?null:b.dataset.d)});

/* ============ the long line ============ */
let first=true;
const yearly=(v,i)=>{const y=(WD0[i]-T0)/864e5/365.25;return y>1?pc((Math.pow(v/100,1/y)-1)*100)+' a year':pc(v-100)};
function theLine(){
  const S=AFTER?D.tax:D.line,o=[me(),1-me(),2],L=o.map(k=>S[k]),A3=AFTER?F.tax:[F.jan[0][0],F.old[0][0],F.jan[0][1]],END=o.map(k=>f1(A3[k])+'%'),host=$('#c-line'),i3=weekAt('2023-12-01'),o3=OLD?[F.old[2][0],F.jan[2][0],F.jan[2][1]]:[F.jan[2][0],F.old[2][0],F.jan[2][1]];
  tf('#c-line',{n:W,day:i=>D.w[i],at:weekAt,read:'Read the long line week by week',label:(AFTER?'After tax. ':'')+'Growth of the same sum since July 1999: '+o.map(k=>NM[k]).join(', ')+'. The last three years enlarged',
    tip:i=>({h:(P()?'July 1999 to ':'From July 1999 to ')+day(D.w[i],{y:1}),r:[[OR,yearly(L[0][i],i),who(o[0]),'dash'],[OR,yearly(L[1][i],i),who(o[1]),'dash thin'],[BL,yearly(L[2][i],i),'Nifty 500','thin']]}),
    how:'each line across is ten times the one below: equal steps are equal percentages.<span class="wide"> Before July 2000 the whole change stands above.</span>',
    table:{head:['% a year','The rule','The other set','Nifty 500'],rows:[...['Since July 1999','Since January 2000','The last three years'].map((t,i)=>[t+', before tax',f1((OLD?F.old:F.jan)[i][0]),f1((OLD?F.jan:F.old)[i][0]),f1(F.jan[i][1])]),['Since July 1999, after tax',f1(F.tax[me()]),f1(F.tax[1-me()]),f1(F.tax[2])]]},
    draw(w){
      const p=w<NAR,box=w<1180,g=p?16:Math.max(parseFloat(getComputedStyle($('.wrap')).paddingLeft),(w-1440)/2+88),x0=p?40:g+66,x1=w-(p?50:g+176),two=!p&&(w-2*g-242)*.383<390,three=p||w<900,br=three?66:two?58:40,top=br+(p?14:22),H0=p?clampf(286,innerHeight-520,350):clampf(400,innerHeight-430,560),bot=H0-28;
      const X=lin(T0,T1,x0,x1),lo=Math.log10(38),hi=Math.log10(110000),Y=v=>bot-(Math.log10(v)-lo)/(hi-lo)*(bot-top),xi=i=>X(WD0[i]),pts=a=>a.map((v,i)=>[xi(i),Y(v)]),A=L.map(pts);
      let s=`<defs><linearGradient id="gold" x1="0" x2="0" y1="0" y2="1"><stop offset="0" style="stop-color:var(--yours);stop-opacity:.42"/><stop offset="1" style="stop-color:var(--yours);stop-opacity:.05"/></linearGradient></defs>`;
      /* two brackets: which years the rules saw, which they did not */
      const a0=X(ms('2000-01-01')),a1=X(ms('2009-12-31')),brk=(a,b,l,end)=>{l.forEach((t,i)=>s+=T(end?b:a+(p?2:6),(p?14:16)+i*18,t,'st',end?'end':'start'));s+=`<path d="M${a+1} ${br+7}V${br}H${b-1}V${br+7}" style="fill:none;stroke:var(--ink2);stroke-width:1.25"/>`};
      const o10=f1(OLD?F.open10o:F.open10[0]),n10=f1(F.open10[1]);
      if(three){brk(a0,a1,['opened only in','Dec 2026: '+o10+'%,','index '+n10+'%']);brk(a1+2,x1,['the rules were put','together on','these years'],w<350)}
      else{brk(a0,a1,two?['opened only in December 2026:',o10+'%, the index '+n10+'%']:['opened only in December 2026: '+o10+'%, the index '+n10+'%']);brk(a1+2,x1,['the rules were put together on these years'])}
      [[100,'1'],[1000,'10'],[10000,'100']].forEach(([v,t])=>{s+=H(0,w,Y(v))+T(p?16:g,Y(v)-6,p?t+(v===100?'':'×'):v===100?'the start':t+' times')});
      const u0=X(ms('2000-03-07')),u1=X(ms('2005-01-03')),z0=X(ms('2023-11-30'));
      s+=R(u0,br+8,u1-u0,bot-br-8,'var(--soft)');
      s+=`<path d="${pathOf(A[0])}L${A[2].slice().reverse().map(q=>q[0].toFixed(1)+' '+q[1].toFixed(1)).join('L')}Z" style="fill:url(#gold)"/>`+H(0,w,bot,'base')+yearsAt(X,bot+20,p?10:5,p?2010:2005)+T(x0-(p?16:24),bot+20,'July 1999');
      s+=`<g class="${first?'draw':''}">`+solid(A[2])+dashed(A[1],1)+dashed(A[0])+'</g>';
      const ly=spread(A.map(q=>q.at(-1)[1]),p?20:44);
      A.forEach((q,k)=>{const x=x1+(p?5:12),y=ly[k];s+=p?T(x,y+5,END[k],k<2?'oy':'bm'):T(x,y+2,END[k],'big1')+T(x+72,y+2,'a year',k<2?'oy':'bm')+T(x,y+20,NM[o[k]])});
      if(!AFTER){const lost=share(OLD?F.fall.old:F.fall.jan);if(p)s+=T(u0+5,bot-26,'lost '+lost+',','st','start',hal())+T(u0+5,bot-9,'whole in 2005','st','start',hal());else s+=T(u0+10,br+30,'Lost '+lost+',','st')+T(u0+10,br+49,OLD?'whole in late 2004':'whole in 2005','st')+T(x0,bot-27,'The first six months','st')+T(x0,bot-9,'alone made '+f1(F.six[0])+'%')}
      /* the last three years, enlarged */
      const bx=[box?g:X(ms('2011-04-01')),box?w-g:X(ms('2023-02-15'))],bh=p?112:box?140:clampf(100,bot-Y(L[2][weekAt('2012-01-01')])-14,146),by=box?H0+18:bot-bh-8,bb=by+bh,lx0=bx[0]+(p?12:16),lx1=bx[1]-(p?152:214);
      const zt=Math.min(...A[0].slice(i3).map(q=>q[1]))-8,zb=Math.max(...A[2].slice(i3).map(q=>q[1]))+8;
      s+=box?`<path class="open1" d="M${z0} ${bot}L${bx[0]} ${by}M${x1} ${bot}L${bx[1]} ${by}"/><rect class="open1" x="${z0}" y="${zt}" width="${x1-z0}" height="${bot-zt}"/>`:`<path class="open1" d="M${z0} ${zb}L${bx[1]} ${by}M${z0} ${bot-6}L${bx[1]} ${bb}"/><rect class="open1" x="${z0}" y="${zt}" width="${x1-z0}" height="${bot-6-zt}"/>`;
      s+=`<rect x="${bx[0]}" y="${by}" width="${bx[1]-bx[0]}" height="${bh}" rx="6" style="fill:var(--bg);stroke:var(--ink2);stroke-width:1.25"/>`+T(lx0,by+20,p?'The last three years':'The last three years, enlarged','st');
      if(AFTER)s+=T(lx0,by+44,p?'Not counted after tax: tax paid in April':'Not counted after tax: the tax paid in April 2024')+T(lx0,by+63,p?'2024 belongs to earlier gains.':'belongs to gains made before these three years.');
      else{const LX=lin(ms('2023-11-30'),T1,lx0,lx1),Z=L.map(q=>q.slice(i3).map((v,i)=>[LX(WD0[i+i3]),v/q[i3]])),mm=Z.flat().map(q=>Math.log(q[1])),a=Math.min(...mm),b=Math.max(...mm),LY=v=>bb-10-(Math.log(v)-a)/(b-a)*(bh-42);
        s+=H(lx0,lx1,LY(1));[2,1,0].forEach(k=>{const q=Z[k].map(([x,v])=>[x,LY(v)]);s+=k===2?solid(q):dashed(q,k)});
        const e=spread(Z.map(q=>LY(q.at(-1)[1])),p?21:24);o3.forEach((v,k)=>{const y=clampf(by+18,e[k]+6,bb-8);s+=T(lx1+8,y,f1(v)+'%'+(p?'':' a year'),k<2?'oy':'bm')+T(lx1+(p?52:92),y,k===2?'Nifty 500':p?['from Jan 2027','until Dec 2026'][o[k]]:['rules from 2027','rules until 2026'][o[k]])})}
      return{h:box?bb+6:H0,svg:s+'<g class="cur"></g>',x:xi,top:br+8,bot,cur:i=>VL(xi(i),br+8,bot)+[2,1,0].map(k=>tip(xi(i),Y(L[k][i]),k<2?OR:BL)).join('')}}});
  first=false;
  const sw=el('div','taxsw');sw.innerHTML=`<fieldset class="seg"><legend class="vh">Before or after tax</legend><label><input type="radio" name="tax" value="0"${AFTER?'':' checked'}><span>Before tax</span></label><label><input type="radio" name="tax" value="1"${AFTER?' checked':''}><span>After tax</span></label></fieldset>`;host.append(sw);
  sw.addEventListener('change',e=>{AFTER=e.target.value==='1';change(()=>{theLine();say()},AFTER?'Now showing after tax':'Now showing before tax');host.querySelector('.taxsw input:checked').focus({preventScroll:true})});
}
$('#totax').addEventListener('click',()=>{if(!AFTER){AFTER=true;theLine();say()}});

/* ============ pairs of bars: the rule above, what it is set against below ============ */
function pairs(id,rows,o){
  frame($(id),{label:o.label,how:o.how,cap:o.cap,draw(w,g){const p=w<440,lw=p?0:o.lw||170,min=o.min||0,x0=g+lw+(min<0?50:0),x1=w-g-(min<0&&o.max<=0?8:54),rh=p?58:o.rh||44,X=lin(min,o.max,x0,x1),[st,df]=stripe();let s=df,y=0;
    rows.forEach(r=>{if(r.length===1){y+=6;s+=T(g,y+16,r[0],'st');y+=26;return}
      const by=y+(p?22:6),c2=o.c2||BL;s+=`<line x1="${X(0)}" x2="${X(0)}" y1="${by-3}" y2="${by+31}" class="base"/>`+(p?T(g,y+15,`<tspan style="fill:var(--ink);font-weight:600">${r[0]}</tspan> ${r[1]}`):T(g,by+11,r[0],'st')+T(g,by+28,r[1]));
      [[r[2],o.c1||st,'oy'],[r[3],c2,o.t2||'bm']].forEach(([v,c,k],j)=>{if(v==null)return;const a=Math.min(X(0),X(v)),b=Math.max(X(0),X(v)),yy=by+j*16;s+=R(a,yy,Math.max(1.5,b-a),12,c,'rx="2"')+T(v<0?a-6:b+6,yy+11,o.un?un(v):pc(v),j?k:o.t1||k,v<0?'end':'start')});y+=rh});
    return{h:y+4,svg:s}}})}
/* marks on one scale: a bar the rule, a diamond the index */
function marks(id,rows,o){
  frame($(id),{label:o.label,how:o.how,draw(w,g){const p=w<440,lw=p?0:180,x0=g+lw+(p?6:0),x1=w-g-(p?22:26),rh=p?72:48,X=lin(o.min||0,o.max,x0,x1);let s='';const hh=8+rows.length*rh;for(let v=o.min||0;v<=o.max;v+=o.step)s+=`<line x1="${X(v)}" x2="${X(v)}" y1="8" y2="${hh}" class="grid"/>`+T(X(v),hh+17,v+'%','','middle');
    rows.forEach((r,k)=>{const cy=8+k*rh+(p?54:29),a=X(r[3]),b=X(r[2]);s+=p?T(g,cy-38,`<tspan style="fill:var(--ink);font-weight:600">${r[0]}</tspan> ${r[1]}`):T(g,cy-3,r[0],'st')+T(g,cy+14,r[1]);
      s+=R(Math.min(a,b),cy-3,Math.abs(b-a),6,'var(--hair)')+`<rect x="${a-5}" y="${cy-5}" width="10" height="10" transform="rotate(45 ${a} ${cy})" style="fill:var(--mkt);stroke:var(--bg);stroke-width:2"/>`+R(b-3.5,cy-10,7,20,OR,'rx="2"');const lx=spread([b,a],38);s+=T(lx[0],cy-14,f1(r[2]),'oy','middle')+T(lx[1],cy-14,f1(r[3]),'bm','middle')});
    return{h:hh+24,svg:s}}})}

/* ============ the falls, with the cash under them on the same years ============ */
const cash=D.lists.map(r=>[r[0],r[1]]),cashAt=(()=>{let m=0;return D.w.map(d=>{while(m+1<cash.length&&cash[m+1][0]<=d)m++;return m})})();
function theFall(){const a=D.depth[me()],b=D.depth[1-me()],n5=D.depth[2],F0=F.fall;
tf('#c-fall',{n:W,day:i=>D.w[i],at:weekAt,read:'Read the depth week by week',label:'How far below the last high, each week since July 1999: the rule and the Nifty 500; under it the money in cash at each month end',
  tip:i=>({h:day(D.w[i],{y:1}),r:[[OR,neg(a[i]),P()?'the rule':who(me()),'dash'],[BL,neg(n5[i]),'Nifty 500','thin'],[INK,OLD?NA:cash[cashAt[i]][1].toFixed(0)+'%','in cash'+(P()?'':' at the last month end')]]}),
  how:`0% is a new high; the deeper, the more was lost since. The lowest close of each week. Under it: money in cash${OLD?', for the rules from January 2027':''}.`,
  table:{head:['Fall','The rule','Nifty 500'],rows:[['Deepest, 2000 to 2001',f1(OLD?F0.old:F0.jan)+'%',f1(F0.n)+'%'],['Falls of 20% or more',String(F0.count[0]),String(F0.count[1])],['Weeks of 100 at 20% or more below the high, rules from January 2027',String(F0.weeks[0]),String(F0.weeks[1])]]},
  draw(w,g){const p=w<NAR,x0=g+(p?0:44),x1=w-g,H1=p?236:310,top=20,X=lin(T0,T1,x0,x1),Y=lin(0,-72,top,H1),ch=p?42:50,cb=H1+ch+30,xi=i=>X(WD0[i]);let s='';
    [0,-20,-40,-60].forEach(v=>s+=H(x0,x1,Y(v),v?'grid':'base')+(p?'':T(x0-8,Y(v)+5,v?neg(v,0):'high','','end')));
    const d0=a.map((v,i)=>[xi(i),Y(v)]),d2=n5.map((v,i)=>[xi(i),Y(v)]);
    s+=`<path d="M${x0} ${Y(0)}L${pathOf(d0).slice(1)}L${x1} ${Y(0)}Z" style="fill:var(--yours);fill-opacity:.26"/>`+solid(d2,'style="stroke-width:1.5"')+dashed(d0).replace('class="orange"','class="orange" style="stroke-width:2.25"');
    if(p)[-20,-40,-60].forEach(v=>s+=T(x1,Y(v)-4,neg(v,0),'','end',hal()));
    const N=(d,v,t,u,an='start',dx=8)=>T(X(ms(d))+dx,Y(v),t,'st',an,hal())+(u?T(X(ms(d))+dx,Y(v)+17,u,'',an,hal()):'');
    s+='<g class="note">'+N('2001-09-17',-66,p0(OLD?F0.old:F0.jan)+' lost',(OLD?'whole in late 2004':'whole in January 2005'))+(p?'':N('2020-03-24',-42,OLD?'2020':p0(F0.since10[0])+' in 2020',OLD?'':'the index '+p0(F0.since10[1]))+N('2026-03-27',OLD?-39:-35,p0(OLD?F0.oldlast:F0.last)+' to March 2026','','end',4))+'</g>';
    s+=T(x0,cb-ch-5,'In cash at each month’s end','st')+H(x0,x1,cb,'base');
    cash.forEach(([d,v])=>{if(v>.5)s+=R(X(ms(d))-1.2,cb-v/100*ch,p?2:3,v/100*ch,INK)});
    const mx=cash.reduce((q,r)=>r[1]>q[1]?r:q);s+=T(X(ms(mx[0]))+9,cb-ch+12,p0(mx[1])+(p?w<350?'':', Oct 2008':' in '+monL(mx[0])),'','start')+(p?T(X(ms('2020-03-31'))-5,cb-26,'47%','','end'):T(X(ms('2020-03-31'))+8,cb-19,'47% in March 2020'));
    return{h:cb+24,svg:s+yearsAt(X,cb+19,p?10:5)+'<g class="cur"></g>',x:xi,top,bot:cb,cur:i=>VL(xi(i),top,cb)+tip(xi(i),Y(n5[i]),BL)+tip(xi(i),Y(a[i]),OR)}}})}
$('#sum').addEventListener('input',e=>{const v=+e.target.value.replace(/\D/g,'').slice(0,12);if(v)e.target.value=v.toLocaleString('en-IN');sum()});
function sum(){const v=+$('#sum').value.replace(/\D/g,''),r=v*(1-(OLD?F.fall.old:F.fall.jan)/100),q=10**Math.max(0,Math.floor(Math.log10(r||1))-1);put('sum',`at the high of March 2000 would have been about <b>${v?inr(Math.round(r/q)*q):NA}</b> at the low.`)}
const span3=(a,b)=>day(a,{y:a.slice(0,4)!==b.slice(0,4)})+' to '+day(b,{y:1});
$('#t-own').innerHTML='<thead><tr>'+['From','Lowest','Whole again','Fall'].map(h=>`<th scope="col">${h}</th>`).join('')+'</tr></thead><tbody>'+D.own.map(r=>`<tr><th scope="row">${mon(r[0])}</th><td>${mon(r[1])}</td><td>${r[2]?mon(r[2]):'not yet'}</td><td><b>${neg(r[3])}</b></td></tr>`).join('')+'</tbody>';
/* two close looks at the cash: the fall first, the cash after it */
frame($('#c-cash'),{label:'Two close looks, 2008 to 2009 and 2020: depth below the last high each week, and the money in cash at each month end',how:'lines: how far below the last high. Dark columns: money in cash at that month’s end, of every ₹100.',
  draw(w,g){const p=w<NAR,gap=p?18:30,col=w-2*g-gap,wa=col*.62,wb=col*.38,top=30,Ht=p?230:250;let s='';
    [['2008-01-01','2009-12-31',g,wa,'2008 and 2009'],['2020-01-01','2020-12-31',g+wa+gap,wb,'2020']].forEach(([a,b,x,ww,t],n)=>{const X=lin(ms(a),ms(b),x,x+ww),Y=lin(0,-70,top,Ht),ix=D.w.map((d,i)=>i).filter(i=>D.w[i]>=a&&D.w[i]<=b);
      s+=T(x,14,t,'st');[0,-20,-40,-60].forEach(v=>s+=H(x,x+ww,Y(v),v?'grid':'base')+(n||!v?'':T(x,Y(v)-4,neg(v,0))));
      const base=Ht+74,ch=58;s+=H(x,x+ww,base,'base');
      cash.filter(c=>c[0]>=a&&c[0]<=b).forEach(([d,v])=>{const cx=X(ms(d)),bw=p?6:10;s+=R(Math.min(cx-bw/2,x+ww-bw),base-Math.max(1,v/100*ch),bw,Math.max(1,v/100*ch),INK);if(v>=40&&!(v<85&&v>60&&(ww/24)<22))s+=T(cx,base-v/100*ch-5,v.toFixed(0),'n','middle')});
      s+=solid(ix.map(i=>[X(WD0[i]),Y(D.depth[2][i])]))+dashed(ix.map(i=>[X(WD0[i]),Y(D.depth[0][i])]));
      (n?[['2020-04-01','Apr'],['2020-10-01','Oct']]:[['2008-07-01','Jul 08'],['2009-01-01','Jan 09'],['2009-07-01','Jul 09']]).forEach(([d,q])=>s+=T(X(ms(d)),base+18,q,'','middle'))});
    return{h:Ht+98,svg:s}}});
pairs('#c-spared',[['Spared'],['October 2008','25% in cash at the start',-14.3,-27.2],['Missed'],['December 2008','70% in cash at the start',0,9.7],['April 2020','47% in cash at the start',4.1,14.5]],{min:-32,max:22,lw:180,label:'What the cash spared and what it missed, whole change in the month: rule and Nifty 500',how:'change in that one month; orange the rule, blue the Nifty 500.'});
pairs('#c-nine',D.nine.map(r=>[NINE[r[1]],span3(r[1],r[2]),r[3],r[4]]),{min:-74,max:0,lw:200,rh:40,label:'Nine falls of the Nifty 500 from its own high to its own low, and the rule over the same days',how:'orange the rule, blue the Nifty 500, over the days in which the Nifty 500 fell.'});

/* ============ the years, the months ============ */
const part=y=>y===1999?', July to December':y===2026?', to November':'';
function theYears(){const k=me()+2,Yr=D.years,beh=y=>y[k]<y[4]-.05&&part(y[0])===''; // a part year is not counted
tf('#c-years',{n:28,day:i=>Yr[i][0]+(Yr[i][0]===2026?'-11-30':'-12-31'),at:d=>+d.slice(0,4)-1999,read:'Read the years one by one',label:'Each calendar year from 1999 to 2026: the rule and the Nifty 500; the years in which the index did better stand on a tinted ground',
  tip:i=>{const y=Yr[i];return{h:y[0]+part(y[0]),r:[[OR,pc(y[k]),P()?'the rule':who(me()),'str'],[BL,pc(y[4]),'Nifty 500','bx'],[OR,pc(y[5-k]),who(1-me()),'dash thin']]}},
  how:'on a tinted ground the Nifty 500 did better. 1999 and 2026 are part years, not counted.',
  table:{head:['Year','The rule','Nifty 500','Gap, points','The other set','Nifty Total Market'],rows:Yr.map(y=>[y[0]+part(y[0]),pc(y[k]),pc(y[4]),OLD?NA:(y[6]<0?'−':'+')+f1(Math.abs(y[6])),pc(y[5-k]),y[7]==null?NA:pc(y[7])])},
  draw(w,g){const p=w<NAR,x0=g+(p?0:44),x1=w-g,h=p?270:320,mx=Math.max(...Yr.map(y=>Math.max(y[k],y[4])))*1.04,Y=lin(mx,-66,12,h),cw=(x1-x0)/28,xc=i=>x0+cw*(i+.5),bw=Math.min(17,Math.max(3,cw*.36)),[st,df]=stripe();let s=df;
    Yr.forEach((y,i)=>{if(beh(y))s+=R(x0+cw*i,6,cw,h-4,BL,'fill-opacity=".17"')});
    [100,50,0,-50].forEach(v=>s+=H(x0,x1,Y(v),v?'grid':'base')+(p?(v?T(x1,Y(v)-4,neg(v,0),'','end',hal()):''):T(x0-8,Y(v)+5,v?neg(v,0):'0','','end')));
    Yr.forEach((y,i)=>{const b=(v,x,c)=>R(x,Math.min(Y(0),Y(v)),bw,Math.max(1,Math.abs(Y(v)-Y(0))),c);s+=b(y[k],xc(i)-bw-.6,cw<14?OR:st)+b(y[4],xc(i)+.6,BL);
      const n=beh(y);if(p?n&&!(beh(Yr[i-1]||[0,0,9,9,0])&&i):n||(y[0]%5===0&&!beh(Yr[i+1])&&!beh(Yr[i-1])))s+=T(xc(i),h+20,p?'’'+String(y[0]).slice(2)+(beh(Yr[i+1]||[0,0,9,9,0])?', ’'+String(y[0]+1).slice(2):''):y[0],n?'st':'','middle')});
    return{h:h+28,svg:s+'<g class="cur"></g>',x:xc,top:6,bot:h+4,cur:i=>`<rect x="${(x0+cw*i).toFixed(1)}" y="6" width="${cw.toFixed(1)}" height="${h-4}" style="fill:none;stroke:var(--ink);stroke-width:1.75"/>`}}})}
const pm=v=>(Math.abs(v)<.05?'':v<0?'−':'+')+f1(Math.abs(v)),mEnd=m=>{const q=D.lists.find(r=>r[0].startsWith(m));return q?q[0]:m+'-28'};
const ORD=Object.fromEntries(D.ord.map(r=>[r[0],r]));
{const M=D.months,at=d=>{const m=d.slice(0,7),i=M.findIndex(r=>r[0]===m);return i<0?0:i};
tf('#c-mgrid',{n:M.length,near:true,day:i=>mEnd(M[i][0]),at,rest:{h:M.length+' months',r:[[OR,String(F.ahead.all[0]),'the rule did better','bx'],[BL,String(F.ahead.all[1]-F.ahead.all[0]),'the Nifty 500','bx'],['','','']]},read:'Read the months one by one',label:'Each month since July 1999: orange where the rule did better, blue where the Nifty 500 did',how:'the larger the square, the wider the gap between the two.',
  tip:i=>({h:monL(M[i][0]),r:[[OR,pc(M[i][1]),'the rule','bx'],[BL,pc(M[i][2]),'Nifty 500','bx'],['',M[i][0]==='2026-11'?NA:(ORD[M[i][0]]?.[2]??NA)+' and '+(ORD[M[i][0]]?.[3]??NA),'bought and sold at its end']]}),
  draw(w,g){const p=w<NAR,x0=g+44,cw=Math.min(50,(w-g-x0)/12),rh=p?19:20,pts=[];let s='';MON.forEach((m,i)=>s+=T(x0+cw*(i+.5),12,cw<34?m[0]:m.slice(0,3),'','middle'));
    for(let y=1999;y<2027;y++)s+=T(g,22+(y-1999)*rh+15,y,'');
    M.forEach(([d,a,b])=>{const x=x0+cw*(+d.slice(5)-.5),y=22+(+d.slice(0,4)-1999)*rh+rh/2,r=clampf(1.6,Math.sqrt(Math.abs(a-b))*2.2,rh/2-.5);pts.push([x,y]);s+=R(x-r,y-r,2*r,2*r,a>=b?OR:BL)});
    return{h:22+28*rh+4,svg:s+'<g class="cur"></g>',pts,top:18,bot:22+28*rh,x:i=>pts[i][0],cur:i=>`<rect x="${pts[i][0]-rh/2-1}" y="${pts[i][1]-rh/2-1}" width="${rh+2}" height="${rh+2}" style="fill:none;stroke:var(--ink);stroke-width:2.25"/>`}}})}

/* ============ the lead ============ */
function theLead(){const A=D.lead[+OLD],B=D.leadb[+OLD],Q=D.waits[+OLD],lo=Math.log10(Math.min(...A)*.92),hi=Math.log10(Math.max(...A)*1.2);
tf('#c-lead',{n:W,day:i=>D.w[i],at:weekAt,read:'Read the lead week by week',label:'The rule divided by the Nifty 500 since July 1999; waits of more than a year without a new best lead are shaded',
  tip:i=>({h:day(D.w[i],{y:1}),r:[[OR,(A[i]/100<10?f1(A[i]/100):String(Math.round(A[i]/100)))+' times','the index','dash'],['',B[i]>-.05?'at its best':neg(B[i]),B[i]>-.05?'':'from the best lead']]}),
  how:'the line rises while the rule does better than the Nifty 500. Shaded, with its months: more than a year without a new best lead.',
  table:{head:['Wait','Months','At the worst'],rows:Q.map(q=>[mon(q[0])+' to '+mon(q[1]),String(q[2]),neg(q[3])])},
  draw(w,g){const p=w<NAR,x0=g+(p?0:62),x1=w-g-(p?4:8),h=p?270:360,top=28,X=lin(T0,T1,x0,x1),Y=v=>h-(Math.log10(v)-lo)/(hi-lo)*(h-top-6),xi=i=>X(WD0[i]);let s='';
    [[100,'level'],[200,'2 times'],[500,'5 times'],[1000,'10 times'],[2000,'20 times']].filter(q=>Y(q[0])>38).forEach(([v,t])=>s+=H(x0,x1,Y(v),v===100?'base':'grid')+(p?T(x0,Y(v)-4,t.replace(' times','×')):T(x0-10,Y(v)+5,t,'','end')));
    Q.forEach((q,k)=>{const a=X(ms(q[0])),b=X(ms(q[1])),z=k===Q.length-1;s+=R(a,top-6,b-a,h-top+6,OR,`fill-opacity="${z?.3:.14}"`)+T((a+b)/2,top-12,q[2]+(p||b-a<62?'':' months'),z?'st':'','middle')});
    s+=dashed(A.map((v,i)=>[xi(i),Y(v)]))+yearsAt(X,h+19,p?10:5);
    return{h:h+26,svg:s+'<g class="cur"></g>',x:xi,top:top-6,bot:h,cur:i=>VL(xi(i),top-6,h)+tip(xi(i),Y(A[i]),OR)}}})}
{const N=D.near;frame($('#c-near'),{n:N.length,near:true,rest:{h:'329 months',r:[['','+1.7 points','near the record, 193 months'],['','0.0 points','further below, 136 months']]},read:'Read the months one by one',label:'By how much the rule did better each month, for months that began near the index record and for months that began further below',how:'one dot is one month: right of the line the rule did better. The upright marks are the averages. The dots overlap almost wholly.',
  tip:i=>({h:monL(N[i][0]),r:[['',pm(N[i][2])+' points','rule against index'],['',N[i][1]>-.05?'at its record':neg(N[i][1]),N[i][1]>-.05?'':'from its record at the start']]}),
  draw(w,g){const p=w<NAR,x0=g,x1=w-g,X=lin(-20,22,x0,x1),pts=[];let s=VL(X(0),20,200,'stroke:var(--ink2);stroke-width:1.25')+T(X(0)-8,14,p?'index better':'the index did better','bm','end')+T(X(0)+8,14,p?'rule better':'the rule did better','oy');
    const Yc={1:80,0:170};N.forEach((r,i)=>{const seed=(i*37%23)/23-.5,x=clampf(x0+3,X(r[2]),x1-3),y=Yc[r[3]]+seed*42;pts.push([x,y]);s+=`<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="2.6" style="fill:var(--ink2);fill-opacity:.42"/>`});
    s+=T(x0,46,p?'Began within 10% of the record':'Months that began within 10% of the record','st','start',hal(5))+T(x0,140,p?'Began further below':'Months that began further below','st','start',hal(5));
    [[1.7,80],[0,170]].forEach(([v,y])=>s+=R(X(v)-2.5,y-27,5,54,INK,'rx="2"'));
    s+=T(x0,226,'The averages, in points a month','st');[['Since 1999',1.7,0],['Since 2010',1.1,.6]].forEach(([t,a,b],k)=>{const y=240+k*44,Z=lin(0,2,x0+(p?90:120),x1-(p?50:170));s+=T(x0,y+20,t,'n')+R(Z(0),y,Z(a)-Z(0),13,INK)+R(Z(0),y+17,Math.max(1.5,Z(b)-Z(0)),13,I2,'fill-opacity=".55"')+T(Z(a)+7,y+12,f1(a)+(p?'':' near the record'),'n')+T(Math.max(Z(b),Z(0)+2)+7,y+29,f1(b)+(p?'':' further below'),'n')});
    return{h:330,svg:s+'<g class="cur"></g>',pts,top:52,bot:200,x:i=>pts[i][0],cur:i=>dot(pts[i][0],pts[i][1],INK,6)}}})}
{const b=F.bl;marks('#c-halves',[['Before March 2013','from July 1999',...b['first half']],['Since March 2013','to November 2026',...b['second half']],['Before 2010','from July 1999',...b['before 2010']],['Since 2010','later part of the long run',...b['since 2010']],['Before 2020','from July 1999',...b['before 2020']],['Since 2020','to November 2026',...b['since 2020']]],{max:35,step:10,label:'A year in each part of the years: rule and Nifty 500',how:'% a year. Orange the rule, blue the Nifty 500.'})}
marks('#c-blocks',[['1999 to 2004','June to June',17.6,9.1],['2004 to 2009','June to June',44.6,22.7],['2009 to 2014','June to June',30.7,12.2],['2014 to 2019','June to June',13.9,9.4],['2019 to 2024','June to June',45.1,18.5]],{max:50,step:10,label:'Five blocks of five years, a year: rule and Nifty 500',how:'% a year in five blocks that do not overlap.'});
frame($('#c-cal'),{n:12,read:'Read the twelve months',label:'Average change in each calendar month: rule and Nifty 500',how:'the average change in that calendar month.',tip:i=>{const c=D.cal[i];return{h:MON[i],r:[[OR,pc(c[2]),'the rule','str'],[BL,pc(c[3]),'Nifty 500','bx'],['',c[4]+' of '+c[1],'times it did better']]}},
  draw(w,g){const p=w<NAR,x0=g,x1=w-g,cw=(x1-x0)/12,Y=lin(5.4,-1.2,10,200),xc=i=>x0+cw*(i+.5),bw=Math.min(16,cw*.36),[st,df]=stripe();let s=df+H(x0,x1,Y(0),'base');D.cal.forEach((c,i)=>{[[c[2],-bw-.7,st],[c[3],.7,BL]].forEach(([v,dx,col])=>s+=R(xc(i)+dx,Math.min(Y(0),Y(v)),bw,Math.max(1,Math.abs(Y(v)-Y(0))),col));s+=T(xc(i),222,p?MON[i][0]:MON[i].slice(0,3),'','middle')});return{h:228,svg:s+'<g class="cur"></g>',x:xc,top:8,bot:204,cur:i=>`<rect x="${x0+cw*i}" y="6" width="${cw}" height="200" style="fill:none;stroke:var(--ink);stroke-width:1.5"/>`}}});
const tbl=(id,head,rows)=>{$(id).innerHTML=`<thead><tr>${head.map(h=>h?`<th scope="col">${h}</th>`:'<td></td>').join('')}</tr></thead><tbody>${rows.map(r=>`<tr>${r.map((v,i)=>i?`<td>${v}</td>`:`<th scope="row">${v}</th>`).join('')}</tr>`).join('')}</tbody>`};
tbl('#t-mkt',['Average month','The rule','Nifty 500'],['Index rose over 2%','Within 2%','Index fell over 2%'].map((t,i)=>[t+`<br><small>${F.mk[i][2]} months</small>`,pc(F.mk[i][0]),pc(F.mk[i][1])]));
tbl('#t-roll',['After','The rule','Nifty 500'],['One year','Three years','Five years'].map((t,i)=>[t+`<br><small>of ${F.st.loss[i][2]} starts</small>`,String(F.st.loss[i][0]),String(F.st.loss[i][1])]));
tbl('#t-meas',['June 1999 to November 2026','The rule','Nifty 500'],[['How much it swings in a year','25.4%','23.7%'],['Average return divided by swing; no interest taken off','1.08','0.65'],['The same, by the swings downward only (Sortino, target 0)','1.87','1.00'],['How far it moves when the Nifty 500 moves 1% (beta)','0.84','1'],['Middle depth below the high','11.7%','10.5%'],['Average depth below the high','18.2%','17.3%'],['Weeks of 100 at 20% or more below the high',String(F.fall.weeks[0]),String(F.fall.weeks[1])]]);

/* ============ the starts: months of waiting, up the rule, down the index ============ */
const S=D.starts,KNOWN=S.findIndex(r=>r[0]>'2023-11');
tf('#c-start',{n:S.length,day:i=>mEnd(S[i][0]),at:d=>{const i=S.findIndex(r=>r[0]===d.slice(0,7));return i<0?S.length-1:i},read:'Choose the month of the start',label:'For each start month from June 1999: months until the sum stood above its beginning for good. Upwards the rule, downwards the Nifty 500',
  tip:i=>{const r=S[i],k=i<KNOWN,m=v=>v?v+(v===1?' month':' months'):'never';return{h:'Start at the end of '+mon(r[0]),r:k?[[OR,m(r[1]),'below its start','bx'],[BL,m(r[2]),'in the Nifty 500','bx']]:[['','not known yet','too short a time since then']]}},rest:{h:'Start at the end of '+mon(F.st.lw[0]),r:[[OR,F.st.long[0]+' months','below its start','bx'],[BL,'55 months','in the Nifty 500','bx']]},
  how:'one stroke is one start month. Up: how long the rule stood below its start; down, the Nifty 500.',
  table:{head:['Start at the end of','The rule, months','Nifty 500, months'],rows:S.slice(0,KNOWN).filter(r=>r[1]>12||r[2]>12).map(r=>[mon(r[0]),String(r[1]),String(r[2])])},
  draw(w,g){const p=w<NAR,x0=g+(p?0:74),x1=w-g,cw=(x1-x0)/S.length,u=(p?124:158)/80,m=62*u+12,xc=i=>x0+cw*(i+.5);let s='';
    s+=R(xc(KNOWN),m-60*u,x1-xc(KNOWN),136*u,'url(#hat)','opacity=".7"');
    [24,48].forEach(v=>s+=H(x0,x1,m-v*u)+H(x0,x1,m+v*u)+(p?T(x1,m-v*u+5,v+(v===24?' months':''),'n','end',hal(5)):T(x0-8,m-v*u+5,v+' months','','end')+T(x0-8,m+v*u+5,v+' months','','end')));
    const a=[],b=[];S.slice(0,KNOWN).forEach((r,i)=>{if(r[1])a.push(`M${xc(i).toFixed(1)} ${m-1}V${(m-r[1]*u).toFixed(1)}`);if(r[2])b.push(`M${xc(i).toFixed(1)} ${m+1}V${(m+r[2]*u).toFixed(1)}`)});
    s+=`<path d="${b.join('')}" style="stroke:var(--mkt);stroke-width:${(cw*.78).toFixed(2)}"/><path d="${a.join('')}" style="stroke:var(--yours);stroke-width:${(cw*.78).toFixed(2)}"/>`+H(x0,x1,m,'base');
    const q=k=>S.findIndex(r=>r[0]===F.st.lw[k]);s+='<g class="note">'+T(xc(q(0))+(p?8:12),m-F.st.long[0]*u+5,F.st.long[0]+(p?', start ':' months: a start in ')+(p?mon:monL)(F.st.lw[0]),'st','start',hal())+T(xc(q(1))+(p?10:14),m+F.st.long[1]*u,F.st.long[1]+(p?', start ':' months in the index: a start in ')+(p?mon:monL)(F.st.lw[1]),'st','start',hal())+'</g>'+T(x1,m-60*u-4,'not known yet','','end');
    for(let y=2000;y<2027;y+=p?10:5)s+=T(xc((y-1999)*12-6),m+80*u+19,y,'','middle');
    return{h:m+80*u+26,svg:s+'<g class="cur"></g>',x:xc,top:m-60*u,bot:m+78*u,cur:i=>VL(xc(i),m-60*u,m+78*u)}}});
{const sy=$('#sy'),sm=$('#sm');for(let y=1999;y<2027;y++)sy.append(new Option(y,y));MON.forEach((m,i)=>sm.append(new Option(m,i+1)));sy.value=2000;sm.value=2;
const go=()=>{const k=sy.value+'-'+String(sm.value).padStart(2,'0'),r=S.find(q=>q[0]===k),e=$('#istart');if(!r){e.textContent='The test runs from June 1999 to October 2026.';return}
  const m=v=>v?`<b>${v} ${v===1?'month':'months'}</b> later`:null;
  e.innerHTML=k<='2023-11'?`${r[1]?`would have been below its start until ${m(r[1])}`:'would never have been below its start at a month’s end'}; in the Nifty 500 ${r[2]?'until '+m(r[2]):'never'}.${r[9]!=null?` Five years on: ${pc(r[9])} a year, the Nifty 500 ${pc(r[10])}.`:''}`:'is too short a time ago: not known yet.'};
sy.onchange=sm.onchange=go;go()}
{const Z=D.roll,n=Z.ends.length;tf('#c-roll',{n,day:i=>mEnd(Z.ends[i]),at:d=>{const i=Z.ends.indexOf(d.slice(0,7));return i<0?0:i},read:'Read the last twelve months at each month’s end',label:'Change over the last twelve months, read at each month’s end since June 2000: rule and Nifty 500',tip:i=>({h:'Twelve months to '+mon(Z.ends[i]),r:[[OR,pc(Z.rule[i]),'the rule','dash'],[BL,pc(Z.n500[i]),'Nifty 500','thin']]}),how:'above the line a holder of twelve months had gained, below it lost.',
  draw(w,g){const p=w<NAR,x0=g+(p?0:44),x1=w-g,X=i=>x0+(x1-x0)*i/(n-1),Y=lin(170,-65,8,220);let s='';[150,100,50,0,-50].forEach(v=>s+=H(x0,x1,Y(v),v?'grid':'base')+(p?(v?T(x1,Y(v)-4,neg(v,0),'','end',hal()):''):T(x0-8,Y(v)+5,neg(v,0),'','end')));Z.ends.forEach((e,i)=>{if(e.endsWith('-01')&&+e.slice(0,4)%(p?10:5)===0)s+=T(X(i),240,e.slice(0,4),'','middle')});
    return{h:246,svg:s+solid(Z.n500.map((v,i)=>[X(i),Y(v)]),'style="stroke-width:1.5"')+dashed(Z.rule.map((v,i)=>[X(i),Y(v)])).replace('class="orange"','class="orange" style="stroke-width:2.25"')+'<g class="cur"></g>',x:X,top:8,bot:222,cur:i=>VL(X(i),8,222)+tip(X(i),Y(Z.n500[i]),BL)+tip(X(i),Y(Z.rule[i]),OR)}}})}
{const B=F.by_start;frame($('#c-bystart'),{n:B.length,read:'Read the start years',label:'Lead of the rule on the Nifty 500 to November 2026 in points a year, average of the starts of each year',tip:i=>({h:'Starts of '+B[i][0],r:[[INK,pm(B[i][1])+' points','a year ahead, on average','bx']]}),how:'points a year between the rule and the Nifty 500, from a start in that year to November 2026, on average. The latest starts are short.',
  draw(w,g){const x0=g,x1=w-g,cw=(x1-x0)/B.length,Y=lin(18,Math.min(0,...B.map(b=>b[1]))-.5,10,130),xc=i=>x0+cw*(i+.5);let s=H(x0,x1,Y(0),'base');B.forEach(([y,v],i)=>s+=R(xc(i)-cw*.36,Math.min(Y(0),Y(v)),cw*.72,Math.max(1.5,Math.abs(Y(v)-Y(0))),I2)+(y%5===0?T(xc(i),152,y,'','middle'):''));return{h:158,svg:s+'<g class="cur"></g>',x:xc,top:8,bot:134,cur:i=>`<rect x="${x0+cw*i}" y="6" width="${cw}" height="130" style="fill:none;stroke:var(--ink);stroke-width:1.5"/>`}}})}

/* ============ luck: a hundred dots a row, the luckiest ringed ============ */
{const K=[D.luck.none,D.luck.filters,D.luck.sales],nm=['Random shares of the list','Random shares that pass the same filters','The rule’s purchases, sold at random'],ns=['Random shares of the list','Random, same filters','Our purchases, sold at random'],R0=F.jan[0][0],N0=F.jan[0][1];
const Q=K.map(k=>{const c=[];k.counts.forEach((v,i)=>{for(let j=0;j<v;j++)c.push(i)});return Array.from({length:100},(_,j)=>c[Math.floor((j+.5)/100*c.length)])});
frame($('#c-luck'),{n:3,near:true,read:'Read the three clouds',label:'Three clouds of random tries: '+K.map((k,i)=>nm[i]+', usually '+k.middle+', the luckiest '+k.best).join('; ')+'; the rule '+R0+'; Nifty 500 '+N0,rest:{h:'% a year since July 1999',r:[[OR,f1(R0)+'%','the rule','dash'],[INK,f1(K[1].best)+'%','luckiest, same filters','sq'],[BL,f1(N0)+'%','Nifty 500','thin']]},
  tip:i=>({h:nm[i]+', '+K[i].tries.toLocaleString('en-IN')+' tries',r:[[I2,f1(K[i].middle)+'%','usually','sq'],[INK,f1(K[i].best)+'%','the luckiest','sq'],[OR,K[i].ahead_of_the_rules?K[i].ahead_of_the_rules+' of '+K[i].tries:'none','did better','dash']]}),
  how:'each dot stands for one try in a hundred, by what it made a year. Ringed: the luckiest.',
  table:{head:['% a year since July 1999','Worst','Usual','Luckiest'],rows:K.map((k,i)=>[nm[i],f1(k.worst),f1(k.middle),f1(k.best)])},
  draw(w,m){const p=w<NAR,x0=m+4,x1=w-m-4,lo=6,hi=30,X=lin(lo,hi,x0,x1),bin=X(.5)-X(0),r=p?Math.min(bin/2-.3,3.3):bin/4-.3,two=!p,top=32,most=Math.max(...Q.map(q=>Math.max(...Object.values(q.reduce((n,v)=>(n[v]=(n[v]||0)+1,n),{}))))),rows=Math.max(p?96:112,30+Math.ceil(most/(two?2:1))*r*2),h=top+rows*3+26;let s='';
    for(let v=10;v<=30;v+=5)s+=VL(X(v),top,top+rows*3,'stroke:var(--hair);stroke-width:1')+T(X(v),h-6,v+'%','',v===30?'end':'middle');
    s+=VL(X(N0),top-6,top+rows*3,'stroke:var(--mkt);stroke-width:2.25')+T(X(N0),top-12,'Nifty 500 '+f1(N0)+'%','bm','middle')+VL(X(R0),top-6,top+rows*3,'stroke:var(--yours);stroke-width:4;stroke-dasharray:9 4')+T(p?x1:X(R0),top-12,'the rule '+f1(R0)+'%','oy',p?'end':'middle');
    K.forEach((k,i)=>{const b=top+rows*(i+1)-6,n={};s+=H(x0,x1,b,'grid');Q[i].forEach(q=>{const c=n[q]=(n[q]||0)+1,cx=X(k.start+q*k.step+.25)+(two?(c%2?-1:1)*(r+.2):0),lv=two?Math.floor((c-1)/2):c-1;s+=`<circle cx="${cx.toFixed(1)}" cy="${(b-r-1-lv*r*2).toFixed(1)}" r="${(r*.86).toFixed(1)}" style="fill:var(--ink2)"/>`});
      s+=`<circle cx="${X(k.best).toFixed(1)}" cy="${(b-r-2).toFixed(1)}" r="${Math.max(r,4)+1}" style="fill:none;stroke:var(--ink);stroke-width:2.25"/>`+T(i===2?X(R0)+8:X(k.best),b-r*2-10,(p||i===2?'':'luckiest ')+f1(k.best)+'%','st',i===2?'start':'middle',hal())+T(x0,b-rows+22,(p?ns:nm)[i],'st','start',hal())+(p?'':T(x0,b-rows+40,k.tries.toLocaleString('en-IN')+' tries','','start',hal()))});
    return{h,svg:s+'<g class="cur"></g>',pts:K.map((k,i)=>[X(k.middle),top+rows*(i+.6)]),top,bot:top+rows*3,x:()=>0,cur:i=>`<rect x="${x0-2}" y="${top+rows*i+3}" width="${x1-x0+4}" height="${rows-5}" rx="3" style="fill:none;stroke:var(--ink);stroke-width:1.5"/>`}}})}

/* ============ orders ============ */
{const O=D.ord.filter(r=>r[4]!=null&&r[0]!=='2026-11');
tf('#c-ord',{n:O.length,day:i=>mEnd(O[i][0]),at:d=>{const i=O.findIndex(r=>r[0]===d.slice(0,7));return i<0?(d>'2026'?O.length-1:0):i},read:'Read the months one by one',label:'Orders in each month since July 1999, and below it how much the rule lost in that month; the months with 20 orders or more are strong',
  tip:i=>({h:monL(O[i][0]),r:[[INK,O[i][1]+(O[i][1]===1?' order':' orders'),P()?'at its end':'at the month’s end','bx'],[OR,pc(O[i][4]),'the rule','dash'],[BL,pc(O[i][5]),'Nifty 500','thin']]}),
  how:'above, orders at the month’s end; below, what the rule had lost in that month. Strong: 20 orders or more. Not counted: bringing back to equal parts, twice a year.',
  draw(w,g){const p=w<NAR,x0=g+(p?0:66),x1=w-g,cw=(x1-x0)/O.length,xc=i=>x0+cw*(i+.5),u=(p?96:124)/30,m=32*u+14,q=(p?96:112)/30;let a='',b='',c='',d='',s='';
    O.forEach((r,i)=>{const X=xc(i).toFixed(1),busy=r[1]>=20,t=`M${X} ${m-1}V${(m-1-r[1]*u).toFixed(1)}`;busy?a+=t:b+=t;if(r[4]<0){const l=`M${X} ${m+20}V${(m+20-r[4]*q).toFixed(1)}`;busy?c+=l:d+=l}});
    [10,20,30].forEach(v=>s+=H(x0,x1,m-v*u)+(p?T(x0,m-v*u-3,v+(v===30?' orders':''),'','start',hal()):T(x0-10,m-v*u+5,v+' orders','','end')));[-10,-20].forEach(v=>s+=H(x0,x1,m+20-v*q)+(p?T(x0,m+20-v*q-3,neg(v,0),'','start',hal()):T(x0-10,m+20-v*q+5,neg(v,0),'','end')));
    const L=(k,o,col)=>`<path d="${k}" style="stroke:${col};stroke-width:${(cw*.8).toFixed(2)};stroke-opacity:${o}"/>`;
    s+=L(b,.4,INK)+L(d,.42,OR)+L(a,1,INK)+L(c,1,OR)+H(x0,x1,m,'base')+H(x0,x1,m+20,'base');for(let y=2000;y<2027;y+=p?10:5)s+=T(xc((y-1999)*12-6),m+15,y,'','middle');
    const j=O.findIndex(r=>r[0]==='2025-01');s+='<g class="note">'+T(xc(j)-6,m-30*u-3,p?'Jan 2025':'January 2025: 30 orders, −16.0%','n','end',hal())+'</g>';
    return{h:m+20+30*q,svg:s+'<g class="cur"></g>',x:xc,top:m-31*u,bot:m+20+29*q,cur:i=>VL(xc(i),m-31*u,m+20+29*q)}}})}
frame($('#c-stair'),{label:'Average month of the rule by number of orders at its end: 0 to 4 orders +5.5%, 5 to 8 +3.3%, 9 to 12 +1.9%, 13 to 19 -1.1%, 20 and more -10.2%',cap:'orders at the month’s end, and the average change in that month. Only four of the 16 busiest lie after March 2013: too few for a figure of their own.',
  draw(w,g){const p=w<440,B=[['0 to 4',5.5,83],['5 to 8',3.3,106],['9 to 12',1.9,84],['13 to 19',-1.1,40],['20 and more',-10.2,16]],x0=g,x1=w-g,cw=(x1-x0)/5,Y=lin(6.5,-11.5,20,240),[st,df]=stripe();let s=df;
    B.forEach(([t,v,n],i)=>{const x=x0+cw*i+4,b=cw-8,y=Math.min(Y(0),Y(v)),h=Math.abs(Y(v)-Y(0));s+=R(x,y,b,h,st,'rx="2"')+T(x+b/2,v>0?y-7:y+h+19,pc(v),'v','middle')+T(x+b/2,v>0?Y(0)+19:Y(0)-22,p&&i===4?'20 +':t,'n','middle')+T(x+b/2,v>0?Y(0)+36:Y(0)-6,n+(p?'':' months'),'','middle')});
    return{h:272,svg:s+H(x0,x1,Y(0),'base')}}});
frame($('#c-cost'),{label:'A year since 2010 before tax if a sale and its purchase together cost 0.1%, 0.3%, 0.5% or 1.0%',draw(w,g){const C=F.rows,lw=w<440?104:150,X=lin(0,26,g+lw,w-g-56),[st,df]=stripe();let s=df;C.forEach((r,i)=>{const y=6+i*40,on=r[0]===.3;s+=T(g,y+18,f1(r[0])+'%'+(on?', the test':''),on?'st':'n')+R(X(0),y,X(r[3])-X(0),26,st,`rx="2" opacity="${on?1:.6}"`)+T(X(r[3])+8,y+19,un(r[3]),'v')});return{h:6+C.length*40,svg:s}}});
/* tax: what is left, and what went */
function theTax(){const x=[['The rule',me()],['The other set',1-me()],['Nifty 500',2]],B4=[F.jan[0][0],F.old[0][0],F.jan[0][1]];
frame($('#c-tax'),{label:'% a year since July 1999 before and after tax: '+x.map(([t,k])=>t+' '+B4[k]+' and '+F.tax[k]).join('; '),how:'% a year since July 1999. Filled: what would have been left; open: the tax.',
  draw(w,g){const p=w<440,lw=p?0:150,X=lin(0,28,g+lw,w-g-(p?56:60)),[st,df]=stripe(),rh=p?54:44;let s=df;x.forEach(([t,k],i)=>{const y=i*rh+(p?20:4),c=k===2?BL:st,a=F.tax[k],b=B4[k],nm=k===2?t:t+(p?', '+SH[k]:'');s+=p?T(g,y-6,nm,'st'):T(g,y+12,t,'st')+(k===2?'':T(g,y+29,SH[k]));s+=R(X(0),y,X(a)-X(0),24,c,'rx="2"')+`<rect x="${X(a)}" y="${y+.75}" width="${Math.max(0,X(b)-X(a))}" height="22.5" style="fill:none;stroke:${k===2?BL:OR};stroke-width:1.5;stroke-dasharray:4 3"/>`+T(X(b)+7,y+18,f1(a)+'%','v')+(X(b)-X(a)>34&&!p?'':'')});return{h:3*rh+6,svg:s}}})}
pairs('#c-m30',[['Since August 2020','',...F.m30[0]],['The last three years','to November 2026',...F.m30[1]]],{max:20,un:1,lw:170,c1:I2,t1:'st',label:'% a year: Nifty200 Momentum 30 and Nifty 500, since August 2020 and in the last three years',how:'% a year. Grey: NSE’s Nifty200 Momentum 30. Blue: the Nifty 500.'});
pairs('#c-yard',[['With dividends, on both sides'],['Since the end of 2009','% a year',...F.div],['Since the end of 2002','% a year',31.9,17.1],['Against all shares of the list, held equally (blue)'],['Since July 1999','% a year',F.jan[0][0],F.eq[0]],['Since the end of 2009','% a year',F.fresh[1],F.eq[1]]],{max:36,un:1,lw:190,label:'Other yardsticks: with dividends since 2010 and since 2003; the whole list held equally',how:'orange the rule, blue what it is set against.'});
frame($('#c-lock'),{label:'Eight real cases of a locked share: trading days waited',how:'one square is one trading day of waiting. At the right: what the whole purchase made.',
  draw(w,g){const NMS=t=>t.replace('The State Trading Corporation of India',w<620?'State Trading':'State Trading Corp. of India'),p=w<620,lw=p?0:230,rh=p?52:42,q=Math.min(10,(w-2*g-lw-(p?26:96))/46);let s='';D.case.forEach((r,i)=>{const y=i*rh+6,when=mon(r[0]==='sale'?r[3]:r[2]);s+=p?T(g,y+12,`<tspan style="fill:var(--ink);font-weight:600">${NMS(r[1])}</tspan> ${r[0]}, ${when}`)+T(w-g,y+12,pc(r[5]),'st','end'):T(g,y+13,NMS(r[1]),'st')+T(g,y+30,r[0]+', '+when)+T(w-g,y+22,pc(r[5]),'st','end');
    for(let k=0;k<r[4];k++)s+=R(g+lw+k*q,y+(p?19:9),q-1.6,15,OR);s+=T(g+lw+r[4]*q+6,y+(p?32:22),r[4],'n')});return{h:8*rh+4,svg:s}}});

/* ============ the purchases: one stroke each, by own result or by what each gave the book ============ */
const RU=['still held','sold past place 90','sold 20% under its high','sold by place and high','sold below its average','it left the Nifty 500'],RUL=['still held','past place 90','20% below its high','past place 90 and 20% below its high','below its 200-day average','left the Nifty 500'];
const SOLD=D.buys.filter(b=>b[2]),HELDB=D.buys.filter(b=>!b[2]);let byBook=0;
function theBuys(){const key=byBook?7:3,A=[...SOLD.slice().sort((a,b)=>a[key]-b[key]),...HELDB.slice().sort((a,b)=>a[key]-b[key])],n=SOLD.length,g1=v=>Math.log10(1+v/100);
frame($('#c-buys'),{n:A.length,read:'Read the purchases from the least to the most',label:n+' purchases, one stroke each, '+(byBook?'by the points each gave the whole book':'from the worst to the best result')+'; the 20 still held set apart',
  rest:(b=>({h:D.names[b[0]]+', bought at place '+b[4],r:[[OR,big(b[3]),mon(b[1])+' to '+mon(b[2]),'bx'],['',pm(b[7])+' points','for the book'],['',RU[b[5]],'']]}))(A[n-1]),
  tip:i=>{const b=A[i];return{h:D.names[b[0]]+', bought at place '+b[4],r:[[OR,big(b[3]),mon(b[1])+' to '+(b[2]?mon(b[2]):'now'),'bx'],['',pm(b[7])+' points','for the book'],['',RU[b[5]],'']]}},
  how:byBook?'one stroke is one purchase, by the points it gave the whole book. Most gave next to nothing; a few on the right tower. Apart, at the right: the 20 still held.':'one stroke is one purchase, worst to best, before costs and tax. Apart: the 20 still held.',
  draw(w,g){const p=w<NAR,x0=g+(p?0:74),x1=w-g,gap=p?10:24,hw=p?24:54,xm=x1-gap-hw,h=p?300:350,Y=byBook?lin(38,-6,16,h):(y=>v=>y(g1(v)))(lin(1.75,-1.02,16,h)),xc=i=>i<n?x0+(xm-x0)*(i+.5)/n:x1-hw+hw*(i-n+.5)/HELDB.length;let s='';
    (byBook?[[0,'nothing'],[10,'10 points'],[20,'20 points'],[30,'30 points']]:[[-75,'−75%'],[-50,'−50%'],[0,'price paid'],[100,'doubled'],[900,'10 times'],[4900,'50 times']]).forEach(([v,t])=>s+=H(x0,x1,Y(v),v?'grid':'base')+(p?(v?T(x0,Y(v)-4,t,'','start',hal()):''):T(x0-10,Y(v)+5,t,'','end')));
    const ten=n-Math.round(n/10);s+=R(xc(ten),16,xm-xc(ten),h-16,OR,'fill-opacity=".13"');
    const st=(a,k)=>a.map((b,i)=>`M${xc(i+k).toFixed(2)} ${Y(0).toFixed(1)}V${Y(b[key]).toFixed(1)}`).join('');
    s+=`<path d="${st(A.slice(0,n),0)}" style="stroke:var(--yours);stroke-width:${Math.max(.6,(xm-x0)/n*.85).toFixed(2)}"/><path d="${st(A.slice(n),n)}" style="stroke:var(--ink2);stroke-width:${(hw/20*.6).toFixed(2)}"/>`+T(x1,h+19,p?'held':'still held','','end');
    s+='<g class="note">';const last=A[n-1];if(byBook)s+=T(xc(ten)-8,Y(12),'the best tenth gave '+F.buys.tenth+' of 100','n','end',hal())+T(xc(ten)-8,Y(12)+18,p?'points':'points of all it gained','n','end',hal())+T(xm-4,Y(last[7])+5,D.names[last[0]]+': '+Math.round(last[7])+' points','st','end',hal());
    else{const mid=xc(A.findIndex(b=>b[3]>=0)),won=Math.round(F.buys.won/n*100);s+=VL(mid,Y(0)-48,Y(0)+8)+T(mid-7,Y(0)-34,(100-won)+(p?' no gain':' of 100 did not gain'),'n','end')+T(mid+7,Y(0)-34,won+(p?' of 100 gained':' of 100 gained'),'n')+T(xm-4,Y(3200),D.names[last[0]],'st','end')+(p?'':T(xc(ten)-8,Y(900)-8,'the best tenth','n','end'))}
    return{h:h+26,svg:s+'</g><g class="cur"></g>',x:i=>x0+(x1-x0)*(i+.5)/A.length,top:16,bot:h,cur:i=>VL(xc(i),16,h)+tip(xc(i),Y(A[i][key]),INK)}}})}
$('#bch').addEventListener('change',e=>{byBook=+e.target.value;change(theBuys,byBook?'Now ordered by what each gave the book':'Now ordered by its own result')});
/* the table: newest first, the sales most wrong or most right in the month after, or a search */
{let mode='all';const wr=SOLD.filter(b=>b[9]!=null&&b[10]!=null).sort((a,b)=>(b[9]-b[10])-(a[9]-a[10])),all=D.buys.slice().sort((a,b)=>a[1]<b[1]?1:-1);
const go=()=>{const q=$('#pf').value.trim().toLowerCase(),src=mode==='all'?all:mode==='wrong'?wr:wr.slice().reverse(),r=q?src.filter(b=>D.names[b[0]].toLowerCase().includes(q)):src,m=mode!=='all',cut=r.slice(0,q?80:m?10:20),nm=b=>`<th scope="row">${D.names[b[0]]}${m?`<small>${RUL[b[5]]}</small>`:''}</th>`;
  $('#pn').textContent=q?`${r.length} ${r.length===1?'purchase':'purchases'} found${r.length>80?', the first 80 shown':''}.`:m?`The ten sales after which, within a month, the share sold did ${mode==='wrong'?'most better':'most worse'} than the ones bought in its place. Single cases show how far a sale can go wrong or right, not how often.`:'The 20 newest. Type a name for the others; the file holds all of them.';
  $('#t-all').innerHTML='<thead><tr>'+(m?['Share','Bought','Sold','Its own result','A month later it made','Bought instead made','Bought instead']:['Share','Bought','Sold','Place','Its own result','Points for the book','Days held','Closed because']).map(h=>`<th scope="col">${h}</th>`).join('')+'</tr></thead><tbody>'+cut.map(b=>'<tr>'+nm(b)+(m?[mon(b[1]),mon(b[2]),big(b[3]),big(b[9]),big(b[10]),and(b[11].slice(0,2).map(i=>D.names[i]))+(b[11].length>2?' and '+(b[11].length-2)+' more':'')]:[mon(b[1]),b[2]?mon(b[2]):'held',b[4],big(b[3]),pm(b[7]),b[8],RUL[b[5]]]).map(v=>`<td>${v}</td>`).join('')+'</tr>').join('')+'</tbody>'};
$('#pf').addEventListener('input',go);$('#pch').addEventListener('change',e=>{mode=e.target.value;go()});go()}
/* groups of purchases */
{const GN=[['rule_that_sold','Rule that sold',{'below 90th place':'Past place 90','20% below high':'20% under its high','both':'Both of these at once','below 200-day':'Below its 200-day average','left the list':'Left the Nifty 500'}],['place','Place',{}],['size','Size',{'largest 100':'Largest 100','next 150':'Next 150','rest':'The other 250'}],['sector','Sector',{'Fast Moving Consumer Goods':'Everyday goods'}],['distance_from_52_week_high','From its high',{}]];
$('#gch').insertAdjacentHTML('beforeend',GN.map((g,i)=>`<label><input type="radio" name="grp" value="${i}"${i?'':' checked'}><span>${g[1]}</span></label>`).join(''));
const show=i=>{const[k,,m]=GN[i];$('#t-groups').innerHTML=`<div class="gbar h"><span>of the purchases sold again</span><span class="t" style="background:none"></span><span>won, of 100</span><span>the middle one</span></div>`+D.groups[k].map(r=>`<div class="gbar"><span>${m[r[0]]||cap(r[0])} <small>${r[1]}</small></span><span class="t"><i style="inline-size:${r[2]}%"></i></span><span>${r[2]}</span><span>${pc(r[3])}</span></div>`).join('')};show(0);
$('#gch').addEventListener('change',e=>show(+e.target.value))}
/* after a sale, with the band of chance */
frame($('#c-sell'),{label:'Three months after a sale: the shares sold, the shares bought instead, the Nifty 500, in two halves; and the difference with what chance alone can make',how:'change in the three months after a sale. The last line: bought instead minus sold; the pale band is what chance alone can make, and the mark lies inside it both times.',
  draw(w,g){const p=w<440,lw=p?112:176,X=lin(0,8,g+lw,w-g-50),[st,df]=stripe();let s=df,y=4;D.sell.forEach(r=>{s+=T(g,y+14,r[0],'st')+T(w-g,y+14,r[1]+' sales','','end');y+=24;[['the shares sold','sold',r[2],I2],['the shares bought instead','bought instead',r[3],st],['Nifty 500','Nifty 500',r[4],BL]].forEach(([t,u,v,c])=>{s+=T(g,y+15,p?u:t,'n')+R(X(0),y+2,X(v)-X(0),16,c,'rx="2"')+T(X(v)+7,y+16,pc(v),'n');y+=23});
    const Z=lin(-4,4,g+lw,w-g-50),e=r[6];y+=6;s+=T(g,y+15,'difference','n')+R(Z(-e),y,Z(e)-Z(-e),20,'url(#hat)')+R(Z(-e),y,Z(e)-Z(-e),20,'var(--soft)')+VL(Z(0),y-3,y+23,'stroke:var(--ink2);stroke-width:1')+`<rect x="${Z(r[5])-3}" y="${y-3}" width="6" height="26" rx="2" style="fill:var(--ink);stroke:var(--bg);stroke-width:2"/>`+T(w-g,y+16,pm(r[5])+(p?'':' pt'),'n','end');y+=48});return{h:y-16,svg:s}}});
frame($('#c-jan'),{label:'Outline only: no figure yet',cap:'outline only: no figure stands in it yet.',draw(w,g){const x0=g,x1=w-g;return{h:170,svg:`<rect class="open1" x="${x0}" y="4" width="${x1-x0}" height="162" rx="6"/><path class="open1" d="M${x0+20} 140L${x1-20} 80"/><path class="open1" d="M${x0+20} 140L${x1-20} 100"/>`+T(w/2,30,'January’s 20 shares, and the list as it was changed','','middle')}}});
/* the list on a date */
{const ly=$('#ly'),lm=$('#lm');for(let y=2026;y>1998;y--)ly.append(new Option(y,y));MON.forEach((m,i)=>lm.append(new Option(m,i+1)));ly.value=2026;lm.value=11;
const show=()=>{const k=ly.value+'-'+String(lm.value).padStart(2,'0'),r=D.lists.find(q=>q[0].startsWith(k));if(!r){$('#lhead').textContent='The test runs from June 1999 to November 2026.';$('#lst').innerHTML='';return}
  $('#lhead').innerHTML=`<b>${r[2].length} shares</b>${r[1]>=.5?', '+r[1].toFixed(0)+'% in cash':''}, with their part of the money`;$('#lst').innerHTML=r[2].map(x=>`<li><span>${D.names[x[0]]}</span><b>${f1(x[1])}%</b></li>`).join('')};ly.onchange=lm.onchange=show;show()}
/* what follows the choice at the top */
function whose(){say();theLine();theFall();sum();theYears();theLead();theTax();$$('.onlyjan').forEach(e=>e.hidden=!OLD)}

/* ============ THE RULE AS A SENTENCE, what it gave and took, the answer after a change ============ */
const BASE={shares:'20',place:'90',months:'live',cost:'0.3',review:'1'};
let Z={...BASE},SET=null,OTHER=null;const tried=[];
const C=Object.fromEntries(D.chg.map(r=>[r[0],r])),SETS=Object.fromEntries(D.sets.map(s=>[s.name,s]));
const MW={live:'these months','1':'one month','3':'three months','6':'six months','9':'nine months','12':'twelve months','1-3':'one and three months','3-6':'three and six months','3-6-9':'three, six and nine months','6-12':'six and twelve months','all equal':'these months, all counted alike','live, last 5 days left out':'these months, without the last five days','12, last month left out':'twelve months, without the last one'};
const MS={live:'five spans together','1':'1','3':'3','6':'6','9':'9','12':'12','1-3':'1 and 3','3-6':'3 and 6','3-6-9':'3, 6 and 9','6-12':'6 and 12','all equal':'the five, all alike','live, last 5 days left out':'the five, last 5 days out','12, last month left out':'12, last month out'};
/* a tested change in plain words */
const plain=n=>{let m;
  if(m=/^stocks: (\d+)$/.exec(n))return m[1]+' shares';
  if(m=/^keep to place: (\d+)$/.exec(n))return m[1]==='999'?'No selling by place':'Sell past place '+m[1];
  if(m=/^months: (.+)$/.exec(n))return'Strongest over '+MW[m[1]];
  if(m=/^grid: (\d+) stocks, months (.+)$/.exec(n))return m[1]+' shares, strongest over '+MW[m[2]];
  if(m=/^buy: (.+)$/.exec(n))return'Buy: '+m[1].replace(/^above (\d+)-day/,'above the $1-day average').replace('50-day above 200-day','the 50-day average is above the 200-day').replace('over 50% above 200-day','more than 50% above the 200-day average').replace('index below 200-day','the index is below its 200-day average');
  if(m=/^sell: (.+)$/.exec(n))return'Sell: '+m[1].replace(/^below (\d+)-day/,'below the $1-day average').replace('no average','no average line').replace('below 200-day','below the 200-day average').replace('volatility','swings');
  if(m=/^stop (.+)$/.exec(n))return'Sell: stop '+m[1].replace(' + wait',', then wait').replace(' x own',' times its own');
  if(m=/^trail (.+)$/.exec(n))return'Sell: trailing stop '+m[1].replace(' x own',' times its own').replace(' + wait',', then wait');
  return cap(n.replace(/, 6m/,', over 6 months').replace('in 6m','in 6 months').replace('pair: ','two signs: ').replace('size: ','part of the money: ').replace('inverse volatility','calmness').replace('not divided by volatility','not divided by swings').replace('market: half cash below 200-day','market: half in cash while the index is below its 200-day average').replace(/(sell )200-day off/,'$1without the 200-day average').replace(/below 200-day( market)?$/,'the index is below its 200-day average').replace('no buying the index','no buying while the index').replace('all out below 200-day','all sold while the index is below its 200-day average').replace('review: ','reviewed ').replace(/a sector$/,'from one sector'))};
const PL=Object.fromEntries(D.chg.map(r=>[r[0],plain(r[0])]));
const setName=s=>({'Live rules':'Rules from January 2027','Until December 2026':'Rules until December 2026','Best mix (practice)':'Best mix','Calmest 20 shares':'Calmest 20'}[s]||s);
const diffs=()=>Object.keys(BASE).filter(k=>Z[k]!==BASE[k]);
const one1=(k,v)=>k==='review'?`review: every ${v} months`:{shares:'stocks: ',place:'keep to place: ',months:'months: '}[k]+v;
function result(){
  if(OLD)return{kind:'set',row:SETS['Until December 2026'],what:setName('Until December 2026')};
  if(SET)return{kind:'set',row:SETS[SET],what:setName(SET)};
  const d=diffs();
  if(OTHER)return d.length?{kind:'none'}:{kind:'tested',row:C[OTHER],what:PL[OTHER]};
  if(!d.length)return{kind:'live'};
  if(d.length===1)return d[0]==='cost'?{kind:'cost'}:{kind:'tested',row:C[one1(d[0],Z[d[0]])],what:PL[one1(d[0],Z[d[0]])]||'Reviewed every '+num(+Z.review)+' months'};
  if(d.length===2&&d.includes('shares')&&d.includes('months')){const r=C[`grid: ${Z.shares} stocks, months ${Z.months}`];if(r)return{kind:'tested',row:r,what:PL[r[0]]}}
  return{kind:'none'}}
const facts=r=>Array.isArray(r)?{lb:r[1],ls:r[2],v:r[3],y:r[11]??r[6],five:r[11]!=null,ob:r[7],os:r[8],fall:r[9],buys:r[10]}:{lb:r.lb,ls:r.ls,ob:r.ob,os:r.os,y:r.y,fall:r.fall,buys:r.buys,v:r.v,yb:r.yb,ys:r.ys};
const grade=n=>n>=90?'clearly ahead':n<=10?'clearly behind':'no clear difference';
/* ---- the sentence ---- */
const wd=(k,t)=>OLD||SET?`<b>${t}</b>`:`<button type="button" class="w${Z[k]!==BASE[k]?' new':''}" data-w="${k}" aria-expanded="false" aria-controls="choose">${t}</button>`;
function sentence(){
  const h=$('#h-rule'),named=SET&&!OLD;$('.sell-h').hidden=named;$('#sells').hidden=named;
  if(named){h.innerHTML=`A ready set: ${setName(SET)}${SET.startsWith('Best')?', <span class="q2">practice, on paper</span>':''}.`;$('#second').innerHTML=SET.startsWith('Best')?'Picked from many mixes of these same years, and followed on Portfolio.':`What differs from the rule: ${SW[SET]}. Each part can be set by hand from January 2027.`;return}
  const pl=OLD?'40':Z.place,mw=MW[Z.months].split(', ');
  h.innerHTML=`Hold ${wd('shares',Z.shares+' shares')}: the strongest of the Nifty 500 over ${wd('months',Z.months==='3-6-9'?'3, 6 and 9 months':mw[0])}.`;
  $('#sells').innerHTML=`<li>${pl==='999'?wd('place','never sold for its place'):`past ${wd('place','place '+pl)} of those that pass`}</li><li>more than 20% below its one-year high</li><li>${OLD?'below its 50-day average':'below its 200-day average, when also below its 50-day'}</li>`;
  $('#second').innerHTML=`To pass, and to be bought, a share is at most 20% below its one-year high and above its 50-day average. Reviewed ${wd('review',{1:'every month',2:'every two months',3:'every three months'}[Z.review])}; a sale and its purchase cost ${wd('cost',Z.cost+'%')}.${OTHER?` <b>One rule more: ${PL[OTHER].replace(/^(Buy|Sell): /,(m,a)=>a.toLowerCase()+' ')}.</b>`:''}`}
/* the list as a strip of places: what is bought, what is kept, what is sold */
function strip(){const h=$('#strip');if(SET&&!OLD){h.hidden=true;return}h.hidden=false;const n=+Z.shares,p=OLD?40:+Z.place,none=p===999;
  const draw=()=>{const w=h.clientWidth;if(w<100)return;const k=200,X=i=>i/k*w,g=w/k;let s='';const seg=(a,z,c,o)=>{for(let i=a;i<z;i++)s+=R(X(i),4,Math.max(.8,g-1),24,c,`opacity="${o}"`)};
    seg(0,n,OR,1);seg(n,none?k:Math.min(k,p),OR,.36);if(!none)seg(p,k,I2,.28);if(!none&&p<k)s+=VL(X(p),0,34,'stroke:var(--ink);stroke-width:2');
    const a='bought: the first '+n,b=none?'kept, whatever its place':'kept to place '+p,x=none?w/2:clampf(w<420?134:150,X(p)-70,w-190);s+=T(0,48,a,'oy')+T(x,48,b,'st')+(none?'':T(w,48,w<420&&x>150?'':'then sold','','end'));
    h.innerHTML=`<div class="plot"><svg viewBox="0 0 ${w} 54" height="54" role="img" aria-label="Places among those that pass, the strongest left: ${n} are bought, ${none?'none is sold for its place':'those past place '+p+' are sold'}">${s}</svg></div>`};draw();h._ro?.disconnect();let lw=h.clientWidth;h._ro=new ResizeObserver(()=>{if(h.clientWidth!==lw){lw=h.clientWidth;draw()}});h._ro.observe(h)}
const PLC=D.places,dbl=(a,z)=>{const q=PLC.filter(r=>r[0]>=a&&r[0]<=z);return Math.round(q.reduce((s,r)=>s+r[2],0)/q.reduce((s,r)=>s+r[1],0)*100)};
const CH={shares:['How many shares?',['5','10','15','20','25','30','40'],v=>v,`Only the first five? On the day they were bought, the ones that doubled looked like the rest: ${dbl(1,5)} of 100 in places 1 to 5, ${dbl(6,10)} in places 6 to 10, ${dbl(11,99)} further down.`],
  place:['Sell past which place?',['20','30','40','60','90','120','180','999'],v=>v==='999'?'no such rule':v,'Place 1 is the strongest of those that pass.'],
  months:['Strongest over which months?',Object.keys(MW),v=>MS[v],'Strength is a share’s rise over these months, set against its swings. In the rule five spans count together: 1, 3, 6, 9 and 12 months.'],
  cost:['What do a sale and its purchase cost?',['0.1','0.3','0.5','1.0'],v=>v+'%','Fees, taxes on the trade, and the gap between buying and selling price; counted from 2010 on.'],
  review:['How often is the list reviewed?',['1','2','3'],v=>({1:'every month',2:'every two months',3:'every three months'}[v]),'By trading days, or on a day of your own: from January 2027.']};
let openW=null;
function choose(k){const b=$('#choose'),w=$(`.w[data-w="${k}"]`);if(openW===k){shut();return}$$('.w').forEach(e=>e.setAttribute('aria-expanded',e===w));openW=k;const[t,o,f,n]=CH[k];
  b.innerHTML=`<div class="top"><b id="cht">${t}</b><button class="xb" type="button" data-x aria-label="Close"><svg class="ic"><use href="#i-x"/></svg></button></div><div class="opts">${o.map(v=>`<button type="button" class="opt" data-v="${v}" aria-pressed="${Z[k]===v}">${f(v)}${v===BASE[k]?'<small>in the rule</small>':''}</button>`).join('')}</div><p class="fine">${n}</p>`;
  b.hidden=false;b.setAttribute('aria-labelledby','cht');const c=$('#saycol').getBoundingClientRect(),r=w.getBoundingClientRect();b.style.top=(r.bottom-c.top+8)+'px';$('.opt[aria-pressed=true]',b)?.focus({preventScroll:true})}
function shut(back){const k=openW;openW=null;$('#choose').hidden=true;$$('.w').forEach(e=>e.setAttribute('aria-expanded','false'));if(back&&k)$(`.w[data-w="${k}"]`)?.focus({preventScroll:true})}

/* ---- what it gave, what it took: pairs of bars ---- */
function gain(){const [st]=['var(--stripe)'],row=(t,u,a,b,A,B,mx)=>`<div class="gr"><dt>${t}${u?`<small>${u}</small>`:''}</dt><dd><span><i style="inline-size:calc((100% - 5.6rem)*${Math.abs(a)/mx})"></i><b>${A}</b></span><span class="m"><i style="inline-size:calc((100% - 5.6rem)*${(b||0)/mx})"></i><b>${B}</b></span></dd></div>`,f=F.fall,m=F.mk,Y=D.years;
  $('#gain').innerHTML=`<h2 class="h3">What it gave, and what it took</h2><p class="keys"><span><i class="key yours"></i>The rule</span><span><i class="key mkt"></i>Nifty 500</span></p><h3 class="gh">It gave <small>longer is more gain</small></h3><dl>${
   row('A year, since July 1999','',F.jan[0][0],F.jan[0][1],f1(F.jan[0][0])+'%',f1(F.jan[0][1])+'%',28)+
   row('An average month while the index rose',`over 2%, ${m[0][2]} months`,m[0][0],m[0][1],pc(m[0][0]),pc(m[0][1]),8)+
   row('An average month while it hardly moved',`within 2%, ${m[1][2]} months`,m[1][0],m[1][1],pc(m[1][0]),pc(m[1][1]),8)}</dl><h3 class="gh">It took <small>longer is more pain</small></h3><dl>${
   row('Deepest fall','',f.jan,f.n,neg(-f.jan),neg(-f.n),72)+
   row('An average month while the index fell',`over 2%, ${m[2][2]} months`,m[2][0],-m[2][1],neg(m[2][0]),neg(m[2][1]),8)+
   row('Weeks with a fifth or more missing','of 100 weeks',f.weeks[0],f.weeks[1],f.weeks[0]+' of 100',f.weeks[1]+' of 100',72)+
   row('Longest wait after a bad start','until whole for good',F.st.long[0],F.st.long[1],F.st.long[0]+' months',F.st.long[1]+' months',80)+
   row('Years with a loss','of 28, two of them part years',Y.filter(y=>y[2]<0).length,Y.filter(y=>y[4]<0).length,Y.filter(y=>y[2]<0).length+' years',Y.filter(y=>y[4]<0).length+' years',28)+
   row('Orders a year','purchases and sales',F.ord.year,0,F.ord.year+' orders','once',112)}</dl>`}

/* ---- the answer: always in this order ---- */
const alone=()=>{const a=[...diffs().filter(k=>k!=='cost').map(k=>one1(k,Z[k])),...(OTHER?[OTHER]:[])].filter(n=>C[n]);return a.length?`<p class="oh">Each one alone was tested</p><div class="alone">${a.map(n=>`<button type="button" class="row" data-ch="${n}"><span><b>${PL[n]}</b>, nothing else changed</span><small>${C[n][3]}</small></button>`).join('')}</div>`:''};
const odd=(nm,n,l,y,y0)=>`<div class="odd"><span class="nm">${nm}</span><b class="of num">${n}<small> of 100</small></b><span class="meter" style="--n:${n}"><i></i></span><span class="nt"><b>${cap(grade(n))}:</b> ${Math.abs(l)<.05?'level':Math.abs(l).toFixed(1)+' points a year '+(l>=0?'ahead':'behind')}.</span></div>`;
const CLEAR=`<details class="clear"><summary>What does “clearly” mean?</summary><p class="fine">We cut the past into pieces of a year and put them together again by chance, many times. Clearly ahead: in 90 or more of every 100. Clearly behind: in 10 or fewer. The upright line stands at 90; it is needed in both.</p></details>`;
function answer(){
  const r=result(),g=$('#gain'),a=$('#answer'),live=r.kind==='live',sp=$('#setpic'),pic=r.kind==='set'&&!OLD&&r.row.y!=null?'c-set':r.kind==='tested'&&diffs()[0]==='shares'&&diffs().length===1?'c-five':'',FIG=pic?`<figure class="viz" id="${pic}"></figure>`:'';sp.innerHTML=phone.matches?'':FIG;g.hidden=!live;a.hidden=live;if(live)return;
  const id=OLD?'':SET||OTHER||JSON.stringify(Z),count=!OLD&&r.kind!=='cost';if(count&&!tried.includes(id))tried.push(id);const nth=tried.indexOf(id)+1;
  const from={shares:'20 shares',place:'place 90',months:'these months',cost:'0.3%',review:'every month'},to={shares:Z.shares+' shares',place:Z.place==='999'?'no such rule':'place '+Z.place,months:MW[Z.months],cost:Z.cost+'%',review:CH.review[2](Z.review)};
  const what=OLD||SET?`Instead of the rule from January 2027: <b>${r.what}</b>`:'Changed: '+[...diffs().map(k=>`<s>${from[k]}</s> → <b>${to[k]}</b>`),...(OTHER?[`one rule more: <b>${PL[OTHER]}</b>`]:[])].join(', ');
  const top=`<p class="chg"><span>${what}</span><button class="btn back" type="button" data-back><svg class="ic"><use href="#i-back"/></svg><span><span class="slim">Back</span><span class="wide">Back to the rule</span></span></button></p>`;
  const ch=F.ch,nthp=`<p class="sure nth">${count?`<b>Your ${ord(nth)} try.</b> We have tried about ten thousand: among so many, some look good by luck alone.`:'<b>We have tried about ten thousand sets of rules.</b> Among so many, some look good by luck alone.'} Of the ten changes that looked best before 2010 only ${num(ch.ten)} stayed ahead. <a href="#before">Before you change a rule</a></p>`;
  if(r.kind==='none'){a.innerHTML=top+`<h2 class="verd">Not tested.</h2><p class="why">Two changes at once were tested only for the number of shares together with the months. Their results do not add up, so none is guessed.</p>${alone()}${nthp}`;return}
  if(r.kind==='cost'){const c=F.rows.find(q=>q[0]===+Z.cost)[3],b=F.costs[0],dn=c<b;a.innerHTML=top+`<h2 class="verd">${dn?'Less':'More'} is left.</h2><p class="why">The same shares on the same days, only trading costs ${dn?'more':'less'}. That is arithmetic, not luck: since 2010 ${f1(c)}% a year instead of ${f1(b)}%.</p><figure class="viz" id="c-left"></figure><p class="fine">Before 2010 the cost is not changed: 1% to 3% in both. No odds stand here, and no try is counted.</p>`;
    pairs('#c-left',[['Since 2010','',b,c]],{max:28,un:1,lw:110,c2:INK,t2:'st',label:`% a year since 2010: at 0.3% ${b}, at ${Z.cost}% ${c}`,cap:`orange: at 0.3%, the test. Dark: at ${Z.cost}%.`});return}
  if(r.kind==='set'&&r.row.y==null){a.innerHTML=top+'<h2 class="verd">No result here.</h2><p class="why">“Best mix” is practice, on paper. It was picked from many mixes of these same years, so its past result would mislead. Its live months stand on <a href="portfolio.html">Portfolio</a>.</p>'+nthp;return}
  const f=facts(r.row),b=grade(f.ob),c=grade(f.os),fresh=r.kind==='set';
  const why=f.v==='worse'?'It fell clearly behind before 2010, and again since. That is rarely luck.':f.v==='passes'?`Clearly ahead before 2010, and again since, also at double costs and on four of five buying days. It can still be luck: we have tried about ten thousand.`:(b===c?'The difference is no larger than luck makes.':`${cap(b)} before 2010, ${c} since. It must hold in both.`)+' This does not mean the same: falls and orders can differ a lot.';
  const inn=f.y>=F.ruler[0]&&f.y<=F.ruler[1];
  a.innerHTML=top+`<h2 class="verd">${f.v==='worse'?'Worse.':f.v==='passes'?'Better, on paper.':'Cannot tell.'}</h2><p class="why">${why}</p>
   <p class="oh">In how many of 100 reshuffled pasts it comes out ahead</p><div class="odds2">${odd('Before 2010',f.ob,f.lb)}${odd('Since 2010',f.os,f.ls)}</div>${CLEAR}
   <figure class="viz vizr" id="c-ruler"></figure>
   <dl class="facts2 num"><div><dt>Deepest fall</dt><dd>${p0(f.fall)} <small>the rule ${p0(F.fall.jan)}</small></dd></div><div><dt>Orders a year, about</dt><dd>${Math.round(f.buys*2)} <small>the rule ${F.ord.year}</small></dd></div></dl>
   ${phone.matches?FIG:''}${nthp}<p class="fine">${fresh?'':'A changed rule has no growth line yet: it is worked out in January 2027. '}${OLD?'':'All other pictures on this page stay with the rule from January 2027.'}</p>`;
  ruler(f.y,inn,f.five);if($('#c-set'))setLine(r.row,r.what);if($('#c-five'))five()}
/* the ruler: our own buying day moved */
function ruler(v,inn,avg){const[r0,r1]=F.ruler;frame($('#c-ruler'),{label:`A ruler of returns a year. Moving only our own buying day gives ${r0} to ${r1}%. This one: ${v}%`,
  draw:(w,m)=>{const x0=m+2,x1=w-m-2,n0=10,n1=34,x=u=>x0+(clampf(n0,u,n1)-n0)/(n1-n0)*(x1-x0),y=52,[f,d]=stripe();let s=d+H(x0,x1,y,'base');for(let u=n0;u<=n1;u+=5)s+=VL(x(u),y,y+5,'stroke:var(--ink2);stroke-width:1')+T(x(u),y+20,u+'%','',u===n0?'start':'middle');
    s+=R(x(r0),y-18,x(r1)-x(r0),18,f,'opacity=".6"')+D.days.map(q=>VL(x(q[1]),y-18,y,'stroke:var(--yours);stroke-width:1')).join('');
    const near=x(v)>x(r0)-150&&x(v)<x(r1)+8;const rt=near&&x(v)<=x(27),lx=rt?x(r1)+6:x(r0)-6,an=rt?'start':'end';s+=w<NAR&&rt?T(lx,y-18,'our','oy',an)+T(lx,y-3,'buying day','oy',an):T(lx,y-5,'our buying day','oy',an);
    s+=`<path d="M${x(v)} ${y+1}l-7 -14h14z" style="fill:var(--ink);stroke:var(--bg);stroke-width:2;paint-order:stroke"/>`+T(clampf(x0+40,x(v),x1-40),y-24,f1(v)+'% a year','v','middle',hal());return{h:y+26,svg:s}},
  cap:(inn?'<b>Inside the striped band it says nothing:</b> ':'<b>Outside the striped band, which is not yet proof.</b> The band: ')+`moving only our own buying day gives ${f1(r0)}% to ${f1(r1)}% a year. ${avg?`This change: the average of five buying days, on which the rule made ${f1(D.F.mean5)}%.`:`On this same day the rule made ${f1(F.jan[0][0])}%.`}`})}
/* a ready set has its months: a growth line and its years */
function setLine(s,name){const A=s.me,B=SETS['Live rules'].me,C2=D.ixme,n=A.length,TM=D.me.map(m=>ms(m.length>7?m:mEnd(m)));
  frame($('#c-set'),{n,read:'Read the growth month by month',label:'Growth since July 1999: '+name+', the rule from January 2027, the Nifty 500',tip:i=>({h:i?monL(D.me[i]):'July 1999, the start',r:[[INK,times(A[i])+' times',P()?'this set':name,''],[OR,times(B[i])+' times',P()?'from Jan 2027':'from January 2027','dash'],[BL,times(C2[i])+' times','Nifty 500','thin']]}),
   how:'dark: this set. Orange: the rule from January 2027.',table:{head:['Year',name,'From January 2027','Nifty 500'],rows:D.years.map((y,i)=>[y[0]+part(y[0]),pc(s.years[i]),pc(y[2]),pc(y[4])])},
   draw(w,g){const h=w<440?190:220,x0=g+44,x1=w-g-4,X=i=>lin(TM[0],TM[n-1],x0,x1)(TM[i]),lo=Math.log10(45),hi=Math.log10(Math.max(...A,...B)*1.4),Y=v=>h-22-(Math.log10(v)-lo)/(hi-lo)*(h-30);let q='';[[100,'1'],[1000,'10×'],[10000,'100×']].forEach(([v,t])=>q+=H(g,x1,Y(v))+T(g,Y(v)-4,t));[2000,2010,2020].forEach(y=>q+=T(lin(TM[0],TM[n-1],x0,x1)(ms(y+'-01-01')),h-4,y,'','middle'));const p=a=>a.map((v,i)=>[X(i),Y(v)]);
    return{h,svg:q+solid(p(C2),'style="stroke-width:1.75"')+dashed(p(B),1)+`<path d="${pathOf(p(A))}" style="fill:none;stroke:var(--ink);stroke-width:2.25;stroke-linejoin:round"/><g class="cur"></g>`,x:X,top:6,bot:h-22,cur:i=>VL(X(i),6,h-22)+tip(X(i),Y(C2[i]),BL)+tip(X(i),Y(B[i]),OR)+tip(X(i),Y(A[i]),INK)}}})}
const times=v=>v<1000?f1(v/100):Math.round(v/100).toLocaleString('en-IN');
/* gain and pain by number of shares: stands in the answer when that number is changed */
function five(){const st0=D.steps.shares,G=[5,10,15,20,25,30,40].map(k=>{const r=st0.find(q=>q[0]===String(k));return r?[k,r[1],r[3]]:[20,F.mean5,-F.fall.jan]}),on=+Z.shares;
  frame($('#c-five'),{n:7,read:'Read the numbers of shares',label:'By number of shares: what it gave a year upwards, the deepest fall downwards',rest:(q=>({h:q[0]+' shares',r:[[OR,f1(q[1])+'%','a year','str'],[I2,p0(q[2]),'deepest fall','bx']]}))(G.find(q=>q[0]===on)),tip:i=>({h:G[i][0]+' shares',r:[[OR,f1(G[i][1])+'%','a year','str'],[I2,p0(G[i][2]),'deepest fall','bx']]}),how:`above the number of shares what it gave a year, below it how far it once fell. Average of five buying days, on which twenty shares made ${f1(F.mean5)}. From 15 to 40 the results cannot be told apart.`,
   draw:(w,m)=>{const h=phone.matches?200:168,x0=m,x1=w-m,g=(x1-x0)/7,X=i=>x0+g*(i+.5),z=phone.matches?88:78,U=v=>z-10-v/30*(z-30),V=v=>z+12-v/84*(h-z-14),bw=Math.min(52,g*.7),[f,d]=stripe();let s=d;G.forEach((q,i)=>{const o=q[0]===on||q[0]===20?1:.55;s+=R(X(i)-bw/2,U(q[1]),bw,z-10-U(q[1]),f,`opacity="${o}"`)+R(X(i)-bw/2,z+12,bw,V(q[2])-z-12,I2,`opacity="${o*.7}"`)+T(X(i),U(q[1])-5,f1(q[1]),'n','middle')+T(X(i),V(q[2])-7,Math.abs(q[2]).toFixed(0)+'%','st','middle',`style="fill:var(--bg)"`)+T(X(i),z+6,q[0],q[0]===on?'v':'n','middle')});
    return{h,svg:s+'<g class="cur"></g>',x:X,top:4,bot:h-2,cur:i=>`<rect x="${X(i)-g/2+1}" y="4" width="${g-2}" height="${h-6}" style="fill:none;stroke:var(--ink);stroke-width:1.5"/>`}}})}

/* ---- the state changes ---- */
let tall=0;
function draw(){shut();sentence();strip();answer();const s=$('#slot');if(phone.matches)s.style.minBlockSize='';else{s.style.minBlockSize='';tall=Math.max(tall,s.scrollHeight);s.style.minBlockSize=tall+'px'}$$('#whose input').forEach(i=>i.checked=(i.value==='old')===OLD)}
const say1=()=>$('#say').textContent=$('#answer').hidden?'The rule from January 2027.':($('.verd')?.textContent||'')+' '+($('.why')?.textContent||'');
function to(fn){const was=OLD;fn();draw();if(was!==OLD)whose();say1()}
const base=()=>{Z={...BASE};SET=null;OTHER=null;OLD=false};
$('#saycol').addEventListener('click',e=>{const w=e.target.closest('.w'),o=e.target.closest('.opt'),q=e.target.closest('[data-open]');if(w)choose(w.dataset.w);else if(o){const k=openW;to(()=>{Z[k]=o.dataset.v});$(`.w[data-w="${k}"]`)?.focus({preventScroll:true});seeVerdict()}else if(e.target.closest('[data-x]'))shut(1);else if(q)sheet(q.dataset.open)});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&openW)shut(1)});document.addEventListener('pointerdown',e=>{if(openW&&!e.target.closest('#choose,.w'))shut()});
$('#slot').addEventListener('click',e=>{if(e.target.closest('[data-back]')){to(base);$('.w')?.focus({preventScroll:true})}const c=e.target.closest('[data-ch]');if(c)take(c.dataset.ch)});
/* the verdict must be in sight after a choice, on the phone too; if it is already, nothing moves */
function seeVerdict(){const v=$('.verd');if(!v||v.closest('[hidden]'))return;const r=v.getBoundingClientRect(),lim=innerHeight-(innerWidth<1200?64:0);if(r.bottom+70>lim||r.top<0){const y=$('#saycol').getBoundingClientRect().top-($('#bar').classList.contains('away')||!phone.matches?0:0);const need=r.bottom+90-lim;scrollBy({top:Math.min(need,Math.max(0,r.top-90)),behavior:calm.matches?'instant':'smooth'})}}
const land=()=>{$('#rule').scrollIntoView({block:'start',behavior:'instant'});seeVerdict()};
function take(n){to(()=>{base();const m=/^(stocks|keep to place|months): (.+)$/.exec(n),g=/^grid: (\d+) stocks, months (.+)$/.exec(n),v=/^review: every (\d) months/.exec(n);if(m)Z[{stocks:'shares','keep to place':'place',months:'months'}[m[1]]]=m[2];else if(g){Z.shares=g[1];Z.months=g[2]}else if(v)Z.review=v[1];else OTHER=n});land()}
$('#whose').addEventListener('change',e=>{const o=e.target.value==='old';Z={...BASE};SET=null;OTHER=null;change(()=>{OLD=o;draw();whose();say1()},o?'Now the rules until December 2026':'Now the rules from January 2027')});

/* ---- the sheet: all other rules, the eight sets ---- */
const RG=[['What it may buy',[['List of shares','Nifty 500, as it stood on each date',null,'Six other lists: from January 2027.'],['First and last day','30 June 1999 to 30 November 2026'],['Near the one-year high, for buying','at most 20% below it',/^buy: (within|any)|^at least \d+% below|^20 to 40%/],['Average line, for buying','above its 50-day',/^buy: (no average|above|only if 50)/],['Near the highest price ever','off',null,'With it: how many years of prices are needed first.'],['Never from the largest','off',null,'Leave out the Nifty 50, or the Nifty 100.'],['RSI and other signs','off',/RSI/],['Leave out the wildest, or what rose too fast','off',/volatile|no day over|in a month$|not over/],['Leave out the most traded','off',/most traded/],['Company value, smallest and largest','no limit'],['Least money traded a day','no limit',null,'₹ crore a day; the record has none either.']]],
['How it picks',[['Number of shares','20, or a part of the list',/^stocks/],['Months and weights of the score','1, 3, 6, 9 and 12 months',/^months/],['Number of shares together with the months','20, five spans',/^grid/],['Rise set against its swings, or plain rise','against its swings',/^score/],['Must have risen in 6 months','off',/^up at least/],['Strongest sectors only','off',/sectors, 6m/],['Buy in two steps, or only if twice in the first places','off',/half now|first places twice/]]],
['When it looks, when it sells',[['Place at which a share is sold','90',/^keep to place|^place only|^no place/],['How often it looks','every month, at its end',/^review/],['Average line, for keeping','200-day, when also below the 50-day',/^sell: (no average|below|day)/],['Near the high, for keeping','at most 20% below it',/^sell: (\d+% below|any)/],['Stops','none',/stop|trail/],['Holding time','no limit',/after \d+ months|once doubled/],['Wait before buying back','none',/rebuy|wait 90/]]],
['How the money is split',[['Parts: equal, by calmness, or by score','equal',/^size/],['Most for one share','5% when bought, 15% later',null,'At 5% and 20 shares every share starts at its limit, so equal parts and parts by calmness give the same book. From 7% on the choice matters.'],['Most for one sector','40%',/a sector$/,'If the limit for one share is above the limit for a sector, the sector’s limit rules.'],['Market filter, with a part in cash','off',/index below|^market|all out|no buying/]]],
['Money, costs, orders, the years before 2010',[['Starting amount','large; from ₹50,000 in whole shares'],['Costs','0.3% for a sale and its purchase'],['Tax rates','today’s, in every year'],['Locked shares','wait'],['How orders fill','at the month’s last close'],['Before 2010: a share that failed','sold at half its last price',null,'A guess, named as such.'],['Before 2010: costs of the time','1% to 3% for a sale and its purchase'],['Keep this set under a name','']]]];
const SO=['Live rules','Until December 2026','Best mix (practice)','Middle exit','Low-volatility momentum','Plain return, 12 months','Calmest 20 shares','Like a momentum index'],SW={'Best mix (practice)':'practice, on paper','Live rules':'the rule of this page','Until December 2026':'sold past place 40, or below its 50-day average','Middle exit':'sold past place 60, or below its 100-day average','Low-volatility momentum':'only from the calmer half of the list','Plain return, 12 months':'the rise of twelve months without the last; no filters','Calmest 20 shares':'the shares that swing least; no filters','Like a momentum index':'close to NSE’s Momentum 30, not its exact method'};
const chb=n=>`<button type="button" class="row" data-ch="${n.replace(/"/g,'&quot;')}"><span>${PL[n]}</span><small>${C[n][3]}</small></button>`;
function sheet(kind){const s=$('#sheet'),b=$('#sbody'),all=kind==='all';$('#sheet-h').textContent=all?'All other rules':'Eight ready sets';$('.find',s).hidden=!all;$('#find').value='';
  if(all){b.innerHTML='<p class="fine">The rule stands beside each name. What was tested can be touched: the answer comes in words first. What has no test yet can be set from January 2027.</p>'+RG.map(([g,rs],i)=>`<details class="grpd"${i===0?' open':''}><summary>${g}<small>${rs.length} settings</small></summary>${rs.map(([n,t,re,note])=>{const hit=re?D.chg.filter(c=>re.test(c[0])&&!(n.startsWith('Stops')&&/200-day$|market/.test(c[0]))).map(c=>c[0]):[];return`<div class="setg" data-n="${n.toLowerCase()}"><p><b>${n}</b>${t?` <span>${t}</span>`:''}</p>${note?`<p class="fine">${note}</p>`:''}${n==='Costs'?'<p class="fine">In the sentence it can be changed.</p>':n==='Locked shares'?`<p class="fine">Trading anyway ${f1(D.locked[0].a_year)}% a year, waiting only if stuck all day ${f1(D.locked[2].a_year)}%, waiting ${f1(D.locked[1].a_year)}%.</p>`:hit.length?hit.map(chb).join(''):'<p class="fine none">No test of this one alone yet.</p>'}</div>`}).join('')}</details>`).join('')+'<div id="hits" hidden></div>'}
  else b.innerHTML='<p class="fine">In a fixed order and without results: a list sorted by past return would put the luckiest first. The result comes after the choice.</p>'+SO.map(n=>`<button type="button" class="row big1r" data-set="${n}"><span><b>${setName(n)}</b><small>${SW[n]}</small></span></button>`).join('')+'<p class="fine">A set of your own under a name: from January 2027.</p>';
  s.showModal();b.scrollTop=0}
$('#find').addEventListener('input',e=>{const q=e.target.value.trim().toLowerCase(),h=$('#hits');$$('#sbody>.grpd').forEach(g=>g.hidden=!!q);h.hidden=!q;if(!q)return;const r=D.chg.map(c=>c[0]).filter(n=>PL[n].toLowerCase().includes(q)),t=RG.flatMap(g=>g[1]).filter(x=>x[0].toLowerCase().includes(q));h.innerHTML=t.map(x=>`<div class="setg"><p><b>${x[0]}</b>${x[1]?` <span>${x[1]}</span>`:''}</p></div>`).join('')+`<p class="fine">${r.length} of the 165 tested changes</p>`+r.map(chb).join('')});
$('#sheet').addEventListener('click',e=>{const s=$('#sheet');if(e.target===s||e.target.closest('[data-shut]')){s.close();return}const c=e.target.closest('[data-ch]'),q=e.target.closest('[data-set]');if(c){s.close();take(c.dataset.ch)}else if(q){s.close();const n=q.dataset.set;to(()=>{base();if(n==='Until December 2026')OLD=true;else if(n!=='Live rules')SET=n});land()}});

/* ============ before you change a rule: 165 dots, before 2010 across, since then up ============ */
let DOT=null;
{const K=D.chg,pts2=v=>(Math.abs(v)<.05?'':v<0?'−':'+')+f1(Math.abs(v)),btn=()=>{const b=$('#tothis');b.disabled=DOT==null;b.innerHTML=DOT==null?POINT+' a dot to try it in the sentence':'Try it in the sentence: '+PL[K[DOT][0]]+' '+ico('right')};
frame($('#c-chg'),{n:K.length,near:true,rest:{h:'165 single changes',r:[[INK,F.ch.ten+' of 10','that looked best stayed ahead','sq'],[I2,F.ch.rest[0]+' of '+F.ch.rest[1],'of the others were ahead','sq']]},read:'Read the changes one by one',label:'165 changes: points a year against the rule before 2010 across, since 2010 up',
  how:'one dot is one change, in points a year against the rule. Right: better before 2010. Up: better since. Dark: the ten that looked best.<span class="wide"> The rule was chosen knowing both periods, so most fall below its lines.</span>',
  tip:i=>({h:PL[K[i][0]],r:[[K[i][4]?INK:I2,pts2(K[i][1])+' points','before 2010','sq'],[K[i][4]?INK:I2,pts2(K[i][2])+' points','since 2010','sq']]}),
  draw(w,g){const p=w<NAR,x0=g+(p?2:4),x1=w-g-(p?6:12),h=p?340:400,xs=K.map(c=>c[1]),ys=K.map(c=>c[2]),X=lin(Math.min(...xs)-.6,Math.max(...xs)+.8,x0,x1),Y=lin(Math.max(...ys)+.8,Math.min(...ys)-.5,24,h-24),pts=K.map(c=>[X(c[1]),Y(c[2])]);let s='';
    s+=R(X(0),24,x1-X(0),Y(0)-24,'var(--soft)')+H(x0,x1,Y(0),'base')+VL(X(0),24,h-24,'stroke:var(--ink2);stroke-width:1.25');
    [-10,-5].forEach(v=>s+=T(X(v),Y(0)-6,'−'+-v,'','middle'));s+=T(X(0)-6,Y(-10)+5,p?'−10':'−10 points a year','','end')+H(X(0)-4,X(0)+4,Y(-10))+H(X(0)-4,X(0)+4,Y(-5));
    K.forEach((c,i)=>{if(!c[4]&&!c[5])s+=`<circle cx="${pts[i][0].toFixed(1)}" cy="${pts[i][1].toFixed(1)}" r="${p?4:4.5}" style="fill:var(--ink2);fill-opacity:.42"/>`});
    K.forEach((c,i)=>{if(c[5])s+=`<circle cx="${pts[i][0].toFixed(1)}" cy="${pts[i][1].toFixed(1)}" r="5" style="fill:var(--bg);stroke:var(--ink);stroke-width:1.75"/>`});K.forEach((c,i)=>{if(c[4])s+=`<circle cx="${pts[i][0].toFixed(1)}" cy="${pts[i][1].toFixed(1)}" r="6.5" style="fill:var(--ink);stroke:var(--bg);stroke-width:1.5"/>`});
    s+=T(x0,h-4,'← behind before 2010')+T(x1,h-4,p?'ahead →':'ahead before 2010 →','','end')+T(x0,Y(0)-24,'ahead since ↑')+T(x0,Y(0)+20,'behind since ↓')+T(x1,18,'ahead in both','n','end');
    const mi=K.map((c,i)=>i).filter(i=>K[i][5]).reduce((a,b)=>K[b][1]<K[a][1]?b:a);s+=T(pts[mi][0]+12,pts[mi][1]+5,p?'the twenty worst':'the twenty that looked worst','n');
    return{h,svg:s+'<g class="cur"></g>',pts,top:20,bot:h-20,x:i=>pts[i][0],cur:i=>`<circle cx="${pts[i][0]}" cy="${pts[i][1]}" r="9.5" style="fill:none;stroke:var(--ink);stroke-width:2.5"/>`}}});
const r=$('#c-chg .scrub');['pointerup','keyup','pointerdown'].forEach(e=>r.addEventListener(e,()=>requestAnimationFrame(()=>requestAnimationFrame(()=>{DOT=+r.value;btn()}))));btn();$('#tothis').addEventListener('click',()=>DOT!=null&&take(K[DOT][0]));
const tab=q=>{$('#t-tries').innerHTML='<thead><tr>'+['Change','Verdict','Before 2010','Since 2010'].map(h=>`<th scope="col">${h}</th>`).join('')+'</tr></thead><tbody>'+K.map(c=>[PL[c[0]],cap(c[3]),c[7],c[8]]).filter(x=>!q||x[0].toLowerCase().includes(q)).map(x=>'<tr>'+x.map((v,i)=>i?`<td>${v}</td>`:`<th scope="row">${v}</th>`).join('')+'</tr>').join('')+'</tbody>'};tab('');$('#find2').addEventListener('input',e=>tab(e.target.value.trim().toLowerCase()))}

/* ============ from Configuration and the Guide ============ */
$('#found-n').textContent='Tested on 28 November 2026 on the Nifty 500 from January 2010, 20 shares, against the rule until December 2026, which made 18.8% a year there. Each idea was found on this same history, so each figure flatters it. Only months to come can test them.';
$('#found').innerHTML=[['Sell later: 200-day average, place 90','24.4% a year, ahead in both halves; deepest fall 36.8% against 38.7%. Ahead on 21 of 21 lists and sizes.','The rule from January 2027'],['Leave out the last five days','23.1% a year. Ahead on 11 of 21 lists and sizes: no more than half.','Followed on paper since December 2026'],['Both together','27.5% a year. Ahead on 21 of 21.','Followed on paper since December 2026'],['25 or 30 shares','20.0% and 20.8% a year.','Not taken: about the same return, the risk spread wider'],['Without the one-month span','1.0 point a year more alone; nothing over 16 mixtures.','Not taken: no effect'],['At most 30% in a sector','0.9 points a year more; with the last five days left out 0.3 less.','Not taken'],['Keep within 30% of the high','No change.','Not taken'],['No buying far above its usual swings','2.6 points a year more alone, 0.6 less from 2018 to 2026 when joined to the five days.','Failed: the later half'],['Three months must show a rise','0.1 points a year more; it stops 1.6% of purchases.','Failed: no effect'],['A daily stop, 15% below','2.0 to 2.8 points a year less; the deepest fall 3 points shallower.','Failed: it costs more than it saves'],['Strength against the index','As a filter nothing; as a daily sale 8.5 to 12 points a year less.','Failed'],['Other rules for other markets','It would change little.','Failed']].map(r=>`<div><h3>${r[0]}</h3><p>${r[1]}</p><p class="vw">${r[2]}</p></div>`).join('');
$('#weights').innerHTML='<div><h3 class="h4">The weights of the five spans</h3><figure id="c-w" class="viz"></figure><p class="say">NSE’s Nifty200 Momentum 30 and MSCI’s momentum indices use only 6 and 12 months, half and half, and leave out the latest month. NSE sets the rise against the daily swings of 12 months, MSCI against the weekly swings of three years. This score sets each span against its own swings.</p></div><div><h3 class="h4">Why not skip the last days?</h3><p class="say">A version that leaves out the last five days is followed on paper since December 2026, on Portfolio. Over these 27 years: <button class="lk on-link" type="button" data-ch="months: live, last 5 days left out">cannot tell</button></p><h3 class="h4 gap">Why bring back to equal parts twice a year, not every month?</h3><p class="say">In a test of 8 November 2026 the monthly way made 15.4% a year after tax, the six-monthly 15.3%, with far fewer orders: Nifty 500 from 2010, the rule until December 2026. Over 27 years, every month: <button class="lk on-link" type="button" data-ch="size: equal every month">cannot tell</button></p><h3 class="h4 gap">Why not more money in the calm ones?</h3><p class="say">Each share’s part would be one over its swings of the last 63 days. <button class="lk on-link" type="button" data-ch="size: by inverse volatility">Cannot tell</button></p></div>';
$('#weights').addEventListener('click',e=>{const b=e.target.closest('[data-ch]');if(b)take(b.dataset.ch)});
frame($('#c-w'),{label:'Weights of the score: 1 month 10%, 3 months 30%, 6 months 30%, 9 months 20%, 12 months 10%',draw(w,g){const V=[['1 month',10],['3 months',30],['6 months',30],['9 months',20],['12 months',10]],x0=g,x1=w-g,cw=(x1-x0)/5,Y=lin(34,0,8,110);let s='';V.forEach(([t,v],i)=>s+=R(x0+cw*i+4,Y(v),cw-8,Y(0)-Y(v),I2,'rx="2"')+T(x0+cw*(i+.5),Y(v)-5,v+'%','v','middle')+T(x0+cw*(i+.5),128,t,'','middle'));return{h:136,svg:s+H(x0,x1,Y(0),'base')}}});
$('#restlist').innerHTML=[['What it may buy',['The Nifty 500 as it stood on each date.','No smallest size of trading a day, and none of the company’s value.','Strength: the rise over 1, 3, 6, 9 and 12 months, each set against its swings.']],['How the money is split',['Equal parts: at most 5% in a share when it is bought. A winner may run to 15%.','At most 40% in a sector.','Twice a year, at the end of March and September, every share is brought back to an equal part.','At 5% and 20 shares each starts at its limit: parts by calmness or by score would change nothing.']],['Calendar, cost, orders',['Ranked on the month’s second-last close, bought and sold at its last.','A sale and its purchase cost 0.3% together since 2010, 1% to 3% before.','A share locked at its price limit waits.','Money without a share waits in cash, at 0%.']]].map(([h,l])=>`<div><h3 class="h4">${h}</h3><ul class="blind">${l.map(t=>`<li>${t}</li>`).join('')}</ul></div>`).join('');
$('#ten').innerHTML=[['Shares that are gone','Checked','203 of 203 rebalances picked from the Nifty 500 as it stood that day, leavers included; the long file prices all 1,537 stocks the lists ever named.'],['Looking ahead','Checked','Ranked on the month’s second-last close, bought at its last close; the first day the book earns is the next month’s first session. Index lists are used from their effective date, and a stock is scored only against that date’s members.'],['Shares that stopped trading','Checked','Valued at their last price. 7 sales used a price 6 to 18 sessions old, 2010 to 2012: stocks taken over or delisted, sold at their last price.'],['Cash','Checked','At April 2020’s rebalance only 10 stocks passed the rules. The rest of the book sat in cash at 0% until the next rebalance.'],['The index before February 2012','Checked','Nifty 500 closes before 21 Feb 2012 come from an outside dataset, compared with NSE’s own history on every session (27 Dec 2026): none is off by more than 0.1%.'],['Costs','Soft spot','0.3% for a sale and its purchase: about 0.22 statutory, the rest for the spread, which has not been measured. The last book’s sale is not charged. Before 2010 the costs, and the half price of a failed share, are a guess.'],['Tax','Soft spot','Not in any figure except those named “after tax”. A monthly book realises most gains within a year.'],['Rules chosen after looking','Soft spot','The record’s rules were settled while this history was on screen, and the selling rule of January 2027 was picked on it. Only months after a rule was fixed test it: they stand on Portfolio.'],['Sector limit','Not checked','Uses today’s sector labels for every year, not the label of the day (labels from outside NSE’s lists are dated only from 4 Dec 2026).'],['A second source for the result','Not checked','Worked out again by a second program of ours, written from the rules alone (27 Dec 2026): the same trades, and within 0.1 points a year. No outside source.']].map(([n,s,t])=>`<div><h3>${n}</h3><p class="vw">${s}</p><p>${t}</p></div>`).join('');
$('#blind').innerHTML=['What comes next.','What anyone really earned.','Small sums in whole shares.','Dividends before 2003, and the tax on dividends at your own rate. Since 2010 with dividends: '+f1(F.div[0])+'% a year, the Nifty 500 '+f1(F.div[1])+'%.','Whether you would have held on.','The site’s own three lists: all results here are of the Nifty 500. The Nifty Total Market began only in October 2021, so it cannot stand beside 27 years.'].map(t=>`<li>${t}</li>`).join('');

/* ============ files, made on the spot from what the page holds ============ */
$('#files').addEventListener('click',e=>{const b=e.target.closest('[data-file]');if(!b)return;const q=v=>/[",\n]/.test(v)?'"'+String(v).replace(/"/g,'""')+'"':v,csv=b.dataset.file==='buys'?[['Share','Sector','Size','Bought','Place when bought','Sold','Closed because','Own result %','Points for the book','Days held','Share one month after the sale %','Bought instead, one month %'],...D.buys.map(r=>[D.names[r[0]],r[12],r[13],r[1],r[4],r[2]||'held',RUL[r[5]],r[3],r[7],r[8],r[9]??'',r[10]??''])]:[['Rule','From January 2027','Until December 2026'],['List','Nifty 500 as it stood on each date','the same'],['Shares held',20,20],['Sold past place',90,40],['Sold below its one-year high by more than','20%','20%'],['Sold below its average','200-day, when also below the 50-day','50-day'],['Bought only within … of the one-year high','20%','20%'],['Bought only above its average','50-day','50-day'],['Most in a share when bought','5%','5%'],['Most in a sector','40%','40%'],['Cost of a sale and its purchase since 2010','0.3%','0.3%'],['Prices to','2026-11-30','2026-11-30']];
  const a=el('a');a.href=URL.createObjectURL(new Blob(['\ufeff'+csv.map(r=>r.map(q).join(',')).join('\r\n')],{type:'text/csv'}));a.download=b.dataset.file==='buys'?'backtest_purchases.csv':'backtest_rule.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000)});

/* ---------- the parts wake ---------- */
const fold=folds();fold();gain();whose();
/* the run is monthly: when the last price is older than two months and a half, the date in the bar says so */
{const old=Math.floor((Date.now()-T1)/864e5);if(old>75){const a=$('.asof a');a.classList.add('old');a.insertAdjacentHTML('beforeend',`<span class="late">${old} days old: a run is missing</span>`)}}
theBuys();draw();header();holds('.rulegrid','.gr');slimBar();
tabs([['top','#falls'],['still','#luck'],['self','#buys'],['rule','#before'],['self','#trust']]);
phone.addEventListener('change',()=>{fold();tall=0;draw();whose();$$('figure').forEach(f=>f._paint?.())});
