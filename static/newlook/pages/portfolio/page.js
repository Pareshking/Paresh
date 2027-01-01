/* Portfolio: the whole record of the Total Market list, live and worked out never joined, and the two younger lists. Every sentence with a figure is written here from F, the
   figures of src/newlook/figures/portfolio.py; where a figure can stand on the other side of zero the sentence has both forms. FN: names. B: the years before, null until the site holds them */
const F=FIGURES.F;
/* no list at all to tell about: the page says so and stops. Without a share in the Total Market list alone it stops further down, after the two other lists (S411) */
const ALONE=()=>{const others=Object.values(F.young||{}).some(Boolean),more=others?' The buttons above lead to the two other lists.':'';return`<div class="lead-band only-tm"><div class="wrap"><p class="kick"><b>Portfolio</b></p><h1 id="h1">${F.empty?'The Total Market list holds no share now.':others?'The Total Market list could not be read just now.':'No list to show today.'}</h1><p class="say">${F.empty?INCASH(F.empty)+' Its record is kept and is shown again when it buys.':'The site could not read what the Total Market list holds. Its record is kept and comes back with the next night’s prices.'}${more}</p></div></div>`};
if(F.none&&!Object.values(F.young||{}).some(Boolean)){$('main').innerHTML=`<section id="result" class="zone z1 tab-a">${ALONE()}</section>`;$$('.pick,#kinds,#ages,#tabs,#stops'+(F.as_of?'':',.asof')).forEach(e=>e.remove());if(F.as_of)$('.asof').textContent='Prices to the close of '+day(F.as_of,{wd:1,y:1});header();return}
const B=F.before,END=F.as_of,ED=day(END),MN=s=>MON[+s.slice(5,7)-1],YR4=s=>s.slice(0,4),MNY=s=>MN(s)+(YR4(s)===YR4(END)?'':' '+YR4(s)),/* a month of another year names its year */LIVE=F.live||[],LIVE0=F.start,OLD=F.old||[];
/* ---------- small words ---------- */
/* own: [its whole name, a short one]. nm: the whole name, or as many of its first words as a picture has room for */
const own=s=>(F.names[s]||[s,s]),brief=s=>own(s)[1],nm=s=>{const w=own(s)[0].split(' ');let n=w.length;while(n>2&&w.slice(0,n).join(' ').length>23)n--;while(n>1&&n<w.length&&/^(and|of|&|the)$/i.test(w[n-1]))n--;const t=w.slice(0,n).join(' ');return t.length>25?brief(s):t};
const pc=(v,p=1)=>v==null?NA:sg(v,p),flat=(v,p=1)=>v==null?NA:Math.abs(v).toFixed(p),list3=and,many=(n,a,b=a+'s')=>num(n)+' '+(n===1?a:b),upto=(a,z)=>a===z?a:a+' to '+z;
const SW=k=>`<i class="sw ${k}"></i>`,LI='<i class="key yours"></i>',MKI='<i class="key mkt"></i>',MKN='<i class="key mkt" role="img" aria-label="market"></i>';
const para=(c,t,x='')=>`<p class="${c}"${x}>${t}</p>`,say=t=>para('say',t),one=t=>para('say one',t),fine=t=>para('fine',t),slimp=t=>para('say slim',t),certain=(b,t)=>para('sure',`<b>${b}</b> ${t}`),fig=(id,o='')=>`<figure id="${id}" class="viz${o}"></figure>`,side=(...a)=>`<div class="side">${a.join('')}</div>`;
const wide=t=>`<span class="wide">${t}</span>`,slim=t=>`<span class="slim">${t}</span>`,ico2=k=>`<svg class="ic"><use href="#i-${k}"/></svg>`,down=(h,t)=>`<a class="on-link" href="#${h}">${t} ${ico2('down')}</a>`;
const ask=(id,q,a,w,v,c='')=>`<details class="ask" id="${id}"><summary><b>${q}</b> <span>${a}</span></summary><div class="inside ${c}"><div class="words">${w}</div><div class="shown">${v}</div></div></details>`,asks=(name,...a)=>`<div class="asks" role="group" aria-label="${name}">${a.filter(Boolean).join('\n')}</div>`;
const table=(head,rows,c='')=>`<table class="tbl num mini ${c}"><thead><tr>${head.map((h,i)=>i?`<th scope="col">${h}</th>`:'<td></td>').join('')}</tr></thead><tbody>${rows.map(r=>`<tr>${r.map((q,i)=>i?`<td>${q}</td>`:`<th scope="row">${q}</th>`).join('')}</tr>`).join('')}</tbody></table>`;
const two=(a,an,b,bn,p=1)=>`<dl class="two num"><div><dt>${LI}${an}</dt><dd>${pc(a,p)}</dd></div><div><dt>${MKI}${bn}</dt><dd>${pc(b,p)}</dd></div></dl>`,region=(id,name,t='')=>`<p class="fine onward" hidden>More columns to the right: push the table sideways.</p><div class="wide-t${t}" tabindex="0" role="region" aria-label="${name}"><table class="num" id="${id}"></table></div>`;
/* a figure the site does not hold yet, said in its own place */
const notyet=(what,why)=>`<p class="none"><b>Not here yet:</b> ${what}. ${why}</p>`;
const IX='Nifty Total Market',OUTK='worked out',M0=F.months||[],OUT=M0.filter(r=>r[1]===OUTK),LV=M0.filter(r=>r[1]!==OUTK),LAST=M0.at(-1),RUN=LAST&&LAST[1]==='running',DONE=LV.filter(r=>r[1]!=='running'),SEEN=DONE.filter(r=>r[4]!=null),AHEAD=SEEN.filter(r=>r[2]>r[3]).length;
const GR=(a,k=1)=>a.length&&a.at(-1)[k]!=null?a.at(-1)[k]-100:null,liveA=GR(LIVE),liveB=GR(LIVE,2),outA=GR(OLD),outB=GR(OLD,2),LEAD=liveB==null?null:liveA-liveB;
const span=L=>L.length?upto(MN(L[0][0]),MN(L.at(-1)[0])):'',OUTS=span(OUT),OUTY=OUT.length?YR4(OUT.at(-1)[0]):'',OUTW=OUTS+' '+OUTY,slimM=s=>s.replace(/[A-Z][a-z]+/g,m=>m.slice(0,3));
/* the first purchase, with its year as soon as another January has come */
const aged=(d,t)=>YR4(d)===YR4(END)?t:t+' '+YR4(d),FIRST=F.first?aged(F.first,longDay(F.first)):'';
const soFar=RUN?' so far':'',inMonth=LAST?MN(LAST[0]):'',MONTH=inMonth+soFar;
/* the rules: which ones made the lists so far, and the check that comes next (or was made at today's close) */
const NEWDAY='2026-12-31',OLDMADE=END<NEWDAY,MADE=F.check&&F.check[0]===END,HELDNEW=F.fill>=NEWDAY,onDay=s=>day(s,{wd:1}).slice(0,3)+' '+longDay(s);
const RULE=()=>`below ${ord(F.rules.place)} place, more than ${F.rules.price}% below its one-year high, or below both its averages, of ${F.rules.average} and 50 days`;
const ATL=F.at_limit,ALD=ATL?ATL.at.filter(a=>a[3]).length:0,LIMIT=s=>F.stuck?.includes(s)?'price stuck':F.limited?.[s]?'trading limited since '+day(F.limited[s]):'';
const PAST=F.held?F.held.filter(h=>h.st==='sell'||h.off):[],NEAR=F.held?[...F.held].filter(h=>h.hi!=null&&!PAST.includes(h)).map(h=>{const r=(1-(1-F.rules.price/100)/(1+h.hi/100))*100,avg=h.rule==='average'&&h.room!=null&&h.room<r;/* its averages can be nearer than the 20% line, as Actions says */return[h,avg?h.room:r,avg?'below both its averages':`to the ${F.rules.price}% line`]}).sort((a,b)=>a[1]-b[1])[0]:null;
const crossed=h=>h.off&&h.st!=='sell'?'no longer among the companies the list chooses from':h.rule!=='close'&&h.hi!=null&&h.hi< -F.rules.price?`${under(h.hi,F.rules.price)}% below its one-year high`:h.rule==='average'?'below both its averages':h.rule==='close'?`without a close of ${longDay(END)}`:`below ${ord(F.rules.place)} place`,under=(v,line)=>Math.abs(v).toFixed([1,2,3].find(d=>Math.abs(v).toFixed(d)!==line.toFixed(d))||4)/* a hair past the line: 20.04%, not 20.0% */;
const names3=a=>list3(a.map(brief)),NOPRICE=F.held?F.held.filter(h=>h.t==null&&h.last):[];
const DAYEND=NIGHTOF(END)?'today’s close':`the close of ${longDay(END)}`;
const lineNow=()=>{const see='<a href="#hold">See the 20</a>',P=PAST.filter(h=>h.rule!=='close'),n=P.length,mute=PAST.length-n,no=mute?` ${cap(many(mute,'share has','shares have'))} no close of ${longDay(END)}.`:'';if(MADE&&F.plan.out.length)return`<b>The check of ${longDay(END)} is made:</b> ${many(F.plan.out.length,'share leaves','shares leave')}, ${num(F.plan.in.length)} come${F.plan.in.length===1?'s':''} in, at the close of ${longDay(F.check[1])}. ${see}`;
  if(HELDNEW&&F.fill===END)return`The list by the rules from January 2027 was bought at ${DAYEND}. ${see}`;return n?`<b>${n===1?'One share is':cap(num(n))+' shares are'} past a selling line:</b> ${n<4?names3(P.map(h=>h.s)):names3(P.slice(0,3).map(h=>h.s))+' among them'}.${no} ${see}`:`No share is past a selling line.${no} ${see}`};
/* how many rose and fell, with the verb that fits, for none, one and many */
const UPDN=(u,d,n)=>!u&&!d?'None has moved':u===n?n===1?'It has risen':`All ${n} have risen`:d===n?n===1?'It has fallen':`All ${n} have fallen`:`${u||'none'} ${u<2?'has':'have'} risen${u+d<n?',':' and'} ${d||'none'} ${d<2?'has':'have'} fallen${u+d<n?` and ${n-u-d} ${n-u-d===1?'stands where it was':'stand where they were'}`:''}`;
/* points better or worse, in whole ones; '' when the two are level */
const beat=v=>{const n=Math.round(Math.abs(v));return n?`${n} point${n===1?'':'s'} ${v>0?'better':'worse'}`:''};
/* the day's closes have not come: said at the top, in the Dashboard's words */
const OVER=F.days?overdue(END,F.days.dates,F.days.shut.map(r=>r[0]),FIGURES._busy):'',lateBox=()=>OVER?`<div class="box">${ico('care')}<div><p>${OVER}</p></div></div>`:'';
/* the first screen */
/* how far a list stands from its index since it went live: what the headline of each of the three begins with. A count of months alone named the one good month of a list 8 points behind (S415) */
const stands=(a,b,who)=>{const d=a==null||b==null?null:a-b,live=' since it went <em class="live">live</em>';return(d==null?pc(a):Math.abs(d)<1?'Level with '+who:`${flat(d)} points ${d>0?'ahead of':'behind'} ${who}`)+live};
const headline=()=>{const a=stands(liveA,liveB,'the market');return OUT.length?`${a}. <br class="wide">${outA>liveA?'The big gain was':'Its first months were'} <em class="after">worked out afterwards</em>.`:a+'.'};
const inAll=n=>n===1?'its one finished month':n===2?'both finished months':`all ${num(n)} finished months`,YOUNG=n=>n<12?' Too short to judge.':'';
const record3=(done,ahead,run,x,unseen='')=>{const n=done,h=n?ahead===n?`Ahead in ${inAll(n)}.`:ahead===0?`Behind in ${inAll(n)}.`:`Ahead in ${num(ahead)} of ${num(n)} finished months.`:'No finished month yet.';return`<b>${h}</b>${run&&x!=null?` In ${run} so far it is ${Math.abs(x)<.05?'level':x>0?'ahead':'behind'}.`:''}${YOUNG(n)}`};
const now3=()=>{const L=F.last.rows.at(-1),v=LIVE.map(r=>r[1]),top=Math.max(...v),hi=LIVE.find(r=>r[1]===top),dn=(LIVE.at(-1)[1]/top-1)*100,pair=(a,b)=>`<b>${pc(a)}</b><span>${MKN}${pc(b)}</span>`;
  return`<dl class="now num"><div><dt>${longDay(END)}</dt><dd>${L?pair(L[1],L[2]):NA}</dd></div><div><dt>${MONTH}</dt><dd>${pair(LAST[2],LAST[3])}</dd></div><div><dt>${dn>-.05?'<span class="nb">At its high</span>':`<span class="nb">Below its high</span> <span class="nb">of ${day(hi[0])}</span>`}</dt><dd><b>${dn>-.05?'0.0%':flat(dn)+'%'}</b></dd></div></dl>`};
const NOWHERE=`The same rule on the prices of the years before is not on this site’s server yet.`;
const first=()=>`
  <div class="lead-band only-tm"><div class="wrap">
    <div class="opening"><p class="kick"><b>Portfolio: Total Market</b> <span class="about wide"><b>On paper, no real money.</b> 20 shares, picked once a month by rule. After ${F.cost}% to buy and sell, before tax, no dividends on either side. No advice: shares can lose you money.</span></p>
    <h1 id="h1">${headline()}</h1>${lateBox()}
    <p class="about slim"><b>On paper, no real money.</b> 20 shares, picked by rule. After ${F.cost}% to buy and sell, before tax, no dividends. No advice: shares can lose you money.</p>
    <p class="oldrule" id="t-old"><b>${OLDMADE?'All of this was earned by the old rules for selling, in force until December 2026.':'To December 2026, all of this was earned by the old rules for selling.'}</b></p>
    <div class="cards">
      <article class="card live"><p class="how"><b>${SW('live')}Live</b> <span>since ${dt(LIVE0).getUTCDate()} ${wide(MN(LIVE0))}${slim(MN(LIVE0).slice(0,3))}</span></p>${two(liveA,'The list',liveB,IX)}
        <p class="mo" id="t-live">${record3(SEEN.length,AHEAD,RUN?inMonth:'',LAST[4])}</p>
        ${now3()}
        <p class="line-now" id="t-line">${lineNow()}</p></article>
      ${OUT.length?`<article class="card work"><p class="how"><b>${SW('after')}Worked out</b> <span>${wide(OUTW)}${slim(slimM(OUTS))}</span></p>${two(outA,'The list',outB,IX)}
        <p class="mo"><b>Ahead in ${num(OUT.filter(r=>r[2]>r[3]).length)} of ${num(OUT.length)} months.</b> Never recorded: counted from old prices, after they were known.</p></article>`:''}
      <article class="card before night"><p class="how"><b>${SW('before')}The years before</b> <span>${B?`${B.years[0][0]} to ${B.years.at(-1)[0]}, worked out too`:'to 2025'}</span></p>${B?two(B.four_years[0],'The rule',B.four_years[1],IX,0):'<p class="none"><b>Not here yet.</b></p>'}
        <p class="mo">${B?`<b>${B.years.at(-1)[0]} alone: ${pc(B.years.at(-1)[1])}, the index ${pc(B.years.at(-1)[2])}.</b> ${B.years.at(-1)[1]<0?'A bad year, just before 2026.':''}${wide(` Ahead of the index in ${BM.filter(r=>r[3]>0).length} of ${BM.length} months.`)}`:NOWHERE+(F.rule.fell_pct?` What is: tried on the prices since ${MN(F.rule.since)} ${YR4(F.rule.since)}, the rules from January 2027 were once ${flat(F.rule.fell_pct)}% below their high, the market ${flat(F.rule.index_fell_pct)}%.`:'')}</p></article>
    </div></div>
    <div>${fig('c-strip')}</div>
  </div></div>`;
