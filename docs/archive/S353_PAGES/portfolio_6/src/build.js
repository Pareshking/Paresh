// node build.js: writes portfolio.body.html from the words below, each sentence once, and puts the one page together (../portfolio.html). recount.py and data.py first when the statistician's file changes
const fs=require('fs'),path=require('path'),{theme,script,named}=require('./one_page.js'),at=f=>path.join(__dirname,f),txt=f=>fs.readFileSync(at(f),'utf8');
const old=fs.readFileSync(at('../../theme/src/sample.body.html'),'utf8'),icons=/<svg width="0"[\s\S]*?<\/svg>\n(?=<noscript)/.exec(old)[0],legal=/<p class="fine legal">[\s\S]*?<\/p>/.exec(old)[0];
const FA={};JSON.parse(fs.readFileSync(at('approved.json'))).claims.forEach(c=>FA[c.id]=c);const pc=v=>(v>0?'+':v<0?'−':'')+Math.abs(v).toFixed(1)+'%',P32=FA.P32.figures,P33=FA.P33.figures,P29=FA.P29.figures.since_2_november;
/* what the calendar decides: the next day of the check after the last close, the days a month was recorded. Never typed */
const CAL=JSON.parse(fs.readFileSync(at('calendar.json'))),PAST=JSON.parse(fs.readFileSync(at('past.json'))),MONTHS=['January','February','March','April','May','June','July','August','September','October','November','December'],END=FA.P24.series.find(s=>s.name==='live_by_day').rows.at(-1)[0];
const dm=s=>+s.slice(8,10)+' '+MONTHS[+s.slice(5,7)-1],wd=s=>['Sun','Mon','Tue','Wed','Thu','Fri','Sat'][new Date(s+'T00:00Z').getUTCDay()],list3=a=>a.length<2?a.join(''):a.slice(0,-1).join(', ')+' and '+a.at(-1),NEXT=CAL.checks.find(d=>d>END),nextDay=NEXT?wd(NEXT)+' '+dm(NEXT):'';
/* trading.py: which held shares the exchange has limited, which are stuck at their price, how many live trades were done at a limit */
const TRADE=JSON.parse(fs.readFileSync(at('trading.json'))),LIM=s=>TRADE.limited[s]?`trading limited since ${+TRADE.limited[s].slice(8)} ${MONTHS[+TRADE.limited[s].slice(5,7)-1].slice(0,3)}`:'';
/* weights.py: the sectors of 4% of the market or more in which the list holds nothing */
const SECW={'Oil Gas & Consumable Fuels':'oil and gas','Information Technology':'technology','Metals & Mining':'metals and mining',Power:'power',Telecommunication:'telecom',Construction:'construction','Construction Materials':'building materials','Consumer Durables':'household goods',Realty:'property',Healthcare:'healthcare','Financial Services':'finance','Capital Goods':'capital goods','Automobile and Auto Components':'automobiles','Consumer Services':'consumer services','Fast Moving Consumer Goods':'everyday goods',Chemicals:'chemicals',Services:'services',Textiles:'textiles'},NOTHELD=Object.entries(FA.P20.figures.not_held).map(([k,v],i)=>SECW[k]+' '+v.toFixed(1)+'%'+(i?'':' of the market')).join(', ');
/* the share that can be left most slowly: what is traded in it a day, by 20 and by 60 days */
const THIN=(()=>{const r=FA.P12.series.find(s=>s.name==='each_share').rows.slice().sort((a,b)=>a[1]-b[1])[0],v=[r[1],r[2]].sort((a,b)=>a-b),q=v.map(x=>Math.round(x));return{name:r[0].split(' ').slice(0,2).join(' '),t:(v[0]<q[0]-.04?'just under ':v[0]>q[0]+.04&&v[0]%1>=.05?'about ':'')+'₹'+(q[0]===q[1]?q[0]:q.join(' to '))+' Cr a day'}})();
/* the live trades done where a share stood at its limit all day; what one session later would have cost, beside the lead */
const ATLIM=(()=>{const L=TRADE.live,n=L.at_the_limit.length,k=L.at_the_limit.filter(a=>a.all_day).length,c=-L.cost,NUM=['none','one','two','three','four','five','six','seven','eight','nine'],w=NUM[n]||n,x=Math.abs(c).toFixed(1);return{line:'Every price at which it bought or sold is the exchange’s close'+(n?`; at ${n} of ${L.trades} live trades the share ${k===n?'stood at its limit all day':'closed at its limit'+(k?`, at ${k} of them it stood there all day`:'')}, so nobody could be sure to deal.`:'.'),
  later:!n||x==='0.0'?'':n===1?`Done one session later, that trade would have ${c>0?'cost':'brought'} about ${x} points`+LEAD(c,L.lead):`Done one session later, those ${w} trades would have ${c>0?'cost':'brought'} about ${x} points`+LEAD(c,L.lead)}})();
