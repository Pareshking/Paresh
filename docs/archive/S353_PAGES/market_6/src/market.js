/* ================= market.js: the Market page's own script. Figures: data.js (from facts_market.json, unchanged). frame, trace, bar, T, H, VL, tip: theme.js ================= */
const S=(k,n)=>FACTS[k][n],S0=(k,n)=>FACTS[k]?.[n]||[];
/* ================= THE DAY: by address, for looking at days that are not today. The page's data is changed before anything is drawn, so an example goes the same way as a real day =================
   late: the closes are a day late. missing: the readings of the last day have not arrived (all of them, or one: ?day=missing&only=index, count, highs, profit, dear, flow, gap).
   record: the last close is a record. badweek: a quick fall */
const Q0=new URLSearchParams(location.search),DAY=Q0.get('day')||'today',PREV=FACTS.N?.prev||{},IXR=S0('R1','nifty_500_and_fall_from_record'),WAITS=S0('R1','waits_of_a_year_or_more'),OPEN='still waiting',END=IXR.at(-1)?.[0]||FACTS.N?.size_days?.[0];
if(DAY==='record'){const top=Math.max(...IXR.map(r=>r[1])),w=WAITS.find(r=>r[1]===OPEN);IXR[IXR.length-1]=[END,Math.round(top*1.002),0];if(w)w[1]=END}
if(DAY==='missing'){const only=Q0.get('only')?.split(','),z=(k,r,...c)=>{if(r&&(!only||only.includes(k)))c.forEach(i=>r[i]=null)},l=(k,n)=>S0(k,n).at(-1);
  z('index',l('R1','nifty_500_and_fall_from_record'),1,2);z('index',l('M18','since_2009'),1);z('index',l('N','by_day'),1);z('index',l('N','price_profit'),1);
  z('count',l('N','by_day'),2,3);z('count',l('M18','since_2009'),2);z('count',l('M33','nifty_500_above_50_day'),1);S0('N','by_size').forEach(r=>z('count',r,1));
  z('highs',l('M20','by_day'),1,2);z('highs',l('M19','by_week_the_750'),1);z('profit',l('N','price_profit'),2,3);S0('R2c','today_on_its_own_range').forEach(r=>z('dear',r,1));z('flow',l('P26','last_12_months_and_december'),1,2,3);z('gap',l('R5','gap_by_day'),1,2,3)}
/* what has not arrived is read from the data, never from the address */
const nil=(r,...c)=>!r||c.some(i=>r[i]==null),MISS={index:nil(IXR.at(-1),1,2),count:nil(S0('N','by_day').at(-1),2,3),sizes:S0('N','by_size').some(r=>nil(r,1)),highs:nil(S0('M20','by_day').at(-1),1,2),week:nil(S0('M19','by_week_the_750').at(-1),1),profit:nil(S0('N','price_profit').at(-1),2,3),dear:S0('R2c','today_on_its_own_range').some(r=>nil(r,1)),flow:nil(S0('P26','last_12_months_and_december').at(-1),1,2,3),gap:nil(S0('R5','gap_by_day').at(-1),1,2,3)};
const gone=(what,is)=>`The ${what} of ${longDay(END)} has not arrived; the last one is of ${longDay(is)}.`,many=(what,is)=>`The ${what} of ${longDay(END)} have not arrived; the last ones are of ${longDay(is)}.`;
/* the rows up to the last one that holds its figures; late: what the page says about the rest */
const held=(k,n,c,what='figure')=>{const a=S(k,n);let m=a.length;while(m&&c.some(i=>a[m-1][i]==null))m--;if(!m)throw Error('no figures: '+k+' '+n);const R=m<a.length?a.slice(0,m):a;R.late=m<a.length?gone(what,R.at(-1)[0]):'';return R};
/* one line under a picture, before how to read it */
const note=(id,t)=>{if(!t)return;const h=$('#'+id);let u=$('.under',h);if(!u){u=el('div','under');h.append(u)}u.prepend(el('p','read miss',t))};
/* every picture is drawn on its own: when one cannot be drawn the others stand, and its place says why */
const safe=(id,f)=>{try{f()}catch(e){const h=$('#'+id);console.warn(id,e.message);if(h)h.replaceChildren(el('p','read miss','This picture is not drawn: its figures have not arrived.'))}};
/* a year is over when no weekday is left in it */
const yearOf=s=>+s.slice(0,4),OPENYEAR=(()=>{const d=dt(END);do d.setUTCDate(d.getUTCDate()+1);while(d.getUTCDay()%6===0);return d.getUTCFullYear()===yearOf(END)?yearOf(END):0})();
/* the same day some months before */
const back=m=>{const d=dt(END),n=d.getUTCDate();d.setUTCDate(1);d.setUTCMonth(d.getUTCMonth()-m);d.setUTCDate(Math.min(n,new Date(Date.UTC(d.getUTCFullYear(),d.getUTCMonth()+1,0)).getUTCDate()));return iso(d)};
/* a frame made for today's figures grows when others need more room */
const wide=([lo,hi],V)=>{V=V.filter(v=>v!=null&&isFinite(v));return[Math.min(lo,...V),Math.max(hi,...V)]};
/* m the market; p a part of it, or its second figure, beside it; i read beside it; a a usual figure */
const C={m:'var(--mkt)',p:'var(--mktp)',i:'var(--ink)',a:'var(--ink2)'},TC={m:'var(--mkt-t)',p:'var(--mkt-t)',i:'var(--ink)',a:'var(--ink2)'};
const tm=s=>+dt(s.length===7?s+'-28':s),mon=s=>MON[+s.slice(5,7)-1].slice(0,3)+' '+s.slice(0,4);
const mi=v=>v<0?'\u2212':'',nf=(v,p=0)=>v==null?NA:mi(v)+Math.abs(v).toLocaleString('en-IN',{minimumFractionDigits:p,maximumFractionDigits:p});
const sn=(v,p=1)=>v==null?NA:(v>0?'+':'')+nf(v,p);
/* rupees: lakh crore from one lakh crore up */
const rs=v=>v==null?'not out':(v>0?'+':mi(v))+'\u20B9'+(Math.abs(v)>=99999?(Math.abs(v)/1e5).toFixed(2)+'\u00a0lakh\u00a0Cr':Math.round(Math.abs(v)).toLocaleString('en-IN')+'\u00a0Cr');
const lk=v=>v==null?'not out':(v>0?'+':mi(v))+'\u20B9'+(Math.abs(v)/1e5).toFixed(2)+'\u00a0lakh\u00a0Cr';
const nm='style="font-size:15px;font-weight:600;fill:var(--ink)"',col=c=>`style="font-size:15px;font-weight:600;fill:${TC[c]}"`,big=c=>`style="fill:${TC[c]}"`;
const apart=(a,d)=>{a.sort((p,q)=>p.y-q.y);for(let k=0;k<40;k++)for(let i=1;i<a.length;i++){const o=d-(a[i].y-a[i-1].y);if(o>0){a[i-1].y-=o/2;a[i].y+=o/2}}return a};
/* the pieces of a dated line, broken where there is no figure */
const pieces=(R,k,x,y)=>{const out=[];let c=[];R.forEach((r,i)=>{if(r[k]==null){if(c.length>1)out.push(c);c=[]}else c.push([x(i),y(r[k])])});if(c.length>1)out.push(c);return out};
const draw=(pts,c,w=2.25)=>`<path class="line" d="${pathOf(pts)}" style="stroke:${C[c]};stroke-width:${w}"/>`;
const area=(pts,y0,c,p)=>`<path d="${pathOf([[pts[0][0],y0],...pts,[pts.at(-1)[0],y0]])}Z" style="fill:color-mix(in srgb,${C[c]} ${p}%,transparent)"/>`;
/* the years under a dated line */
const years=(t0,t1,x,h,w)=>{let s='';const a=new Date(t0).getUTCFullYear(),b=new Date(t1).getUTCFullYear(),px=(x(t1)-x(t0))/(b-a||1),st=[1,2,3,5,10].find(k=>k*px>=46)||10;
  for(let q=a+1;q<=b;q++)if((b-q)%st===0){const X=x(Date.UTC(q,0,1));if(X>w-20)continue;s+=VL(X,h-24,h-19,'stroke:var(--ink2);stroke-width:1')+T(X,h-6,q,'ax num','middle')}return s};
