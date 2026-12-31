/* ================= the market ================= */
function market(v,k,L){
  const gap=v.gap,near=-D.index.below_record_pct<=5,on=v.late?longDay(v.asOf):null;
  good(v);usual(v,on);lift(k,L);ways(v,L);pe(v);
  const q=D.foreign,crore=n=>`\u20B9${(Math.round(n/100)*100).toLocaleString('en-IN')}\u00a0Cr`,bought=`\u20B9${(Math.round(q.december_crore/100)*100).toLocaleString('en-IN')}\u00a0Cr`;
  put('flow',`From 1 to 24\u00a0December foreign investors bought Indian shares worth <b>${bought}</b>, net, counted by trading day; ${crore(D.foreignNew.december_new_share_sales_crore)} of it was new share sales. From January to November they sold <b>\u20B9${(-q.january_to_november_crore/1e5).toFixed(2)} lakh\u00a0Cr</b>, net, although November was their largest buying month since 2016. ${D.noguide}`);
  put('flowShort',`${bought} bought in December, net.`);
  hang(v,k,L,near);
}
/* ---------- the question asked most opens this part ---------- */
function good(v){
  /* how a year went after a fall of this size: the words follow the size of the fall on show */
  const f=v.four_==null?0:-v.four_,A=D.fix.after,big=(n,t)=>`Since 2000, a year after a fall of ${n}% or more in four trading days the Nifty 500 was higher ${t}; after any day, ${A.any}. Such falls came in clusters, so this is no guide.`;
  put('after',f>=7?big(7,A.seven):f>=5?big(5,A.five):D.after);
  const I=D.invest,Rs=v.gap?D.fix.invest_23_dec:I.rs_1_lakh_a_year_for_26_years_became_lakh,IN=26,N3=[['Worst day',I.worst_day_pct_a_year,Rs.worst_day],['A little monthly',+/every month earned (\d+\.\d)%/.exec(D.investSay)[1],Rs.monthly],['Best day',I.best_day_pct_a_year,Rs.best_day]],lk=q=>`\u20B9${Math.round(q)} lakh`;
  put('investOne',`\u20B91 lakh a year in the Nifty 500 since 2000, <b>\u20B9${IN} lakh in all</b>, became \u20B9${Math.round(Rs.worst_day)} to ${lk(Rs.best_day)}, by the day picked each year.`);
  put('investOut',`${v.gap?'The sums are counted to 23\u00a0Dec, because the last close is missing. ':''}This is the Nifty 500, not the list: the ${MKT} began in October 2021. One long rise lies behind all of it; dividends, costs and tax are left out. Nobody can hit either end ${IN} times. It shows what the day was worth, not what comes next.`);
  frame($('#c-invest'),{label:`\u20B91 lakh a year for ${IN} years, \u20B9${IN} lakh put in. `+N3.map(r=>`${r[0]}: ${v.gap?'':r[1]+'% a year, '}became ${lk(r[2])}`).join('; '),
    draw(w,g){const sm=w<560,W=w-2*g,x=q=>g+q/285*(W-(sm?26:36)),y=74,h=sm?142:150;let s=H(sm?0:g,sm?w:w-g,y,'base');
      s+=`<rect x="${x(0)}" y="${y-7}" width="${(x(IN)-x(0)).toFixed(1)}" height="14" style="fill:var(--ink2)"/>`+T(x(0),y-34,'put in','')+T(x(0),y-15,lk(IN),'v num');
      s+=`<rect x="${x(N3[0][2]).toFixed(1)}" y="${y-7}" width="${(x(N3[2][2])-x(N3[0][2])).toFixed(1)}" height="14" style="fill:var(--mkt);opacity:var(--tint2)"/>`;
      N3.forEach((r,i)=>{const X=x(r[2]),up=i!==1,yr=v.gap?'':`${r[1].toFixed(1)}% a year`,a=i===2?'end':i===0&&sm?'end':'middle',Q=i===2?X+(sm?26:30):i===0&&sm?X+22:X;s+=`<rect x="${(X-2).toFixed(1)}" y="${y-14}" width="4" height="28" rx="1.5" style="fill:var(--mkt)"/>`;
        s+=up?T(Q,y-(yr?53:36),r[0],'n',a)+(yr?T(Q,y-36,yr,'num',a):'')+T(Q,y-19,lk(r[2]),'v num',a):T(X,y+31,lk(r[2]),'v num','middle')+T(X,y+(yr?48:48),r[0],'n','middle')+(yr?T(X,y+65,yr,'num','middle'):'')});
      return{h,svg:s}}});
}
/* ---------- today beside a usual day. The worse side is always on the left, and says so ---------- */
function usual(v,on){
  const Q=D.usual,f=D.fear,lo=D.lows;
  put('usualOne',`${on?`On ${on}`:'Today'} <b>${f1('lows',lo.today)} of the ${lo.of}</b> shares ${on?'were':'are'} at a one-year low, against ${lo.usual} on a usual day: ${on?'':'that comes '}about one day in ten.`);
  put('fear',`The fear index is what traders pay to insure against swings. At ${f.now} it expects the Nifty 50 to end the next month within about <b>${f.range_pct}%</b> of ${on||'today'}, up or down. When it was about this low, that held about 7 times in 10.`);
  put('usualNo',`This describes ${on||'today'} and says nothing about what follows. The fear index gave no warning before past falls.`);
  const NM=[`<span>Middle share of the ${lo.of} below its <span style="white-space:nowrap">one-year</span> high</span>`,'Shares above 200-day average',`New one-year lows, of ${lo.of} shares`,'','The fear index'],fm=(i,x)=>i<2?x+'%':i>2?x.toFixed(1):String(x),
    /* marks stand at the unrounded value where we hold it; the print is rounded */exact=[D.middle,D.above200],A=(i,j,q)=>exact[i]?.[j]??q,worseHigh=i=>i!==1;
  const line=(i,first)=>{const[,a,u,,lw,hi,from]=Q[i],at=q=>{const s=(q-lw)/(hi-lw);return Math.max(1,Math.min(99,8+84*(worseHigh(i)?1-s:s)))},[L,R]=worseHigh(i)?[hi,lw]:[lw,hi],X=at(A(i,0,a)).toFixed(1),U=at(A(i,1,u)).toFixed(1);
    return `<li><p class="un">${NM[i]}<small>since ${from.replace(/([A-Z][a-z]{2})[a-z]*/,'$1')}</small></p><div class="ut num"><b style="--x:${X}%"><span>${first?(on?day(v.asOf):'today')+' ':''}${f1(['mid_below','above200','lows','','fear'][i],fm(i,a))}</span></b><i class="dia" style="left:${X}%"></i><i class="tk" style="left:${U}%"></i><em style="--x:${U}%"><span>${first?'usual ':''}${fm(i,u)}</span></em><small class="lo">${fm(i,L)}</small><small class="hi">${fm(i,R)}</small></div></li>`};
  const group=(t,l,r,a)=>`<div class="ug"><h3>${t}</h3><p class="sides" aria-hidden="true"><span>${ico('left')}${l}</span><span>${r}${ico('right')}</span></p><ul class="us" aria-label="${t}: ${on||'today'} beside a usual day">${a.map((i,j)=>line(i,!j)).join('')}</ul></div>`;
  $('#c-usual').innerHTML=group('Weaker than usual','weaker','stronger',[0,1,2])+group('Calmer than usual','more fear','calmer',[4])+howto(`8 days in 10 lie in the grey bar. Blue mark: ${on||'today'}. Upright line: a usual day. The first line can improve without shares rising, because a high drops out after a year. The middle share\u2019s price is ${un(D.ways12.middle_share_pct)} ${D.ways12.middle_share_pct<0?'lower':'higher'} over 12 months.`);
}
/* ---------- sizes: twin bars, the list beside the market, for the money and for the move ---------- */
function lift(k,L){
  const Z=L.sizes,R=Z.rows,sc=k==='smaller_companies',at=n=>R.find(r=>r.n===n),big=at('Nifty 50'),small=at('250 small'),mic=at('250 micro'),n1=k==='nifty_1000',sum=R.reduce((a,r)=>a+(/small|micro|still/.test(r.n)?r.now||0:0),0),mv=q=>`${q<0?'fell':'rose'} <b>${un(q)}</b>`;
  /* the list's record begins with a close (0% on that day), the young lists' with their first trades */const fromClose=Z.since==='2026-09-30';
  put('liftFrom',fromClose?`Since the close of ${longDay(Z.since)}, where the live record starts`:`Since the list\u2019s first trades, ${longDay(Z.since)}`);
  put('liftOne',`The Nifty 50 ${mv(big.i)} and is ${big.p}% of the market\u2019s money, as the index weighs it; the 250 micro companies ${mv(mic.i)}.`);
  put('liftOwn',sc?'All 20 shares of this list are smaller than these 750 companies, so no size index covers them and only the market\u2019s side is drawn.':
    `<b>${un(n1?sum:D.smallPct[0],0)}</b> of the list\u2019s money is in small companies ${n1?'and below':'and micro companies, which are '+un(D.smallPct[1],0)+' of the market'}. Its own small companies, ${n1?'about a third':'over half'} of its money, ${mv(small.own)}, against ${un(small.i)} for their index. Its micro companies, about ${n1?'a quarter':'a third'}, ${mv(mic.own)} (their index ${sg(mic.i)}) and ${mic.pts<0?'took away':'added'} ${pt(mic.pts)} points.${n1?` Those smaller still, about another third, ${mv(at('smaller still').own)}; no index covers them.`:''}`);
  put('liftSum',sc?'Why the list is not drawn here':'The list\u2019s small and micro companies');
  put('liftYear',`Over a whole year it was the other way round: the 250 micro companies rose most, ${un(D.micro_year,0)}. The moves are exact, on closing prices${sc?'':' and before costs'}${fromClose?' (only the list\u2019s first day, 1\u00a0October, is estimated)':''}${sc?'':'; under three months is too short to call it skill'}.`);
  const name=r=>cap(r.n),one=r=>{if(!r.one)return null;const[n,held]=r.one.split(', held ');return{n:L.h.find(h=>h.n===n)?.z||n,held:held&&held.replace('1 December','1 Dec')}};
  frame($('#c-lift'),{label:`Company sizes: share of the money, and the move since ${day(Z.since)}. `+R.map(r=>`${name(r)}: the market ${r.m==null?NA:un(r.m)}, moved ${r.i==null?NA:sg(r.i)}${sc?'':`; the list ${un(r.now)}, its own shares ${r.own==null?NA:sg(r.own)}`}`).join('. ')+'.',
    cap:sc?'blue: the 750 larger companies, by NSE\u2019s size indices.':'orange: the list. Blue: the market, by NSE\u2019s size indices. Where the list holds one share, that share is named: one share is not a size group.',
    table:{head:['Company size','Market\u2019s money','Its index','List\u2019s money','List\u2019s own shares','Shares held'],rows:R.map(r=>[name(r),un(r.m),sg(r.i),r.now==null?NA:un(r.now),r.own==null?NA:sg(r.own),r.c==null?NA:String(r.c)])},
    draw(w,g){const sm=w<560,W=w-2*g,nw=sm?0:Math.min(190,W*.24),gap=sm?14:44,aw=(W-nw-gap)*(sm?.44:.48),a0=g+nw,b0=a0+aw+gap,b1=w-g,bh=sm?13:16,bg=3,twin=sc?1:2,rh=(sm?24:0)+twin*bh+(twin-1)*bg+(sm?15:22),t=sm?28:32,M=Math.max(...R.map(r=>Math.max(r.m||0,r.now||0))),xm=q=>q/M*(aw-(sm?40:50));
      const lo=Math.min(0,...R.map(r=>Math.min(r.i??0,r.one?0:r.own??0))),hi=Math.max(...R.map(r=>Math.max(r.i??0,r.one?0:r.own??0))),pl=lo<0?(sm?46:52):0,u=(b1-b0-pl-(sm?50:58))/(hi-lo),z=b0+pl-lo*u,fs=`style="font-size:${sm?14:15}px"`;let s='';
      s+=T(a0,14,'of the money')+T(b0,14,'move since '+day(Z.since));
      R.forEach((r,i)=>{const y0=t+i*rh,y=y0+(sm?22:0);
        s+=H(sm?0:g,sm?w:w-g,y0-(sm?6:9))+T(g,sm?y0+13:y+(twin*bh+(twin-1)*bg)/2+(r.c==null?5:-3),name(r),'n','start','style="font-size:16px;font-weight:600"');
        if(r.c!=null)s+=sm?T(w-g,y0+13,r.c?`${r.c} of the 20`:'none of the 20','num','end'):T(g,y+(twin*bh+(twin-1)*bg)/2+15,r.c?`${r.c} of the 20`:'none of the 20','num');
        const pair=(j,m,mvv,c,ct,single,whole)=>{const Y=y+j*(bh+bg),B=Y+bh-2,tx=`style="font-size:${sm?14:15}px;font-weight:650;fill:${ct}"`;
          if(m)s+=`<rect x="${a0.toFixed(1)}" y="${Y.toFixed(1)}" width="${Math.max(1.5,xm(m)).toFixed(1)}" height="${bh}" style="fill:${c}"/>`;
          s+=T(a0+(m?xm(m)+6:0),B,m==null?'no index':whole!=null?whole+'%':m?un(m,0):'0%','num','start',tx);
          if(single)s+=T(b0,B,`${single.n} ${sg(mvv)}${single.held?(sm?', ':' ')+'since 1 Dec':''}`,'num','start',tx);
          else if(mvv!=null){const X=mvv*u;s+=`<rect x="${(X<0?z+X:z).toFixed(1)}" y="${Y.toFixed(1)}" width="${Math.max(1.5,Math.abs(X)).toFixed(1)}" height="${bh}" style="fill:${c}"/>`+T(X<0?z+X-6:z+X+6,B,sg(mvv),'num',X<0?'end':'start',tx)}
          if(!single)s+=VL(z,Y-1.5,Y+bh+1.5,'stroke:var(--ink);stroke-width:1.25')};
        let j=0;if(!sc)pair(j++,r.now,r.own,'var(--yours)','var(--yours-t)',r.own==null?null:one(r));
        pair(j,r.m,r.i,'var(--mkt)','var(--mkt-t)',null,r.p)});
      return{h:t+R.length*rh-(sm?6:10),svg:s}}});
}
function ways(v,L){
  const gap=v.gap,a=L.ways,b=D.ways12,A=x=>gap?NA:x,W=[[MKT,A(f1('mkt_since',sg(a.index_pct))),A(sg(b.index_pct))],['The average share',sg(a.average_share_pct),sg(b.average_share_pct)],['The middle share',sg(a.middle_share_pct),sg(b.middle_share_pct)],['Shares that beat the index',A(a.beat_the_index_pct+'%'),A(b.beat_the_index_pct+'%')]];
  put('waysHead',gap?'What the usual share did':'The index is not the usual share');
  put('waysOne',gap?'':`Since ${longDay(a.since)} <b>${a.beat_the_index} of its ${a.of} shares</b> did better than the index.`);
  $('#c-ways').innerHTML=`<table class="ways num"><thead><tr><td></td><th scope="col">${a.column_heading.replace(/ (\d)/,' $1').replace(/(\d) /,'$1\u00a0')}</th><th scope="col">12\u00a0months</th></tr></thead><tbody>${W.map(r=>`<tr><th scope="row">${r[0]}</th><td>${r[1]}</td><td>${r[2]}</td></tr>`).join('')}</tbody></table>
    ${capt(`half of the shares did better than the middle one, half worse.${gap?` ${NA}: the index\u2019s close is missing.`:''}`)}`;
}
/* ---------- price against profit: said once, here ---------- */
function pe(v){
  const gap=v.gap,P=gap?D.pe.slice(0,-1):D.pe,pn=P.length,E=D.pev,[,now,use,,lo8,hi8]=D.usual.find(r=>/^Price/.test(r[0]));
  put('peShort',gap?`Today ${NA}; usual ${use}.`:`${now} times; usual ${use}.`);
  put('peSay',gap?'Today\u2019s figure needs the index\u2019s close, which is missing.':`The ${MKT} costs <b>${f1('pe',now)} times</b> its yearly profit; the usual figure is ${use}. It was lower than ${v.late?'this':'now'} on ${E.lower_on_pct_of_days}% of days since October 2021. The index began then, so nothing earlier can be compared: this covers just over five years. Below usual is not the same as cheap.`);
  frame($('#c-pe'),{n:pn,read:'Read the chart week by week',label:`Price of the ${MKT} in times of its yearly profit, weekly since October 2021. Now ${gap?'missing':now}, usually ${use}; 8 days in 10 between ${lo8} and ${hi8}. Lowest ${E.lowest}, highest ${E.highest}.`,
    tip:i=>({h:day(P[i][0],{y:1}),r:[['var(--mkt)',P[i][1].toFixed(1),'times profit','thin']]}),cap:`8 days in 10 lie in the grey band, ${lo8} to ${hi8}.`,
    table:{head:['Week to','Times a year\u2019s profit'],rows:P.map(r=>[day(r[0],{y:1}),r[1].toFixed(1)]).reverse()},
    draw(w,g){const sm=w<480,h=sm?230:220,l=sm?g+24:28,r=sm?g+48:56,t=10,b=24,lo=18,hi=31,x=i=>l+(w-l-r)*i/(pn-1),y=q=>t+(h-t-b)*(hi-q)/(hi-lo);let s=`<rect x="${l}" y="${y(hi8).toFixed(1)}" width="${w-l-(sm?0:r)}" height="${(y(lo8)-y(hi8)).toFixed(1)}" style="fill:var(--ink);opacity:.1"/>`;
      for(let q=20;q<=30;q+=5)s+=sm?H(0,w,y(q))+T(g,y(q)-4,q,'num','start',`style="${HALO(3)}"`):H(l,w-r,y(q))+T(l-8,y(q)+5,q,'num','end');
      s+=`<line x1="${l}" x2="${w-r}" y1="${y(use).toFixed(1)}" y2="${y(use).toFixed(1)}" style="stroke:var(--ink);stroke-width:1.5"/>`;
      const A=P.map((q,i)=>[x(i),y(q[1])]);s+=`<path d="${pathOf(A)}" style="fill:none;stroke:var(--mkt);stroke-width:2.5;stroke-linejoin:round"/>`+(gap?'':tip(...A.at(-1),'var(--mkt)'));
      const yn=Math.max(y(now)+8,y(use)+20);s+=T(w-r+9,y(use)+3,'usual','n')+(gap?'':T(w-r+9,yn,v.late?day(v.asOf):'now','v'));
      P.forEach((q,i)=>{if(i&&q[0].slice(0,4)!==P[i-1][0].slice(0,4))s+=T(x(i),h-4,sm?'\u2019'+q[0].slice(2,4):q[0].slice(0,4),'num','middle')});
      s+='<g class="cur"></g>';return{h,svg:s,x,top:t,bot:h-b,cur:i=>VL(x(i),t,h-b)+tip(x(i),y(P[i][1]),'var(--mkt)')}}});
}

