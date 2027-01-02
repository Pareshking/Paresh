/* ================= Market: how the index stands, who bought, the shares inside it, the long run. Figures: src/newlook/figures/market.py. Every sentence with a figure is written in words(), from the figures of the day ================= */
const D=FIGURES.data,END=D.as_of,TMN='Nifty Total Market',LATER='<span class="later">Not here yet:</span> ',OPEN='still waiting';
const WAITS=(D.wait?.waits||[]).map(w=>[w.from,w.to||OPEN,w.months,w.deepest,w.on]),IXR=D.wait?.rows||[];
/* the figures under the names the pictures ask for; what is null is not held, and the picture says so */
const FACTS={
  R1:{nifty_500_and_fall_from_record:IXR,waits_of_a_year_or_more:WAITS},R2c:{today_on_its_own_range:D.dear?.rows},
  M18:{since_2009:D.breadth.broad.map(r=>[r[0],r[1],r[2]])},M33:{nifty_500_above_50_day:D.breadth.broad.map(r=>[r[0],r[3]])},
  M19:{by_week_the_750:D.highs?.weeks||[]},M20:{by_day:D.highs?.days||[]},M29:{twelve_months:D.sizes.year},R4:{five_sizes:D.sizes.since},
  R5:{gap_by_day:D.gap?.rows||[],five_gaps:(D.gap?.cases||[]).map(c=>[c.from,c.to||'open',0,c.index,c.middle,c.to?c.caught_up?'caught up':'did worse':'open'])},
  R13:{middle_case:(D.kept_for||[]).map(r=>[r.years,r.below,r.middle,r.index])},R15:{medicines_past_year:D.leads?.rows||[]},R6b:{back_at_the_old_high:D.come?.rows||[]},
  P20b:{lead_by_month_end:(D.strong?.rows||[]).map(r=>[r[0],null,r[1],null,r[2]])},R7:{by_years_kept:D.years_kept},R7b:{by_starting_month:D.start?.rows},
  R8:{ten_falls:(D.falls||[]).map(f=>[f.record,f.day,f.further,f.lowest,f.year_later,f.back,f.months])},R8b:{by_year:D.year?.rows},R9:{three_years_ending:D.saving?.[3]?.rows||[]},
  R20:{one_hundred_squares:(D.y2010?.rows||[]).map(v=>['',0,v])},Y:{rows:D.by_year.rows,pairs:D.by_year.pairs},
  N:{price_profit:D.profit?.rows,by_quarter:D.earning?.rows||[],fifths:(D.earning?.fifths?.rows||[]).map((v,i)=>[['profit fell most','second','third','fourth','profit grew most'][i],v]),by_day:D.breadth.market,
    hundred:(D.mine?.bars||[]).map((v,i)=>[i+1,v]),since_record:(D.since_record?.rows||[]).map((n,i)=>[['halved or worse','\u221250 to \u221230','\u221230 to \u221220','\u221220 to \u221210','\u221210 to 0','0 to +10','+10 to +20','+20 to +50','+50 to +100','doubled or better'][i],n]),
    industries:D.sectors.rows,by_size:D.sizes.above.map(r=>[r[0],r[1],r[2],r[1]-r[2],r[3],r[4],r[5]]),band:D.breadth.band.market,band500:D.breadth.band.broad,size_days:[END,D.sizes.month_ago],mine:D.mine},
  U:{gap:D.gap?.usual,save:D.saving?.[3]?.usual,stuck:D.stuck}};
const S=(k,n)=>{const v=FACTS[k][n];if(!v||Array.isArray(v)&&!v.length)throw Error('no figures: '+k+' '+n);return v},S0=(k,n)=>FACTS[k]?.[n]||[];
/* late is judged by the reader's hour, as on the Dashboard: a day's prices are due by nine the next morning, Indian time */
const step=(d,n)=>iso(new Date(+dt(d)+n*864e5)),isDay=d=>{const w=dt(d).getUTCDay();return w>0&&w<6&&!D.shut.includes(d)},NOWT=new Date(Date.now()+198e5).toISOString().slice(0,16);
const LATE=(()=>{if(FIGURES._busy)return 0;let n=0,to=step(NOWT.slice(0,10),NOWT.slice(11)>='09:00'?-1:-2);for(let s=step(END,1);s<=to&&n<60;s=step(s,1))if(isDay(s))n++;return n})();
const gone=(what,is)=>`The ${what} of ${longDay(END)} has not arrived${is?`; the last one is of ${longDay(is)}`:''}.`,many=(what,is)=>`The ${what} of ${longDay(END)} have not arrived; the last ones are of ${longDay(is)}.`;
/* each answer is written on its own: when one cannot be, its places say what is not here and the others stand */
const told=(what,ids,f)=>{try{f()}catch(e){console.warn(ids[0],e.message);ids.forEach((k,i)=>put(k,i?'':LATER+what+'.'))}};
/* the rows; late: what the page says when a line of days ends before the prices do */
const held=(k,n,c,what='figure')=>{const R=[...S(k,n)],z=R.at(-1)[0];R.late=typeof z==='string'&&z.length===10&&z<END?gone(what,z):'';return R};
const REC=D.base?longDay(D.base)+'\u00a0'+D.base.slice(0,4):'the record',full=s=>longDay(s)+'\u00a0'+s.slice(0,4);
/* the day these counts start from is called by its date ("record day" is the day of a dividend, S422). Until a higher close comes, in the Nifty 500 or in the Nifty Total Market, it is also the day of the highest one */
const TOPDAY=(R=>{const top=R.find(r=>r[0]===D.base)?.[1];return!!D.base&&D.wait?.record===D.base&&!R.some(r=>r[1]>top)})(D.breadth.market||[]),PEAK=REC+(TOPDAY?', the day of its highest close':'');
/* one line under a picture, before how to read it */
const note=(id,t)=>{if(!t)return;const h=$('#'+id);let u=$('.under',h);if(!u){u=el('div','under');h.append(u)}u.prepend(el('p','read miss',t))};
/* every picture is drawn on its own: when one cannot be drawn the others stand, and its place says why */
const safe=(id,f)=>QUEUE.guard(f,e=>{const h=$('#'+id);console.warn(id,e.message);if(h)h.replaceChildren(el('p','read miss','This picture is not drawn: its figures have not arrived.'))});
/* a year is over when no weekday is left in it */
const yearOf=s=>+s.slice(0,4),OPENYEAR=(()=>{const d=dt(END);do d.setUTCDate(d.getUTCDate()+1);while(d.getUTCDay()%6===0);return d.getUTCFullYear()===yearOf(END)?yearOf(END):0})();
/* a year that is not over is drawn, and never counted with the others */
const overYears=ys=>ys.filter(y=>(y[0]??y)!==OPENYEAR);
const pickYear=ys=>ys.length>1&&OPENYEAR&&+END.slice(5,7)<4?ys.length-2:ys.length-1,
  deepYear=ys=>ys.length>1&&ys.at(-1)[1]<ys.at(-2)[1]?ys.length-1:pickYear(ys);   // early in a year the last whole one, unless this one has already fallen deeper
/* the same day some months before */
const back=m=>{const d=dt(END),n=d.getUTCDate();d.setUTCDate(1);d.setUTCMonth(d.getUTCMonth()-m);d.setUTCDate(Math.min(n,new Date(Date.UTC(d.getUTCFullYear(),d.getUTCMonth()+1,0)).getUTCDate()));return iso(d)};
/* a frame made for today's figures grows when others need more room */
const wide=([lo,hi],V)=>{V=V.filter(v=>v!=null&&isFinite(v));return[Math.min(lo,...V),Math.max(hi,...V)]};
/* m the market; p a part of it, or its second figure, beside it; i read beside it; a a usual figure */
const C={m:'var(--mkt)',p:'var(--mktp)',i:'var(--ink)',a:'var(--ink2)'},TC={m:'var(--mkt-t)',p:'var(--mkt-t)',i:'var(--ink)',a:'var(--ink2)'};
const tm=s=>+dt(s.length===7?s+'-28':s),mon=s=>MON[+s.slice(5,7)-1].slice(0,3)+' '+s.slice(0,4);
const mi=v=>v<0?'\u2212':'',nf=(v,p=0)=>v==null?NA:mi(v)+inIN(Math.abs(v),p);
const sn=(v,p=1)=>v==null?NA:(v>0?'+':'')+nf(v,p);
/* rupees: lakh crore from one lakh crore up */
const rs=v=>v==null?'not out':(v>0?'+':mi(v))+'\u20B9'+(Math.abs(v)>=99999?(Math.abs(v)/1e5).toFixed(2)+'\u00a0lakh\u00a0Cr':Math.round(Math.abs(v)).toLocaleString('en-IN')+'\u00a0Cr');
const lk=v=>v==null?'not out':(v>0?'+':mi(v))+'\u20B9'+(Math.abs(v)/1e5).toFixed(2)+'\u00a0lakh\u00a0Cr';
const nm='style="font-size:var(--pic-name);font-weight:600;fill:var(--ink)"',col=c=>`style="font-size:var(--pic-name);font-weight:600;fill:${TC[c]};${HL}"`,big=c=>`style="fill:${TC[c]};${HL}"`; /* words beside a line keep a rim of the ground: a scale line never runs through them */
const apart=(a,d)=>{a.sort((p,q)=>p.y-q.y);for(let k=0;k<40;k++)for(let i=1;i<a.length;i++){const o=d-(a[i].y-a[i-1].y);if(o>0){a[i-1].y-=o/2;a[i].y+=o/2}}return a};
/* the pieces of a dated line, broken where there is no figure */
const pieces=(R,k,x,y)=>{const out=[];let c=[];R.forEach((r,i)=>{if(r[k]==null){if(c.length>1)out.push(c);c=[]}else c.push([x(i),y(r[k])])});if(c.length>1)out.push(c);return out};
const draw=(pts,c,w=2.25)=>`<path class="line" d="${pathOf(pts)}" style="stroke:${C[c]};stroke-width:${w}"/>`;
const area=(pts,y0,c,p)=>`<path d="${pathOf([[pts[0][0],y0],...pts,[pts.at(-1)[0],y0]])}Z" style="fill:color-mix(in srgb,${C[c]} ${p}%,transparent)"/>`;
/* the years under a dated line */
const years=(t0,t1,x,h,w)=>{let s='';const a=new Date(t0).getUTCFullYear(),b=new Date(t1).getUTCFullYear(),px=(x(t1)-x(t0))/(b-a||1),st=[1,2,3,5,10].find(k=>k*px>=46)||10;
  for(let q=a+1;q<=b;q++)if((b-q)%st===0){const X=x(Date.UTC(q,0,1));if(X>w-20)continue;s+=VL(X,h-24,h-19,'stroke:var(--ink2);stroke-width:1')+T(Math.max(X,18),h-6,q,'ax num','middle')}return s};
/* ---------- a chart with dates along x. s: [{k column, n name, c colour, w width, f format, e end label}] ---------- */
/* "20 to 30%", and "70% or more" */
const pct1=t=>/ or more$/.test(t)?String(t).replace(/ or more$/,'% or more'):t+'%';
function lines(id,o){
  const R=o.rows,n=R.length,X=R.map(r=>tm(r[0])),t0=X[0],t1=X[n-1];
  const read=i=>({h:o.mon?mon(R[i][0]):day(R[i][0],{y:1}),r:[...o.s.map(s=>[C[s.c],(s.f||sg)(s.v?s.v(R[i][s.k]):R[i][s.k]),s.rn||s.n,(s.w||2.25)<3?'thin':'']),...(o.more?o.more(R[i]):[])]});
  frame($('#'+id),{n,near:true,read:'Read the chart by date',label:o.label,tip:read,how:o.how,cap:o.cap,table:o.table,
    draw(w,g){const sm=w<560,h=sm?(o.hs||240):(o.h||330),l=sm?g+(o.ls||42):(o.l||46),r=sm?g+(o.rs??70):(o.r??112),t=o.t||14,b=28,[lo,hi]=wide(o.dom,R.flatMap(q=>o.s.map(z=>q[z.k]))),x=q=>l+(w-l-r)*(q-t0)/(t1-t0),xi=i=>x(X[i]),y=q=>t+(h-t-b)*(hi-q)/(hi-lo);let s=o.behind?o.behind(x,y,{w,h,t,b,l,r,sm,g}):'';
      o.ticks.forEach(q=>{const c=q===(o.zero??0)?'base':'grid';s+=sm?H(0,w,y(q),c)+T(g,y(q)-4,o.tf(q),'ax num'):H(l,w-r,y(q),c)+T(l-8,y(q)+5,o.tf(q),'ax num','end')});
      s+=dates(t0,t1,x,h,w);if(o.fill)pieces(R,o.fill.k,xi,y).forEach(p=>s+=area(p,y(o.fill.to),o.fill.c,o.fill.p));
      o.s.forEach(q=>{const p=pieces(R,q.k,xi,y);p.forEach(a=>s+=draw(a,q.c,q.w));if(p.length)s+=tip(...p.at(-1).at(-1),C[q.c])});
      if(r>30){const two=o.s.some(q=>q.e),E=apart([...o.s.filter(q=>q.n).map(q=>({q,y:pieces(R,q.k,xi,y).at(-1).at(-1)[1]})),/* the usual value, apart from the newest one: on 7 April 2025 they stood on each other */...o.us==null?[]:[{q:{e:(o.uf||sg)(o.us),n:'usual',c:'a',soft:1},y:y(o.us)}]],two?38:19);if(o.us!=null)s+=H(l,w-r,y(o.us),'base');
        const top=Math.min(...E.map(e=>e.y-(two?10:0))),low=Math.max(...E.map(e=>e.y+(two?18:4)));const mv=top<16?16-top:low>h-30?h-30-low:0,on=z=>sm?z.replace('style="',`style="${HL};`):z;
        E.forEach(({q,y:Y})=>{/* the highest under the edge, the lowest clear of the years on the axis, whichever way the whole was moved */Y=Math.max(two?26:16,Math.min(h-30-(two?18:4),Y+mv));s+=q.e?T(w-r+9,Y-2,q.e,q.soft?'n num':'v num','start',on((q.soft?col:big)(q.c)))+T(w-r+9,Y+15,sm?(q.ns||q.n):q.n,'n','start',on(col(q.c))):T(w-r+9,Y+5,sm?(q.ns||q.n):q.n,'n','start',on(col(q.c)))})}
      s+=o.front?o.front(x,y,{w,h,t,b,l,r,sm,g}):'';
      return{h,svg:s+'<g class="cur"></g>',top:0,bot:h,pts:R.map((q,i)=>[xi(i),h/2]),cur:i=>VL(xi(i),t,h-b)+o.s.map(q=>R[i][q.k]==null?'':tip(xi(i),y(R[i][q.k]),C[q.c])).join('')}}});
  note(id,R.late);
}
/* ---------- upright bars, one or two for each place on x ---------- */
function cols(id,o){
  const R=o.rows,n=R.length,K=o.lap?1:o.s.length,read=o.tip||(i=>({h:o.h1?o.h1(R[i],i):String([].concat(o.x(R[i],i,0)).join(' ')),r:o.s.map(z=>[C[z.of?z.of(R[i],i):z.c],z.f?z.f(R[i][z.k]):(z.lab||of)(R[i][z.k]),z.n||'','sq'])}));
  frame($('#'+id),{...(read?{n,near:true,...(o.home==null?{}:{rest:read(o.home)}),tip:read,read:'Read the bars one by one'}:{}),label:o.label,how:o.how,cap:o.cap,table:o.table,
    draw(w,g){const sm=w<560,h=sm?(o.hs||230):(o.h||290),ax=o.ticks.length>1,l=sm?g+(ax?(o.ls||34):0):(ax?(o.l||46):0),r=sm?g:4,t=sm?Math.max(18,o.t||22):o.t||22,b=o.b||26,cw=(w-l-r)/n,bw=Math.min(o.bw||26,cw<8?cw*(n>120?.9:.7)/K:(cw-(sm?3:8))/K-(K>1?1:0)),[lo,hi]=wide(o.dom,R.flatMap(q=>o.s.map(z=>q[z.k]))),y=q=>t+(h-t-b)*(hi-q)/(hi-lo),x=i=>l+cw*(i+.5);let s=o.behind?o.behind(y,{w,l,r,sm}):'';
      o.ticks.forEach(q=>{const c=q===0?'base':'grid';s+=sm?H(0,w,y(q),c)+(ax?T(g,y(q)-4,o.tf(q),'ax num'):''):H(l,w-r,y(q),c)+(ax?T(l-8,y(q)+5,o.tf(q),'ax num','end'):'')});
      R.forEach((q,i)=>{o.s.forEach((z,k)=>{const v=q[z.k];if(v==null)return;const X=o.lap?x(i)-bw/2:x(i)-(bw*K+(K-1)*2)/2+k*(bw+2),Y=Math.min(y(0),y(v)),hh=Math.max(1.5,Math.abs(y(v)-y(0))),cl=z.of?z.of(q,i):z.c;
          s+=`<rect class="mark" x="${X.toFixed(1)}" y="${Y.toFixed(1)}" width="${Math.max(.8,bw).toFixed(1)}" height="${hh.toFixed(1)}" rx="${bw>6?2:0}" style="fill:${C[cl]}"/>`;
          if(z.lab&&(!z.only||z.only(q,i,sm)))s+=T(X+bw/2,v<0||o.down?Y+hh+16:Y-6,z.lab(v),'v num','middle',`style="font-size:var(--pic-name);fill:${TC[cl]}"`)});
        const L=o.x(q,i,sm);if(L)s+=(Array.isArray(L)?L:[L]).map((e,j)=>T(/* a new year begins in the last bar: its number stays on the picture */Math.min(x(i),w-(sm?g:0)-String(e).length*4.5),h-b+20+j*17,e,'ax n num','middle')).join('')});
      s+=o.front?o.front(x,y,{w,h,t,b,l,r,sm,g,cw}):'';
      return{h,svg:s+'<g class="cur"></g>',top:0,bot:h,pts:R.map((q,i)=>[x(i),h/2]),cur:i=>`<rect x="${(x(i)-cw/2+.5).toFixed(1)}" y="${t-4}" width="${(cw-1).toFixed(1)}" height="${h-t-b+8}" rx="2" style="fill:none;stroke:var(--ink);stroke-width:1.5"/>`}}});
  note(id,R.late);
}
/* ---------- named rows with one or two bars from zero ---------- */
function hbar(id,o){
  const R=o.rows,K=o.s.length,tipf=o.tip||(i=>({h:o.name(R[i],0)+(o.sub?' '+o.sub(R[i]):''),r:o.s.map(z=>[C[z.of?z.of(R[i],i):z.c],(z.f||sg)(R[i][z.k])+(z.u||''),z.n||'',z.open?'sq hol':'sq'])})),V=R.flatMap(r=>o.s.map(z=>r[z.k])).filter(v=>v!=null),lo=Math.min(0,...V),hi=Math.max(0,...V);
  frame($('#'+id),{label:o.label,how:o.how,cap:o.cap,table:o.table,n:R.length,near:true,rest:tipf(o.home||0),tip:tipf,read:'Read row by row',
    draw(w,g){const sm=w<560,side=!sm||o.side,nw=side?(sm?o.side:o.nw||176):0,L=g+nw,W=w-g,bh=o.bh||(sm?15:16),hd=side?0:21,pad=o.pad??(sm?9:10),row=hd+K*(bh+3)+pad*2-3,la=lo<0?(o.la||54):0,lb=o.lb||58,x=v=>L+la+(v-lo)/(hi-lo||1)*(W-L-la-lb),t=o.top||2;let s='';
      R.forEach((r,i)=>{const y0=t+i*row,yb=y0+pad+hd;s+=H(g,W,y0,'grid')+T(g,side?y0+row/2+(o.sub?-3:5):y0+pad+12,o.name(r,sm),'n','start',nm)+(o.sub?(side?T(g,y0+row/2+15,o.sub(r)):T(W,y0+pad+12,o.sub(r),'','end')):'');
        o.s.forEach((z,k)=>{const v=r[z.k],Y=yb+k*(bh+3);if(v==null){s+=T(x(0)+6,Y+bh/2+5.5,'not in yet');return}const a=x(Math.min(0,v)),c=z.of?z.of(r,i):z.c,q=Math.max(1.5,Math.abs(x(v)-x(0)));s+=(z.open?`<rect x="${(a+1).toFixed(1)}" y="${(Y+1).toFixed(1)}" width="${Math.max(1,q-2).toFixed(1)}" height="${bh-2}" rx="2" style="fill:none;stroke:${C[c]};stroke-width:2"/>`:`<rect class="mark" x="${a.toFixed(1)}" y="${Y.toFixed(1)}" width="${q.toFixed(1)}" height="${bh}" rx="2" style="fill:${C[c]}"/>`)+T(v<0?a-6:a+q+6,Y+bh/2+5.5,(z.f||sg)(v),'num',v<0?'end':'start',col(c))})
        s+=VL(x(0),yb-3,yb+K*(bh+3),'stroke:var(--ink);stroke-width:1.5')});
      const h=t+R.length*row;return{h:h+2,svg:s+H(g,W,h,'grid')+'<g class="cur"></g>',top:0,bot:h,pts:R.map((r,i)=>[w/2,t+(i+.5)*row]),cur:i=>`<rect x="${g-6}" y="${t+i*row+2}" width="${W-g+12}" height="${row-4}" rx="4" style="fill:none;stroke:var(--ink);stroke-width:1.5"/>`}}});
}
/* ---------- today beside a usual day, one scale for all rows ---------- */
function ranges(id,o){
  const R=o.rows,[lo,hi]=wide(o.dom,R.flatMap(r=>Object.values(o.get(r)))),f=o.f,tipf=i=>{const e=o.get(R[i]);return{h:o.name(R[i]),r:[['var(--mkt)',f(e.now),o.nw||'now','dia'],...(e.then==null?[]:[['var(--mkt)',f(e.then),o.tw,'dia hol']]),[null,f(e.usual),'usual'],[null,f(e.lo)+' to '+f(e.hi),'8 days in 10']]}};
  frame($('#'+id),{n:R.length,near:true,rest:tipf(0),tip:tipf,read:'Read row by row',label:o.label,how:o.how,cap:o.cap,
    draw(w,g){const sm=w<560,nw=sm?0:(o.nmw||176),L=g+nw+(sm?6:20),W=w-g-(sm?6:20),row=sm?88:76,x=v=>L+(v-lo)/(hi-lo)*(W-L);let s='';
      R.forEach((r,i)=>{const y0=i*row,y=y0+(sm?52:38),e=o.get(r),X=x(e.now);s+=H(g,w-g,y0+.5,'grid')+T(g,sm?y0+20:y+4,o.name(r),'n','start',nm)+(e.sub?(sm?T(w-g,y0+20,e.sub,'','end'):T(g,y+20,e.sub)):'');
        s+=H(L-6,W+6,y,'base')+`<rect x="${x(e.lo).toFixed(1)}" y="${y-5}" width="${(x(e.hi)-x(e.lo)).toFixed(1)}" height="10" rx="2" style="fill:color-mix(in srgb,var(--ink2) 34%,var(--bg))"/>`+VL(x(e.usual),y-9,y+9,'stroke:var(--ink);stroke-width:3');
        s+=`<rect x="${(X-6).toFixed(1)}" y="${y-6}" width="12" height="12" transform="rotate(45 ${X.toFixed(1)} ${y})" style="fill:var(--mkt);stroke:var(--bg);stroke-width:2"/>`;
        s+=T(Math.max(L+(i?14:o.nw?46:14),Math.min(W-14,X)),y-13,(i?'':(o.nw||'now')+' ')+f(e.now),'v num','middle',big('m'));
        const u=x(e.usual),lab=[[x(e.lo),f(e.lo),'middle',0],[x(e.hi),f(e.hi),'middle',0]].filter(q=>Math.abs(q[0]-u)>(i?30:52));
        s+=T(u,y+25,(i?'':'usual ')+f(e.usual),'n num','middle')+lab.map(q=>T(q[0],y+25,q[1],'num',q[2])).join('')});
      const h=R.length*row;return{h:h+2,svg:s+H(g,w-g,h,'grid')+'<g class="cur"></g>',top:0,bot:h,pts:R.map((r,i)=>[w/2,(i+.5)*row]),cur:i=>`<rect x="${Math.max(1,g-6)}" y="${i*row+3}" width="${w-2*Math.max(1,g-6)}" height="${row-5}" rx="4" style="fill:none;stroke:var(--ink);stroke-width:1.5"/>`}}});
}
/* ---------- panels that hang from zero, one above the other, read together ---------- */
function hang(id,o){/* pt: the lines are points apart, not a change in % */
  const mk=o.pt?(v,d=1)=>sg(v,d).replace('%',''):sg,nil=o.pt?'0':'0%',R=o.rows,n=R.length,X=R.map(r=>tm(r[0])),t0=X[0],t1=X[n-1],P=o.p,read=i=>({h:o.mon?mon(R[i][0]):day(R[i][0],{y:1}),r:P.map(p=>[C[p.c],(R[i][p.k]===0?nil:mk(R[i][p.k]))+(o.pt?' points':''),p.rn,'thin'])});
  frame($('#'+id),{n,near:true,tip:read,read:'Read both pictures by date',label:o.label,how:o.how,cap:o.cap,table:o.table,
    draw(w,g){const sm=w<560,ph=sm?(o.hs||118):(o.hp||140),hd=sm?44:30,l=sm?g+38:46,r=sm?g+4:8,b=26,x=q=>l+(w-l-r)*(q-t0)/(t1-t0),[lo,hi]=wide([o.lo,o.hi||0],R.flatMap(q=>P.map(p=>q[p.k]))),y=(j,v)=>j*(ph+hd)+hd+ph*(hi-v)/(hi-lo);let s='';const h=P.length*(ph+hd)+b;
      const beside=o.beside&&P.every(p=>(p.t.length+p.now.length)*8+16<w-2*g);P.forEach((p,j)=>{const y0=j*(ph+hd);s+=T(g,y0+16,p.t,'n','start',nm)+(sm?T(beside?w-g:g,beside?y0+16:y0+34,p.now,'n',beside?'end':'start',col(p.c)):T(w-r,y0+16,p.now,'n','end',col(p.c)));
        o.ticks.forEach(q=>{s+=sm?H(0,w,y(j,q),q?'grid':'base')+(q||beside?T(g,y(j,q)-4,q?mk(q,0):nil,'ax num'):''):H(l,w-r,y(j,q),q?'grid':'base')+T(l-8,y(j,q)+5,q?mk(q,0):nil,'ax num','end')});
        pieces(R,p.k,i=>x(X[i]),v=>y(j,v)).forEach(a=>s+=area(a,y(j,0),p.c,24)+draw(a,p.c,2));const e=R[n-1];s+=tip(x(t1),y(j,e[p.k]),C[p.c]);s+=p.front?p.front(x,v=>y(j,v),sm):''});
      s+=dates(t0,t1,x,h,w);
      return{h,svg:s+'<g class="cur"></g>',top:0,bot:h,pts:X.map(q=>[x(q),h/2]),cur:i=>P.map((p,j)=>VL(x(X[i]),y(j,hi),y(j,lo))+tip(x(X[i]),y(j,R[i][p.k]),C[p.c])).join('')}}});
  note(id,R.late);
}