function LEAD(c,l){return c<=0||l<=.04?'.':c>l+.05?': more than the whole live lead.':c>=l-.05?': the whole live lead.':`, of a live lead of ${l.toFixed(1)}.`}
/* the share nearest to the 20% line, by the distance of each */
const NEAR=(()=>{const r=FA.P18.series.find(s=>s.name==='distance_to_each_line').rows.slice().sort((a,b)=>a[2]-b[2])[0],n=r[0].split(' ')[0];return{n:n[0]+n.slice(1).toLowerCase(),s:r[1],v:r[2].toFixed(1)}})();
/* how long to wait (wait.py): the plain part nearest to the count */
const PART=v=>[[10,'1 of 10'],[20,'1 of 5'],[25,'1 of 4'],[30,'3 of 10'],[33.3,'1 of 3'],[40,'4 of 10'],[50,'half']].sort((a,b)=>Math.abs(a[0]-v)-Math.abs(b[0]-v))[0][1],W36=FA.P36.figures,WAITS=`A rule truly ${W36.better_by} points a year better is still behind after one year in ${PART(W36.behind_after_one_year)} cases, after five in ${PART(W36.behind_after_five)}.`;
/* January's list left alone against the rules: every period of P6b, none left out */
const ALONE=(()=>{const R=FA.P6b.series[0].rows,Y=R.slice(0,4),b=Y.filter(r=>r[1]>r[2]).map(r=>r[0]),w=Y.filter(r=>r[1]<r[2]).map(r=>r[0]),[S9,LV]=R.slice(4),one=(r,t)=>t+' ('+pc(r[1]).replace('%','')+' against '+pc(r[2])+')',b9=S9[1]>S9[2],d=LV[1]-LV[2],T9='from January to September 2026',good=[...(b.length?['in '+list3(b)]:[]),...(b9?[one(S9,T9)]:[])],bad=[...(w.length?['in '+list3(w)]:[]),...(b9?[]:[one(S9,T9)])];
  return{line:`<b>January’s list left alone</b> did ${[good.length?'better '+list3(good):'',bad.length?'worse '+list3(bad):''].filter(Boolean).join(', ')}; live ${Math.abs(d)<1?'about level':d>0?'better':'worse'}. It pays no costs in this count.`,all:`To 30 September 2026 ${pc(S9[1])}, the rules ${pc(S9[2])}; since then ${pc(LV[1])}, the rules ${pc(LV[2])}.`,runs:`Of ${FA.P6b.figures.one_year_stretches_rules_ahead[1]} one-year stretches the rules were ahead in ${FA.P6b.figures.one_year_stretches_rules_ahead[0]}.`}})();
const FEE=FA.P35.figures.cost_to_buy_and_sell;/* a purchase and its later sale together */
const recorded=k=>CAL.recorded[k],recMonths=k=>list3(recorded(k).map(r=>MONTHS[+r[0].slice(5,7)-1])),recDays=k=>list3(recorded(k).map(r=>dm(r[1])))+' '+recorded(k).at(-1)[1].slice(0,4),RUNS=FA.P34.series[0].rows.filter(r=>r[5]==null).map(r=>MONTHS[+r[0].slice(5,7)-1]);
const p=(c,t,x='')=>`<p class="${c}"${x}>${t}</p>`,say=t=>p('say',t),one=t=>p('say one',t),fine=t=>p('fine',t),sure=(b,t)=>p('sure',`<b>${b}</b> ${t}`),fig=(id,o='')=>`<figure id="${id}" class="viz${o}"></figure>`;
const LI='<i class="key yours"></i>',MK='<i class="key mkt"></i>',SW=k=>`<i class="sw ${k}"></i>`,side=(...a)=>`<div class="side">${a.join('')}</div>`,down=(h,t)=>`<a class="on-link" href="#${h}">${t} <svg class="ic"><use href="#i-down"/></svg></a>`;
/* a question folded on every screen: its line carries the answer. c: full = one column */
const ask=(id,f,q,a,w,v,c='')=>`<details class="ask" id="${id}" data-f="${f}"><summary><b>${q}</b> <span>${a}</span></summary><div class="inside ${c}"><div class="words">${w}</div><div class="shown">${v}</div></div></details>`;
const asks=(name,...a)=>`<div class="asks" role="group" aria-label="${name}">${a.join('\n')}</div>`;
const table=(head,rows,c='')=>`<table class="tbl num mini ${c}"><thead><tr>${head.map((h,i)=>i?`<th scope="col">${h}</th>`:'<td></td>').join('')}</tr></thead><tbody>${rows.map(r=>`<tr>${r.map((q,i)=>i?`<td>${q}</td>`:`<th scope="row">${q}</th>`).join('')}</tr>`).join('')}</tbody></table>`;
const two=(a,an,b,bn)=>`<dl class="two num"><div><dt>${LI}${an}</dt><dd>${a}</dd></div><div><dt>${MK}${bn}</dt><dd>${b}</dd></div></dl>`;
const RULES='below 90th place, more than 20% below its one-year high, or below both its averages, of 200 and 50 days';
/* S365: a second sentence of explanation: on the phone it stands in the fold named beside it, not beside the picture */
const slimp=t=>`<p class="say slim">${t}</p>`;