const BM=B?B.months.filter(r=>r[0]>=B.years[0][0]):[];
/* ---------- the two younger lists ---------- */
const YK={small:'smaller_companies',n1000:'nifty_1000'},YN={small:'Smaller companies',n1000:'Nifty 1000'},Y=k=>F.young[YK[k]];
/* the index beside a younger list: its name; for the Nifty 1000 list, whose index changed once (lib/yardstick.py), "its index" over a span that holds both */
const IXY=y=>y.joined?'Its index':y.index,INDEXED=(id,y)=>id==='small'||y.index!==IX;
const rup=v=>v==null?NA:'\u20B9'+inIN(v,v<1000?2:0),r1=v=>'\u20B9'+inIN(v,0);
/* the shares of a younger list that a selling rule of January 2027 would take, whichever rule it is: the line under the high alone said "none" while two stood past the last place (S415) */
const overLine=y=>{const R='a selling line of the rules from January 2027',b=r=>brief(r.s),L=y.shares.filter(r=>r.off||r.hi!=null&&r.hi< -y.line||r.st==='sell'&&r.rule!=='close').sort((a,b)=>(a.hi??0)-(b.hi??0)),how=r=>r.off&&r.st!=='sell'?'no longer among the companies the list chooses from':r.hi!=null&&r.hi< -y.line?`${under(r.hi,y.line)}% below its one-year high`:r.rule==='average'?'below both its averages':r.pl?`${ord(r.pl)}, below ${ord(y.buffer)} place`:`below ${ord(y.buffer)} place`;return!L.length?`None is past ${R}.`:`${L.length===1?'One is':cap(num(L.length))+' are'} past ${R}: ${L.length<4?L.map(r=>`${b(r)}, ${how(r)}`).join('; '):list3(L.map(b))}.`};
/* half of its shares or more are hardly traded: said before the figures it made on paper. whole: the sum from which whole shares make equal parts, from the closes of the day (book_figures.whole_shares) */
const thinLine=y=>y.thin?`<p class="intro"><b>These shares trade little:</b> ${y.thin[0]===y.thin[1]?`each of the ${y.thin[1]}`:`${y.thin[0]} of the ${y.thin[1]}`} less than ₹10 Cr on a usual day. They may not be bought or sold at the price shown.</p>`:'',lakh1=v=>{const l=v/1e5;return l>=100?'₹'+Math.ceil(l/10)/10+' Cr':'₹'+(l<10?Math.ceil(l*10)/10:Math.ceil(l))+' lakh'},wholeLine=w=>w?`In whole shares 20 equal parts take ${lakh1(w.all)} or more: one share of ${own(w.s)[0]} costs ${rup(w.p)}. From about ${lakh1(w.even)} every part comes within a tenth of its size.`:'';
const twenty=(id,y)=>{const R=y.shares,up=R.filter(r=>r.b>r.a).length,dn=R.filter(r=>r.b!=null&&r.b<r.a).length,late=R.filter(r=>r.last),fresh=y.fill===END;if(y.empty)return`<section class="twenty" aria-labelledby="h20-${id}"><h2 class="h4" id="h20-${id}">It holds no share since the close of ${longDay(y.empty.day)}</h2><p class="fine">Each was past a line and no share passed the filters, so all its money is cash, on paper.</p></section>`;return`<section class="twenty" aria-labelledby="h20-${id}"><h2 class="h4" id="h20-${id}">The ${R.length} it holds, since the close of ${longDay(y.fill)}</h2><p class="fine">${fresh?`Bought or kept at ${DAYEND}, so nothing has moved yet.`:`${UPDN(up,dn,R.length)}. Some were held before: this is the change since that day only.`}</p><p class="fine">${overLine(y)}</p>${late.length?`<p class="fine">No price of ${longDay(END)} for ${list3(late.map(r=>`${brief(r.s)} (its last one is of ${day(r.last)})`))}.</p>`:''}<table class="tbl num mini"><thead><tr><td></td><th scope="col">${wide('Part of the money,')}${slim('Part,')} ${day(y.fill)}</th><th scope="col">Close of ${day(y.fill)}</th><th scope="col">Close of ${ED}</th><th scope="col">Change</th></tr></thead><tbody>${R.map(r=>`<tr><th scope="row"><a class="nl" href="${toShare(r.s)}"><span>${nm(r.s)}</span></a></th><td class="l">${r.w.toFixed(1)}%</td><td class="l">${rup(r.a)}</td><td class="l">${rup(r.b)}${r.last?`<small>${day(r.last)}</small>`:''}</td><td>${pc(r.g)}</td></tr>`).join('')}</tbody></table></section>`};
const young=id=>{const y=Y(id),name=YN[id];if(!y)return`<div class="lead-band only-${id}"><div class="wrap"><p class="kick"><b>Portfolio: ${name}</b></p><h1>This list could not be read just now.</h1><p class="say">The two others stand. Load the page again in a few minutes.</p></div></div>`;
  const D=y.months.filter(r=>r[1]!=='running'),S=D.filter(r=>r[4]!=null),a=S.filter(r=>r[2]>r[3]).length,n=S.length,run=y.months.at(-1),running=run[1]==='running',ixw=INDEXED(id,y)?'its index':'the market';
  const h1=`${stands(y.a,y.b,ixw)} in ${aged(y.start,MN(y.start))}.`;
  const each=n===2&&a===1?`<b>${S.map(r=>(r[2]>r[3]?'Ahead':'Behind')+' in '+MN(r[0])).join(', ').replace(', B',', b').replace(', A',', a')}.</b>${running&&run[4]!=null?` In ${MN(run[0])} so far it is ${Math.abs(run[4])<.05?'level':run[4]>0?'ahead':'behind'}.`:''}${YOUNG(n)}`:record3(n,a,running?MN(run[0]):'',run[4]);
  const year=new Date(dt(y.start));year.setUTCFullYear(year.getUTCFullYear()+1);const when=`at the start of ${MON[year.getUTCMonth()]} ${year.getUTCFullYear()}`,W=[['How often it is ahead','more finished months'],...(END<year.toISOString().slice(0,10)?[['How deep it can fall',`its first year, ${when}`]]:[]),['Skill or luck','years; a few months can be chance either way']];
  const days=y.sell?Math.ceil(100/y.sell):null,sold=y.sell==null?'':`<div><dt>Could be sold in one day<small>with a tenth of a usual day’s trading</small></dt><dd>₹${y.sell<1?(y.sell*100).toFixed(y.sell<.1?1:0)+' lakh':(y.sell<10?y.sell.toFixed(1):Math.round(y.sell))+' Cr'}</dd></div>${days>3?`<div><dt>Days to sell the thinnest share<small>with ₹100 Cr in all</small></dt><dd>${days.toLocaleString('en-IN')}</dd></div>`:''}`;
  const facts=id!=='small'&&y.same==null?'':id==='small'?`<div><dt>The whole market<small>Nifty Total Market, over the same days</small></dt><dd>${pc(y.market)}</dd></div>`:`<div><dt>Shares it has in common<small>with the Total Market list${y.same>9?': hardly a second opinion':''}</small></dt><dd>${y.same} of ${y.shares.length}</dd></div>`;
  const note=(id==='small'&&y.same!=null?(y.same?`It shares ${num(y.same)} of its ${y.shares.length} shares with the Total Market list.`:'It shares none of its shares with the Total Market list, whose longer past is not its own.')+' ':'')+`It counts from ${longDay(y.start)}, the day of the first purchase${LIVE0||F.empty?`; the Total Market list from ${longDay(LIVE0||F.empty.since)}`:''}.`;
  return`
  <div class="lead-band only-${id}"><div class="wrap">
    <p class="kick"><b>Portfolio: ${name}</b> <span class="about wide"><b>On paper, no real money.</b> 20 shares, picked once a month by the same rule. After ${F.cost}% to buy and sell, before tax, no dividends on either side. No advice: shares can lose you money.</span></p>
    <h1>${h1}</h1>${lateBox()}${thinLine(y)}
    <p class="about slim"><b>On paper, no real money.</b> 20 shares, picked once a month by the same rule. After ${F.cost}% to buy and sell, before tax, no dividends on either side. No advice: shares can lose you money.</p>
    <div class="start"><div class="left">
      <article class="card live"><p class="how"><b>${SW('live')}Live</b> <span>${wide('since it was first bought, on')}${slim('first bought on')} ${longDay(y.start)}</span></p>${two(y.a,'The list',y.b,IXY(y))}
        <p class="mo">${each}${y.b==null?` The ${y.index}’s close of ${longDay(END)} has not come.`:''}</p></article>
      <p class="oldrule"><b>${OLDMADE?'Earned by the old rules for selling, in force until December 2026.':'To December 2026, earned by the old rules for selling.'}</b> ${id==='small'?'That index is the nearest there is: most of these companies are smaller still.':`${y.joined?y.joined[2]+' NSE':'NSE'} announced ${y.joined?'that index':'its own Nifty 1000 index'} only on 12 November 2026; its daily file has it since 16 November.`}</p>
      ${fig('c-'+id)}
      <p class="none"><b>Nothing before that:</b> only the Total Market list has worked-out months.</p></div>
      ${twenty(id,y)}
    </div>
    <div class="can"><div><h2 class="h4">What can be said already</h2><dl class="facts">${facts}${sold}</dl>${fine(note)}${y.whole?fine('<b>And the smallest sum?</b> '+wholeLine(y.whole)):''}</div>
    <div><h2 class="h4">What has to wait</h2><ul class="waits">${W.map(w=>`<li><b>${w[0]}:</b> <span>${w[1]}</span></li>`).join('')}</ul></div></div>
    <p class="out end"><a href="actions?list=${listWord(id)}#tonight">What the rule would change: Actions ${ico2('right')}</a><a href="backtest#expect">How the rule did in other years, and what to expect: Backtest ${ico2('right')}</a></p>
  </div></div>`};
/* ================= small words of the pictures. frame, trace, T, H, VL, tip, QUEUE: theme.js ================= */
/* a scale keeps the size it was drawn for and grows when the data need more */
const lo_=(v,...a)=>Math.min(v,...a.flat()),hi_=(v,...a)=>Math.max(v,...a.flat());
const YO='var(--yours)',MK='var(--mkt)',I2='var(--ink2)',HL=HALO(4),CUR='<g class="cur"></g>';
/* figures: rounded once; a real minus */
const rnd=(v,p)=>(Math.round(Math.abs(v)*10**p+1e-6)/10**p).toFixed(p),sp=(v,p=1)=>v==null?NA:(+rnd(v,p)===0?'':v>0?'+':'\u2212')+rnd(v,p),inr=(v,p=0)=>'\u20B9'+inIN(v,p),mon=(s,y)=>MON[+s.slice(5,7)-1]+(y?' '+s.slice(0,4):''),M3=i=>MON[i].slice(0,3);
const NARROW='style="font-stretch:75%"';/* the narrowest phones: a word that must stay inside its frame */
const YS='style="font-size:var(--pic-name);fill:var(--yours-t);font-weight:600"',BS='style="font-size:var(--pic-name);fill:var(--mkt-t);font-weight:600"',NS15='style="font-size:var(--pic-name);font-weight:600"';
const rim=(x,y,w,h)=>`<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${Math.max(1,w).toFixed(1)}" height="${Math.max(1,h).toFixed(1)}" rx="3" style="fill:none;stroke:var(--ink);stroke-width:1.5"/>`;
/* ---------- one set of signs. L live: full. A worked out for January to September: hatched. B the years before: open, its rim broken. who: y the list, m the market, i what else one compares with ---------- */
let pid=0;
const inks=()=>{const id='st'+(++pid),pt=(n,c)=>`<pattern id="${id}${n}" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="2.3" height="5" style="fill:${c}"/></pattern>`;
  return{defs:`<defs>${pt('y',YO)}${pt('m',MK)}${pt('i',I2)}</defs>`,b(x,y,w,h,who,k,o=''){w=Math.max(1,w);h=Math.max(1,h);const c={y:YO,m:MK,i:I2}[who],at=d=>`x="${(x+d).toFixed(1)}" y="${(y+d).toFixed(1)}" width="${Math.max(.6,w-2*d).toFixed(1)}" height="${Math.max(.6,h-2*d).toFixed(1)}" rx="${Math.min(w,h)>7?2:0}"`;
    return k==='L'?`<rect ${at(0)} style="fill:${who==='i'?'color-mix(in srgb,var(--ink2) 62%,var(--bg))':c};${o}"/>`:k==='A'?`<rect ${at(.6)} style="fill:url(#${id}${who});stroke:${c};stroke-width:1.2"/>`:`<rect ${at(.7)} style="fill:none;stroke:${c};stroke-width:${w<7?1.2:1.6};stroke-dasharray:${w<7?'2.6 1.6':w<14?'3.4 2':'5 3'}"/>`}}};
const KEY={L:'ful',A:'hat',B:'hol'},KIND={L:'live',A:'worked out',B:'worked out'};
const fr=(id,o)=>{const h=$('#'+id);if(h)frame(h,o)};
/* ---------- which list is shown ---------- */
const list=()=>document.documentElement.dataset.list||'tm';
/* a picture whose figures are missing or broken says so in its own place; all the others are drawn */
const draw=(id,f)=>QUEUE.guard(f,e=>{const h=$('#'+id);if(h)h.outerHTML='<p class="none lost">The figures of this part have not come. Everything else on the page stands.</p>';console.error(id,e)});
const OWN={small:()=>'Nifty Microcap 250',n1000:m=>Y('n1000').joined&&m>Y('n1000').joined[0].slice(0,7)?Y('n1000').index:IX};/* the index beside each list in a month */
const pick=v=>{if(v==='tm')delete document.documentElement.dataset.list;else document.documentElement.dataset.list=v;$$('input[name=list]').forEach(i=>i.checked=i.value===v);document.title='Portfolio: '+{tm:'Total Market',n1000:'Nifty 1000',small:'Smaller companies'}[v]};
/* a chart whose reading rests elsewhere than at its first point starts its arrow keys there */
const from=(id,i)=>{const r=$('#'+id+' input[type=range]');if(r)r.value=i};
/* the picture of a younger list */
const younger=L=>{if(!Y(L))return;const YM=(Y(L)?Y(L).months:[]).filter(r=>r[2]!=null&&r[3]!=null),d0=Y(L)&&dt(Y(L).start).getUTCDate(),MNAME=(r,i)=>i||d0===1?MN(r[0])+(r[1]==='running'?' to the '+ord(dt(END).getUTCDate()):''):MN(r[0])+', from the '+ord(d0);draw('c-'+L,()=>rows('c-'+L,{rows:YM.map((r,i)=>({n:MNAME(r,i),k:'L',v:[[r[2],'y','the list'],[r[3],'m',INDEXED(L,Y(L))?'the index':'the market']]})),nw:178,home:0,label:'The live months: '+YM.map((r,i)=>`${MNAME(r,i)}: the list ${sg(r[2])}, the ${OWN[L](r[0])} ${sg(r[3])}`).join('; ')+'.',how:'one row is one live month. Orange: the list. Blue: the index. Left of the line: a loss.',table:{head:['Month','The list',INDEXED(L,Y(L))?'The index':'The market','Nifty 500'],rows:YM.map((r,i)=>[MNAME(r,i),sg(r[2]),sg(r[3]),sg(r[5])])},read:'Read the live months'}));from('c-'+L,0);};
const choose=then=>$$('input[name=list]').forEach(i=>i.addEventListener('change',()=>change(()=>{listKeep(i.value);pick(i.value);scrollTo({top:0,behavior:'instant'});then()},'Now showing another portfolio')));
/* no share in the Total Market list, or it could not be read: its place says so, and the buttons lead to the two others (S411) */
if(F.none){$('main').innerHTML=`<section id="result" class="zone z1 tab-a" tabindex="-1" aria-label="The result">${ALONE()}${young('small')}${young('n1000')}</section>`;$$('#kinds,#ages,#tabs,#stops').forEach(e=>e.remove());$('.asof').textContent='Prices to the close of '+day(END,{wd:1,y:1});
  const shown=()=>{if(list()!=='tm')younger(list())},asked=listFirst();if(asked!=='tm')pick(asked);shown();header();choose(shown);phone.addEventListener('change',shown);return}