/* ---------- pieces brought from samples 2 and 3 ---------- */
const MK='var(--mkt)',MP='var(--mktp)',ML='var(--mktl)',IN='var(--ink)',I2='var(--ink2)',HL=HALO(4);
const n0=v=>v==null?NA:(v<0&&v>-.5?'0':(v<0?'\u2212':'')+Math.abs(v).toFixed(0)),n1=v=>v==null?NA:(v<0?'\u2212':'')+Math.abs(v).toFixed(1),p1=v=>v==null?NA:(v>0?'+':v<0?'\u2212':'')+Math.abs(v).toFixed(1);
const box=(x,y,w,h,s)=>`<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${Math.max(.5,w).toFixed(1)}" height="${Math.max(.5,h).toFixed(1)}" style="${s}"/>`;
const rim=(x,y,w,h)=>`<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${w.toFixed(1)}" height="${h.toFixed(1)}" rx="3" style="fill:none;stroke:var(--ink);stroke-width:1.5"/>`;
const dia=(x,y,r=6.5,open)=>`<path d="M${x.toFixed(1)} ${(y-r).toFixed(1)}l${r} ${r}l${-r} ${r}l${-r} ${-r}z" style="${open?'fill:var(--bg);stroke:var(--mkt);stroke-width:2':'fill:var(--mkt);stroke:var(--bg);stroke-width:2;paint-order:stroke'}"/>`;
const bold=(x,y,t,a='start',c='var(--ink)',s='')=>T(x,y,t,'n',a,`style="font-weight:600;fill:${c};${s}"`),ax=(x,y,t,a='start')=>T(x,y,t,'num ax',a);
const CUR='<g class="cur"></g>';
/* months under a short dated line, years under a long one */
const dates=(t0,t1,x,h,w)=>{if(t1-t0>1.6*31557600000)return years(t0,t1,x,h,w);let s='';const px=(x(t1)-x(t0))/((t1-t0)/2629800000),st=[1,2,3,4].find(k=>k*px>=44)||6,a=new Date(t0);for(let y=a.getUTCFullYear(),m=a.getUTCMonth()+1;;m++){const t=Date.UTC(y,m,1);if(t>t1)break;const k=new Date(t).getUTCMonth();if(k%st)continue;const X=x(t);if(X>w-14)continue;s+=VL(X,h-24,h-19,'stroke:var(--ink2);stroke-width:1')+T(X,h-6,k?MON[k].slice(0,3):new Date(t).getUTCFullYear(),'ax num','middle')}return s};
/* rows, each with several small pictures beside each other (sample 3) */
function rows(id,o){
  const R=o.rows,n=R.length;
  frame($('#'+id),{n,near:true,read:'Read the picture row by row',label:o.label,how:o.how,cap:o.cap,tip:o.tip,rest:o.tip(o.home||0),
    draw(w,g){const sm=w<560,per=sm?2:o.panels.length,nw=sm?92:o.nw,bh=o.bh,rh=bh+2+o.gap+(sm?14:12),hd=26,W=w-2*g;let s='',top=0;const at=[];
      for(let k=0;k<o.panels.length;k+=per){const P=o.panels.slice(k,k+per),gp=22,pw=(W-nw-gp*(P.length-1))/P.length;if(k)top+=22;at.push(top+hd);
        P.forEach((p,j)=>s+=T(g+nw+j*(pw+gp),top+14,p.short&&p.head.length*7.2>pw?p.short:p.head));top+=hd;s+=H(g,w-g,top-4);
        R.forEach((r,i)=>{const y=top+i*rh,yb=y+(rh-bh-2)/2,nm=o.name(r),two=sm&&nm.length>12&&nm.includes(' '),q=two?[nm.slice(0,nm.lastIndexOf(' ')),nm.slice(nm.lastIndexOf(' ')+1)]:[nm];
          q.forEach((t,m)=>s+=bold(g,y+rh/2+5-(q.length-1)*8+m*16,t));if(i)s+=H(g,w-g,y);
          P.forEach((p,j)=>{const a=g+nw+j*(pw+gp),pl=p.lo<0?p.room:0,pr=p.lo<0?2:p.room,z=v=>a+pl+(pw-pl-pr)*(v-p.lo)/(p.hi-p.lo),[v,words]=p.v(r),x=Math.min(z(0),z(v)),L=Math.max(1.5,Math.abs(z(v)-z(0)));
            s+=`<rect class="mark" x="${x.toFixed(1)}" y="${yb.toFixed(1)}" width="${L.toFixed(1)}" height="${bh}" rx="2"/>`+bold(v<0?x-6:x+L+6,yb+bh/2+5,words,v<0?'end':'start');if(p.lo<0)s+=VL(z(0),y+4,y+rh-4,'stroke:var(--ink);stroke-width:1.25')})});
        top+=n*rh}
      const h=top+4,e=Math.max(1,g-8);return{h,svg:s+CUR,pts:[...R.map((r,i)=>[w/2,at[0]+(i+.5)*rh]),...at.slice(1).flatMap(t=>R.map((r,i)=>[w/2,t+(i+.5)*rh]))],top:0,bot:h,cur:i=>at.map(t=>rim(e,t+i*rh+1,w-2*e,rh-3)).join('')}}});
}
/* the first screen: n in a row, from worst to best; filled: worse than you */
function standing(id,n,k,left,right,label){
  frame($('#'+id),{label,draw(w,g){const p=(w-2*g)/n,h=44,bw=Math.max(1.2,p-(n>50?1:2));let s='';for(let i=0;i<n;i++)s+=box(g+i*p,6,bw,16,`fill:${i<k?MK:'var(--hair)'}`);
    const x=g+k*p-.5;return{h,svg:s+dia(Math.max(6,x),14,8)+T(g,h-4,left)+T(w-g,h-4,right,'','end')}}});
}

/* ================= TODAY ================= */
function today(){
  safe('c-you1',()=>{const k=D.mine.worse;standing('c-you1',100,k,'worst share','best',`Of 100 shares ${k} did worse than a fall of 25% over the last 12 months.`)});
  safe('c-you2',()=>{const R=held('R9','three_years_ending',[1]),v=R.at(-1)[1],k=Math.round(R.filter(r=>r[1]<v).length/R.length*100);standing('c-you2',100,k,'worst three years','best',`Of 100 stretches of three years ${k} gave less than this one.`)});
  safe('c-you3',()=>{const Y=held('R8b','by_year',[1]),Z=Y[deepYear(Y)],deep=Z[1],k=Y.filter(r=>r[1]<deep).length;standing('c-you3',Y.length,k,'deepest year','mildest',`The years since ${Y[0][0]} in the order of their deepest fall: ${k} of ${Y.length} fell deeper than ${Z[0]}.`)});
}
/* the wait: the page's one large scene (S365). The page ends at the 0% line; from there every fall hangs into the dark ground, this wait strongest.
   --sky, in market.css, is the light strip above the line, where the months of each wait stand; the dark below it is drawn there too */