/* ================= the first screen ================= */
const MKN='<i class="key mkt" role="img" aria-label="market"></i>';
const nowLine=(a,b,c)=>`<dl class="now num"><div><dt id="n-day-t">24 December</dt><dd id="n-day"><b>${a[0]}</b><span>${MKN}${a[1]}</span></dd></div><div><dt id="n-mon-t">December so far</dt><dd id="n-mon"><b>${b[0]}</b><span>${MKN}${b[1]}</span></dd></div><div><dt id="n-high-t"><span class="nb">Below its high</span> <span class="nb">${c[1]}</span></dt><dd id="n-high"><b>${c[0]}</b></dd></div></dl>`;
const first=`
  <div class="lead-band only-tm"><div class="wrap">
    <div class="opening"><p class="kick" data-f="P15 P35"><b>Portfolio: Total Market</b> <span class="about wide"><b>On paper, no real money.</b> 20 shares, picked once a month by rule. After ${FEE}% to buy and sell, before tax, no dividends on either side.</span> <span class="ex day" hidden>Example</span></p>
    <h1 id="h1">Level with the market since it went <em class="live">live</em>. <br class="wide">The big gain was <em class="after">worked out afterwards</em>.</h1>
    <p class="about slim" data-f="P15 P35"><b>On paper, no real money.</b> 20 shares, picked by rule. After ${FEE}% to buy and sell, before tax, no dividends.</p>
    <p class="oldrule" id="t-old" data-f="P34 P28"><b>${END<'2026-12-31'?'All of this was earned by the old rules for selling, in force until December 2026.':'To December, all of this was earned by the old rules for selling, in force until December 2026.'}</b></p>
    <div class="cards">
      <article class="card live" data-f="P1 P2 P18"><p class="how"><b>${SW('live')}Live</b> <span>since 30 <span class="wide">September</span><span class="slim">Sep</span></span></p>${two('+7.0%','The list','+6.6%','Nifty Total Market')}
        <p class="mo" id="t-live"><b>Behind in both finished months.</b> In December so far it is ahead. Too short to judge.</p>
        ${nowLine(['−0.2%','−0.9%'],['+3.0%','−2.9%'],['1.1%','of 18 Dec'])}
        <p class="line-now" id="t-line">No share is past a selling line. <a href="#hold">See the 20</a></p></article>
      <article class="card work" data-f="P1 P2"><p class="how"><b>${SW('after')}Worked out</b> <span><span class="wide">January to September 2026</span><span class="slim">Jan to Sep</span></span></p>${two('+44.4%','The list','−6.8%','Nifty Total Market')}
        <p class="mo"><b>Ahead in eight of nine months.</b> Never recorded: counted from old prices, after they were known.</p></article>
      <article class="card before night" data-f="P3 P2"><p class="how"><b>${SW('before')}The years before</b> <span>2022 to 2025, worked out too</span></p>${two('+28%','The rule','+61%','Nifty Total Market')}
        <p class="mo"><b>2025 alone: −27.9%, the index +6.0%.</b> A bad year, just before 2026.<span class="wide"> Ahead of the index in 26 of 48 months.</span></p></article>
    </div></div>
    <div data-f="P2 P3 P28">${fig('c-strip')}</div>
  </div></div>`;
const NOW=JSON.parse(fs.readFileSync(at('young.json')));
/* what the Dashboard prints as the deepest fall of the rule in force: quoted from its own facts */
const DASH=JSON.parse(fs.readFileSync(at('../../fin_dashboard/facts/facts_j.json'))).facts.find(c=>c.id==='j_falls').values.since_october_2021_pct;
const NAME=eval('('+/const NAME=(\{[^}]*\});/.exec(txt('portfolio.js'))[1]+')');/* one name for one share on every list */
/* who stands past the 20% line, by past.json: none, one or several */
const NW=['None','One','Two','Three','Four','Five','Six','Seven','Eight','Nine'],overLine=(id,R)=>{const L=PAST[id].map(r=>[(NAME[r[0]]||R.find(q=>q[0]===r[0])?.[1]||r[0]).split(' ')[0],r[1].toFixed(1)+'%']);return !L.length?'None is past the 20% line of the rules from January 2027.':L.length===1?`One is past the 20% line of the rules from January 2027: ${L[0][0]}, ${L[0][1]} below its one-year high.`:`${NW[L.length]||L.length} are past the 20% line of the rules from January 2027: ${list3(L.map(l=>l.join(' ')))} below their one-year highs.`};
const twenty=id=>{const R=NOW[id],up=R.filter(r=>r[5]>0).length,c=v=>(+Math.abs(v).toFixed(1)===0?'':v>0?'+':'−')+Math.abs(v).toFixed(1)+'%',u=v=>'₹'+v.toLocaleString('en-IN',v<1000?{minimumFractionDigits:2,maximumFractionDigits:2}:{maximumFractionDigits:0});return `<section class="twenty" data-f="NOW" aria-labelledby="h20-${id}"><h2 class="h4" id="h20-${id}">The 20 it holds, since the close of 1 December</h2><p class="fine">${up} have risen, ${20-up} have fallen. Some were held before: this is the change since that day only.</p><p class="fine">${overLine(id,R)}</p><table class="tbl num mini"><thead><tr><td></td><th scope="col"><span class="wide">Part of the money,</span><span class="slim">Part,</span> 1 Dec</th><th scope="col">Close of 1 Dec</th><th scope="col">Close of 24 Dec</th><th scope="col">Change</th></tr></thead><tbody>${R.map(r=>`<tr><th scope="row"><a class="nl" href="../fin_stock/stock.html?s=${encodeURIComponent(r[0])}"><span>${NAME[r[0]]||r[1]}</span>${TRADE.stuck.includes(r[0])?'<small>price stuck</small>':''}</a></th><td class="l">${r[2].toFixed(1)}%</td><td class="l">${u(r[3])}</td><td class="l">${u(r[4])}</td><td>${c(r[5])}</td></tr>`).join('')}</tbody></table></section>`};
const young=(id,name,f,h1,mo,since,ix,can,waits)=>`
  <div class="lead-band only-${id}"><div class="wrap" data-f="${f}">
    <p class="kick"><b>Portfolio: ${name}</b> <span class="about wide"><b>On paper, no real money.</b> 20 shares, picked once a month by the same rule. After ${FEE}% to buy and sell, before tax, no dividends on either side.</span></p>
    <h1>${h1}</h1>
    <p class="about slim"><b>On paper, no real money.</b> 20 shares, picked once a month by the same rule. After ${FEE}% to buy and sell, before tax, no dividends on either side.</p>
    <div class="start"><div class="left">
      <article class="card live"><p class="how"><b>${SW('live')}Live</b> <span><span class="wide">since it was first bought, on</span><span class="slim">first bought on</span> ${since[0]}</span></p>${two(since[1],'The list',since[2],ix[0])}
        <p class="mo">${mo}</p></article>
      <p class="oldrule"><b>Earned by the old rules for selling, in force until December 2026.</b> ${ix[1]}</p>
      ${fig('c-'+id)}
      <p class="none"><b>Nothing before that:</b> only the Total Market list has worked-out months and earlier years.</p></div>
      ${twenty(id)}
    </div>
    <div class="can"><div><h2 class="h4">What can be said already</h2>${can}</div>
    <div><h2 class="h4">What has to wait</h2><ul class="waits">${waits.map(w=>`<li><b>${w[0]}:</b> <span>${w[1]}</span></li>`).join('')}</ul></div></div>
    <p class="out end"><a href="../fin_actions/actions.html?list=${({n1000:'nifty1000'})[id]||id}#tonight">What the rule would change: Actions <svg class="ic"><use href="#i-right"/></svg></a><a href="../backtest_page/backtest_whole.html#expect">How the rule did in other years, and what to expect: Backtest <svg class="ic"><use href="#i-right"/></svg></a></p>
  </div></div>`;