/* ---------- sums the sentences need ---------- */
const sum=(a,f=r=>r)=>a.reduce((s,r)=>s+f(r),0),by=(a,k,v)=>{const m=new Map;a.forEach(r=>m.set(k(r),(m.get(k(r))||0)+v(r)));return[...m].sort((x,y)=>y[1]-x[1])};
const WHO=F.who?F.who.shares:[],WOLD=F.who_old?F.who_old.shares:[],HELDP=sum(WHO.filter(r=>r[3]),r=>r[2]),GONEP=sum(WHO.filter(r=>!r[3]),r=>r[2]),NH=WHO.filter(r=>r[3]).length,NG=WHO.length-NH,SECP=by(WHO,r=>r[1],r=>r[2]);
const did=v=>v>=0?'brought':'took',sectorWord=s=>s[0].toLowerCase()+s.slice(1),NAMED=s=>s==='Automobiles'?'automobiles':sectorWord(s);
const GAPD=F.who?F.who.to:null,GAPV=F.who?F.who.gap[0]-F.who.gap[1]:0,HASGAP=GAPD&&GAPV< -1&&GAPD!==END&&GAPD!==LIVE0;
const TURN=HASGAP?by(WHO,r=>r[1],r=>F.who.part[r[0]]||0).map(([s,a])=>[s,a,Object.fromEntries(SECP)[s]-a]):[];
const top5=L=>{const G=[...L].sort((a,b)=>b[2]-a[2]).slice(0,5),net=sum(L,r=>r[2]),five=sum(G,r=>r[2]);return{five,net,part:net>0?five/net*100:null,helped:L.filter(r=>r[2]>0).length,rest:net-five}};
const T5=WHO.length?top5(WHO):null,T5O=WOLD.length?top5(WOLD):null;
/* trades: [symbol, bought, sold, price paid, price sold or now, change, trading days, because, kind] */
const TR=F.trades||[],KT=k=>TR.filter(r=>r[8]===k),SOLD=TR.filter(r=>r[2]),upOf=L=>L.filter(r=>r[5]>0).length,TO=KT(OUTK),TL=KT('live'),TB=KT('bought in a worked-out month, sold live'),/* by the two prices: a rise of 0.04% is a rise, though it is printed 0.0% */UPH=(F.held||[]).filter(h=>h.c>h.p).length,DNH=(F.held||[]).filter(h=>h.c<h.p).length;
const why=r=>r[7].replace(/, place \d+$/,''),OLDS=SOLD.filter(r=>r[2]<NEWDAY),NEWS=SOLD.filter(r=>r[2]>=NEWDAY),mid=a=>{const s=[...a].sort((x,y)=>x-y),n=s.length;return n?n%2?s[(n-1)/2]:(s[n/2-1]+s[n/2])/2:null};
/* what it was made of: [100 largest, 150 middle, 250 small, 250 micro] at each list, today last */
const MO=F.made_of,ML=MO?MO.lists:[],smallOf=r=>r[2]+r[3],SZ=MO?MO.size.map(smallOf):[],SNOW=SZ.at(-1)*(F.money.shares+F.money.cash?F.money.shares/(F.money.shares+F.money.cash):1)/* of all its money, the cash with it, as on the Dashboard */,SMX=Math.max(...SZ.slice(0,-1)),NOUT=MO?ML.filter(d=>d<=LIVE0).length:0,swing=MO?MO.sectors.map(r=>{const L=r.slice(1,-1),a=Math.max(...L),z=Math.min(...L);return[r[0],a,ML[L.indexOf(a)],z,ML[L.indexOf(z)],r[1],r.at(-1)]}).sort((x,y)=>(y[1]-y[3])-(x[1]-x[3])):[];
const share=v=>v<.05?'none':Math.round(v)+'%';
/* in which months a part stood at its highest, as it is printed: each of them, not the first alone */
const atTop=(D,V)=>{const t=Math.round(Math.max(...V)),I=D.map((d,i)=>i).filter(i=>Math.round(V[i])===t),n=I.length,a=D[I[0]],z=D[I.at(-1)],m=d=>YR4(d)===YR4(z)?MN(d):MNY(d);return n>2&&I.at(-1)-I[0]===n-1?`from ${m(a)} to ${MNY(z)}`:n<4?'in '+list3(I.map((i,k)=>k===n-1?MNY(D[i]):m(D[i]))):`in ${n} months, first in ${MNY(a)}`};
/* sectors now: [name, part of the list, six months, last month, companies, part of the market] */
const SW9=F.sectors?F.sectors.strength.map(r=>[r[0],MO.sectors.find(q=>q[0]===r[0])?.at(-1)||0,r[1],r[2],r[3],F.sectors.weight[r[0]]??null]):[],HAVE=SW9.filter(r=>r[1]).sort((a,b)=>b[1]-a[1]),NONE9=SW9.filter(r=>!r[1]),BIGNO=F.sectors?Object.entries(F.sectors.weight).filter(([k,v])=>v>=4&&!(MO.sectors.find(q=>q[0]===k)?.at(-1)>0)).sort((a,b)=>b[1]-a[1]):[];
const NOTHELD=BIGNO.map(([k,v],i)=>NAMED(k)+' '+v.toFixed(1)+'%'+(i?'':' of the market')).join(', '),howFar=v=>v>=8?'far ahead':v>=1?'ahead':v<=-8?'far behind':v<=-1?'behind':'level',didDo=v=>v>=1?'gained':v<=-1?'lost':'held its place';
const sectorsLine=()=>{if(!HAVE.length)return'None of its sectors can be counted now.';const a=HAVE[0],b=HAVE.find(r=>r[0]!==a[0]&&Math.sign(r[2])!==Math.sign(a[2]))||HAVE[1],one1=r=>`${NAMED(r[0])} ${r[2]>=1||r[2]<=-1?'is':'is about'} ${howFar(r[2])} ${Math.abs(r[2])<1?'over six months':'over six months'}, and ${didDo(r[3])}${r[3]>=1&&r[2]>=1?' more':''} in the last month`;return cap(one1(a))+(b?`. ${cap(NAMED(b[0]))} is ${howFar(b[2])}.`:'.')};
/* falls */
const FL=F.falls?F.falls.live:null,FO=F.falls?F.falls.old:null,kindOfFall=(f,avg)=>!f?'':f.b!=null&&f.b<=f.a*2/3?'with the market':avg!=null&&avg<=f.a/2?'with most other shares':f.b==null?'':'mostly on its own';
const fallsHead=()=>{const L=[FO&&kindOfFall(FO,null),FL&&kindOfFall(FL,F.fall&&F.fall.all)].filter(Boolean),t=L.length===2&&L[0]===L[1]?'Both times '+L[0]+'.':L.map(x=>'Once '+x+'.').join(' ');return(t||(FO||FL?'Not here yet: what the market did while it fell.':'It has not fallen yet since it went live.'))+(B?` The deepest was mostly its own: <span class="nb">${pc(B.fall.a)}</span> against <span class="nb">${pc(B.fall.b)}.</span>`:'')};
const fellOf=()=>F.together&&F.together.fall?`From ${dt(FL.from).getUTCMonth()===dt(FL.low).getUTCMonth()?dt(FL.from).getUTCDate():longDay(FL.from)} to ${longDay(FL.low)} ${F.together.fall.fell===F.together.fall.of?`all ${F.together.fall.of} of its`:`${F.together.fall.fell} of its ${F.together.fall.of}`} shares fell`:'';
const NEWFALL=F.rule.fell_pct?`By the rules from January 2027, tried on the prices since ${MN(F.rule.since)} ${YR4(F.rule.since)}, it fell ${flat(F.rule.fell_pct)}% at the most; the market ${flat(F.rule.index_fell_pct)}%.`:'';
/* the worked-out gain: the stretch of months that made it, and what the others made together */
const STRETCH=(()=>{const G=(L)=>(L.reduce((a,r)=>a*(1+r[2]/100),1)-1)*100;let best=null;for(let i=0;i<OUT.length;i++)for(let j=i;j<OUT.length;j++){const g=G(OUT.slice(i,j+1));if(!best||g>best.g)best={g,i,j}}if(!best)return null;const rest=OUT.filter((r,k)=>k<best.i||k>best.j);return{from:MN(OUT[best.i][0]),to:MN(OUT[best.j][0]),n:rest.length,rest:G(rest)}})();
/* how long a rule that is truly better can stay behind: the part of the bell curve under zero, from how much its lead has swung from month to month */
const WAITS=B?(()=>{const v=[...B.months.map(r=>r[3]),...M0.filter(r=>r[1]!=='running'&&r[4]!=null).map(r=>r[4])],m=sum(v)/v.length,s=Math.sqrt(sum(v,x=>(x-m)**2)/(v.length-1)),erf=x=>{const t=1/(1+.3275911*Math.abs(x)),y=1-((((1.061405429*t-1.453152027)*t+1.421413741)*t-.284496736)*t+.254829592)*t*Math.exp(-x*x);return x<0?-y:y},N=y=>50*(1+erf(-5/12*12*y/(s*Math.sqrt(12*y))/Math.SQRT2)),P=v=>[[10,'1 of 10'],[20,'1 of 5'],[25,'1 of 4'],[30,'3 of 10'],[33.3,'1 of 3'],[40,'4 of 10'],[50,'half']].sort((a,b)=>Math.abs(a[0]-v)-Math.abs(b[0]-v))[0][1];return`A rule truly 5 points a year better is still behind after one year in ${P(N(1))} cases, after five in ${P(N(5))}.`})():'';
const AL=F.alone||[],ALW=AL.map(r=>`${r[0]==='old'?`from ${OUTS} ${OUTY}, worked out`:'live'} it made ${pc(r[1])}, the rules ${pc(r[2])}`);
const CA=F.carry,THIN=CA&&CA.thin,CR=CA?[...CA.now].filter(v=>v!=null).sort((a,b)=>a-b):[],CRW=CR.length?[...new Set(CR.map(v=>v<10?v.toFixed(1):String(Math.round(v))))].join(' to '):null,CL=CA?CA.lists.filter(r=>r[1]!=null):[],D100=CR.length?[...new Set(CR.map(v=>Math.ceil(100/v)).sort((a,b)=>a-b))].join(' to '):'';
/* ---------- the parts ---------- */
const result=()=>`
<section id="result" class="zone z1 tab-a" tabindex="-1" aria-label="The result">${first()}${young('small')}${young('n1000')}
  <div class="wrap only-tm">
    ${asks('The months in figures',
      ask('months','Every month and quarter in figures',F.quarters.some(q=>q[1]===OUTK)?`Quarters worked out: ${list3(F.quarters.filter(q=>q[1]===OUTK).map(q=>pc(q[2])))}. Live since ${longDay(LIVE0)}: ${pc(liveA)}.`:`Live since ${longDay(LIVE0)}: ${pc(liveA)}.`,say(`The two kinds stand apart, and nothing is added up across ${longDay(LIVE0)}: no total for 2026.`)+fine(`${MNY(M0[0][0])} counts from the close of ${FIRST}, the day of the first purchase. Nifty 500 Momentum 50 is NSE’s own list of 50 strong shares. The record itself was kept against the Nifty 500.`),region('t-months','Months and quarters')),
      ask('made','How was each month made?',`${OUTS}${wide(OUT.length?` on ${longDay(F.made[0][3])},`:'')} from old prices. ${list3(LV.filter(r=>r[1]==='live').map(r=>MN(r[0])))} ${LV.filter(r=>r[1]==='live').length>1?'were':'was'} recorded.`,say(LV.filter(r=>r[1]==='live').map((r,i)=>`${MN(r[0])}${i?' on ':' was recorded on '}${longDay(F.made.find(q=>q[0]===r[0])[3])}`).join(', ')+'. Once recorded, a month is not changed.'+LV.filter(r=>r[1]!=='live').map(r=>` ${MN(r[0])} ${r[1]==='running'?'is still running':'is finished and not recorded yet'}.`).join(''))+fine(`All ${OLDMADE?'of them':'months of 2026'} were made by the rules until December 2026: a share was kept down to 40th place, while it was above its 50-day average and no more than 20% below its one-year high.`),region('t-made','How each month was made')))}
    <div class="part" id="who">
      <p class="q asked">Who did the work since ${longDay(LIVE0)}?</p>
      ${WHO.length?`<h2 class="big2">${NG?`The ${NH} it holds ${did(HELDP)} ${flat(HELDP)} points. The ${NG} it has sold ${did(GONEP)} ${flat(GONEP)}.`:`The ${NH} it holds ${did(HELDP)} ${flat(HELDP)} points.`}</h2>
      ${NG&&HELDP>GONEP?one('That is built in: it keeps what rises and sells what falls.'):''}
      <p class="say wideonly">By sector, ${NAMED(SECP[0][0])} gave ${flat(SECP[0][1])} points${SECP.at(-1)[1]<0?` and ${NAMED(SECP.at(-1)[0])} took ${flat(SECP.at(-1)[1])}`:''}.</p>
      ${fig('c-who',' pic')}`:notyet('what each share brought','The price of one that has left the 750 is missing, and the others are counted beside it.')}
    </div>
    ${asks('More about the live months',
      T5?ask('few','Did a few shares make it?',`${T5O?`${OUTS} five of ${WOLD.length} made ${Math.round(T5O.part)}% of the gain; live`:'Live'}, ${T5.part==null?T5.five>0?`the best five of ${WHO.length} gained ${flat(T5.five)} points, and the others lost more`:`none of ${WHO.length} gained enough to say so`:`five of ${WHO.length} made ${T5.part>100?'more than all':Math.round(T5.part)+'%'} of it`}.`,say(`Live, the other ${WHO.length-5} together ${T5.rest<0?'lost':'gained '+flat(T5.rest)+' points'}. ${T5O?`${T5O.helped} of the ${WOLD.length} helped at all, and ${T5.helped} of the ${WHO.length}.`:`${T5.helped} of the ${WHO.length} helped at all.`}${OLD.length&&!T5O?` <b>Not here yet:</b> the same for ${OUTS}.`:''}`)+certain('Nobody knows beforehand which five.',T5O?'The two pictures are two kinds of months and are never added up.':''),fig('c-few')):'',
      HASGAP?ask('turn',`What put it behind, and ${LEAD!=null&&LEAD<0?'how much came back':'back'}?`,(()=>{const a=[...TURN].sort((x,y)=>x[1]-y[1])[0],b=[...TURN].sort((x,y)=>y[2]-x[2]).slice(0,2).filter(r=>r[2]>0);return`${cap(NAMED(a[0]))} took ${flat(a[1])} points to ${longDay(GAPD)}.${b.length?` Since then ${NAMED(b[0][0])} gave ${flat(b[0][2])}${b[1]?`, ${NAMED(b[1][0])} ${flat(b[1][2])}`:''}.`:''}`})(),slimp(`Since ${longDay(LIVE0)}, by sector, ${NAMED(SECP[0][0])} gave ${flat(SECP[0][1])} points${SECP.at(-1)[1]<0?` and ${NAMED(SECP.at(-1)[0])} took ${flat(SECP.at(-1)[1])}`:''}.`)+say(`<b>To ${longDay(GAPD)}</b> it made ${pc(F.who.gap[0])}, the market ${pc(F.who.gap[1])}.`)+(()=>{const a=LIVE.find(r=>r[0]===GAPD);return say(`<b>Since then</b> ${pc((LIVE.at(-1)[1]/a[1]-1)*100)}${liveB==null?'':` against ${pc((LIVE.at(-1)[2]/a[2]-1)*100)}`}.`)})()+certain(`${longDay(GAPD)} was chosen afterwards,`,'as the day of the widest gap.'),fig('c-turn')):'',
      ask('others','And against other indices?',(()=>{const m=F.others.find(r=>/^A mix/.test(r[0]));return m?`A mix of indices in the list’s own sizes ${m[1]<0?'lost':'made'} ${flat(m[1])}% since ${longDay(LIVE0)}; the list ${liveA<0?'lost':'made'} ${flat(liveA)}%.`:`The list ${pc(liveA)} since ${longDay(LIVE0)}, beside other indices.`})(),say((()=>{const n=F.others.find(r=>r[0]==='Nifty 50');return n&&liveB!=null&&n[1]>liveB&&liveB>0?`The Nifty Total Market’s ${pc(liveB)} was made by its largest companies: the Nifty 50 rose ${flat(n[1])}%. `:''})()+(SNOW>50?'Most of the list is in the smaller ones, so no single index is its only fair yardstick.':'No single index is its only fair yardstick.'))+certain(DONE.length<12?'A few months are too short':'Even a year is short','to call the difference skill. The mix is set again at each check, before costs.'+(F.gone_out?` <b>Not here yet:</b> the prices of ${num(F.gone_out)} ${F.gone_out>1?'shares that have':'share that has'} left the 750 since; the average is without ${F.gone_out>1?'them':'it'}.`:'')),fig('c-others')),
      ask('days','How did it do this week, this month?',(()=>{const w=PERIODS[1];return w?`In the last five trading days ${pc(w[1])}, the market ${pc(w[2])}.`:`On ${longDay(END)} ${pc(PERIODS[0][1])}.`})(),say(`It was ahead on ${F.last.ahead} of ${F.last.of} live ${F.last.of===1?'day':'days'}${F.last.rows.at(-1)[3]==null?' with a close of the index':''}${Math.abs(F.last.ahead/F.last.of-.5)<.08?': a coin’s toss':''}.${(()=>{const L=F.last.rows.at(-1),w=v=>Math.abs(v)<.05?'level':`${flat(v)} ${v>0?'ahead':'behind'}`;return L[3]==null?'':` On ${longDay(END)} it was ${Math.abs(L[3])<.05?'level with the market':`${flat(L[3])} points ${L[3]>0?'ahead':'behind'}`}${L[4]!=null?`, over five trading days ${w(L[4])}`:''}${L[5]!=null?`, over twenty ${w(L[5])}`:''}.`})()}`)+(HASGAP?certain('One day says little.',`Counted from just after the widest gap, that of ${longDay(GAPD)}, any stretch looks good.`):certain('One day says little.','Nor does one week.'))+fine('Live only. '+(SEEN.length<3?'The first three months end with December 2026, the':'The')+(END<'2027-10-01'?' first year ends at the start of October 2027.':' first year ended at the start of October 2027.')),'<div id="t-periods"></div>'+fig('c-days')),
      ask('four','And the other portfolios?',`Since ${wide(`the close of ${longDay(F.side.from)}, when all held shares`)}${slim(longDay(F.side.from))}: ${F.side.rows.map(r=>`${{total_market:'this list',nifty_1000:'Nifty 1000',smaller_companies:'smaller companies'}[r[0]]} ${pc(r[1])}`).join(', ')}, the market ${pc(F.side.market[0])}.`,say(`${DONE.length<6?'A few months only. ':''}${F.side.same==null?'':`This list and the Nifty 1000 list ${!F.side.same?'follow the same rule':F.held.length===20?`share ${F.side.same} of their 20 shares`:`have ${F.side.same===1?'one share':num(F.side.same)+' shares'} in common`}, so they are not separate trials. `}“Combined”, an older portfolio, ends with December 2026 and is left out.`)+fine(practiceLine()),'<div id="t-four"></div><div id="t-practice"></div>'))}
  </div>
</section>
<aside class="stop only-tm" aria-label="End of the first part"><div class="wrap"><p><b>That is the result.</b></p>${down('shares','What it holds')}</div></aside>`;
const PRNAME={Recommendation:'30 shares, kept to 90th place','Near-high 90%':'Near its high','Breadth + long lookback':'Cash when few shares rise','Skip 5 days':'Last five days left out','Loose exits':'Looser selling','Loose exits + skip 5 days':'Looser selling, last five days left out','Mid lookback, 25 names':'25 shares, middle look back','Long lookback, 20 names':'20 shares, long look back','Best mix':'Best mix'};
const practiceLine=()=>{const w=F.practice.waiting.map(t=>/^(.*) \(from (\w+) (\d+)\)$/.exec(t)).filter(Boolean),best=w.find(m=>m[1]==='Best mix'),n=w.length;return(F.practice.rows===null?'The practice portfolios could not be read just now.':F.practice.rows.length?'Practice portfolios, tried live beside it: each month counts from its first day. One month cannot tell a better rule from luck.':'No practice portfolio has a finished month yet.')+(n?` ${cap(many(n,'more waits','more wait'))} for ${n===1?'its':'their'} first finished month${best?`; “Best mix” counts from ${MON.find(m=>m.startsWith(best[2]))} ${best[3]}`:''}.`:'')};
/* periods, live only: [name, the list, its index, the Nifty 500 or null, Momentum 50] */
const PERIODS=(()=>{const n=LIVE.length-1,ch=(k,c)=>n>=k&&LIVE[n][c]!=null&&LIVE[n-k][c]!=null?(LIVE[n][c]/LIVE[n-k][c]-1)*100:null,R=[];R.push([longDay(END),ch(1,1),ch(1,2),ch(1,3)]);R.push(n>=5?['Five trading days',ch(5,1),ch(5,2),ch(5,3)]:null);R.push([cap(MONTH),LAST?LAST[2]:null,LAST?LAST[3]:null,LAST?LAST[7]:null]);R.push([`Since ${longDay(LIVE0)}`,liveA,liveB,GR(LIVE,3)]);return R})();
const heldHead=()=>{const n=F.held.filter(h=>h.d<=LIVE0).length;return`${F.held.length} shares. ${!n?`All were bought since it went live.`:n===1?'The one it has held longest was bought before it went live.':`The ${num(n)} it has held longest were bought before it went live.`}`};
const shares=()=>`
<section id="shares" class="zone z2 tab-b only-tm" tabindex="-1" aria-label="The shares and their sectors"><div class="wrap">
    <div class="part full" id="hold">
      <p class="q asked">What does it hold, and since when?</p>
      <h2 class="big2" id="t-hold">${heldHead()}</h2>
      ${one(`Bought between ${longDay(F.held[0].d)} and ${longDay(F.held.at(-1).d)}; ${flat(F.money.cash/(F.money.cash+F.money.shares)*100)}% is cash. <span id="t-rose">Since then ${(t=>t[0].toLowerCase()+t.slice(1))(UPDN(UPH,DNH,F.held.length))}.</span>`)}
      ${side(say(`<b>${Math.round(SNOW)}% of the money is now in small and micro companies,</b> ${Math.round(SZ[0])}% in ${MNY(ML[0])}${F.small_market!=null?`; in the market ${Math.round(F.small_market)}%`:''}.${F.small_market!=null&&SNOW-F.small_market>25?' So the market is not its only fair yardstick.':''}`))}
      ${fig('c-hold',' pic')}
      <div class="beneath pair"><div class="both">${certain('A share’s rise is not what the list earned with it.',wide('To November each share was set back to 5% every month, so the list earned less with the shares that rose most.'))}</div><p class="say" id="t-rule"><b>New rules for selling, from January 2027,</b> ${HELDNEW?'made this list':'have no live record yet'}: from the check of 30 December ${END<'2026-12-30'?'':'2026 '}a share leaves if it is ${RULE()}.${MADE?` The check of ${NIGHTOF(END)?'today':onDay(END)} is made; the next one is at the close of ${onDay(F.next)}.`:` Next check: the close of ${onDay(F.check[0])}.`}</p><p class="say"><span id="t-near">${nearLine()}</span> <a class="inl" href="actions#tonight">What the rule would change: Actions</a></p></div>
    </div>
    ${asks('More about the shares',
      ask('all','All columns',`Value, distance to the selling lines and place now first. ${phone.matches?'Swipe for 19 columns, tap':'Click a heading'} to sort.`,fine(`The shares and rupees are those of the paper list. Its size has grown through worked-out months; the gain in rupees counts from ${longDay(F.fill)}, or from the purchase if later: live only.`)+fine(`Place: among the shares that pass the rule’s filters that day, as on the Dashboard. A share it holds keeps its place while above its 200-day average.`),region('t-all','All columns of the shares held'),'full'),
      ask('trades','What did it buy and sell?',tradesLine(),(TO.length?say(`Of ${TO.length} shares bought and sold ${OUTS}, worked out, ${upOf(TO)||'none'} rose. ${TL.length?`Of the ${TL.length} bought and sold live, ${upOf(TL)||'none'} did.`:''}`):'')+say(`The rule sells what falls and keeps what rises: of the ${F.held.length} it holds, ${UPH||'none'} ${UPH===1?'is':'are'} up. So the count says nothing about picking.`)+(TB.length?say(`${TB.length} more were bought in worked-out months and sold live: ${upOf(TB)||'none'} of them rose.`):'')+fine(rulesLine()),'<div id="t-rules"></div>'+region('t-lists','Bought, sold and kept at each check')+region('t-trades','Every trade',' tall')+fine('Prices restated for later splits and bonuses; changes before costs.'),'full'))}
    ${asks('More about its make-up',
      ask('sectors','Has each holding’s sector gained or lost?',sectorsLine(),HAVE.length?say(`Over six months the middle company of ${NAMED(HAVE[0][0])} did ${beat(HAVE[0][2])?beat(HAVE[0][2])+' than':'as well as'} the middle one of all 750, over the last month ${beat(HAVE[0][3])||'as well as it'}.`)+certain('No guide to next month.','Not used by the rule.'):say('Not enough prices to say.'),`<div class="pic"><div class="str num" role="table" aria-label="The list’s sectors: weight, strength over six months and one month">
        <div class="sr hd" role="row"><div class="wide" role="columnheader">Sector, and the shares it holds there</div><div class="sw1" role="columnheader">${wide('In the list')}${slim('List / market')}</div><div class="sw2" role="columnheader">In the market</div><div role="columnheader">Six months${wide(', points')}</div><div role="columnheader">Last month</div><div class="wide" role="columnheader">In a word</div></div>
        <div id="t-str" role="rowgroup"></div></div></div>
      <p class="say wideonly" id="t-not">${NOTHELD?'<b>Large sectors it does not hold:</b> '+NOTHELD+'.':'It holds a share in every large sector.'}</p>
      <p class="read"><b>How to read it:</b> points between the sector’s middle company and the middle one of all 750. First word: six months; second: the last. Market: ${F.sectors.outside?'by the part of its companies that their main owners do not hold':'by the whole value of its companies, what main owners hold included'}.</p>`,'full'),
      ask('notheld','And the sectors it does not hold?',NONE9.length>1?`${cap(NAMED(NONE9[0][0]))} is ${NONE9[0][2]>=0?'the furthest ahead':'the least far behind'} over six months, ${NAMED(NONE9.at(-1)[0])} ${NONE9.at(-1)[2]<0?'the furthest behind':'the least far ahead'}.`:SW9.length?'It holds a share in nearly every sector.':'No sector can be counted now.',slimp(NOTHELD?'Large ones among them: '+NOTHELD+'.':'No large one is among them.')+say('Sectors with eight companies or more, by today’s labels. Counted are the companies that were among the 750 six months ago, so the numbers are not those of today.'),'<div class="str num" id="t-str2"></div>','full'),
      ask('mix','Was it always these sectors, and this size?',swing.length?`No. ${swing[0][0]} was ${share(swing[0][1])} of it in ${MNY(swing[0][2])} and ${share(swing[0][3])} in ${MNY(swing[0][4])}.`:'',say(`Small and micro companies were ${Math.round(SZ[0])}% in ${MNY(ML[0])} and at most ${Math.round(SMX)}%, ${atTop(ML,SZ.slice(0,-1))}.`)+say(swing.slice(1,3).map((r,i)=>`${i?NAMED(r[0]):r[0]} ${i?'':'was at most '}${share(r[1])}${i?' at most, ':', '}${atTop(ML,MO.sectors.find(q=>q[0]===r[0]).slice(1,-1))}, and ${share(r[6])} now`).join('; ')+'.')+fine('At the check no sector may pass 40%. Small and micro: NSE’s 250 small and 250 micro companies, by the lists of each date.'),fig('c-size')+fig('c-char')),
      ask('together','Do its shares fall together?',(()=>{const t=F.together,d=t.mean!=null&&t.all!=null?t.mean-t.all:null;return(d==null?'':`On an ordinary day ${Math.abs(d)<=.05?'about as much as':d>0?'more than':'less than'} 20 shares picked at random. `)+(t.fall?wide(fellOf()+' together.'):'')})(),(F.together.fall?slimp(fellOf()+' together.'):'')+say(`0 means no link, 1 that two shares always move together. Its shares: ${F.together.mean?.toFixed(2)??NA} on average over 90 days; all shares of the 750: ${F.together.all?.toFixed(2)??NA}.${F.together.fall&&F.together.fall.link!=null&&F.together.mean!=null&&F.together.fall.link>F.together.mean+.05?` In that fall it rose, for the list held then: too few days to say by how much.`:''}`)+certain('A calm average is no shelter:','the link rises just when most shares fall.'),'<div id="t-pairs"></div>'))}
</div></section>`;
/* shares past the same line: the line is named once */
const together=L=>{const c=L.map(crossed),t=c.map(x=>x.replace(/^[\d.]+%/,''));return L.length>1&&t.every((x,i)=>x===t[0]&&x!==c[i])?`${brief(L[0].s)} is ${c[0]}, ${list3(L.slice(1).map((h,i)=>`${brief(h.s)} ${c[i+1].slice(0,-t[0].length)}`))}`:L.map((h,i)=>`${brief(h.s)} is ${c[i]}`).join('; ')};
const nearLine=()=>{const old=NOPRICE.length?`No price of ${longDay(END)} has come for ${list3(NOPRICE.map(h=>brief(h.s)))}: ${NOPRICE.length===1?`its last one, of ${longDay(NOPRICE[0].last)}, counts`:'their last ones count'} until it comes. `:'';if(PAST.length){/* a share without today’s close is named once, above; at a check it is among those that leave */const all=MADE?PAST:PAST.filter(h=>h.rule!=='close'),L=all.slice(0,3),mute=all.length<PAST.length?'A share without a close on the day of the check is sold. ':'';if(!L.length)return old+mute+`The next check is at the close of ${onDay(F.check[0])}.`;return old+mute+`<b>${together(L)}${all.length>3?`; ${num(all.length-3)} more ${all.length===4?'is':'are'} past a line too`:''}.</b>${MADE?` ${PAST.length===1?'It leaves':'They leave'} at the close of ${onDay(F.check[1])}.`:OVER&&isPast(F.check[0])?` The close of ${onDay(F.check[0])} decided; it is not here yet.`:` Only the close of ${onDay(F.check[0])} decides: a share that is back by then stays.`}`}
  return old+`No share is past a line.${NEAR?` ${brief(NEAR[0].s)} is nearest: a fall of ${NEAR[1]<.05?'less than 0.1':flat(NEAR[1])}% would take it ${NEAR[2]}${LIMIT(NEAR[0].s)?'; '+LIMIT(NEAR[0].s):''}.`:''}`};