/* ---------- a chart with dates along x. s: [{k column, n name, c colour, w width, f format, e end label}] ---------- */
function lines(id,o){
  const R=o.rows,n=R.length,X=R.map(r=>tm(r[0])),t0=X[0],t1=X[n-1];
  const read=i=>({h:o.mon?mon(R[i][0]):day(R[i][0],{y:1}),r:[...o.s.map(s=>[C[s.c],(s.f||sg)(s.v?s.v(R[i][s.k]):R[i][s.k]),s.rn||s.n,(s.w||2.25)<3?'thin':'']),...(o.more?o.more(R[i]):[])]});
  frame($('#'+id),{n,near:true,read:'Read the chart by date',label:o.label,tip:read,how:o.how,cap:o.cap,table:o.table,
    draw(w,g){const sm=w<560,h=sm?(o.hs||240):(o.h||330),l=sm?g+(o.ls||42):(o.l||46),r=sm?g+(o.rs??70):(o.r??112),t=o.t||14,b=28,[lo,hi]=wide(o.dom,R.flatMap(q=>o.s.map(z=>q[z.k]))),x=q=>l+(w-l-r)*(q-t0)/(t1-t0),xi=i=>x(X[i]),y=q=>t+(h-t-b)*(hi-q)/(hi-lo);let s=o.behind?o.behind(x,y,{w,h,t,b,l,r,sm,g}):'';
      o.ticks.forEach(q=>{const c=q===(o.zero??0)?'base':'grid';s+=sm?H(0,w,y(q),c)+T(g,y(q)-4,o.tf(q),'ax num'):H(l,w-r,y(q),c)+T(l-8,y(q)+5,o.tf(q),'ax num','end')});
      s+=dates(t0,t1,x,h,w);if(o.fill)pieces(R,o.fill.k,xi,y).forEach(p=>s+=area(p,y(o.fill.to),o.fill.c,o.fill.p));
      o.s.forEach(q=>{const p=pieces(R,q.k,xi,y);p.forEach(a=>s+=draw(a,q.c,q.w));if(p.length)s+=tip(...p.at(-1).at(-1),C[q.c])});
      if(r>30){const two=o.s.some(q=>q.e),E=apart(o.s.filter(q=>q.n).map(q=>({q,y:pieces(R,q.k,xi,y).at(-1).at(-1)[1]})),two?38:19);
        const top=Math.min(...E.map(e=>e.y-(two?10:0))),low=Math.max(...E.map(e=>e.y+(two?18:4)));const mv=top<10?10-top:low>h-30?h-30-low:0,on=z=>sm?z.replace('style="',`style="${HL};`):z;
        E.forEach(({q,y:Y})=>{Y+=mv;s+=q.e?T(w-r+9,Y-2,q.e,'v num','start',on(big(q.c)))+T(w-r+9,Y+15,sm?(q.ns||q.n):q.n,'n','start',on(col(q.c))):T(w-r+9,Y+5,sm?(q.ns||q.n):q.n,'n','start',on(col(q.c)))})}
      s+=o.front?o.front(x,y,{w,h,t,b,l,r,sm,g}):'';
      return{h,svg:s+'<g class="cur"></g>',top:0,bot:h,pts:R.map((q,i)=>[xi(i),h/2]),cur:i=>VL(xi(i),t,h-b)+o.s.map(q=>R[i][q.k]==null?'':tip(xi(i),y(R[i][q.k]),C[q.c])).join('')}}});
  note(id,R.late);
}
/* ---------- upright bars, one or two for each place on x ---------- */
function cols(id,o){
  const R=o.rows,n=R.length,K=o.lap?1:o.s.length,read=o.tip||(i=>({h:o.h1?o.h1(R[i],i):String([].concat(o.x(R[i],i,0)).join(' ')),r:o.s.map(z=>[C[z.of?z.of(R[i],i):z.c],z.f?z.f(R[i][z.k]):(z.lab||of)(R[i][z.k]),z.n||'','sq'])}));
  frame($('#'+id),{...(read?{n,near:true,...(o.home==null?{}:{rest:read(o.home)}),tip:read,read:'Read the bars one by one'}:{}),label:o.label,how:o.how,cap:o.cap,table:o.table,
    draw(w,g){const sm=w<560,h=sm?(o.hs||230):(o.h||290),ax=o.ticks.length>1,l=sm?g+(ax?(o.ls||34):0):(ax?(o.l||46):0),r=sm?g:4,t=sm?Math.max(18,o.t||22):o.t||22,b=o.b||26,cw=(w-l-r)/n,bw=Math.min(o.bw||26,cw<8?cw*(n>120?.9:.7)/K:(cw-(sm?3:8))/K-(K>1?1:0)),[lo,hi]=wide(o.dom,R.flatMap(q=>o.s.map(z=>q[z.k]))),y=q=>t+(h-t-b)*(hi-q)/(hi-lo),x=i=>l+cw*(i+.5);let s='';
      o.ticks.forEach(q=>{const c=q===0?'base':'grid';s+=sm?H(0,w,y(q),c)+(ax?T(g,y(q)-4,o.tf(q),'ax num'):''):H(l,w-r,y(q),c)+(ax?T(l-8,y(q)+5,o.tf(q),'ax num','end'):'')});
      R.forEach((q,i)=>{o.s.forEach((z,k)=>{const v=q[z.k];if(v==null)return;const X=o.lap?x(i)-bw/2:x(i)-(bw*K+(K-1)*2)/2+k*(bw+2),Y=Math.min(y(0),y(v)),hh=Math.max(1.5,Math.abs(y(v)-y(0))),cl=z.of?z.of(q,i):z.c;
          s+=`<rect class="mark" x="${X.toFixed(1)}" y="${Y.toFixed(1)}" width="${Math.max(.8,bw).toFixed(1)}" height="${hh.toFixed(1)}" rx="${bw>6?2:0}" style="fill:${C[cl]}"/>`;
          if(z.lab&&(!z.only||z.only(q,i,sm)))s+=T(X+bw/2,v<0||o.down?Y+hh+16:Y-6,z.lab(v),'v num','middle',`style="font-size:15px;fill:${TC[cl]}"`)});
        const L=o.x(q,i,sm);if(L)s+=(Array.isArray(L)?L:[L]).map((e,j)=>T(x(i),h-b+20+j*17,e,'ax n num','middle')).join('')});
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
function hang(id,o){
  const R=o.rows,n=R.length,X=R.map(r=>tm(r[0])),t0=X[0],t1=X[n-1],P=o.p,read=i=>({h:o.mon?mon(R[i][0]):day(R[i][0],{y:1}),r:P.map(p=>[C[p.c],R[i][p.k]===0?'0%':sg(R[i][p.k]),p.rn,'thin'])});
  frame($('#'+id),{n,near:true,tip:read,read:'Read both pictures by date',label:o.label,how:o.how,cap:o.cap,table:o.table,
    draw(w,g){const sm=w<560,ph=sm?(o.hs||118):(o.hp||140),hd=sm?44:30,l=sm?g+38:46,r=sm?g+4:8,b=26,x=q=>l+(w-l-r)*(q-t0)/(t1-t0),[lo,hi]=wide([o.lo,o.hi||0],R.flatMap(q=>P.map(p=>q[p.k]))),y=(j,v)=>j*(ph+hd)+hd+ph*(hi-v)/(hi-lo);let s='';const h=P.length*(ph+hd)+b;
      const beside=o.beside&&P.every(p=>(p.t.length+p.now.length)*8+16<w-2*g);P.forEach((p,j)=>{const y0=j*(ph+hd);s+=T(g,y0+16,p.t,'n','start',nm)+(sm?T(beside?w-g:g,beside?y0+16:y0+34,p.now,'n',beside?'end':'start',col(p.c)):T(w-r,y0+16,p.now,'n','end',col(p.c)));
        o.ticks.forEach(q=>{s+=sm?H(0,w,y(j,q),q?'grid':'base')+(q||beside?T(g,y(j,q)-4,q?sg(q,0):'0%','ax num'):''):H(l,w-r,y(j,q),q?'grid':'base')+T(l-8,y(j,q)+5,q?sg(q,0):'0%','ax num','end')});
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
  safe('c-you1',()=>{const k=S('N','mine').worse;standing('c-you1',100,k,'worst share','best',`Of 100 shares ${k} did worse than a fall of 25% over the last 12 months.`)});
  safe('c-you2',()=>{const R=held('R9','three_years_ending',[1]),v=R.at(-1)[1],k=Math.round(R.filter(r=>r[1]<v).length/R.length*100);standing('c-you2',100,k,'worst three years','best',`Of 100 stretches of three years ${k} gave less than this one.`)});
  safe('c-you3',()=>{const Y=held('R8b','by_year',[1]),deep=Y.at(-1)[1],k=Y.filter(r=>r[1]<deep).length;standing('c-you3',Y.length,k,'deepest year','mildest',`The years since ${Y[0][0]} in the order of their deepest fall: ${k} of ${Y.length} fell deeper than ${Y.at(-1)[0]}.`)});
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
        if(long)up+=T(C0,Y-(sm?26:41),'from '+v[0].slice(0,4),'n','middle')+(sm?bold(C0,Y-9,m+' months','middle'):T(C0,Y-14,m+' months','num','middle',`style="font-size:24px;font-weight:600;fill:var(--ink)"`));
        else if(now)up+=sm?T(w-r,Y-28,m+(isOpen(v)?' so far':' months'),'num','end',`style="font-size:24px;font-weight:var(--w-big);fill:var(--mkt-t)"`):T(e+1,Y-(w<1200?38:14),m+' months'+(isOpen(v)?' so far':''),'num','end',`style="font-size:24px;font-weight:var(--w-big);fill:var(--mkt-t)"`);
        else up+=T(c,Y-(sm?9:14),m,'n num','middle',`style="font-size:${sm?15:16}px;font-weight:600"`)});
      return{h,svg:up+`<g class="night">${dn}${tip(...P.at(-1),'var(--ink)')}${CUR}${say}</g>`,top:0,bot:h,pts:P.map(p=>[p[0],h/2]),cur:i=>VL(P[i][0],y(0),h-b,'stroke:var(--ink);stroke-width:1.5')+tip(P[i][0],P[i][1],'var(--ink)')}}});
  note('c-wait',R.late);
  /* the dark ground: from the line down, under the picture, its line and its table, to both edges of the window */
  const sea=el('i','sea');host.prepend(sea);$('.under',host).classList.add('night','on-sea');SEEN.forEach(o=>{o.disconnect();o.observe(sea)});
}
function profits(){
  const less=v=>v==null?null:v-100,went=v=>Math.abs(v)<.05?'did not move':(v<0?'fell ':'rose ')+un(v);
  safe('c-profit',()=>{const R=held('N','price_profit',[1,2,3]),Z=R.at(-1);lines('c-profit',{rows:R,label:`From ${longDay(R[0][0])} ${R[0][0].slice(0,4)} to ${longDay(Z[0])} ${Z[0].slice(0,4)} the price of the Nifty Total Market ${went(less(Z[1]))}, the yearly profit behind it ${went(less(Z[2]))}.`,dom:[80,126],ticks:[80,90,100,110,120],zero:100,tf:q=>pc0(q-100),h:360,hs:260,
    s:[{k:1,n:'Price',c:'m',w:3,v:less,e:sg(less(Z[1]))},{k:2,n:'Profit',rn:'yearly profit',c:'i',w:1.5,v:less,e:sg(less(Z[2]))}],more:r=>[[null,nf(r[3],1),'times profit']],how:'both lines start at 0% on the record day. <span class="wide">Thick: the index. Thin: the yearly profit behind it, which moves when companies report.</span>',
    table:{head:['Close of','Price','Profit','Times profit'],rows:R.map(r=>[day(r[0],{y:1}),sg(r[1]-100),sg(r[2]-100),nf(r[3],1)]).reverse()}})});
  safe('c-earn',()=>cols('c-earn',{rows:S('N','by_quarter'),dom:[0,84],ticks:[0],s:[{k:1,c:'m',lab:v=>nf(v)}],x:(r,i,sm)=>sm?(i%2?'':mon(r[0]).replace(' 20',' ')):mon(r[0]).replace(' 20',' '),h:210,hs:180,bw:44,label:'Companies of the Nifty Total Market that earned more than a year before, of 100, by quarter',cap:'of 100 companies of the 750, how many earned more than in the same quarter a year before.',
    tip:i=>{const r=S('N','by_quarter')[i];return{h:'Quarter to '+mon(r[0]),r:[[MK,nf(r[1]),'of 100 earned more','sq'],[null,sg(r[2]),'profit of the middle company']]}}}));
  safe('c-fifths',()=>hbar('c-fifths',{rows:S('N','fifths'),name:r=>cap(r[0]),s:[{k:1,c:'m',n:'price of the middle one'}],label:'Price change since 26 September 2024 by growth of profit',cap:'the companies in five equal groups by growth of their profit; the bar is the middle price change since 26 September 2024.'}));
  safe('c-dear',()=>{const R=S('R2c','today_on_its_own_range'),was=MISS.dear?new Map(PREV.times_profit):null;ranges('c-dear',{rows:R,nw:was?day(PREV.date):'now',dom:[14,44],name:r=>r[0],f:v=>nf(v,1),get:r=>({now:was?was.get(r[0]):r[1],usual:r[2],lo:r[3],hi:r[4]}),label:'Price for a rupee of yearly profit, '+(was?'on '+longDay(PREV.date):'today')+' and usual, by size',how:'in times of yearly profit. 8 days in 10 since April 2021 lie in the grey bar. Diamond: '+(was?day(PREV.date):'today')+'. Upright line: a usual day.'});if(was)note('c-dear',many('figures',PREV.date))});
}
const pc0=q=>q?sg(q,0):'0%',of=v=>nf(v);
/* ================= MONEY: two rows on one scale, both in ink, named at the row (sample 2) ================= */
function money(){
  const E=S('P26','last_12_months_and_december').at(-1).slice(0,5),upTo=MISS.flow?PREV.date:END,part=i=>i===n-1&&R[i][0]===END.slice(0,7)&&R[i][4]==null;if(MISS.flow)[E[1],E[2],E[3]]=[PREV.flow.exchange,PREV.flow.new,PREV.flow.foreign];
  const R=[...S('R3','oct_2024_to_nov_2026'),E],n=R.length,/* the last month both have */j=R.findLastIndex(r=>r[3]!=null&&r[4]!=null),name=i=>MON[+R[i][0].slice(5,7)-1]+' '+R[i][0].slice(0,4),sold=R.map((r,i)=>r[4]<0?i:-1).filter(i=>i>=0),read=i=>({h:mon(R[i][0])+(part(i)?', to the '+ord(dt(upTo).getUTCDate()):''),r:[[IN,lk(R[i][3]),'foreign','sq'],[IN,lk(R[i][4]),'Indian','sq'],[null,lk(R[i][1]),'foreign, on the exchange'],[null,lk(R[i][2]),'foreign, in new shares']]});
  frame($('#c-flow'),{n,near:true,read:'Read the two flows month by month',rest:read(n-2),tip:read,label:`Net buying by month since ${name(0)}. Foreign investors sold in ${R.filter(r=>r[3]<0).length} of the ${n} months and in ${name(j)} ${R[j][3]<0?'sold':'bought'} ${lk(Math.abs(R[j][3])).slice(1)}; Indian institutions bought in every month${sold.length?' but '+and(sold.map(name)):''}.`,
    how:'above a line: bought more than sold, in \u20B9 lakh Cr. Both rows on one scale. The Indian figure for December stands in the table.',
    table:{head:['Month','Foreign','on the exchange','in new shares','Indian'],rows:R.map(r=>[mon(r[0]),lk(r[3]),lk(r[1]),lk(r[2]),lk(r[4])]).reverse()},
    draw(w,g){const sm=w<560,k=sm?62:74,l=g+(sm?0:44),r=g+(sm?26:8),cw=(w-l-r)/n,bw=Math.min(20,cw*.7),x=i=>l+cw*(i+.5),F=R.map(q=>(q[3]||0)/1e5),I=R.map(q=>(q[4]||0)/1e5),/* room above and below each line: more when a month needs it */u1=Math.max(1.75,Math.max(...F)+.13),d1=Math.max(1.2,.08-Math.min(...F)),u2=Math.max(1.4,Math.max(...I)+.1),d2=Math.max(.65,.08-Math.min(...I)),y1=24+u1*k,y2=y1+d1*k+30+u2*k,h=y2+d2*k+26;let s='';
      [[y1,3,'Foreign investors',[1,-1]],[y2,4,'Indian institutions',[1]]].forEach(([y0,c,nmm,tk])=>{tk.forEach(v=>s+=H(sm?0:l,sm?w:w-r,y0-v*k)+(sm?ax(w-g,y0-v*k-4,(v>0?'+':'\u2212')+'1','end'):ax(l-8,y0-v*k+5,(v>0?'+':'\u2212')+'1','end')));s+=H(sm?0:l,sm?w:w-r,y0,'base');
        R.forEach((q,i)=>{if(q[c]==null)return;const v=q[c]/1e5;s+=`<rect class="mark" x="${(x(i)-bw/2).toFixed(1)}" y="${Math.min(y0,y0-v*k).toFixed(1)}" width="${bw.toFixed(1)}" height="${Math.max(1.5,Math.abs(v*k)).toFixed(1)}" rx="2" style="fill:var(--ink)"/>`});
        s+=T(l,y0-(c===3?u1:u2)*k+4,nmm,'v')});
      /* the last whole month carries its two figures, each at the end of its own bar */s+=T(x(j)-bw/2-6,y1-F[j]*k+(F[j]<0?4:14),sn(F[j],2)+' in '+MON[+R[j][0].slice(5,7)-1],'v num','end')+T(x(j)-bw/2-6,y2-I[j]*k+(I[j]<0?4:14),sn(I[j],2),'v num','end');
      R.forEach((q,i)=>{if(q[0].slice(5)==='01')s+=VL(x(i)-cw/2,y1-1.3*k,h-22,'stroke:var(--hair)')+ax(x(i)-cw/2+4,h-6,q[0].slice(0,4))});s+=ax(l,h-6,sm?mon(R[0][0]).slice(0,3):mon(R[0][0]))+ax(w-r+(sm?12:0),h-6,mon(R[n-1][0]).slice(0,3),'end');
      return{h,svg:s+CUR,pts:R.map((q,i)=>[x(i),h/2]),top:0,bot:h,cur:i=>rim(x(i)-cw/2,y1-(u1-.03)*k,cw,h-24-(y1-(u1-.03)*k))}}});
  if(MISS.flow)note('c-flow',gone('foreign figure',PREV.date));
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
    how:'both pictures share one time axis. Grey band: 8 days in 10 since '+(long?'the end of 2009':'October 2021')+'. The line in it: a usual day. The view since the end of 2009 shows the Nifty 500<span class="wide">: week ends, daily for the last 260 days</span>.',
    draw(w,g){const sm=w<560,h1=sm?112:150,h2=sm?140:180,hd=sm?40:26,l=sm?g+44:52,r=sm?g+46:64,y0=hd,y3=hd+h1+38,h=y3+h2+28,x=q=>l+(w-l-r)*(q-t0)/(t1-t0),ya=v=>y0+h1*(f(hi)-f(v))/(f(hi)-f(lo)),yb=v=>y3+h2*(100-v)/100;let s=bold(sm?g:l,15,IX)+bold(sm?g:l,y3-11,`Of 100 shares${long&&!sm?' of the Nifty 500':''}, above their ${avg}-day average`,'start',IN,HL);
      s+=box(sm?0:l,yb(A.hi),(sm?w:w-r)-(sm?0:l),yb(A.lo)-yb(A.hi),'fill:color-mix(in srgb,var(--ink2) 20%,transparent)');
      tk.forEach(v=>s+=sm?H(0,w,ya(v))+ax(g,ya(v)-4,nf(v)):H(l,w-r,ya(v))+ax(l-8,ya(v)+5,nf(v),'end'));[0,50,100].forEach(v=>s+=sm?H(0,w,yb(v),v?'grid':'base')+(v<100?ax(g,yb(v)-4,v):''):H(l,w-r,yb(v),v?'grid':'base')+ax(l-8,yb(v)+5,v,'end'));
      s+=H(l,w-r,yb(A.usual),'base')+dates(t0,t1,x,h,w);const d=tm('2024-09-26'),rec=R.find(q=>q[0]>='2024-09-26')||R.at(-1);
      if(d>t0){const p=x(d);s+=VL(p,y0-2,y3+h2,'stroke:var(--ink2);stroke-width:1;stroke-dasharray:2 3')+T(p+6,per==='all'?y3-7:yb(rec[2])-6,nf(rec[2]),'v num','start',`style="${HL}"`)+T(p+(long?-6:6),sm?31:13,'record day','n',per==='all'?'end':'start')}
      const P=R.map((q,i)=>[x(X[i]),ya(q[1])]),Q=R.map((q,i)=>[x(X[i]),yb(q[2])]),wd=n>600?1.5:2;s+=draw(P,'m',wd)+draw(Q,'m',wd)+tip(...P.at(-1),MK)+tip(...Q.at(-1),MK);
      const E=apart([{y:Q.at(-1)[1],a:nf(R[n-1][2]),b:late?day(R[n-1][0]):'now',c:'m'},{y:yb(A.usual),a:nf(A.usual),b:'usual',c:'a'}],36);E.forEach(e=>s+=T(w-r+9,e.y+1,e.a,'v num','start',big(e.c))+T(w-r+9,e.y+16,e.b,'n','start',col(e.c)));
      return{h,svg:s+CUR,top:0,bot:h,pts:P.map(p=>[p[0],h/2]),cur:i=>VL(P[i][0],y0,y3+h2)+tip(...P[i],MK)+tip(...Q[i],MK)}}});
  if(late)note('c-breadth',gone(MISS.count?'count':'close',R[n-1][0]));
}
function gaps(){
  safe('c-gap',()=>{const R=held('R5','gap_by_day',[1,2,3]),G=S('R5','five_gaps'),US=FACTS.U?.gap;lines('c-gap',{rows:R,label:'Gap between the Nifty 500 and its middle share, both measured from their one-year highs, since 2010',dom:[0,27],ticks:[0,10,20],tf:q=>String(q),h:300,hs:230,r:84,rs:58,t:26,
    behind:(x,y,z)=>G.map((q,i)=>{const a=x(tm(q[0])),e=x(q[1]==='open'?tm(R.at(-1)[0]):tm(q[1])),w=Math.max(4,e-a);return`<rect x="${a.toFixed(1)}" y="${z.t}" width="${w.toFixed(1)}" height="${z.h-z.b-z.t}" style="fill:var(--${q[5]==='caught up'?'mkt':'ink2'});opacity:.28"/>`+(q[1]!=='open'?T(a+w/2,z.t-7,i+1,'v num','middle'):'')}).join(''),
    s:[{k:3,n:'points',rn:'points apart',c:'i',w:2,f:v=>nf(v,1),e:nf(R.at(-1)[3],1)}],more:r=>[[null,sg(r[2]),'index below its one-year high'],[null,sg(r[1]),'middle share below its own']],front:(x,y,z)=>US==null?'':H(z.l,z.w-z.r,y(US),'base')+T(z.w-z.r+9,y(US)+1,nf(US,1),'n num','start',col('a'))+T(z.w-z.r+9,y(US)+17,'usual','n','start',col('a')),
    how:'the line is the gap in points. The numbered strips are the five gaps that closed; blue where the middle share caught up. <span class="wide">Week ends; daily for the last 260 days.</span>',table:{head:['Close of','Gap','Index','Middle share'],rows:R.map(r=>[day(r[0],{y:1}),nf(r[3],1),sg(r[2]),sg(r[1])]).reverse()}})});
  safe('c-net',()=>{const N=held('M19','by_week_the_750',[1],'count');cols('c-net',{rows:N,dom:[-36,52],ticks:[-25,0,25,50],tf:q=>q?sn(q,0):'0',h:230,hs:200,t:10,s:[{k:1,c:'m'}],x:(r,i)=>i&&r[0].slice(0,4)!==N[i-1][0].slice(0,4)?r[0].slice(0,4):'',tip:i=>({h:'Five trading days to '+day(N[i][0],{y:1}),r:[[MK,sn(N[i][1]),'of 100 shares, highs less lows','sq']]}),label:'New one-year highs less new one-year lows by week, of 100 shares of the 750, since October 2021',cap:'week by week, the five trading days to its last one, of the 750 shares of each date: new one-year highs less new lows, of 100. Above the line more made a high.'})});
  safe('c-hilo',()=>{const all=held('M20','by_day',[1,2],'count'),D=all.slice(-260),B=D.map(r=>[r[0],r[1],-r[2]]);B.late=all.late;cols('c-hilo',{rows:B,lap:1,dom:[-290,175],ticks:[-200,-100,0,100],tf:q=>nf(Math.abs(q)),h:250,hs:210,t:10,s:[{k:1,c:'m'},{k:2,c:'p'}],x:(r,i)=>i&&r[0].slice(5,7)!==D[i-1][0].slice(5,7)&&+r[0].slice(5,7)%3===1?(r[0].slice(5,7)==='01'?r[0].slice(0,4):MON[+r[0].slice(5,7)-1].slice(0,3)):'',tip:i=>({h:day(D[i][0],{y:1}),r:[[MK,nf(D[i][1]),'at a one-year high','sq'],[MP,nf(D[i][2]),'at a one-year low','sq']]}),label:'Shares of the 750 at a one-year high and at a one-year low, day by day, the last 260 days',cap:'the last 260 days. Strong blue, up: shares of the 750 that closed at a one-year high. Paler, down: at a one-year low.'})});
  safe('c-usual',()=>hbar('c-usual',{rows:S('R13','middle_case'),name:r=>'Held '+['','one year','','three years','','five years'][r[0]],s:[{k:2,c:'p',n:'middle share'},{k:3,c:'m',n:'index'}],label:'The middle company and the index after one, three and five years',cap:'paler blue: the middle share. Strong blue: Nifty 500. The middle case of the starting quarters since 2010.'}));
}
const SZ=['Nifty 50','Next 50','150 middle-sized','250 small','250 micro'];
/* three pictures on the same five rows (sample 2) */
function sizes(){
  const t=34,rh=52,PER=['1 month','3 months','6 months','12 months'];
  safe('c-size1',()=>hbar('c-size1',{rows:S('R4','five_sizes'),name:r=>r[0],side:124,nw:124,bh:14,pad:10.5,la:54,lb:58,s:[{k:1,c:'m',n:'price'},{k:2,c:'m',open:1,n:'yearly profit'}],top:34,label:'Price and yearly profit since 1 October by size',cap:'filled: price. Open: the yearly profit behind it.'}));
  safe('c-size2',()=>{const B=S('P33','sizes_and_their_fifth'),cell=(z,p)=>B.find(r=>r[0]===z&&r[1]===p),N=SZ.flatMap(z=>PER.map(p=>cell(z,p))),read=i=>({h:N[i][0]+', '+N[i][1],r:[[MK,p1(N[i][3])+' points','against the market','sq'],[null,sg(N[i][2]),'its index']]});
  frame($('#c-size2'),{n:20,near:true,read:'Read sizes and stretches of time one by one',rest:read(1),tip:read,label:'Each size against the whole market, in points: '+SZ.map(z=>z+' '+PER.map(p=>p1(cell(z,p)[3])).join(', ')).join('; ')+'.',cap:'points ahead of the Nifty Total Market (750 companies) or behind it, to 24 December. <span class="wide">3 months: from 24 September.</span>',
    draw(w,g){const L=g+124,cw=(w-g-L)/4,k=(cw/2-3)/12,h=t+rh*5+4;let s='';PER.forEach((p,j)=>s+=T(L+cw*(j+.5),20,p.replace(/ months?/,''),'ax n','middle')+VL(L+cw*(j+.5),t,h-4,'stroke:var(--ink2);stroke-width:1.25'));s+=T(g,20,'months back')+H(g,w-g,t);
      SZ.forEach((z,i)=>{const y=t+rh*i;s+=bold(g,y+rh/2+5,z,'start','var(--ink)','font-size:15px')+H(g,w-g,y+rh);PER.forEach((p,j)=>{const v=cell(z,p)[3],X0=L+cw*(j+.5);if(v==null){s+=T(X0,y+22,NA,'n num','middle');return}s+=box(Math.min(X0,X0+v*k),y+29,Math.max(1.5,Math.abs(v*k)),12,`fill:${MK}`)+T(X0,y+22,p1(v),'n num','middle',`style="font-size:15px;font-weight:600;${HALO(5)}"`)})});
      return{h,svg:s+CUR,pts:N.map((q,i)=>[L+cw*(i%4+.5),t+rh*(Math.floor(i/4)+.5)]),top:0,bot:h,cur:i=>rim(L+cw*(i%4)+1,t+rh*Math.floor(i/4)+2,cw-2,rh-4)}}})});
  safe('c-size3',()=>{const old=MISS.sizes?new Map(PREV.by_size):null,C3=S('N','by_size').map(r=>[r[0],old?old.get(r[0]):r[1],...r.slice(2)]),Dy=S('N','size_days'),nowIs=old?day(PREV.date):'now',onIs=old?'on '+longDay(PREV.date):'now',then=day(Dy[1]),then1=longDay(Dy[1]);
  const read3=i=>({h:C3[i][0],r:[[MK,C3[i][1]+' of 100',old?'on '+nowIs:nowIs,'dia'],[MK,String(C3[i][2]),'on '+then,'dia hol'],[null,String(C3[i][4]),'usual']]});
  frame($('#c-size3'),{n:5,near:true,read:'Read the five sizes one by one',rest:read3(0),tip:read3,label:'Of 100 companies, above their own 200-day average, '+onIs+' and on '+then1+': '+C3.map(r=>`${r[0]} ${r[1]}, was ${r[2]}`).join('; ')+'.',cap:'filled: '+(old?nowIs:'now')+'. Open: '+then1+'. Upright line: usual since 2010 (Nifty 50, Next 50), 2016 (middle-sized, small), 2021 (micro). Grey: 8 days in 10. <span class="wide">The micro list holds no deep fall.</span>',
    draw(w,g){const L=g+130,Rr=w-g-78,x=v=>L+v/100*(Rr-L),h=t+rh*5+4;let s=(old?T(w-g-48,20,nowIs,'n','end')+T(w-g,20,then,'','end'):T(w-g-44,20,'now','n','end')+T(w-g,20,'then','','end'))+ax(L,20,'0','middle')+(Rr-L>110?ax(x(50),20,'50','middle'):'')+(old?'':ax(Rr-(w<560?0:4),20,'100','end'))+H(g,w-g,t);
      C3.forEach((r,i)=>{const y=t+rh*(i+.5);s+=bold(g,y+5,r[0],'start','var(--ink)','font-size:15px')+H(g,w-g,y+rh/2)+H(L,Rr,y,'base')+`<rect x="${x(r[5]).toFixed(1)}" y="${y-7}" width="${Math.max(0,x(r[6])-x(r[5])).toFixed(1)}" height="14" rx="2" style="fill:color-mix(in srgb,var(--ink2) 34%,var(--bg))"/>`+VL(x(r[4]),y-10,y+10,'stroke:var(--ink);stroke-width:2.5')+dia(x(r[2]),y,6.5,1)+dia(x(r[1]),y)+T(w-g-44,y+5,r[1],'v num','end')+T(w-g,y+5,r[2],'n num','end')});
      return{h,svg:s+CUR,pts:C3.map((r,i)=>[w/2,t+rh*(i+.5)]),top:0,bot:h,cur:i=>rim(Math.max(1,g-6),t+rh*i+2,w-2*Math.max(1,g-6),rh-4)}}});if(old)note('c-size3',gone('count',PREV.date));sizeHead(C3)});
  safe('c-against',()=>{const A=held('M29','twelve_months',[1,2,3,4]),Y=A.map(r=>[r[0],...r.slice(1).map(v=>v==null?null:v-100)]);Y.late=A.late;hang('c-against',{beside:1,rows:Y,lo:-10,hi:26,hp:96,hs:84,ticks:[0,20],p:[1,2,3,4].map(k=>({k,c:'m',t:['','Nifty 50','150 middle-sized','250 small','250 micro'][k],rn:['','Nifty 50','150 middle-sized','250 small','250 micro'][k],now:sg(Y.at(-1)[k])+' now'})),label:'Four sizes against the whole market over 12 months',how:'0% is level with the Nifty Total Market on 24 December 2025. Above the line: ahead of it since.'})});
  safe('c-ind',()=>{const I=S('N','industries'),NAMES={'Automobile and Auto Components':'Automobiles','Oil, Gas & Consumable Fuels':'Oil and gas','Fast Moving Consumer Goods':'Everyday goods','Telecommunication':'Telecom','Metals & Mining':'Metals and mining','Information Technology':'Technology','Capital Goods':'Capital goods','Financial Services':'Finance','Consumer Durables':'Household goods','Consumer Services':'Consumer services','Construction Materials':'Building materials','Realty':'Property'},shortn=q=>NAMES[q]||q;
  hbar('c-ind',{rows:I,name:r=>shortn(r[0]),s:[{k:1,c:'m'}],side:158,nw:176,pad:4,bh:14,la:58,lb:60,label:`Middle company of ${I.length} industries over 12 months`,cap:'the middle share of each industry over 12 months; industries with 8 companies or more in the Nifty Total Market.',tip:i=>({h:shortn(I[i][0]),r:[[MK,sg(I[i][1]),'its middle share','sq'],[null,String(I[i][2]),'companies']]})})});
  safe('c-med',()=>{const M=held('R15','medicines_past_year',[1,2]),v=q=>q==null?null:q-100;lines('c-med',{rows:M,label:'The medicines index and the profit behind it over 12 months',dom:[85,142],ticks:[90,100,110,120,130,140],zero:100,tf:q=>pc0(q-100),h:260,hs:220,rs:80,s:[{k:1,n:'Price',c:'m',w:3,v,e:sg(v(M.at(-1)[1]))},{k:2,n:'Profit',rn:'profit behind the index',c:'i',w:1.5,v,e:sg(v(M.at(-1)[2]))}],how:'the medicines index since 24 December 2025. Thick: its price. Thin: the profit behind it.'})});
}
/* the heading over the third picture is held against the figures in it, on every day */
function sizeHead(C3){const k=C3.filter(r=>r[1]<r[2]).length,n=C3.length;put('sizesHead',(k===n?'In every size fewer':k?`In ${num(k)} of ${num(n)} sizes fewer`:'In no size fewer')+' are above their 200-day average than a month ago.')}
/* ================= THE MIDDLE SHARE BY SIZE AND BY YEAR ================= */
const BY=S0('Y','rows'),PAIR=S0('Y','pairs'),yname=y=>y+(y===OPENYEAR?' to '+day(END):'');let yr=PAIR.at(-1)?.[0],figsOpen=false;
/* six rows for every year, always in the same places; a size without a list in that year says so */
const six=y=>{const g=s=>BY.find(r=>r[0]===y&&r[1]===s),own=y>2016;return[['Nifty 50',g('Nifty 50')],['Next 50',g('Next 50')],own?['150 middle-sized',g('Midcap 150')]:['The other 400',g('Nifty 500 without the 100 largest'),0,'no index of their own'],own?['250 small',g('Smallcap 250')]:['Middle-sized, small',null,'no lists yet; first full year 2017','in the other 400'],y>2021?['250 micro',g('Microcap 250')]:['250 micro',null,'no list yet; first full year 2022','no list yet'],y>2021?['All 750',g('All five (750)')]:['All 500',g('Nifty 500')]]};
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
        s+=bold(g,ny,n,'start',IN,'font-size:15px;'+HL)+`<text x="${w-g}" y="${ny}" class="num n" text-anchor="end" ${hl}><tspan style="font-weight:600">${r[6]} of 100</tspan> rose</text>`;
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
  const o={n,near:true,rest:tip(ix()),tip,read:'Choose the year',label:'The middle share of the other 400 companies of the Nifty 500 less that of the Nifty 100, in points, by year: '+PAIR.map(p=>p[0]+' '+sn(p[3])).join(', ')+'.',how:'above the line the smaller shares did better, below it worse. '+(PAIR.some(p=>p[0]===OPENYEAR)?'Hatched: the year is not over.':''),
    draw(w,g){const sm=w<560,h=sm?164:176,t=8,b=34,L=sm?g+8:g+150,E=sm?w-g-8:w-8,cw=(E-L)/n,bw=Math.min(24,cw*.66),y=v=>t+(h-t-b)*(22-v)/45,x=i=>L+cw*(i+.5),on=ix(),full=cw*2>38;geo={L,cw};let s=`<defs><pattern id="hatY" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="2.6" height="6" style="fill:${MK}"/></pattern></defs>`;
      s+=`<rect x="${(x(on)-cw/2).toFixed(1)}" y="${t-6}" width="${cw.toFixed(1)}" height="${h-b-t+8}" rx="3" style="fill:color-mix(in srgb,var(--ink) 11%,transparent)"/>`+H(sm?0:L,sm?w:E,y(0),'base');
      s+=sm?ax(g,y(0)-9,'better')+ax(g,y(-14)+4,'worse'):T(g,y(0)-11,'smaller did better')+T(g,y(0)+21,'smaller did worse');
      PAIR.forEach((p,i)=>{const v=p[3],Y=Math.min(y(0),y(v)),hh=Math.max(2,Math.abs(y(v)-y(0))),X=x(i)-bw/2;s+=p[0]===OPENYEAR?`<rect x="${(X+.75).toFixed(1)}" y="${Y.toFixed(1)}" width="${(bw-1.5).toFixed(1)}" height="${hh.toFixed(1)}" rx="1.5" style="fill:url(#hatY);stroke:${MK};stroke-width:1.5"/>`:`<rect class="mark" x="${X.toFixed(1)}" y="${Y.toFixed(1)}" width="${bw.toFixed(1)}" height="${hh.toFixed(1)}" rx="2"/>`;
        if(i===on)s+=T(Math.max(L+12,Math.min(E-12,x(i))),v<0?Y+hh+17:Y-7,sn(v),'v num','middle',`style="font-size:15px;${HL}"`)});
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
      two=folded({head:['Year','Nifty 50','Next 50','150 middle-sized','250 small','250 micro','The other 400','All 500','All 750'],rows:PAIR.map(p=>[yname(p[0]),...['Nifty 50','Next 50','Midcap 150','Smallcap 250','Microcap 250'].map(k=>M(p[0],k)),sg(p[2]),M(p[0],'Nifty 500'),M(p[0],'All five (750)')]).reverse()},'the middle share of every year by size');
    one.fill();two.fill();all.replaceChildren(el('p','q',yname(yr)+', by size'),one,el('p','q','The middle share of every year, by size'),two,el('p','fine','A dash: no list, or no index held, for that year.'))};
  b.addEventListener('click',()=>{figsOpen=!figsOpen;all.hidden=!figsOpen;b.setAttribute('aria-expanded',figsOpen);if(figsOpen)fill()});if(figsOpen)fill();u.append(b,all);
}
/* one hundred shares over the last 12 months, lowest first; each bar stands for seven or eight of the 747 */
function mineFig(){
  const Q=S('N','hundred'),B=S('N','mine'),cut=Q.filter(q=>q[1]<-25).length,read=i=>({h:`Share ${i+1} of 100, lowest first`,r:[[Q[i][1]<-25?MK:ML,sg(Q[i][1]),'over the last 12 months','sq'],[null,i+' of 100','did worse']]});
  frame($('#c-mine'),{n:100,near:true,read:'Go along the hundred shares, lowest first',rest:{h:'A share down 25%',r:[[MK,B.worse+' of 100','fell further','sq'],[null,String(B.better),'did better']]},tip:read,label:'One hundred shares of the Nifty Total Market by their change over the last 12 months, lowest first. '+`${B.worse} fell by more than 25%, ${B.fell} fell, about ${B.gained} gained 20% or more.`,how:POINT.toLowerCase()+' the bars until your own figure stands above. One bar is one share in a hundred, lowest first<span class="wide">; it stands for seven or eight companies</span>. Every bar left of the line fell further than 25%. The best bars are cut off at the top.',
    draw(w,g){const sm=w<560,h=sm?270:340,l=sm?g+38:46,r=sm?g:4,t=14,b=26,hi=92,lo=-66,cw=(w-l-r)/100,x=i=>l+cw*i,y=v=>t+(h-t-b)*(hi-Math.min(hi,v))/(hi-lo);let s='';
      [-50,-25,0,50].forEach(v=>s+=sm?H(0,w,y(v),v?'grid':'base')+ax(g,y(v)-4,pc0(v)):H(l,w-r,y(v),v?'grid':'base')+ax(l-8,y(v)+5,pc0(v),'end'));
      Q.forEach((q,i)=>{const v=q[1];s+=box(x(i)+cw*.12,Math.min(y(0),y(v)),cw*.76,Math.max(1.5,Math.abs(y(v)-y(0))),`fill:${v<-25?MK:ML}`)});
      const X=x(cut),/* a narrow phone: three short lines, clear of the bars */tight=w<380,up=sm?15:24;s+=VL(X,y(0)-(tight?62:sm?46:58),y(-25)+4,'stroke:var(--ink);stroke-width:1.5')+T(X+7,y(0)-(tight?48:sm?32:42),B.worse+' of 100','v num')+(tight?T(X+7,y(0)-31,'fell further','n')+T(X+7,y(0)-15,'than 25%','n'):T(X+7,y(0)-up,'fell further than 25%','n'))+ax(sm?g:l,h-6,'lowest')+ax(w-r,h-6,'highest','end');
      const m=x(50.5);{const v=B.middle,dn=v<0;s+=VL(m,y(0),y(v)+(dn?22:-22),'stroke:var(--ink);stroke-width:1.5')+T(m,y(v)+(dn?38:-28),'middle share '+sg(v,0),'n num','middle',`style="${HL}"`)}
      return{h,svg:s+CUR,pts:Q.map((q,i)=>[x(i+.5),h/2]),top:0,bot:h,cur:i=>rim(x(i)-1,Math.min(y(0),y(Q[i][1]))-4,cw+2,Math.abs(y(Q[i][1])-y(0))+8)}}});
}
function mineFigs(){
  safe('c-mine',mineFig);
  safe('c-back',()=>cols('c-back',{home:1,rows:S('N','since_record'),dom:[0,190],ticks:[0],h:240,hs:210,b:44,bw:52,s:[{k:1,c:'m',of:(r,i)=>i>4?'m':'p',lab:v=>nf(v),n:'shares'}],h1:r=>r[0]+(/^[−+0]|to/.test(r[0])?'%':''),x:(r,i,sm)=>[['halved','or worse'],['\u221250','to \u221230'],['\u221230','to \u221220'],['\u221220','to \u221210'],['\u221210','to 0'],['0','to +10'],['+10','to +20'],['+20','to +50'],['+50','to +100'],['doubled','or better']][i].map(e=>sm?e.replace('halved','half').replace('or worse','lost').replace('doubled','2\u00d7').replace('or better','up').replace('to ',''):e),label:S('N','since_record').reduce((a,r)=>a+r[1],0)+' shares by their change since the record day',cap:'number of shares, of '+S('N','since_record').reduce((a,r)=>a+r[1],0)+' in the Nifty Total Market on 26 September 2024, by their change since in %. Strong blue: back at that day\u2019s price or above.'}));
  safe('c-come',()=>cols('c-come',{home:1,rows:S('R6b','back_at_the_old_high'),dom:[0,95],ticks:[0],h:230,hs:210,bw:46,b:44,s:[{k:1,c:'p',lab:v=>nf(v),n:'back within one year'},{k:2,c:'m',lab:v=>nf(v),n:'within three'}],h1:r=>r[0]+'% below',x:(r,i,sm)=>[r[0]+(sm?'':'%'),i?'':'below'],label:'Shares back at their old high within one and three years, of 100',cap:'of 100 shares of the Nifty 500, since 2010, by how far below their one-year high they were, in %. Paler blue: back within one year. Strong blue: within three.'}));
}
/* small companies: four facts for three sizes (sample 3) */
function small(){
  safe('c-small',()=>{const W=S('R12','fall_and_wait'),K=S('R11c','by_size'),D=S('R11d','usual_company_traded_a_day').at(-1),A=W.map((r,i)=>[r[0],r[1],r[2],r[3],K[i][2],D[i+1]]);
  rows('c-small',{rows:A,name:r=>r[0],nw:138,bh:22,gap:16,home:2,label:'Small companies fell furthest, waited longest and were hardest to sell.',tip:i=>({h:A[i][0],r:[[MK,sg(A[i][1],0),'deepest fall','sq'],[null,n0(A[i][2])+' months'+(A[i][3]?' so far':''),'longest wait since 2016'],[null,n0(A[i][4])+' of 100','at limit, 23 Mar 2020'],[null,'\u20B9'+n0(A[i][5])+' Cr','traded a day']]}),
    panels:[{head:'Deepest fall',lo:Math.min(-61,...A.map(r=>r[1])),hi:0,room:46,v:r=>[r[1],sg(r[1],0)]},{head:'Longest wait since 2016',short:'Wait since 2016',lo:0,hi:Math.max(40,...A.map(r=>r[2])),room:62,v:r=>[r[2],n0(r[2])+(r[3]?' so far':'')]},{head:'At its limit, of 100',short:'At limit, of 100',lo:0,hi:Math.max(24,...A.map(r=>r[4])),room:34,v:r=>[r[4],n0(r[4])]},{head:'Traded a day',lo:0,hi:Math.max(298,...A.map(r=>r[5])),room:64,v:r=>[r[5],'\u20B9'+n0(r[5])+' Cr']}],
    cap:'the deepest fall was in March 2020; the wait is for a new high, in months, counted since April 2016. <span class="wide">At its limit: closed at the lowest allowed price on 23 March 2020.</span> Traded a day: in the middle share of each size, on average over the last 21 trading days. <span class="wide">The Nifty 100 is the Nifty 50 and the next 50 together; the micro companies are left out, their list begins in 2021.</span>'})});
  safe('c-stuck',()=>{const U=S('R11','how_long_a_spell_lasts')[0],kinds=[[U[1],`fill:none;stroke:${MK};stroke-width:1.5`,'one day'],[U[2],`fill:${ML}`,'two days'],[U[3],`fill:${MK}`,'three or four'],[U[4],`fill:${IN}`,'five or more']],read=i=>({h:'At its limit for '+kinds[i][2]+(i>1?' days':''),r:[[i===3?IN:i===1?ML:MK,kinds[i][0]+' of 100','times','sq']]});
  frame($('#c-stuck'),{n:4,near:true,rest:read(0),tip:read,read:'Read the four kinds one by one',label:`Of 100 times a share closed at its limit, ${U[1]} lasted one day, ${U[2]} two, ${U[3]} three or four, ${U[4]} five days or more.`,cap:'one square is one of 100 times that a middle, small or micro share closed at its limit, since April 2016.',
    draw(w,g){const sm=w<560,nx=sm?20:25,p=Math.min(26,(w-2*g)/nx),q=p-3,H0=100/nx*p;let s='',i=0;const own=[];kinds.forEach((k,m)=>{own[m]=[];for(let j=0;j<k[0];j++,i++){const X=g+(i%nx)*p+1,Y=Math.floor(i/nx)*p+3;s+=box(X,Y,q-2,q-2,k[1]);own[m].push([X,Y])}});const y=H0+22,step=(w-2*g)/(sm?2:4);
      kinds.forEach((k,j)=>{const X=g+(sm?j%2:j)*step,Y=y+(sm&&j>1?22:0);s+=box(X+1,Y-11,11,11,k[1])+T(X+18,Y,k[0],'v num')+T(X+42,Y,k[2],'n')});
      return{h:y+(sm?30:8),svg:s+CUR,top:0,bot:y+(sm?30:8),/* the square under the finger answers, not the middle of its group */pts:Array.from({length:264},(_,z)=>{const o=own[z%4],[X,Y]=o[Math.min(o.length-1,z>>2)];return[X+q/2,Y+q/2]}),cur:i=>own[i].map(([X,Y])=>`<rect x="${(X-2).toFixed(1)}" y="${(Y-2).toFixed(1)}" width="${(q+2).toFixed(1)}" height="${(q+2).toFixed(1)}" style="fill:none;stroke:var(--ink);stroke-width:1.25"/>`).join('')}}})});
}
/* strong shares: one group, the 100 strongest of the Nifty 500, against two yardsticks */
function strong(){
  const A=held('P20b','lead_by_month_end',[2,4]),L=A.map(r=>[r[0],r[2],r[4]]),at=v=>v>-.05?'at its best now':un(v)+' below its best';L.late='';hang('c-strong',{rows:L,mon:1,lo:-18,ticks:[0,-5,-10,-15],hp:140,hs:112,p:[{k:1,c:'i',t:'Against the average share',rn:'against the average share',now:at(L.at(-1)[1])},{k:2,c:'i',t:'Against the Nifty 500',rn:'against the Nifty 500',now:at(L.at(-1)[2])}],label:'How far the lead of the 100 strongest shares of the Nifty 500 was below its best, against the average share and against the index, since January 2010',how:'0% is the best lead so far. The same 100 shares in both pictures, chosen anew each month end since 2010. The last point is 24 December.'});
}
/* ================= YEARS ================= */
function yearsKept(){
  safe('c-kept',()=>{const R=S('R7','by_years_kept').slice(0,10);cols('c-kept',{rows:R,dom:[0,28],ticks:[0],h:330,hs:240,bw:52,s:[{k:1,c:'m',lab:v=>nf(v)}],x:(r,i,sm)=>sm?r[0]:r[0]+(r[0]===1?' year':' years'),label:'Starts that ended in a loss, of 100, by years kept',home:2,tip:i=>{const r=R[i];return{h:'One sum, kept '+r[0]+(r[0]===1?' year':' years'),r:[[MK,nf(r[1]),'of 100 ended in a loss','sq'],[null,sg(r[2],0),'usual result'],[null,sg(r[3],0),'worst']]}},how:'one bar for each number of years the money was left alone. <span class="wide">Its height: of 100 month-end starts since June 1999, how many ended in a loss.</span>',
    table:{head:['Years kept','Loss, of 100','Usual','Worst','Starts'],rows:R.map(r=>[String(r[0]),nf(r[1],1),sg(r[2]),sg(r[3]),String(r[4])])}})});
  /* by starting month (sample 3) */
  safe('c-start',()=>{const B=S('R7b','by_starting_month'),n=B.length,X=B.map(r=>tm(r[0])),read=i=>({h:'Started at the close of '+day(B[i][0],{y:1}),r:[[MK,B[i][1]<0?sg(B[i][1],0):'0%','at worst','sq'],[B[i][4]?IN:ML,n0(B[i][2])+(n0(B[i][2])==='1'?' month':' months'),B[i][4]?'so far, still under cost':'until last under cost','sq'],[null,sg(B[i][3],0),'now']]});
  frame($('#c-start'),{n,near:true,read:'Find the month you started',tip:read,label:'For every starting month since June 1999: how far under cost it once was, and for how many months.',how:'one pair of bars is one starting month. The last lower bars, in the colour of the text: still under cost, so the count goes on.',
    draw(w,g){const sm=w<560,l=sm?g+44:60,r=sm?g:12,t=sm?36:26,h1=sm?110:140,gap=48,h2=sm?110:140,b2=t+h1+gap+h2,h=b2+26,cw=(w-l-r)/n,x=i=>l+cw*i,y1=v=>t+h1*(-v)/70,mx=Math.max(...B.map(q=>q[2]||0)),y2=v=>b2-h2*v/mx;let s=bold(sm?g:l,14,'At worst, below the price you paid')+bold(sm?g:l,t+h1+gap-(sm?22:14),'Months until it was last below that price');
      const line=(y,q,t0)=>{s+=sm?H(0,w,y,q?'grid':'base')+ax(g,y-4,t0):H(l,w-r,y,q?'grid':'base')+ax(l-8,y+5,t0,'end')};[0,-20,-40,-60].forEach(q=>line(y1(q),q,pc0(q)));[0,24,60].forEach(q=>line(y2(q),q,q===24?'2 years':q?'5 years':'0'));
      B.forEach((q,i)=>{const bw=Math.max(.8,cw-(sm?.15:.7));s+=box(x(i),y1(0),bw,y1(Math.min(0,q[1]))-y1(0),`fill:${MK}`)+box(x(i),y2(q[2]||0),bw,b2-y2(q[2]||0),`fill:${q[4]?IN:ML}`)});
      for(let y=2000;y<=yearOf(B.at(-1)[0]);y+=sm?5:2){const i=X.findIndex(v=>v>=Date.UTC(y,0,1));if(i>=0)s+=ax(x(i),h-6,y,'middle')}
      return{h,svg:s+CUR,pts:B.map((_,i)=>[x(i)+cw/2,h/2]),top:0,bot:h,cur:i=>VL(x(i)+cw/2,t,b2,'stroke:var(--ink);stroke-width:1.5')}}})});
  safe('c-2010',()=>{const Q=S('R20','one_hundred_squares'),V=Q.map(r=>Math.round(r[2])),sum=V.reduce((a,b)=>a+b,0);hbar('c-2010',{rows:['Ahead of the index','Up, but behind it','Down, by less than half','Down by half or more'].map((t,i)=>[t,V[i]]),name:r=>r[0],side:168,s:[{k:1,c:'m',of:(r,i)=>i<2?'m':'p',f:of,u:' of 100',n:'companies'}],pad:6,label:'What became of 100 companies of January 2010',cap:'of 100 companies in the index in January 2010, where they stand now.'+(sum===100?'':' Rounded, so they add up to '+sum+'.')})});
}
function falls(){
  safe('c-ten',()=>{const R=S('R8','ten_falls');cols('c-ten',{rows:R,dom:[-68,0],down:1,ticks:[0],t:44,h:380,hs:300,bw:54,b:10,home:9,s:[{k:2,c:'p',of:r=>r[2]<-50?'m':'p',lab:v=>v?sg(v,0):'0%'}],x:()=>'',front:(x,y,z)=>R.map((r,i)=>T(x(i),y(0)-10,z.sm?'\u2019'+r[1].slice(2,4):r[1].slice(0,4),'n num','middle',nm)).join('')+T(z.sm?z.g:0,14,'already 15% below the record in','','start'),
    tip:i=>{const r=R[i];return{h:'Record of '+day(r[0],{y:1})+', 15% below on '+day(r[1],{y:1}),r:[[r[2]<-50?MK:MP,r[2]?sg(r[2]):'no further',r[2]?'further':'fall','sq'],[null,sg(r[4]),'a year later'],[null,r[6]==null?'not yet':nf(r[6])+(nf(r[6])==='1'?' month':' months'),'to a new record']]}},label:cap(num(R.length))+' falls of the Nifty 500 and how much further each went',how:'each bar starts where the index was 15% below its record, and hangs as far as it still fell from there.',
    table:{head:['Record','15% below','Further','Lowest','A year later','New record'],rows:R.map(r=>[day(r[0],{y:1}),day(r[1],{y:1}),r[2]?sg(r[2]):'no further',day(r[3],{y:1}),sg(r[4]),r[5]?day(r[5],{y:1}):'not yet'])}})});
  safe('c-year',()=>{const Y=S('R8b','by_year'),LY=Y.at(-1)[0];cols('c-year',{rows:Y,dom:[-68,102],ticks:[-50,0,50,100],tf:pc0,ls:40,l:52,h:300,hs:230,t:10,s:[{k:1,c:'p'},{k:2,c:'m'}],x:(r,i,sm)=>sm?(r[0]%5?'':r[0]):(LY-r[0])%2?'':r[0],tip:i=>({h:String(Y[i][0])+(Y[i][0]===OPENYEAR?', to '+day(END):''),r:[[MP,sg(Y[i][1]),'deepest fall inside the year','sq'],[MK,sg(Y[i][2]),'the year','sq']]}),label:'Deepest fall inside each year and the result of the year since 2000',cap:'left, paler: the deepest fall from a high inside the year. Right, strong: the whole year.'})});
}
function saving(){
  safe('c-save',()=>{const R=held('R9','three_years_ending',[1]),US=FACTS.U?.save,Z=R.at(-1)[1];lines('c-save',{rows:R,mon:1,label:`Gain of three years of equal monthly payments, by the month they ended; now ${sg(Z)}${US==null?'':', usual '+sg(US)}`,dom:[-40,112],ticks:[0,50,100],tf:pc0,h:330,hs:250,l:52,r:76,rs:58,s:[{k:1,n:'now',rn:'over the money paid in',c:'m',w:2,e:sg(Z)}],front:(x,y,z)=>US==null?'':H(z.l,z.w-z.r,y(US),'base')+T(z.w-z.r+9,y(US)-(z.sm?23:16),sg(US),'n num','start',col('a'))+T(z.w-z.r+9,y(US)-(z.sm?7:0),'usual','n','start',col('a')),how:POINT.toLowerCase()+' the month your three years ended: above stands the gain over the money paid in.'})});
  safe('c-gold',()=>{const G=S('R10b','by_starting_year');cols('c-gold',{rows:G,dom:[0,80],ticks:[0,25,50,75],tf:q=>q?'\u20B9'+q+' lakh':'0',ls:58,l:66,h:260,hs:230,t:10,home:0,s:[{k:2,c:'m'},{k:3,c:'i'}],x:(r,i,sm)=>sm?(i%3?'':r[0]):(i%2?'':r[0]),tip:i=>({h:'First payment in '+G[i][0],r:[[MK,'\u20B9'+nf(G[i][2],1)+' lakh','Nifty 500','sq'],[IN,'\u20B9'+nf(G[i][3],1)+' lakh','gold','sq'],[null,'\u20B9'+nf(G[i][1])+' lakh','paid in']]}),label:'What \u20B91 lakh a year became in the Nifty 500 and in gold, by the first year',cap:'choose the year of the first payment. Blue: the Nifty 500. The bar beside it: gold. \u20B91 lakh at the start of each year, to '+longDay(END)+' '+END.slice(0,4)+'.'})});
}
/* a chart that rests elsewhere than at its first point starts its arrow keys where it rests */
const from=(id,i)=>{const r=$('#'+id+' input[type=range]');if(r)r.value=i};
function render(){today();safe('c-wait',wait);profits();safe('c-flow',money);safe('c-breadth',breadth);gaps();sizes();safe('c-bysize',sixRows);safe('c-byyear',yearBars);mineFigs();small();safe('c-strong',strong);yearsKept();falls();saving();from('c-flow',S0('R3','oct_2024_to_nov_2026').length-1);from('c-mine',23);from('c-size2',1);from('c-kept',2);from('c-come',1);from('c-back',1);from('c-small',2)}

/* ================= WHAT THE DAY CHANGES IN THE WORDS. Made-up lines carry "Example" ================= */
const EXPL='<span class="slim">, their average price over the last 200 trading days</span>';
function theDay(){
  const D=longDay(END),W=WAITS.length?WAITS.reduce((a,b)=>b[0]>a[0]?b:a):null,cnt=(R,c)=>{const r=R.findLast(q=>q[c]!=null);return r&&[r[c],r[0]]};
  if(DAY!=='today'&&DAY!=='badweek')$$('.ex.day').forEach(e=>e.hidden=false);
  /* the wait is over: no row of the list of waits is open (list B holds the rest of the words) */
  if(W&&!WAITS.some(r=>r[1]===OPEN)){const w=longDay(W[1])+(yearOf(W[1])===yearOf(END)?'':' '+yearOf(W[1]));
    put('headline',`The <em class="mk">Nifty 500</em> set a record on ${w}. <br class="wide">The wait lasted ${Math.round(W[2])} months.`);
    put('waitAsk','How long was the wait, and is that usual?');put('waitHead','A long wait is over. The two longer ones went far deeper.');put('waitOthers','Others had set a record during it:')}
  if(DAY==='record'){const a=IXR.at(-2),b=IXR.at(-1);
    put('kick',`The Nifty 500 closed at ${nf(b[1])} on ${D}, its highest close.`);
    put('dayline',`<b>The Nifty 500 rose ${un((b[1]/a[1]-1)*100)} on ${D}, to a record.</b>`);
    const real=$('#real');real.innerHTML=`<b>From here on the figures are real ones,</b> of ${D}. The record above is made up: it shows what the page says on such a day.`;real.hidden=false;$('#wait').after(real)}
  if(Object.values(MISS).some(Boolean)&&PREV.date)missing(D,cnt);
  if(DAY==='late'){const a=$('#asof');a.classList.add('old');a.innerHTML=ico('care')+'<span class="wide">Prices are one trading day late: </span><span class="slim">One day late: </span><b>'+day(END,{wd:1})+'<span class="wide">\u00a0'+END.slice(0,4)+'</span></b>'}
  if(DAY==='badweek'){ /* after a fall of 3% or more in four trading days the falls stand directly under the first screen, open */
    const f=$('#falls');f.classList.remove('after-asks');put('fallsAsk','It is falling. Is it the start of something worse?');$('#three').after(f);$('#fallbox').hidden=false;$('#real').hidden=false;$('#f-four').open=true}
}
/* a reading of the last day has no value: every sentence that uses it says so, and gives the last one held with its date */
function missing(D,cnt){
  const P=PREV,H=longDay(P.date),h=day(P.date),lakh=v=>(v<0?'\u2212':'+')+(Math.abs(v)/1e5).toFixed(2),hund=v=>Math.round(v/100)*100,since='since October 2021';
  if(MISS.index){
    put('kick',`The close of ${D} has not arrived. At the last one, of ${H}, the Nifty Total Market, 750 companies, stood ${un(P.below_record)} below its record.`);
    put('dayline',`<b>The close of ${D} has not arrived; the last one is of ${H}.</b> That day the Nifty Total Market ${P.day.change<0?'fell':'rose'} ${un(P.day.change)}: ${P.day.up} of its shares rose, ${P.day.down} fell.`);
    const y=yearOf(END),a=IXR.findLast(r=>yearOf(r[0])<y&&r[1]!=null),b=IXR.findLast(r=>r[1]!=null),c=(b[1]/a[1]-1)*100;
    put('yearTo',Math.abs(c)<.05?`By ${longDay(b[0])} it stood where the year ${y} began.`:`In ${y}, to ${longDay(b[0])}, it ${c<0?'fell':'rose'} ${un(c)}.`);
    const t=P.ten_months,q=P.small_less_100;put('changedTen',`${sg(t)}<small>${h}</small>`);put('changedSmall',`${sn(q)}<small>${h}</small>`);
    put('tenSay',`At the last close we have, of ${H}, the Nifty Total Market was ${un(t)} ${t<0?'below':'above'} its average of ten months; a year ago it was 3.8% above.`);
    put('smallSay',`Over the 12 months to ${H} the index of the 250 small companies rose ${Math.abs(q).toFixed(1)} points ${q<0?'less':'more'} than the Nifty 100; a year ago it was 14.4 behind.`)}
  if(MISS.count){const R=S('N','by_day'),a=cnt(R,2),b=cnt(R,3),B=S('N','band'),q=longDay(a[1]);
    put('above',`How many of the 750 are above their 200-day average${EXPL} is not known for this day: the count has not arrived. On ${q} it was ${nf(a[0])} in 100.`);
    put('breadthHead','Today\u2019s count of shares above their average is missing.');put('fiftyHead','Today\u2019s count of shares above their average is missing.');
    put('breadthSay',`The last one we have is of ${q}: ${nf(a[0])} of 100 were above their 200-day average. ${nf(B[200].usual)} is usual ${since}.`);
    put('fiftySay',`The last one we have is of ${q}: ${nf(b[0])} of 100 were above their 50-day average. ${nf(B[50].usual)} is usual ${since}.`);
    put('breadthSpell','');put('fiftyMore','');
    put('changedLine',`The count of shares above their 200-day average has not arrived for ${D}; on ${q} it was ${nf(a[0])} of 100.`);put('changed200',`${nf(a[0])}<small>${day(a[1])}</small>`)}
  if(MISS.sizes)put('sizes3',`The count of ${D} has not arrived. Of 100 companies, on ${H} and on ${longDay(S('N','size_days')[1])}`);
  if(MISS.highs){const r=S('M20','by_day').findLast(q=>q[1]!=null&&q[2]!=null),t=`The count of one-year highs and lows of ${D} has not arrived. The last one, of ${longDay(r[0])}: ${r[1]} at a one-year high and ${r[2]} at a one-year low; on a usual day ${since} it is 24 and 6.`;put('highsLine',t);put('highsMore',t)}
  if(MISS.week){const r=S('M19','by_week_the_750').findLast(q=>q[1]!=null),v=r[1],n=Math.abs(v).toFixed(1),t=v===0?'as many of the 750 made a one-year high as a one-year low':`more of the 750 made a one-year ${v<0?'low than a high':'high than a low'}: ${n} in 100, net`;
    put('highsAnswer',`The count of the five trading days to ${D} has not arrived.`);put('highsWeek',`The count of the five trading days to ${D} has not arrived. In the five to ${longDay(r[0])} ${t}. Usually highs lead by 5.`)}
  if(MISS.profit){const r=S('N','price_profit').findLast(q=>q[2]!=null&&q[3]!=null);
    put('profitSay',`The profit figure of ${D} has not arrived; the last one is of ${longDay(r[0])}. The Nifty Total Market cost 28 times its yearly profit on the record day and ${nf(r[3],1)} times then.`);
    put('changedTimes',`${nf(P.market_times_profit,1)}<small>${h}</small>`);put('changedProfit',`${sg(P.profit_12_months)}<small>${h}</small>`)}
  if(MISS.dear){const R=S('R2c','today_on_its_own_range'),was=new Map(P.times_profit),up=R.filter(r=>was.get(r[0])>r[2]).map(r=>r[0]),t=!up.length?'no size cost more than usual for a rupee of profit':up.length===R.length?'every size cost more than usual for a rupee of profit':`only the ${and(up)} companies cost more than usual for a rupee of profit`;
    put('dearAnswer',`The figures of ${D} have not arrived. On ${H} ${t}.`);put('dearSay',`The figures of ${D} have not arrived; these are of ${H}. That day ${t}, against its own usual since April 2021.`)}
  if(MISS.flow){const F=P.flow,m=MON[+P.date.slice(5,7)-1],n=dt(P.date).getUTCDate(),e=v=>sn(hund(v),0),q=F.since_2016;
    put('flowMore',`. The foreign figure of ${D} has not arrived; from 1 to ${n} ${m} they ${F.foreign<0?'sold':'bought'} ${rs(hund(Math.abs(F.foreign))).slice(1)}, net`);
    put('flowMonth',`${m}, to the ${ord(n)}`);put('flowRow',`${rs(hund(F.foreign))}<small>exchange ${e(F.exchange)}, <span>new shares ${e(F.new)}</span></small>`);
    put('flow21from',longDay(IXR.map(r=>r[0]).filter(d=>d<=P.date).slice(-21)[0]));put('flow21',`${sn(F.last_21/1000,0)}<small>to ${h}</small>`);
    put('flowSince',`From January 2016 to ${H} ${yearOf(P.date)} foreign investors: ${lk(q[0])} (exchange ${lakh(q[1])}, new shares ${lakh(q[2])}); the figure of ${D} has not arrived.`);
    put('flowSinceMore',`From January 2016 to ${H} ${yearOf(P.date)} foreign investors ${q[0]<0?'took out':'put in'} ${lk(Math.abs(q[0])).slice(1)}, net (exchange ${lakh(q[1])}, new shares ${lakh(q[2])}); the figure of ${D} has not arrived.`)}
  if(MISS.gap){const r=S('R5','gap_by_day').findLast(q=>q[3]!=null);
    put('gapSay',`The figure of ${D} has not arrived. On ${longDay(r[0])} the Nifty 500\u2019s middle share stood ${un(r[1],0)} below its own highest close of the past year, the index ${un(r[2],0)} below its own: ${nf(r[3],1)} points apart, where ${nf(S('U','gap'),1)} is usual.`);
    put('gapIx',`${sg(P.gap_row[0])}<small>to ${h}</small>`);put('gapMid',`${sg(P.gap_row[1])}<small>to ${h}</small>`)}
}
/* ================= the reader's choices: nothing under a finger moves ================= */
const tell=t=>{$('#say').textContent=t};
$$('input[name=avg]').forEach(i=>i.addEventListener('change',()=>{avg=i.value;$$('[data-avg]').forEach(e=>{const on=e.dataset.avg===avg;e.classList.toggle('off',!on);if(on)e.removeAttribute('aria-hidden');else e.setAttribute('aria-hidden','true')});breadth();tell(`Now showing the ${avg}-day average`)}));
$$('input[name=per]').forEach(i=>i.addEventListener('change',()=>{per=i.value;breadth();tell('Now showing '+i.parentNode.textContent.trim())}));
/* a link to a folded answer opens it */
const openIt=()=>{const e=location.hash.length>1&&document.getElementById(decodeURIComponent(location.hash.slice(1))),d=e&&e.closest('details.ask,details.look');if(d)d.open=true};
addEventListener('hashchange',openIt);
/* the date at the top leads to the fold with the age of each figure; pressed again, with the address unchanged, it opens it too */
$('#asof').addEventListener('click',()=>{$('#ages').open=true});
/* the bar, the tabs and the pictures stand even if a sentence of the day fails */
try{theDay()}catch(e){console.warn('the day',e.message)}
const fold=folds();fold();render();header();
phone.addEventListener('change',()=>{fold();render()});slimBar();tabs();
/* the dark scene lies inside the light first part: the tabs and the slim bar take its colour while they lie on it, as theme.js does for whole parts */
[[$('.stops'),'-96% 0px -3% 0px',.97],[$('#bar'),'-3% 0px -96% 0px',.03]].forEach(([bar,m,k])=>{const o=new IntersectionObserver(es=>{const z=$('#today').getBoundingClientRect(),y=innerHeight*k;if(es.at(-1).isIntersecting)bar.dataset.on='deep';else if(bar.dataset.on==='deep'&&z.top<=y&&z.bottom>=y)bar.dataset.on='z1'},{rootMargin:m});SEEN.push(o);const sea=$('#c-wait .sea');if(sea)o.observe(sea)});
openIt();