const WAIT=[['How often it is ahead','more finished months'],['How deep it can fall','its first year, at the start of October 2027'],['Skill or luck','years; a few months can be chance either way']];
const youngs=young('small','Smaller companies','P32 P12 P15 P2 P1 P35','<em class="live">Live</em> since October, and behind its index in one of two finished months.','<b>Ahead in October, behind in November.</b> In December so far it is ahead. Too short to judge.',['1 October',pc(P32.list),pc(P32.index)],['Nifty Microcap 250','That index is the nearest there is: these companies are smaller still.'],
    `<dl class="facts"><div><dt>The whole market<small>Nifty Total Market, over the same days</small></dt><dd>${pc(P32.nifty_total_market)}</dd></div><div><dt>Could be sold in one day<small>with a tenth of a usual day’s trading</small></dt><dd>₹5.4 Cr</dd></div><div><dt>Days to sell the thinnest share<small>with ₹100 Cr in all</small></dt><dd>19</dd></div></dl>`+fine('It shares none of its 20 shares with the Total Market list, whose longer past is not its own. It counts from 1 October, the day of the first purchase; the Total Market list from 30 September.'),WAIT)
  +young('n1000','Nifty 1000','P33 P12 P15 P2 P1 P35','<em class="live">Live</em> since November. One finished month, and behind in it.','<b>Behind in its one finished month.</b> In December so far it is ahead. Too short to judge.',['2 November',pc(P33.list),pc(P33.index)],['Nifty Total Market','NSE’s own Nifty 1000 index was launched only on 12 November 2026.'],
    `<dl class="facts"><div><dt>Shares it has in common<small>with the Total Market list: hardly a second opinion</small></dt><dd>14 of 20</dd></div><div><dt>Could be sold in one day<small>with a tenth of a usual day’s trading</small></dt><dd>₹20 Cr</dd></div></dl>`+fine('It counts from 2 November, the day of the first purchase; the Total Market list from 30 September.'),WAIT.map((w,i)=>i===1?[w[0],'its first year, at the start of November 2027']:w));

const result=`
<section id="result" class="zone z1 tab-a" tabindex="-1" aria-label="The result">${first}${youngs}
  <div class="wrap only-tm">
    <div class="new" id="new" hidden><div class="words"><p><span class="ex">Example</span></p><h2 class="h3">What is new in the first days of January, and what still waits</h2></div><ul class="waits">
      <li><b>December is finished.</b> <span>It was recorded on 1 January and does not change any more. Three live months stand beside each other, October to December.</span></li>
      <li><b>The first list by the rules from January 2027.</b> <span>Checked at the close of 30 December, traded at the close of 31 December. Its shares, their sectors and how fast they could be sold stand below as soon as the closes of the first two trading days are checked.</span></li>
      <li><b>Who did the work.</b> <span>Waits for the prices of all shares of December.</span></li>
      <li><b>A whole live year.</b> <span>Waits until October 2027.</span></li></ul></div>
    <p class="real" id="newreal" hidden><b>From here on the figures are the real ones,</b> of 24 December 2026.</p>
    ${asks('The months in figures',
      ask('months','P25 P24','Every month and quarter in figures','Quarters worked out: −9.5%, +41.7% and +12.5%. Live since 30 September: +7.0%.',say('The two kinds stand apart, and nothing is added up across 30 September: no total for 2026.')+fine('January counts from the close of 1 January, the day of the first purchase. Nifty 500 Momentum 50 is NSE’s own list of 50 strong shares. The record itself was kept against the Nifty 500.'),'<div class="wide-t" tabindex="0" role="region" aria-label="Months and quarters"><table class="num" id="t-months"></table></div>'),
      ask('made','P34 P28','How was each month made?','January to September<span class="wide"> on 1 October,</span> from old prices. '+recMonths('tm')+(recorded('tm').length>1?' were':' was')+' recorded.',say(recorded('tm').map((r,i)=>MONTHS[+r[0].slice(5,7)-1]+(i?' on ':' was recorded on ')+dm(r[1])).join(', ')+'. Once recorded, a month is not changed.'+(RUNS.length?` ${list3(RUNS)} is still running.`:''))+fine('All of them were made by the rules until December 2026: a share was kept down to 40th place, while it was above its 50-day average and no more than 20% below its one-year high.'),'<div class="wide-t" tabindex="0" role="region" aria-label="How each month was made"><table class="num" id="t-made"></table></div>'))}
    <div class="part" id="who" data-f="P4 P1">
      <p class="q asked">Who did the work since 30 September?</p>
      <h2 class="big2">The 20 it holds brought 12.7 points. The 19 it has sold took 5.1.</h2>
      ${one('That is built in: it keeps what rises and sells what falls.<span class="wide"> Worked out back to 2021, it was so in 57 of 59 overlapping three-month stretches.</span>')}
      <p class="say wideonly">By sector, healthcare gave 6.1 points and capital goods took 3.1.</p>
      ${fig('c-who',' pic')}
    </div>
    ${asks('More about the live months',
      ask('few','P6 P4 P1','Did a few shares make it?','January to September five of 75 made 71% of the gain; live, five of 39 more than all of it.',slimp('It keeps what rises and sells what falls: worked out back to 2021, what it held had brought more than what it sold in 57 of 59 overlapping three-month stretches.')+say('Live, the other 34 together lost. 37 of the 75 helped at all, and 22 of the 39.')+sure('Nobody knows beforehand which five.','The two pictures are two kinds of months and are never added up.'),fig('c-few')),
      ask('turn','P5 P4 P1','What put it behind, and back?','Capital goods took 3.0 points to 25 November. Since then healthcare gave 3.3, automobiles 2.1.',slimp('Since 30 September, by sector, healthcare gave 6.1 points and capital goods took 3.1.')+say('<b>To 25 November</b> it made −0.3%, the market +8.2%.')+say('<b>Since then</b> +7.4% against −1.5%.')+sure('25 November was chosen afterwards,','as the day of the widest gap. Healthcare gave 2.8 points before it too.'),fig('c-turn')),
      ask('others','P23 P21','And against other indices?','A mix of indices in the list’s own sizes lost 1.5% since 30 September; the list made 7.0%.',say('The Nifty Total Market’s +6.6% was made by its largest companies: the Nifty 50 rose 11.8%. Most of the list is in the smaller ones, so no single index is its only fair yardstick.')+sure('A few weeks are too short','to call the difference skill. The mix is set again at each check, before costs.'),fig('c-others')),
      ask('days','P22 P27','How did it do this week, this month?','In the last five trading days −0.8%, the market −1.5%.',say('It was ahead on 28 of 58 live days: a coin’s toss. On 24 December it was 0.6 points ahead, over five trading days 0.7, over twenty 8.4.')+sure('One day says little.','Counted from just after the widest gap, that of 25 November, any stretch looks good.')+fine('Live only. The first three months end with December 2026, the first year at the start of October 2027.'),'<div id="t-periods"></div>'+fig('c-days')),
      ask('four','P29 P30','And the other portfolios?',`Since <span class="wide">the close of 2 November, when all held shares</span><span class="slim">2 November</span>: this list ${pc(P29.total_market)}, Nifty 1000 ${pc(P29.nifty_1000)}, smaller companies ${pc(P29.smaller)}, the market ${pc(P29.nifty_total_market)}.`,say('A few weeks only. This list and the Nifty 1000 list share 14 of their 20 shares, so they are not separate trials. “Combined”, an older portfolio, ends with December 2026 and is left out.')+fine('Tried beside it, live: one portfolio with a finished month, 30 shares kept to 90th place, made +4.9% in November; this list +8.7% over the same days, the market +9.4%. One month cannot tell a better rule from luck. Another, “Best mix”, counts from January 2027.'),'<div id="t-four"></div>'))}
  </div>
</section>
<aside class="stop only-tm" aria-label="End of the first part"><div class="wrap"><p><b>That is the result.</b></p>${down('shares','What it holds')}</div></aside>`;