const tradesLine=()=>[TO.length?`Worked out, ${upOf(TO)||'none'} of ${TO.length} sold shares rose`:'',TL.length?`bought and sold live, ${upOf(TL)||'none'} of ${TL.length}`:'',TB.length?`${upOf(TB)||'none'} of the ${TB.length} others sold live rose`:''].filter(Boolean).join('; ')+'.';
const rulesLine=()=>{const c=L=>by(L,why,()=>1).map(([k,n])=>`${n} ${n>1?k.replace(' its ',' their '):k}`).join(', ');return(OLDS.length?`${NEWS.length?OLDS.length:`All ${OLDS.length}`} were sold by the rules until December 2026, last used on ${longDay(OLDS.at(-1)[2])}: ${c(OLDS)}.`:'')+(NEWS.length?` ${NEWS.length} by the rules from January 2027: ${c(NEWS)}.`:'')};
const recordPart=()=>`
<section id="record" class="zone z3 tab-c only-tm" tabindex="-1" aria-label="The months of 2026: worked out, then live"><div class="wrap">
    <div class="part full" id="lines">
      <p class="q asked">What has it made since ${FIRST}?</p>
      <h2 class="big">${STRETCH&&STRETCH.n?`${STRETCH.rest<=0?'All':'Most'} of the <span class="nb">worked-out</span> gain came from ${STRETCH.from} to ${STRETCH.to}.`:`Live, ${pc(liveA)}.`}</h2>
      ${STRETCH&&STRETCH.n?one(`The other ${num(STRETCH.n)} months together ${STRETCH.rest<0?'lost':'made'} ${flat(STRETCH.rest,0)}%. Live, it starts again at zero.`):''}
      ${OUT.length?side(certain('Nobody could have followed it',`in the first ${num(OUT.length)} months: they were worked out on ${longDay(F.made[0][3])}, from the prices of the time.`)):''}
      ${fig('c-year',' pic')}
    </div>
    <div class="part" id="falls">
      <p class="q asked">When it fell, was it the market or the list?</p>
      <h2 class="big2">${fallsHead()}</h2>
      ${FL&&F.fall?one(`${fellOf()}.${FL.b!=null&&F.fall.all<FL.b-2?` The index was held up by its largest companies; the average of the 750 shares lost ${flat(F.fall.all)}%.`:` The average of the 750 shares ${F.fall.all<0?'lost':'gained'} ${flat(F.fall.all)}%.`}`):''}
      <p class="fine wideonly">${B?`By the rules until December 2026 the list fell ${flat(B.fall.a)}% from ${YR4(B.fall.from)} to ${YR4(B.fall.low)}, worked out. `:''}${NEWFALL}</p>
      ${fig('c-falls',' pic')}
      ${B?'':notyet('the deepest fall of the years before by the rules until December 2026','The site’s server does not hold that count.')}
    </div>
    ${asks('More about the falls',
      FL&&F.fall?ask('october',`Who fell how far from ${longDay(FL.from)}?`,`The list ${flat(FL.a)}%, ${F.fall.strong!=null?wide(`the 50 strongest shares ${flat(F.fall.strong)}%, `):''}the average share ${flat(F.fall.all)}%${FL.b==null?'':`, the market ${flat(FL.b)}%`}.`,say(`From ${longDay(FL.from)} to ${longDay(FL.low)}. ${FL.back?`It was back at its old high on ${longDay(FL.back)}, ${FL.days} trading days after that high.`:'It is not back at its old high yet.'}`)+fine(F.fall.fell_pct>99?'Nearly every one of the 750 shares fell.':`Of all 750 shares ${F.fall.fell_pct} in 100 fell.`),fig('c-oct')):'',
      ask('below','How far below its high, day by day?',(()=>{const V=F.below.live,n=V.at(-1)[1];return`Now ${n>-.05?'at its high':flat(n)+'%'}. Live it was at most ${flat(Math.min(...V.map(r=>r[1])))}%${F.below.old.length?`, from ${OUTS} ${flat(Math.min(...F.below.old.map(r=>r[1])))}%`:''}.`})(),slimp(NEWFALL)+say(F.below.old.length?'Each of the two pieces counts from its own first day.':'It counts from the first live day.')+fine('Nifty 500 Momentum 50 is NSE’s own list of 50 strong shares; touch the picture.'),fig('c-below')),
      F.worst.live.swing?ask('bumpy','How bumpy is it?',(()=>{const s=F.worst.live.swing;return`Its days swing ${s<1.15?'about as much as':s<1.35?'about a quarter more than':s<1.65?'about one and a half times as much as':`${s.toFixed(1)} times as much as`} the market’s.`})(),say(`${F.worst.live.swing.toFixed(1)} times live${F.worst.old&&F.worst.old.swing?`, ${F.worst.old.swing.toFixed(1)} times from ${OUTS}`:''}${B&&B.swing?`, ${B.swing.toFixed(1)} times in the years before`:''}.`)+fine('How much it moves with the index, and how it shares good and bad days: when the live record is a year old, at the start of October 2027.'),table(['','Live',...(F.worst.old?[`${OUTS}, worked out`]:[])],[['Worst day',...[F.worst.live,F.worst.old].filter(Boolean).map(w=>w.day?`${pc(w.day[0])}<small>${longDay(w.day[2])}; market ${pc(w.day[1])}</small>`:NA)],['Worst month',...[DONE,OUT].filter(L=>L.length).map(L=>{const r=[...L].sort((a,b)=>a[2]-b[2])[0];return`${pc(r[2])}<small>${MN(r[0])}; market ${pc(r[3])}</small>`})]])):'',
      F.starts.length>1?ask('later','What if I had started a month later?',F.starts.slice(1,3).map((r,i)=>`${i?'from':'From'} ${longDay(r[0])} ${pc(r[1])} (${i?'':'market '}${pc(r[2])})`).join(', ')+'.',say(`${cap(num(F.starts.length))} starts so close together: no pattern.`)+fine('Earlier starts reach into the worked-out months and are not printed beside these.'),'<div id="t-later"></div>'):'')}
</div></section>`;
const doubts=()=>`
<section id="doubts" class="zone deep tab-d only-tm" tabindex="-1" aria-label="Reasons to doubt"><div class="wrap">
    <div class="part full" id="years" style="margin-block-start:var(--s7)">
      <p class="q asked">What happened in the years before?</p>
      ${B?`<h2 class="big">${(()=>{const r=B.years.at(-1);return`In ${r[0]} the same rule ${r[1]<0?'lost':'made'} ${flat(r[1])}%. The index ${r[2]<0?'lost':'gained'} ${flat(r[2])}%.`})()}</h2>
      ${one(`From ${B.years[0][0]} to ${B.years.at(-1)[0]} together it made ${Math.round(B.four_years[0])}%, the Nifty Total Market ${Math.round(B.four_years[1])}%.`)}
      ${side(certain('Worked out, not recorded.','The rules were chosen by people who had seen part of these years.'),`<p class="fine wideonly"><b>Why this index?</b> The Nifty Total Market is the 750 the list chooses from. The record was kept against the Nifty 500: that stands in the table of months.${B.four_years[2]!=null?` Over these years the two differ little: ${pc(B.four_years[1],0)} and ${pc(B.four_years[2],0)}.`:''}</p>`)}
      ${fig('c-years',' pic')}`:`<h2 class="big">${F.rule.fell_pct?`The rules it follows from January 2027 were once ${flat(F.rule.fell_pct)}% below their high.`:'Not here yet.'}</h2>
      ${F.rule.fell_pct?one(`Tried on the prices from ${MN(F.rule.since)} ${YR4(F.rule.since)} to ${MN(F.rule.to)} ${YR4(F.rule.to)}; the Nifty Total Market was at most ${flat(F.rule.index_fell_pct)}% below.`):''}
      ${side(certain('Worked out, not recorded.','The rules were chosen by people who had seen part of these years.'))}
      ${notyet('what the rules of this record would have made in each year before 2026','The count exists; the site’s server does not hold it yet. How the rules from January 2027 did year by year stands on <a class="inl" href="backtest#expect">Backtest</a>.')}`}
    </div>
    <div class="part" id="luck">
      <p class="q asked">Skill or luck?</p>
      ${B?`<h2 class="big2">Too early to say. Live${B.live_to===END?'':`, to ${longDay(B.live_to)},`} it beat ${(v=>v<5?'almost no random list':v>95?'almost every random list':`about ${Math.round(v/10)||1} in 10 random lists`)(B.strips.at(-1)[8])}, in 2025 almost none.</h2>
      ${one(`Over all the worked-out months since ${MN(B.months[0][0])} ${YR4(B.months[0][0])} it did better than ${Math.round(B.all_months)} of every 100 random lists, which chance alone can do. Both by the rules until December 2026.`)}`:`<h2 class="big2">Too early to say.</h2>${one(`${cap(many(SEEN.length,'finished live month'))}: ahead in ${AHEAD?num(AHEAD):'none'}. Chance alone does that often.`)}`}
      ${AL.length?say(`<b>${MNY(ML[0])}’s list left alone</b> did ${AL.map(r=>`${r[1]>r[2]?'better':'worse'} ${r[0]==='old'?`from ${OUTS} (${pc(r[1])} against ${pc(r[2])})`:`live (${pc(r[1])} against ${pc(r[2])})`}`).join(', ')}. It pays no costs in this count.`):''}
      ${WAITS?certain(WAITS,wide('The random lists come from the shares that passed the same filters, change as many shares and pay the same cost.')):''}
      ${B?fig('c-luck',' pic'):notyet('how many of 2,000 random lists it beat','They are drawn from the shares that passed the same filters; the site’s server does not hold them yet.')}
    </div>
    <div class="part" id="sell">
      <p class="q asked">How much money could the list carry?</p>
      <h2 class="big2">${HEAD(CRW?`About ₹${CRW} Cr could be sold in one day.${THIN&&CR[0]*2<mid(CL.map(r=>r[1])||[0])||THIN?' One thin share decides.':''}`:'What is traded in its shares could not be read just now.')}</h2>
      ${CRW?one(`That is with no more than a tenth of a usual day’s trading. ₹100 Cr would take ${D100} days.`):''}
      ${THIN?say(`The thin one is ${brief(THIN[0])}: ${(()=>{const v=[THIN[1],THIN[2]].filter(x=>x!=null).map(x=>x<10?x.toFixed(1).replace(/\.0$/,''):String(Math.round(x))),u=[...new Set(v)];return`about ₹${u.sort((a,b)=>a-b).join(' to ')} Cr a day`})()}.`):''}
      ${CL.length?certain('How sure?',wide('The tenth is a rule of thumb, and trading dries up in a bad week. ')+`At the ${num(CL.length)} lists since ${MN(CL[0][0])} ${YR4(CL[0][0])} the same sum gave between ₹${Math.min(...CL.map(r=>r[1]))} and ${Math.max(...CL.map(r=>r[1]))} Cr.`):''}
      ${F.whole?say('<b>And the smallest sum?</b> '+wholeLine(F.whole)):''}
      ${CRW?fig('c-sell',' pic'):''}
    </div>
    <div class="asks" role="group" aria-label="More reasons to doubt">
      <div class="withlink">${ask('check','Can I check this?','Every price at which it bought or sold is the exchange’s close.',say(rebuiltLine())+(F.versions?say(`${MN(F.versions.from)} to ${MN(F.versions.to)} was worked out ${num(F.versions.all.length)} times on the way: between ${pc(Math.min(...F.versions.all))} and ${pc(Math.max(...F.versions.all))}, now ${pc(F.versions.all.at(-1))}.`):'')+(ATL?say(ATL.at.length?`At ${num(ATL.at.length)} of ${ATL.trades} live trades the share ${ALD===ATL.at.length?'stood at its limit all day':'closed at its limit'+(ALD?`, at ${num(ALD)} of them it stood there all day`:'')}, so nobody could be sure to deal.`:`At none of ${ATL.trades} live trades did the share close at its limit against the trade.`)+(ATL.at.length&&Math.abs(ATL.later)>=.05?say(`Done one session later, ${ATL.at.length===1?'that trade':`those ${num(ATL.at.length)} trades`} would have ${ATL.later<0?'cost':'brought'} about ${Math.abs(ATL.later).toFixed(1)} points.`):''):notyet('at how many trades the share stood at its price limit that day, so that nobody could be sure to deal','That needs the limits of each day.')),F.versions?fig('c-exact'):'')}<p class="out csv"><span>CSV files</span><a id="get-months" href="#check" download aria-label="Months, a CSV file">Months ${ico2('file')}</a><a id="get-trades" href="#check" download aria-label="Trades, a CSV file">Trades ${ico2('file')}</a><a id="get-lists" href="#check" download aria-label="Lists, a CSV file">Lists ${ico2('file')}</a></p></div>
      ${B?mostAsk():''}
      ${AL.length?ask('alone',`What if the list of ${MNY(ML[0])} had been left alone?`,B&&B.stretches?`Of ${B.stretches[1]} one-year stretches the rules were ahead in ${B.stretches[0]}.`:cap(ALW.join('; '))+'.',(B&&B.stretches?say(cap(ALW.join('; '))+'.'):'')+fine('The list left alone pays no cost and no yearly tax.'+(B?' Each year runs over a year from the first trading day, so its figures lie a little off the calendar years above.':'')),fig('c-alone')):''}
      ${ask('tax','What does tax take?',`₹${F.tax.toFixed(2)} of every ₹100 gained, not taken off here.`,say(longestSold()>365?'Shares sold within a year are taxed at 20%, with cess 20.8%, after losses are set off; those held longer at a lower rate.':'Every share it sold was sold within a year. Gains taken that soon are taxed at 20%, with cess 20.8%, after losses are set off.'),fine('Section 196, Income-tax Act, 2025; 4% cess: Finance Act, 2026. Without surcharge. Not advice.'))}
    </div>
    <p class="out end"><a href="backtest#expect">How the rule did in other years, and what to expect: Backtest ${ico2('right')}</a></p>
</div></section>`;
const longestSold=()=>Math.max(0,...SOLD.map(r=>(dt(r[2])-dt(r[1]))/864e5));
const rebuiltLine=()=>{const R=F.rebuilt,off=R.filter(r=>Math.abs(r[1])>=.05),n=R.length-off.length,R2=F.restated;return`${off.length?`${cap(num(n))} of the ${num(R.length)} months`:`All ${num(R.length)} months`} come out the same when they are counted again today.${off.map(r=>` ${MN(r[0])} is ${flat(r[1])} points off: a later check of its prices gives that much ${r[1]>0?'more':'less'}, and a recorded month is not changed.`).join('')}${R2.restated!=null?` Of the ${R2.prices} prices in its lists ${R2.restated} are restated for a later split, bonus or demerger.`:''}`};
const mostAsk=()=>{const L=B.months,h=L.length/2|0,a=L.slice(0,h).filter(r=>r[3]>0).length,b=L.slice(h).filter(r=>r[3]>0).length;return ask('most','Is it ahead in most months?',`From ${MN(L[0][0])} ${YR4(L[0][0])} to ${MN(L.at(-1)[0])} ${YR4(L.at(-1)[0])} it was ahead in ${a} of the first ${h} months, then in ${b} of the next ${L.length-h}.`,say(`Of these ${L.length} months it was ahead in ${a+b}.`),say('Months ahead come in runs: a good or a bad year says little about the next.'))};
/* how old, and how drawn: each list by its own days, its own index and its own months */
const REC=k=>k==='tm'?LV.filter(r=>r[1]==='live').map(r=>[r[0],F.made.find(q=>q[0]===r[0])[3]]):Y(k)?Y(k).recorded:[];
const agesOf=k=>[['Prices, holdings, live result',`Close of ${onDay(END)} ${YR4(END)}`],...(REC(k).length?[[list3(REC(k).map(r=>MN(r[0]))),'Recorded on '+list3(REC(k).map(r=>longDay(r[1])))+' '+YR4(REC(k).at(-1)[1])]]:[]),...(k==='tm'?[...(OUT.length?[[OUTW,`Worked out on ${longDay(F.made[0][3])} ${YR4(F.made[0][3])}`]]:[]),['The years before, random lists',B?'Worked out in December 2026':'Not here yet']]:[['Before that','No figures of this list']])];
const kindsOf=k=>`
    <li>${SW('live')}<span><b>Full or solid:</b> live, since ${longDay(k==='tm'?LIVE0:Y(k)?Y(k).start:LIVE0)} 2026</span></li>${k==='tm'?`
    <li>${SW('after')}<span><b>Hatched or dashed:</b> ${OUTW}, worked out afterwards. The index is the exchange’s own figure and always full</span></li>${B?`
    <li>${SW('before')}<span><b>Open, with a broken rim:</b> the years before, worked out too</span></li>`:''}`:''}
    <li class="hue">${LI}<span><b>Orange:</b> the list</span>${MKI}<span><b>Blue:</b> ${k==='small'?'its index, the Nifty Microcap 250':k==='n1000'&&Y(k)?.joined?'its index. '+Y(k).joined[2]:'the market, the Nifty Total Market'}</span></li>${k==='tm'?`
    <li class="hue"><i class="key avg"></i><span><b>Grey:</b> the average share, or what else one compares with</span></li>`:''}`;
const KS=['tm','small','n1000'],only=(k,t,e='span')=>`<${e} class="only-${k}">${t}</${e}>`;
$('#ages summary span').innerHTML=KS.map(k=>only(k,`One date for the whole page: ${longDay(END)}.`)).join('');$('#ages .more').innerHTML='<h2 class="h3 deskhead">How old each figure is</h2>'+KS.map(k=>only(k,`<table class="ages"><tbody>${agesOf(k).map(r=>`<tr><th scope="row">${r[0]}</th><td>${r[1]}</td></tr>`).join('')}</tbody></table>`,'div')).join('');
$('#kinds summary span').innerHTML=only('tm','Full: live. Hatched or dashed: worked out.')+only('small','Full: live. This list has nothing worked out.')+only('n1000','Full: live. This list has nothing worked out.');$('#kinds .more').innerHTML='<h2 class="h3 deskhead">What the marks mean</h2>'+KS.map(k=>only(k,`<ul class="kinds">${kindsOf(k)}</ul>`,'div')).join('');
$('#asof b').innerHTML=`${day(END,{wd:1})}${wide(' '+YR4(END))}`;
$('main').innerHTML=result()+shares()+recordPart()+doubts();
/* ================= the pictures ================= */

