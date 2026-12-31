/* ================= the list: how it did, where it came from, what would change, what stands behind it ================= */
function results(v,k,L){
  const res=L.res.map(r=>({...r,a:v.noMonth&&r.k==='month'&&!r.done?null:r.a,b:v.gap&&!r.done?null:r.b}));
  const say=r=>r.k==='since'?`Since ${day(r.from)}`:r.done?`${r.l}${r.from?`<small>from ${day(r.from)}</small>`:''}`:'<span class="wide">December so far</span><span class="slim">Dec so far</span>';
  /* headline: worked out from the same rows, by the same words for a gap as the first screen */
  const done=res.filter(r=>r.done),part=res.find(r=>r.k==='month'&&!r.done),S0=res[0],W0=L.ix.w;let h;
  if(v.gap){const ba=done.filter(r=>r.a<r.b).map(r=>r.l).reverse(),fo=done.filter(r=>r.a>=r.b).map(r=>r.l).reverse();h=`${ba.length?`Behind ${W0} in ${and(ba)}`:''}${ba.length&&fo.length?', ahead':fo.length?'Ahead of '+W0:''}${fo.length?` in ${and(fo)}`:''}. December cannot be compared yet.`}
  else if(Math.abs(gapOf(S0.a,S0.b))>10)h=`${cap(versus(S0.a,S0.b))} ${W0} since ${longDay(L.start)}.`;
  else{const back=done.filter(r=>r.a<r.b).map(r=>r.l).reverse(),pw=part.a>part.b?'ahead':'behind';
    h=back.length===done.length?`Behind ${W0} in ${and(back)}, ${pw==='ahead'?'ahead':'and again'} so far in December.`:!back.length?`Ahead of ${W0} in ${and(done.map(r=>r.l).reverse())}, ${pw} so far in December.`:`Behind ${W0} in ${and(back)}, ${pw} so far in December.`}
  if(v.noMonth){const w=done.filter(r=>r.a<r.b).map(r=>r.l).reverse();h=`${w.length?`Behind ${W0} in ${and(w)}`:`Ahead of ${W0} in ${and(done.map(r=>r.l).reverse())}`}. December cannot be compared yet.`}
  $('#h-list').textContent=h;
  put('listOne',`The average share it can choose from ${L.avg<0?'fell':'rose'} <b>${un(L.avg)}</b> since ${day(L.start)}: a fairer yardstick than an index ${L.ix.own?'of larger companies':'led by the largest companies'}.`);
  const lo=-11,hi=13,at=q=>((q-lo)/(hi-lo)*100).toFixed(2)+'%';
  const strip=r=>`<span class="strip${r.a!=null&&r.b!=null&&Math.abs(r.a-r.b)<1.2?' both':''}" aria-hidden="true"><i class="zero" style="left:${at(0)}"></i><i class="rng" style="left:${at(r.r[0])};width:${((r.r[1]-r.r[0])/(hi-lo)*100).toFixed(2)}%"></i><i class="mom" style="left:${at(r.m)}"></i>${r.b!=null?`<i class="ix" style="left:${at(r.b)}"></i>`:''}${r.a==null?'':`<i class="li" style="left:${at(r.a)}"></i>`}</span>`;
  const mom=r=>`<span class="rg">${sg(r.r[0]).replace('%','')} to ${sg(r.r[1])}</span><small class="wide">one: ${sg(r.m)}</small>`;
  const key=(r,w)=>r.k==='since'?w+'_since':!r.done?w+'_month':null,cell=(r,w,x)=>key(r,w)?f1(key(r,w),sg(x)):sg(x);
  /* on the phone the strip stands under its row, the full width of the screen; on the computer beside it */
  $('#res').innerHTML=`<table class="res num"><caption class="vh">The list beside the ${L.ix.n} and NSE\u2019s momentum indices</caption><thead><tr><td></td><th scope="col"><i class="key yours"></i>The list</th><th scope="col"><i class="key mkt"></i>${L.ix.s}</th><th scope="col"><span class="wide">Five NSE momentum indices</span><span class="slim">5 momentum indices</span></th><td class="s" aria-hidden="true"></td></tr></thead><tbody>
    ${res.map(r=>`<tr><th scope="row">${say(r)}</th><td><b>${cell(r,'list',r.a)}</b></td><td>${cell(r,'idx',r.b)}</td><td>${mom(r)}</td><td class="s" aria-hidden="true">${strip(r)}</td></tr><tr class="under-row" aria-hidden="true"><td colspan="4">${strip(r)}</td></tr>`).join('')}</tbody><tfoot><tr><td colspan="5">Nifty 500, as recorded: ${L.was.map(q=>`${q[0]} ${sg(q[1])}`).join(', ')}.</td></tr></tfoot></table>
    ${capt(`right of the upright line is a gain. Orange: the list. Blue: ${L.ix.own?'the '+L.ix.s:L.ix.w}. Grey: the range of the five momentum indices, one of them marked.`)}
    ${v.gap?`<p class="fine">${L.ix.s} ${NA}: its close of ${day(v.asOf)} is missing.</p>`:v.noMonth?`<p class="fine">The list ${NA}: its December figure has not arrived.</p>`:''}`;
  const U=L.use,F=D.liveFall,same=F.to===U.worst_on&&F.fall_pct===U.worst_fall_pct;
  $('#facts').innerHTML=[
    ['Its deepest fall so far',f1('list_worst',sg(U.worst_fall_pct)),same?`From ${day(F.from_)} to ${day(F.to)}. The market ${F.index_same_days_pct<0?'fell':'rose'} ${un(F.index_same_days_pct)} over the same days.`:`At its lowest on ${day(U.worst_on)}`],
    ['Below its own high '+v.now1,f1('list_below',sg(U.list_below_its_high_pct)),`The high was on ${day(U.high_on)}`]
  ].map(f=>`<div><dt>${f[0]}<small>${f[2]}</small></dt><dd>${f[1]}</dd></div>`).join('');
  put('listFive',`Five of NSE\u2019s momentum indices also hold strong shares${k==='smaller_companies'?', but of larger companies':''}. The one marked on each strip is the Nifty 500 Momentum 50<span class="slim">: ${sg(S0.m)} since ${day(L.start)}</span>.`);
  const O=D.fix.october;put('listOut',`A gap of 5 points or more comes in about one month in four or five, on past prices. All of these leave out dividends and tax; the list is after trading costs.${k==='smaller_companies'?` October (${sg(O.printed_pct)}) is about ${Math.round(O.printed_pct-O.own_shares_pct)} point better than its own shares give; we do not know why. Some shares could not be sold on some days.`:''}`);
}
/* what is particular to this list: a part of its own, only for the two lists that have one */
function know(k){
  const n1=k==='nifty_1000',sc=k==='smaller_companies';$('#p-know').hidden=!n1&&!sc;
  if(n1){put('knowHead','It is nearly the Total Market list.');put('knowOne',`They share <b>${D.twins.shared} of 20</b> shares and have moved together since November. Following both does not spread the risk.`);
    $('#know').innerHTML=`<div class="twins" role="img" aria-label="${D.twins.shared} of 20 shares are in both lists">${'<i></i>'.repeat(D.twins.shared)}${'<i class="no"></i>'.repeat(20-D.twins.shared)}</div>${capt('filled: in both lists. Open: only in this one.')}`}
  if(sc){put('knowHead','How Ratnaveer got stuck');put('knowOne','Trading shrank from \u20B9156\u00a0Cr to \u20B97\u00a0Cr a day, so an order to sell may not go through.');
    $('#know').innerHTML=`<table class="stuck num"><thead><tr><th scope="col">Close of</th><th scope="col">Price</th><th scope="col">Day</th><th scope="col">Traded</th></tr></thead><tbody>${D.stuck.map(r=>`<tr${r[4]?' class="s"':''}><td>${day(r[0])}${r[4]?' \u00B7 '+r[4]:''}</td><td>\u20B9${Math.round(r[1])}</td><td>${sg(r[2])}</td><td>\u20B9${Math.round(r[3])}\u00a0Cr</td></tr>`).join('')}</tbody></table>
      ${capt('\u201cstuck\u201d: all day at one price, the lowest allowed.')}<p class="fine">It has happened before: Pashupati, bought by this list on 2\u00a0Nov, was stuck on ${D.pashupati} of its next 20 trading days.</p>`}
}