const shares=`
<section id="shares" class="zone z2 tab-b only-tm" tabindex="-1" aria-label="The shares and their sectors"><div class="wrap">
    <div class="part full" id="hold" data-f="P8 P19 P21 P18 P23 P35">
      <p class="q asked">What does it hold, and since when? <span class="ex day" hidden>Example</span></p>
      <h2 class="big2" id="t-hold">20 shares. The five it has held longest were bought before it went live.</h2>
      ${one('Bought between 2 March and 1 December; 0.1% is cash. <span id="t-rose">Since then 16 have risen and 4 have fallen.</span>')}
      ${side(say(`<b>84% of the money is now in small and micro companies,</b> 35% in January; in the market ${Math.round(FA.P21.figures.in_the_market)}%. So the market is not its only fair yardstick<span class="wide">: a mix of that size lost 1.5% since 30 September</span>.`))}
      ${fig('c-hold',' pic')}
      <div class="beneath pair"><div class="both">${sure('A share’s rise is not what the list earned with it.','<span class="wide">To November each share was set back to 5% every month, so the list earned less with Sansera or Cupid.</span>')}</div><p class="say" id="t-rule"><b>New rules for selling, from January 2027,</b> have no live record yet: from the check of 30 December a share leaves if it is ${RULES}.${nextDay?` Next check: the close of ${nextDay}.`:''}</p><p class="say"><span id="t-near">No share is past a line. ${NEAR.n} is nearest${LIM(NEAR.s)?', '+LIM(NEAR.s):''}: a fall of ${NEAR.v}% would take it to the 20% line.</span> <a class="inl" href="../fin_actions/actions.html#tonight">What the rule would change: Actions</a></p></div>
    </div>
    ${asks('More about the shares',
      ask('all','P19 P8 P21 P23','All columns','Value, distance to the selling lines and place now first. Swipe for 19 columns, tap to sort.',slimp('What the list earned with a share is not the share’s rise: to November each was set back to 5% every month, so the list earned less with Sansera or Cupid.')+fine('The shares and rupees are those of the paper list. Its size has grown through worked-out months; the gain in rupees counts from 1 December, or from the purchase if later: live only.')+fine('Place: among the shares that pass the rule’s filters that day, as on the Dashboard. A share it holds keeps its place while above its 200-day average: <span id="t-keeps">today Sigma and Shyam Metalics</span>, just below their 50-day averages.'),'<div class="wide-t" tabindex="0" role="region" aria-label="All columns of the 20 shares"><table class="num" id="t-all"></table></div>','full'),
      ask('trades','P28','What did it buy and sell?','Worked out, 24 of 64 sold shares rose; bought and sold live, 2 of 7; 10 of the 15 others sold live rose.',say('Of 64 shares bought and sold January to September, worked out, 24 rose. Of the 7 bought and sold live, 2 did.')+say('The rule sells what falls and keeps what rises: of the 20 it holds, 16 are up. So the count says nothing about picking.')+say('15 more were bought in worked-out months and sold live: 10 of them rose.')+fine('All 86 were sold by the rules until December 2026, last used on 1 December: 52 below the 50-day average, 31 out of the best 40, 3 more than 20% below the one-year high.'),'<div class="wide-t" tabindex="0" role="region" aria-label="Bought, sold and kept at each check"><table class="num" id="t-lists"></table></div><div class="wide-t tall" tabindex="0" role="region" aria-label="Every trade"><table class="num" id="t-trades"></table></div>'+fine('Prices restated for later splits and bonuses; changes before costs.')+'','full'))}
    ${asks('More about its make-up',
      ask('sectors','P9 P20','Has each holding’s sector gained or lost?','Healthcare is far ahead over six months, and gained more in the last month. Capital goods are behind.',say('Over six months healthcare’s middle company rose 22 points more than the middle one of all 750, over the last month 8 more.')+sure('No guide to next month.','Not used by the rule.<span class="wide"> A sector that was ahead did a little better the month after in the first half of 60 months, not in the second.</span>'),`<div class="pic"><div class="str num" role="table" aria-label="The list’s sectors: weight, strength over six months and one month">
        <div class="sr hd" role="row"><div class="wide" role="columnheader">Sector, and the shares it holds there</div><div class="sw1" role="columnheader"><span class="wide">In the list</span><span class="slim">List / market</span></div><div class="sw2" role="columnheader">In the market</div><div role="columnheader">Six months<span class="wide">, points</span></div><div role="columnheader">Last month</div><div class="wide" role="columnheader">In a word</div></div>
        <div id="t-str" role="rowgroup"></div></div></div>
      <p class="say wideonly" id="t-not">${NOTHELD?'<b>Large sectors it does not hold:</b> '+NOTHELD+'.':'It holds a share in every large sector.'}</p>
      <p class="read"><b>How to read it:</b> points between the sector’s middle company and the middle one of all 750. First word: six months; second: the last. Market: our estimate, without what founders hold.</p>`,'full'),
      ask('notheld','P9 P20','And the sectors it does not hold?','Property is the furthest ahead over six months, construction the furthest behind.',slimp(NOTHELD?'Large ones among them: '+NOTHELD+'.':'No large one is among them.')+slimp('A sector that was ahead did a little better the month after in the first half of 60 months, not in the second: no guide.')+say('Sectors with ten companies or more, by today’s labels.'),'<div class="str num" id="t-str2"></div>','full'),
      ask('mix','P10 P21','Was it always these sectors, and this size?','No. Finance was 40% of it in January and none in April.',say('Small and micro companies were 35% in January and 90% from August to November.')+say('Capital goods were 40% from May to July and are 13% now; healthcare was 5% in January and is 23% now.')+fine('At the check no sector may pass 40%. Small and micro: NSE’s 250 small and 250 micro companies, by the lists of each date.'),fig('c-size')+fig('c-char')),
      ask('together','P31','Do its shares fall together?','On an ordinary day about as much as any 20 shares. <span class="wide">From 7 to 23 October 19 of the 20 fell together.</span>',slimp('From 7 to 23 October 19 of the 20 fell together.')+say('0 means no link, 1 that two shares always move together. Its 20 shares: 0.14 on average over 90 days; all shares of the 750: 0.16. From 8 to 23 October it rose, for the list held then: too few days to say by how much.')+sure('A calm average is no shelter:','the link rose just when most shares fell.'),'<div id="t-pairs"></div>'))}
</div></section>`;