/* ================= the strip: every month since November 2021, points ahead of or behind the Nifty Total Market ================= */
const MB=(B?B.months:[]).map(r=>({m:r[0],a:r[1],b:r[2],x:r[3],k:'B'})),MY=M0.map(r=>({m:r[0],a:r[2],b:r[3],x:r[4],k:r[1]===OUTK?'A':'L',run:r[1]==='running'})).filter(r=>r.x!=null);
const YR=B?B.years:[];
function strip(id,D,label){const few=false;
  const n=D.length,first=B?0:50;/* fifty months before 2026 have their place, whether the site holds them or not */
  fr(id,{n,near:true,read:'Read the strip month by month',label,
    tip:i=>{const o=D[i];return{h:M3(+o.m.slice(5)-1)+' '+o.m.slice(0,4)+(o.run?', '+(o.to||'to the '+ord(dt(END).getUTCDate())):'')+', '+KIND[o.k]+': '+(+pt(o.x)===0?'level':(few?'':pt(o.x)+' points ')+(o.x>0?'ahead':'behind')),r:[[YO,sg(o.a),o.k==='B'?'the rule':'the list',KEY[o.k]],[MK,sg(o.b),IX,'ful']]}},
    how:few?'one column is one month: orange, the list was ahead of its index; blue, behind.':'one column is one month: orange, the list was ahead of the Nifty Total Market by so many points; blue, behind.'+(B?' Under each year: the rule, then the index.':''),
    table:{head:['Month','The list'+(few?'':' or rule'),IX,...(few?[]:['Points ahead']),'Kind'],rows:D.map(o=>[mon(o.m,1),sg(o.a),sg(o.b),...(few?[]:[sp(o.x)]),KIND[o.k]]).reverse()},
    draw(w,g){const q=inks(),sm=w<760,L=sm?8:0,pad=sm?4:12,G=sm?6:14,nl=Math.max(3,few?n:D.filter(o=>o.k==='L').length),pl=sm?9:pad,N0=B?50:sm?5:9,/* not held: a small box in its place, the room goes to the months the site has */P=(w-2*L-4*pad-2*pl-2*G)/(N0+9+nl),a0=L,b0=a0+2*pad+N0*P,c0=b0+G,d0=c0+2*pad+9*P,e0=d0+G,f0=w-L,pn=[[a0,b0],[c0,d0],[e0,f0]],bw=Math.min(P*.76,28),X=i=>i<50?a0+pad+(i+.5)*P:i<59?c0+pad+(i-49.5)*P:e0+pl+(i-58.5)*P;
      const fun=w>=880?24:0,h0=sm?20:20,ph=sm?142:140,yr=few?(sm?22:28):(sm?58:28),top=fun,bot=top+h0+ph+yr,up=hi_(15.5,D.map(o=>o.x+.3)),y=v=>top+h0+ph*(up-v)/(up+hi_(14.5,D.map(o=>.3-o.x)));let s=q.defs;
      const wear=(k,t)=>k===0&&B?`<g class="night">${t}</g>`:`<g>${t}</g>`;
      /* from each card its frame runs down to its own stretch of the strip */
      if(fun){const box=$('#'+id).getBoundingClientRect(),cs=['before','work','live'].map(c=>$('.card.'+c,$('#'+id).closest('.wrap')).getBoundingClientRect());
        cs.forEach((r,k)=>{const e=1,f=w/box.width,a=(r.left-box.left)*f,b=(r.right-box.left)*f,[c,d]=pn[k],A=`M${a+e} -1C${a+e} ${fun*.6} ${c+e} ${fun*.4} ${c+e} ${top+1}`,Z=`${d-e} ${top+1}C${d-e} ${fun*.4} ${b-e} ${fun*.6} ${b-e} -1`;
          s+=k===0&&B?wear(0,`<path class="panel" d="M${a} -1C${a} ${fun*.6} ${c} ${fun*.4} ${c} ${top+1}L${d} ${top+1}C${d} ${fun*.4} ${b} ${fun*.6} ${b} -1Z"/>`):`<path class="rimline${k===2?'':' d'}" d="${A}M${Z}"/>`})}
      pn.forEach(([a,b],k)=>{const i0=[0,50,59][k],i1=[50,59,59+nl][k],W=b-a;let t='';
        if(k===0&&B)t+=`<rect class="panel" x="${a.toFixed(1)}" y="${top}" width="${W.toFixed(1)}" height="${bot-top}"${fun?'':' rx="3"'}/>`;
        else t+=`<path class="rimline${k===2?'':' d'}" d="${fun?`M${a+1} ${top}V${bot-1}H${b-1}V${top}`:`M${a+1} ${top+1}V${bot-1}H${b-1}V${top+1}Z`}"/>`;
        if(!B&&k===0){t+=sm?T(a+6,top+h0+ph/2-20,'Nov 2021 to')+T(a+6,top+h0+ph/2-3,'Dec 2025:')+T(a+6,top+h0+ph/2+14,'not here')+T(a+6,top+h0+ph/2+31,'yet'):T(a+14,top+h0+ph/2-8,'November 2021 to December 2025:','n')+T(a+14,top+h0+ph/2+12,'not here yet');s+=wear(k,t);return}
        if(k===0){const c=X(38)-P/2;t+=`<rect class="softbox" x="${c.toFixed(1)}" y="${top+(sm?22:h0-4)}" width="${(12*P).toFixed(1)}" height="${bot-top-(sm?24:h0-2)}"/>`}
        t+=H(a+(k?2:0),b-(k?2:0),y(0),'base');if(k===0)[10,-10].forEach(v=>t+=H(a,b,y(v)));
        for(let i=Math.max(i0,first);i<i1;i++){const o=D[i-first];if(o)t+=q.b(X(i)-bw/2,Math.min(y(0),y(o.x)),bw,Math.max(1.5,Math.abs(y(o.x)-y(0))),o.x>=0?'y':'m',o.k)+(P>33?T(X(i),o.x>=0?y(o.x)-5:y(o.x)+14,sp(o.x),'num n','middle'):'')}
        if(k===0){YR.forEach((r,j)=>{const x0=X(2+12*j)-P/2,c=x0+6*P,yy=top+h0+ph,bad=r[0]==='2025';if(j)t+=VL(x0,yy+2,bot-4,'stroke:var(--hair);stroke-width:1');
            t+=sm?T(c,yy+14,r[0],bad?'v':'n','middle','style="font-size:var(--pic-name)"')+T(c,yy+31,sg(r[1]),'y','middle')+T(c,yy+48,sg(r[2]),'b','middle'):T(x0+8,yy+19,r[0],bad?'v':'n')+T(x0+(bad?52:50),yy+19,sg(r[1]),'y')+T(x0+(bad?112:106),yy+19,sg(r[2]),'b')});
          t+=sm?VL(X(.5),y(-1),y(-11.4),'stroke:var(--ink2);stroke-width:1')+T(a+4,y(-14.4),'Nov, Dec 2021','n'):VL(X(2)-P/2,top+h0+ph+7,bot-4,'stroke:var(--hair);stroke-width:1')+T(a+8,top+h0+ph+3,'Nov, Dec')+T(a+8,top+h0+ph+19,'2021');
          t+=T(X(37.4),y(12.4),sm?w<350?'ahead of it':'ahead of the market':'above the line: ahead of the market','n','end')+T(X(sm?27:9),y(-12.8),sm?'behind it':'below the line: behind it','n')+(sm?T(a+6,top+15,'The years before, worked out','n'):'')+T(X(2)+2,y(10)-4,'+10','num')+T(X(sm?20:17),y(-10)-4,'\u221210','num')}
        if(k===1)t+=(sm?T((a+b)/2,top+15,'Jan\u2013Sep','n','middle',w<350?NARROW:''):'')+(sm?T((a+b)/2,top+h0+ph+18,'worked','','middle',w<350?NARROW:'')+T((a+b)/2,top+h0+ph+35,'out','','middle'):T((a+b)/2,top+h0+ph+19,'January to September','n','middle'));
        if(k===2)t+=sm?T((a+b)/2,top+15,'Live','v','middle',`style="font-size:var(--pic-word)"`):T((a+b)/2,top+h0+ph+19,'Oct\u2013'+M3(+D[n-1].m.slice(5)-1),'n','middle');
        s+=wear(k,t)});
      return{h:bot+2,svg:s+CUR,pts:D.map((o,i)=>[X(i+first),y(0)]),top,bot,cur:i=>wear(D[i].k==='B'?0:2,rim(X(i+first)-P/2-1,top+h0-4,P+2,ph+6))}}});
}

/* ================= 1. the 39 shares since 30 September, by name ================= */
function who(){
  const A=WHO,G=[A.filter(r=>r[3]),A.filter(r=>!r[3])],TOT=G.map(L=>sum(L,r=>r[2])),nh=G[0].length,twice=new Set(TR.filter(r=>r[2]&&r[2]>LIVE0).map(r=>r[0])),R=[...G[0],...G[1]],on=Object.fromEntries(F.held.map(h=>[h.s,h.d]));
  fr('c-who',{n:R.length,near:true,read:`Read the ${R.length} shares one by one`,rest:{h:`All ${R.length} together`,r:[[YO,sp(sum(R,r=>r[2])),'before costs','ful'],[null,sp(F.who.costs),'costs'],...(Math.abs(F.who.rest)>=.05?[[null,sp(F.who.rest),'as recorded']]:[]),[null,sp(liveA),'(rounded)']]},
    label:'Points each share added to the list since '+longDay(LIVE0)+'. '+R.map(r=>`${nm(r[0])} ${sp(r[2],2)}`).join('; ')+'.',
    tip:i=>({h:nm(R[i][0])+(i<nh?(twice.has(R[i][0])?', bought again ':', bought ')+day(on[R[i][0]]):', sold since'),r:[[YO,sp(R[i][2],2),'points','ful'],[null,'',R[i][1]]]}),
    how:'one bar is one share: points of the value on '+longDay(LIVE0)+' it added, or took. All live, before costs.',
    table:{head:['Share','Points','Sector','Now'],rows:R.map(r=>[nm(r[0]),sp(r[2],2),r[1],r[3]?'held':'sold'])},
    draw(w,g){const q=inks(),sm=w<560,rh=sm?18:20,head=34,pts=[];let s=q.defs;
      const col=(L,x0,W,y0,title,big)=>{const nw=sm?146:142,lab=38,lo=lo_(-1.25,R.map(r=>r[2])),hi=hi_(2.25,R.map(r=>r[2])),x=v=>x0+nw+lab*.72+(v-lo)/(hi-lo)*(W-nw-lab*1.62);
        s+=T(x0,y0+20,big,'v xl')+T(x0+big.length*12.6,y0+20,title,'n fig','start','style="font-size:var(--pic-name)"')+H(x0,x0+W,y0+head-5);
        L.forEach((r,i)=>{const y=y0+head+i*rh,v=r[2],z=Math.abs(v)<.005;s+=T(x0,y+rh*.72,v<0&&!z&&x(v)-46-x0<7.9*(nm(r[0]).length-.45*(nm(r[0]).match(/[ijlrtf]/g)||[]).length)/* its width, near enough: narrow letters count half */?brief(r[0]):nm(r[0]),'nm')+(z?'':q.b(Math.min(x(0),x(v)),y+3,Math.abs(x(v)-x(0)),rh-6.5,'y','L'))+T(v<0&&!z?x(v)-5:x(v)+5,y+rh*.72,z?'0':sp(v,2),'num n',v<0&&!z?'end':'start');pts.push([x0+W/2,y+rh/2,x0,W])});
        s+=VL(x(0),y0+head-2,y0+head+L.length*rh,'stroke:var(--ink);stroke-width:1.25');return y0+head+L.length*rh};
      const HT=`points from the ${nh} it holds`,GT=`points from the ${R.length-nh} it has sold`;let h;if(sm){const y1=col(G[0],g,w-2*g,0,HT,sp(TOT[0]));h=col(G[1],g,w-2*g,y1+20,GT,sp(TOT[1]))}
      else{const c=(w-44)/2;h=Math.max(col(G[0],0,c,0,HT,sp(TOT[0])),col(G[1],c+44,c,0,GT,sp(TOT[1])))}
      return{h:Math.ceil(h+4),svg:s+CUR,pts,top:0,bot:h,cur:i=>rim(pts[i][2]-4,pts[i][1]-rh/2,pts[i][3]+8,rh)}}});
}
/* ================= generic: named rows, one or more bars from zero. rows {n name, full, k kind, v:[[value, who, name]], head, hsub, note} ================= */
function rows(id,o){
  const R=o.rows,V=R.flatMap(r=>r.v.map(q=>q[0])),lo=Math.min(0,...V),hi=Math.max(0,...V),f=o.f||sg,COL={y:'var(--yours-t)',m:'var(--mkt-t)',i:'var(--ink)'};
  const read=o.tip||(i=>{const r=R[i];return{h:r.full||r.n,r:r.v.map(z=>[{y:YO,m:MK,i:I2}[z[1]],f(z[0]),z[2],z[1]==='m'?'ful':KEY[r.k]+(z[1]==='i'&&r.k!=='L'?' i':'')])}});
  fr(id,{n:R.length,near:true,read:'Read row by row',rest:read(o.home||0),tip:read,label:o.label,how:o.how,cap:o.cap,table:o.table,
    draw(w,g){const q=inks(),sm=w<560,nw=sm?0:o.nw||190,bh=sm?14:o.bh||16,L=g+nw,W=w-g,la=lo<0?56:0,lb=o.lb||60,x=v=>L+la+(v-lo)/((hi-lo)||1)*(W-L-la-lb);let s=q.defs,y=0;const pos=[];
      R.forEach((r,i)=>{if(r.head){if(i)y+=o.headgap??16;s+=T(g,y+16,r.head,'n','start',NS15)+(r.hsub?T(sm?W:L,y+16,r.hsub,'',sm?'end':'start'):'');y+=25}
        const hd=sm?21:0,rh=hd+r.v.length*(bh+3)+(sm?12:14),mid=y+hd+(rh-hd)/2;s+=H(g,W,y,'grid')+T(g,sm?y+17:mid+5,r.n,'n','start',NS15);
        r.v.forEach((z,j)=>{const Y=y+hd+(sm?5:7.5)+j*(bh+3),a=x(Math.min(0,z[0])),len=Math.max(1.5,Math.abs(x(z[0])-x(0)));s+=q.b(a,Y,len,bh,z[1],z[1]==='m'?'L':r.k)+T(z[0]<0?a-6:a+len+6,Y+bh/2+5.5,f(z[0]),'num',z[0]<0?'end':'start',`style="font-size:var(--pic-name);font-weight:600;fill:${COL[z[1]]}"`)});
        s+=VL(x(0),y+hd+3,y+rh-4,'stroke:var(--ink);stroke-width:1.5');if(r.note)s+=T(W,sm?y+17:y+rh-6,r.note,'','end');pos.push([y,rh]);y+=rh});
      const m=Math.max(1,g-6);return{h:y+3,svg:s+H(g,W,y,'grid')+CUR,top:0,bot:y,pts:pos.map(p=>[w/2,p[0]+p[1]/2]),cur:i=>rim(m,pos[i][0]+2,w-2*m,pos[i][1]-4)}}});
}
/* upright bars. rows [label, value, kind, who] */
function cols(id,o){
  const R=o.rows,n=R.length,C={y:'var(--yours-t)',m:'var(--mkt-t)',i:'var(--ink)'};
  fr(id,{n,near:true,rest:o.home==null?undefined:o.tip(o.home),tip:o.tip,read:o.read||'Read the bars one by one',label:o.label,how:o.how,cap:o.cap,table:o.table,
    draw(w,g){const q=inks(),sm=w<560,h=sm?(o.hs||220):(o.h||270),t=26,b=o.two?44:28,gap=o.gapAt==null?0:sm?12:24,cw=(w-2*g-gap)/n,bw=Math.min(o.bw||54,cw-(sm?4:10)),y=v=>t+(h-t-b)*(o.hi-v)/o.hi,X=i=>g+i*cw+(o.gapAt!=null&&i>=o.gapAt?gap:0);let s=q.defs;
      R.forEach((r,i)=>{s+=(r[4]==null?q.b(X(i)+(cw-bw)/2,y(r[1]),bw,y(0)-y(r[1]),r[3]||'y',r[2]):q.b(X(i)+(cw-bw)/2,y(r[1]),bw,y(r[4])-y(r[1])-1,'y',r[2],'opacity:var(--pale)')+q.b(X(i)+(cw-bw)/2,y(r[4]),bw,y(0)-y(r[4]),'y',r[2])+(y(0)-y(r[4])<21?'':T(X(i)+cw/2,y(r[4])+17,o.f(r[4]),'num','middle',`style="font-size:var(${sm&&n>8?'--pic-word':'--pic-name'});font-weight:600;fill:var(--bg)"`)))+T(X(i)+cw/2,y(r[1])-7,o.f(r[1]),'num','middle',`style="font-size:var(${sm&&n>8?'--pic-word':'--pic-name'});font-weight:600;fill:${C[r[3]||'y']}"`)+T(X(i)+cw/2,h-b+20,sm?(o.xs||(a=>a))(r[0]):r[0],'ax','middle',/^\d+\s/.test(r[0])&&cw<44?NARROW:'')});
      s+=H(g,o.gapAt==null?w-g:X(o.gapAt-1)+cw,y(0),'base')+(o.gapAt==null?'':H(X(o.gapAt),w-g,y(0),'base'))+(o.two?T(g,h-4,'worked out')+T(w-g,h-4,'live','','end'):'');
      return{h,svg:s+CUR,top:0,bot:h,pts:R.map((r,i)=>[X(i)+cw/2,h/2]),cur:i=>rim(X(i)+1,4,cw-2,h-b+2)}}});
}
/* ---------- folds of the first part ---------- */
function few(){
  const srt=L=>[...L].sort((a,b)=>b[2]-a[2]),W=srt(WOLD).map(r=>[r,r[2],'A']),L=srt(WHO).map(r=>[r,r[2],'L']),R=[...W,...L],nw=W.length,pof=Object.fromEntries(WHO.map(r=>[r[0],r[2]])),wof=Object.fromEntries(WOLD.map(r=>[r[0],r[2]])),A=[...new Set(R.map(r=>r[0][0]))];
  const read=i=>({h:nm(R[i][0][0]),r:[i<nw?[YO,sp(R[i][1],2),'points, '+OUTS,'hat']:[YO,sp(R[i][1],2),'points since '+longDay(LIVE0),'ful']]});
  fr('c-few',{n:R.length,near:true,rest:read(0),read:'Go along the shares, best first',tip:read,
    label:'One bar a share, best first: '+(nw?OUTS+', worked out, and ':'')+'since '+longDay(LIVE0)+', live. The first five stand above the rest.',
    how:'one bar is one share, best first, in points of the money at the start of each picture, before costs. Shaded: the five of the line above.',
    table:{head:['Share',OUTS+', points','Since '+longDay(LIVE0)+', points'],rows:A.map(k=>[nm(k),wof[k]==null?NA:sp(wof[k],2),pof[k]==null?NA:sp(pof[k],2)])},
    draw(w,g){const q=inks(),sm=w<560,u=sm?12:15,l=g,WW=w-2*g,up=(D,v)=>hi_(v,D.map(r=>r[1]+.2)),dn=(D,v)=>hi_(v,D.map(r=>.3-r[1])),p1=30,z1=nw?p1+up(W,11.6)*u:-16,p2=nw?z1+dn(W,2.2)*u+46:p1,z2=p2+up(L,2.4)*u,h=z2+dn(L,1.6)*u,pts=[];let s=q.defs;
      [...(nw?[[R.slice(0,nw),p1,z1,OUTS+', worked out',0]]:[]),[R.slice(nw),p2,z2,'Since '+longDay(LIVE0)+', live',nw]].forEach(([D,t,z,ti,o])=>{const cw=WW/D.length,bw=Math.max(1.6,Math.min(cw-(sm?1:3),18));s+=T(l,t-12,ti,'n','start',NS15)+`<rect class="softbox" x="${l-2}" y="${t-4}" width="${(5*cw+2).toFixed(1)}" height="${(z-t+10).toFixed(1)}"/>`;
        D.forEach((r,i)=>{const X=l+i*cw+(cw-bw)/2,v=r[1];s+=q.b(X,v>0?z-v*u:z,bw,Math.max(1,Math.abs(v)*u),'y',r[2]);pts[o+i]=[l+(i+.5)*cw,z,cw,t,v<0?z-v*u:z]});s+=H(l,l+WW,z,'base');
        if(!o&&nw)D.slice(0,5).forEach((r,i)=>s+=T(l+Math.max(5*cw+14,90),t+16+i*19,(i+1)+'. '+nm(r[0][0]),'n'));else s+=T(l+5*cw+10,t+10,D.slice(0,5).map(r=>brief(r[0][0])).join(', '),'n')});
      return{h,svg:s+CUR,top:0,bot:h,pts,cur:i=>rim(pts[i][0]-pts[i][2]/2-1,pts[i][3]-4,pts[i][2]+2,pts[i][4]-pts[i][3]+8)}}});
}
function turn(){
  const R=TURN,all=Object.fromEntries(SECP),GAP=GAPD;
  const read=i=>({h:R[i][0],r:[[YO,sp(R[i][1]),'to '+day(GAP),'pal'],[YO,sp(R[i][2]),'since','ful'],[null,sp(all[R[i][0]]),'in all']]});
  fr('c-turn',{n:R.length,near:true,read:'Read the sectors one by one',rest:read(0),tip:read,label:R.map(r=>`${r[0]}: ${sp(r[1])} to ${longDay(GAP)}, ${sp(r[2])} since`).join('; ')+'.',
    how:'points added to the value, all live. Upper, pale bar: to '+longDay(GAP)+'. Lower bar: since then. At the right: since 30 September.',
    table:{head:['Sector','To '+longDay(GAP),'Since then','In all'],rows:R.map(r=>[r[0],sp(r[1],2),sp(r[2],2),sp(all[r[0]],2)])},
    draw(w,g){const q=inks(),sm=w<560,rh=37,nw=sm?g+128:180,rr=sm?g+40:56,lo=lo_(-3.1,R.map(r=>lo_(r[1],r[2]))),hi=hi_(3.4,R.map(r=>hi_(r[1],r[2]))),lab=34,x=v=>nw+lab+(v-lo)/(hi-lo)*(w-nw-rr-2*lab),pts=[],top=22,sh=t=>t;let s=q.defs+T(w-g,14,'in all','','end');
      R.forEach((r,i)=>{const y=top+i*rh;s+=H(g,w-g,y)+T(g,y+23.5,sh(r[0]),'nm');[[r[1],y+5.5,'opacity:var(--pale)'],[r[2],y+20,'']].forEach(([v,Y,o],j)=>{if(Math.abs(v)<.005)return;s+=q.b(Math.min(x(0),x(v)),Y,Math.abs(x(v)-x(0)),10.5,'y','L',o);if(Math.abs(v)>=.7)s+=T(v<0?x(v)-5:x(v)+5,Y+10,sp(v),'num'+(j?' n':''),v<0?'end':'start')});s+=T(w-g,y+24,sp(all[r[0]]),'num v','end');pts.push([w/2,y+rh/2])});
      const h=top+R.length*rh,m=Math.max(1,g-6);s+=VL(x(0),top,h,'stroke:var(--ink);stroke-width:1.25');return{h:h+2,svg:s+CUR,pts,top:0,bot:h,cur:i=>rim(m,pts[i][1]-rh/2+1,w-2*m,rh-1)}}});
}
function others(){const R=F.others;
  rows('c-others',{rows:R.map(r=>({n:r[0],k:'L',v:[[r[1],r[2],'since '+longDay(LIVE0)]]})),nw:230,home:R.findIndex(r=>r[2]==='y'),label:'Since '+longDay(LIVE0)+': '+R.map(r=>r[0]+' '+sg(r[1])).join(', '),cap:'from the close of '+longDay(LIVE0)+' to '+longDay(END)+', live, without dividends. Orange: the list. Blue: the Nifty Total Market. Grey: other indices.'})}
