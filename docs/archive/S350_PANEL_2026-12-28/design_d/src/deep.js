/* ================= the fall: the pale page hangs into the dark in the shape of the drawdown, on the scale of the dots above ================= */
const mY=s=>MON[+s.slice(5,7)-1]+' '+s.slice(0,4);
function fall(v,k,L){
  const tm=k==='total_market',gap=v.gap,P=D.deepv,low=P.replay_low,X0=P.live_low;
  put('fallTag',`The rules from January 2027${tm?'':' for the Total Market list'}, on past prices. The page itself hangs as far as the rule had fallen, on the same scale as the dots.`);
  const rs=n=>'\u20B9'+n.toLocaleString('en-IN'),R=D.rupees;
  /* weekly, worked out, to the end of September with the lowest day put in; from 30 September the list's own live record */
  const cut='2026-09-30',Z=[];
  D.deep.filter(r=>r[0]<cut).forEach(r=>Z.push([r[0],r[1],null,r[2]]));
  Z.push([low.date,low.pct,null,P.index_below_its_own_record_that_day_pct]);Z.sort((a,b)=>a[0]<b[0]?-1:1);
  D.deepLive.forEach(r=>Z.push([r[0],null,r[1],r[2]]));if(gap)Z.at(-1)[3]=null;
  const n=Z.length,t0=+dt(Z[0][0]),t1=+dt(Z[n-1][0]),lowI=Z.findIndex(r=>r[0]===low.date);
  frame($('#c-fall'),{n,read:'Read the chart week by week',
    label:`How far below its high each was, weekly since December 2021. The Total Market list\u2019s rule, worked out on past prices, was ${un(low.pct,0)} below its high on ${day(low.date,{y:1})}. From 30 September 2026 it is the live record, at worst ${un(X0.pct)} below its high. The ${MKT} was at worst ${un(P.index_worst_below_its_record.pct,0)} below its record.`,
    tip:i=>({h:day(Z[i][0],{y:1}),r:[Z[i][1]!=null?['var(--yours)',sg(Z[i][1]),'The rule, worked out','dash']:['var(--yours)',sg(Z[i][2]),tm?'The list, live':'Total Market list, live'],['var(--mkt)',sg(Z[i][3]),'The market','thin']]}),
    how:'the edge of the page is the rule. It hangs lower the further it had fallen from its high.',
    table:{head:['Day','The rule, worked out',tm?'The list, live':'Total Market list, live',MKT],rows:Z.map(r=>[day(r[0],{y:1}),sg(r[1]),sg(r[2]),sg(r[3])]).reverse()},
    draw(w){const S=depthScale($('#c-dots').clientWidth||w,L),sm=!S.wide,g=S.g,kk=S.k,b=30,h=40*kk+b,y=q=>-q*kk,xs=s=>(+dt(s)-t0)/(t1-t0)*w,x=i=>xs(Z[i][0]);let s='';
      [10,20,30,40].forEach(q=>{s+=`<line x1="0" x2="${w}" y1="${y(-q).toFixed(1)}" y2="${y(-q).toFixed(1)}" style="stroke:rgb(234 245 243/.2)"/>`});
      const A=Z.map((q,i)=>[x(i),y(q[1]??q[2])]),nr=Z.findIndex(q=>q[1]==null),M=pathOf(Z.map((q,i)=>[x(i),y(q[3])]).filter((p,i)=>Z[i][3]!=null));
      s+=`<path d="${M}" style="fill:none;stroke:#3FA3C8;stroke-width:2;stroke-linejoin:round"/>`;
      const area=`M0 -2L${A.map(p=>p[0].toFixed(1)+' '+p[1].toFixed(1)).join('L')}L${w} -2Z`;
      s+=`<path d="${area}" style="fill:var(--z3)"/><clipPath id="hang"><path d="${area}"/></clipPath><path clip-path="url(#hang)" d="${M}" style="fill:none;stroke:var(--mk3);stroke-width:2;stroke-linejoin:round"/>`;
      s+=`<path d="${pathOf(A.slice(0,nr))}" style="fill:none;stroke:#E08C0A;stroke-width:${sm?2.25:3.5};stroke-dasharray:${sm?'4 3':'8 5'};stroke-linejoin:round"/><path d="${pathOf(A.slice(nr))}" style="fill:none;stroke:#E08C0A;stroke-width:${sm?3:4.5};stroke-linejoin:round;stroke-linecap:round"/>`;
      if(!sm)[10,20,30,40].forEach(q=>{s+=T(-14,y(-q)+5,`\u2212${q}%`,'num','end')});else [10,20,30].forEach(q=>{s+=T(xs(w<310?'2024-06-20':'2024-03-10'),y(-q)-4,`\u2212${q}%`,'num','middle')});
      for(let yr=2022;yr<=2026;yr++)s+=T(xs(yr+'-01-01'),h-8,sm?'\u2019'+String(yr).slice(2):yr,'num',yr===2022?'start':'middle',yr===2022&&g?`dx="${g}"`:'');
      const lx=x(lowI),ly=y(low.pct);
      s+=`<g class="note">`+T(lx-(sm?2:0),ly+(sm?17:24),sm?`${un(low.pct,0)} down`:`${un(low.pct,0)} down, on ${day(low.date,{y:1})}`,'v',sm?'middle':'middle',`style="font-size:${sm?15:17}px"`);
      /* the fall in rupees, said inside the fall */
      const L3=sm?['At the worst point,','\u20B91 lakh would have',`been about ${rs(R.list_rs)}.`]:['At the worst point,',`\u20B91 lakh would have been about ${rs(R.list_rs)}.`],fz=sm?16:Math.min(42,w/29);
      L3.forEach((t,q)=>s+=T(g,sm?y(-30)+22+q*20:y(-30)+(q?.31*10*kk+fz*.82:.24*10*kk),t,'v','start',`style="font-size:${sm?fz:q?fz.toFixed(1):20}px;${q&&!sm?'font-weight:680;font-stretch:88%;letter-spacing:-.01em;':''}paint-order:stroke;stroke:var(--z4);stroke-width:7px;stroke-linejoin:round"`));
      const vx=xs(cut);s+=VL(vx,0,y(sm?-25:-19),`stroke:#EAF5F3;stroke-width:1.5`)+(sm?T(w-5,y(-25)+16,'live','v','end','style="font-size:15px"'):T(w,y(-19)+20,'Live record,','v','end','style="font-size:15px"')+T(w,y(-19)+38,'from 30 Sep','','end'));
      s+=`<text x="${xs('2025-09-19').toFixed(1)}" y="${y(sm?-15.5:-13.2).toFixed(1)}" text-anchor="middle" style="fill:var(--in3);font-size:${sm?14:16}px;font-weight:600">${sm?'the rule':'The rule, worked out'}</text>`;
      s+=`<text x="${xs(sm?'2025-07-01':'2025-08-01').toFixed(1)}" y="${y(sm?-1.9:-1.6).toFixed(1)}" text-anchor="middle" style="fill:var(--mk3);font-size:${sm?14:15}px;font-weight:600">The market</text></g>`;
      s+='<g class="cur"></g>';
      return{h,svg:s,x,top:0,bot:h-b,cur:i=>`<line x1="${x(i)}" x2="${x(i)}" y1="0" y2="${h-b}" style="stroke:#EAF5F3;stroke-width:1;mix-blend-mode:difference"/>`+[[Z[i][1]??Z[i][2],'#E08C0A'],[Z[i][3],'#3FA3C8']].filter(q=>q[0]!=null).map(q=>`<rect x="${(x(i)-3).toFixed(1)}" y="${(y(q[0])-8).toFixed(1)}" width="6" height="16" rx="2" style="fill:${q[1]};stroke:#052E35;stroke-width:2;paint-order:stroke"/>`).join('')}}});
  put('fallOne',`Between July 2024 and March 2026 ${tm?'this rule':'the <b>Total Market list\u2019s</b> rule'}, run on past prices, lost <b>${D.falls.since_october_2021_pct}%</b>. The ${MKT} lost ${-R.index_fall_pct}% over the same days.`);
  put('fallMore',`In the index \u20B91 lakh would have been about ${rs(R.index_rs)} that day. To get back, the rule had to rise ${R.rise_needed_to_get_back_pct}%. It was back only at the end of ${mY(D.back_on)}; next time it may not be.${tm?'':' It is not the list you chose; we hold no such picture for that one.'}`);
  sure('sure10',`It was worked out afterwards, so it knew how things ended. Bought on other days of the month, the same rule fell 28% to 38%. Shares that cannot be sold can make it worse. It starts in 2021 and never met a year like 2008: on older prices, since July 1999 and with the shares of the Nifty\u00a0500, the rule fell ${D.falls.since_july_1999_pct}% at worst.`);
  const Y=R.part_of_all_savings_lost,part=[25,50,100];
  put('save','What that fall would have taken from all of a person\u2019s savings, if the rest had stayed level. It is arithmetic, not a suggestion.');
  frame($('#c-save'),{label:Y.map(r=>`With ${r.in_the_list} of all savings in the list, ${r.lost_pct}% of all savings lost`).join('; '),cap:'the whole bar is all the savings. Dim: the part in the list. Bright: what was lost.',
    draw(w,g){const sm=w<480,l=(sm?80:104)+g,r=(sm?82:92)+g,rh=sm?48:50,b=sm?28:28,h=Y.length*rh+22,W=w-l-r;let s=T(g,13,'in the list')+T(l,13,'all the savings')+T(w-g,13,'of all savings','','end');
      Y.forEach((q,i)=>{const yy=i*rh+24,m=yy+b/2+5;s+=T(g,m,cap(q.in_the_list),'n')+`<rect x="${l}" y="${yy}" width="${W}" height="${b}" rx="3" style="fill:none;stroke:var(--ink2);stroke-width:1.25"/><rect x="${l}" y="${yy}" width="${(W*part[i]/100).toFixed(1)}" height="${b}" rx="3" style="fill:var(--yours);opacity:.32"/><rect x="${l}" y="${yy}" width="${(W*q.lost_pct/100).toFixed(1)}" height="${b}" rx="3" style="fill:var(--yours)"/>`+T(w-g,m,`${q.lost_pct}% <tspan style="font-weight:400;font-size:15px">lost</tspan>`,'v num','end','style="font-size:19px"')});
      return{h,svg:s}}});
}
function longRun(v,k,L){
  const tm=k==='total_market',TM0=tm?'this list\u2019s rule':'the <b>Total Market list\u2019s</b> rule';
  /* one bet: 20 dots, 20 shares */
  const f0=D.fix.bad_month.half_at_least,fq=D.fix.bad_month.quarter_at_most;
  put('betOne',`In half of the ${D.bet.months} months when the Nifty 500 fell 5% or more, at least <b>${f0} of the 20</b> strongest shares fell with it.`);
  put('betMore',`Counted since 1999. In a quarter of those months ${fq} or fewer fell. Any 20 shares did much the same.`);
  frame($('#c-bet'),{label:`In half of the bad months at least ${f0} of the 20 strongest shares fell.`,how:'filled: in half of those months at least this many fell.',draw(w,g){const sm=w<560,c=sm?10:20,p=Math.min((w-2*g)/c,sm?34:24),r=p/2-(sm?3:3);let s='';
    for(let i=0;i<20;i++)s+=`<circle cx="${(g+(i%c+.5)*p).toFixed(1)}" cy="${((Math.floor(i/c)+.5)*p).toFixed(1)}" r="${r.toFixed(1)}" style="fill:${i<f0?'var(--mkt)':'none'};stroke:var(--mkt);stroke-width:2"/>`;
    return{h:p*20/c,svg:s}}});
  /* long waits */
  const w0=D.wv,Z=D.waits,zn=Z.length,mm=s=>MON[+s.slice(5,7)-1].slice(0,3)+' '+s.slice(0,4);
  const m13=/in (\d+) of (\d+) years since (\d+)/.exec(D.lately),m2=/were only about (\d+) point ahead: (.+)\.$/.exec(D.lately);
  put('strongOne',`In <b>${m13[1]} of ${m13[2]} years</b> since ${m13[3]} the 50 strongest beat the Nifty 500; over the last two they were only about ${m2[1]} point ahead.`);
  put('strongTwo',`Both are before costs. Over the two years to November they were ${m2[2]}.`);
  put('waits',`On past prices ${TM0} once trailed the ${MKT} for <b>${w0.months_behind} months</b>, to ${mY(w0.caught_up)}. Tried on the shares of the Nifty 500, the same rule took ${w0.same_rule_in_nifty_500.join(' and ')} months. These are the longest waits since 2010, counted by weeks on past prices; the next one can be longer.`);
  frame($('#c-waits'),{n:zn,read:'Read the chart month by month',label:`How far each was behind its best lead over the Nifty 500, month by month since 2010. The 50 strongest shares were ${-w0.strongest_50_shares.deepest_pct}% behind at worst in 2025; the Total Market list\u2019s rule, worked out since 2021, ${-w0.deepest_pct}% counted by days.`,
    tip:i=>({h:mm(Z[i][0]),r:[...(Z[i][2]==null?[]:[['var(--mkt)',sg(Z[i][2]),'50 strongest','band']]),...(Z[i][1]==null?[]:[['var(--yours)',sg(Z[i][1]),'The rule','dash']])]}),
    how:`0% is the best lead so far, counted at month ends. Counted by days it was ${-w0.deepest_pct}% behind at worst.`,
    table:{head:['Month end','The rule, worked out','The 50 strongest'],rows:Z.map(r=>[mm(r[0]),r[1]==null?NA:sg(r[1]),r[2]==null?NA:sg(r[2])]).reverse()},
    draw(w,g){const sm=w<560,h=sm?300:320,l=sm?g+36:46,t=sm?20:6,b=26,x=i=>l+(w-l-(sm?0:4))*i/(zn-1),y=q=>t+(h-t-b)*(-q)/30;let s='';
      [0,10,20,30].forEach(q=>s+=sm?H(0,w,y(-q),q?'grid':'base')+'':H(l,w,y(-q),q?'grid':'base')+T(l-8,y(-q)+5,q?`\u2212${q}%`:'0%','num','end'));
      const marks=sm?[0,10,20,30].map(q=>T(g,y(-q)-4,q?`\u2212${q}%`:'0%','num','start',`style="${HALO(3)}"`)).join(''):'',S=Z.map((q,i)=>q[2]==null?null:[x(i),y(q[2])]).filter(Boolean),K=Z.map((q,i)=>q[1]==null?null:[x(i),y(q[1])]).filter(Boolean);
      s+=`<path d="M${S[0][0]} ${y(0)}L${S.map(p=>p.map(c=>c.toFixed(1)).join(' ')).join('L')}L${S.at(-1)[0]} ${y(0)}Z" style="fill:var(--mkt);opacity:.28"/><path d="${pathOf(S)}" style="fill:none;stroke:var(--mkt);stroke-width:1.75;stroke-linejoin:round"/><path d="${pathOf(K)}" style="fill:none;stroke:var(--yours);stroke-width:${sm?2.25:3};stroke-dasharray:${sm?'4 3':'7 5'};stroke-linejoin:round"/>`;
      Z.forEach((q,i)=>{const yr=+q[0].slice(0,4);if(q[0].slice(5)==='01'&&yr%(sm?3:2)===0)s+=T(x(i),h-4,sm?'\u2019'+String(yr).slice(2):yr,'num','middle')});
      const li=Z.reduce((m,q,i)=>q[1]!=null&&q[1]<Z[m][1]?i:m,zn-1);
      s+=marks+T(x(li)-(sm?14:22),y(Z[li][1])+4,'The rule, worked out','v','end',`style="${HALO()}"`)+T(x(Z.findIndex(q=>q[0]===(sm?'2016-06':'2018-06'))),y(sm?-19:-14.6),'The 50 strongest','n','middle','style="font-weight:600"')+'<g class="cur"></g>';
      return{h,svg:s,x,top:t,bot:h-b,cur:i=>VL(x(i),t,h-b)+(Z[i][2]==null?'':tip(x(i),y(Z[i][2]),'var(--mkt)'))+(Z[i][1]==null?'':tip(x(i),y(Z[i][1]),'var(--yours)'))}}});
  put('trendShort','After months above the 200-day average, by about 1 point.');
  put('trend',D.trend.replace('%%WHOSE%%',tm?'this list\u2019s':'the Total Market list\u2019s'));
  /* live and worked out, never added; the worked-out result is said, not drawn */
  const R=D.rebuilt,N=D.done,c=tm?N:N[k];
  $('#months').innerHTML=`<div class="months" role="img" aria-label="${c.finished} live months finished and one running, of about ${N.needed} needed">${Array.from({length:N.needed},(_,i)=>`<i class="${i<c.finished?'y':i<c.finished+c.running?'h':''}"></i>`).join('')}</div>`;
  put('recLive',`${cap(num(c.finished))} live month${c.finished>1?'s are':' is'} finished and ${tm||k==='smaller_companies'?'a third':'a second'} is running. It takes years to tell skill from luck.`);
  put('recAfter',`${tm?'You may see this list':'You may see the Total Market list'} shown with a large gain for 2026. Most of it was worked out later, from past prices: ${sg(R.rebuilt_jan_sep_list)} from January to September, against ${sg(R.index_jan_sep)} for the market (Nifty 500, as recorded: ${sg(R.rebuilt_jan_sep_index)}). It has been worked out again since: January to August went from ${sg(R.as_first_published_jan_aug,0)} to ${sg(R.as_restated_jan_aug,0)}. We never add it to the live record.`);
  /* jumpy: losses to the left, gains to the right */
  const J=D.jumpy,inList=tm?`<b>${cap(num(J.jumpy_in_total_market_list))} of this list\u2019s 20</b>`:k==='nifty_1000'?`<b>${cap(num(J.jumpy_in_nifty_1000_list))} of this list\u2019s 20</b>`:'<b>Ten of the 13 shares</b> of this list that can be measured';
  put('jumpyOne',`In a year, <b>${J.jumpy_lost_30_pct} in 100</b> of them lost 30% or more; of the calmest, ${J.calm_lost_30_pct}. A 30% gain was equally likely.`);
  put('jumpyMore',`${inList} are of the jumpiest kind today. Counted since 2010, held for a year. Jumpiest: the fifth of the Nifty 500 with the largest daily swings; calmest, the fifth with the smallest. The jumpiest did double more often: 8 in 100, against 3 or 4.`);
  const JR=[['The jumpiest',J.jumpy_lost_30_pct,J.jumpy_gained_30_pct],['The calmest',J.calm_lost_30_pct,J.calm_gained_30_pct]];
  frame($('#c-jumpy'),{label:JR.map(r=>`${r[0]}: ${r[1]} in 100 lost 30% or more in a year, ${r[2]} in 100 gained 30% or more`).join('; '),cap:'each bar counts shares out of 100.',table:{head:['Shares','Lost 30% or more','Gained 30% or more'],rows:JR.map(r=>[r[0],r[1]+' in 100',r[2]+' in 100'])},draw(w,g){
    const sm=w<560,m=w/2,W=m-g-(sm?32:46),u=W/28,rh=sm?78:84,t=30,b=sm?38:40;let s=T(m-8,14,'lost 30% or more','','end')+T(m+8,14,'gained 30% or more','','start');
    JR.forEach((r,i)=>{const y=t+i*rh+20;s+=T(m-u*28,y-7,r[0],'v','start')+`<rect x="${(m-u*r[1]).toFixed(1)}" y="${y}" width="${(u*r[1]-1.5).toFixed(1)}" height="${b}" rx="2" style="fill:var(--mkt)"/><rect x="${(m+1.5).toFixed(1)}" y="${y}" width="${(u*r[2]-1.5).toFixed(1)}" height="${b}" rx="2" style="fill:none;stroke:var(--mkt);stroke-width:2"/>`
      +T(m-u*r[1]-8,y+b/2+7,r[1],'v num','end',`style="font-size:${sm?18:24}px"`)+T(m+u*r[2]+8,y+b/2+7,r[2],'v num','start',`style="font-size:${sm?18:24}px"`)});
    const h=t+JR.length*rh+4;return{h,svg:s+VL(m,22,h-6,'stroke:var(--ink);stroke-width:1.5')}}});
  beliefs();
  put('cant1',`Nobody can say yet: ${num(c.finished)} finished month${c.finished>1?'s':''}.`);
}
/* four beliefs, all open */
function beliefs(){
  const h=D.halved,m=D.many,t=D.turn,z=D.slice,B=(id,o)=>frame($(id),o);
  put('b1',`<span class="wide">Rarely soon. </span>One in ten was back at its old price within a year. In three years <b>${h.back_3y_pct} in 100</b> were back, and <b>${h.halved_again_3y_pct}</b> had halved again. It depends on the times: ${h.early}% of the falls that began in 2010 to 2015 were made good in three years, ${h.late}% of the later ones.`);
  const hb=(R,mx,u,lw=132)=>(w,g)=>{const rh=34,l=g+(w<340?Math.min(lw,118):lw),x=q=>(w-g-l-46)*q/mx;let s='';R.forEach((r,i)=>{const y=i*rh+2;s+=T(g,y+17,r[0],'n')+`<rect x="${l}" y="${y}" width="${Math.max(2,x(r[1])).toFixed(1)}" height="24" rx="2" style="fill:${r[2]?'none;stroke:var(--mkt);stroke-width:2':'var(--mkt)'}"/>`+T(l+x(r[1])+8,y+18,r[1]+(u||''),'v num')});return{h:R.length*rh+2,svg:s+VL(l,0,R.length*rh-4,'stroke:var(--ink2);stroke-width:1.25')}};
  B('#c-b1',{label:`Of 100 shares that had halved: back within one year ${h.back_1y_pct}, within three ${h.back_3y_pct}, within five ${h.back_5y_pct}; halved again within three years ${h.halved_again_3y_pct}`,cap:'out of every 100 shares that had halved. Open bar: fell by half again.',draw:hb([['Back in 1 year',h.back_1y_pct],['Back in 3 years',h.back_3y_pct],['Back in 5 years',h.back_5y_pct],['Halved again in 3',h.halved_again_3y_pct,1]],50)});
  put('b2',`<span class="wide">About 20 does most of the work. </span><span class="slim">That many</span><span class="wide">It</span> <span class="slim">spread</span><span class="wide">spreads</span> the risk of <b>one company</b>, not the market\u2019s. With one share picked at random you trailed the Nifty 500 by 10 points or more in ${m.one}% of years; with 20, in ${m.twenty}%.`);
  B('#c-b2',{label:`How often you trailed the index by 10 points or more: 1 share ${m.one}%, 5 shares ${m.five}%, 10 shares ${m.ten}%, 20 shares ${m.twenty}%, 50 shares ${m.fifty}%`,cap:'how often a random set of shares trailed the Nifty 500 by 10 points or more in a year, since 2010.',draw:hb([['1 share',m.one],['5 shares',m.five],['10 shares',m.ten],['20 shares',m.twenty],['50 shares',m.fifty]],50,'%',86)});
  put('b3','<span class="wide">Not if you want to hold the strongest: the</span><span class="slim">The</span> top places <b>do not last</b>.');
  const TR=[['Today',20],['A month on',Math.round(t.after_1_month)],['3 months on',Math.round(t.after_3_months)],['A year on',Math.round(t.after_12_months)]];
  B('#c-b3',{label:'Of 20 top-ranked shares, still in the top 20: '+TR.slice(1).map(r=>`${r[0]} ${r[1]}`).join('; '),how:'filled: still in the top 20. The average since December 2021.',draw(w,g){const l=g+(w<340?82:96),p=Math.min((w-g-l-34)/20,19),r=p/2-1.3,rh=34;let s='';TR.forEach((q,i)=>{const y=i*rh+15;s+=T(g,y+5,q[0],'n');for(let j=0;j<20;j++)s+=`<circle cx="${(l+(j+.5)*p).toFixed(1)}" cy="${y}" r="${(j<q[1]?r:r-.7).toFixed(1)}" style="${j<q[1]?'fill:var(--mkt)':'fill:none;stroke:var(--mkt);stroke-width:1.4;opacity:.6'}"/>`;s+=T(l+20*p+9,y+6,q[1],'v num')});return{h:TR.length*rh,svg:s}}});
  const ix=z.shares_crore_now/z.shares_crore_then;
  put('b4',`<span class="wide">Look at the number of shares first. </span>Vodafone Idea is worth ${z.value_times} times what it was in December 2018, yet one share went from \u20B9${Math.round(z.price_then)} to <b>\u20B9${Math.round(z.price_now)}</b>. The company is now cut into about ${Math.round(ix)} times as many slices.`);
  B('#c-b4',{label:`Vodafone Idea had ${z.shares_crore_then} crore shares in December 2018 and has ${z.shares_crore_now.toLocaleString('en-IN')} crore now`,cap:'one square is 874 crore shares.',draw(w,e){const l=e+60,g=4,a=Math.min(34,(w-e-l-6*g)/7),yy=[4,4+a+22];let s='';const sq=(x,y,f)=>`<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${(a*f).toFixed(1)}" height="${a.toFixed(1)}" rx="2" style="fill:var(--mkt)"/>`;
      s+=T(e,yy[0]+a/2+5,'2018','n')+sq(l,yy[0],1)+T(l+a+10,yy[0]+a/2+6,`${z.shares_crore_then} crore`,'v num');
      s+=T(e,yy[1]+a/2+5,'Now','n');for(let i=0;i<Math.ceil(ix);i++)s+=sq(l+(i%7)*(a+g),yy[1]+Math.floor(i/7)*(a+g),Math.min(1,ix-i));
      const lx=l+(Math.ceil(ix)%7)*(a+g),y2=yy[1]+(a+g);s+=T(l,y2+a+22,`${z.shares_crore_now.toLocaleString('en-IN')} crore`,'v num');
      return{h:y2+a+28,svg:s}}});
}
function ages(v){
  const R=[['Prices, the list, the index',`Close of ${day(v.asOf,{wd:1,y:1})}${v.late?`, ${num(v.late)} trading days late`:''}${v.ex?` (example); real prices to ${day(D.as_of,{y:1})}`:''}`],['The 20 shares of each list','Bought or kept on 1\u00a0Dec 2026'],['Company profits','Quarter to 30\u00a0Sep 2026'],['Results dates','As announced by 28\u00a0Dec 2026'],['Foreign money','By trading day, to 24\u00a0Dec 2026'],['Live record',`Since ${day(LISTS[cur].start,{y:1})}`],['Worked out on past prices','From 1999, 2010 or December 2021, to November 2026'],['Past patterns','From 1999, 2000 or 2010, as each one says']];
  put('ageShort',`Prices of ${day(v.asOf)}${v.late?', late':''}. Profits to 30\u00a0Sep.`);
  $('#age').innerHTML=`<tbody>${R.map(r=>`<tr><th scope="row">${r[0]}</th><td>${r[1]}</td></tr>`).join('')}</tbody>`;
}