const record=`
<section id="record" class="zone z3 tab-c only-tm" tabindex="-1" aria-label="The months of 2026: worked out, then live"><div class="wrap">
    <div class="part full" id="lines" data-f="P1 P24 P7 P25">
      <p class="q asked">What has it made since 1 January?</p>
      <h2 class="big">All of the <span class="nb">worked-out</span> gain came from April to August.</h2>
      ${one('The other four months together lost 9%. Live, it starts again at zero.')}
      ${side(sure('Nobody could have followed it','in the first nine months: they were worked out on 1 October, from the prices of the time.'))}
      ${fig('c-year',' pic')}
    </div>
    <div class="part" id="falls" data-f="P7 P3 P26 CLASH">
      <p class="q asked">When it fell, was it the market or the list?</p>
      <h2 class="big2">Once with the market. Once with most other shares. The deepest was mostly its own: <span class="nb">−41.0%</span> against <span class="nb">−13.5%.</span></h2>
      ${one('From 7 to 23 October 19 of its 20 shares fell. The index was held up by its largest companies; the average of the 750 shares lost 7.5%.')}
      <p class="fine wideonly">By the rules until December 2026 the list fell 41.0% from 2024 to 2026, worked out. By the rules from January 2027, tried on the same years, it fell 36.8%: the Dashboard’s ${DASH}% since October 2021.</p>
      ${fig('c-falls',' pic')}
    </div>
    ${asks('More about the falls',
      ask('october','P7','Who fell how far in October?','The list 12.6%, <span class="wide">the 50 strongest shares 14.0%, </span>the average share 7.5%, the market 3.1%.',say('From 7 to 23 October. It was back at its old high on 2 December, 38 trading days after that high.')+fine('Of all 750 shares 88 in 100 fell.'),fig('c-oct')),
      ask('below','P26 P3 P7 CLASH','How far below its high, day by day?','Now 1.1%. Live it was at most 12.6%, from January to September 13.4%.',slimp('By the rules until December 2026 the list fell 41.0% from 2024 to 2026, worked out. By the rules from January 2027, tried on the same years, it fell 36.8%: the Dashboard’s '+DASH+'% since October 2021.')+say('Each of the two pieces counts from its own first day.')+fine('Nifty 500 Momentum 50 is NSE’s own list of 50 strong shares; touch the picture.'),fig('c-below')),
      ask('bumpy','P26','How bumpy is it?','%%BUMPY%%',say('%%BUMPY2%%')+fine('How much it moves with the index, and how it shares good and bad days: when the live record is a year old, at the start of October 2027.'),table(['','Live','January to September, worked out'],[['Worst day','−3.1%<small>15 October; market +0.5%</small>','−4.3%<small>1 February; market −2.0%</small>'],['Worst month','−4.3%<small>October; market −1.2%</small>','−9.9%<small>March; market −11.4%</small>']])),
      ask('later','P14','What if I had started a month later?','From 30 October +11.8% (market +7.9%), from 30 November +3.0% (−2.9%).',say('Three starts so close together: no pattern.')+fine('Earlier starts reach into the worked-out months and are not printed beside these.'),'<div id="t-later"></div>'))}
</div></section>`;