/* the last twenty days, and how far the list led over five and twenty trading days */
function days(){
  const L=F.last.rows.filter(r=>r[3]!=null),n=L.length,lead=(i,k)=>L[i][k===5?4:5];if(!n)return;
  fr('c-days',{n,near:true,read:'Read the last 20 trading days',label:`The last ${n} trading days: the list less the Nifty Total Market, in points. Ahead on ${L.filter(r=>r[3]>0).length}.`,
    tip:i=>({h:day(L[i][0],{wd:1}),r:[[YO,sg(L[i][1]),'the list','ful'],[MK,sg(L[i][2]),'the market','ful'],[null,sp(L[i][3]),'points'],...(lead(i,5)==null?[]:[[null,sp(lead(i,5)),'over 5 days']]),...(lead(i,20)==null?[]:[[null,sp(lead(i,20)),'over 20']])]}),
    how:'one bar is one trading day: how many points the list was ahead of the market (orange) or behind it (blue). All live.',
    table:{head:['Day','The list',IX,'Points','Over 5 days','Over 20 days'],rows:L.map((r,i)=>[day(r[0]),sg(r[1]),sg(r[2]),sp(r[3]),sp(lead(i,5)),sp(lead(i,20))]).reverse()},
    draw(w,g){const q=inks(),sm=w<560,h=sm?210:250,l=sm?g+26:36,cw=(w-l-g)/n,mx=Math.max(...L.map(r=>Math.abs(r[3])))*1.12,t=10,b=26,y=v=>t+(h-t-b)*(mx-v)/(2*mx),x=i=>l+cw*i;let s=q.defs;
      const tk=mx<1.1?.5:mx<3?1:Math.ceil(mx/2.5);[tk,0,-tk].forEach(v=>s+=H(l,w-g,y(v),v?'grid':'base')+T(l-8,y(v)+5,v?sp(v,v%1?1:0):'0','num ax','end'));
      L.forEach((r,i)=>{s+=q.b(x(i)+cw*.14,Math.min(y(0),y(r[3])),cw*.72,Math.abs(y(r[3])-y(0)),r[3]>=0?'y':'m','L');if(i===0||i===n-1)s+=T(i?w-g:x(i),h-6,day(r[0]),'ax',i?'end':'start')});
      return{h,svg:s+CUR,top:0,bot:h,pts:L.map((r,i)=>[x(i)+cw/2,h/2]),cur:i=>rim(x(i)+1,t-4,cw-2,h-t-b+8)}}});
}

/* ================= 2. the 20 shares: each bar runs from its purchase to today ================= */
/* the columns of a share by number, as the table sorts them: [name, code, sector, size, bought, trading days, paid, close, change, to the live start, since, on the day, part, shares, value, gain, above the average, below its high, places three months ago, a month ago, now] */
const COLS=(F.held||[]).map(h=>[own(h.s)[0],h.s,h.i,h.x,h.d,h.h,h.p,h.none?null:h.c,h.g,h.a,h.b,h.t,h.w,h.q,h.v,h.k,h.e,h.hi,...h.o]),LASTOF=Object.fromEntries((F.held||[]).filter(h=>h.last||h.none).map(h=>[h.s,h.last]));
function hold(){
  let A=F.held.map(h=>({k:h.s,n:nm(h.s),s:h.i,d:h.d,p:h.p,c:h.c,g:h.g,w:h.w,a:h.a,b:h.b,t:h.t,out:PAST.includes(h)?crossed(h):null}));const past=A.filter(r=>r.out);
  A=[...past,...A.filter(r=>!r.out)];
  const t0=dt(A.reduce((a,r)=>r.d<a?r.d:a,END).slice(0,8)+'01'),t1=dt(END),lv=dt(LIVE0),pr=v=>inr(v,v<1000?2:0);
  const no=r=>r.k in LASTOF,ld=r=>LASTOF[r.k]?'of '+day(LASTOF[r.k]):'no price';
  const read=i=>{const r=A[i];return{h:r.n+', '+r.s+(r.out?', '+r.out:''),r:[[null,pr(r.p),'paid '+day(r.d)],[null,no(r)&&!LASTOF[r.k]?'no price':pr(r.c),no(r)?LASTOF[r.k]?ld(r):'yet':'on '+ED],[null,sg(r.g),'since bought'],...(r.a!=null?[[YO,sg(r.a),'to '+day(LIVE0),'hat'],[YO,sg(r.b),'since then','ful']]:[])]}};
  fr('c-hold',{n:A.length,near:true,read:'Read the 20 shares one by one',label:'The shares it holds, each from the day it was bought to '+longDay(END)+'. '+A.map(r=>`${r.n}: bought ${day(r.d)}, ${no(r)?`last price ${ld(r)}, ${+(+r.w).toFixed(1)}% of the money`:`${sg(r.g)}, ${+(+r.w).toFixed(1)}% of the money, ${sg(r.t)} on ${longDay(END)}`}`).join('; ')+'.',
    rest:read(0),tip:read,how:'a bar runs from the purchase to '+longDay(END)+'. Hatched: worked out. Solid: live. Touch a share for both parts of its change. The two parts multiply, they do not add.',
    table:{head:['Share','Sector','Bought on','Price paid','Close of '+ED,'Change since','To '+day(LIVE0),'Since then','Part of the money','On '+ED],rows:A.map(r=>[r.n,r.s,day(r.d),inr(r.p,2),no(r)?(LASTOF[r.k]?inr(r.c,2)+' '+ld(r):'no price yet'):inr(r.c,2),sg(r.g),r.a==null?NA:sg(r.a),r.a==null?NA:sg(r.b),r.w.toFixed(1)+'%',no(r)?NA:sg(r.t)])},
    draw(w,g){const q=inks(),md=w<1000,sm=w<620,rh=sm?46:30,t=sm?40:42,l=sm?g:270,cw=sm?[60,45,50]:md?[74,82,66]:[88,84,84,92,72,72],R=cw.reduce((a,b)=>a+b,0)+g,x=d=>l+(w-l-R-(sm?6:10))*(d-t0)/(t1-t0),/* a share past a line says so in a label under its row */np=past.length,ex=26,h=t+A.length*rh+np*ex+6,Yi=i=>t+i*rh+Math.min(i,np)*ex,cx=k=>w-g-cw.slice(k+1).reduce((a,b)=>a+b,0);let s=q.defs;
      const E2=['on '+dt(END).getUTCDate(),M3(dt(END).getUTCMonth())],HD=sm||md?[['change','since'],[sm?'of the':'part of',sm?'money':'the money'],E2]:[['bought',''],['price','paid'],['close of',ED],['change','since'],['part of','the money'],E2];
      HD.forEach((e,k)=>s+=(e[1]?T(cx(k),14,e[0],'','end')+T(cx(k),30,e[1],'','end'):T(cx(k),30,e[0],'','end')));
      /* phone: a month's line runs beside the bars only, never through the words above them */
      const rows=(X,st)=>sm?`<path d="${A.map((r,i)=>`M${X.toFixed(1)} ${Yi(i)+33.5}v11`).join('')}" style="fill:none;${st}"/>`:VL(X,t-8,h,st);
      const xl=x(lv);const MS=[];for(let c=t0;c<=t1;c=new Date(Date.UTC(c.getUTCFullYear(),c.getUTCMonth()+1,1)))MS.push(c);MS.forEach((c,k)=>{const X=x(c),m=c.getUTCMonth();if(k&&Math.abs(c-lv)>2*864e5)s+=rows(X,'stroke:var(--hair);stroke-width:1');s+=T(X+(k?3:0),30,sm||(x(t1)-x(t0))/MS.length<38?MON[m][0]:M3(m))});
      if(lv>=t0)s+=rows(xl,'stroke:var(--ink);stroke-width:1.5')+(sm?'':T(l,14,'worked out')+T(xl+3,14,'live','n'));if(sm)s+=T(l,14,'held');
      A.forEach((r,i)=>{const y=Yi(i),a=x(dt(r.d)),z=x(t1),bh=sm?8:13,by=y+(sm?34:9),old=dt(r.d)<lv,base=y+(sm?17:20);if(sm)s+=T(l,y+30,`${r.s} \u00b7 ${day(r.d)} \u00b7 ${pr(r.p)} to ${pr(r.c)}${no(r)?' '+ld(r):''}`,'','start',`style="${HALO(4)}"`);
        s+=T(sm?l:0,y+(sm?17:20),r.n,'n','start',`style="font-size:var(--pic-name);font-weight:600${sm?`;${HALO(4)}`:''}"`)+(sm?'':T(l-14,y+20,r.s,'','end'));
        if(old)s+=q.b(a,by,xl-a-1.5,bh,'y','A')+q.b(xl+1.5,by,z-xl-1.5,bh,'y','L');else s+=q.b(a,by,z-a,bh,'y','L');
        const V=sm||md?[sg(r.g),r.w.toFixed(1)+'%',sg(r.t)]:[day(r.d),pr(r.p),pr(r.c),sg(r.g),r.w.toFixed(1)+'%',sg(r.t)];if(no(r)){V[V.length-1]=NA;if(V.length>3)V[2]=ld(r)}V.forEach((v,k)=>{const main=k===V.length-3;s+=T(cx(k),base,v,main?'v num':'n num','end',main?'style="font-size:var(--pic-name)"':'')});
        if(r.out){const ly=y+rh-(sm?1:2),lx=sm?l:0,lt=cap(r.out);s+=`<rect class="lblbox" x="${lx+1}" y="${ly}" width="${(lt.length*6.1+20).toFixed(0)}" height="22" rx="4"/>`+T(lx+9,ly+15.5,lt,'n','start','style="font-weight:600"')}
        if(i<A.length-1)s+=H(sm?g:0,w-g,Yi(i+1)+(sm?0:.5))});
      return{h,svg:s+CUR,pts:A.map((r,i)=>[w/2,Yi(i)+rh/2]),top:t,bot:h,cur:i=>rim(sm?g-6:-4,Yi(i)+1,w-(sm?2*g-12:-6),rh-1+(i<np?ex:0))}}});
}
/* every column of the 20, sortable; a tap on a head sorts, a second tap turns it round */
const C19=[['Share',0,r=>shareLink(r[1],r[0]),'t'],['Value',14,r=>r[14]==null?NA:inr(r[14])],['Below its one-year high',17,r=>r[17]==null?NA:Math.abs(r[17])<.05?'0%':sg(r[17])],['Above its 200-day average',16,r=>r[16]==null?NA:sg(r[16])],['Place now',20,r=>r[20]??'did not pass'],['Part of the money',12,r=>r[12].toFixed(1)+'%'],['Change since',8,r=>sg(r[8])],['On '+ED,11,r=>r[11]==null?NA:sg(r[11])],['Bought',4,r=>day(r[4])],['Trading days held',5,r=>r[5]],['Price paid',6,r=>inr(r[6],2)],['Close of '+ED,7,r=>r[7]==null?'no price yet':inr(r[7],2)+(LASTOF[r[1]]?`<small>${day(LASTOF[r[1]])}</small>`:'')],['of it to '+day(LIVE0),9,r=>r[9]==null?NA:sg(r[9])],['of it since',10,r=>r[10]==null?NA:sg(r[10])],['Gain since '+day(F.fill||END)+' or purchase',15,r=>r[15]==null?NA:(r[15]>0?'+':r[15]<0?'\u2212':'')+inr(Math.abs(r[15]))],['Shares',13,r=>r[13].toLocaleString('en-IN')],['Sector',2,r=>r[2],'t'],['Size group',3,r=>r[3],'t'],['Place a month ago',19,r=>r[19]??'did not pass'],['Place three months ago',18,r=>r[18]??'did not pass']];
let sortBy=12,sortDir=-1;
function all(){
  const t=$('#t-all');if(!t.tHead){t.innerHTML='<thead><tr>'+C19.map((c,i)=>`<th scope="col"${c[3]?' class="t"':''}><button class="sort" type="button" data-c="${i}">${c[0]}</button></th>`).join('')+'</tr></thead><tbody></tbody><tfoot></tfoot>';
    t.tFoot.innerHTML=`<tr><th scope="row">All ${COLS.length}, and ${inr(F.money.cash)} cash</th>${C19.slice(1).map(c=>`<td>${{12:'100%',14:inr(F.money.shares+F.money.cash),15:(F.money.gain<0?'\u2212':'+')+inr(Math.abs(F.money.gain))}[c[1]]||''}</td>`).join('')}</tr>`;
    t.addEventListener('click',e=>{const b=e.target.closest('.sort');if(!b)return;const c=C19[+b.dataset.c][1];if(sortBy===c)sortDir*=-1;else{sortBy=c;sortDir=[0,2,3,4,18,19,20].includes(c)?1:-1}all();$('#say').textContent='Sorted by '+b.textContent})}
  const v=(r,c)=>r[c];
  t.tBodies[0].innerHTML=[...COLS].sort((a,b)=>{const p=v(a,sortBy),q=v(b,sortBy);if(p==null||q==null)return(p==null)-(q==null);return(p<q?-1:p>q?1:0)*sortDir}).map(r=>'<tr>'+C19.map((c,i)=>i?`<td${c[3]?' class="t"':''}>${c[2](r)}</td>`:`<th scope="row">${c[2](r)}</th>`).join('')+'</tr>').join('');
  $$('.sort',t).forEach(b=>{const on=C19[+b.dataset.c][1]===sortBy;on?b.dataset.dir=sortDir<0?'down':'up':delete b.dataset.dir;b.parentElement.setAttribute('aria-sort',on?(sortDir<0?'descending':'ascending'):'none')});
}
/* ================= 3. sectors ================= */
function sectors(){const iw=innerWidth;
  const A3=v=>v>=1?'ahead':v<=-1?'behind':'level',R=SW9.map(r=>[r[0],r[1],r[2],r[3],A3(r[2]),r[3]>=1?'gained':r[3]<=-1?'lost':'steady',r[4]]),who={};F.held.forEach(h=>(who[h.i]??=[]).push(brief(h.s)));
  const FIT=[[2,-15.2,28],[3,-7.9,8]].map(([k,a,z])=>[hi_(1,R.map(r=>r[k]/a)),hi_(1,R.map(r=>r[k]/z))]);
  const b=(v,lo,hi,k,held)=>{lo*=FIT[k][0];hi*=FIT[k][1];const z=-lo/(hi-lo)*100,q=Math.abs(v)/(hi-lo)*100,/* phone: a loss so long that its figure would lie on the column before it has it on the free side of zero */turn=v<0&&held&&phone.matches&&(z-q)/100*(iw-51)*(k?1:1.15)/3.1+(iw<350?6:10)<32;return `<span class="dv" style="--z:${z.toFixed(1)}%"><i style="inset-inline-start:${(v<0?z-q:z).toFixed(1)}%;inline-size:${q.toFixed(1)}%"></i><em class="${v<0&&!turn?'neg':''}" style="${turn?`inset-inline-start:${z.toFixed(1)}%`:v<0?`inset-inline-end:${(100-z+q).toFixed(1)}%`:`inset-inline-start:${(z+q).toFixed(1)}%`}">${Math.abs(v)<.05?'0':sp(v)}</em></span>`};
  const A={ahead:'Ahead',level:'Level',behind:'Behind'},L={gained:'gained',steady:'steady',lost:'lost'},sm=phone.matches;
  const row=r=>{const n=r[0],w=F.sectors.weight[n],mw=w!=null?w.toFixed(1)+'%':NA;return `<div class="sr" role="row"><div class="sn" role="rowheader"><b>${n}</b><small>${who[n]?and(who[n]):r[6]+' companies'}${r[6]<10&&who[n]?`; ${num(r[6])} companies only`:''}</small></div><div class="sw1" role="cell">${r[1]?`<b>${r[1].toFixed(1)}%</b>`:sm?'':'–'}${sm?`<span>${r[1]?' / ':''}${mw}</span>`:''}</div><div class="sw2" role="cell">${mw}</div><div class="s6" role="cell">${b(r[2],sm?iw<350?-34:-22:iw<1000?-38:-24,sm?iw<350?60:52:iw<1000?56:36,0,r[1])}</div><div class="s1" role="cell">${sm?b(r[3],iw<350?-44:-26,iw<350?56:48,1):b(r[3],iw<1000?-24:-15,iw<1000?30:20,1)}</div><div class="sd" role="cell"><b>${A[r[4]]},</b> ${L[r[5]]}</div></div>`};
  $('#t-str').innerHTML=R.filter(r=>r[1]).sort((a,b)=>b[1]-a[1]).map(row).join('');$('#t-str2').innerHTML=R.filter(r=>!r[1]).map(row).join('');
}
/* the month of each list in three letters; where a month has two lists (1 and 31 December 2026) each has its day. On the phone the first letter */
const lab3=D=>D.map(d=>D.filter(q=>q.slice(0,7)===d.slice(0,7)).length>1?day(d):MN(d).slice(0,3)),lab1=a=>/^\d/.test(a)?a.replace(/(\s.).*/,'$1'):a[0];
/* what it was made of, list by list */
const LM=i=>'List of '+longDay(ML[i])+(i<NOUT?', worked out':', live'),LS=lab3(ML);
function mix(){
  const Z=MO.size.slice(0,-1),nz=Z.length;
  cols('c-size',{rows:Z.map((r,i)=>[LS[i],smallOf(r),i<NOUT?'A':'L']),hi:100,h:190,hs:170,f:v=>String(Math.round(v)),xs:lab1,gapAt:NOUT||null,home:nz-1,read:'Read list by list',tip:i=>({h:LM(i),r:[[YO,Math.round(smallOf(Z[i]))+'%','in small and micro companies',i<NOUT?'hat':'ful']]}),label:'Part of the money in small and micro companies at each list',cap:'of every ₹100 in the list, how much was in small and micro companies at each check.',
    table:{head:['List','Nifty 100','150 middle-sized','250 small','250 micro','The last two'],rows:MO.size.map((r,i)=>[i<nz?longDay(ML[i]):ED,...r.map(v=>Math.round(v)+'%'),Math.round(smallOf(r))+'%'])}});
  const A=MO.sectors,n=ML.length,R=A.slice(0,6);
  fr('c-char',{n,near:true,read:'Read list by list',label:'Six sectors, list by list, in % of the money',tip:i=>({h:LM(i),r:[...A].map(r=>[r[0],r[i+1]]).sort((a,b)=>b[1]-a[1]).slice(0,3).map(([k,v],j)=>[j?null:YO,Math.round(v)+'%',k,i<NOUT?'hat':'ful'])}),
    how:'one column is one list, a full column 40% of the money. Hatched: worked out. Full: live. The other sectors are under Figures.',table:{head:['Sector',...LS,ED],rows:A.map(r=>[r[0],...r.slice(1).map(v=>v?Math.round(v)+'%':'0')])},
    draw(w,g){const q=inks(),sm=w<560,nw=sm?g+122:160,gap=sm?8:10,rh=46,cw=(w-nw-g-gap)/n,X=i=>nw+cw*i+(NOUT&&i>=NOUT?gap:0),top=6;let s=q.defs;
      const mxc=hi_(40,R.flatMap(r=>r.slice(1,n+1)));R.forEach((r,k)=>{const y0=top+(k+1)*rh;s+=H(g,w-g,y0,'base')+T(g,y0-7,r[0],'nm');for(let i=0;i<n;i++){const v=r[i+1],h=v/mxc*(rh-17);if(v)s+=q.b(X(i)+1.5,y0-h,cw-3,h,'y',i<NOUT?'A':'L')+((w<350?i===r.slice(1,n+1).indexOf(Math.max(...r.slice(1,n+1)))||i===n-1&&v>=20:v>=20||!sm)?T(X(i)+cw/2,y0-h-3,String(Math.round(v)),'num'+(v>=20?' n':''),'middle',cw<20?NARROW:''):'')}});
      const h=top+R.length*rh+22;LS.forEach((m,i)=>s+=T(X(i)+cw/2,h-5,sm||n>14?lab1(m):m,'ax','middle',/^\d/.test(m)&&cw<44?NARROW:''));return{h,svg:s+CUR,top:0,bot:h,pts:LS.map((m,i)=>[X(i)+cw/2,h/2]),cur:i=>rim(X(i),top,cw,h-top-20)}}});
}
/* a day an index has no close of stands at its last one; after the last close of all it has no line */
const carried=(L,o=[100,100,100])=>{const e=[1,2,3].map(j=>L.findLastIndex(r=>r[j]!=null));return L.map((r,i)=>[r[0],...[1,2,3].map(j=>i>e[j-1]?null:o[j-1]=r[j]??o[j-1])])};
/* ================= 4. January to September, then live: two lines each, from zero, never one ================= */
function year(){
  const g0=(L,k)=>carried(L).map(r=>[r[0],...[1,2,3].map(j=>r[j]==null?null:r[j]-100),k]),A=g0(OLD,'A'),B1=g0(LIVE,'L'),D=[...A,...B1],na=A.length,n=D.length,V=v=>v==null?NA:Math.abs(v)<.05?'0%':sg(v),ZA=A.at(-1),ZB=B1.at(-1),FX=[FO,FL].filter(f=>f&&f.a<=-8);
  fr('c-year',{n,near:true,rest:{h:day(D[n-1][0],{wd:1,y:1})+', live',r:[[YO,V(D[n-1][1]),'the list',''],[MK,V(D[n-1][2]),IX,'thin'],[null,'','Momentum 50: touch']]},read:'Read it day by day',label:'Two pictures side by side. '+OUTS+', worked out: the list '+V(ZA[1])+', the Nifty Total Market '+V(ZA[2])+'. Since '+longDay(LIVE0)+', live, starting again at zero: '+V(ZB[1])+' and '+V(ZB[2])+'.',
    tip:i=>{const d=D[i];return{h:day(d[0],{wd:1,y:1})+(i<na?', worked out':', live'),r:[[YO,V(d[1]),'the list',i<na?'dash':''],[MK,V(d[2]),IX,'thin'],[I2,V(d[3]),'Momentum 50','thin']]}},
    how:'dashed: worked out. Solid: live, from '+longDay(LIVE0)+'. Shaded: the falls below. Momentum 50: NSE’s own strong shares.'+(ZB[2]==null&&B1.some(r=>r[2]!=null)?' The market’s last close here is of '+longDay(B1.findLast(r=>r[2]!=null)[0])+'.':''),
    table:{head:['Close of','The list',IX,'Momentum 50','Counted from'],rows:D.map((d,i)=>[day(d[0],{y:1}),V(d[1]),V(d[2]),V(d[3]),i<na?aged(F.first,day(F.first))+', worked out':day(LIVE0)+', live']).reverse()},
    draw(w,g){const sm=w<620,h=sm?300:400,l=sm?0:52,G=sm?12:28,r=sm?0:104,t=sm?28:32,b=26,pd=sm?8:16,U=(w-l-r-G-4*pd)/(n-2),x=i=>i<na?l+pd+U*i:l+3*pd+U*(na-1)+G+U*(i-na),up=hi_(50,D.map(q=>hi_(q[1],q[2])+5.5)),y=v=>t+(h-t-b)*(up-v)/(up+hi_(16,D.map(q=>1.5-lo_(q[1],q[2]))));let s='';
      const xa=[l,x(na-1)+pd],xb=[x(na)-pd,sm?w-1:x(n-1)+pd];
      [[xa,'d'],[xb,'']].forEach(([q,c])=>s+=`<rect class="rimline ${c}" style="stroke-width:1.5" x="${(q[0]+1).toFixed(1)}" y="1" width="${(q[1]-q[0]-2).toFixed(1)}" height="${h-b+3}" rx="3"/>`);
      [40,20,0,-10].forEach(v=>{s+=H(xa[0]+2,xa[1]-2,y(v),v?'grid':'base')+H(xb[0]+2,xb[1]-2,y(v),v?'grid':'base')+(sm?T(8,y(v)-4,v?sg(v,0):'0%','ax num'):T(l-8,y(v)+5,v?sg(v,0):'0%','ax num','end'))});
      const ix=d=>D.findIndex(q=>q[0]===d),band=(a,z,f1,f2)=>{const p=x(ix(a)),q=x(ix(z)),top=y(sm?36:35),nar=sm&&q-p<40,low=[40,20,0,-10].some(v=>[18,36].some(k=>Math.abs(y(v)-4-top-k)<15)),c=nar?xb[0]+6:sm&&low?Math.max(74,(p+q)/2):(p+q)/2,an=nar?'start':'middle';return `<rect class="softbox" x="${p.toFixed(1)}" y="${top.toFixed(1)}" width="${(q-p).toFixed(1)}" height="${(h-b-top).toFixed(1)}"/>`+T(c,top+18,f1,'y num',an)+T(c,top+36,f2,'b num',an)};
      FX.forEach(f=>s+=band(f.from,f.low,sg(f.a),sg(f.b)));
      const L=(k,a,z,c)=>trace(D.slice(a,z).map((q,i)=>[x(a+i),q[k]==null?null:y(q[k])]).filter(p=>p[1]!=null),c),R_=sm?' replay sm':' replay';
      s+=L(2,0,na,'mkt')+L(1,0,na,'yours'+R_)+L(2,na,n,'mkt')+L(1,na,n,'yours');
      s+=T(xa[0]+(sm?8:12),sm?19:22,sm?OUTS:OUTS+', worked out in '+MN(F.made[0][3]),'n','start',NS15)+T(xb[0]+(sm?6:12),sm?19:22,'Live','n','start',NS15);
      s+=tip(x(na-1),y(D[na-1][1]),YO)+(D[n-1][2]==null?'':tip(x(n-1),y(D[n-1][2]),MK))+tip(x(n-1),y(D[n-1][1]),YO);
      /* on the narrowest phones under the line, wherever it runs above the figure */
      const under=y(Math.min(...A.slice(-Math.ceil(64/U)).map(q=>q[1])))+20;s+=T(x(na-1)+4,w<350?under:y(ZA[1]-(sm?14.4:11.4)),V(ZA[1]),'y num fb','end')+T(x(na-1)+4,y(ZA[2])+(sm?20:24),V(ZA[2]),'b num fb','end');
      const at0=Math.max(y(hi_(14,B1.map(q=>hi_(q[1],q[2])+4.1))),y(36)+70),uy=ZB[1]>=ZB[2];/* the higher of the two stands above */
      s+=sm?T(xb[1]-6,at0-18,V(ZB[1]),'y num','end')+T(xb[1]-6,at0,V(ZB[2]),'b num','end'):T(x(n-1)+pd+8,y(ZB[1])+(uy?-5:15),V(ZB[1])+' list','y num')+T(x(n-1)+pd+8,y(ZB[2])+(uy?15:-5),V(ZB[2])+' market','b num');
      s+=T(sm?8:x(0),h-5,day(A[0][0]),'ax')+T(x(na-1),h-5,day(ZA[0]),'ax','end')+(sm?'':T(x(na),h-5,day(LIVE0),'ax'))+T(xb[1]-(sm?6:0),h-5,ED,'ax','end');
      return{h,svg:s+CUR,pts:D.map((q,i)=>[x(i),h/2]),top:0,bot:h-b,cur:i=>VL(x(i),t,h-b)+(D[i][3]==null?'':tip(x(i),y(D[i][3]),I2))+(D[i][2]==null?'':tip(x(i),y(D[i][2]),MK))+tip(x(i),y(D[i][1]),YO)}}});
}
function falls(){
  const av=F.fall?F.fall.all:null,row=(f,k,t)=>[f.from,f.low,f.a,f.b,f.back,f.days,k,t],R=[...(FL?[row(FL,'L','Live')]:[]),...(FO?[row(FO,'A','Worked out')]:[]),...(B?[row(B.fall,'B','The rule, worked out')]:[])],y4=r=>r[0].slice(0,4)!==YR4(END)&&r[6]==='B',span=r=>day(r[0],{y:y4(r)})+' to '+day(r[1],{y:y4(r)}),avg0=i=>R[i][6]==='L'&&av!=null,back=r=>r[4]?`back on ${day(r[4],{y:y4(r)})}`:'not back yet';if(!R.length)return;
  const read=i=>({h:span(R[i]),r:[[YO,sg(R[i][2]),R[i][6]==='B'?'the rule':'the list',KEY[R[i][6]]],[MK,sg(R[i][3]),'the market','ful'],...(avg0(i)?[[I2,sg(av),'average share','ful i']]:[]),[null,R[i][4]?day(R[i][4],{y:y4(R[i])}):'not yet','back']]});
  fr('c-falls',{n:R.length,near:true,read:'Read the falls one by one',rest:read(0),label:R.map(r=>`${r[7]}: ${span(r)}, the list ${sg(r[2])}, the Nifty Total Market ${sg(r[3])}${r[6]==='L'?', the average share '+sg(av):''}, ${back(r)}${r[5]?', '+r[5]+' trading days after its old high':''}`).join('; ')+'.',
    tip:read,how:'the longer the bar, the deeper the fall. Blue: the market. Grey: the 750 on average.',
    draw(w,g){const q=inks(),sm=w<560,W=w-2*g,RH=R.map((r,i)=>avg0(i)?103:84),Y0=i=>RH.slice(0,i).reduce((a,v)=>a+v,0),HH=Y0(R.length),k=(W-64)/hi_(42,R.map(r=>1-r[2])),z0=g+W-1,pts=[];let s=q.defs;
      R.forEach((r,i)=>{const y=Y0(i),rh=RH[i];s+=H(g,g+W,y+1)+T(g,y+20,span(r),'n','start',NS15)+T(g+W,y+20,sm?r[7].replace('The rule, worked','Worked'):r[7],'','end');[[r[2],'y',y+28],[r[3],'m',y+47],...(avg0(i)?[[av,'i',y+66]]:[])].forEach(([v,wh,Y])=>s+=q.b(z0+v*k,Y,-v*k,16,wh,wh==='y'?r[6]:'L')+T(z0+v*k-7,Y+13.5,(wh==='i'?'average share ':'')+sg(v),'num','end',wh==='y'?YS:wh==='m'?BS:NS15));s+=VL(z0,y+25,y+rh-18,'stroke:var(--ink);stroke-width:1.5');
        s+=T(g+W,y+rh-6,back(r)+(r[5]&&r[6]!=='B'?`, ${r[5]} trading days after its old high`:''),'','end');pts.push([w/2,y+rh/2])});
      const m=Math.max(1,g-6);return{h:HH+4,svg:s+H(g,g+W,HH)+CUR,pts,top:0,bot:HH,cur:i=>rim(m,Y0(i)+2,w-2*m,RH[i]-3)}}});
}
function october(){const O=[['The list',FL.a,'y'],...(F.fall.strong!=null?[['The 50 strongest shares, average',F.fall.strong,'i']]:[]),['All 750 shares, average',F.fall.all,'i'],[IX,FL.b,'m']].filter(r=>r[1]!=null),W=longDay(FL.from)+' to '+longDay(FL.low);
  rows('c-oct',{rows:O.map(r=>({n:r[0],k:'L',v:[[r[1],r[2],W]]})),nw:240,lb:8,label:W+': '+O.map(r=>r[0]+' '+sg(r[1])).join(', '),cap:'the longer the bar, the more it lost. Grey: averages in which every share counts the same; the Nifty Total Market counts large companies more.'})}