/* ---------- where the month came from: 20 steps ---------- */
function steps(v,k,L){
  const none=v.noMonth;$('#c-steps').hidden=none;
  const R=L.steps,V0=L.stepv,n=R.length,tot=V0.total,nm=i=>R[i][0]==='SOLD'?`${cap(num(L.soldn))} shares sold on 1\u00a0Dec`:R[i][0]==='COSTS'?'Trading costs':L.by[R[i][0]].n;
  const best=R.slice(0,20).filter(r=>r[1]>0).slice(0,3),worst=R.slice(17,20).reverse(),full=a=>and(a.map(r=>L.by[r[0]].n));
  const u=D.stepUsual,t=D.two,rest=V0.the_rest;put('stepUsual',none?'':'That is one month, not a pattern.');
  if(none){put('stepHead','December has no steps yet.');put('stepOne','They are drawn from what the list made in the month, and that figure has not arrived.');put('stepRest','')}
  else if(k==='total_market'){
    put('stepHead','Three shares made most of December\u2019s gain.');
    put('stepOne',`${full(best)} added <b>${pt(V0.best_three)} of the ${pt(tot)} points</b>.`);
    put('stepRest',`The other 17, sales and costs together added ${rest>.4&&rest<.5?'just under half a point':pt(rest)+' points'}.`);
    put('stepUsual',`That is one month, not a pattern, and it is usual: in ${u.months_with_a_gain_of_2_to_4_pct} past months with a gain of 2% to 4%, the best three of 20 made about all of it (the rule worked out on the Nifty 500).`);
  }else if(k==='nifty_1000'){
    put('stepHead','Three shares took more than the list lost.');
    put('stepOne',`${full(worst)} took <b>${pt(V0.worst_three)} points</b>; the list lost about ${Math.round(-tot)}.`);put('stepRest',`Everything else, with sales and costs, added ${V0.rest_say}.`);
  }else{
    put('stepHead','One share added more than the month\u2019s whole gain.');
    put('stepOne',`${full(best.slice(0,1))} added <b>${pt(V0.best_one)} points</b>; the list gained ${pt(tot)}.`);put('stepRest',`Everything else, with sales and costs, took away ${pt(rest)}.`);
  }
  put('stepTwo',`<b>A few shares carry a year.</b> The 20 strongest shares beat the Nifty 500 in ${t.beat} of ${t.years} years; without their best two, in ${t.without_best_two}. Nobody knows beforehand which two.${none?'':' The steps are exact, from closing prices; the years are plain history, not this list\u2019s rule.'}`);
  if(none)return;
  const pp=q=>(Math.abs(q)<.005?'0.00':(q<0?'\u2212':'+')+Math.abs(q).toFixed(2));
  frame($('#c-steps'),{n,near:true,read:'Read the steps one by one',rest:{h:`December so far, in ${20} shares`,r:[['',sg(tot),'in all']]},
    label:`How each of the 20 shares moved the list in December, in points. ${R.slice(0,20).map(r=>`${L.by[r[0]].z} ${pp(r[1])}`).join('; ')}. Shares sold ${pp(R[20][1])}, costs ${pp(R[21][1])}. In all ${sg(tot)}.`,
    tip:i=>({h:nm(i),r:[['',pp(R[i][1]),'points'],['',sg(+R[i][3].toFixed(1)),'so far']]}),
    how:'each step is one share, best first. Pale steps take away. The last line is the month\u2019s result.',
    table:{head:['Step','Points added','Running total'],rows:R.map((r,i)=>[nm(i),pp(r[1]),pp(r[3])])},
    draw(w,g){const sm=w<560,h=sm?336:404,l=sm?g+24:34,r=sm?g+50:66,t=sm?16:20,b=sm?40:48,cw=(w-l-r)/n,hi=Math.max(...R.map(q=>Math.max(q[2],q[3]))),lo=Math.min(0,...R.map(q=>Math.min(q[2],q[3]))),pad=.25,y=q=>t+(h-t-b)*(hi+pad-q)/(hi-lo+2*pad),x=i=>l+cw*i;
      let s='';for(let q=Math.ceil(lo);q<=hi;q++){const L=q===0?'0':(q>0?'+':'\u2212')+Math.abs(q);s+=sm?H(0,w,y(q),q?'grid':'base')+T(g,y(q)-4,L,'num'):H(l,w-r,y(q),q?'grid':'base')+T(l-6,y(q)+5,L,'num','end')}
      const pts=[],box=(X,a,ww,hh,st)=>`<rect x="${X.toFixed(1)}" y="${a.toFixed(1)}" width="${ww.toFixed(1)}" height="${hh.toFixed(1)}" style="${st}"/>`;
      R.forEach((q,i)=>{const a=y(Math.max(q[2],q[3])),e=y(Math.min(q[2],q[3])),hh=Math.max(e-a,2.5),up=q[1]>=0,c=i>19?'var(--ink2)':'var(--yours)',X=x(i)+1,ww=cw-2;
        /* a rise is full, a fall is pale with a full edge where it lands */
        s+=up?box(X,a,ww,hh,'fill:'+c):box(X,a,ww,hh,`fill:${c};opacity:var(--pale)`)+box(X,a+hh-2,ww,2,'fill:'+c);
        if(i<n-1)s+=`<line x1="${(X+ww).toFixed(1)}" x2="${(x(i+1)+1).toFixed(1)}" y1="${y(q[3]).toFixed(1)}" y2="${y(q[3]).toFixed(1)}" style="stroke:var(--ink2);stroke-width:1"/>`;
        pts.push([x(i)+cw/2,(a+e)/2]);
        if(i<20)s+=ring(q[0],x(i)+cw/2,h-b+(sm?11:11),sm?4:5)});
      /* the best three and the worst three, named */
      const fs=`style="${HALO()}"`,fin=q=>L.by[q[0]].z+` <tspan style="font-weight:650;fill:var(--ink)">${pp(q[1])}</tspan>`;
      R.slice(0,3).forEach((q,i)=>s+=T(x(i)+cw+(sm?4:6),y(q[3])+14,fin(q),'n','start',fs));
      /* a lower name that would run into an upper one (narrow phones) steps under it */
      const wide=q=>(L.by[q[0]].z.length+6)*7.4,under=i=>{let Y=y(R[i][3])+(sm?0:-2);R.slice(0,3).forEach((q,j)=>{const B=y(q[3])+14;if(Math.abs(Y-B)<16&&x(j)+cw+(sm?4:6)+wide(q)>x(i)-(sm?4:6)-wide(R[i]))Y=B+18});return Y};
      [17,18,19].forEach(i=>s+=T(x(i)-(sm?4:6),under(i),fin(R[i]),'n','end',fs));
      const e=y(tot),ex=w-(sm?g:0);s+=`<line x1="${x(n-1)}" x2="${w-r+(sm?2:3)}" y1="${e.toFixed(1)}" y2="${e.toFixed(1)}" style="stroke:var(--yours);stroke-width:3.5"/>`+T(ex,e+6,sg(tot),'v num','end',`style="font-size:${sm?16:19}px;${HALO(5)}"`)+T(ex,e-(sm?14:17),'the month','','end',fs);
      if(h-b-e<34)s+=`<line x1="${x(21).toFixed(1)}" x2="${x(21).toFixed(1)}" y1="${(e+9).toFixed(1)}" y2="${h-20}" style="stroke:var(--ink2);stroke-width:1"/>`;
      s+=T(sm?ex:x(20)+cw,h-b-e<34?h-5:e+(sm?26:27),'shares sold, then costs','',sm?'end':'middle',fs)+'<g class="cur"></g>';
      return{h,svg:s,pts,top:0,bot:h-b+10,cur:i=>`<rect x="${x(i).toFixed(1)}" y="${(y(Math.max(R[i][2],R[i][3]))-3).toFixed(1)}" width="${cw.toFixed(1)}" height="${(Math.max(2,y(Math.min(R[i][2],R[i][3]))-y(Math.max(R[i][2],R[i][3])))+6).toFixed(1)}" rx="2" style="fill:none;stroke:var(--ink);stroke-width:2"/>`}}});
}