const doubts=`
<section id="doubts" class="zone deep tab-d only-tm" tabindex="-1" aria-label="Reasons to doubt"><div class="wrap">
    <div class="part full" id="years" data-f="P3" style="margin-block-start:var(--s7)">
      <p class="q asked">What happened in the years before?</p>
      <h2 class="big">In 2025 the same rule lost 27.9%. The index gained 6.0%.</h2>
      ${one('From 2022 to 2025 together it made 28%, the Nifty Total Market 61%.')}
      ${side(sure('Worked out, not recorded.','The rules were chosen by people who had seen part of these years.'),'<p class="fine wideonly"><b>Why this index?</b> The Nifty Total Market is the 750 the list chooses from. The record was kept against the Nifty 500: that stands in the table of months. Over these years the two differ little: +61% and +59%.</p>')}
      ${fig('c-years',' pic')}
    </div>
    <div class="part" id="luck" data-f="P13 P6b P36">
      <p class="q asked">Skill or luck?</p>
      <h2 class="big2">Too early to say. Live it beat about 9 in 10 random lists, in 2025 almost none.</h2>
      ${one('Over all the worked-out months since November 2021 it did better than 62 of every 100 random lists, which chance alone can do. <b>From 2022 to 2025 together it beat fewer than 1 in 100 of them.</b> Both by the rules until December 2026.')}
      <p class="say wideonly">January to September it beat all 2,000. But the rules were settled when those months were known, so that proves nothing.</p>
      ${say(ALONE.line)}
      ${sure(WAITS,'<span class="wide">The random lists come from the shares that passed the same filters, change as many shares and pay the same cost.</span>')}
      ${fig('c-luck',' pic')}
    </div>
    <div class="part" id="sell" data-f="P12">
      <p class="q asked">How much money could the list carry?</p>
      <h2 class="big2">About ₹21 to 30 Cr could be sold in one day. One thin share decides.</h2>
      ${one('That is with no more than a tenth of a usual day’s trading. ₹100 Cr would take 4 to 5 days.')}
      ${say(`The thin one is ${THIN.name}: ${THIN.t}.`)}
      ${sure('How sure?','<span class="wide">The tenth is a rule of thumb, and trading dries up in a bad week. </span>At the twelve checks of 2026 the same sum gave between ₹19 and 104 Cr.')}
      ${fig('c-sell',' pic')}
    </div>
    <div class="asks" role="group" aria-label="More reasons to doubt">
      <div class="withlink">${ask('check','P16 P34 P13 P35 P17','Can I check this?',ATLIM.line,slimp('The random lists beside “Skill or luck?” come from the shares that passed the same filters, change as many shares and pay the same cost. January to September the list beat all 2,000; but the rules were settled when those months were known, so that proves nothing.')+say('Ten of the eleven months rebuild to 0.003 of a point; October is 0.2 points off: a later check of its prices gives that much more, and a recorded month is not changed. Of the 312 prices 13 are restated for a later split, bonus or demerger.')+say('January to August was worked out five times on the way: between +38.7% and +45.2%, now +44.2%.')+sure('One day changes much.','Bought one trading day earlier each month, the rules until December 2026 made 24.6% a year instead of 18.5%, worked out from November 2021 to November 2026. From 30 December it checks a day earlier; that this did better may be luck.')+(ATLIM.later?say(ATLIM.later):''),fig('c-exact'))}<p class="out"><a id="get-months" href="#check" download>Months (CSV) <svg class="ic"><use href="#i-file"/></svg></a><a id="get-trades" href="#check" download>Trades (CSV) <svg class="ic"><use href="#i-file"/></svg></a></p></div>
      ${ask('most','P2 P3','Is it ahead in most months?','From November 2021 to December 2025 it was ahead in 18 of the first 25 months, then in 10 of the next 25.',slimp('<b>Why this index?</b> The Nifty Total Market is the 750 the list chooses from. The record was kept against the Nifty 500: that stands in the table of months. Over these years the two differ little: +61% and +59%.')+say('Of these 50 months it was ahead in 28; in 2025 in 4 of 12. The longest run behind was 4 months.'),say('If a list is ahead in 28 of 50 months, chance alone puts it ahead in eight or nine of nine, as from January to September, one time in 23, and in none of two, as live, one time in five.'))}
      ${ask('alone','P6b','What if January’s list had been left alone?',ALONE.runs,say(ALONE.all)+fine('The list left alone pays no cost and no yearly tax. Each year runs over a year from the first trading day, so its figures lie a little off the calendar years above.'),fig('c-alone'))}
      ${ask('tax','P11 P28','What does tax take?','₹20.80 of every ₹100 gained, not taken off here.',say('Every share it sold in 2026 was sold within a year. Gains taken that soon are taxed at 20%, with cess 20.8%, after losses are set off.'),fine('Section 196, Income-tax Act, 2025; 4% cess: Finance Act, 2026. Without surcharge. Not advice.'))}
    </div>
    <p class="out end"><a href="../backtest_page/backtest_whole.html#expect">How the rule did in other years, and what to expect: Backtest <svg class="ic"><use href="#i-right"/></svg></a></p>
</div></section>`;