const SEEN=[]; // who watches the dark ground: the tabs and the slim bar
function wait(){
  const R=held('R1','nifty_500_and_fall_from_record',[1,2],'close'),W=S('R1','waits_of_a_year_or_more'),n=R.length,X=R.map(r=>tm(r[0])),t0=X[0],t1=X[n-1],host=$('#c-wait'),isOpen=v=>v[1]===OPEN,
    /* the wait this page is about: the one that runs, or the last one when it is over */LAST=W.find(isOpen)||W.reduce((a,b)=>b[0]>a[0]?b:a),mths=v=>Math.round(v[2])+(isOpen(v)?' so far':''),read=i=>({h:day(R[i][0],{y:1}),r:[[MK,R[i][2]===0?'0%':sg(R[i][2]),'from its record','band'],[null,nf(R[i][1]),'Nifty 500']]});
  frame(host,{n,near:true,tip:read,read:'Read the index by date',label:`How far the Nifty 500 was below its record since ${MON[+R[0][0].slice(5,7)-1]} ${R[0][0].slice(0,4)}, and its ${num(W.length)} waits of a year or more: ${and(W.map(mths))} months.`,
    how:'0% is the record so far. The number over a gap is the wait for the next record, in months. <span class="wide">Week ends; daily for the last 260 days.</span>',
    table:{head:['Record set on','Next record on','Months','Deepest fall'],rows:W.map(r=>[day(r[0],{y:1}),isOpen(r)?r[1]:day(r[1],{y:1}),String(r[2]),sg(r[3])])},
    draw(w,g){const sm=phone.matches,t=parseFloat(getComputedStyle(host).getPropertyValue('--sky')),h=sm?t+376:t+414,r=sm?8:0,b=28,lo=-71,x=q=>(w-r)*(q-t0)/(t1-t0),y=v=>t+(h-t-b)*v/lo,P=R.map((q,i)=>[x(X[i]),y(q[2])]),mix=k=>`fill:color-mix(in srgb,${MK} ${k}%,var(--bg))`;
      /* a fall of this wait or of the two longer ones is drawn again over the rest, stronger */
      const fall=(p,k)=>`<path d="${pathOf([[p[0][0],y(0)],...p,[p.at(-1)[0],y(0)]])}Z" style="${mix(k)}"/>`,ends=v=>{const i=R.findIndex(q=>q[0]>=v[0]),j=isOpen(v)?-1:R.findIndex(q=>q[0]>=v[1]);return[i,j<0?n-1:j]},span=v=>{const [i,j]=ends(v);return P.slice(i,j+1)},low=v=>{const [i,j]=ends(v);return R.slice(i,j+1).reduce((a,b)=>b[2]<a[2]?b:a)};
      /* theme_check: fz follows the picture's own width */const fz=sm?24:Math.min(40,w/31),deep=`style="font-size:${fz}px;font-weight:var(--w-big);font-stretch:88%;letter-spacing:-.01em;fill:var(--ink);paint-order:stroke;stroke:var(--bg);stroke-width:5px;stroke-linejoin:round"`;
      let up='',say='',dn=fall(P,34);W.filter(v=>v[2]>50&&v!==LAST).forEach(v=>dn+=fall(span(v),62));dn+=fall(span(LAST),100);
      [-20,-40,-60].forEach(v=>dn+=H(0,w,y(v))+(sm?ax(x(tm('2017-10-10')),y(v)-4,sg(v,0),'middle'):ax(-10,y(v)+5,sg(v,0),'end')));
      dn+=draw(P,'m',sm?1.25:1.75)+years(t0,t1,x,h,w);
      W.filter(v=>v[2]>50&&v!==LAST).map(low).forEach(q=>say+=T(x(tm(q[0]))+(sm?8:14),y(q[2])+(sm?6:7),sg(q[2],0),'num','start',deep));
      {const q=low(LAST);say+=T(sm?w-r:x(tm(q[0])),y(q[2])+(sm?30:44),sg(q[2]),'num',sm?'end':'middle',deep)}
      if(!sm)up+=ax(-10,t-5,'0%','end');
      W.forEach(v=>{const now=v===LAST,long=v[2]>50&&!now,a=x(tm(v[0]))+1,e=x(isOpen(v)?t1:tm(v[1]))-1,c=(a+e)/2,C0=Math.max(c,sm?42:0),Y=t-(sm?8:11),m=Math.round(v[2]),k=now?5:long?3:1.5;
        up+=`<rect x="${a.toFixed(1)}" y="${(Y-k/2).toFixed(1)}" width="${(e-a).toFixed(1)}" height="${k}" style="fill:var(--${now||long?'mkt':'ink2'})"/>`;
        if(long)up+=T(C0,Y-(sm?26:41),'from '+v[0].slice(0,4),'n','middle')+(sm?bold(C0,Y-9,m+' months','middle'):T(C0,Y-14,m+' months','num','middle',`style="font-size:var(--pic-big);font-weight:600;fill:var(--ink)"`));
        else if(now)up+=sm?T(w-r,Y-28,m+(isOpen(v)?' so far':' months'),'num','end',`style="font-size:var(--pic-big);font-weight:var(--w-big);fill:var(--mkt-t)"`):T(e+1,Y-(w<1200||W.some(q=>q!==LAST&&q[2]<=50&&(x(tm(q[0]))+x(tm(q[1])))/2>e-200)?38:14),m+' months'+(isOpen(v)?' so far':''),'num','end',`style="font-size:var(--pic-big);font-weight:var(--w-big);fill:var(--mkt-t)"`);
        else up+=T(c,Y-(sm?9:14),m,'n num','middle',`style="font-size:var(${sm?'--pic-name':'--pic-fig'});font-weight:600"`)});
      return{h,svg:up+`<g class="night">${dn}${tip(...P.at(-1),'var(--ink)')}${CUR}${say}</g>`,top:0,bot:h,pts:P.map(p=>[p[0],h/2]),cur:i=>VL(P[i][0],y(0),h-b,'stroke:var(--ink);stroke-width:1.5')+tip(P[i][0],P[i][1],'var(--ink)')}}});
  note('c-wait',R.late);
  /* the dark ground: from the line down, under the picture, its line and its table, to both edges of the window */
  const sea=el('i','sea');host.prepend(sea);$('.under',host).classList.add('night','on-sea');SEEN.forEach(o=>{o.disconnect();o.observe(sea)});
}
function profits(){
  const less=v=>v==null?null:v-100,went=v=>Math.abs(v)<.05?'did not move':(v<0?'fell ':'rose ')+un(v);
  safe('c-profit',()=>{const R=held('N','price_profit',[1,2,3]),Z=R.at(-1);lines('c-profit',{rows:R,label:`From ${longDay(R[0][0])} ${R[0][0].slice(0,4)} to ${longDay(Z[0])} ${Z[0].slice(0,4)} the price of the Nifty Total Market ${went(less(Z[1]))}, the yearly profit behind it ${went(less(Z[2]))}.`,dom:[80,126],ticks:[80,90,100,110,120],zero:100,tf:q=>pc0(q-100),h:360,hs:260,
    s:[{k:1,n:'Price',c:'m',w:3,v:less,e:sg(less(Z[1]))},{k:2,n:'Profit',rn:'yearly profit',c:'i',w:1.5,v:less,e:sg(less(Z[2]))}],more:r=>[[null,nf(r[3],1)+' times','a year’s profit']],how:'both lines start at 0% on '+PEAK+'. <span class="wide">Thick: the index. Thin: the yearly profit behind it, which moves when companies report.</span>',
    table:{head:['Close of','Price','Profit','Price to profit'],rows:R.map(r=>[day(r[0],{y:1}),sg(r[1]-100),sg(r[2]-100),nf(r[3],1)]).reverse()}})});
  safe('c-earn',()=>cols('c-earn',{rows:S('N','by_quarter'),dom:[0,84],ticks:[0],s:[{k:1,c:'m',lab:v=>nf(v)}],x:(r,i,sm)=>sm?(i%2?'':mon(r[0]).replace(' 20',' ')):mon(r[0]).replace(' 20',' '),h:210,hs:180,bw:44,label:'Companies of the Nifty Total Market that earned more than a year before, of 100, by quarter',cap:'of 100 companies of the 750, how many earned more than in the same quarter a year before.',
    tip:i=>{const r=S('N','by_quarter')[i];return{h:'Quarter to '+mon(r[0]),r:[[MK,nf(r[1]),'of 100 earned more','sq'],[null,sg(r[2]),'profit of the middle company']]}}}));
  safe('c-fifths',()=>hbar('c-fifths',{rows:S('N','fifths'),name:r=>cap(r[0]),s:[{k:1,c:'m',n:'price of the middle one'}],label:'Price change since '+REC+' by growth of profit',cap:'the companies in five equal groups by growth of their profit; the bar is the middle price change since '+REC+'.'}));
  safe('c-dear',()=>{const R=S('R2c','today_on_its_own_range'),was=D.dear.to<END,on=was?day(D.dear.to):'today';ranges('c-dear',{rows:R,nw:was?on:'now',dom:[14,44],name:r=>r[0],f:v=>nf(v,1),get:r=>({now:r[1],usual:r[2],lo:r[3],hi:r[4]}),label:'Price to profit, '+(was?'on '+longDay(D.dear.to):'today')+' and usual, by size',how:'the price in times of a year’s profit. 8 days in 10 since April 2021 lie in the grey bar. Diamond: '+on+'. Upright line: a usual day.'});if(was)note('c-dear',many('figures',D.dear.to))});
}
const pc0=q=>q?sg(q,0):'0%',of=v=>nf(v);
/* ================= MONEY: two rows on one scale, both in ink, named at the row (sample 2) ================= */
function money(){
  if(!D.flow){safe('c-flow',()=>{throw Error('no flows')});return}
  const R=D.flow.rows,n=R.length,upTo=D.flow.to,part=i=>i===n-1&&!D.flow.now.whole,/* the last month both have */j=R.findLastIndex(r=>r[3]!=null&&r[4]!=null),name=i=>MON[+R[i][0].slice(5,7)-1]+' '+R[i][0].slice(0,4),sold=R.map((r,i)=>r[4]!=null&&r[4]<0?i:-1).filter(i=>i>=0),read=i=>({h:mon(R[i][0])+(part(i)?', to the '+ord(dt(upTo).getUTCDate()):''),r:[[null,lk(R[i][3]),'foreign'],[null,R[i][4]==null?'in the table':lk(R[i][4]),'Indian'],[null,lk(R[i][1]),'foreign, on the exchange'],[null,lk(R[i][2]),'foreign, in new shares']]});
  frame($('#c-flow'),{n,near:true,read:'Read the two flows month by month',rest:read(j),tip:read,label:`Net buying by month since ${name(0)}. Foreign investors sold in ${R.filter(r=>r[3]<0).length} of the ${n} months and in ${name(j)} ${R[j][3]<0?'sold':'bought'} ${lk(Math.abs(R[j][3])).slice(1)}; Indian institutions bought in every month${sold.length?' but '+and(sold.map(name)):''}.`,
    how:'above a line: bought more than sold, in \u20B9 lakh Cr. Both rows on one scale.'+(R[n-1][4]==null?' The Indian figure for '+MON[+R[n-1][0].slice(5,7)-1]+' stands in the table.':''),
    table:{head:['Month','Foreign','on the exchange','in new shares','Indian'],rows:R.map(r=>[mon(r[0]),lk(r[3]),lk(r[1]),lk(r[2]),lk(r[4])]).reverse()},
    draw(w,g){const sm=w<560,k=sm?62:74,l=g+(sm?0:44),r=g+(sm?26:8),cw=(w-l-r)/n,bw=Math.min(20,cw*.7),x=i=>l+cw*(i+.5),F=R.map(q=>(q[3]||0)/1e5),I=R.map(q=>(q[4]||0)/1e5),/* room above and below each line: more when a month needs it */u1=Math.max(1.75,Math.max(...F)+.13),d1=Math.max(1.2,.08-Math.min(...F)),u2=Math.max(1.4,Math.max(...I)+.1),d2=Math.max(.65,.08-Math.min(...I)),y1=24+u1*k,y2=y1+d1*k+30+u2*k,h=y2+d2*k+26;let s='';
      [[y1,3,'Foreign investors',[1,-1]],[y2,4,'Indian institutions',[1]]].forEach(([y0,c,nmm,tk])=>{tk.forEach(v=>s+=H(sm?0:l,sm?w:w-r,y0-v*k)+(sm?ax(w-g,y0-v*k-4,(v>0?'+':'\u2212')+'1','end'):ax(l-8,y0-v*k+5,(v>0?'+':'\u2212')+'1','end')));s+=H(sm?0:l,sm?w:w-r,y0,'base');
        R.forEach((q,i)=>{if(q[c]==null)return;const v=q[c]/1e5;s+=`<rect class="mark" x="${(x(i)-bw/2).toFixed(1)}" y="${Math.min(y0,y0-v*k).toFixed(1)}" width="${bw.toFixed(1)}" height="${Math.max(1.5,Math.abs(v*k)).toFixed(1)}" rx="2" style="fill:var(--ink)"/>`});
        s+=T(l,y0-(c===3?u1:u2)*k+4,nmm,'v','start',`style="${HL}"`)});
      /* the last whole month carries its two figures, each at the end of its own bar */s+=T(x(j)-bw/2-6,y1-F[j]*k+(F[j]<0?4:14),sn(F[j],2)+' in '+MON[+R[j][0].slice(5,7)-1],'v num','end')+T(x(j)-bw/2-6,y2-I[j]*k+(I[j]<0?4:14),sn(I[j],2),'v num','end');
      R.forEach((q,i)=>{if(q[0].slice(5)==='01')s=VL(x(i)-cw/2,y1-1.3*k,h-22,'stroke:var(--hair)')+s+(/* a year beside the first or the last month leaves it the place */x(i)-cw/2<l+(sm?30:66)||x(i)-cw/2>w-r+(sm?12:0)-72?'':ax(x(i)-cw/2+4,h-6,q[0].slice(0,4)))});s+=ax(l,h-6,sm?mon(R[0][0]).slice(0,3):mon(R[0][0]))+ax(w-r+(sm?12:0),h-6,mon(R[n-1][0]).slice(0,3),'end');
      return{h,svg:s+CUR,pts:R.map((q,i)=>[x(i),h/2]),top:0,bot:h,cur:i=>rim(x(i)-cw/2,y1-(u1-.03)*k,cw,h-24-(y1-(u1-.03)*k))}}});
}
/* ================= SHARES ================= */
let avg='200',per='3y';
const BACK={'6m':6,'12m':12,'3y':36};
/* the index above, the shares above their average below, one time axis; the average and the period are the reader's */
function breadth(){
  /* the Nifty Total Market began in October 2021: only the view since 2009 is the Nifty 500's */
  const long=per==='all',IX=long?'Nifty 500':'Nifty Total Market',fifty=long&&new Map(S('M33','nifty_500_above_50_day'));
  let R=long?S('M18','since_2009'):S('N','by_day');if(!long){const from=back(BACK[per]),i=R.findLastIndex(r=>r[0]<=from);R=R.slice(Math.max(0,i))}if(avg==='50')R=R.map(r=>[r[0],r[1],long?(fifty.has(r[0])?fifty.get(r[0]):null):r[3]]);const last=R.at(-1)[0];R=R.filter(r=>r[1]!=null&&r[2]!=null);const late=R.at(-1)[0]<last;
  const A=S('N',long?'band500':'band')[avg],n=R.length,X=R.map(r=>tm(r[0])),t0=X[0],t1=X[n-1],V=R.map(r=>r[1]),log=per==='all',f=log?Math.log:v=>v,lo=Math.min(...V)*.985,hi=Math.max(...V)*1.015,span=hi-lo,st=log?0:[500,1000,2000,2500,5000].find(q=>span/q<=4.2)||5000,tk=log?[5000,10000,20000]:[...Array(12).keys()].map(i=>Math.ceil(lo/st)*st+i*st).filter(v=>v<=hi);
  const read=(i,q=avg)=>({h:day(R[i][0],{y:1}),r:[[MK,nf(R[i][2])+' of 100',`above their ${q}-day average`],[MK,nf(R[i][1]),IX,'thin']]});
  frame($('#c-breadth'),{n,near:true,tip:read,also:['Nifty 500','Nifty Total Market'].map(q=>({h:day(END,{y:1}),r:[[MK,'99 of 100','above their 200-day average'],[MK,'24,497',q,'thin']]})),read:'Read index and shares by date',label:`The ${IX}, and of 100 of its shares how many are above their ${avg}-day average: ${nf(R[n-1][2])} on ${longDay(R[n-1][0])}, ${nf(A.usual)} is usual.`,
    how:'both pictures share one time axis. Grey band: 8 days in 10 since '+(long?'the end of 2009':'October 2021')+`, ${nf(A.lo)} to ${nf(A.hi)}`+'. The line in it: a usual day. The view since the end of 2009 shows the Nifty 500<span class="wide">: week ends, daily for the last 260 days</span>.',
    draw(w,g){const sm=w<560,h1=sm?112:150,h2=sm?140:180,hd=sm?40:26,l=sm?g+44:52,r=sm?g+46:64,y0=hd,y3=hd+h1+38,h=y3+h2+28,x=q=>l+(w-l-r)*(q-t0)/(t1-t0),ya=v=>y0+h1*(f(hi)-f(v))/(f(hi)-f(lo)),yb=v=>y3+h2*(100-v)/100;let s=bold(sm?g:l,15,IX)+bold(sm?g:l,y3-11,`Of 100 shares${long&&!sm?' of the Nifty 500':''}, above their ${avg}-day average`,'start',IN,HL);
      /* the band ends with the line: the words at its end stand on the page's own ground, readable by night */s+=box(sm?0:l,yb(A.hi),w-r-(sm?0:l),yb(A.lo)-yb(A.hi),'fill:color-mix(in srgb,var(--ink2) 20%,transparent)');
      tk.forEach(v=>s+=sm?H(0,w,ya(v))+ax(g,ya(v)-4,nf(v)):H(l,w-r,ya(v))+ax(l-8,ya(v)+5,nf(v),'end'));[0,50,100].forEach(v=>s+=sm?H(0,w,yb(v),v?'grid':'base')+(v<100?ax(g,yb(v)-4,v):''):H(l,w-r,yb(v),v?'grid':'base')+ax(l-8,yb(v)+5,v,'end'));
      s+=H(l,w-r,yb(A.usual),'base')+dates(t0,t1,x,h,w);const d=D.base?tm(D.base):0,rec=R.find(q=>q[0]>=D.base)||R.at(-1);
      if(d>t0){const p=x(d);const dot='stroke:var(--ink2);stroke-width:1;stroke-dasharray:2 3';/* not through the second picture's heading */s+=VL(p,y0-2,y3-26,dot)+VL(p,y3-5,y3+h2,dot)+T(p+6,per==='all'?y3-7:yb(rec[2])-6,nf(rec[2]),'v num','start',`style="${HL}"`)+T(p+(long?-6:6),sm?31:13,TOPDAY?'highest close':day(D.base,{y:1}),'n',per==='all'?'end':'start')}
      const P=R.map((q,i)=>[x(X[i]),ya(q[1])]),Q=R.map((q,i)=>[x(X[i]),yb(q[2])]),wd=n>600?1.5:2;s+=draw(P,'m',wd)+draw(Q,'m',wd)+tip(...P.at(-1),MK)+tip(...Q.at(-1),MK);
      const E=apart([{y:Q.at(-1)[1],a:nf(R[n-1][2]),b:late?day(R[n-1][0]):'now',c:'m'},{y:yb(A.usual),a:nf(A.usual),b:'usual',c:'a'}],36);E.forEach(e=>s+=T(w-r+9,e.y+1,e.a,'v num','start',big(e.c))+T(w-r+9,e.y+16,e.b,'n','start',col(e.c)));
      return{h,svg:s+CUR,top:0,bot:h,pts:P.map(p=>[p[0],h/2]),cur:i=>VL(P[i][0],y0,y3+h2)+tip(...P[i],MK)+tip(...Q[i],MK)}}});
  if(last<END||late)note('c-breadth',gone(D.breadth.to===END?'index’s close':'count',R[n-1][0]));
}
/* the strips of the gap picture, by their count (five written by hand was right only until the next one closes, S422) */
const stripsOf=G=>{const n=G.filter(q=>q[1]!=='open').length,now=G.some(q=>q[1]==='open');return(!n?'':`The numbered strip${n===1?' is the one gap':`s are the ${num(n)} gaps`} that closed; blue where the middle share caught up. `)+(now?'The strip at the end is the gap that is open now. ':'')};
function gaps(){
  safe('c-gap',()=>{const R=held('R5','gap_by_day',[1,2,3]),G=S('R5','five_gaps'),US=FACTS.U?.gap;lines('c-gap',{rows:R,label:'Gap between the Nifty 500 and its middle share, both measured from their one-year highs, since 2010',dom:[0,27],ticks:[0,10,20],tf:q=>String(q),h:300,hs:230,r:84,rs:58,t:26,
    behind:(x,y,z)=>G.map((q,i)=>{const a=x(tm(q[0])),e=x(q[1]==='open'?tm(R.at(-1)[0]):tm(q[1])),w=Math.max(4,e-a);return`<rect x="${a.toFixed(1)}" y="${z.t}" width="${w.toFixed(1)}" height="${z.h-z.b-z.t}" style="fill:var(--${q[5]==='caught up'?'mkt':'ink2'});opacity:.28"/>`+(q[1]!=='open'?T(a+w/2,z.t-7,i+1,'v num','middle'):'')}).join(''),
    s:[{k:3,n:'points',rn:'points apart',c:'i',w:2,f:v=>nf(v,1),e:nf(R.at(-1)[3],1)}],more:r=>[[null,sg(r[2]),'index below its one-year high'],[null,sg(r[1]),'middle share below its own']],us:US,uf:v=>nf(v,1),
    how:'the line is the gap in points. '+stripsOf(G)+'<span class="wide">Week ends; daily for the last 260 days.</span>',table:{head:['Close of','Gap','Index','Middle share'],rows:R.map(r=>[day(r[0],{y:1}),nf(r[3],1),sg(r[2]),sg(r[1])]).reverse()}})});
  safe('c-net',()=>{const N=held('M19','by_week_the_750',[1],'count');cols('c-net',{rows:N,dom:[-36,52],ticks:[-25,0,25,50],tf:q=>q?sn(q,0):'0',h:230,hs:200,t:10,s:[{k:1,c:'m'}],x:(r,i)=>i&&r[0].slice(0,4)!==N[i-1][0].slice(0,4)?r[0].slice(0,4):'',tip:i=>({h:'Seven days to '+day(N[i][0],{y:1}),r:[[MK,sn(N[i][1]),'of 100 shares, highs minus lows','sq']]}),label:'New one-year highs minus new one-year lows by week, of 100 shares of the 750, since October 2021',cap:'week by week, the seven days to its last trading day, of the 750 shares of each date: new one-year highs minus new lows, of 100. Above the line more made a high.'})});
  safe('c-hilo',()=>{const all=held('M20','by_day',[1,2],'count'),D=all.slice(-260),B=D.map(r=>[r[0],r[1],-r[2]]);B.late=all.late;cols('c-hilo',{rows:B,lap:1,dom:[-290,175],ticks:[-200,-100,0,100],tf:q=>nf(Math.abs(q)),h:250,hs:210,t:10,s:[{k:1,c:'m'},{k:2,c:'p'}],x:(r,i)=>i&&r[0].slice(5,7)!==D[i-1][0].slice(5,7)&&+r[0].slice(5,7)%3===1?(r[0].slice(5,7)==='01'?r[0].slice(0,4):MON[+r[0].slice(5,7)-1].slice(0,3)):'',tip:i=>({h:day(D[i][0],{y:1}),r:[[MK,nf(D[i][1]),'at a one-year high','sq'],[MP,nf(D[i][2]),'at a one-year low','sq']]}),label:'Shares of the 750 at a one-year high and at a one-year low, day by day, the last 260 days',cap:'the last 260 days. Strong blue, up: shares of the 750 that closed at a one-year high. Paler, down: at a one-year low.'})});
  safe('c-usual',()=>hbar('c-usual',{rows:S('R13','middle_case'),name:r=>'Held '+['','one year','','three years','','five years'][r[0]],s:[{k:2,c:'p',n:'middle share'},{k:3,c:'m',n:'index'}],label:'The middle company and the index after one, three and five years',cap:'paler blue: the middle share. Strong blue: Nifty 500. The middle case of the starting quarters since 2010.'}));
}
const SZ=['Nifty 50','Next 50','150 middle-sized','250 small','250 micro'];
/* three pictures on the same five rows (sample 2) */
function sizes(){
  const t=34,rh=52,PER=['1 month','3 months','6 months','12 months'];
  safe('c-size1',()=>hbar('c-size1',{rows:S('R4','five_sizes'),name:r=>r[0],side:124,nw:124,bh:14,pad:10.5,la:54,lb:58,s:[{k:1,c:'m',n:'price'},{k:2,c:'m',open:1,n:'yearly profit'}],top:34,label:'Price and yearly profit since '+longDay(D.sizes.from)+' by size',cap:'filled: price. Open: the yearly profit behind it.'}));
  safe('c-size2',()=>{const cell=(z,p)=>{const r=D.sizes.against.find(q=>q[0]===z),i=PER.indexOf(p);return[z,p,r?.[5+i]??null,r?.[1+i]??null]},N=SZ.flatMap(z=>PER.map(p=>cell(z,p))),read=i=>({h:N[i][0]+', '+N[i][1],r:[[MK,p1(N[i][3])+' points','against the market','sq'],[null,sg(N[i][2]),'its index']]});
  frame($('#c-size2'),{n:20,near:true,read:'Read sizes and stretches of time one by one',rest:read(1),tip:read,label:'Each size against the whole market, in points: '+SZ.map(z=>z+' '+PER.map(p=>p1(cell(z,p)[3])).join(', ')).join('; ')+'.',cap:'points ahead of the Nifty Total Market (750 companies) or behind it, to '+longDay(END)+'.'+(D.windows[3]?' <span class="wide">3 months: from '+longDay(D.windows[3].since)+'.</span>':''),
    draw(w,g){const L=g+124,cw=(w-g-L)/4,k=(cw/2-3)/12,h=t+rh*5+4;let s='';PER.forEach((p,j)=>s+=T(L+cw*(j+.5),20,p.replace(/ months?/,''),'ax n','middle')+VL(L+cw*(j+.5),t,h-4,'stroke:var(--ink2);stroke-width:1.25'));s+=T(g,20,'months back')+H(g,w-g,t);
      SZ.forEach((z,i)=>{const y=t+rh*i;s+=bold(g,y+rh/2+5,z,'start','var(--ink)','font-size:var(--pic-name)')+H(g,w-g,y+rh);PER.forEach((p,j)=>{const v=cell(z,p)[3],X0=L+cw*(j+.5);if(v==null){s+=T(X0,y+22,NA,'n num','middle');return}s+=box(Math.min(X0,X0+v*k),y+29,Math.max(1.5,Math.abs(v*k)),12,`fill:${MK}`)+T(X0,y+22,p1(v),'n num','middle',`style="font-size:var(--pic-name);font-weight:600;${HALO(5)}"`)})});
      return{h,svg:s+CUR,pts:N.map((q,i)=>[L+cw*(i%4+.5),t+rh*(Math.floor(i/4)+.5)]),top:0,bot:h,cur:i=>rim(L+cw*(i%4)+1,t+rh*Math.floor(i/4)+2,cw-2,rh-4)}}})});
  safe('c-size3',()=>{const old=0,C3=S('N','by_size'),Dy=S('N','size_days'),nowIs='now',onIs='now',then=day(Dy[1]),then1=longDay(Dy[1]);
  const read3=i=>({h:C3[i][0],r:[[MK,C3[i][1]+' of 100',old?'on '+nowIs:nowIs,'dia'],[MK,String(C3[i][2]),'on '+then,'dia hol'],[null,String(C3[i][4]),'usual']]});
  frame($('#c-size3'),{n:5,near:true,read:'Read the five sizes one by one',rest:read3(0),tip:read3,label:'Of 100 companies, above their own 200-day average, '+onIs+' and on '+then1+': '+C3.map(r=>`${r[0]} ${r[1]}, was ${r[2]}`).join('; ')+'.',cap:'filled: '+(old?nowIs:'now')+'. Open: '+then1+'. Upright line: usual since the end of 2009 (Nifty 50, Next 50), 2016 (middle-sized, small), 2021 (micro). Grey: 8 days in 10. <span class="wide">The micro list holds no deep fall.</span>',
    draw(w,g){const L=g+130,Rr=w-g-78,x=v=>L+v/100*(Rr-L),h=t+rh*5+4;let s=(old?T(w-g-48,20,nowIs,'n','end')+T(w-g,20,then,'','end'):T(w-g-44,20,'now','n','end')+T(w-g,20,'then','','end'))+ax(L,20,'0','middle')+(Rr-L>110?ax(x(50),20,'50','middle'):'')+(old?'':ax(Rr-(w<560?0:4),20,'100','end'))+H(g,w-g,t);
      C3.forEach((r,i)=>{const y=t+rh*(i+.5);s+=bold(g,y+5,r[0],'start','var(--ink)','font-size:var(--pic-name)')+H(g,w-g,y+rh/2)+H(L,Rr,y,'base')+`<rect x="${x(r[5]).toFixed(1)}" y="${y-7}" width="${Math.max(0,x(r[6])-x(r[5])).toFixed(1)}" height="14" rx="2" style="fill:color-mix(in srgb,var(--ink2) 34%,var(--bg))"/>`+VL(x(r[4]),y-10,y+10,'stroke:var(--ink);stroke-width:2.5')+dia(x(r[2]),y,6.5,1)+dia(x(r[1]),y)+T(w-g-44,y+5,r[1],'v num','end')+T(w-g,y+5,r[2],'n num','end')});
      return{h,svg:s+CUR,pts:C3.map((r,i)=>[w/2,t+rh*(i+.5)]),top:0,bot:h,cur:i=>rim(Math.max(1,g-6),t+rh*i+2,w-2*Math.max(1,g-6),rh-4)}}});sizeHead(C3)});
  safe('c-against',()=>{const A=held('M29','twelve_months',[1,2,3,4]),Y=A.filter(r=>r.slice(1).every(v=>v!=null));Y.late=A.late;hang('c-against',{beside:1,pt:1,rows:Y,lo:-10,hi:26,hp:96,hs:84,ticks:[0,20],p:[1,2,3,4].map(k=>({k,c:'m',t:['','Nifty 50','150 middle-sized','250 small','250 micro'][k],rn:['','Nifty 50','150 middle-sized','250 small','250 micro'][k],now:p1(Y.at(-1)[k])+' now'})),label:'Four sizes against the whole market over 12 months, in points',how:'Points ahead of the Nifty Total Market, or behind it, since '+full(Y[0][0])+'. 0 is level with it.'})});
  safe('c-ind',()=>{const I=S('N','industries'),NAMES={},shortn=q=>NAMES[q]||q;
  hbar('c-ind',{rows:I,name:r=>shortn(r[0]),s:[{k:1,c:'m'}],side:158,nw:176,pad:4,bh:14,la:58,lb:60,label:`Middle company of ${I.length} sectors over 12 months`,cap:'the middle share of each sector over 12 months; sectors with ten companies or more in the Nifty Total Market.',tip:i=>({h:shortn(I[i][0]),r:[[MK,sg(I[i][1]),'its middle share','sq'],[null,String(I[i][2]),'companies']]})})});
  if(!D.leads)$('#c-med').hidden=true;else safe('c-med',()=>{const M=held('R15','medicines_past_year',[1,2]),v=q=>q==null?null:q-100;lines('c-med',{rows:M,label:'The '+D.leads.word+' index and the profit behind it over 12 months',dom:[95,110],ticks:[90,100,110,120,130,140].filter(q=>q<=Math.max(...M.flatMap(r=>[r[1],r[2]]))+6),zero:100,tf:q=>pc0(q-100),h:260,hs:220,rs:80,s:[{k:1,n:'Price',c:'m',w:3,v,e:sg(v(M.at(-1)[1]))},{k:2,n:'Profit',rn:'profit behind the index',c:'i',w:1.5,v,e:sg(v(M.at(-1)[2]))}],how:'the '+D.leads.word+' index since '+full(M[0][0])+'. Thick: its price. Thin: the profit behind it.'})});
}
/* the heading over the third picture is held against the figures in it, on every day */
function sizeHead(C3){const k=C3.filter(r=>r[1]<r[2]).length,n=C3.length;put('sizesHead',(k===n?'In every size fewer':k?`In ${num(k)} of ${num(n)} sizes fewer`:'In no size fewer')+' are above their 200-day average than a month ago.')}
/* ================= THE MIDDLE SHARE BY SIZE AND BY YEAR ================= */
const BY=S0('Y','rows'),PAIR=S0('Y','pairs'),yname=y=>y+(y===OPENYEAR?' to '+day(END):'');let yr=PAIR.length?PAIR[pickYear(PAIR)][0]:null,figsOpen=false;
/* six rows for every year, always in the same places; a size without a list in that year says so */
const six=y=>{const g=s=>BY.find(r=>r[0]===y&&r[1]===s),own=y>2016;return[['Nifty 50',g('Nifty 50')],['Next 50',g('Next 50')],own?['150 middle-sized',g('150 middle-sized')]:['The other 400',g('The other 400'),0,'no index of their own'],own?['250 small',g('250 small')]:['Middle-sized, small',null,'no lists yet; first full year 2017','in the other 400'],y>2021?['250 micro',g('250 micro')]:['250 micro',null,'no list yet; first full year 2022','no list yet'],y>2021?['All 750',g('All 750')]:['All 500',g('All 500')]]};
const sixTip=(y,i)=>{const [n,r,,no]=six(y)[i];return{h:n+', '+yname(y),r:r?[[IN,sg(r[4]),'middle share','sq'],r[7]==null?[null,'',no||'index not held']:[MK,sg(r[7]),'its index','up'],[ML,sg(r[3])+' to '+sg(r[5]),'worst to best tenth'],[null,r[6]+' of 100','rose'],[null,String(r[2]),'companies']]:[[null,'','no list yet'],...(no==='no list yet'?[]:[[null,'',no]])]}};
const YTIPS=PAIR.flatMap(p=>[0,1,2,3,4,5].map(i=>sixTip(p[0],i)));
function sixRows(){
  const y=yr,R=six(y),LO=-70,HI=130;put('bysizeYear',y===OPENYEAR?y+' to '+longDay(END):String(y));
  frame($('#c-bysize'),{n:6,near:true,rest:sixTip(y,0),tip:i=>sixTip(y,i),also:YTIPS,read:'Read the sizes one by one',label:`The middle share by size, ${yname(y)}: `+R.map(([n,r,w])=>r?`${n} ${sg(r[4])}, ${r[6]} of 100 rose`:`${n}: ${w}`).join('; ')+'.',
    how:'the line runs from the worst to the best tenth of the shares; an arrow: further than drawn. Dot: the middle share. Upright line: the index of that size. <span class="wide">One scale for all years.</span>',
    draw(w,g){const sm=w<560,rh=sm?60:58,mid=sm?43:30,t=24,gap=12,L=sm?g:g+150,E=sm?w-g:w-134,x=v=>L+(Math.min(HI,v)-LO)/(HI-LO)*(E-L),top=i=>t+i*rh+(i===5?gap:0),h=top(5)+rh,hl=`style="${HL}"`;let s='';
      [-50,50,100].forEach(v=>s+=VL(x(v),t,h,'stroke:var(--hair);stroke-width:1')+ax(x(v),16,pc0(v),'middle'));s+=ax(x(0),16,'0%','middle');
      R.forEach((q,i)=>s+=H(g,w-g,top(i),i===5?'base':'grid'));s+=H(g,w-g,h)+VL(x(0),t,h,'stroke:var(--ink);stroke-width:1.5');
      R.forEach(([n,r,why],i)=>{const y0=top(i),Y=y0+mid,ny=sm?y0+18:Y+5;
        if(!r){s+=T(g,ny,n,'','start',hl)+T(x(0)+8+why.length*6.6>w-g?g:x(0)+8,Y+5,why,'','start',hl);return}
        const a=x(r[3]),b=x(r[5]),m=x(r[4]),cut=r[5]>HI;
        s+=bold(g,ny,n,'start',IN,'font-size:var(--pic-name);'+HL)+`<text x="${w-g}" y="${ny}" class="num n" text-anchor="end" ${hl}><tspan style="font-weight:600">${r[6]} of 100</tspan> rose</text>`;
        s+=`<path d="M${a.toFixed(1)} ${Y}H${b.toFixed(1)}${cut?`M${(b-7).toFixed(1)} ${Y-6}L${b.toFixed(1)} ${Y}L${(b-7).toFixed(1)} ${Y+6}`:''}" style="fill:none;stroke:${ML};stroke-width:3.5;stroke-linecap:round;stroke-linejoin:round"/>`;
        if(cut)s+=T(b,Y-9,sg(r[5],0),'num','end',hl);
        if(r[7]!=null)s+=VL(x(r[7]),Y-10,Y+10,`stroke:${MK};stroke-width:3.5`);s+=dot(m,Y,IN,sm?6:6.5);
        if(sm)s+=T(w-g-112,ny,(i?'':'middle ')+sg(r[4]),'num','end',`style="font-weight:600;fill:var(--ink);${HL}"`);
        else{/* a figure stands on its own side of the zero line, never across it */const half=i?24:62,put=(v,yy,k,c)=>T(v<0?Math.min(x(0)-7,x(v)+half):Math.max(x(0)+7,Math.min(E-half,x(v))-half),yy,(i?'':k+' ')+sg(v),'num',v<0?'end':'start',`style="font-weight:600;fill:${c};${HL}"`);s+=put(r[4],Y-12,'middle share',IN);if(r[7]!=null)s+=put(r[7],Y+24,'its index','var(--mkt-t)')}});
      return{h:h+2,svg:s+CUR,top:0,bot:h,pts:R.map((q,i)=>[w/2,top(i)+rh/2]),cur:i=>rim(Math.max(1,g-6),top(i)+2,w-2*Math.max(1,g-6),rh-4)}}});
}
/* the seventeen years: the second finding, and the choice of the year above. A press or an arrow key chooses, a pointer passing by only reads */
function yearBars(){
  const host=$('#c-byyear'),n=PAIR.length,ix=()=>PAIR.findIndex(p=>p[0]===yr),tip=i=>{const p=PAIR[i];return{h:yname(p[0]),r:[[MK,sn(p[3]),'points','sq'],[null,sg(p[2]),'the other 400'],[null,sg(p[1]),'the Nifty 100'],[null,sg(p[4]),'Nifty 500']]}};let geo=null;
  const o={n,near:true,rest:tip(ix()),tip,read:'Choose the year',label:'The middle share of the other 400 companies of the Nifty 500 minus that of the Nifty 100, in points, by year: '+PAIR.map(p=>p[0]+' '+sn(p[3])).join(', ')+'.',how:'above the line the smaller shares did better, below it worse. '+(PAIR.some(p=>p[0]===OPENYEAR)?'Hatched: the year is not over.':''),
    draw(w,g){const sm=w<560,h=sm?164:176,t=8,b=34,L=sm?g+8:g+150,E=sm?w-g-8:w-8,cw=(E-L)/n,bw=Math.min(24,cw*.66),y=v=>t+(h-t-b)*(22-v)/45,x=i=>L+cw*(i+.5),on=ix(),full=cw*2>38,at=v=>v<0?Math.max(y(0)+2,y(v))+17:Math.min(y(0)-2,y(v))-7;geo={L,cw};let s=`<defs><pattern id="hatY" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="2.6" height="6" style="fill:${MK}"/></pattern></defs>`;
      s+=`<rect x="${(x(on)-cw/2).toFixed(1)}" y="${t-6}" width="${cw.toFixed(1)}" height="${h-b-t+8}" rx="3" style="fill:color-mix(in srgb,var(--ink) 11%,transparent)"/>`+[10,-10].map(v=>H(sm?0:L,sm?w:E,y(v))+(sm?on>n-4&&Math.abs(y(v)-4-at(PAIR[on][3]))<17?''/* the chosen year's own figure stands there */:ax(w-g,y(v)-4,sn(v,0),'end'):ax(L-8,y(v)+5,sn(v,0),'end'))).join('')+H(sm?0:L,sm?w:E,y(0),'base');
      s+=sm?ax(g,y(0)-9,'better')+ax(g,y(-14)+4,'worse'):T(g,y(0)-11,'smaller did better')+T(g,y(0)+21,'smaller did worse');
      PAIR.forEach((p,i)=>{const v=p[3],Y=Math.min(y(0),y(v)),hh=Math.max(2,Math.abs(y(v)-y(0))),X=x(i)-bw/2;s+=p[0]===OPENYEAR?`<rect x="${(X+.75).toFixed(1)}" y="${Y.toFixed(1)}" width="${(bw-1.5).toFixed(1)}" height="${hh.toFixed(1)}" rx="1.5" style="fill:url(#hatY);stroke:${MK};stroke-width:1.5"/>`:`<rect class="mark" x="${X.toFixed(1)}" y="${Y.toFixed(1)}" width="${bw.toFixed(1)}" height="${hh.toFixed(1)}" rx="2"/>`;
        if(i===on)s+=T(Math.max(L+12,Math.min(E-12,x(i))),v<0?Y+hh+17:Y-7,sn(v),'v num','middle',`style="font-size:var(--pic-name);${HL}"`)});
      const pw=44,px=Math.max(L-8+pw/2,Math.min(E+8-pw/2,x(on)));PAIR.forEach((p,i)=>{if(i%2)return;const l=full?String(p[0]):'\u2019'+String(p[0]).slice(2),lx=Math.max(L+(full?8:2),x(i));if(Math.abs(lx-px)<pw/2+(full?17:10))return;s+=ax(lx,h-9,l,'middle')});
      s+=`<rect x="${(px-pw/2).toFixed(1)}" y="${h-26}" width="${pw}" height="24" rx="12" style="fill:var(--ink)"/>`+T(px,h-9,yr,'num ax','middle','style="font-weight:600;fill:var(--bg)"');
      return{h,svg:s+CUR,top:0,bot:h,pts:PAIR.map((p,i)=>[x(i),h/2]),cur:i=>rim(x(i)-cw/2+.5,t-6,cw-1,h-b-t+8)}}};
  frame(host,o);const r=$('input',host);r.value=ix();
  const pick=i=>{if(PAIR[i][0]!==yr){yr=PAIR[i][0];o.rest=tip(i);sixRows();host._paint();if(!all.hidden)fill()}r.value=i};
  r.addEventListener('pointerup',e=>{if(e.button)return;const q=host.querySelector('.plot').getBoundingClientRect(),i=Math.max(0,Math.min(n-1,Math.floor((e.clientX-q.left-geo.L)/geo.cw)));requestAnimationFrame(()=>{pick(i);tell('Now showing '+yname(yr))})});
  r.addEventListener('input',()=>{if(!r.matches(':active'))pick(+r.value)});r.addEventListener('pointerleave',()=>{if(!r.matches(':active'))r.value=ix()});
  /* one button for both tables: the chosen year, then every year */
  const u=$('.under',host),b=el('button','figs','Figures'),all=el('div','both');all.id='figBySize';all.hidden=!figsOpen;b.type='button';b.setAttribute('aria-expanded',figsOpen);b.setAttribute('aria-controls',all.id);b.setAttribute('aria-label','Figures behind these two pictures');
  const fill=()=>{const M=(y,s)=>{const c=BY.find(q=>q[0]===y&&q[1]===s);return c?sg(c[4]):NA},one=folded({head:['Size','Companies','Worst tenth','Middle share','Best tenth','Rose, of 100','Its index'],rows:six(yr).map(([n,q])=>q?[n,String(q[2]),sg(q[3]),sg(q[4]),sg(q[5]),String(q[6]),sg(q[7])]:[n,NA,NA,NA,NA,NA,NA])},'the chosen year by size'),
      two=folded({head:['Year','Nifty 50','Next 50','150 middle-sized','250 small','250 micro','The other 400','All 500','All 750'],rows:PAIR.map(p=>[yname(p[0]),...['Nifty 50','Next 50','150 middle-sized','250 small','250 micro'].map(k=>M(p[0],k)),sg(p[2]),M(p[0],'All 500'),M(p[0],'All 750')]).reverse()},'the middle share of every year by size');
    one.fill();two.fill();all.replaceChildren(el('p','q',yname(yr)+', by size'),one,el('p','q','The middle share of every year, by size'),two,el('p','fine','A dash: no list, or no index held, for that year.'))};
  b.addEventListener('click',()=>{figsOpen=!figsOpen;all.hidden=!figsOpen;b.setAttribute('aria-expanded',figsOpen);if(figsOpen)fill()});if(figsOpen)fill();u.append(b,all);
}
/* one hundred shares over the last 12 months, lowest first; each bar stands for seven or eight of the 747 */
function mineFig(){
  const Q=S('N','hundred'),B=D.mine,cut=Q.filter(q=>q[1]<-25).length,read=i=>({h:`Share ${i+1} of 100, lowest first`,r:[[Q[i][1]<-25?MK:ML,sg(Q[i][1]),'over the last 12 months','sq'],[null,i+' of 100','did worse']]});
  frame($('#c-mine'),{n:100,near:true,read:'Go along the hundred shares, lowest first',rest:{h:'A share down 25%',r:[[MK,B.worse+' of 100','fell further','sq'],[null,String(B.better),'did better']]},tip:read,label:'One hundred shares of the Nifty Total Market by their change over the last 12 months, lowest first. '+`${B.worse} fell by more than 25%, ${B.fell} fell, about ${B.gained} gained 20% or more.`,how:POINT.toLowerCase()+' the bars until your own figure stands above. One bar is one share in a hundred, lowest first<span class="wide">; it stands for seven or eight companies</span>. Every bar left of the line fell further than 25%. The best bars are cut off at the top.',
    draw(w,g){const sm=w<560,h=sm?270:340,l=sm?g+38:46,r=sm?g:4,t=14,b=26,hi=92,lo=-66,cw=(w-l-r)/100,x=i=>l+cw*i,y=v=>t+(h-t-b)*(hi-Math.min(hi,v))/(hi-lo);let s='';
      [-50,-25,0,50].forEach(v=>s+=sm?H(0,w,y(v),v?'grid':'base')+ax(g,y(v)-4,pc0(v)):H(l,w-r,y(v),v?'grid':'base')+ax(l-8,y(v)+5,pc0(v),'end'));
      Q.forEach((q,i)=>{const v=q[1];s+=box(x(i)+cw*.12,Math.min(y(0),y(v)),cw*.76,Math.max(1.5,Math.abs(y(v)-y(0))),`fill:${v<-25?MK:ML}`)});
      const X=x(cut),/* a narrow phone: three short lines, clear of the bars */tight=w<380,up=sm?15:24;s+=VL(X,y(0)-(tight?62:sm?46:58),y(-25)+4,'stroke:var(--ink);stroke-width:1.5')+T(X+7,y(0)-(tight?48:sm?32:42),B.worse+' of 100','v num')+(tight?T(X+7,y(0)-31,'fell further','n')+T(X+7,y(0)-15,'than 25%','n'):T(X+7,y(0)-up,'fell further than 25%','n'))+ax(sm?g:l,h-6,'lowest')+ax(w-r,h-6,'highest','end');
      const m=x(50.5);{const v=B.middle,dn=v<0||sm;/* a phone: below the line and to its right, where no bar stands; above it the words on the fall reach over the middle */s+=VL(m,y(0),y(v)+(dn?22:-22),'stroke:var(--ink);stroke-width:1.5')+T(sm?m+5:m,y(sm?Math.min(0,v):v)+(sm?24:dn?38:-28),'middle share '+sg(v,0),'n num',sm?'start':'middle',`style="${HL}"`)}
      return{h,svg:s+CUR,pts:Q.map((q,i)=>[x(i+.5),h/2]),top:0,bot:h,cur:i=>rim(x(i)-1,Math.min(y(0),y(Q[i][1]))-4,cw+2,Math.abs(y(Q[i][1])-y(0))+8)}}});
}
function mineFigs(){
  safe('c-mine',mineFig);
  safe('c-back',()=>cols('c-back',{home:1,rows:S('N','since_record'),dom:[0,190],ticks:[0],h:240,hs:210,b:44,bw:52,s:[{k:1,c:'m',of:(r,i)=>i>4?'m':'p',lab:v=>nf(v),n:'shares'}],h1:r=>r[0]+(/^[−+0]|to/.test(r[0])?'%':''),x:(r,i,sm)=>[['halved','or worse'],['\u221250','to \u221230'],['\u221230','to \u221220'],['\u221220','to \u221210'],['\u221210','to 0'],['0','to +10'],['+10','to +20'],['+20','to +50'],['+50','to +100'],['doubled','or better']][i].map(e=>sm?e.replace('halved','half').replace('or worse','lost').replace('doubled','2\u00d7').replace('or better','up').replace('to ',''):e),label:S('N','since_record').reduce((a,r)=>a+r[1],0)+' shares by their change since '+REC,cap:'number of shares, of '+S('N','since_record').reduce((a,r)=>a+r[1],0)+' in the Nifty Total Market on '+REC+', by their change since in %. Strong blue: back at that day\u2019s price or above. The groups are not equally wide: 10 points near 0, 20 to 50 further out.'}));
  safe('c-come',()=>cols('c-come',{home:1,rows:S('R6b','back_at_the_old_high'),dom:[0,95],ticks:[0],h:230,hs:210,bw:46,b:44,s:[{k:1,c:'p',lab:v=>nf(v),n:'back within one year'},{k:2,c:'m',lab:v=>nf(v),n:'within three'}],h1:r=>pct1(r[0])+' below',x:(r,i,sm)=>[sm?r[0]:pct1(r[0]),i?'':'below'],label:'Shares back at their old high within one and three years, of 100',cap:'of 100 shares of the Nifty 500, since 2010, by how far below their one-year high they were, in %. Paler blue: back within one year. Strong blue: within three.'}));
}
/* small companies: four facts for three sizes (sample 3) */
function small(){
  safe('c-small',()=>{const A=D.deep.map(r=>[r[0],r[1],r[2],r[3],r[5],r[4]]),AT=A.every(r=>r[4]!=null)&&D.stuck?.worst_day,ATD=AT?day(AT.on)+' '+AT.on.slice(0,4):'';
  rows('c-small',{rows:A,name:r=>r[0],nw:138,bh:22,gap:16,home:2,label:'Three sizes of company: deepest fall, longest wait and money traded a day.',tip:i=>({h:A[i][0],r:[[MK,sg(A[i][1],0),'deepest fall','sq'],[null,n0(A[i][2])+' months'+(A[i][3]?' so far':''),'longest wait since 2016'],...AT?[[null,n0(A[i][4])+' of 100','at their lowest allowed price, '+ATD]]:[],[null,A[i][5]==null?'not here yet':'\u20B9'+n0(A[i][5])+' Cr','traded a day']]}),
    panels:[{head:'Deepest fall',lo:Math.min(-61,...A.map(r=>r[1])),hi:0,room:46,v:r=>[r[1],sg(r[1],0)]},{head:'Longest wait since 2016',short:'Wait since 2016',lo:0,hi:Math.max(40,...A.map(r=>r[2])),room:62,v:r=>[r[2],n0(r[2])+(r[3]?' so far':'')]},...AT?[{head:'Lowest allowed price',short:'Lowest allowed',lo:0,hi:Math.max(24,...A.map(r=>r[4])),room:34,v:r=>[r[4],n0(r[4])]}]:[],{head:'Traded a day',lo:0,hi:Math.max(1,...A.map(r=>r[5]))*1.08,room:64,v:r=>[r[5]||0,r[5]==null?'not here yet':'\u20B9'+n0(r[5])+' Cr']}],
    cap:'the deepest fall was in March 2020; the wait is for a new high, in months, counted since April 2016. '+(AT?'Lowest allowed price: of 100 shares, how many closed at it on '+ATD+'.':'We do not know how many closed at their lowest allowed price.')+' Traded a day: in the middle share of each size, on a usual day: the middle one of its last 20 trading days. <span class="wide">The Nifty 100 is the Nifty 50 and the next 50 together; the micro companies are left out, their list begins in 2021.</span>'})});
  /* F9 of the reading side by side: 32 and 68, a row of a hundred squares each; the 66 of both kinds together is not used */
  /* the squares of the drawing; unfilled while the counts are not here */
  safe('c-stuck',()=>{const U=D.stuck,K=[['One price all day',U?.one_price],['The share still moved that day',U?.moved]],full=`fill:${MK}`,open=U?`fill:none;stroke:${MK};stroke-width:1.25`:'fill:none;stroke:var(--hair);stroke-width:1.25',read=i=>({h:K[i][0],r:[[MK,K[i][1]+' of 100','free the next day','sq'],[MK,String(100-K[i][1]),'still at the lowest allowed price','sq hol']]});
  frame($('#c-stuck'),{...U?{n:2,near:true,rest:read(0),tip:read,read:'Read the two kinds one by one'}:{},label:U?`Of 100 days at the lowest allowed price: after one price all day ${U.one_price} shares were free the next day, where the share still moved ${U.moved}.`:'Of 100 days at the lowest allowed price, how many shares were free the next day: not here yet',
    cap:U?'one square is one of 100 times that a share closed at its lowest allowed price, since April 2016. Filled: free the next day. Open: still at the lowest allowed price.':'one square would be one of 100 times that a share closed at its lowest allowed price.',
    draw(w,g){const sm=w<560,nx=sm?20:25,W=w-2*g,p=Math.min(26,W/nx),q=p-3,hh=100/nx*p,row=hh+(sm?46:52);let s='';
      K.forEach((k,j)=>{const y=j*row+18;s+=bold(g,y,k[0])+T(g+nx*p-3,y,U?k[1]+(w<372?' free':' free the next day'):'not here yet',U?'v num':'n','end');for(let i=0;i<100;i++){const X=g+(i%nx)*p+1,Y=y+12+Math.floor(i/nx)*p;s+=box(X,Y,q-2,q-2,U&&i<k[1]?full:open)}});
      return{h:2*row-14,svg:s+(U?CUR:''),top:0,bot:2*row-14,...U?{pts:K.map((k,j)=>[w/2,j*row+30+hh/2]),cur:i=>rim(g-3,i*row+26,nx*p+3,hh+1)}:{}}}})});
}
/* the strongest fifth of the 750 less the average of all, month by month; the grey ground: where eight months in ten lie */
function fifth(){
  const G=D.fifth,R=G.rows,n=R.length,now=i=>G.part&&i===n-1;
  cols('c-fifth',{rows:R,dom:[-5,6],ticks:[-5,0,5],tf:q=>q?sn(q,0):'0',h:300,hs:230,t:12,l:40,s:[{k:1,of:(q,i)=>now(i)?'a':'i'}],x:(r,i)=>i&&r[0].slice(5)==='01'?r[0].slice(0,4):'',
    behind:(y,z)=>box(z.sm?0:z.l,y(G.hi),z.w-z.r-(z.sm?0:z.l)+(z.sm?z.r:0),y(G.lo)-y(G.hi),'fill:color-mix(in srgb,var(--ink2) 20%,transparent)')+H(z.sm?0:z.l,z.sm?z.w:z.w-z.r,y(G.usual),'base'),
    tip:i=>({h:mon(R[i][0])+(now(i)?', to the '+ord(dt(END).getUTCDate()):''),r:[[now(i)?I2:IN,lead(R[i][1])+' points','against the average share','sq'],[null,`${lead(G.lo)} to ${lead(G.hi)}`,'eight months in ten']]}),
    label:`The strongest fifth of the 750 shares minus the average of all, month by month since ${mon(R[0][0])}: better in ${G.led} of ${G.of} months.`,
    how:`above the line the strongest fifth did better than the average share. Grey: eight months in ten. The line in the grey: the middle month.${G.part?' The last bar, paler: this month so far.':''}`,
    table:{head:['Month','Points against the average share'],rows:R.map((r,i)=>[mon(r[0])+(now(i)?' so far':''),lead(r[1])]).reverse()}});
}
/* strong shares: one group, the 100 strongest of the Nifty 500, against two yardsticks */
function strong(){
  const A=held('P20b','lead_by_month_end',[2,4]),L=A.map(r=>[r[0],r[2],r[4]]),at=v=>v>-.05?'at its best now':un(v)+' below its best';L.late='';hang('c-strong',{rows:L,mon:1,lo:-18,ticks:[0,-5,-10,-15],hp:140,hs:112,p:[{k:1,c:'i',t:'Against the average share',rn:'against the average share',now:at(L.at(-1)[1])},{k:2,c:'i',t:'Against the Nifty 500',rn:'against the Nifty 500',now:at(L.at(-1)[2])}],label:'How far the lead of the 100 strongest shares of the Nifty 500 was below its best, against the average share and against the index, since January 2010',how:'0% is the best lead so far. The same 100 shares in both pictures, chosen anew each month end since 2010. The last point is '+(D.strong.part?longDay(END):'the end of '+mon(D.strong.to))+'.'});
}
/* ================= YEARS ================= */
function yearsKept(){
  safe('c-kept',()=>{const R=S('R7','by_years_kept').slice(0,10);cols('c-kept',{rows:R,dom:[0,28],ticks:[0],h:330,hs:240,bw:52,s:[{k:1,c:'m',lab:v=>nf(v)}],x:(r,i,sm)=>sm?r[0]:r[0]+(r[0]===1?' year':' years'),label:'Starts that ended in a loss, of 100, by years kept',home:2,tip:i=>{const r=R[i];return{h:'One sum, kept '+r[0]+(r[0]===1?' year':' years'),r:[[MK,nf(r[1]),'of 100 ended in a loss','sq'],[null,sg(r[2],0),'usual result'],[null,sg(r[3],0),'worst']]}},how:'one bar for each number of years the money was left alone. <span class="wide">Its height: of 100 month-end starts since June 1999, how many ended in a loss.</span>',
    table:{head:['Years kept','Loss, of 100','Usual','Worst','Starts'],rows:R.map(r=>[String(r[0]),nf(r[1],1),sg(r[2]),sg(r[3]),String(r[4])])}})});
  /* by starting month (sample 3) */
  safe('c-start',()=>{/* a start of this month has lived too short to say how it goes ("0% at worst, 0 months so far, still under cost"): the picture opens at the newest one a month old */const B=S('R7b','by_starting_month'),n=B.length,X=B.map(r=>tm(r[0])),young=i=>X[i]>tm(END)-28*864e5,read=i=>({h:'Started at the close of '+day(B[i][0],{y:1}),r:young(i)?[[null,'too new to say','less than a month old']]:[[MK,B[i][1]<0?sg(B[i][1],0):'0%','at worst','sq'],[B[i][4]?IN:ML,n0(B[i][2])+(n0(B[i][2])==='1'?' month':' months'),B[i][4]?'so far, still under cost':'until last under cost','sq'],[null,sg(B[i][3],0),'now']]});
  frame($('#c-start'),{n,near:true,read:'Find the month you started',tip:read,...(n>1&&young(n-1)?{rest:read(n-2)}:{}),label:'For every starting month since June 1999: how far under cost it once was, and for how many months.',how:'one pair of bars is one starting month. The last lower bars, in the colour of the text: still under cost, so the count goes on.',
    draw(w,g){const sm=w<560,l=sm?g+44:60,r=sm?g:12,t=sm?36:26,h1=sm?110:140,gap=48,h2=sm?110:140,b2=t+h1+gap+h2,h=b2+26,cw=(w-l-r)/n,x=i=>l+cw*i,y1=v=>t+h1*(-v)/70,mx=Math.max(...B.map(q=>q[2]||0)),y2=v=>b2-h2*v/mx;let s=bold(sm?g:l,14,'At worst, below the price you paid')+bold(sm?g:l,t+h1+gap-(sm?22:14),'Months until it was last below that price');
      const line=(y,q,t0)=>{s+=sm?H(0,w,y,q?'grid':'base')+ax(g,y-4,t0):H(l,w-r,y,q?'grid':'base')+ax(l-8,y+5,t0,'end')};[0,-20,-40,-60].forEach(q=>line(y1(q),q,pc0(q)));[0,24,60].forEach(q=>line(y2(q),q,q===24?'2 years':q?'5 years':'0'));
      B.forEach((q,i)=>{const bw=Math.max(.8,cw-(sm?.15:.7));s+=box(x(i),y1(0),bw,y1(Math.min(0,q[1]))-y1(0),`fill:${MK}`)+box(x(i),y2(q[2]||0),bw,b2-y2(q[2]||0),`fill:${q[4]?IN:ML}`)});
      for(let y=2000;y<=yearOf(B.at(-1)[0]);y+=sm?5:2){const i=X.findIndex(v=>v>=Date.UTC(y,0,1));if(i>=0)s+=ax(x(i),h-6,y,'middle')}
      return{h,svg:s+CUR,pts:B.map((_,i)=>[x(i)+cw/2,h/2]),top:0,bot:h,cur:i=>VL(x(i)+cw/2,t,b2,'stroke:var(--ink);stroke-width:1.5')}}})});
  safe('c-2010',()=>{const Q=S('R20','one_hundred_squares'),V=Q.map(r=>Math.round(r[2])),sum=V.reduce((a,b)=>a+b,0);hbar('c-2010',{rows:['Ahead of the index','Up, but behind it','Down, by less than half','Down by half or more'].map((t,i)=>[t,V[i]]),name:r=>r[0],side:168,s:[{k:1,c:'m',of:(r,i)=>i<2?'m':'p',f:of,u:' of 100',n:'companies'}],pad:6,label:'What became of 100 companies of January 2010',cap:'of 100 companies in the index in January 2010, where they stand now.'+(sum===100?'':' Rounded, so they add up to '+sum+'.')})});
}
function falls(){
  safe('c-ten',()=>{const R=S('R8','ten_falls');cols('c-ten',{rows:R,dom:[-68,0],down:1,ticks:[0],t:44,h:380,hs:300,bw:54,b:10,home:R.length-1/* the newest, however many there are */,s:[{k:2,c:'p',of:r=>r[2]<-50?'m':'p',lab:v=>v?sg(v,0):'0%'}],x:()=>'',front:(x,y,z)=>R.map((r,i)=>T(x(i),y(0)-10,z.sm?'\u2019'+r[1].slice(2,4):r[1].slice(0,4),'n num','middle',nm)).join('')+T(z.sm?z.g:0,14,'already 15% below the record in','','start'),
    tip:i=>{const r=R[i];return{h:'Record of '+day(r[0],{y:1})+', 15% below on '+day(r[1],{y:1}),r:[[r[2]<-50?MK:MP,r[2]?sg(r[2]):'no further',r[2]?'further':'fall','sq'],[null,sg(r[4]),'a year later'],[null,r[6]==null?'not yet':nf(r[6])+(nf(r[6])==='1'?' month':' months'),'to a new record']]}},label:cap(num(R.length))+' falls of the Nifty 500 and how much further each went',how:'each bar starts where the index was 15% below its record, and hangs as far as it still fell from there.',
    table:{head:['Record','15% below','Further','Lowest','A year later','New record'],rows:R.map(r=>[day(r[0],{y:1}),day(r[1],{y:1}),r[2]?sg(r[2]):'no further',day(r[3],{y:1}),sg(r[4]),r[5]?day(r[5],{y:1}):'not yet'])}})});
  safe('c-year',()=>{const Y=S('R8b','by_year'),LY=Y.at(-1)[0];cols('c-year',{rows:Y,dom:[-68,102],ticks:[-50,0,50,100],tf:pc0,ls:40,l:52,h:300,hs:230,t:10,s:[{k:1,c:'p'},{k:2,c:'m'}],x:(r,i,sm)=>sm?(r[0]%5?'':r[0]):(LY-r[0])%2?'':r[0],tip:i=>({h:String(Y[i][0])+(Y[i][0]===OPENYEAR?', to '+day(END):''),r:[[MP,sg(Y[i][1]),'deepest fall inside the year','sq'],[MK,sg(Y[i][2]),'the year','sq']]}),label:'Deepest fall inside each year and the result of the year since 2000',cap:'left, paler: the deepest fall from a high inside the year. Right, strong: the whole year.'})});
}
function saving(){
  safe('c-save',()=>{const R=held('R9','three_years_ending',[1]),US=FACTS.U?.save,Z=R.at(-1)[1];lines('c-save',{rows:R,mon:1,label:`Gain of three years of equal monthly payments, by the month they ended; now ${sg(Z)}${US==null?'':', usual '+sg(US)}`,dom:[-40,112],ticks:[0,50,100],tf:pc0,h:330,hs:250,l:52,r:76,rs:58,s:[{k:1,n:'now',rn:'over the money paid in',c:'m',w:2,e:sg(Z)}],us:US,how:POINT.toLowerCase()+' the month your three years ended: above stands the gain over the money paid in.'})});
  const G=D.beside?.years;
  if(G?.length)safe('c-gold',()=>cols('c-gold',{rows:G,dom:[0,Math.max(80,...G.map(r=>Math.max(r[2],r[3])))],ticks:[0,25,50,75],tf:q=>q?'\u20B9'+q+' lakh':'0',ls:58,l:66,h:260,hs:230,t:10,home:0,s:[{k:2,c:'m'},{k:3,c:'i'}],x:(r,i,sm)=>sm?(i%3?'':r[0]):(i%2?'':r[0]),tip:i=>({h:'First payment in '+G[i][0],r:[[MK,'\u20B9'+nf(G[i][2],1)+' lakh','Nifty 500','sq'],[IN,'\u20B9'+nf(G[i][3],1)+' lakh','gold','sq'],[null,'\u20B9'+nf(G[i][1])+' lakh','paid in']]}),label:'What \u20B91 lakh a year became in the Nifty 500 and in gold, by the first year',cap:'choose the year of the first payment. Blue: the Nifty 500. The bar beside it: gold. \u20B91 lakh at the start of each year, to '+longDay(END)+' '+END.slice(0,4)+'.'}));
  else safe('c-gold',()=>frame($('#c-gold'),{label:'Gold and bonds beside the Nifty 500: not here yet',cap:'gold, five-year government bonds and a cash fund would each have a bar here.',
    draw(w,g){const K=['Gold','Government bonds','Cash fund'],h=K.length*44+8;let s='';K.forEach((k,i)=>s+=H(g,w-g,i*44+2)+bold(g,i*44+28,k)+T(w-g,i*44+28,'not here yet','n','end'));return{h,svg:s+H(g,w-g,h-6),top:0,bot:h}}}));
}
/* a chart that rests elsewhere than at its first point starts its arrow keys where it rests */
const from=(id,i)=>{const r=$('#'+id+' input[type=range]');if(r)r.value=i};
function render(){today();safe('c-wait',wait);profits();safe('c-flow',money);safe('c-breadth',breadth);gaps();sizes();if(PAIR.length){safe('c-bysize',sixRows);safe('c-byyear',yearBars)}else{put('bysizeHead',LATER+'the middle share by size.');put('bysizeSay','');put('bysizeYear','The middle share');put('bysizeFrom','2010');$$('#c-bysize,#bysize .group.years').forEach(e=>e.hidden=true)};mineFigs();small();safe('c-strong',strong);safe('c-fifth',fifth);yearsKept();falls();saving();from('c-flow',Math.max(0,(D.flow?.rows.length||1)-2));from('c-mine',23);from('c-size2',1);from('c-kept',2);from('c-come',1);from('c-back',1);from('c-small',2)}

