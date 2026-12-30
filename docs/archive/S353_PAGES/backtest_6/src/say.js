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