/* ---------- the 20 as beads: the same bead travels from one question to the next ---------- */
let ask='sell',beadAt=null;
const ends=(R,did)=>did?[Math.min(-10,...R.map(h=>h.c))-2,Math.max(12,...R.map(h=>h.c))+2]:[Math.min(...R.map(h=>h.t))*.8,Math.max(...R.map(h=>h.t))*1.3];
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
    s+=T(X,Y,p.t,'n',a,`style="font-size:${fs}px;${p.must?'font-weight:600;':''}${HALO()}"`)});
  return o.cost?{s,c:sum}:s;
}
function beads(v,k,L,travel){
  const B=L.bead,did=ask==='did',E=B.easy_to_sell,H0=v.noMonth?{...B.how_did_they_do,list_pct:null}:B.how_did_they_do,R=L.h,jammed=h=>h.k>0;
  /* both answers stand in the page, one unseen: the picture keeps its place when the question changes */
  turns($('#beadOne'),[`<b>${cap(num(E.under_30_crore_a_day))} of the 20</b> trade less than \u20B930\u00a0Cr on a usual day, ${num(E.under_10_crore_a_day)} less than \u20B910\u00a0Cr.`,`<b>${H0.up} of the 20</b> are up this month${v.gap?'':` and ${H0.beat_the_index} did better than the ${L.ix.own?L.ix.s:'market'}`}.`],did?1:0);
  const HOW=[howto(`filled: \u20B930\u00a0Cr a day or more. Open: less.${R.some(jammed)?' Crossed: stuck this month, one price all day.':''} Each mark on the scale is about three times the one before.`),howto('filled: up this month. Open: down.')];
  put('beadMore',`Thin trading hurts on bad days, when everyone sells.${E.stuck_since_1_december.length?` Stuck at the lowest allowed price on at least one day since 1\u00a0December: ${and(E.stuck_since_1_december.map(s=>L.by[s].z))}.`:''}${E.closed_at_limit_since_1_december.length?`${E.stuck_since_1_december.length?' Only closed there: ':' Closed at its lowest allowed price on a day since 1\u00a0December, but not stuck: '}${and(E.closed_at_limit_since_1_december.map(s=>L.by[s].z))}.`:''} In the second picture a share bought on 1\u00a0December counts from that day.`);
  const jam=h=>!did&&jammed(h),val=(h,d=did)=>d?h.c:h.t,big=did?h=>h.c>0:h=>h.t>=30,order=[...R].sort((a,b)=>val(a)-val(b)),lx=Math.log,REST=d=>({h:d?'Change this month':'Rupees traded on a usual day',r:[]});
  const tipOf=(h,d)=>({h:h.n,r:[['',d?sg(h.c):cr(h.t),d?(h.nw?'since 1 Dec':'this month'):'on a usual day'],...(!d&&jammed(h)?[['',`${h.k} day${h.k>1?'s':''}`,'stuck']]:!d&&h.kc?[['',`${h.kc} day${h.kc>1?'s':''}`,'at its limit']]:[]),['',sg(-h.w).slice(1),'of the list']]});
  const named=d=>{const s=[...R].sort((a,b)=>val(a,d)-val(b,d));return [...new Set([s[0],s.at(-1),...(d?[]:R.filter(jammed))])]};
  frame($('#c-beads'),{n:20,near:true,read:'Read the 20 shares one by one',rest:REST(did),also:[REST(!did),...R.map(h=>tipOf(h,!did))],
    label:did?`Change of each share this month. ${order.map(h=>`${h.z} ${sg(h.c)}`).join('; ')}.${H0.list_pct==null?'':` The list ${sg(H0.list_pct)}`}${v.gap?'':`, the ${L.ix.n} ${sg(H0.index_pct)}`}.`:`Rupees traded on a usual day. ${order.map(h=>`${h.z} ${cr(h.t)}`).join('; ')}.`,
    tip:i=>tipOf(order[i],did),turns:HOW,on:did?1:0,
    table:{head:['Share','This month','Traded a day'],rows:order.map(h=>[h.n,sg(h.c),cr(h.t)+(h.k?`, stuck ${h.k} day${h.k>1?'s':''}`:'')+(h.kc?`, closed at its limit ${h.kc} day${h.kc>1?'s':''}`:'')]).reverse()},
    draw(w,g){const sm=w<560,r=sm?9.5:12,pad=g+r+3,scale=d=>{const e=ends(R,d),f=d?q=>q:lx;return q=>pad+(f(q)-f(e[0]))/(f(e[1])-f(e[0]))*(w-2*pad)},x=scale(did),X2=scale(!did),ds=ends(R,did),P=settle(R,h=>x(val(h)),r,named(did)),
        /* one height for both questions */
        top=Math.max(...P.map(p=>p.y),...settle(R,h=>X2(val(h,!did)),r,named(!did)).map(p=>p.y)),lab=sm?74:64,h=lab+top+2*r+34,base=h-34;
      let s='';const ticks=did?(ds[1]>30?[-20,-10,0,10,20,30,40]:ds[0]<-16?[-15,-10,-5,0,5,10,15]:[-10,-5,0,5,10,15,20]):[3,10,30,100,300,1000].filter(q=>q>ds[0]&&q<ds[1]);
      ticks.filter(q=>x(q)>g+14&&x(q)<w-g-14).forEach(q=>s+=`<line x1="${x(q).toFixed(1)}" x2="${x(q).toFixed(1)}" y1="${base+3}" y2="${base+9}" class="base"/>`+T(x(q),h-5,did?(q?sg(q,0):'0'):'\u20B9'+q.toLocaleString('en-IN')+' Cr','num','middle'));
      s+=H(0,w,base+3,'base');
      /* the lines to compare with are named at the top; the names of the shares stay below those words */
      const say=(X,t,c,side)=>(sm&&c?[t.slice(0,t.lastIndexOf(' ')),t.slice(t.lastIndexOf(' ')+1)]:[t]).map((q,i)=>T(X+(side<0?-6:6),14+i*16,q,'n',side<0?'end':'start',`style="font-weight:600;${c?'fill:'+c:''}"`)).join('');
      if(did){const a=v.gap?null:x(H0.index_pct),b=H0.list_pct==null?null:x(H0.list_pct),ord=a==null||b==null||a<=b;s+=(a==null?'':VL(a,3,base+3,'stroke:var(--mkt);stroke-width:2')+say(a,`${L.ix.s} ${sg(H0.index_pct)}`,'var(--mkt-t)',ord?-1:1))+(b==null?'':VL(b,3,base+3,'stroke:var(--yours);stroke-width:2')+say(b,`The list ${sg(H0.list_pct)}`,'var(--yours-t)',ord?1:-1))}
      else s+=VL(x(30),3,base+3,'stroke:var(--ink);stroke-width:1.5;stroke-dasharray:4 4')+say(x(30),sm?'thin':'thinly traded','',-1)+say(x(30),'\u20B930 Cr a day or more','',1);
      const pts=new Map(),box=[];
      P.forEach(p=>{const cy=base-p.y-r,f=big(p.h)&&!jam(p.h);pts.set(p.h.s,[p.x,cy]);box.push([p.x-r-1,cy-r-1,p.x+r+1,cy+r+1]);s+=`<g class="bead" data-s="${p.h.s}">${ring(p.h.s,p.x,cy,r+(sm?2:3))}<circle cx="${p.x.toFixed(1)}" cy="${cy.toFixed(1)}" r="${f?r:r-1.25}" style="${f?'fill:var(--yours)':'fill:var(--bg);stroke:var(--yours);stroke-width:2.5'}"/>${jam(p.h)?`<path class="x" d="M${(p.x-r*.4).toFixed(1)} ${(cy-r*.4).toFixed(1)}l${(r*.8).toFixed(1)} ${(r*.8).toFixed(1)}m0 ${(-r*.8).toFixed(1)}l${(-r*.8).toFixed(1)} ${(r*.8).toFixed(1)}"/>`:''}</g>`});
      const N=named(did);s+=place(N.map(o=>({x:pts.get(o.s)[0],y:pts.get(o.s)[1],r,t:o.z,must:true,own:P.findIndex(p=>p.h===o)})),box,{fs:14,up:true,x0:g,x1:w-g,y0:sm?34:20,y1:base+2});
      s+='<g class="cur"></g>';
      return{h,svg:s,pts:order.map(o=>pts.get(o.s)),map:pts,top:0,bot:h,cur:i=>{const p=pts.get(order[i].s);return `<circle cx="${p[0].toFixed(1)}" cy="${p[1].toFixed(1)}" r="${r+3.5}" style="fill:none;stroke:var(--ink);stroke-width:2.5"/>`}}},
    painted(svg,g){if(travel&&beadAt&&!calm.matches)$$('.bead',svg).forEach(e=>{const a=beadAt.get(e.dataset.s),b=g.map.get(e.dataset.s);if(a&&b)e.animate([{transform:`translate(${a[0]-b[0]}px,${a[1]-b[1]}px)`},{transform:'none'}],{duration:650,easing:'cubic-bezier(.3,.1,.2,1)'})});travel=false;beadAt=g.map}});
}