/* how far below its high, in two pieces */
function below(){
  const fillup=L=>carried(L,[0,0,0]),A=fillup(F.below.old),B1=fillup(F.below.live),D=[...A,...B1],na=A.length,n=D.length,z=v=>v==null?NA:v>-.05?'0%':sg(v),lw=d=>d[1],mn=V=>sg(Math.min(...V.map(lw))).slice(1);
  fr('c-below',{n,near:true,read:'Read day by day how far below its high',label:'How far below its highest close so far: '+(na?OUTS+' at most '+mn(A)+', ':'')+'live at most '+mn(B1)+', now '+z(B1.at(-1)[1]).replace('\u2212','')+'.',
    tip:i=>{const d=D[i],v=lw(d);return{h:day(d[0],{wd:1})+(i<na?', worked out':', live'),r:[[YO,z(v),'the list',i<na?'dash':''],[MK,z(d[2]),'the market','thin'],[I2,z(d[3]),'Momentum 50','thin']]}},
    how:'0% is the highest close so far, counted from '+FIRST+' in the left piece, from '+longDay(LIVE0)+' in the right one. Dashed: worked out. Solid: live.',
    draw(w,g){const sm=w<620,h=sm?230:270,l=sm?0:48,G=sm?12:26,pd=8,U=(w-l-G-4*pd)/(n-2),x=i=>i<na?l+pd+U*i:l+3*pd+U*(na-1)+G+U*(i-na),t=28,b=26,y=v=>t+(h-t-b)*(-v)/hi_(15.5,D.map(r=>.6-lo_(r[1],r[2]))),xa=[l,x(na-1)+pd],xb=[x(na)-pd,w-1];let s='';
      [0,-5,-10].forEach(v=>s+=H(xa[0],xa[1],y(v),v?'grid':'base')+H(xb[0],xb[1],y(v),v?'grid':'base')+(sm?'':T(l-8,y(v)+5,v?sg(v,0):'0%','ax num','end')));
      const P=(k,a,z)=>D.slice(a,z).map((r,i)=>[x(a+i),r[k]==null?null:y(r[k])]).filter(p=>p[1]!=null),R_=' replay sm';s+=trace(P(2,0,na),'mkt')+trace(P(1,0,na),'yours'+R_)+trace(P(2,na,n),'mkt')+trace(P(1,na,n),'yours');
      if(sm)[-5,-10].forEach(v=>s+=T(6,y(v)-4,sg(v,0),'ax num','start',`style="${HALO(4)}"`)); /* on a phone the steps stand in the picture: above the lines, with a rim of ground */
      s+=T(xa[0]+(sm?8:0),17,OUTS+', worked out','n')+T(xb[0]+2,17,'Live','n','start','style="font-weight:600"')+T(xa[0]+8,h-6,day(A[0][0]),'ax')+T(xa[1],h-6,day(A.at(-1)[0]),'ax','end')+T(xb[1]-(sm?6:0),h-6,ED,'ax','end');
      return{h,svg:s+CUR,pts:D.map((r,i)=>[x(i),h/2]),top:0,bot:h,cur:i=>VL(x(i),t,h-b)+(D[i][2]==null?'':tip(x(i),y(D[i][2]),MK))+tip(x(i),y(D[i][1]),YO)}}});
}
/* ================= 5. the years before ================= */
function years(){
  const R=YR,n=4;
  fr('c-years',{n,near:true,read:'Read the four years',label:R.map(r=>`${r[0]}: the rule ${sg(r[1])}, the Nifty Total Market ${sg(r[2])}`).join('; ')+'.',
    tip:i=>({h:R[i][0]+', worked out',r:[[YO,sg(R[i][1]),'the rule','hol'],[MK,sg(R[i][2]),'Nifty Total Market','ful']]}),how:'open, with a broken rim: the rule, worked out. Blue: the Nifty Total Market. <span class="wide">The picture ends before 2026, whose two parts are of another kind.</span>',
    table:{head:['Year','The rule','Nifty Total Market'],rows:R.map(r=>[r[0],sg(r[1]),sg(r[2])])},
    draw(w,g){const q=inks(),sm=w<620,h=sm?285:350,l=sm?g:48,rb=sm?g+50:170,cw=(w-l-rb)/4,t=26,b=26,top_=hi_(58,R.map(r=>hi_(r[1],r[2])+(sm?13:4))),low_=hi_(sm?45:41,R.map(r=>17-lo_(r[1],r[2]))),y=v=>t+(h-t-b)*(top_-v)/(top_+low_),x=i=>l+cw*(i+.5),bw=Math.min(84,cw*(sm?.38:.36));let s=q.defs+`<rect class="softbox" x="${(x(3)-cw/2+2).toFixed(1)}" y="0" width="${(cw-4).toFixed(1)}" height="${h}" rx="4"/>`;
      [40,20,0,-20].forEach(v=>s+=H(l,l+4*cw,y(v),v?'grid':'base')+(sm?(v>0?T(l,y(v)-4,sg(v,0),'ax num'):''):T(l-8,y(v)+5,v?sg(v,0):'0%','ax num','end')));
      R.forEach((r,i)=>{const bad=i===3;[[r[1],'y','B',x(i)-bw-2],[r[2],'m','L',x(i)+2]].forEach(([v,wh,k,X],j)=>{s+=q.b(X,Math.min(y(0),y(v)),bw,Math.max(2,Math.abs(y(v)-y(0))),wh,k)+T(sm&&r[1]*r[2]>0?x(i):X+bw/2+(j?2:bad&&sm?8:-2),v<0?y(v)+(bad?26:18)+(sm&&r[1]<0&&r[2]<0?j?y(Math.min(r[1],r[2]))-y(v)+17:y(Math.min(r[1],r[2]))-y(v):0):sm&&r[1]>0&&r[2]>0?y(Math.max(r[1],r[2]))-(j?7:25):y(v)-7-(!sm&&cw<150&&!j&&v<r[2]&&v>0?18:0),sg(v),(wh==='y'?'y':'b')+' num'+(bad&&!j?' xl':sm?'':' fb'),'middle',`style="${HALO(4)}"`)});s+=T(x(i),h-8,r[0],bad?'v':'n','middle',bad?'':'style="font-size:var(--pic-name)"')});
      const X=l+4*cw+(sm?10:16);s+=VL(X,0,h,'stroke:var(--ink2);stroke-width:2')+VL(X+5,0,h,'stroke:var(--ink2);stroke-width:2')+(sm?T(X+11,y(0)-14,'2026:','n')+T(X+11,y(0)+4,'see')+T(X+11,y(0)+21,'Record'):T(X+18,y(0)-14,'2026 has two parts','n')+T(X+18,y(0)+5,'of another kind:')+T(X+18,y(0)+24,'see Record, above'));
      return{h,svg:s+CUR,pts:R.map((r,i)=>[x(i),h/2]),top:0,bot:h,cur:i=>rim(x(i)-cw/2+3,1,cw-6,h-2)}}});
}
/* six strips of random lists: a thin line is one list in a hundred; the mark is the rule in the same time */
function luck(){
  const Q=B.shape,R=B.strips,K=['B','B','B','B','A','L'],LG=[12,12,12,12,9,Math.max(1,Math.round((dt(B.live_to)-dt(LIVE0))/864e5/30.4))].map((m,i)=>m+(m===1?' month':' months')+(i===5&&B.live_to!==END?', to '+day(B.live_to):'')),NMS=['2022','2023','2024','2025','January to September 2026','Since 30 September 2026'],BT=R.map((r,i)=>r[8]>=99.95?'beat all 2,000':r[8]<1?'beat almost none':i===5&&r[8]>=5&&r[8]<95?`beat about ${Math.round(r[8]/10)||1} in 10`:'beat '+Math.round(r[8])+' of 100');
  const read=i=>({h:NMS[i].replace('January to September','Jan to Sep').replace('30 September','30 Sep')+', '+(i<5?'worked out':'live'+(B.live_to===END?'':', to '+day(B.live_to)))+': '+BT[i]+(/none/.test(BT[i])?' of the lists':' lists'),r:[[null,sg(R[i][5]),'the middle list'],[null,sg(R[i][3])+' to '+sg(R[i][7]),'90 of 100 lists'],...(i>3?[[YO,sg(R[i][2]),'the list',KEY[K[i]]]]:[])]});
  fr('c-luck',{n:6,near:true,rest:read(5),tip:read,read:'Read the six strips',label:NMS.map((q,i)=>`${q}, ${LG[i]}: ${BT[i]} random lists`).join('; ')+'.',
    how:'a thin line is one in a hundred random lists, further right the better; orange is the rule. Compare each mark with its own strip only: the lengths of time differ. From 2022 to 2025 a strip runs from January’s first list to the next, the picture above by calendar year: so 2022 stands a little lower here.',
    table:{head:['Time','Months','Lists beaten','5 of 100 below','Middle list','95 of 100 below'],rows:R.map((r,i)=>[NMS[i],LG[i],BT[i].slice(5),sg(r[3]),sg(r[5]),sg(r[7])])},
    draw(w,g){const q=inks(),sm=w<560,rh=sm?58:56,gap=sm?16:26,l=sm?g+2:200,rr=sm?g+6:146,lo=lo_(-31,Q.flatMap(p=>p.slice(1).map(v=>v-2)),R.map(r=>r[2]-2)),hi=hi_(83,Q.flatMap(p=>p.slice(1).map(v=>v+2)),R.map(r=>r[2]+2)),TK=Array.from({length:Math.floor(hi/20)-Math.ceil(lo/20)+1},(_,k)=>20*(Math.ceil(lo/20)+k)),x=v=>l+(w-l-rr)*(v-lo)/(hi-lo),top=20,Y=i=>top+i*rh+(i>4?gap:0),ex=sm&&B.live_to!==END?18:0/* “2 months, to 30 November” has a line of its own under the name of the strip */,h=Y(5)+rh+ex;let s=q.defs;
      TK.forEach(v=>s+=VL(x(v),top-2,Y(4)+rh-4,v?'stroke:var(--hair);stroke-width:1':'stroke:var(--ink2);stroke-width:1.25')+VL(x(v),Y(5)+4,h,v?'stroke:var(--hair);stroke-width:1':'stroke:var(--ink2);stroke-width:1.25')+T(x(v),13,v?sg(v,0):'0%','ax num','middle'));
      s+=H(sm?g:0,w-g,Y(5)-gap/2+2,'base');
      R.forEach((r,i)=>{const more=i>4?ex:0,y=Y(i)+more+(sm?27:13),bh=sm?22:28;Q.forEach(p=>s+=VL(x(p[i+1]),y,y+bh,'stroke:var(--ink2);stroke-width:1.25;opacity:.62'));s+=VL(x(r[5]),y-4,y+bh+4,'stroke:var(--ink);stroke-width:2.5');
        const X=x(r[2]);s+=`<rect x="${(X-6).toFixed(1)}" y="${y-6}" width="12" height="${bh+12}" rx="2" style="fill:var(--bg)"/>`+q.b(X-4.5,y-4.5,9,bh+9,'y',K[i]);
        s+=sm?T(g,y-10-more,NMS[i].replace('January to September','Jan to Sep').replace('30 September','30 Sep'),'n','start',NS15)+T(more?g:g+(i<4?42:i===4?122:148),y-10,i>3&&w<350&&!more?'':LG[i],'','start',`style="${HALO(4)}"`)+T(w-g,y-10-more,BT[i],'n','end','style="font-weight:600"'):T(0,y+12,NMS[i],'n','start',NS15)+T(0,y+30,LG[i]+(i>4?', live':i>3?', worked out':''))+T(w,y+19,BT[i],'n','end',NS15)});
      const m=Math.max(1,g-6);return{h:h+2,svg:s+CUR,pts:R.map((r,i)=>[w/2,Y(i)+rh/2]),top:0,bot:h,cur:i=>rim(m,Y(i)+2,w-2*m,rh-3+(i>4?ex:0))}}});
}
/* ================= 6. how fast everyone could sell ================= */
function sell(){const FS=CL.map(r=>[r[0],r[1],r[0]<=LIVE0&&NOUT?'A':'L']),FL3=lab3(CL.map(r=>r[0])),n=FS.length,now=CR.map(v=>Math.round(v)),two2=now.length>1&&now[0]!==now[1],EV=[...FS.map(r=>r[1]),...now],no=FS.filter(r=>r[2]==='A').length;
  cols('c-sell',{rows:[...FS.map((r,i)=>[FL3[i],r[1],r[2]]),two2?[ED,now[1],'L','y',now[0]]:[ED,now[0],'L']],hi:hi_(20,EV.map(v=>v*1.04)),h:300,hs:225,f:v=>String(v),xs:a=>a===ED?ord(dt(END).getUTCDate()):lab1(a),gapAt:no||null,two:no?1:0,home:n,tip:i=>i===n?{h:longDay(END)+', live',r:[[YO,'\u20B9'+now.join(' to ')+' Cr','in one day','ful']]}:{h:'List of '+longDay(FS[i][0]),r:[[YO,'\u20B9'+FS[i][1]+' Cr','in one day',FS[i][2]==='A'?'hat':'ful']]},label:'What could have been sold in one day at each list, in ₹ Cr: between '+Math.min(...FS.map(r=>r[1]))+' and '+Math.max(...FS.map(r=>r[1]))+'; on '+longDay(END)+' '+now.join(' to '),how:'₹ Cr that could have been sold in one day, at each check. '+longDay(END)+(two2?': by 60 days of trading and by 20; the full part is the smaller, the pale one is added for the larger.':'.'),read:'Read list by list, and '+longDay(END)})}