/* how old, and how drawn: each list by its own days, its own index and its own months */
const agesOf=k=>[['Prices, holdings, live result',`Close of ${wd(END)} ${+END.slice(8)} ${MONTHS[+END.slice(5,7)-1].slice(0,3)} ${END.slice(0,4)}`],[recMonths(k),'Recorded on '+recDays(k)],...(k==='tm'?[['January to September 2026','Worked out on 1 October 2026'],['The years before, random lists','Worked out in December 2026']]:[['Before that','No figures of this list']])];
const kindsOf=k=>`
    <li>${SW('live')}<span><b>Full or solid:</b> live, since ${{tm:'30 September',small:'1 October',n1000:'2 November'}[k]} 2026</span></li>${k==='tm'?`
    <li>${SW('after')}<span><b>Hatched or dashed:</b> January to September 2026, worked out in October. The index is the exchange’s own figure and always full</span></li>
    <li>${SW('before')}<span><b>Open, with a broken rim:</b> the years before, worked out too</span></li>`:''}
    <li class="hue">${LI}<span><b>Orange:</b> the list</span>${MK}<span><b>Blue:</b> ${k==='small'?'its index, the Nifty Microcap 250':'the market, the Nifty Total Market'}</span></li>${k==='tm'?`
    <li class="hue"><i class="key avg"></i><span><b>Grey:</b> the average share, or what else one compares with</span></li>`:''}`;
const foot=`
<footer class="foot"><div class="wrap"><div class="ftop">
  <details class="look" id="ages"><summary><b>How old each figure is</b> <span>${['tm','small','n1000'].map(k=>`<span class="only-${k}">One date for the whole page: ${dm(END)}.</span>`).join('')}</span></summary><div class="more"><h2 class="h3 deskhead">How old each figure is</h2>${[['tm',''],['small','small'],['n1000','n1000']].map(([k])=>`<div class="only-${k}"><table class="ages"><tbody>${agesOf(k).map(r=>`<tr><th scope="row">${r[0]}</th><td>${r[1]}</td></tr>`).join('')}</tbody></table></div>`).join('')}</div></details>
  <details class="look" id="kinds"><summary><b>What the marks mean</b> <span><span class="only-tm">Full: live. Hatched or dashed: worked out.</span><span class="only-small">Full: live. This list has nothing worked out.</span><span class="only-n1000">Full: live. This list has nothing worked out.</span></span></summary><div class="more"><h2 class="h3 deskhead">What the marks mean</h2>${['tm','small','n1000'].map(k=>`<div class="only-${k}"><ul class="kinds">${kindsOf(k)}</ul></div>`).join('')}</div></details>
</div>${legal}</div></footer>`;

const tabs=[['result','Result'],['shares','Shares'],['record','Record'],['doubts','Doubts']];
const menu=['Dashboard','Actions','Screener','Portfolio','Market','Indices','Sectors','Watchlist','Backtest','Data','Guide'];
const head=`<!DOCTYPE html>
<html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Portfolio: Total Market</title>
<meta name="description" content="How the list of 20 shares has done: live, worked out afterwards, and in the years before.">
<meta name="theme-color" content="%%day-z1%%" media="(prefers-color-scheme: light)"><meta name="theme-color" content="%%night-z1%%" media="(prefers-color-scheme: dark)">
<style>/*CSS*/</style><script>/* the letters are asked for at once, not when the first words are laid out: they stand in the first picture of the screen */document.fonts.forEach(f=>f.load())</script></head>
<body><a class="skip" href="#who">Skip to the first part</a><p id="say" class="vh" role="status"></p>
<header class="bar" id="bar"><div class="bar-in">
  <nav class="site" id="site" aria-label="Site"><button class="menu-btn" type="button" popovertarget="menu" aria-controls="menu"><svg class="ic"><use href="#i-menu"/></svg>Portfolio</button><ul id="menu" class="menu" popover="auto">${menu.map(m=>`<li><a ${m==='Portfolio'?'href="#result" aria-current="page"':`href="#${m.toLowerCase()}-page" data-page="${m}"`}>${m}</a></li>`).join('')}</ul></nav>
  <fieldset class="pick"><legend class="vh">Which portfolio to show</legend><div class="seg"><label><input type="radio" name="list" value="tm" checked><span>Total Market</span></label><label><input type="radio" name="list" value="n1000"><span>Nifty 1000</span></label><label><input type="radio" name="list" value="small"><span>Smaller <span class="wide">companies</span></span></label></div></fieldset>
  <nav class="stops only-tm" id="stops" aria-label="Parts of this page">${tabs.map((t,i)=>`<a href="#${t[0]}"${i?'':' aria-current="true"'}><b>${t[1]}</b></a>`).join('')}</nav>
  <p class="asof"><a id="asof" href="#ages"><span class="wide">Prices to the close of </span><span class="slim">Close of </span><b>Thu 24 Dec<span class="wide"> 2026</span></b></a></p>
</div></header>
<main class="pf">`;
let body=head+result+shares+record+doubts+'</main>'+foot+icons+'<noscript><p>This page draws its figures with JavaScript. Please turn it on.</p></noscript>\n<script>/*JS*/</script>\n</body></html>\n';
body=body.replace('%%BUMPY%%','Its days swing about one and a half times as much as the market’s.').replace('%%BUMPY2%%','1.5 times live, 1.4 times from January to September, 1.6 times in the years before.');
fs.writeFileSync(at('portfolio.body.html'),body);
const css=theme()+'\n'+txt('portfolio.css'),html=named(body).replace('/*CSS*/',()=>css).replace('/*JS*/',()=>script([txt('data.js'),txt('portfolio.js')]));
fs.writeFileSync(at('../portfolio.html'),html);console.log('portfolio.html',(Buffer.byteLength(html)/1024).toFixed(0)+' KB');