/* ---------- the 20 rows ---------- */
let order='room',all20=false;
const LIMIT={price:20,average:20,place:90},TO={price:'to the 20% line',average:'to its lower average',place:'places to 90th'};
function trail(p){
  const w=84,h=34,X=[5,52,78],y=q=>6+Math.min(q,170)/170*(h-12),pts=p.map((q,i)=>q==null?null:[X[i],y(q)]);
  let s=`<line x1="0" x2="${w}" y1="${y(90)}" y2="${y(90)}" style="stroke:var(--ink2);stroke-width:1;stroke-dasharray:3 3"/>`;
  for(let i=1;i<3;i++)if(pts[i-1]&&pts[i])s+=`<path d="${pathOf([pts[i-1],pts[i]])}" style="fill:none;stroke:var(--yours);stroke-width:2"/>`;
  pts.forEach((q,i)=>{if(q)s+=`<rect x="${(q[0]-(i<2?1.5:2.5)).toFixed(1)}" y="${(q[1]-(i<2?4:6)).toFixed(1)}" width="${i<2?3:5}" height="${i<2?8:12}" rx="1.5" style="fill:var(--yours)"/>`});
  return `<svg viewBox="0 0 ${w} ${h}" width="${w}" height="${h}">${s}</svg>`;
}
const LIMITED='The exchange has limited its trading: every trade must be delivered, so it cannot be bought and sold on the same day.';
function rows(k,L,travel){
  const host=$('#rows'),was=travel&&!calm.matches?new Map($$('.row[data-s]',host).map(r=>[r.dataset.s,r.offsetTop])):null;host.replaceChildren();
  const hd=el('div','row hd');hd.setAttribute('role','row');
  [['Mine','c-tick'],['Share','c-name'],['Room before the nearest rule','c-room'],['','c-places'],['Dashed: 90th','c-trail'],['This month','c-move'],['Part of the list','c-w r'],['Traded a day','c-t r']].forEach(([t,c])=>{const d=el('div',c,t);d.setAttribute('role','columnheader');hd.append(d)});
  $('.c-places',hd).innerHTML='<em>Place on</em><span>24 Sep</span><span>23 Nov</span><b>24 Dec</b>';
  host.append(hd);
  const M=Math.max(...L.h.map(h=>h.c),0),m=Math.min(...L.h.map(h=>h.c),0),span=M-m,z=-m/span*100;
  const R=order==='room'?L.h:[...L.h].sort((a,b)=>b.c-a.c);
  /* the phone starts with the five that have least room, every share that meets or nears a rule, and any the reader ticked */
  const near=new Set([...L.h.slice(0,5),...L.h.filter(h=>h.st!=='clear'||mine.has(h.s))]);host.classList.toggle('all',all20);
  R.forEach(h=>{
    const r=el('div','row'+(near.has(h)?'':' extra'));r.setAttribute('role','row');r.dataset.s=h.s;
    const cell=(c,html,role='cell')=>{const d=el('div',c);d.setAttribute('role',role);d.innerHTML=html;r.append(d);return d};
    const tk=cell('c-tick',`<label class="tick"><input type="checkbox"${mine.has(h.s)?' checked':''}><span></span><em>I hold this share</em></label>`);$('input',tk).setAttribute('aria-label','I hold '+h.n);if(phone.matches)$('.c-tick',r).insertAdjacentHTML('beforeend',`<a class="on-link" href="${toShare(h.s)}" aria-label="${h.n}: its own page">Its own page ${ico('right')}</a>`);
    $('input',tk).addEventListener('change',e=>{e.target.checked?mine.add(h.s):mine.delete(h.s);keepMine(D.as_of);$$(`[data-mine="${h.s}"]`).forEach(c=>c.classList.toggle('on',mine.has(h.s)));held(L)});
    const flag=h.s==='RATNAVEER'?['stuck','stuck at its lowest allowed price']:h.s==='SIGMAADV'?['trading limited','trading limited since 11\u00a0Dec',LIMITED]:null;
    const two=`<span class="nn">${h.n}</span><small${flag?' class="flag"':''}><span class="ind">${h.i}${flag?'; ':''}</span>${flag?`<b>${flag[1]}</b>`:''}</small>`,nm=cell('c-name nm',phone.matches?two:`<a class="nl" href="${toShare(h.s)}">${two}</a>`,'rowheader');
    const op=el('button','opn');op.type='button';op.setAttribute('aria-expanded','false');op.setAttribute('aria-label',`More on ${h.n}`);op.innerHTML=ico('chev');nm.prepend(op);op.addEventListener('click',()=>op.setAttribute('aria-expanded',r.classList.toggle('open')));
    const out=h.st==='sell';
    cell('c-room',out?`<div class="lol past">${ico('care')}<span>${h.rule==='place'?`<b>${f1('place_'+h.s,ord(h.p[2]))}</b> place; limit 90th`:h.rule==='price'?`<b>${un(h.hi,0)}</b> below its high; limit 20%`:'Below both its averages'}${flag?`<span class="brief"> \u00B7 ${flag[0]}</span>`:''}</span></div>`
      :`<div class="lol" style="--w:${Math.min(1,h.room/LIMIT[h.rule]).toFixed(3)}"><i></i><u></u><span><b>${h.rule==='place'?h.room:un(h.room)}</b> ${TO[h.rule]}${flag?`<span class="brief"> \u00B7 ${flag[0]}</span>`:''}</span></div>`);
    cell('c-places num',h.p.map((q,j)=>{const t=q==null?`<abbr title="Did not pass the filters that day">${NA}</abbr>`:q;const d=`<small>${j?'':'place on '}${['24 Sep','23 Nov','24 Dec'][j]}</small>`;return j<2?`<span>${d}${t}</span>`:`<b>${d}${t}</b>`}).join(''));
    const tr=cell('c-trail',trail(h.p));tr.setAttribute('aria-hidden','true');
    const wd=Math.abs(h.c)/span*100;
    cell('c-move num',`<span class="mv" aria-hidden="true"><i class="${h.c<0?'dn':''}" style="left:${(h.c<0?z-wd:z).toFixed(1)}%;width:${wd.toFixed(1)}%"></i><u style="left:${z.toFixed(1)}%"></u></span><b>${f1('move_'+h.s,sg(h.c))}</b><small${h.nw?' class="nw"':''}> ${h.nw?'since 1 Dec':'this month'}</small>`);
    cell('c-w r num',`<small>${h.i} \u00B7 weight\u00a0</small>${un(h.w)}`);
    const last=h.s==='RATNAVEER'?D.stuck.at(-1):null;cell('c-t r num',last?`<b class="thin">\u20B9${Math.round(last[3])}\u00a0Cr</b><small class="on"><span class="tr"> traded</span> on ${day(last[0])}</small>`:`${h.t<30?`<b class="thin">${cr(h.t)}</b>`:cr(h.t)}<small> traded a day</small>`);
    if(flag?.[2])cell('c-note',flag[2]);
    host.append(r);
    if(was?.has(h.s)){const d=was.get(h.s)-r.offsetTop;if(d)r._d=d}
  });
  if(was)$$('.row[data-s]',host).forEach(r=>{const d=was.get(r.dataset.s)-r.offsetTop;if(d)r.animate([{transform:`translateY(${d}px)`},{transform:'none'}],{duration:480,easing:'cubic-bezier(.3,.1,.2,1)'})});
  const bt=$('#all20');bt.setAttribute('aria-expanded',all20);bt.textContent=all20?'Show only the closest to a rule':'Show all 20 shares';
  held(L);
}
function held(L){const n=L.h.filter(h=>mine.has(h.s)).length;$('#mine-say').innerHTML=(n?`You ticked <b>${n} of these 20</b>: they are ringed in every picture that shows the 20.`:'<span class="wide">Tick the shares you hold and they are ringed in every picture that shows the 20.</span><span class="slim">Open a row to tick a share you hold. It is then always shown here, and ringed in every picture of the 20.</span>')+' The ticks stay on this device.'}
function next(v,k,L){
  const f=L.fails,tm=k==='total_market',R=D.act.next_ranked;
  const plain=!v.ex&&!v.late,past=newest(v.now)>=R;
  $('#h-next').textContent=`${plain?'If it were decided today':`On ${longDay(D.as_of)}\u2019s prices`}, ${f?num(f)+' shares':'no share'} would leave.`;
  put('nextOne',`${v.phase==='between'?'On '+day(R,{wd:1}):'At the check'} a share goes if below <b>90th</b> place, more than <b>20%</b> below its one-year high, or below its <b>200- and 50-day averages</b>.`);
  put('nextSub',`${f?`${cap(num(f))} others would take their places.`:'No share would come in.'} The close of ${day(R,{wd:1})} ${!past?'decides':v.late?'decides, and we do not have it yet':'then decided'}: these are the prices of ${day(D.as_of)}, and only the check counts.`);
  put('nextSure',`On past prices ${f?'about 8 in 10 shares that failed at this point left in the end.':'about 1 in 13 shares that passed at this point left all the same.'}`);
  put('newRule',`They ${!past?'decide':v.late?'were due to decide':'decided'} for the first time on ${day(R)}, so they have no live record yet.`);
  const c=D.change;put('change',`${tm?'Six':'On the Total Market list, six'} of the 20 changed on 1\u00a0Dec. Under these rules usually about <b>${num(c.new_rule_usual)}</b> would have; between ${num(c.new_rule_eight_in_ten[0])} and ${num(c.new_rule_eight_in_ten[1])} in 8 of 10 months.`);
  put('placeNote',`This month: a share bought on 1\u00a0Dec counts from that day.${L.h.some(h=>h.p.includes(null))?` ${NA}: did not pass the filters that day.`:''}${L.by.SIGMAADV?`<span class="wide"> Sigma: ${LIMITED[0].toLowerCase()+LIMITED.slice(1)}</span>`:''}`);
}
function dates(v,k){
  const names=new Map(LISTS[k].h.map(h=>[h.s,h.n])),out=[];
  SCHED.forEach(([r,b])=>{if(out.length>1||gone(b,v.now))return;
    out.push(gone(r,v.now)?[b,v.late?'Trades of the new list due':'The new list is bought',1]:[r,`${out.length?'The check after, trades':'Next check, trades'} ${day(b)}`,1])});
  D.cal.forEach(([d,what,s,by])=>{if(what==='Results'&&by.includes(k)&&!gone(d,v.now))out.push([d,`${names.get(s)} results`]);if(/^Market holiday/.test(what)&&!gone(d,v.now))out.push([d,what.replace(': ',', ')])});
  $('#dates').innerHTML=out.sort((a,b)=>a[0]<b[0]?-1:1).map(r=>`<li${r[2]?' class="l"':''}><b>${day(r[0],{wd:1})}</b><span>${r[1]}</span></li>`).join('');
  put('datesNote',`${out.some(r=>/results$/.test(r[1]))?'No other share on the list has named a results date.':'We know of no results date ahead for this list.'} On results day, 1 share in 6 moves more than 5% against the Nifty 500; on an ordinary day about ${D.jolt.moved_5_ordinary_day_pct} in 100 do.`);
}