/* ================= THE WORDS. Each sentence once, with its form for up, down, level, none, one, more and not here ================= */
const R$='\u20B9',myr=s=>MON[+s.slice(5,7)-1]+' '+s.slice(0,4),mName=s=>MON[+s.slice(5,7)-1],when=s=>s.slice(0,4)===END.slice(0,4)?longDay(s):full(s);
const w0=v=>nf(Math.abs(v)),is1=v=>w0(v)==='1'?'is':'are',went=(v,p=1)=>Math.abs(v)<.5*10**-p?'did not move':(v<0?'fell ':'rose ')+un(v,p),plural=(n,a,b=a+'s')=>num(n)+' '+(n===1?a:b),lead=v=>{const t=Math.abs(v).toFixed(1);return(t==='0.0'?'':v>0?'+':'\u2212')+t};
const lakh=v=>R$+(Math.abs(v)/1e5).toFixed(Math.abs(v)>=1e6?1:2)+'\u00a0lakh\u00a0Cr',hund=v=>Math.round(v/100)*100,crs=v=>Math.abs(v)>=99950?lakh(v):R$+Math.abs(hund(v)).toLocaleString('en-IN')+'\u00a0Cr',lk2=v=>(v<0?'\u2212':'+')+(Math.abs(v)/1e5).toFixed(2);
/* a share of a hundred as one would say it: [about one in four, three in four] */
const inWords=p=>p>=22&&p<=28?['about one share in four','three in four']:p>=18&&p<22?['about one share in five','four in five']:p>28&&p<=36?['about one share in three','two in three']:p>=47&&p<=53?['about half the shares','half']:null;
const row=(h,...c)=>`<tr><th scope="row">${h}</th>${c.map(v=>`<td>${v}</td>`).join('')}</tr>`,tbl=(c,head,rows)=>`<table class="tbl num mini ${c}"><thead><tr>${head.map((h,i)=>i?`<th scope="col">${h}</th>`:`<th scope="col" class="t">${h}</th>`).join('')}</tr></thead><tbody>${rows.join('')}</tbody></table>`;
/* the year the pictures of one year open on: the running one, but in its first three months the last whole one */
const SIZEN={'Nifty 50':'the Nifty 50','Next 50':'the next 50','150 middle-sized':'the 150 middle-sized','250 small':'the 250 small companies','250 micro':'the 250 micro companies'};
/* the headline of a day on which the Nifty 500 moved as it had not for a year or more (figures/market.py, big_day): on 4 June 2024, 6.8% down, the page began with the record of the day before (S422) */
const bigDay=(b,end)=>!b?'':`The <em class="mk">Nifty 500</em> ${b.pct<0?'fell':'rose'} ${un(b.pct)} on ${longDay(end)}, <br class="wide">the most in one day since ${b.since?myr(b.since):'our closes begin, in '+b.begins}.`;
function words(){
  const day0=longDay(END),I=D.index,B=D.breadth,then=B.then[200]||{},t50=B.then[50]||{},band=B.band.market||{},ixTo=D.to.market,ixLate=!(ixTo>=END),cLate=B.to&&B.to<END,since='since October 2021';
  const LW=WAITS.at(-1),running=LW&&LW[1]===OPEN,since0=D.base,sinceM=since0?myr(since0):'';
  put('asof',`${day(END,{wd:1})}<span class="wide"> ${END.slice(0,4)}</span>`);if(LATE){const a=$('#asof');a.classList.add('old');a.insertAdjacentHTML('afterbegin',ico('care'));put('asof',`${day(END,{wd:1})}<span class="wide"> ${END.slice(0,4)}, ${plural(LATE,'trading day')} late</span>`)}
  put('startDay',TOPDAY?'the day of the highest close':REC);put('baseDay',REC);
  /* the first screen */
  const longer=LW?WAITS.filter(w=>w[2]>LW[2]):[];let onRecord='';
  told('how old the last record of the Nifty 500 is',['headline'],()=>{const ago=Math.floor((dt(END)-dt(D.wait.record))/864e5/30.44+.05);
  const ofRecord=running?`The <em class="mk">Nifty 500’s</em> last record is ${Math.round(LW[2])} months old. <br class="wide">${!longer.length?'No wait since 1999 was longer.':longer.length<3?`Only ${plural(longer.length,'wait')} since 1999 ${longer.length===1?'was':'were'} longer.`:`${cap(num(longer.length))} waits since 1999 were longer.`}`
    :ago<2&&LW&&LW[1]>=step(END,-61)?`The <em class="mk">Nifty 500</em> set a record on ${when(LW[1])}, <br class="wide">its first in ${Math.round(LW[2])} months.`:ago<1?`The <em class="mk">Nifty 500</em> set a record on ${when(D.wait.record)}.`:`The <em class="mk">Nifty 500’s</em> last record is ${plural(ago,'month')} old, <br class="wide">of ${when(D.wait.record)}.`;put('headline',bigDay(D.big_day,END)||ofRecord);onRecord=bigDay(D.big_day,END)?' '+ofRecord.replace(/<[^>]+>/g,''):''});
  const stood=I&&(Math.abs(I.below_record_pct)<.05?'closed at its record':`stood ${un(I.below_record_pct)} below its record`);
  put('kick',!I?'':ixLate?`The close of ${day0} has not arrived. At the last one, of ${longDay(ixTo)}, the ${TMN}, 750 companies, ${stood}.`:`The ${TMN}, 750 companies, ${stood} ${Math.abs(I.below_record_pct)<.05?'on':'at the close of'} ${day0}.`);
  const V=D.moved,orNone=n=>n||'none';put('dayline',!V?I&&!ixLate?`<b>On ${day0} the ${TMN} ${went(I.one_day_pct)}.</b>`:'':ixLate?`<b>On ${day0} ${orNone(V.up)} of the ${TMN}’s shares rose, ${orNone(V.down)} fell.</b> The index’s own close has not arrived.`:`<b>On ${day0} the ${TMN} ${went(I.one_day_pct)}: ${orNone(V.up)} of its shares rose, ${orNone(V.down)} fell.</b>${onRecord}`);
  const a200=band[200],a50=band[50];
  put('above',!a200?LATER+'how many shares are above their 200-day average.':cLate?`How many of the 750 are above their 200-day average is not known for this day: the count has not arrived. On ${longDay(B.to)} it was ${w0(a200.now)} in 100.`:`Of the 750, ${w0(a200.now)} in 100 ${is1(a200.now)} above their 200-day average; ${w0(a200.usual)} is usual ${since}.`);
  put('foldline',!a200?'':cLate?'How many are above their average has not arrived.':`${w0(a200.now)} of 100 are above their average; ${w0(a200.usual)} is usual.`);
  const HL=D.highs,hLate=HL&&HL.to<END,hi=n=>n===0?'None':String(n),hls=!HL?LATER+'how many shares made a one-year high or low.':hLate?`The count of one-year highs and lows of ${day0} has not arrived. The last one, of ${longDay(HL.to)}: ${HL.now[0]} at a one-year high and ${HL.now[1]} at a one-year low; on a usual day ${since} it is ${HL.usual[0]} and ${HL.usual[1]}.`:null;
  put('highsLine',hls||`${hi(HL.now[0])} closed at a one-year high and ${HL.now[1]||'none'} at a one-year low; on a usual day since then it is ${HL.usual[0]} and ${HL.usual[1]}.`);
  put('highsMore',hls||`Of the 750, ${HL.now[0]||'none'} closed at a one-year high on ${day0} and ${HL.now[1]||'none'} at a one-year low; on a usual day ${since} it is ${HL.usual[0]} and ${HL.usual[1]}.`);
  /* a quick fall: said on the first screen, and the falls stand right under it */
  const Q=D.quick,quick=Q?.now_pct!=null&&Q.now_pct<=-3,after=!Q?'':`After falls of 3% or more in four trading days since 1999 it fell another 5% within three months in ${Q.more_pct} of 100 cases (after any day: ${Q.any_more_pct}); a year later it was higher in ${Q.higher_pct} of 100 (any day: ${Q.any_higher_pct}).`;
  if(quick){put('fallbox',`<b>The Nifty 500 fell ${un(Q.now_pct)} in four trading days${D.to.broad<END?', to '+longDay(D.to.broad):''}.</b> ${after} There were ${Q.falls} such falls.`);$('#fallbox').hidden=false;const f=$('#falls');f.classList.remove('after-asks');$('#three').after(f);$('#f-four').open=true}
  put('fallsAsk',quick?'It is falling. Is it the start of something worse?':'When it falls, is it the start of something worse?');
  /* three cases */
  const M=D.mine,iw=M&&inWords(M.worse);put('mineFig',M?`${M.worse} of 100`:NA);put('mineSay',!M?LATER+'the shares’ changes over twelve months.':`<b>${iw?`${cap(iw[0])} did worse, ${iw[1]} did better.`:`${M.worse} of 100 did worse, ${M.better} did better.`}</b> That does not say whether it comes back.`);
  const S3=D.saving?.[3];if(!S3){put('saveFig',NA);put('saveSay',LATER+'what three years of monthly saving gave.')}else{put('saveFig',sg(S3.now));put('saveSay',`<b>${S3.now<S3.usual-3?'Less than usual.':S3.now>S3.usual+3?'More than usual.':'About as much as usual.'}</b> About ${sg(S3.a_year,0).replace('+','')} a year, because the money went in month by month. Three years of monthly saving in the Nifty 500 usually gave ${un(S3.usual,0)}; ${S3.less_pct||'none'} in 100 gave less than now.`)}
  const YR=D.year?.rows||[],yk=deepYear(YR),Y0=YR[yk],run=YR.at(-1),runs=OPENYEAR===run?.[0],us=D.year?.usual,deepRun=yk===YR.length-1;
  if(!Y0){put('deepAsk','How deep are the falls of a year?');put('deepFig',NA)}
  told('how deep the Nifty 500 fell in each year',['deepSay','deepOn'],()=>{const q0=Math.abs(Y0[1])/Math.abs(us);
  put('deepAsk',deepRun&&runs?`How deep is the fall of ${Y0[0]} so far?`:`How deep was the fall of ${Y0[0]}?`);put('deepFig',sg(Y0[1]));put('deepOn',deepRun?`at its deepest, ${longDay(D.year.deepest_on)}`:'at its deepest');
  put('deepSay',`<b>${q0<.7?'Less deep than usual.':q0>1.4?'Deeper than usual.':'A usual depth.'}</b> In a usual year the Nifty 500 falls about ${un(us,0)} from a high at some point. <span>${runs?`The year${deepRun?'':' '+run[0]} so far: ${sg(run[2])}.`:`The year: ${sg(run[2])}.`}</span>`)});
  /* the wait */
  const far=longer.filter(w=>w[3]<LW[3]*1.5),oth=Object.entries(D.wait?.others||{}).filter(([k])=>k!=='Next 50'),past=oth.filter(([,d])=>d>LW?.[0]&&d>step(LW[0],20)),stay=oth.filter(([,d])=>!(d>LW?.[0]&&d>step(LW[0],20))),names=k=>SIZEN[k].replace(' companies','');
  put('waitAsk',!D.wait?'How long does a wait for a record last?':running?'How old is that record, and is such a wait usual?':'How long was the last long wait, and is that usual?');
  told('the waits for a record since 1999',['waitHead','waitSay'],()=>{if(!D.wait)throw Error('no closes since 1999');
  put('waitHead',running?longer.length&&far.length===longer.length?`A long wait. The ${longer.length===1?'longer one':num(longer.length)+' longer ones'} went far deeper.`:'A long wait.':LW?`${cap(plural(Math.round(LW[2]),'month'))}, to ${when(LW[1])}. ${!longer.length?'None since 1999 was longer.':`${cap(num(longer.length))} since 1999 ${longer.length===1?'was':'were'} longer.`}`:'No wait of a year or more is in these years.');
  if(LW)put('waitSay',`At the lowest point of ${running?'this':'the last long'} wait, on ${full(LW[4])}, the Nifty 500 was ${un(LW[3])} below its record.${longer.length===2?` In the two longer waits, from ${longer[0][0].slice(0,4)} and from ${longer[1][0].slice(0,4)}, it was ${un(longer[0][3],0)} and ${un(longer[1][3],0)} below.`:''}`);
  });
  put('waitOthers',running&&oth.length?(past.length?`Others have set a record since: ${and(past.map(([k,d])=>`${names(k)} ${k==='Nifty 50'?'':'last '}on ${full(d)}`))}.`:'')+(stay.length?` ${cap(and(stay.map(([k])=>names(k)))).replace('The 250 small','The 250 small ones').replace('ones and','and')} ${stay.length===1?'has':'have'} waited since ${full(stay.map(s=>s[1]).sort().at(-1))}.`.replace('ones has','ones have').replace('middle-sized has','middle-sized have').replace('micro has','micro have'):''):'');
  if(D.wait)put('waitSure',`<b>How sure?</b> ${cap(num(WAITS.length))} waits of a year or more are too few to call any length usual. Levels before 2012 are not from the exchange.`);
  /* price and profit */
  put('profitAsk','Did profits move with prices?');
  told('the profit behind the index',['profitHead','profitSay','profitWaits'],()=>{const P=D.profit.rows,pz=P.at(-1),p0=P[0],dp=pz[1]-100,de=pz[2]-100,pLate=D.profit.to<END,E=D.profit.earlier;
  put('profitAsk',Math.abs(dp)<5?'Prices stood still. Did profits?':dp<0?'Prices fell. Did profits?':'Prices rose. Did profits?');
  put('profitHead',`The price ${Math.abs(dp)<5?'stood still':dp<0?`fell ${un(dp,0)}`:`rose ${un(dp,0)}`}. Profit ${Math.abs(de)<.5?Math.abs(dp)<5?'did too':'stood still':(de<0?'fell':'grew')+` by about ${un(de,0)}`}.`);
  put('profitSay',`${pLate?`The profit figure of ${day0} has not arrived; the last one is of ${longDay(D.profit.to)}. `:''}Since the record of ${sinceM} the ${TMN} is ${Math.abs(dp)<.05?'where it was':`${dp<0?'down':'up'} ${un(dp)}`}. It cost ${nf(p0[3])} times its yearly profit then and ${pLate?'cost':'costs'} ${nf(pz[3],1)} times ${pLate?'at that close':'now'}.`);
  put('profitWaits',E.waits?`In ${E.waits===1?`one ${running?'earlier ':''}wait`:`${num(E.waits)} ${running?'earlier ':''}waits`} of over a year since 2012${running||E.waits<2?'':', this one among them'}, the Nifty 500’s profits ${E.fell?E.grew?`grew in ${num(E.grew)} and fell in ${num(E.fell)}`:`fell in ${E.waits===1?'it':'all'}`:`grew in ${E.waits===1?'it':'all'}`}.`:'')});
  /* what changed */
  const G=D.changed,mA=longDay(G.month_ago),yA=G.year_ago,F=D.flow,dd=(v,f,to)=>v==null?NA:f(v)+(to&&to<END?`<small>${day(to)}</small>`:'');
  put('changedLine',!a200?'':cLate?`The count of shares above their 200-day average has not arrived for ${day0}; on ${longDay(B.to)} it was ${w0(a200.now)} of 100.`:`Of 100 shares ${w0(a200.now)} ${is1(a200.now)} above their 200-day average; a month ago it was ${w0(then.month)}, a year ago ${w0(then.year)}.`);
  const p1=v=>sg(v),t1=v=>nf(v,1),k0=v=>sn(v/1000,0);
  put('changedTable',tbl('',['<span class="vh">Figure</span>',`Now<small>${day(END)}</small>`,`A month ago<small>${day(G.month_ago)}</small>`,`A year ago<small>${day(yA,{y:1})}</small>`],[
    row('Above their 200-day average<small>of 100 shares of the 750</small>',dd(a200?.now,w0,B.to),dd(then.month,w0),dd(then.year,w0)),
    row(`${TMN} above its average of ten months`,dd(G.ten.now,p1,ixTo),dd(G.ten.month,p1),dd(G.ten.year,p1)),
    row('Price to profit<small>times a year’s profit</small>',dd(G.times.now,t1,D.profit?.to),dd(G.times.month,t1),dd(G.times.year,t1)),
    row('Profit behind the 750<small>over 12 months</small>',dd(G.profit.now,p1,D.profit?.to),dd(G.profit.month,p1),dd(G.profit.year,p1)),
    row('250 small minus Nifty 100<small>over 12 months, points</small>',dd(G.small.now,lead,ixTo),dd(G.small.month,lead),dd(G.small.year,lead)),
    row(`Foreign money, net<small>21 trading days, ${R$} thousand Cr</small>`,dd(G.flow?.now,k0,F?.to),dd(G.flow?.month,k0),dd(G.flow?.year,k0)),
    row('Gold<small>over 12 months</small>',...D.beside?D.beside.twelve.map(v=>dd(v,p1)):['<span class="later">Not here yet</span>','',''])]));
  const x=G.ten.now,yc=G.year_change;
  put('tenSay',x==null?'':`${ixLate?`At the last close we have, of ${longDay(ixTo)}, the`:'The'} ${TMN} ${ixLate?'was':'is'} ${un(x)} ${x<0?'below':'above'} its average of ten months${yc==null?'':yc<=0&&yc>-1?`, ${x>0?'but':'and'} no higher than a year ago`:`; over a year it ${went(yc)}`}.`);
  const sm=G.small;put('smallSay',sm.now==null?'':`Over the ${ixLate?'12 months to '+longDay(ixTo):'last 12 months'} the index of the 250 small companies did ${Math.abs(sm.now).toFixed(1)} points ${sm.now<0?'worse':'better'} than the Nifty 100.${sm.year==null?'':` A year ago it was ${Math.abs(sm.year).toFixed(1)} ${sm.year<0?'behind':'ahead'}.`}`);
  /* earnings, dear or cheap */
  const EA=D.earning;if(EA){const q=EA.rows,z=q.at(-1),all=q.map(r=>r[1]),y=q.at(-5);
    put('earnAnswer',`${z[1]} of 100 are, ${z[1]===Math.max(...all)?`the most in the ${num(q.length)} quarters we can compare`:z[1]===Math.min(...all)?`the fewest in the ${num(q.length)} quarters we can compare`:`a year ago it was ${y?.[1]}`}.`);
    put('earnSay',`Of the 750 companies, ${z[1]} in 100 earned more in the quarter to ${longDay(z[0])} than in the same quarter a year before; the middle one earned ${un(z[2],0)} ${z[2]<0?'less':'more'}.`);
    const f=EA.fifths?.rows,up=f&&f.every((v,i)=>!i||v>=f[i-1]),mv=v=>Math.abs(v)<.5?'stood still':(v<0?'lost ':'gained ')+un(v,0);put('fifthSay',!f?'':up?`The more a company’s profit grew since ${sinceM}, the better its price held: the weakest fifth ${mv(f[0])}, the strongest ${mv(f[4])}.`:`Since ${sinceM} the fifth of the companies whose profit fell most ${mv(f[0])}, the fifth whose profit grew most ${mv(f[4])}.`)}
  else{put('earnAnswer',LATER+'the results of the quarter.');put('earnSay',LATER+'how many of the companies earned more than a year before.')}
  put('nextResults',!D.results_next?'':D.results_next>END?` The first results of the next quarter are announced for ${full(D.results_next)}.`:` The first results of the next quarter were due on ${full(D.results_next)}; it is counted here once most companies have reported.`);
  told('what a rupee of yearly profit costs, by size',['dearAnswer','dearSay'],()=>{const DR=D.dear.rows,dLate=D.dear.to<END,dearer=DR.filter(r=>r[1]>r[2]).map(r=>r[0]),nm=a=>and(a.map(k=>names(k))),dw=!dearer.length?'no size costs more for its profit than on its middle day':dearer.length===DR.length?'every size costs more for its profit than on its middle day':`${dearer.length===1?'only '+SIZEN[dearer[0]]:nm(dearer)} ${dearer.length===1&&dearer[0]==='Nifty 50'?'costs more for its profit than on its':'cost more for their profit than on their'} middle day`;
  put('dearYears',`Under ${num(Math.floor((new Date(D.dear.to)-new Date('2021-04-01'))/31556952e3)+1)} years`);
  put('dearAnswer',`${dLate?`On ${longDay(D.dear.to)} `:''}${dLate?dw.replace(/costs?/,'cost'):cap(dw)}.`);const cheap=DR.filter(r=>r[1]<r[2]).map(r=>r[0]);
  put('dearSay',`${dLate?many('figures',D.dear.to)+' ':''}Against their own usual since April 2021, ${cheap.length?`${nm(cheap)} ${cheap.length===1&&cheap[0]==='Nifty 50'?'costs less for its':'cost less for their'} profit`:'no size costs less for its profit'}${cheap.includes('250 micro')?'; for the micro ones that count is unsure':''}.`)});
  money_();
  /* how many shares rise */
  const bh=(v,o,k)=>v==null?LATER+'the count of shares above their average.':cLate?'Today’s count of shares above their average is missing.':`${w0(v.now)} of 100 shares ${is1(v.now)} above their <span class="nb">${k}-day</span> average.${o.record==null?'':` ${TOPDAY?'At the index’s highest close':'On '+REC} it was ${w0(o.record)}.`}`;
  const bs=(v,o,k)=>v==null?'':cLate?`The last one we have is of ${longDay(B.to)}: ${w0(v.now)} of 100 were above their ${k}-day average. ${w0(v.usual)} is usual ${since}.`:`<span class="wide">Of the ${TMN}’s shares ${w0(v.now)} in 100 ${is1(v.now)} above their ${k}-day average;</span> ${w0(v.usual)} is usual ${since}. It was ${w0(o.month)} a month ago and ${w0(o.year)} a year ago.`;
  put('breadthHead',bh(a200,then,200));put('fiftyHead',bh(a50,t50,50));put('breadthSay',bs(a200,then,200));put('fiftySay',bs(a50,t50,50));put('fiftyMore',t50.before==null||cLate?'':` It was ${w0(t50.before)} the day before.`);
  const sp=B.spells;put('breadthSpell',!sp?.earlier?'':`${sp.since?`The count above the 200-day average fell below 40 on ${when(sp.since)} and has not been back at 55 since: ${plural(sp.days,'trading day')} ${cLate?'to '+longDay(B.to):'so far'}. In ${num(sp.earlier)} earlier spells`:`${cLate?`On ${longDay(B.to)} it was not in a long low spell.`:'It is not in a long low spell now.'} In ${num(sp.earlier)} spells below 40`} ${since} it took ${sp.shortest} to ${sp.longest} trading days to be back at 55, in the middle case ${sp.middle}.`);
  /* one fallen share */
  const W12=D.windows[12]||{},ix12=W12.index_pct;
  if(M){put('mineHead',`${M.worse<45?'No: ':''}${M.worse} of 100 shares fell further, ${M.better} did better.`);put('mineIndex',`${ix12==null?`Over the same 12 months the middle share of the ${TMN}`:`The ${TMN} ${went(ix12)} over the same 12 months, its middle share`} ${ix12==null?went(M.middle,0):Math.abs(M.middle)<.5?'did not move':(ix12<0===M.middle<0&&Math.abs(ix12)>.05?'':(M.middle<0?'fell ':'rose '))+un(M.middle,0)}: half did better, half worse. <span class="wide">About ${M.gained} in 100 gained 20% or more.</span>`);
    put('mineSure',`The 12 months are exact: the ${M.of} companies in the index on ${full(W12.since)}.`);put('minePhone',`<b>In the picture of 100 shares above</b> about ${M.gained} in 100 gained 20% or more. The 12 months are exact: the ${M.of} companies in the index on ${full(W12.since)}; one bar stands for seven or eight of them.`)}
  put('flatYears',D.flat?`In earlier years in which the Nifty 500 moved by less than 5%, ${D.flat.pct} of 100 fell further than 25%, on average.${ix12!=null&&Math.abs(ix12)>5?' This time the market moved by more, so that is no yardstick for it.':''}`:'');
  put('weights',D.weights?`Of ${R$}100 in the 750, as the index weighs them, ${R$}${D.weights['Nifty 50']} is the Nifty 50, ${R$}${D.weights['250 micro']} the 250 micro companies (${D.weights.on&&D.weights.on!==END?`weights of ${longDay(D.weights.on)}, carried on with the indices to `:''}${longDay(ixTo)}).`:'');
  const C=D.come,r2=C?.rows[1],r3=C?.rows[2],SR=D.since_record;
  put('backAnswer',!C?LATER+'how many fallen shares came back.':`Of those 20 to 30% below their one-year high, ${C.back} of 100 were back at it within a year; of all shares, ${C.rose_as_much} rose as much.`);
  put('backSay',!C?'':`Of shares 20 to 30% below their one-year high, ${r2[1]} in 100 were back at it within a year and ${r2[2]} within three; of those 30 to 50% below, ${r3[1]} and ${r3[2]}.`);
  put('backSame',!C?'':`${C.rose_as_much>=C.back-2?'A fall of 20 to 30% gave no extra chance: of':'Of'} all shares on the same days, ${C.rose_as_much} in 100 rose as much within a year.`);
  put('backNow',!SR?'':`Of the ${TMN}’s shares on ${PEAK}, ${SR.back} in 100 now stand at or above their price of that day; the middle one is ${un(SR.middle,0)} ${SR.middle<0?'lower':'higher'}.`);
  gap_(day0);
  /* new highs, new lows */
  if(HL){const v=HL.week,wTo=HL.weeks?.at(-1)?.[0]||HL.to,wLate=wTo<END,hw=longDay(wTo),same=Math.abs(v)<.05,n=Math.abs(v).toFixed(1),l=same?'as many of the 750 made a one-year high as a one-year low':`more of the 750 made a one-year ${v<0?'low than a high':'high than a low'}: ${n} in 100, net`;
    put('highsAnswer',wLate?`The count of the seven days to ${day0} has not arrived.`:same?'As many highs as lows in the last seven days.':`New ${v<0?'lows':'highs'}: ${n} more of 100 shares in the last seven days.`);put('highsWeek',`${wLate?`The count of the seven days to ${day0} has not arrived. In the seven to ${hw}`:`In the last seven days, to ${hw},`} ${l}. Usually highs lead by ${HL.week_usual}.`);
    put('highsMost',`The most highs on one day ${since} were ${HL.most_highs[1]}, on ${full(HL.most_highs[0])}; the most lows ${HL.most_lows[1]}, on ${full(HL.most_lows[0])}.`)}
  else put('highsAnswer',LATER+'the count of highs and lows.');
  sizes_(day0);
  /* the long run */
  told('how many starts ended in a loss',['keptHead','keptSay'],()=>{const K=D.years_kept,k1=K[0]?.[1],none=K.find(r=>r[1]===0),kv=n=>K.find(r=>r[0]===n)?.[1];
  put('keptHead',`After one year ${k1>=22&&k1<=28?'a quarter':`${w0(k1)} of 100`} showed a loss. ${none?`After ${num(none[0])}, none so far.`:`After ten, ${w0(kv(10))}.`}`);
  put('keptSay',`One sum, put in once: of all month-end starts since June 1999, ${w0(k1)} of 100 showed a loss after one year, ${w0(kv(3))} after three and ${w0(kv(5))} after five.`)});
  const U=D.start?.usual;if(!U)put('startAnswer',LATER+'every starting month since June 1999.');else{put('startAnswer',`The usual starter was once ${un(U.worst,0)} under water.`);put('startSay',`${U.under_20_pct} in 100 were once 20% or more under. In the usual case the last day under cost came about ${U.months} months after the start.`);put('startOf',`The usual figures: ${U.starts} starts to ${myr(U.to)}.`)}
  const T0=D.y2010;put('y2010Answer',!T0?LATER+'what became of the companies of 2010.':`${T0.rows[0]} of 100 beat the Nifty 500; ${T0.below} are below their price of then.`);
  put('y2010Say',!T0?'':`Of the Nifty 500’s companies of January 2010, ${T0.rows[0]} in 100 have beaten it since, ${T0.below} are below their price of then and ${T0.rows[3]} have lost more than half. ${T0.gone} no longer trade under that name.`);
  /* great falls */
  told('the falls of the Nifty 500 since 1999',['tenHead','tenFalls','tenSure'],()=>{const N=D.falls,ruin=N.filter(f=>f.further<=-50),rest=N.filter(f=>f.further>-50),most=Math.max(...rest.map(f=>Math.abs(f.further)));
  put('tenHead',`${cap(num(N.length))} times it stood 15% below its record. ${ruin.length===2?'Twice':cap(num(ruin.length))+' times'} it then lost more than half of what was left.`);
  put('tenFalls',`In the other ${num(rest.length)} of these ${num(N.length)} falls of the Nifty 500 since 1999 the rest of the fall was ${un(most,0)} or less. The ${num(ruin.length)} ruinous ones began at the records of ${and(ruin.map(f=>f.record.slice(0,4)))}.`);
  put('tenSure',`<b>How sure?</b> ${cap(num(N.length))} cases, ${ruin.length===2?'both':'the'} ruinous ones before 2010.${N.at(-1).back?'':' The last bar belongs to a fall that has not ended.'}`)});
  told('the deepest fall of each year',['yearSay','yearUsual'],()=>{const ds=`In a usual year the Nifty 500 falls about ${un(us,0)} from a high at some point; ${Math.abs(run[1])<.05?`in ${run[0]} it has not fallen from one so far`:`in ${run[0]}${runs?', so far,':''} it was ${un(run[1])}, on ${longDay(D.year.deepest_on)}`}.`;put('yearUsual',ds);
  put('yearSay',`<span class="wide">${ds}</span> Of the ${D.year.with_a_fall} full years since 2000 with a fall of 10% or more, ${D.year.higher} still ended higher.`)});
  told('what followed a quick fall',['quickAnswer','quickSay','quickTable'],()=>{put('quickAnswer',`The next three months were ${Q.more_pct>Q.any_more_pct+4?'rougher than usual':'about as usual'}, the next year was ${Math.abs(Q.higher_pct-Q.any_higher_pct)<5?'not':Q.higher_pct>Q.any_higher_pct?'better':'worse'}.`);
  put('quickSay',`After a fall of 3% or more in four trading days the Nifty 500 fell another 5% within three months in ${Q.more_pct} of 100 cases; after any day it does so in ${Q.any_more_pct}. A year later it was higher in ${Q.higher_pct} of 100, after any day in ${Q.any_higher_pct}.${Q.most_fall?` On days when the index falls 2% or more, about ${Q.most_fall} of 100 companies fall.`:''}`);
  put('quickTable',tbl('',['<span class="vh">What came next</span>','After such a fall','After any day'],[row('Another 5% lower<small>within three months</small>',`${Q.more_pct} of 100<small>${Q.more[0]} of ${Q.more[1]} falls</small>`,`${Q.any_more_pct} of 100`),row('Higher<small>a year later</small>',`${Q.higher_pct} of 100<small>${Q.higher[0]} of ${Q.higher[1]} falls</small>`,`${Q.any_higher_pct} of 100`)]))});
  if(!S3){put('saverAsk','What do three years of monthly saving give?');put('saverHead',LATER+'what monthly saving gave.')}else{put('saverAsk',S3.now<0?'Three years of monthly saving, and a loss?':S3.now<S3.usual*.4?'Three years of monthly saving, almost nothing?':'What do three years of monthly saving give?');put('saverHead',`Three years of monthly saving ${S3.now<0?`lost ${un(S3.now)}`:`gave ${un(S3.now)}`}. The usual three years gave ${un(S3.usual,0)}.`);put('saverSay',`That is the ${S3.now<0?'loss on':'gain over'} the money paid in, in the Nifty 500, not a yearly return. ${S3.loss_pct} in 100 such stretches ended in a loss.`);
    put('saverTable',tbl('',['Monthly for','Now','Usual','Worst','Loss<small>of 100</small>'],[1,3,5,10].filter(y=>D.saving[y]).map(y=>{const s=D.saving[y];return row(`${y} year${y>1?'s':''}`,sg(s.now),sg(s.usual),sg(s.worst),s.loss_pct)})))}
  /* gold, bonds and cash beside the shares: one sum on the day of the record, monthly payments, one payment a year */
  {  const GB=D.beside,Y0=GB?.years?.[0],GW=v=>un(v,0);
  if(GB&&Y0){
    const r=GB.record,ahead=since0?[['gold',r.gold],['bonds',r.bonds]].filter(x=>x[1]!=null&&r.index!=null&&x[1]>r.index).map(x=>x[0]):[],near=(a,b)=>Math.abs(a/b-1)<.05,dv=GB.with_dividends,lk=v=>R$+nf(v)+' lakh',price=near(Y0[3],Y0[2])?'about level':Y0[3]>Y0[2]?'ahead':'behind';
    put('goldAnswer',`${since0?`Since the record, ${ahead.length?'yes':'no'}. `:''}From ${Y0[0]} gold is ${price} on price${dv&&near(Y0[3],dv)&&price!=='about level'?', about level once dividends are counted':''}.`);
    put('goldYears',`${R$}1 lakh at the start of each year since ${Y0[0]}, ${lk(Y0[1])} in all: about ${lk(Y0[2])} in the Nifty 500, ${lk(Y0[3])} in gold.${dv?` Once dividends are counted (an estimate) the Nifty 500 comes to about ${lk(dv)}${near(Y0[3],dv)?': the two are about level':''}.`:''}`);
    put('goldShares',since0&&r.gold!=null?`Since the record of ${sinceM} gold ${r.gold<0?'lost':'gained'} ${GW(r.gold)}${r.bonds==null?'':`, government bonds ${r.bonds<0?'lost ':''}${GW(r.bonds)}`}${r.cash==null?'':`, cash ${GW(r.cash)}`}; the Nifty 500 ${Math.abs(r.index)<.5?'stands where it stood':`${r.index<0?'lost':'gained'} ${GW(r.index)}`}.`:'');
    put('goldHigh',`${since0?running?'The count starts on the day of the shares\u2019 highest close. ':'The count starts on a day of dear shares. ':''}${GB.under[0]<-1?`Gold is now ${GW(GB.under[0])} below its own high of ${full(GB.under[1])}. `:''}Gold: the price of a fund that holds it${GB.to&&GB.to<END?', to '+longDay(GB.to):''}. Bonds: government bonds of four to eight years, interest counted. Cash: money lent overnight.${r.bonds==null?` ${LATER}bonds and cash.`:''}`);
    const N3=[['Gold','gold'],['Government bonds','bonds'],['Cash','cash'],['Nifty 500','index']];
    put('goldTable',tbl('',['<span class="vh">Where the money was</span>',...since0?['One sum on '+day(since0,{y:1})]:[],'36 equal monthly payments'],N3.map(([n,k])=>row(n,...since0?[r[k]==null?NA:sg(r[k])]:[],GB.monthly[k]==null?NA:sg(GB.monthly[k])))));
  }else{put('goldAnswer',LATER+'the prices of gold and of bonds.');put('goldYears',LATER+'what gold, government bonds and cash gave over the same years.');put('goldShares',since0?`The Nifty 500 ${went(I500(since0))} since the record of ${sinceM}; three years of monthly payments in it gave ${S3?sg(S3.now):NA}. Gold and bonds would stand beside these.`:'');put('goldHigh','');put('goldTable','')}
  /* what became of a share that closed at its lowest allowed price */
  const SK=D.stuck,sp=SK?.spells;
  if(SK){put('stuckAnswer',`The next day ${SK.one_price} of 100 were free; ${SK.moved} if the share still moved that day.`);
    put('stuckSay',`After a day at one price, the lowest allowed, ${SK.one_price} of 100 shares were free the next day; ${SK.moved} if the share still moved that day (${nf(SK.shares)} shares, since April 2016).`);
    put('stuckLasted',sp?.two!=null?`Both kinds together, middle, small and micro companies only: in ${sp.two} of 100 cases it lasted two trading days, ${sp.three_four} three or four, ${sp.five} five or more.${sp.year_after==null?'':` A year after three or more the share ${Math.abs(sp.year_after)<1?'was level':`was ${GW(sp.year_after)} ${sp.year_after<0?'lower':'higher'}`} in the middle case; the usual share ${Math.abs(sp.usual_after)<1?'was level':`was ${GW(sp.usual_after)} ${sp.usual_after<0?'lower':'higher'}`}.`}`:'');
    put('stuckHow','Up to 2026 worked out from closing prices, not the exchange\u2019s own list.')}
  else{put('stuckAnswer',LATER+'how often it is free the next day.');put('stuckSay',LATER+'how often a share that closed at its lowest allowed price could be sold the next day.');put('stuckLasted','');put('stuckHow','')}}
  /* the seven signs about the strongest shares, and where they stand: one table with what each told. The first four are one reading (the statistician, 28 December) */
  const N7=D.signs,cu=N7?.cut||{},of100=' of 100 or fewer',SEVEN=[['above200','Index above its 200-day average','a little',sg],['above10','Index above the average of its last ten month ends','the same again, weaker',sg],
      ['few200',`Few shares above their 200-day average: ${cu.few??40}${of100}`,'the same again, weaker',v=>nf(v)],['fewpass',`Few shares pass the filters of our Screener${cu.pass==null?'':`: ${nf(cu.pass)}${of100}`}`,'the same again, weaker',v=>nf(v)],
      ['foreign',`Heavy foreign buying${cu.flow==null?'':`: ${crs(cu.flow)} or more in a month`}`,'nothing',v=>sn(v/1e3,0),`${R$} thousand Cr; `],['jump',`A jump in the shares above their 50-day average: by ${cu.jump??15} of 100 since the last month end`,'nothing',v=>nf(v)],
      ['rebound',`A sharp rebound: ${cu.up??5} points up this month, to within ${cu.near??3}% of the one-year high`,'nothing',sg]],
    stands=(r,day)=>{const hi=r.lower>=50,k=Math.round(hi?r.lower:100-r.lower);return`${day?'on '+longDay(day):'now'} ${k>=100?(hi?'the highest':'the lowest'):`${hi?'higher':'lower'} than ${r.of==='days'?'on':'at'} ${k} of 100 ${r.of}`} since ${r.since}`};
  put('sevenSigns',`<tr class="grp"><th scope="rowgroup" colspan="5">About the 100 strongest shares</th></tr><tr class="hd"><th scope="col" class="t">The sign</th>${['3 months ago','1 month ago','Now'].map(h=>`<th scope="col">${h}</th>`).join('')}<th scope="col" class="t told">What it told</th></tr>`+SEVEN.map(([k,n,told,f,unit=''])=>{const r=N7?.rows[k];
    return`<tr><th scope="row">${n}<small>${r?unit+stands(r,k==='foreign'?null:r.to):'Not here yet'}</small><small class="told2">It told: ${told}</small></th>${[0,1,2].map(i=>`<td>${r&&r.was[i]!=null?f(r.was[i]):NA}${i===2&&r&&r.there!=null?`<small>${r.there?'yes':'no'}</small>`:''}</td>`).join('')}<td class="t told">${told}</td></tr>`}).join(''));
  put('sevenSay',!N7?'':`Yes or no: whether the sign is there at the close of ${longDay(END)}. That says where it stands, not what comes next. The first four are nearly one reading, so four of them are not four votes. All are of the Nifty 500; three months ago is ${longDay(N7.on[0])}, one month ago ${longDay(N7.on[1])}.${N7.rows.foreign?` Foreign money: 21 trading days${N7.rows.foreign.to?', the last of them '+longDay(N7.rows.foreign.to):''}.`:''}`);
  const Z=D.weather;put('signWeather',Z?`About the 100 strongest shares: after months that ended with the index above that average they led the average share by ${lead(Z.after_above).replace('+','')} points the next month, after the others ${Math.abs(Z.after_below)<.25?'they did not':`by ${lead(Z.after_below)}`}. A little, not proven.`:'');
  if(D.loss)put('lookLoss',`<b>How often you look changes what you see.</b> A look at the Nifty 500 shows a loss on ${D.loss.day} of 100 days, over a year on ${D.loss.year}, over five years on ${D.loss.five}.`);
  put('agesline',`Prices: ${full(END)}.`);const age=(a,b)=>`<tr><th scope="row">${a}</th><td>${b}</td></tr>`;
  put('ages',`<table class="ages"><tbody>${age('Prices',full(END))+age('Indices',ixTo?full(ixTo):'Not here yet')+(F?age('Foreign money',`Trading days to ${full(F.to)}`)+age('Indian institutions',`${F.now.indian_to?`Days to ${longDay(F.now.indian_to)}, months`:'Months'} to ${myr(F.last.month)}`):'')+(EA?age('Company profits',`Quarter to ${full(EA.quarter)}`):'')+(D.gaps?age(`The ${D.gaps.of} shares`,`${D.gaps.old?`${D.gaps.old} ${D.gaps.old===1?'has':'have'} no close of ${longDay(END)}: the last one before it stands in`:`Each has a close of ${longDay(END)}`}; ${D.gaps.gap||'none'} ${D.gaps.gap===1?'misses':D.gaps.gap?'miss':'of them misses'} more than one close in ten of the last 12 months`):'')+age('Dividends','Left out of every price')+age('Short histories','Micro companies: 2021. Price to profit: April 2021. Nifty Total Market, highs and lows: October 2021. Indian institutions: January 2021. Single shares: 2010. Nifty 500: June 1999, its levels before 2012 not from the exchange')}</tbody></table>`);
}
const I500=d=>{const a=IXR.find(r=>r[0]>=d);return a?(IXR.at(-1)[1]/a[1]-1)*100:null};
/* who bought, who sold */
function money_(){
  const F=D.flow;if(!F){['moneyHead','flowSince'].forEach(k=>put(k,LATER+'the figures of who bought and who sold.'));return}
  const L=F.last,n=F.now,R=F.record,lm=mName(L.month),side=v=>v<0?'sold':'bought',sig=v=>v>0?'+\u2060':v<0?'\u2212\u2060':'',f=v=>sig(v)+lakh(v),fs=v=>sig(v)+crs(v),from=myr(R.from+'-01'),to=myr(L.month+'-01'),e=v=>(v<0?'\u2212':'+')+Math.abs(hund(v)).toLocaleString('en-IN'),nd=longDay(F.to),nm=mName(n.month),nowName=n.whole?nm:`${nm}, to the ${ord(dt(F.to).getUTCDate())}`;
  const same=n.month===L.month,swapped=L.foreign*R.foreign<0&&L.indian*R.indian<0;
  put('moneyHead',`${R.foreign<0===R.indian<0?`Since the record both foreigners and Indian institutions ${side(R.indian)}.`:`Since the record foreigners ${side(R.foreign)} and Indian institutions ${side(R.indian)}.`} In ${lm} ${swapped?'they swapped':L.foreign*L.indian>0?`both ${side(L.indian)}`:R.foreign*R.indian>0?`foreigners ${side(L.foreign)} and Indian institutions ${side(L.indian)}`:'they did so again'}.`);
  put('moneySay',`From ${from} to ${to} foreign investors ${R.foreign<0?'sold':'bought'} ${crs(R.foreign)} more than they ${R.foreign<0?'bought':'sold'}. Indian institutions ${R.indian<0?'took out':'put in'} ${R$}${(Math.abs(R.indian)/1e5).toFixed(1)}\u00a0lakh\u00a0Cr.`);
  put('flowMonthSay',`In ${lm} alone foreign investors ${side(L.foreign)} ${crs(L.foreign)}, net${F.largest&&F.times_the_next>=1.5?`, ${F.times_the_next>=2?'more than twice':'far more than'} any other month since 2016`:''}${same?'':`, and in ${nowName}${n.whole?'':','} they ${side(n.foreign)} ${crs(n.foreign)}`}.`);
  put('soldBefore',L.indian<0&&F.sold_before?`Indian institutions sold in ${lm} for the first time since ${myr(F.sold_before+'-01')}.`:'');
  const tr=(h,s,q,ind,u)=>row(h+(s?`<small>${s}</small>`:''),`${(u?fs:f)(q.foreign)}<small>exchange ${u?e(q.exchange):lk2(q.exchange)}, <span>new shares ${u?e(q.new):lk2(q.new)}</span></small>`,ind);
  /* a month that is over and whose Indian figure the exchange has not posted keeps its row: on 4 January December was in no line */
  const between=F.rows.filter(r=>r[0]>L.month&&r[0]<n.month).reverse().map(r=>tr(mName(r[0]),'',{foreign:r[3],exchange:r[1],new:r[2]},'<span class="later">Not here yet</span>',1));
  put('indianKind',same||!n.indian_to?'':`<b>In ${nm} the Indian figure counts banks, insurers and mutual funds only.</b> Every other row counts all Indian institutions; that figure comes when the month is published. `);
  put('moneyTable',tbl('money',['<span class="vh">When</span>','Foreign investors','Indian institutions'],[...same?[]:[tr(nowName,'',n,n.indian==null?'<span class="later">Not here yet</span>':fs(n.indian)+(n.indian_to?`<small>to the ${ord(dt(n.indian_to).getUTCDate())}, in part</small>`:''),1)],...between,tr(lm,'',L,f(L.indian)),tr(`12 months to ${lm}`,'',F.twelve,f(F.twelve.indian)),tr('Since the record',`${from} to ${to}`,R,f(R.indian)),row(`Since ${myr(F.indian_since.from+'-01')}<small>to ${to}</small>`,f(F.indian_since.foreign),f(F.indian_since.indian))]));
  const A=F.all,as=`From January 2016 to ${full(F.to)} foreign investors`;put('flowSince',`${as}: ${f(A.foreign)} (exchange ${lk2(A.exchange)}, new shares ${lk2(A.new)}).`);const op=` In the 12 months to ${lm} the two were on opposite sides in ${F.opposite}.`;put('opposite',op);
  put('flowSinceMore',`${as} ${A.foreign<0?'took out':'put in'} ${crs(A.foreign)}, net (exchange ${lk2(A.exchange)}, new shares ${lk2(A.new)}).${op}`);put('flow21from',`; the last 21 trading days we hold begin on ${longDay(F.twenty_one.from)} and end on ${nd}`);
  /* beside the value of the companies: of every \u20B91,000 how many rupees */
  const V=F.of_value,worth=v=>Math.abs(v)<.005?'nothing':Math.abs(v)<.995?`${Math.round(Math.abs(v)*100)} paise`:R$+nf(Math.abs(v),2);put('moneyWorth',!V?'':`<b>Beside what the companies are worth now:</b> all ${V.of} together ${R$}${nf(V.worth/1e5)}\u00a0lakh\u00a0Cr. Of every ${R$}1,000 of that, foreign investors ${side(n.foreign)} ${worth(V.now)} in ${nowName}, and ${side(F.twelve.foreign)} ${worth(V.twelve)} in the 12 months to ${lm}. Their figure counts smaller companies too.`);
  put('byReport',`Counted by trading day, the last one held is ${nd}; newspapers count by the day of the report, one day later, and show ${crs(F.by_report)} for ${nm}.`);
}
/* an answer for which nothing was written says so */
const unsaid=()=>$$('h1[data-t],.big2[data-t],summary>span [data-t]').forEach(e=>{const k=e.dataset.t;if(!$$(`[data-t="${k}"]`).some(q=>q.textContent.trim()))put(k,LATER+'the figures of this answer.')}),
  /* and no "How sure?" stands alone */sureless=()=>$$('.sure').forEach(e=>{if(e.textContent.trim()==='How sure?')e.hidden=true});
