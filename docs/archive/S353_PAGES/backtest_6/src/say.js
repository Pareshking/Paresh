/* THE SENTENCES. Every one with a figure is filled from the data and says the opposite when the figures turn. say() runs again when the reader takes the other set of rules.
   Three drawers, so that a figure of one set of rules can never stand under the other:
   G  the facts of the set that is chosen at the top (D.R.jan or D.R.old, both worked out by facts.py)
   F  what is the same under both: the index, the count of tries
   J  what was counted only for the rules from January 2027. only() prints it, and only inside a part marked data-only="jan"; the page itself writes the name of the rules on every such part when the other set is chosen */
const D=DATA,F=D.F,J=D.J,RJ=D.R.jan,RO=D.R.old,OR='var(--yours)',BL='var(--mkt)',INK='var(--ink)',I2='var(--ink2)';
/* the exchange's sector names in the short words of every page (Sectors, common.js) */
const SECN={'Financial Services':'Finance','Capital Goods':'Capital goods','Fast Moving Consumer Goods':'Everyday goods','Information Technology':'Technology','Automobile and Auto Components':'Automobiles','Consumer Durables':'Household goods','Metals & Mining':'Metals and mining','Oil, Gas & Consumable Fuels':'Oil and gas','Construction Materials':'Building materials','Consumer Services':'Consumer services','Realty':'Property','Telecommunication':'Telecom','Media, Entertainment & Publication':'Media','Forest Materials':'Forest products'};
let OLD=false; // false: the rules from January 2027; true: those until December 2026
let G=RJ;
const NM=['rules from January 2027','rules until December 2026','Nifty 500'],SH=['from January 2027','until December 2026','Nifty 500'];
const ms=s=>Date.UTC(+s.slice(0,4),+s.slice(5,7)-1,+(s.slice(8,10)||1)),T0=ms('1999-06-30'),T1=ms(F.last),LASTY=+F.last.slice(0,4),NMON=D.months.length,YRS=Math.floor(NMON/12);
const mon=s=>MON[+s.slice(5,7)-1].slice(0,3)+'\u00a0'+s.slice(0,4),monL=s=>MON[+s.slice(5,7)-1]+'\u00a0'+s.slice(0,4),LASTDAY=longDay(F.last)+'\u00a0'+LASTY;
const f1=v=>(v<0?'-':'')+(Math.round(Math.abs(v)*10+1e-7)/10).toFixed(1),neg=(v,p=1)=>(v<0?'\u2212':'')+Math.abs(v).toFixed(p)+'%',pc=(v,p=1)=>sg(v,p),p0=v=>Math.round(Math.abs(v)+1e-7)+'%',mn=v=>(v<0?'\u2212':'')+Math.abs(v).toFixed(1);
const inr=n=>'\u20B9'+Math.round(n).toLocaleString('en-IN'),big=v=>v>=100?'+'+Math.round(v).toLocaleString('en-IN')+'%':pc(v);
/* a sum in lakh: from a hundred lakh on it is said in Cr */
const tms=n=>n===1?'once':n?num(n)+' times':'never';
const money=l=>l>=99.5?'\u20B9'+(l/100).toFixed(1)+' Cr':'\u20B9'+(l<9.95?l.toFixed(1):Math.round(l))+' lakh';
/* a loss in a word, where a word fits */
const share=v=>{const a=Math.abs(v);return a>=64&&a<=69?'two thirds':a>=31&&a<=35?'a third':a>=48&&a<=52?'half':a>=39&&a<=43?'two fifths':a>=24&&a<=27?'a quarter':Math.round(a)+'%'};
const than=(a,b,t=.75)=>a-b>t?1:b-a>t?-1:0;
const NN='Nifty\u00a0500',YJ='the rules from January\u00a02027';
const only=(n,h)=>$$(`[data-t="${n}"]`).forEach(e=>{const ok=!OLD||e.closest('[data-only="jan"]');e.innerHTML=ok?h:'';e.toggleAttribute('hidden',!ok||!h)});
const partYear=y=>y[1]<12,span2=(a,b)=>a.slice(0,4)===b.slice(0,4)?MON[+a.slice(5,7)-1]+' to '+monL(b):monL(a)+' to '+monL(b);
const does=(a,b,t)=>than(a,b,t)>0?'ahead':than(a,b,t)<0?'behind':'level';
function say(){
  G=OLD?RO:RJ;
  const P=G.pairs,dp=G.deep,lf=G.lastfall,own=G.own,lead=P[0][0]-P[0][1],l3=P[2][0]-P[2][1],n=NMON;
  put('kick',`<b>Backtest</b><span class="wide"> 20 of the ${NN}, picked once a month by rule; our own list picks from 750.</span><span class="slim">20 of the ${NN}, monthly, by rule</span>`);
  $('#h1').innerHTML=`<span>${lead>3?'Far ahead':lead>.75?'A little ahead':lead<-.75?'Behind the index':'Level with the index'} <em class="paper">on paper</em> since 1999.</span> <span>The last three years: ${Math.abs(l3)<G.either?'too close to call':l3>0?'ahead as well':'behind'}.</span>`;
  put('intro',`<b>On paper, no real money. Nobody held it:</b> worked out afterwards, on past prices. ${OLD?'These rules were settled with the years since 2010 on the screen, which flatters the result; the years before were first tested in December\u00a02026.':'The selling rule was picked on this same history, which flatters the result.'}`);
  /* the last three years hang on the buying day: beside our own day the average of five, and how it stands to the index */
  const t5=than(G.three5,P[2][1]),five3=`<tfoot><tr><td colspan="3">Our own buying day. The average of five buying days is <b>${f1(G.three5)}%</b>, ${t5>0?'ahead of':t5<0?'behind':'level with'} the index.</td></tr></tfoot>`;
  $('#pairs').innerHTML=`<caption><span class="wide">What it would have made, </span>% a year, before tax, without dividends</caption><thead><tr><td></td><th scope="col"><i class="key yours"></i>The rule</th><th scope="col"><i class="key mkt"></i>${NN}</th></tr></thead><tbody>`+[['Since July 1999',YRS+' years'],['Since <span class="wide">January</span><span class="slim">Jan</span> 2000','without the first half\u2011year'],['<span class="wide">The last</span><span class="slim">Last</span> three years','to '+monL(F.last)]].map(([a,b],i)=>`<tr><th scope="row">${a}<small${i===1?' class="stay"':''}>${b}</small></th><td><b>${f1(P[i][0])}%</b><i style="--v:${Math.max(0,P[i][0])/30}"></i></td><td><b>${f1(P[i][1])}%</b><i class="m" style="--v:${Math.max(0,P[i][1])/30}"></i></td></tr>`).join('')+'</tbody>'+five3;
  /* every fall of more than half is said, the rule's and the index's; how long: the first of the rule's, from its high until it was back there */
  const half=a=>a.filter(r=>-r[3]>50),hr=half(own),hi=half(F.ixfall.own),depths=a=>and(a.map(r=>p0(r[3]))),brief=a=>a.map(r=>p0(r[3])).join(', '),often=n=>n===1?'once':n===2?'twice':num(n)+' times',lasted=r=>Math.round((ms(r[2])-ms(r[0]))/864e5/30.44);
  put('deep',hr.length>1?`<b class="wide">${cap(often(hr.length))} it lost more than half: ${depths(hr)}, the index ${hi.length===hr.length?depths(hi):hi.length?often(hi.length)+': '+depths(hi):'never'}.</b><span class="wide"> The first ${hr[0][2]?`took ${lasted(hr[0])} months to mend`:'is not whole again yet'}.</span><b class="slim">${cap(often(hr.length))} it lost over half: ${brief(hr)}; index ${hi.length?brief(hi):'never'}.</b>`
    :`<b>Once it lost ${p0(dp.pct)}, the index ${hi.length>1?often(hi.length)+' more than half: '+depths(hi):p0(F.ixfall.pct)}.</b> It ${dp.whole?`was whole again after ${dp.months} months`:'is not whole again yet'}.`);
  const [a0,a1]=G.lakh,[i0,i1]=F.ixlakh;
  put('lakh',`<b>₹1\u00a0lakh would have become ${money(a0)}, after tax ${money(a1)}; in the index ${money(i0)} and ${money(i1)},</b> for someone who added nothing, took nothing out and never stopped for ${YRS} years.`);
  put('fresh','<span class="slim">Our own list picks from 750 shares, not 500. </span>'+(OLD?'<b>A share that closed at its price limit waits here until it can be traded.</b> Until December it did not.':`<b>Our page until December said ${f1(J.fresh[0])}%.</b> Here the same rule, begun anew at the end of 2009, makes ${f1(J.fresh[1])}% a year${AFTER?', both before tax':''}: a share that closed at its price limit now waits until it can be traded.`));
  /* the fall */
  put('fall-h',`Once it lost ${share(dp.pct)}. ${dp.whole?`It was back at that high after ${dp.months} months.`:'It has not been back at that high since.'}`);
  put('fall-1',`It lost ${p0(dp.pct)} from ${monL(dp.from)} to ${monL(dp.low)}, and ${dp.whole?'was whole again in '+monL(dp.whole):'was not whole again by '+LASTDAY}. The ${NN} lost ${p0(F.ixfall.pct)}.${AFTER?` These are before tax. After tax the rule’s fall was <b>${f1(G.deeptax)}%</b>.`:''}`);
  /* a fall of the index inside an unfinished one is not counted again: say which */
  const ix=F.ixfall.own,long=ix.reduce((a,b)=>ms(b[2]||F.last)-ms(b[0])>ms(a[2]||F.last)-ms(a[0])?b:a),inside=D.nine.map(q=>q[1]).filter(d=>d>long[1]&&d<(long[2]||F.last));
  put('often',`It fell by 20% or more <b>${tms(own.length)}</b>, the ${NN} <b>${tms(ix.length)}</b>. ${inside.length?`A fall ends only at a new high. The index had none from ${monL(long[0])} to ${long[2]?monL(long[2]):'the last day'}: ${and(inside.map(d=>NINE[d]))} is not counted apart. `:''}The last fall took ${p0(lf.pct)}, from ${monL(lf.from)} to ${monL(lf.low)}; ${!lf.whole?`on ${LASTDAY} it stood ${p0(G.now)} below its high.`:lf.whole===F.last?`on the test’s last day, after ${lf.months} months, it was whole again.`:`it was whole again in ${monL(lf.whole)}, after ${lf.months} months.`}`);
  put('worst',`${monL(G.worst[0])} alone took <b>${inr(-G.worst[1]*1000)}</b> of every ₹1\u00a0lakh. ${cap(num(G.run[2]))} losing months in a row, ${span2(G.run[0],G.run[1])}, took <b>${inr(-G.run[3]*1000)}</b>.`);
  put('otherdays',OLD?`<b>Bought on other days of the month,</b> the fall would have been another one: not counted yet for these rules. So ${p0(dp.pct)} and ${p0(F.ixfall.pct)} do not say who fell less.`:`<b>Bought on other days of the month,</b> the same rule fell between ${p0(J.days[0])} and ${p0(J.days[1])}. So ${p0(dp.pct)} and ${p0(F.ixfall.pct)} do not say who fell less. On those days the rule made ${f1(J.ruler[0])}% to ${f1(J.ruler[1])}% a year. Luck leaves far more room: with the past cut into years and dealt out again by chance, it made ${J.room[0]}% to ${J.room[1]}% a year in 90 of 100 pasts, its lead ${J.room[2]} to ${J.room[3]} points.`);
  put('own-t',`Its own ${own.length===1?'fall':num(own.length)+' falls'}, and the index’s ${num(D.nine.length)}`);
  const c=D.nine.map(r=>r[3]-r[4]),less=c.filter(v=>v>1.1).length,more=D.nine.filter((r,i)=>c[i]<-1.1);
  const by=OLD?`Its deepest took ${p0(dp.pct)}. How it did while the index fell: counted only for ${YJ}.`:`When the index fell it lost less in ${num(less)} of ${num(D.nine.length)}, about as much in ${num(D.nine.length-less-more.length)}, clearly more in ${num(more.length)}${more.length?': '+and(more.map(r=>NINE[r[1]])):''}.`;
  put('nine-s',by);
  put('own-h',`The rule’s own ${own.length===1?'fall':num(own.length)+' falls'} of 20% or more`);
  const dl=own.filter(r=>r[4]);put('own-f',dl.length?`The falls that began in ${and(dl.map(r=>monL(r[0])))} are dated by daily closes, the others by week ends.`:'Dated by week ends.');
  $('#t-own').innerHTML='<thead><tr>'+['From','Lowest','Whole again','Fall'].map(h=>`<th scope="col">${h}</th>`).join('')+'</tr></thead><tbody>'+own.map(r=>`<tr><th scope="row">${mon(r[0])}</th><td>${mon(r[1])}</td><td>${r[2]?mon(r[2]):'not yet'}</td><td><b>${neg(r[3])}</b></td></tr>`).join('')+'</tbody>';
  only('guide37',`Each fall runs from the index’s own high to its own low, which favours the rule. The 37% of the Guide belongs to another list and a shorter time: shares of the Nifty Total Market since October 2021.`);
  const cb=D.lists.filter(r=>r[1]>=20),mx=D.lists.reduce((a,b)=>b[1]>a[1]?b:a),K=J.cash,runs=K.runs;
  only('cash-s',cb.length?`No signal takes it out. Cash came ${runs.length===1?'once':runs.length===2?'twice':num(runs.length)+' times'}${runs.every(r=>r[2]||r[1]<-20)?', and late':''}.`:'No. It was never a fifth in cash.');
  only('cash-1',cb.length?`When too few shares pass the filters, the money waits in cash. At ${cb.length} of ${D.lists.length} month ends that was 20% or more, at most ${p0(mx[1])} in ${monL(mx[0])}. ${cap(runs.map(r=>r[2]?`in ${monL(r[0])} the whole fall came first`:`by the end of ${monL(r[0])} ${share(r[1])} ${share(r[1]).startsWith('a')||/%|half/.test(share(r[1]))?'was':'were'} already lost`).join('; '))}.`:`When too few shares pass the filters, the money waits in cash. At none of ${D.lists.length} month ends was that 20% or more; at most ${p0(mx[1])} in ${monL(mx[0])}.`);
  const lv=K.level;only('cash-2',lv?`From the end of ${monL(lv[0])} to the end of ${monL(lv[1])} it was ${Math.abs(lv[2]-lv[3])<3?'level with':lv[2]>lv[3]?'ahead of':'behind'} the index: ${pc(lv[2])} and ${pc(lv[3])}.`:'');
  $$('#c-cash,#c-spared').forEach(e=>e.hidden=!cb.length);
  /* the years: a year with fewer than twelve months is not counted */
  const k=OLD?3:2,wy=D.years.filter(y=>!partYear(y)),bad=wy.filter(y=>y[k]<y[4]-.05),w=wy.reduce((a,b)=>b[k]-b[4]<a[k]-a[4]?b:a),lb=bad.at(-1),loss=j=>D.years.filter(y=>y[j]<0).length;
  /* the same year on the list of our own, whose figure another page prints */
  const older=y=>!OLD&&RO.wider&&RO.wider.year[0]===y[0]?`On the ${RO.wider.n}, with the older rule: ${neg(RO.wider.year[1])}, see <a href="portfolio.html#years">Portfolio</a>. `:'';
  put('years-h',bad.length?`In ${bad.length} of ${wy.length} whole years the ${NN} did better, last in ${lb[0]}.`:`In none of ${wy.length} whole years did the ${NN} do better.`);
  put('years-1',`${bad.length?`The widest gap was in ${w[0]}: ${neg(w[k])} against ${neg(w[4])}. ${lb===w?'':`In ${lb[0]} it was ${neg(lb[k])} against ${pc(lb[4])}. `}${older(lb)}`:''}The rule lost money in ${loss(k)} years, the ${NN} in ${loss(4)}.${G.wider&&lb&&G.wider.year[0]===lb[0]?` On our own list, picked from ${G.wider.n} and bought a trading day later, the same rule lost ${f1(-G.wider.year[1])}% in ${lb[0]}: <a href="portfolio.html#years">Portfolio</a>.`:''}`);
  put('months-s',`The rule did better in ${G.ahead[0]} of ${G.ahead[1]} months, in ${G.ahead[2]} of the last 36.`);
  put('months-1','One square is one month: orange where the rule did better, blue where the index did. The larger, the wider the gap.');
  put('months-2',OLD?'Touch a month: its change.':'Touch a month: its change, and the purchases and sales at its end.');
  /* still */
  const Q=G.waits,q=Q.at(-1),longest=Q.length?Q.reduce((a,b)=>b[2]>a[2]?b:a):null,fresh=q&&(q[5]||ms(F.last)-ms(q[1])<366*864e5);
  put('still-h',fresh?`Nobody can tell yet. For ${q[2]} months the lead ${q[5]?'has not grown':'did not grow'}.`:'Nobody can tell from three years.');
  put('still-1',!q?'There was no wait of more than a year without a new best lead.':fresh?`${q[5]?`Since ${monL(q[0])} the rule has gained`:`From ${monL(q[0])} to ${monL(q[1])} the rule gained`} nothing more on the index; at the worst, in ${monL(q[4])}, ${share(q[3])} of the lead was gone.`:`The last wait of more than a year ended in ${monL(q[1])}.`);
  put('still-2',Q.length>1?`It has happened before: ${num(Q.length)} waits of more than a year, this one included. The longest ran from ${monL(longest[0])} to ${monL(longest[1])}.`:Q.length?'It had not happened before.':'');
  put('still-3',`<b>Three years are too short.</b> They leave about ${G.either} points a year either way: ${f1(P[2][0])}% a year, with the ${NM[OLD?0:1]} ${f1((OLD?RJ:RO).pairs[2][0])}%, the ${NN} ${f1(P[2][1])}%.`);
  const [ta,tb,tc]=G.times,tm=v=>v<10?f1(v):Math.round(v);
  /* a lead spread evenly by chance also hangs on its thirty best months, and so does the index on its own */
  const hangs=ta>1&&Math.log(tb)/Math.log(ta)<.25,i30=F.ix30-1,ixs=Math.abs(i30)>.17&&Math.abs(i30)<.23?'a fifth':p0(i30*100);
  put('few-h',ta<=1?'There was no lead to carry':hangs?'Thirty months made the lead':'The lead does not hang on a few months');
  put('few',`At the end it stood at <b>${tm(ta)} times</b> the index. Without the 30 best months of ${n}: ${tm(tb)} times${tb<.95?', behind the index':''}. ${hangs&&i30<.5?'The index is no different: without its own 30 best months it':`Without its own 30 best months the ${NN}`} would have ended ${ixs} ${i30<0?'lower':'higher'} than it began.`);
  const g=G.gave;put('gave',`Leaving for the index whenever the last twelve months were behind it: <b>${f1(g.gave_up)}% a year</b> since ${monL(g.from)}, after 0.3% at each change. Who stayed: ${f1(g.stayed)}%, the index ${f1(g.n)}%. ${g.stayed>g.gave_up?'Staying paid only because the lead went on.':'Leaving paid.'}`);
  const N=G.near,pt2=v=>Math.abs(v)<.15?'they were level':`it did ${v>0?'better':'worse'} by ${f1(Math.abs(v))} points`,mf=D.chg.find(c=>c[0]==='buy: none while index below 200-day');
  put('near-s',`${N[0]<=0&&N[1]<=0?'In neither kind of month: not near the index’s record, nor further below it.':N[0]>N[1]+.15?'In months that began with the index near its record.':N[1]>N[0]+.15?'In months that began with the index further below its record.':'As often near the index’s record as further below it.'} Since 2010 the difference is ${N[6]?'clear':'too small to tell'}.`);
  put('near-1',`In months that began with the ${NN} within 10% of its record, ${pt2(N[0]).replace('it did','the rule did')} on average. When it began further below, ${pt2(N[1])}. Since 2010: ${mn(N[4])} against ${mn(N[5])} points.`);
  put('near-2',`<b>It describes the past; it is not a signal.</b>${mf&&mf[1]>0&&mf[2]<0?' Staying out while the index is below its 200-day average helped before 2010 and hurt afterwards.':mf&&mf[1]<=0&&mf[2]<=0?' Staying out while the index is below its 200-day average did not help, before 2010 or since.':''}`);
  const h1=G.bl['first half'],h2=G.bl['second half'];
  put('halves-s',`Before March 2013 ${f1(h1[0])}% a year, the index ${f1(h1[1])}%. Since then ${f1(h2[0])}% and ${f1(h2[1])}%.`);
  const ly=wy.at(-1),other=OLD?RJ:RO,m12=G.m12,turn=Math.sign(ly[k]-ly[4])!==Math.sign(m12[0]-m12[1]);
  put('two-years',`${turn?'Two years, two answers.':'Two years, the same answer.'} ${ly[0]}: ${neg(ly[k])} against ${pc(ly[4])}. The twelve months to ${monL(F.last)}: ${pc(m12[0])}, with the ${NM[OLD?0:1]} ${pc(other.m12[0])}, against ${pc(m12[1])}.`);
  /* our own alarm, set on 24 December: the lead of 36 months over all shares held equally, five buying days, against its limit */
  const al=G.alarm,lm=al.runs.at(-1),rings=al.now<al.limit,span=([a,b])=>a===b?'in '+monL(a):'from '+monL(a)+' to '+monL(b);
  put('alarm',`Our own alarm, the three-year lead over all 500 shares held equally, ${al.runs.length?'would have rung '+and(al.runs.slice(-2).map(span)):'would never have rung since 2012'}. ${rings?'It rings now.':`Now it is quiet, ${Math.abs(al.now)<.75?'but that lead is about nil':al.now>0?'and that lead is '+f1(al.now)+' points a year':'but the rule is '+f1(-al.now)+' points a year behind; it rings at '+f1(-al.limit)}.`} With nothing wrong it rings in ${Math.round(al.false/10)} of 10 five-year spans.`);
  put('cal-s',G.calp>=5?'No pattern that chance could not make.':'The months differ by more than chance makes; one test on one past.');
  const cn=[...new Set(G.cal.map(r=>r[1]))].sort((a,b)=>a-b);put('cal-1',`Each calendar month has only ${cn.length===1?cn[0]:cn[0]+' or '+cn.at(-1)} cases.`);
  put('meas-s',`How much it swings in a year: ${f1(G.meas[0][0])}%, the ${NN} ${f1(G.meas[0][1])}%.`);
  /* a bad start */
  const S=G.st,sp=S.spells,apart=[12,36,60].map(v=>Math.floor(n/v));
  put('start-h',`The worst start waited ${S.long[0]} months. In the index, ${S.long[1]}.`);
  put('start-1',`Of ${S.n} possible start months, ${S.late[0]||'none'} still stood below their start more than a year later; for the ${NN} ${S.late[1]}.`);
  put('spells',S.late[0]?`<b>Not that many separate cases:</b> they lie in ${and([sp[0]?num(sp[0])+' bad '+(sp[0]===1?'spell':'spells'):'',sp[1]?num(sp[1])+' single '+(sp[1]===1?'month':'months'):''].filter(Boolean))}.`:'');
  put('roll-s',`After three years ${G.loss[1][0]||'none'} of ${G.loss[1][2]} starts stood at a loss, the worst at ${neg(G.worsty[1],0)} a year. The starts overlap.`);
  put('roll-1',`Only about ${apart[0]}, ${num(apart[1])} and ${num(apart[2])} spans stand apart. After five years ${G.loss[2][0]?G.loss[2][0]+(G.loss[2][0]===1?' start':' starts'):'no start'} stood at a loss; the weakest ${G.worsty[2]<0?'lost '+f1(-G.worsty[2]):'made '+f1(G.worsty[2])}% a year. ${S.behind} of ${S.n} starts were still behind the ${NN} more than a year later.`);
  /* luck: random picks were set only against the rules from January 2027 */
  const L=D.luck,R0=RJ.pairs[0][0];
  only('luck-h',`Among ten thousand sets of rules, some look good by luck alone.`);
  const lf_=L.filters,lt=lf_.tries.toLocaleString('en-IN'),la=lf_.ahead_of_the_rules,wl=RO.wider;
  only('luck-1',`Of ${lt} random picks the luckiest made ${f1(lf_.best)}% a year${la?`, and ${la} did better than the rule`:''}. Luck in picking ${la/lf_.tries<.01?'hardly explains':'can explain'} ${f1(R0)}%; choosing one rule of ten thousand may explain part. ${wl?`On the wider list of ${wl.n}, since ${monL(wl.luck[1])}, the older rule beat ${wl.luck[0]} of 100. ${wl.luck22<1?'From 2022 to 2025 together it beat fewer than 1 in 100':`From 2022 to 2025 together it beat ${Math.round(wl.luck22)} in 100`}: <a href="portfolio.html#luck">Portfolio</a>.`:''}`);
  only('luck-2',`The rule was put together on the years since 2010. The ten before were first tested in December 2026: ${f1(RJ.b10[0])}% a year, the ${NN} ${f1(RJ.b10[1])}%, all its shares held equally ${f1(F.all10)}%. Since then they are no clean test any more.`);
  /* myself */
  const o=J.ord;
  only('self-h',`About ${o.year} orders a year, up to ${J.even} more to even out the parts. ${o.lost>o.busy/2?'The fall comes first, the orders follow.':'Usually '+o.mid+' a month.'}`);
  only('self-1',`Usually ${o.mid} a month. In ${o.busy} months it was 20 or more, and ${o.lost} of those lost money. The ${o.busy} together: ${o.avg[0]<0?'a loss':'a gain'} of ${p0(o.avg[0])} on average, the index ${o.avg[1]<0===o.avg[0]<0?'':o.avg[1]<0?'a loss of ':'a gain of '}${p0(o.avg[1])}.`);
  put('tax-h',`After tax ${f1(G.tax)}% a year would have been left, of the index ${f1(F.ixtax[0])}%.`);
  const cd=J.costs[0]-J.costs[1];
  put('tax-1',`Today’s tax rates in every year; the rule pays each year, the index buyer once, at the end. Since 2010 after tax: ${f1(G.tax10)}% and ${f1(F.ixtax[1])}%. ${OLD?'What a higher cost of trading takes is not counted yet for these rules.':`If a sale and its purchase had cost 1.0% instead of 0.3% since then: about ${num(Math.round(cd))} points a year less, before tax.`}`);
  const m=F.m30,mw=than(m[0][0],m[0][1]);
  put('m30-h',`NSE’s own Momentum 30 made ${f1(m[0][0])}% a year since August 2020, the ${NN} ${f1(m[0][1])}%${mw===0?': level':''}.`);
  put('m30-1',`In the last three years ${f1(m[1][0])}% against ${f1(m[1][1])}%. The first figures count from 25\u00a0August 2020, the first day the index was public. The Nifty 200 Momentum 30 is the nearest index a fund follows. ${mw===0?'A ready-made list of strong shares was level with the market.':mw<0?'A ready-made list of strong shares was behind the market.':'A ready-made list of strong shares was ahead of the market.'}`);
  only('cost-1',`What a sale and its purchase cost together, and what would have been left a year since 2010, before tax. Counted inside the long run; begun anew at the end of 2009 the rule made ${f1(J.fresh[1])}%.`);
  only('stair-s',o.lost>o.busy/2?'After the bad months: the loss was there before the orders.':'Not after the bad months: most months with 20 orders or more had gained.');
  only('lock-s',`Only the daily limit was tested, not the amount traded: ${o.wait[0]+o.wait[1]} of ${o.all.toLocaleString('en-IN')} orders had to wait.`);
  /* the five voted lines of 31 December, each inside its fold */
  const V=J.vote,of100=v=>v?`in ${v} of 100 cases`:'in none';
  only('lock-0',`At ₹1\u00a0Cr at every date, an order was over a tenth of a normal day’s trade ${of100(V.t1.crore[0])} before 2010, ${V.t1.crore[1]?'in '+V.t1.crore[1]:'in none'} since 2020. Money grown with the rule, ₹10\u00a0lakh of July 1999: ${V.t1.grown||'none'} since 2020.`);
  const lk=D.locked,cx=D.case.reduce((a,b)=>b[4]>a[4]?b:a);
  only('lock-1',`${o.wait[0]} purchases and ${o.wait[1]} sales waited for a share that had closed at its daily limit. The longest wait: ${cx[1]} in ${cx[3].slice(0,4)}, ${cx[4]} trading days. The whole purchase ${cx[5]<0?'lost '+f1(-cx[5]):'made '+f1(cx[5])}%; that is not the ${cx[5]<0?'cost':'gain'} of the wait.`);
  only('lock-2',`As if no share had ever closed at its limit, ${f1(lk[0].a_year)}% a year instead of ${f1(lk[1].a_year)}%. If only shares stuck at one price all day had to wait, ${f1(lk[2].a_year)}%.`);
  only('yard-s',`With dividends on both sides, since 2010: ${f1(J.div[0][0])}% a year, the index ${f1(J.div[0][1])}%.`);
  only('yard-1',`Every share of the list held equally made ${f1(F.eq[0])}% a year since 1999, ${f1(F.eq[1])}% since 2010. The first fund on the ${NN} made ${f1(F.fund[0])}% a year from September 2019, after its fee, in the direct plan (the regular plan ${f1(F.fund[2])}%); the index with dividends ${f1(F.fund[1])}%.`);
  const u3=V.t3,cl=n=>side(n)?'':' (not clear)',all1=n=>n===100?'all 100':String(n);
  only('yard-2',`Against all 500 shares held equally the rule was ahead in ${all1(u3[0])}${u3[0]===100?'':' of 100'} reshuffled pasts before 2010${cl(u3[0])}, in ${all1(u3[1])}${cl(u3[1])} since. But it was chosen on the years since 2010.`);
  /* purchases */
  const b=J.buys,won=Math.round(b.won/b.n*100);
  only('buys-h',`${won>52?'Yes, a few more than half.':won<40?'No, fewer than half.':'No, about half.'} The best tenth gave ${b.tenth>=90?'nearly all the gain':b.tenth>=50?'most of the gain':b.tenth+' of every 100 points of gain'}.`);
  only('buys-1',`${won} of 100 made money; the middle one ${b.mid<0?'lost':'made'} ${f1(Math.abs(b.mid))}%. The average winner made ${Math.round(b.win)}%, the average loser lost ${Math.round(-b.loss)}%.`);
  only('buys-2',`<b>Without the ten best purchases ${f1(b.wo[0])}% a year would remain, without the ten worst ${f1(b.wo[1])}%.</b> Nobody could know beforehand which ones.`);
  only('all-s',`${b.n.toLocaleString('en-IN')} sold, ${b.held} still held. Also the sales that proved most wrong, and most right.`);
  const v2=V.t2;
  only('groups-0',`${v2[0]-v2[4]>3?'Losses come in runs. ':''}At worst, ${span2(v2[2],v2[3])}: ${v2[0]} of ${v2[1]} shares sold had lost money; chance alone gives about ${v2[4]}.`);
  const bl=J.by;
  only('groups-s',`Place alone closed ${bl['place alone']} of ${bl.all.toLocaleString('en-IN')}, 20% below the high ${bl['20% below the high']}, both ${bl.both}, below both averages ${bl['200-day average']}; ${bl['left the index']} left the index.`);
  only('groups-1',`Groups of 30 or more, of the ${b.n.toLocaleString('en-IN')} purchases sold again; before costs and tax. The rule says how a purchase ended, not why it won or lost.`);
  const [s1,s2]=D.sell,rs=L.sales,t1=rs.ahead_of_the_rules/rs.tries<.05,t2=D.sell.map(r=>Math.abs(r[5])>r[6]?Math.sign(r[5]):0),t2s=t2.every(v=>v>0)?1:t2.every(v=>v<0)?-1:0;
  /* the selling rule was picked on these same years, so it should beat random sales here; the rule until December did not */
  const was=rs.ahead_of_the_old,fair=was/rs.tries<.05;
  only('sell-s',t2s===0?`It cannot be told. ${t1?`The selling rule was picked on these same years${fair?'':`, and the rule until December lost to ${was} of ${rs.tries} random sales`}.`:'Neither test shows more than chance makes.'}`:t1&&fair&&t2s>0?'Both tests say yes.':'The two tests do not agree.');
  only('sell-1',`Until ${s1[0].split(' to ')[1]} the shares bought instead rose ${f1(s1[3])}% in three months, the ones sold ${f1(s1[2])}%. Since then ${f1(s2[3])}% and ${f1(s2[2])}%. ${t2s===0?'Such a difference chance alone makes, in either half.':''}`);
  only('sell-2',`With as many sales, but picked at random, it would usually have been ${f1(rs.middle)}% a year; the purchases then differ too. ${cap(String(rs.ahead_of_the_rules||'none'))} of ${rs.tries} such tries did better than the ${f1(R0)}% of the rule. ${fair?'':`That is no proof: the rule was picked on these same years. The rule until December, which sold more often, made ${f1(RO.pairs[0][0])}%, and ${was} of the ${rs.tries} did better.`}`);
  only('list-s',`Any of ${D.lists.length} month ends. ${F.diff} different shares were bought in all.`);
  /* before you change a rule: every change is set against the rules from January 2027 */
  const ch=J.ch,rt=ch.rest[0]/ch.rest[1];
  only('chg-h',`The ten changes that looked best before 2010 ${ch.ten/10>rt+.2?'did better than most afterwards.':ch.ten/10<rt-.2?'did worse than most afterwards.':'did no better afterwards.'}`);
  only('chg-1',`Since 2010, ${ch.ten?num(ch.ten):'none'} of the ten were ahead of the rule; of the other ${ch.rest[1]}, ${ch.rest[0]} were. ${ch.low[0]===ch.low[1]?`The ${ch.low[1]===20?'twenty':ch.low[1]} that looked worst stayed among the worst.`:`Of the ${ch.low[1]} that looked worst, ${ch.low[0]} stayed among the worst.`}`);
  only('chg-2',`<b>Such tests warn of what to leave alone;</b> they do not find what is better. ${ch.market>1?`${cap(num(ch.market))} of the ten are one idea: step aside when the market falls. `:''}The ${ch.n} resemble one another, and ${ch.two} of them change two rules at once.`);
  only('tries-s',`${ch.n} changes, ${ch.two} of them of two rules at once: ${ch.worse} were worse, of ${ch.cannot} we cannot tell, ${ch.pass||'none'} ${ch.pass>1?'were':'was'} better on paper.`);
  only('tries-1',`Under the years: in how many of 100 reshuffled pasts the change came out ahead. ${ch.pass?'':'That none was better does not prove the rule right: small improvements cannot be seen in '+YRS+' years, and the rule was chosen on the same years. '}A table of all ten thousand tries: not held yet.`);
  only('tries-2',`Luck alone would usually lift the best of ${(Math.round(V.t5.sets/1000)*1000).toLocaleString('en-IN')} worthless rules like ours to about ${p0(V.t5.usual)} a year since 2010, seldom over ${p0(V.t5.seldom)}; this rule made ${f1(J.own10[1])}%, the years since 2010 of the run from 1999. Other kinds of rules were tried too.`);
  put('ruleq',OLD?'The rule until December 2026, in words':'The rule, in words');
  put('rest-s','At most 5% in a share when bought, 40% in a sector. No smallest size of trading.');
  put('last-long',LASTDAY);put('last-wide',`${longDay(F.last).replace(/(\S{3})(\S*)$/,'$1<span class="wide">$2</span>')} ${LASTY}`);
  /* the parts counted only for the rules from January 2027 carry their name */
  $$('.ofs').forEach(e=>e.textContent=OLD?' (rules from January 2027)':'');
  $$('[data-only="jan"]').forEach(e=>{let t=$(':scope>.ofjan,:scope>summary .ofjan',e);if(!t){if(e.matches('details')){t=el('em','ofjan');$('summary',e).append(t)}else{t=el('p','ofjan');e.prepend(t)}t.textContent=e.matches('details')?'Rules from January 2027':'Rules from January 2027. Not counted yet for the rules until December 2026.'}t.hidden=!OLD});
}
const NINE={'2000-02-21':'2000-01','2006-05-10':'2006','2008-01-04':'2008','2010-11-05':'2011','2015-03-03':'2015-16','2018-01-23':'2018-19','2020-01-17':'2020','2021-10-18':'2022','2024-09-26':'2024-25'};
let AFTER=false; // the long line before or after tax