/* ---------- what stands behind the 20 prices ---------- */
function back(k,L){
  const B=L.back,Q=L.dear,R=L.h,edge=R.filter(h=>h.dr==='edge'),none=R.filter(h=>h.pe==null),P=R.filter(h=>h.pe!=null),few=B.cost_less_than_middle_of_range;
  put('backHead',`${B.earned_more_of_20} of 20 earned more last quarter than a year ago. ${cap(num(B.cost_over_100_times))} cost over 100 times profit.`);
  put('backOne',`Without other income (interest, investments, one-off gains) the middle one earned <b>${B.middle_growth_of_list_pct}% more</b>, against ${B.middle_growth_of_range_pct}% among the ${L.from} it is chosen from. The rule looks at none of this.`);
  put('backDear',`You pay for it: the middle share of the list costs <b>${Q.list_middle} times</b> its yearly profit without other income, against ${Q.range_middle} for the middle one of the ${L.from}; a loss counts as the dearest. Only ${num(few)} of the 20 cost less than that. Fast growth explains only part of it: of the 750${k==='smaller_companies'?' larger companies':''} with a profit a year ago, the fastest-growing fifth cost ${D.growers.fastest_fifth} times, the others ${D.growers.rest}. A high price leaves more room to fall if profits slip.`);
  const notes=[],DIM=D.dim.why;none.forEach(h=>notes.push(DIM[h.s]?`${h.z}\u2019s price in times of profit is not clear without other income, so it is not drawn: ${DIM[h.s]}.`:h.xq>0?`${h.z} lost money over the last four quarters, other income left out, so it has no price in times of profit and is not drawn.`:`${h.z} is one of the ${B.earned_more_of_20} because it lost less: \u20B9${Math.round(-h.xq)}\u00a0Cr after \u20B9${Math.round(-h.xa)}\u00a0Cr a year ago. Over the last four quarters it lost money, so it has no price in times of profit and is not drawn.`));if(L.by.GREAVESCOT)notes.push(`Greaves is drawn by profit per share, other income left out: ${D.dim.grew.paise_now} paise after ${D.dim.grew.paise_year_ago} a year ago, ${sg(D.dim.grew.growth_pct,0)}; as filed ${sg(D.dim.grew.as_filed_pct,0)}. The group as a whole lost \u20B9${-L.by.GREAVESCOT.pq}\u00a0Cr last quarter. Outside owners bore that loss: each share earned ${D.dim.greaves_share_last_quarter_paise} paise.`);if(L.by.RAYMOND)notes.push(`Raymond\u2019s quarter a year ago held a one-off loss of \u20B9131\u00a0Cr and a tax credit; without both it made a small loss then and a profit now.`);if(edge.length)notes.push(`${and(edge.map(h=>h.z))} grew from almost nothing or from a loss, so no percentage is drawn.`);
  put('backNot',notes.join(' '));
  sure('sure5',`Growth is one quarter, July to September, against the same quarter a year ago: one good quarter is not a trend. The middle one is counted among those with a profit a year ago.${k==='smaller_companies'?' Results of about one smaller company in nine are missing.':''}`);
  const cr0=v=>sg(v,Math.abs(v)<10&&v%1?1:0).replace('+','').replace('%',''),XR=[-100,250],gx=h=>h.dr==='edge'?null:h.g,ord2=[...P].sort((a,b)=>(gx(a)??999)-(gx(b)??999));
  frame($('#c-back'),{n:P.length,near:true,read:'Read the companies one by one',rest:{h:POINT+' a dot for its name',r:[]},
    label:`Profit against a year ago, and price in times of yearly profit, both without other income. ${ord2.map(h=>`${h.z}: ${h.dr==='edge'?'from almost nothing':sg(h.g,0)}, ${h.pe.toFixed(0)} times`).join('; ')}. The middle share of the ${L.from} costs ${Q.range_middle} times.`,
    tip:i=>{const h=ord2[i];return{h:h.n,r:[['',h.dr==='edge'?'from almost nothing':sg(h.g,0),h.dr==='edge'?'':'profit'],['',h.pe.toFixed(0),'times profit without other income'],['',`${cr0(h.pa)} \u2192 ${cr0(h.pq)}`,'\u20B9 Cr as filed']]}},
    how:'further right, profit grew faster. Higher up, the share costs more times its yearly profit; each step up is a doubling. Both without other income.',
    table:{head:['Company','Profit v a year ago','Price in times of profit, without other income','Profit as filed, \u20B9 Cr'],rows:[...ord2.map(h=>[h.n,h.dr==='edge'?'from almost nothing':sg(h.g,0),h.pe.toFixed(0),`${cr0(h.pa)} \u2192 ${cr0(h.pq)}`]),...none.map(h=>[h.n,h.dr==='edge'?'from almost nothing':NA,DIM[h.s]?'not clear':'loss',`${cr0(h.pa)} \u2192 ${cr0(h.pq)}`])]},
    draw(w,g){const sm=w<560,h=sm?480:520,l=sm?g+30:38,r=sm?g:8,t=24,b=sm?46:48,ew=sm?66:92,lg=Math.log2,lo=Math.min(20,...P.map(p=>p.pe))*.8,hi=Math.max(...P.map(p=>p.pe))*1.18;
      const x=q=>l+(sm?8:0)+(q-XR[0])/(XR[1]-XR[0])*(w-l-r-ew-(sm?8:0)),y=q=>t+(h-t-b)*(lg(hi)-lg(q))/(lg(hi)-lg(lo)),R0=sm?7.5:11;let s='';const box=[],soft=(a,n=.3)=>{a.soft=n;box.push(a)};
      const pts=ord2.map(p=>[p.dr==='edge'?w-r-ew/2+2:x(p.g),y(p.pe)]);pts.forEach(p=>box.push([p[0]-R0-1,p[1]-R0-1,p[0]+R0+1,p[1]+R0+1]));
      const ym=y(Q.range_middle);[6.25,12.5,25,50,100,200,400,800].filter(q=>q>lo&&q<hi).forEach(q=>{const n=q<10?6:q,ty=y(q)+(ym>y(q)-20&&ym<y(q)+2?15:-4);s+=sm?H(0,w,y(q))+T(g,ty,n,'num'):H(l,w-r,y(q))+T(l-7,y(q)+5,n,'num','end');if(sm)box.push([g,ty-12,g+28,ty+3])});
      s+=VL(x(0),t-6,h-b,'stroke:var(--ink2);stroke-width:1.25');soft([x(0)-1.5,t,x(0)+1.5,h-b],.2);
      (sm?[-50,0,100,200]:[-100,-50,0,50,100,150,200]).forEach(q=>s+=T(x(q),h-b+19,q?sg(q,0):'0','num','middle'));
      s+=T((x(-100)+x(200))/2,h-5,'profit against a year ago','','middle')+T(sm?g:l-7,13,sm?'times yearly profit':'price, in times of yearly profit','','start');
      if(edge.length)s+=`<rect x="${(w-r-ew+4).toFixed(1)}" y="${t-6}" width="${ew-4+(sm?g:0)}" height="${(h-t-b+6).toFixed(1)}" style="fill:var(--soft)"/>`+T(w-r-ew/2+2,h-b+19,sm?'almost':'from almost','','middle')+T(w-r-ew/2+2,h-b+35,sm?'nothing':'nothing','','middle');
      s+=`<line x1="${sm?0:l}" x2="${sm?w:w-r}" y1="${ym.toFixed(1)}" y2="${ym.toFixed(1)}" style="stroke:var(--mkt);stroke-width:2.5"/>`;
      ord2.forEach((p,i)=>{s+=ring(p.s,...pts[i],R0+(sm?2.5:3.5))+`<circle cx="${pts[i][0].toFixed(1)}" cy="${pts[i][1].toFixed(1)}" r="${R0}" style="fill:var(--yours);stroke:var(--bg);stroke-width:1.5"/>`});
      const fs=14,hit=(a,c)=>a[0]<c[2]&&a[2]>c[0]&&a[1]<c[3]&&a[3]>c[1];let mx=null;
      for(const ml of [`Middle of the ${L.from}: ${Q.range_middle}`,`Middle: ${Q.range_middle}`]){const mw=ml.length*fs*.5;const Xs=[w-r-ew-mw-6,x(0)+8,x(60),x(85),l+30];for(let X=l+2;X+mw<w-(sm?4:r);X+=6)Xs.push(X);for(const X of Xs)for(const dy of [-6,fs+3]){const q=[X,ym+dy-fs,X+mw,ym+dy+3];if(mx==null&&X>l&&X+mw<w-(sm?2:r)&&!box.some(c=>!c.soft&&hit(q,c))){mx=[X,ym+dy,ml];q.name=1;box.push(q)}}}
      if(mx)s+=T(mx[0],mx[1],mx[2],'n','start',`style="font-size:${fs}px;font-weight:600;fill:var(--mkt-t);${HALO()}"`);
      soft([l,ym-1,w-r,ym+1],.5);
      /* every share above 100 times profit and every one whose profit fell carries its name; the others where there is room */
      const must=p=>p.pe>=100||p.g!=null&&p.g<0,far=p=>Math.abs(p.g??300)+lg(p.pe/50)**2*60,pri=[...ord2.keys()].sort((a,c)=>must(ord2[c])-must(ord2[a])||far(ord2[c])-far(ord2[a]));
      s+=place(pri.map(i=>({x:pts[i][0],y:pts[i][1],r:R0,t:ord2[i].z,must:must(ord2[i]),own:i})),box,{fs,x0:sm?g:l,x1:w-(sm?4:0),y0:t-10,y1:h-b});
      s+='<g class="cur"></g>';
      return{h,svg:s,pts,top:0,bot:h-b,cur:i=>`<circle cx="${pts[i][0].toFixed(1)}" cy="${pts[i][1].toFixed(1)}" r="${R0+3}" style="fill:none;stroke:var(--ink);stroke-width:2.5"/>`}}});
}