function gap_(day0){
  const G=D.gap;if(!G){put('gapAnswer',LATER+'how such gaps ended.');return}
  const z=G.rows.at(-1),C=G.cases,over=C.filter(c=>c.to),up=over.filter(c=>c.caught_up).length,open=C.find(c=>!c.to),wide=z[3]>G.usual+3,late=G.to<END;
  put('gapAnswer',`${cap(num(over.length))} such gaps have closed. In ${num(up)} the middle share caught up.`);const q=$('#gap summary b');if(q&&!wide)q.textContent='How far ahead of its middle share is the index?';
  put('gapSay',`${late?gone('figure',G.to)+` On ${longDay(G.to)} the`:'The'} Nifty 500’s middle share ${late?'stood':'stands'} ${un(z[1],0)} below its own highest close of the past year, the index ${Math.abs(z[2])<.5?'at or close to':un(z[2],0)+' below'} its own: ${nf(z[3])} points apart, where ${nf(G.usual,1)} is usual. In ${over.length-up===1?'one case':`the other ${num(over.length-up)} cases`} the middle share did worse than the index.`);
  const both=over.filter(c=>c.caught_up&&c.index<0&&c.middle<0).length;put('gapSure',`<b>How sure?</b> ${cap(num(over.length))} cases since 2010: no percentage, no forecast.${both?` In ${num(both)} of the ${num(up)} both fell.`:''} The gap can also close without shares rising, because a high drops out after a year.`);
  const mon3=s=>MON[+s.slice(5,7)-1].slice(0,3)+' '+s.slice(0,4),r=(h,c,t)=>`<tr><th scope="row">${h}</th><td>${sg(c.index)}</td><td>${sg(c.middle)}</td><td class="t">${t}</td></tr>`;
  put('gapTable',`<table class="tbl num mini txt"><thead><tr><th scope="col" class="t">The gap lasted</th><th scope="col">Nifty 500</th><th scope="col">Middle share</th><th scope="col" class="t">Against the index</th></tr></thead><tbody>${over.map((c,i)=>r(`${i+1}. ${mon3(c.from)===mon3(c.to)?mon3(c.from):mon3(c.from)+' to '+mon3(c.to)}`,c,c.caught_up?'<b>caught up</b>':'did worse')).join('')}${open?r(`Now, since ${day(open.from,{y:1})}`,open,'still open'):''}</tbody></table>`);
}
/* sizes, sectors, the strongest */
function sizes_(day0){
  const PR=D.by_year.pairs,k=pickYear(PR),p=PR[k],part=OPENYEAR===p?.[0],get=(y,s)=>D.by_year.rows.find(r=>r[0]===y&&r[1]===s);
  if(p){const s=get(p[0],'250 small'),in_=`In ${p[0]}`;put('bysizeHead',Math.abs(p[3])<.5?`${in_} large and smaller shares did about the same.`:p[1]>=-2&&p[2]<=-5?`${in_} only <span class="nb">the Nifty 100’s</span> shares held up.`:p[3]<0?`${in_} <span class="nb">the Nifty 100’s</span> shares did better than the smaller ones.`:`${in_} the smaller shares did better than <span class="nb">the Nifty 100’s</span>.`);
    const hide=s&&s[7]!=null?`the index of the 250 small companies ${went(s[7])}, while their middle share ${went(s[4])}.`:'';put('bysizeSay',`${part?`To ${day0} the`:`In ${p[0]} the`} middle share of the Nifty 100 ${went(p[1])}, that of the other 400 in the Nifty 500 ${went(p[2])}. <span class="wide">${hide?(s[7]-s[4]>=3?'An index can hide that: '+hide:cap(hide)):''}</span>`);put('bysizeHide',!hide?'':s[7]-s[4]<3?`<b>In ${p[0]}${part?', to '+day0:''}</b> ${hide}`:`<b>An index can hide</b> how the middle share did: in ${p[0]}${part?', to '+day0+',':''} ${hide}`);
    const OV=overYears(PR),n=OV.length,b=OV.filter(q=>q[3]>0).length,good=OV.filter(q=>q[4]>=15),gb=good.filter(q=>q[3]>0).length,bad=OV.filter(q=>q[4]!=null&&q[4]<15),bw=bad.filter(q=>q[3]<0).length,near=OV.filter(q=>Math.abs(q[3])<5).length,luck=Math.abs(2*b-n)<2*Math.sqrt(n);
    put('bysizeFrom',String(PR[0][0]));put('yearsCount',`<b>Smaller shares did better in ${b} of ${n} years, worse in&nbsp;${n-b}</b>${luck?': no more than chance would give.':'.'}`);const yg=`did better in ${gb} of the ${good.length} years in which the Nifty 500 rose 15% or more, and worse in ${bw} of the other ${bad.length}.`;put('yearsGood',good.length+bad.length?'They '+yg:'');put('yearsPhone',good.length+bad.length?'<b>In the picture of the years above</b> smaller shares '+yg:'');
    put('yearsSure',`In ${near} of the ${n} years the difference was under 5 points. <span class="wide">The line at 15% was drawn after seeing the years, and what a year brings is known only at its end: this</span><span class="slim">This</span> describes, it does not predict.`)}
  const W=D.windows,w=W[12]||{},bu=D.beat_usual?.pct;
  put('usualAnswer',!W[12]?LATER+'who was in the index a year ago.':w.beat_the_index_pct==null?gone('index’s close',D.to.market):`${w.beat_the_index_pct} of 100 shares beat the index over the last 12 months${bu==null?'':`; ${bu} is usual`}.`);
  put('usualSay',w.index_pct==null?'':`Over the last 12 months the ${TMN} ${went(w.index_pct)}, its middle share ${Math.sign(w.index_pct)===Math.sign(w.middle_share_pct)?un(w.middle_share_pct):went(w.middle_share_pct)}.${bu==null?'':` A middle share behind the index is the usual case: since October 2021, ${bu} of 100 beat it.`}`);
  const V=(D.kept_for||[]).find(r=>r.years===5);put('fiveYears',V?`Held for five years, in the middle case of ${V.starts} starting quarters since 2010, ${V.below>=30&&V.below<=36?'a third':`${V.below} of 100`} of the Nifty 500’s shares were below their buying price; the middle share ${V.middle<0?'lost':'gained'} ${un(V.middle,0)}, the index ${un(V.index,0)}.`:'');
  put('windowTable',!W[12]?'':tbl('',[`To ${full(END).replace(/\u00a0/g,' ')}`,'Nifty <br class="slim">Total <br class="slim">Market','Average share','Middle share','Beat the index<span class="slim">, of 100</span>'],[1,3,6,12].filter(m=>W[m]).map(m=>{const q=W[m];return row(`${m} month${m>1?'s':''}<small>from ${(m===12?full(q.since):longDay(q.since)).replace(/\u00a0/g,' ')}</small>`,sg(q.index_pct),sg(q.average_share_pct),sg(q.middle_share_pct),q.beat_the_index_pct==null?NA:`${q.beat_the_index_pct}<span class="wide"> of 100</span>`)})));
  /* large companies since the quarter's end */
  const Z=D.sizes,s0=Z.since,n5=s0.find(r=>r[0]==='Nifty 50'),fr=Z.from&&longDay(Z.from),known=s0.filter(r=>r[1]!=null&&r[2]!=null);
  if(n5&&n5[1]!=null&&n5[2]!=null){const top=s0.every(r=>r[1]<=n5[1])&&n5[1]>0,q=n5[2]/n5[1],others=known.filter(r=>r!==n5&&r[2]>r[1]).length,no=known.length-1,down=s0.every(r=>r[1]!=null&&r[1]<0),grew=known.filter(r=>r[2]>0).length;
    put('largeAsk',top?`From ${fr} to ${day0} large companies did the lifting. Did they earn it?`:down?`From ${fr} to ${day0} all ${num(s0.length)} sizes fell. Did their profit fall too?`:`From ${fr} to ${day0}: which sizes rose, and did they earn it?`);
    put('largeHead',top?q>=1?'Yes. Their profit rose more than their price.':q>=.5?'For the larger part. The rest is a higher price for the same profit.':q>0?'Only in part. Most of their rise is a higher price for the same profit.':'No. The profit behind them did not grow.':down?grew===known.length?`No. In all ${num(grew)} the yearly profit grew.`:grew?`In ${num(known.length-grew)} of the ${num(known.length)} it did not grow.`:'It did not grow in any of them.':n5[2]>n5[1]?'Among the largest profit did better than the price.':'Among the largest the price did better than profit.');
    put('largeSay',`Since ${fr} the Nifty 50 ${went(n5[1])}, the yearly profit behind it ${Math.sign(n5[1])===Math.sign(n5[2])?un(n5[2]):went(n5[2])}. In ${others===no?`the ${num(no)} other sizes profit did`:others?`${num(others)} of the ${num(no)} other sizes profit did`:`none of the ${num(no)} other sizes did profit do`} better than the price.`);
    const out=known.filter(r=>r[1]>r[2]).map(r=>r[0]);put('size1Head',!out.length?'In no size did price outrun profit.':out.length===1&&out[0]==='Nifty 50'?'Only among the largest did price outrun profit.':`Price outran profit in ${and(out.map(o=>SIZEN[o]))}.`)}
  else{put('largeAsk','Did the large companies earn their rise?');put('largeHead',fr?gone('index’s close',D.to.market):LATER+'the results of the quarter.');put('size1Head','Price and profit')}
  put('size1From',fr?`Since ${fr}`:'');put('size1Sure',fr?`${Z.days} trading days and one season of results.`:'Not here yet.');
  put('tenSay2',Z.ten==null?'':`Since the end of ${mName(Z.from)} ten companies made ${Z.ten>=100?'more than all':Z.ten>=52?'more than half':`${Z.ten} of 100 rupees`} of the 750’s net gain in value.`);
  const A=Z.against,best=j=>{const q=A.filter(r=>r[j]!=null);return q.length?q.reduce((a,b)=>b[j]>a[j]?b:a)[0]:null},b3=best(2),b12=best(4),nn=o=>o==='Nifty 50'?'the largest':SIZEN[o];put('size2Head',!b3?'How each size did against the 750':b3===b12?`Over three months and over twelve ${nn(b3)} led.`:`Over three months ${nn(b3)} led, over twelve ${nn(b12)}.`);put('threeFrom',longDay(W[3]?.since||back(3)));
  put('sizes3',`Of 100 companies, now and on ${longDay(Z.month_ago)}`);
  const y=Z.year.at(-1),o12=A.filter(r=>r[4]!=null).sort((a,b)=>b[4]-a[4]),bs=s0.filter(r=>r[1]!=null).sort((a,b)=>b[1]-a[1])[0],sm=D.small;
  if(o12.length){const a=o12[0],z=o12.at(-1);const same=fr&&bs&&bs[0]===a[0];put('ledAnswer',`Over 12 months${same?`, and since ${fr} too,`:''} ${SIZEN[a[0]]} led${fr&&!same?`; since ${fr} ${bs?SIZEN[bs[0]]:NA}`:''}.`);put('ledYear',`Over the last 12 months ${SIZEN[a[0]]} did best against the 750, ${Math.abs(a[4]).toFixed(1)} points ${a[4]<0?'behind':'ahead'}; ${SIZEN[z[0]]} worst, ${Math.abs(z[4]).toFixed(1)} ${z[4]<0?'behind':'ahead'}.`)}else put('ledAnswer',gone('index’s close',D.to.market));
  const gs=D.changed.small.now;put('ledSmall',sm.index==null?'':`The index of the 250 small companies ${went(sm.index)}${gs==null?'':`: ${Math.abs(gs).toFixed(1)} points ${gs<0?'worse':'better'} than the Nifty 100`}.${sm.middle==null?'':` Its middle share ${went(sm.middle,0)}${Z.ten_small>=95&&sm.index>0?': ten companies made all of the gain':''}.`}`);
  put('smallFell',sm.fell==null?'':`Over the last 12 months ${sm.fell} of 100 small companies fell${sm.index==null?'':`, ${sm.index>0?'though':'and'} their index ${went(sm.index)}`}.`);
  const t=Z.turns;put('ledTurns',t?`The lead changes hands: 100 small companies beat the Nifty 100 in ${t.small} of ${t.years} years since ${t.from}; neither led more than ${num(t.longest)} years running.`:'');
  /* sectors */
  const X=D.leads,I=D.sectors.rows,up=I.filter(r=>r[1]>0),fresh=Object.entries(D.sectors.fresh),big=fresh.filter(([,v])=>v[0]>=20),net=([,v])=>(v[1]-v[2])/v[0],h=[...big].sort((a,b)=>net(b)-net(a))[0],l=[...big].sort((a,b)=>net(a)-net(b))[0],low=s=>s.toLowerCase();
  put('sectorAnswer',X?`${cap(X.word==='medicine'?'medicines':low(X.name))}, ${X.price<=0?'by falling least':`by ${X.profit<X.price/2?'price':'profit and price'}`}.${X.profit<0&&X.middle>0?` <span class="wide">The profit behind their index fell; the middle company earned more.</span>`:''}`:I.length?`${I[0][0]}, by the middle share.`:LATER+'the sectors.');
  put('sectorIndex',X?`The ${X.word} index ${X.price<0?'is down':'is up'} ${un(X.price,0)} over the last 12 months. The profit behind it ${went(X.profit,0)}${X.middle==null?'':`; the middle ${X.word} company earned ${un(X.middle,0)} ${X.middle<0?'less':'more'}`}.`:'');
  put('sectorMiddle',I.length?`The middle share rose in ${up.length||'none'} of the ${I.length} sectors with ten companies or more${up.length?': '+and(up.slice(0,4).map((r,i)=>`${low(r[0])} ${un(r[1],0)}${i?'':` (${r[2]} companies a year ago)`}`)):''}.`:'');
  const kind=s=>low(s).replace(/^(automobile|textile|chemical)s$/,'$1');/* "48 automobile companies", as on Sectors */
  put('sectorNew',h&&l?`In the last 20 trading days ${h[1][1]||'none'} of ${h[1][0]} ${kind(h[0])} companies of the 750 made a one-year high and ${h[1][2]||'none'} a low; of ${l[1][0]} ${kind(l[0])} companies ${l[1][1]||'none'} made a high and ${l[1][2]||'none'} a low.`:'');
  /* the strongest fifth of the 750, month by month */
  const F5=D.fifth,by=(v,p)=>Math.abs(v)<.05?'no better or worse':`${Math.abs(v).toFixed(1)}${p?' points':''} ${v<0?'worse':'better'}`,bw=v=>Math.abs(v)<.05?'as well as':by(v,1)+' than';if(!F5){put('fifthAnswer',LATER+'the monthly file of the strongest fifth.');put('fifthSure','')}else{
    const z=F5.rows.at(-1),zm=MON[+z[0].slice(5)-1],W=F5.windows,mm=MON[+F5.month.slice(5)-1];
    put('fifthAnswer',`In ${zm}${F5.part?', to the '+ord(dt(END).getUTCDate())+',':''} it did ${bw(z[1])} the average share. Eight months in ten: ${lead(F5.lo)}\u00a0to\u00a0${lead(F5.hi)}.`);
    put('fifthHow',`At each month end the 750 are ranked by how strongly and steadily they rose. The strongest fifth is held to the next month end, beside the average of all 750. Since ${myr(F5.rows[0][0]+'-01')} it did better in ${F5.led} of ${F5.of} months; the middle month gave ${lead(F5.usual)} points.`);
    put('fifthLately',`Over the 12 months to ${mm} it did ${by(W[12],1)}, over the last three of them ${by(W[3])}, in ${mm} alone ${by(W[1])}.`);
    put('fifthSure',`<b>How sure?</b> Only ${num(Math.floor(F5.of/12))} years, before costs. One month in five lies outside the grey, so one month says little.${F5.late?` ${LATER}${zm===mm?'the month after '+mm:''}.`:''}`)}
  const Q=D.deep,s=Q.find(r=>r[0]==='250 small'),L=Q.find(r=>r[0]==='Nifty 100'),on=D.deep_on['250 small'];
  if(!s||!L)put('smallHead',LATER+'the falls of each size.');else{const wd=D.stuck?.worst_day,ns=wd?.of_100?.[s[0]],nl=wd?.of_100?.[L[0]],hard=ns!=null&&nl!=null&&wd.on.slice(0,7)===on.slice(0,7);put('smallHead',`In the fall of ${on.slice(0,4)} smaller companies fell deeper${hard&&ns>nl?', and were harder to sell':''}.`);put('smallDeep',`Small companies fell ${un(s[1],0)} to ${myr(on)}, the Nifty 100 ${un(L[1],0)}. ${ns!=null?`On ${longDay(wd.on)} ${wd.on.slice(0,4)}, ${ns} of 100 small companies closed at their lowest allowed price.`:LATER+'how many could not be sold on the worst day.'}`)}
  /* the 100 strongest */
  const G=D.strong;if(!G){put('strongAnswer',LATER+'the monthly file of the strongest shares.');return}
  const back0=G.part?', and it is not back yet':`, and at the end of ${MON[+G.month.slice(5)-1]} it was not back`,z=G.rows.at(-1),at=v=>v>-.05?G.part?'at its best now':'at its best':`${un(v)} below its best`,wa=G.worst_average,wi=G.worst_index,m1=m=>MON[+m.slice(5)-1]+' '+m.slice(0,4),lm=MON[+G.month.slice(5)-1];
  put('strongAnswer',G.part?`Worked out, before costs: ${at(z[1])===at(z[2])?`their lead is ${at(z[1])}, against the average share and against the Nifty 500`:`against the average share their lead is ${at(z[1])}, against the Nifty 500 ${at(z[2])}`}.`:`Worked out, before costs: at the end of ${lm} their lead was ${at(z[1])} against the average share, ${at(z[2])} against the Nifty 500.`);
  put('strongHow',`The 100 strongest: at each month end the 500 are ranked by how strongly and steadily they rose; the first 100 are held to the next month end. In ${G.beat_average} of 100 months since ${G.since} they beat the average share; in the middle month the difference was ${lead(G.middle_month)} points. They beat the Nifty 500 in ${G.beat_index} of 100.`);
  put('strongWorst',`Against the average share the deepest fall of their lead was ${un(wa.pct)}${wa.months?`, and it took ${wa.months} months to come back`:back0}. Against the Nifty 500 the lead was ${un(wi.pct)} below its best in ${m1(wi.on)}${wi.months?`, and back after ${wi.months} months`:back0}.`);
  const IN=G.inside;put('strongInside',!IN?LATER+'whether the strongest shares inside each size led too.':(()=>{const[a,...o]=IN.rows,v=o.map(r=>Math.round(r[1])),lo=Math.min(...v),hi=Math.max(...v),late=IN.rows.filter(r=>r[3]!==a[3]);
    return`Within the Nifty 50 the ten strongest beat the average of the 50 in ${a[1]<55?'only ':''}${Math.round(a[1])} of 100 months since ${a[3]}. Within the other sizes the strongest fifth did in ${lo===hi?lo:`${lo} to ${hi}`}${late.length?` (${late.map(r=>`${SIZEN[r[0]].replace(/^the \d+ /,'')} since ${r[3]}`).join(', ')})`:''}.`})());
  put('strongSure',`${G.part?`The last point rests on part of a month; at the end of ${lm} it was ${G.before.average>-.05?'at its best too':un(G.before.average)+' short of its best'}. `:''}Before costs: ${IN&&IN.new!=null?`about ${IN.new} of 100 names`:'many names'} change each month.`);
  put('strongFifty',G.fifty?`The Dashboard’s line follows the 50 strongest against the Nifty 500 and ends in ${myr(G.fifty.to+'-01')}, ${G.fifty.now_pct===0?'at their best lead':`${un(G.fifty.now_pct,0)} below their best lead`}.`:'');
  const c=(n,q)=>row(n,sg(q.top),sg(q.ew),sg(q.index)),pr=(n,q)=>row(n,lead(q.now),lead(q.usual),`${lead(q.lo)} to ${lead(q.hi)}`);
  put('strongTables',tbl('',['<span class="vh">Over</span>','100 strongest','Average share','Nifty 500'],[c(`12 months to ${lm}`,G.table[12]),c(`3 months to ${lm}`,G.table[3]),c(lm,G.table[1]),...(G.part?[c(`${MON[+END.slice(5,7)-1]} to the ${ord(dt(END).getUTCDate())}`,G.part)]:[])])+tbl('',[`12 months to ${lm}, points`,'Now','Usual','8 in 10'],[pr('50 strongest minus places 51 to 100',G.pairs.next),pr('50 strongest minus the 100 strongest',G.pairs.hundred),pr('100 strongest minus 100 weakest',G.pairs.weakest)]));
}
/* ================= the reader's choices: nothing under a finger moves ================= */
const tell=t=>{$('#say').textContent=t};
$$('input[name=avg]').forEach(i=>i.addEventListener('change',()=>{avg=i.value;$$('[data-avg]').forEach(e=>{const on=e.dataset.avg===avg;e.classList.toggle('off',!on);if(on)e.removeAttribute('aria-hidden');else e.setAttribute('aria-hidden','true')});breadth();tell(`Now showing the ${avg}-day average`)}));
$$('input[name=per]').forEach(i=>i.addEventListener('change',()=>{per=i.value;breadth();tell('Now showing '+i.parentNode.textContent.trim())}));
/* a link to a folded answer opens it */
const openIt=()=>{const e=location.hash.length>1&&document.getElementById(hashId()),d=e&&e.closest('details.ask,details.look');if(d)d.open=true};
addEventListener('hashchange',openIt);
/* the date at the top leads to the fold with the age of each figure; pressed again, with the address unchanged, it opens it too */
$('#asof').addEventListener('click',()=>{$('#ages').open=true});
/* the bar, the tabs and the pictures stand even if a sentence of the day fails */
try{words()}catch(e){console.error('the words of the day',e)}
unsaid();sureless();
const fold=folds();fold();render();header();
phone.addEventListener('change',()=>{fold();render()});slimBar();tabs();
/* the dark scene lies inside the light first part: the tabs and the slim bar take its colour while they lie on it, as theme.js does for whole parts */
[[$('.stops'),'-96% 0px -3% 0px',.97],[$('#bar'),'-3% 0px -96% 0px',.03]].forEach(([bar,m,k])=>{const o=new IntersectionObserver(es=>{const z=$('#today').getBoundingClientRect(),y=innerHeight*k;if(es.at(-1).isIntersecting)bar.dataset.on='deep';else if(bar.dataset.on==='deep'&&z.top<=y&&z.bottom>=y)bar.dataset.on='z1'},{rootMargin:m});SEEN.push(o);const sea=$('#c-wait .sea');if(sea)o.observe(sea)});
openIt();