/* ---------- one depth scale: the shares hang from their own highs; below them the rule's own fall hangs on the same scale ---------- */
const rowOf=(q,per)=>q===0?-1:Math.ceil(q*per/5-1e-9)-1;/* row 0 is just under the high; a share standing exactly on a line hangs above it */
const heap=(A,per)=>A.reduce((m,q)=>{const r=rowOf(q,per);m[r]=(m[r]||0)+1;return m},{});
/* k: pixels for one point of fall. On the phone the rows are one point each and the dots stand wider apart than they are deep, so that the shares and the fall each fill about a screen */
function depthScale(w,L){
  const wide=w>=1000,sm=w<560,g=sm?16:0,per=wide||!sm?3:5,step=5/per,cols=Math.max(3,...Object.values(heap(L.h.map(h=>-h.hi),per))),heapM=heap(D.depth,per),mk=Math.max(...Object.values(heapM));
  const nameW=wide?128:sm?56:36,right=wide?64:sm?30:44,fit=(w-2*g-nameW-right)/(cols+mk),k=sm?10.4:wide?Math.min(24,(w-2*g-nameW-right)/42)/2.5:Math.min(24,fit)/step,p=wide?Math.min(k*step,fit):Math.min(24,fit);
  return{p,per,step,k,cols,g,sm,x0:g+cols*p+nameW,wide,heap:heapM};
}
const BANDS=[['at its high',0,0],['under 5%',0,5],['5 to 10%',5,10],['10 to 20%',10,20],['20 to 30%',20,30],['30 to 40%',30,40],['40 to 50%',40,50],['50 to 60%',50,60],['60% or more',60,65]];
function hang(v,k,L,near){
  const Q=D.dots.v,gap=v.gap,cnt=[...D.dots.rows].reverse().map(r=>r[1]),low=L.h.filter(h=>h.hi<=-20).length,B=D.bargain;
  put('dotHead',gap?'More than half the shares are 20% or more below their highs.':near?'The index is near its record. Most shares are not.':`The index is ${un(D.index.below_record_pct,0)} below its record. The usual share is further down.`);
  put('dotOne',`Of ${Q.measured} ${MKT} shares, <b>${Q.down_20_or_more}</b> are 20% or more below their one-year high; on a usual day nearly half are.`);
  put('dotList',`${gap?`The ${MKT}\u2019s close of ${day(v.asOf)} is missing. `:`The ${MKT} closed at ${Math.round(D.index.close).toLocaleString('en-IN')}, ${un(D.index.below_record_pct)} below its record. `}${low?`Of the list\u2019s 20, <b>${num(low)} ${low>1?'are':'is'}</b> 20% or more down. The rule buys only within 20% of the high, so most hang near the top. That is mostly by design and no sign of skill.`:'<b>None of the list\u2019s 20</b> is 20% or more down. That is mostly by design and no sign of skill: the rule buys only within 20% of the high.'}`);
  put('bargain',`<span class="wide">Not by itself. </span>Since 2010, <b>${Math.round(B.far_fell_30_pct)} of every 100</b> Nifty 500 shares that were 40% or more below their high lost another 30% within a year. Of shares near their high, about ${Math.round(B.near_fell_30_pct)} did. The chance of a 30% gain was the same for both: about one in three. It did not hold in 2007 and 2008: just before the great crash, shares near their highs fell more often.`);
  put('again',`A recovered index is not recovered shares. When the Nifty 500 is back at an old high, usually only <b>${D.again.usual_of_100} shares in 100</b> are (${D.again.eight_in_ten.join(' to ')}, 8 times in 10). In May 2014, back at the peak of 2008, it was ${D.again.in_may_2014_of_100}. ${gap?'':`A gap this wide between the market and its middle share came on about 1 day in ${Q.gap_one_day_in} since October 2021; in the Nifty 500 since 2010 on about 1 day in ${D.gap500}. `}How many shares are far below their highs does not tell you where the index goes next.`);
  const own=[...L.h].sort((a,b)=>b.hi-a.hi);
  frame($('#c-dots'),{n:20,near:true,read:'Read the list\u2019s 20 shares one by one',rest:{h:'How far each share is below its own one-year high',r:[]},
    label:`Each dot is one share, hung by how far it is below its own one-year high. ${MKT}: ${BANDS.map((b,i)=>`${b[0]} ${cnt[i]}`).join('; ')}. The list: ${own.map(h=>`${h.z} ${un(h.hi,0)}`).join('; ')}.`,
    tip:i=>({h:own[i].n,r:[['var(--yours)',own[i].hi===0?'at its high':un(own[i].hi),own[i].hi===0?'':'below its high','sq']]}),
    how:'one dot is one share. The further down it hangs, the further it is below its own one-year high. Each number counts the shares between two lines.',
    table:{head:['Below its one-year high','Shares of the '+MKT,'The list\u2019s shares'],rows:BANDS.map((b,i)=>[b[0],String(cnt[i]),own.filter(h=>i===0?h.hi===0:-h.hi>0&&-h.hi>=b[1]&&-h.hi<(i===8?1e3:b[2])).map(h=>h.z).join(', ')||NA])},
    draw(w){
      const S=depthScale(w,L),{p,k:kk,step:st,per,x0,wide,sm,g,cols,heap:M}=S,r=Math.min(p,kk*st)/2-Math.max(.6,p*.06),rh=kk*st,y0=wide?p+34:sm?rh+44:p+26,y=q=>y0+q*kk,h=y(62.5)+12;let s='';Object.assign($('#c-dots').dataset,{per,k:kk});
      /* the ruler: the same steps run on into the fall below */
      for(let q=10;q<=60;q+=10)if(q!==20)s+=`<line x1="${wide?0:sm?0:x0-6}" x2="${w}" y1="${y(q).toFixed(1)}" y2="${y(q).toFixed(1)}" class="grid"/>`+(wide?T(-14,y(q)+5,`\u2212${q}%`,'num','end'):T(x0-7,y(q)+(sm?-3:4),`\u2212${q}%`,'num','end'));
      s+=H(0,w,y0,'base');
      const c=(x,yy,f)=>`<circle cx="${x.toFixed(1)}" cy="${yy.toFixed(1)}" r="${r.toFixed(1)}" style="${f}"/>`,cyOf=j=>j<0?y0-rh/2-2:y((j+.5)*st),end=j=>x0+(M[j]||0)*p;
      /* every share in its own row: the ragged edge is the data */
      Object.keys(M).map(Number).sort((a,b)=>a-b).forEach(j=>{for(let q=0;q<M[j];q++)s+=c(x0+(q+.5)*p,cyOf(j),j*st>=20-1e-9?'fill:var(--mkt)':'fill:var(--mktl)')});
      s+=T(end(-1)+7,wide?cyOf(-1)+5:y0-4,cnt[0],'v num')+T(end(-1)+(wide?34:28),wide?cyOf(-1)+5:y0-4,wide?'at their high':'at their high');
      [[0,cnt[1]+cnt[2]],...cnt.slice(3).map((n,i)=>[(i+1)*10,n])].forEach(([q,n])=>s+=T(w-g,y(q===60?61.25:q+5)+5,n,'v num','end'));
      /* the list's 20, each at its own depth */
      const fill={},pts=[];own.forEach(q=>{const rw=rowOf(-q.hi,per),i=fill[rw]=(fill[rw]??-1)+1,cx=g+(i+.5)*p,cy=cyOf(rw);pts.push([cx,cy]);s+=ring(q.s,cx,cy,r+(sm?1.6:2.6))+c(cx,cy,'fill:var(--yours)')});
      own.forEach((q,i)=>{const same=own.filter((o,j)=>Math.abs(pts[j][1]-pts[i][1])<1);if(wide&&-q.hi>=10&&same.at(-1)===q&&same.length<3)s+=T(pts[i][0]+r+7,pts[i][1]+5,same.map(o=>o.z).join(', '),'n','start')});
      const hy=y0-rh-(wide?14:sm?16:9);s+=T(g,hy,wide?'The list\u2019s 20':'The list','v','start','style="fill:var(--yours-t)"')+T(x0,hy,wide?`${Q.measured} shares of the ${MKT}`:`${Q.measured} of the ${Q.of}`,'v','start','style="fill:var(--mkt-t)"');
      /* the selling line runs across both */
      for(const [a,b] of wide?[[-10,w]]:[[0,x0-(sm?50:43)],[x0-3,w]])s+=`<line x1="${a}" x2="${b}" y1="${y(20).toFixed(1)}" y2="${y(20).toFixed(1)}" style="stroke:var(--ink);stroke-width:2;stroke-dasharray:${wide?'7 5':'5 3.5'}"/>`;
      if(wide)s+=T(-14,y(20)+5,'\u221220%','v num','end','style="font-size:14px"')+T(w,y(20)-8,'Below this line, at the check, the rule sells a share.','n','end');
      else s+=T(x0-7,y(20)+5,'\u221220%','v num','end','style="font-size:14px"')+T(w-g,y(20)-6,w<360?'Below: sold':'Below: sold at the check','n','end',`style="${HALO()}"`);
      /* the index itself: a diamond, never a dot. On the phone it stands on the ruler between the two groups */
      if(!gap){const q=-D.index.below_record_pct,ix=sm?x0-10:Math.max(end(rowOf(q,per)),end(rowOf(q,per)-1),end(rowOf(q,per)+1))+(wide?24:9),iy=y(q),z=wide?7:5.5;
        s+=`<rect x="${(ix-z).toFixed(1)}" y="${(iy-z).toFixed(1)}" width="${2*z}" height="${2*z}" transform="rotate(45 ${ix.toFixed(1)} ${iy.toFixed(1)})" style="fill:var(--ink)"/>`+(wide?T(ix+17,iy+5,'the index','n'):sm?T(ix-11,iy+5,'index','n','end',`style="${HALO(3)}"`):'')}
      s+='<g class="cur"></g>';
      return{h,svg:s,pts,top:0,bot:h,S,y,end,cur:i=>`<circle cx="${pts[i][0].toFixed(1)}" cy="${pts[i][1].toFixed(1)}" r="${(r+3).toFixed(1)}" style="fill:none;stroke:var(--ink);stroke-width:2.5"/>`}},
    painted(svg,g){const b=$('#bargain'),box=svg.parentNode;b.classList.toggle('in',g.S.wide);if(g.S.wide){b.style.left=(g.end(g.S.per*8)+40)+'px';b.style.top=(box.offsetTop+g.y(40)+16)+'px'}else b.style.left=b.style.top=''}});
}