/* ---------- the leaders keep changing: 50 places, 14 dates, three sectors ---------- */
function leaders(k,L){
  const S=L.sector,W=D.leadv,Y=W.year_ago,A=W.april,N=W.now,sm=k==='smaller_companies',sn=S[0]==='Capital Goods'?'Capital goods (machines and equipment)':S[0];
  put('sector',`${sn} is the list\u2019s largest sector: <b>${un(S[1],0)}</b> of its money, against ${un(S[2],0)} of ${k==='total_market'?'the market':`the ${L.from} it can choose from`}. At the check no sector may pass ${D.limit}%.`);
  put('leadOne',`Of the 50 strongest shares, <b>${Y['Financial Services']}</b> were in finance a year ago, <b>${A['Capital Goods']}</b> made capital goods in April${V.late?';':', and'} <b>${N.Healthcare}</b> are in healthcare ${V.late?'on '+day(V.asOf):'today'}.`);
  const b=W.best_sector_led_again;put('leadNo',`This is no guide to what leads next: in ${b.of_years} years the year\u2019s best sector led again ${b.times===2?'twice':num(b.times)+' times'}, about what chance alone would give.${sm?' The 50 are counted among the 750 larger companies, so none of this list\u2019s 20 can be one of them.':''}`);
  const R=D.lead,n=R.length,P=[['Finance',1],['Capital goods',2],['Healthcare',3]],mm=s=>MON[+s.slice(5,7)-1].slice(0,3)+' '+s.slice(0,4);
  frame($('#c-lead'),{n,near:true,read:'Read the 14 dates one by one',rest:{h:'The 50 strongest of the 750, month by month',r:[]},
    label:`How many of the 50 strongest shares each sector held at 14 dates. ${P.map(p=>`${p[0]}: ${R.map(r=>r[p[1]]).join(', ')}`).join('. ')}.`,
    tip:i=>({h:day(R[i][0],{y:1}),r:P.map(p=>['',String(R[i][p[1]]),p[0].toLowerCase()])}),
    cap:'one dot is one of the 50 on that date. On top, the highest month; below, a year ago and now.',
    table:{head:['Date',...P.map(p=>p[0]),'All others'],rows:R.map(r=>[day(r[0],{y:1}),r[1],r[2],r[3],50-r[1]-r[2]-r[3]].map(String)).reverse()},
    draw(w,e){const sm=w<560,gp=sm?14:36,pw=(w-2*e-2*gp)/3,p=pw/n,r=p/2-(sm?.6:1.2),mx=24,hp=sm?p*1.5:p,t=sm?42:54,h=t+mx*hp+46,base=h-46;let s='';const pts=[],at=g=>e+g*(pw+gp);
      P.forEach(([name,c],g)=>{const x0=at(g),v=R.map(q=>q[c]),hi=v.indexOf(Math.max(...v));
        s+=T(x0,sm?14:18,name,'v','start',`style="font-size:${sm?15:18}px"`)+H(x0,x0+pw,base+2,'base');
        v.forEach((q,i)=>{for(let j=0;j<q;j++)s+=`<circle cx="${(x0+(i+.5)*p).toFixed(1)}" cy="${(base-(j+.5)*hp).toFixed(1)}" r="${(sm?p/2+.4:r).toFixed(1)}" style="fill:var(--mkt)"/>`;});
        /* the highest month above its column; a year ago and now under theirs, with the date */if(hi&&hi<n-1)s+=T(x0+(hi+.5)*p,base-v[hi]*hp-6,v[hi],'v num','middle');
        s+=T(x0,base+21,v[0],'v num')+T(x0+pw,base+21,v[n-1],'v num','end');
        s+=T(x0,h-4,sm?'Dec \u201925':'Dec 2025','num')+T(x0+pw,h-4,sm?'now':'Dec 2026','num','end')});
      P.forEach((_,g)=>R.forEach((q,i)=>pts.push([at(g)+(i+.5)*p,base-40])));
      s+='<g class="cur"></g>';
      return{h,svg:s,top:0,bot:h-20,pts,cur:i=>P.map((_,g)=>`<rect x="${(at(g)+i*p-.5).toFixed(1)}" y="${t-6}" width="${(p+1).toFixed(1)}" height="${(base-t+8).toFixed(1)}" style="fill:none;stroke:var(--ink);stroke-width:1.5"/>`).join('')}}});
}