function exact(){const V=F.versions.all,R8=MN(F.versions.from)+' to '+MN(F.versions.to),e=V.length-1,w=V.map((v,i)=>i===e?'now':ord(i+1));
  cols('c-exact',{rows:V.map((v,i)=>[w[i],v,'A']),hi:hi_(46,V.map(v=>v+.8)),h:210,hs:190,f:v=>sg(v),home:e,tip:i=>({h:i===e?'The version in use':'The '+w[i]+' time',r:[[YO,sg(V[i]),R8,'hat']]}),label:R8+' worked out '+num(V.length)+' times: '+V.slice(0,-1).map(v=>pt(v)).join(', ')+' and now '+pt(V[e])+'%',cap:'the gain from '+R8+' each time it was worked out. None of it was recorded at the time.'})}
function alone(){const R=[...(B?B.januaries.map(r=>[String(r[0]),r[1],r[2],'B']):[]),...AL.map(r=>[r[0]==='old'?OUTS+' '+OUTY:'Since '+longDay(LIVE0)+' '+YR4(LIVE0),r[1],r[2],r[0]==='old'?'A':'L'])],nb=B?B.januaries.length:0;
  rows('c-alone',{rows:R.map((r,i)=>({n:r[0],head:i===nb?'2026':i?'':'The years before',hsub:i===nb?'worked out, then live':i?'':'worked out',k:r[3],v:[[r[2],'y','the rules'],[r[1],'i','left alone']]})),nw:200,home:R.length-1,label:'The rules against January’s list left alone: '+R.map(r=>`${r[0]} ${sg(r[2])} and ${sg(r[1])}`).join('; '),cap:'orange: the rules, with their monthly changes. Grey: January’s shares, never changed.'})}
/* ================= tables ================= */
const tb=(id,head,rows,t=[])=>{$('#'+id).innerHTML=`<thead><tr>${head.map((h,i)=>`<th scope="col"${t.includes(i-1)?' class="t"':''}>${h}</th>`).join('')}</tr></thead><tbody>${rows}</tbody>`},tr=(h,c,t=[],k='')=>`<tr${k?` class="${k}"`:''}><th scope="row">${h}</th>${c.map((v,i)=>`<td${t.includes(i)?' class="t"':''}>${v}</td>`).join('')}</tr>`;
const SG=k=>`<i class="sw ${/worked/.test(k)?'after':'live'}"></i>`,LIK='<i class="key yours"></i>',MKK='<i class="key mkt"></i>';
function tables(){
  const Qn=q=>{const n=+q.at(-1),y=q.slice(0,4);return`${MON[3*n-3]} to ${MON[3*n-1]}${y==='2026'?'':' '+y}`},K1=r=>r[1]===OUTK?r[1]:'live',row=(n,r,k)=>tr(SG(K1(r))+n,[`<b>${sg(r[2])}</b>`,sg(r[3]),r[4]==null?NA:sp(r[4]),sg(r[5]),r[6]==null?NA:sp(r[6]),sg(r[7])],[],k),inQ=(m,q)=>m.slice(0,4)===q.slice(0,4)&&Math.ceil(+m.slice(5)/3)===+q.at(-1);
  tb('t-months',['Month or quarter',LIK+'The list',MKK+IX,'Points ahead','Nifty 500','Points ahead of it','Momentum 50'],F.quarters.map(q=>M0.filter(r=>inQ(r[0],q[0])&&(r[1]===OUTK)===(q[1]===OUTK)).map(r=>row(MNY(r[0])+(r[1]==='running'?', to the '+ord(dt(END).getUTCDate()):r[1]==='not recorded yet'?', not recorded yet':''),r)).join('')+row(Qn(q[0])+(q[8]?', so far':''),q,'sum')).join(''));
  tb('t-made',['Month','Kind','Ranked at the close of','Bought at the close of','Recorded on','The list'],F.made.map(r=>tr(SG(r[1])+MNY(r[0]),[r[1]==='live'?'recorded':r[1],r[2]?day(r[2],{y:r[2].slice(0,4)!==r[0].slice(0,4)}):NA,r[5]?day(r[5],{y:r[5].slice(0,4)!==r[0].slice(0,4)}):NA,r[3]?day(r[3]):r[1]==='running'?'still running':'not yet',sg(r[4])+(r[1]==='running'?' so far':'')],[0])).join(''),[0]);
  const T4=(h,R)=>`<table class="tbl num mini"><thead><tr><td></td>${h.map(q=>`<th scope="col">${q}</th>`).join('')}</tr></thead><tbody>${R.map(r=>`<tr><th scope="row">${r[0]}</th>${r.slice(1).map((v,i)=>`<td${i?' class="l"':''}>${v}</td>`).join('')}</tr>`).join('')}</tbody></table>`,put=(id,h)=>{const e=$('#'+id);if(e)e.innerHTML=h};
  put('t-periods',T4([LIK+'The list',MKK+IX,'Momentum 50'],PERIODS.filter(Boolean).map(r=>[r[0],sg(r[1]),sg(r[2]),sg(r[3])])));
  put('t-later',T4([LIK+'The list',MKK+IX],F.starts.map(r=>['From the close of '+longDay(r[0]),sg(r[1]),sg(r[2])])));
  const SN={total_market:LIK+'This list',nifty_1000:'Nifty 1000',smaller_companies:'Smaller companies'};put('t-four',T4(['Since '+day(F.side.from),cap(MONTH),'Finished months'],[...F.side.rows.map(r=>[SN[r[0]],sg(r[1]),sg(r[2]),r[3]]),[MKK+IX,sg(F.side.market[0]),sg(F.side.market[1]),'']]));
  if(F.practice.rows&&F.practice.rows.length)put('t-practice','<p class="q">Practice portfolios with a finished month</p>'+T4(['Months','Since','It made','This list, the same months','Points ahead'],F.practice.rows.map(r=>[PRNAME[r[0]]||r[0],r[2],r[3],sg(r[4]),sg(r[5]),r[6]==null?NA:sp(r[6])])));
  put('t-pairs','<p class="q">The three closest pairs, 90 trading days to '+longDay(END)+'</p>'+T4(['Link, 0 to 1'],F.together.pairs.map(r=>[brief(r[0])+' and '+brief(r[1]),r[2].toFixed(2)])));
  put('t-rules',T4(['Sales','Average change','Middle change'],by(SOLD,why,()=>1).map(([k,n])=>{const V=SOLD.filter(r=>why(r)===k).map(r=>r[5]);return[cap(k),n,sg(sum(V)/n),sg(mid(V))]})));
  tb('t-lists',['List of','Bought','Sold','Kept'],F.lists.map(r=>tr(SG(r[1])+day(r[0]),[r[2],r[3],r[4]])).join(''));
  tb('t-trades',['Share','Bought','Sold','Price paid','Price sold','Change','Days held','Sold because','Kind'],[...TR].reverse().map(r=>tr(shareLink(r[0],own(r[0])[0]),[day(r[1]),r[2]?day(r[2]):'held',inr(r[3],2),r[4]==null?'no price yet':inr(r[4],2)+(r[2]?'':' now'),r[5]==null?NA:sg(r[5]),r[6],r[2]?r[7]:NA,r[8]==='held'?'still held':r[8]],[6,7])).join(''),[6,7]);
}
/* the three files to check us with, made from the same figures */
function files(){
  const csv=R=>'\ufeff'+R.map(r=>r.map(v=>v==null?'':/[",\n]/.test(v)?'"'+String(v).replace(/"/g,'""')+'"':v).join(',')).join('\n'),put=(id,name,R)=>{const a=$('#'+id);a.href=URL.createObjectURL(new Blob([csv(R)],{type:'text/csv'}));a.download=name};
  put('get-months','portfolio_months.csv',[['month','kind','list %','Nifty Total Market %','difference, points','Nifty 500 %, as the record was kept','difference to the Nifty 500, points','Momentum 50 %'],...M0,...F.quarters.map(q=>q.slice(0,8))]);
  put('get-trades','portfolio_trades.csv',[['company','symbol','bought','sold','price paid, restated for later splits and bonuses','price sold, or of '+longDay(END).replace('\u00a0',' '),'change %, before costs','trading days held','sold because','kind'],...TR.map(r=>[own(r[0])[0],...r])]);
  put('get-lists','portfolio_lists.csv',[['bought and sold on','kind','symbol','what was done','price','part of the money %','why'],...F.lines.map(r=>[r[0],F.lists.find(l=>l[0]===r[0])?.[1]||'',...r.slice(1)])]);
}
/* the words over a table that goes on to the right stand only while it does: its width, and what fills it later, decide */
const onward=()=>$$('.wide-t').forEach(t=>{const o=new ResizeObserver(()=>t.previousElementSibling.hidden=t.scrollWidth<=t.clientWidth+1);o.observe(t);o.observe(t.firstElementChild)});
/* ================= the page ================= */
function render(){
  if(list()!=='tm')return younger(list());
  draw('c-strip',()=>strip('c-strip',[...MB,...MY],'Month by month, the list ahead of or behind the Nifty Total Market.'+(B?' In the years before ahead in '+MB.filter(r=>r.x>0).length+' of '+MB.length+' months, worked out.':'')+(OUT.length?' '+OUTS+' '+OUTY+' ahead in '+OUT.filter(r=>r[2]>r[3]).length+' of '+OUT.length+', worked out afterwards;':'')+' live in '+AHEAD+' of '+SEEN.length+' finished months'+(RUN&&LAST[4]!=null?', '+inMonth+' '+(LAST[4]>0?'ahead':'behind')+' so far':'')+'.'));
  [['c-who',who],['c-few',few],['c-turn',turn],['c-others',others],['c-days',days],['c-hold',hold],['t-all',all],['t-str',sectors],['c-size',mix],['c-year',year],['c-falls',falls],['c-oct',october],['c-below',below],['c-years',years],['c-luck',luck],['c-sell',sell],['c-exact',exact],['c-alone',alone]].filter(([id])=>$('#'+id)).forEach(([id,f])=>id[0]==='t'?QUEUE.do($('#'+id),()=>draw(id,f)):draw(id,f));
  /* where the arrow keys start; a picture without figures has no such place */
  [['c-others',()=>F.others.findIndex(r=>r[2]==='y')],['c-year',()=>OLD.length+LIVE.length-1],['c-luck',()=>5],['c-sell',()=>CL.length],['c-size',()=>ML.length-1],['c-exact',()=>F.versions.all.length-1],['c-alone',()=>AL.length-1+(B?B.januaries.length:0)]].forEach(([id,i])=>{if($('#'+id+' svg')||$('#'+id+' input'))try{from(id,i())}catch(e){console.error(id,e)}});
}
/* the tall pictures on a phone: when the line of figures above has left the screen, a touch on a lower share brings it to the upper edge, over the picture; nothing else moves. It goes back when the touched share leaves the screen or something else is touched */
const FAR=['c-who','c-hold'];
const near=h=>{const r=$('.rd',h);if(r)r.style.insetBlockStart=Math.max(0,$('#bar').getBoundingClientRect().bottom)+'px'};
addEventListener('pointerdown',e=>{const h=e.target.closest?.('figure.viz');$$('.rd-far').forEach(q=>q.closest('figure')!==h&&q.classList.remove('rd-far'));if(!h||!phone.matches||!FAR.includes(h.id))return;if($('.rd',h).getBoundingClientRect().top<$('#bar').getBoundingClientRect().bottom||$('.rd-far',h)){$('.rd',h).classList.add('rd-far');near(h)}},{capture:true,passive:true});
addEventListener('scroll',()=>$$('.rd-far').forEach(q=>{const h=q.closest('figure'),c=$('.cur rect',h)?.getBoundingClientRect();if(!c||c.bottom<q.getBoundingClientRect().bottom||c.top>innerHeight)q.classList.remove('rd-far');else near(h)}),{passive:true});
/* a link to a folded answer opens it */
const openIt=()=>{const e=location.hash.length>1&&document.getElementById(decodeURIComponent(location.hash.slice(1))),d=e&&e.closest('details.ask,details.look');if(d)d.open=true};
addEventListener('click',e=>{if(e.target.closest('a[href^="#"]'))setTimeout(openIt)});
addEventListener('hashchange',openIt);
/* come from another page to a part far down, with motion switched off: the browser jumps before the pictures stand, so once they do, to its place again; not on the way back, where the browser knows the place. With motion on the browser glides there and follows what grows on the way; a second jump into that glide ends 370 to 2,300 px past the part (31 December) */
if(calm.matches&&location.hash.length>1&&performance.getEntriesByType('navigation')[0]?.type==='navigate')addEventListener('load',()=>setTimeout(()=>document.getElementById(decodeURIComponent(location.hash.slice(1)))?.scrollIntoView({behavior:'instant'}),80));
{const l=listFirst();if(l!=='tm')pick(l)}
const fold=folds();fold();onward();QUEUE.do($('#t-months'),()=>draw('t-months',tables));draw('get-months',files);render();header();
choose(render);
phone.addEventListener('change',()=>{fold();render()});document.fonts.ready.then(()=>{$('#c-strip')?._paint?.()});
slimBar();tabs();openIt();
/* on the narrowest phones the three results do not fit above the tabs: there the tabs come in when the results have passed them */
const tiny=matchMedia('(max-width:22.4em)'),wait=()=>{const c=$('.only-tm .cards');document.documentElement.classList.toggle('tabs-wait',tiny.matches&&!!c&&c.getBoundingClientRect().bottom>innerHeight-64)};
addEventListener('scroll',wait,{passive:true});addEventListener('resize',wait);wait();
