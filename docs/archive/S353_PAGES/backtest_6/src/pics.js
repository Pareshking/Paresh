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
const yearsAt=(X,y,step,from=2000)=>{let s='';for(let v=from;v<=LASTY;v+=step)s+=T(X(ms(v+'-01-01')),y,v,'','middle');return s};
/* ---------- the held day ---------- */
let HELD=null;const timed=[];
/* the week that contains the day: the first week's end on it or after it */
const weekAt=d=>{let a=0,b=W-1;while(a<b){const m=(a+b)>>1;D.w[m]<d?a=m+1:b=m}return a};
const below=v=>v>-.05?'at its high':f1(-v)+'% below its high';
const heldWords=d=>{const i=weekAt(d);return`<b>Week to ${day(D.w[i],{y:1})}:</b> the rule ${below(D.depth[me()][i])}, the ${NN} ${below(D.depth[2][i])}${AFTER?', before tax':''}.`};
let onHold=null; // the list of shares follows the held day
function hold(d){HELD=d;requestAnimationFrame(()=>timed.forEach(t=>t()));$$('#holdrow button[data-d]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.d===d));const l=$('#letgo');if(l){l.classList.toggle('off',!d);$('#heldday').textContent=d?day(d,{y:1}):'';if(d)$('#holdsay').innerHTML=heldWords(d);$('#holdsay').classList.toggle('off',!d);$('#holdask').classList.toggle('off',!!d)}if(d)onHold?.(d)}
function tf(sel,o){const host=$(sel),base=o.rest;let g=null;
  const idx=()=>HELD?clampf(0,o.at(HELD),o.n-1):-1,mark=()=>{const k=$('.kept',host);if(k&&g)k.innerHTML=HELD?g.cur(idx()):''};
  const o2={...o,rest:null,painted(svg,q){g=q;const e=document.createElementNS(NS,'g');e.setAttribute('class','kept');svg.append(e);mark()}};
  Object.defineProperty(o2,'rest',{get:()=>HELD?o.tip(idx()):base||o.tip(o.n-1)});
  frame(host,o2);const r=$('.scrub',host),own=()=>hold(o.day(+r.value));
  r.addEventListener('pointerup',own);r.addEventListener('pointerdown',()=>requestAnimationFrame(own));r.addEventListener('keyup',e=>e.key==='Escape'?hold(null):/Arrow|Home|End|Page/.test(e.key)&&own());
  if(host._t)timed.splice(timed.indexOf(host._t),1);host._t=()=>{mark();if(!$('.plot',host).classList.contains('live'))r.dispatchEvent(new Event('blur'))};timed.push(host._t)}
$('#holdrow').innerHTML=`<p class="hq"><span id="holdask"><b>Hold a day:</b> touch the line or take one of these; every picture below marks it.</span><span id="holdsay" class="off" aria-live="polite">${heldWords('2001-09-21')}</span></p><div class="hb">${[[RJ.deep.from,monL(RJ.deep.from)],['2008-10-31','October 2008'],[RJ.deep10[1],monL(RJ.deep10[1])]].map(([d,t])=>`<button type="button" data-d="${d}" aria-pressed="false">${t}</button>`).join('')}<button type="button" id="letgo" class="off">Let go of <span id="heldday"></span></button></div>`;
$('#holdrow').addEventListener('click',e=>{const b=e.target.closest('button');if(b)hold(b.id==='letgo'||b.dataset.d===HELD?null:b.dataset.d)});

/* ============ the long line ============ */
let first=true;
const yearly=(v,i)=>{const y=(WD0[i]-T0)/864e5/365.25;return y>1?pc((Math.pow(v/100,1/y)-1)*100)+' a year':pc(v-100)};
function theLine(){let intro=first;
  const S=AFTER?D.tax:D.line,o=[me(),1-me(),2],L=o.map(k=>S[k]),A3=AFTER?[RJ.tax,RO.tax,F.ixtax[0]]:[RJ.pairs[0][0],RO.pairs[0][0],RJ.pairs[0][1]],END=o.map(k=>f1(A3[k])+'%'),host=$('#c-line'),M3=mEnd(D.months[NMON-37][0]),i3=weekAt(M3),X3=OLD?RJ:RO,o3=[G.pairs[2][0],X3.pairs[2][0],G.pairs[2][1]];
  tf('#c-line',{n:W,day:i=>D.w[i],at:weekAt,read:'Read the long line week by week',label:(AFTER?'After tax. ':'')+'Growth of the same sum since July 1999: '+o.map(k=>NM[k]).join(', ')+'. The last three years enlarged',
    tip:i=>({h:(P()?'July 1999 to ':'From July 1999 to ')+day(D.w[i],{y:1}),r:[[OR,yearly(L[0][i],i),who(o[0]),'dash'],[OR,yearly(L[1][i],i),who(o[1]),'dash thin'],[BL,yearly(L[2][i],i),'Nifty 500','thin']]}),
    how:'each line across is ten times the one below: equal steps are equal percentages.<span class="wide"> Before July 2000 the whole change stands above.</span>'+(AFTER?'':`<span class="slim"> The first six months alone made ${f1(G.six)}%.</span>`),
    table:{head:['% a year','The rule','The other set','Nifty 500'],rows:[...['Since July 1999','Since January 2000','The last three years'].map((t,i)=>[t+', before tax',f1(G.pairs[i][0]),f1(X3.pairs[i][0]),f1(G.pairs[i][1])]),['Since July 1999, after tax',f1(G.tax),f1(X3.tax),f1(F.ixtax[0])]]},
    draw(w){
      const p=w<NAR,box=w<1180,g=p?16:Math.max(parseFloat(getComputedStyle($('.wrap')).paddingLeft),(w-1440)/2+88),x0=p?40:g+66,x1=w-(p?50:g+176),two=!p&&(w-2*g-242)*.383<390,three=p||w<900,br=three?66:two?58:40,top=br+(p?14:22),H0=p?clampf(286,innerHeight-520,350):clampf(400,innerHeight-430,560),bot=H0-28;
      const X=lin(T0,T1,x0,x1),lo=Math.log10(38),hi=Math.log10(110000),Y=v=>bot-(Math.log10(v)-lo)/(hi-lo)*(bot-top),xi=i=>X(WD0[i]),pts=a=>a.map((v,i)=>[xi(i),Y(v)]),A=L.map(pts);
      let s=`<defs><linearGradient id="gold" x1="0" x2="0" y1="0" y2="1"><stop offset="0" style="stop-color:var(--yours);stop-opacity:.42"/><stop offset="1" style="stop-color:var(--yours);stop-opacity:.05"/></linearGradient></defs>`;
      /* two brackets: which years the rules saw, which they did not */
      const a0=X(ms('2000-01-01')),a1=X(ms('2009-12-31')),brk=(a,b,l,end)=>{l.forEach((t,i)=>s+=T(end?b:a+(p?2:6),(p?14:16)+i*18,t,'st',end?'end':'start'));s+=`<path d="M${a+1} ${br+7}V${br}H${b-1}V${br+7}" style="fill:none;stroke:var(--ink2);stroke-width:1.25"/>`};
      const o10=f1(G.b10[0]),n10=f1(G.b10[1]);/* these two are before tax: after tax the bracket stands without them */
      if(three){brk(a0,a1,AFTER?['first tested in','Dec 2026']:['first tested in','Dec 2026: '+o10+'%,','index '+n10+'%']);brk(a1+2,x1,['the rules were put','together on','these years'],w<384)}
      else{brk(a0,a1,AFTER?['first tested in December 2026']:two?['first tested in December 2026:',o10+'%, the index '+n10+'%']:['first tested in December 2026: '+o10+'%, the index '+n10+'%']);brk(a1+2,x1,['the rules were put together on these years'])}
      [[100,'1'],[1000,'10'],[10000,'100']].forEach(([v,t])=>{s+=H(0,w,Y(v))+T(p?16:g,Y(v)-6,p?t+(v===100?'':'×'):v===100?'the start':t+' times')});
      const dp=G.deep,wh=dp.whole?'whole in '+(+dp.whole.slice(5,7)>9?'late ':'')+dp.whole.slice(0,4):'not whole yet',u0=X(ms(dp.from)),u1=X(ms(dp.whole||F.last)),z0=X(ms(M3));
      s+=R(u0,br+8,u1-u0,bot-br-8,'var(--soft)');
      s+=`<path d="${pathOf(A[0])}L${A[2].slice().reverse().map(q=>q[0].toFixed(1)+' '+q[1].toFixed(1)).join('L')}Z" style="fill:url(#gold)"/>`+H(0,w,bot,'base')+yearsAt(X,bot+20,p?10:5,p?2010:2005)+T(x0-(p?16:24),bot+20,'July 1999');
      s+=`<g class="${intro?(intro=false,'draw'):''}">`+solid(A[2])+dashed(A[1],1)+dashed(A[0])+'</g>';
      const ly=spread(A.map(q=>q.at(-1)[1]),p?20:44);
      A.forEach((q,k)=>{const x=x1+(p?5:12),y=ly[k];s+=p?T(x,y+5,END[k],k<2?'oy':'bm'):T(x,y+2,END[k],'big1')+T(x+72,y+2,'a year',k<2?'oy':'bm')+T(x,y+20,NM[o[k]])});
      if(!AFTER){const lost=share(dp.pct);if(p)s+=T(u0+5,bot-26,'lost '+lost+',','st','start',hal())+T(u0+5,bot-9,wh,'st','start',hal());else s+=T(u0+10,br+30,'Lost '+lost+',','st')+T(u0+10,br+49,wh,'st')+T(x0,bot-27,'The first six months','st')+T(x0,bot-9,'alone made '+f1(G.six)+'%')}
      /* the last three years, enlarged */
      const bx=[box?g:X(ms('2011-04-01')),box?w-g:X(ms('2023-02-15'))],bh=p?112:box?140:clampf(100,bot-Y(L[2][weekAt('2012-01-01')])-14,146),by=box?H0+18:bot-bh-8,bb=by+bh,lx0=bx[0]+(p?12:16),lx1=bx[1]-(p?152:214);
      const zt=Math.min(...A[0].slice(i3).map(q=>q[1]))-8,zb=Math.max(...A[2].slice(i3).map(q=>q[1]))+8;
      s+=box?`<path class="open1" d="M${z0} ${bot}L${bx[0]} ${by}M${x1} ${bot}L${bx[1]} ${by}"/><rect class="open1" x="${z0}" y="${zt}" width="${x1-z0}" height="${bot-zt}"/>`:`<path class="open1" d="M${z0} ${zb}L${bx[1]} ${by}M${z0} ${bot-6}L${bx[1]} ${bb}"/><rect class="open1" x="${z0}" y="${zt}" width="${x1-z0}" height="${bot-6-zt}"/>`;
      s+=`<rect x="${bx[0]}" y="${by}" width="${bx[1]-bx[0]}" height="${bh}" rx="6" style="fill:var(--bg);stroke:var(--ink2);stroke-width:1.25"/>`+T(lx0,by+20,p||lx1-lx0<205?'The last three years':'The last three years, enlarged','st');
      /* begun afresh at that date and all of it sold and taxed at the end: a figure for each set of rules, and for the index */
      if(AFTER&&G.fresh3){const f3=G.fresh3,x3=F.ixfresh,small=p||bx[1]-bx[0]<470;(small?[`Begun in ${monL(M3)} and sold now,`,`after all tax: ${f3[0]} to ${f3[1]}% a year;`,`the index ${x3[0]} to ${x3[1]}%.`]:[`Begun in ${monL(M3)} and sold now, after all tax:`,`${f3[0]} to ${f3[1]}% a year; the index ${x3[0]} to ${x3[1]}%.`]).forEach((t,i)=>s+=T(lx0,by+44+i*19,t))}
      else if(AFTER)s+=T(lx0,by+44,p||bx[1]-bx[0]<400?'Not counted after tax: tax paid in April':`Not counted after tax: the tax paid in April ${+M3.slice(0,4)+1}`)+T(lx0,by+63,p||bx[1]-bx[0]<400?`${+M3.slice(0,4)+1} belongs to earlier gains.`:'belongs to gains made before these three years.');
      else{const LX=lin(ms(M3),T1,lx0,lx1),Z=L.map(q=>q.slice(i3).map((v,i)=>[LX(WD0[i+i3]),v/q[i3]])),mm=Z.flat().map(q=>Math.log(q[1])),a=Math.min(...mm),b=Math.max(...mm),LY=v=>bb-10-(Math.log(v)-a)/(b-a)*(bh-42);
        s+=H(lx0,lx1,LY(1));[2,1,0].forEach(k=>{const q=Z[k].map(([x,v])=>[x,LY(v)]);s+=k===2?solid(q):dashed(q,k)});
        const gap3=p?21:24,low=by+(lx1-lx0<(p?120:150)?42:18),e=spread(Z.map(q=>LY(q.at(-1)[1])),gap3),up=Math.max(0,low-6-Math.min(...e)),dn=Math.max(0,Math.max(...e)+up+6-(bb-8));o3.forEach((v,k)=>{const y=e[k]+6+up-dn;s+=T(lx1+8,y,f1(v)+'%'+(p?'':' a year'),k<2?'oy':'bm')+T(lx1+(p?52:92),y,k===2?'Nifty 500':p?['from Jan 2027','until Dec 2026'][o[k]]:['rules from 2027','rules until 2026'][o[k]])})}
      return{h:box?bb+6:H0,svg:s+'<g class="cur"></g>',x:xi,top:br+8,bot,cur:i=>VL(xi(i),br+8,bot)+[2,1,0].map(k=>tip(xi(i),Y(L[k][i]),k<2?OR:BL)).join('')}}});
  first=false;
  const sw=el('div','taxsw');sw.innerHTML=`<fieldset class="seg"><legend class="vh">Before or after tax</legend><label><input type="radio" name="tax" value="0"${AFTER?'':' checked'}><span>Before tax</span></label><label><input type="radio" name="tax" value="1"${AFTER?' checked':''}><span>After tax</span></label></fieldset>`;host.append(sw);
  sw.addEventListener('change',e=>{AFTER=e.target.value==='1';change(()=>{theLine();say();if(HELD)hold(HELD)},AFTER?'Now showing after tax':'Now showing before tax');host.querySelector('.taxsw input:checked').focus({preventScroll:true})});
}
$('#totax').addEventListener('click',()=>{if(!AFTER){AFTER=true;theLine();say();if(HELD)hold(HELD)}});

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
/* the cash is known only for the rules from January 2027: under the other set its strip stays empty and says so */
function theFall(){const a=D.depth[me()],n5=D.depth[2],dp=G.deep,lf=G.lastfall,peaks=[];cash.forEach(([d,v],i)=>{if(v>=20)(i&&cash[i-1][1]>=20?peaks.at(-1):(peaks.push([]),peaks.at(-1))).push([d,v])});const tops=peaks.map(q=>q.reduce((a,b)=>b[1]>a[1]?b:a)).sort((a,b)=>b[1]-a[1]).slice(0,2);
tf('#c-fall',{n:W,day:i=>D.w[i],at:weekAt,read:'Read the depth week by week',label:'How far below the last high, each week since July 1999: the rule and the Nifty 500'+(OLD?'':'; under it the money in cash at each month end'),
  tip:i=>({h:day(D.w[i],{y:1}),r:[[OR,neg(a[i]),P()?'the rule':who(me()),'dash'],[BL,neg(n5[i]),'Nifty 500','thin'],[INK,OLD?NA:cash[cashAt[i]][1].toFixed(0)+'%','in cash'+(P()?'':' at the last month end')]]}),
  how:`0% is a new high; the deeper, the more was lost since. The lowest close of each week.${OLD?'':' Under it: money in cash.'}`,
  table:{head:['Fall','The rule','Nifty 500'],rows:[[`Deepest, ${dp.from.slice(0,4)} to ${dp.low.slice(0,4)}`,f1(dp.pct)+'%',f1(F.ixfall.pct)+'%'],['Falls of 20% or more',String(G.own.length),String(F.ixfall.own.length)],['Weeks of 100 at 20% or more below the high',String(G.meas[6][0]),String(G.meas[6][1])]]},
  draw(w,g){const p=w<NAR,x0=g+(p?0:44),x1=w-g,H1=p?236:310,top=20,X=lin(T0,T1,x0,x1),Y=lin(0,-72,top,H1),ch=p?42:50,cb=H1+ch+30,xi=i=>X(WD0[i]);let s='';
    [0,-20,-40,-60].forEach(v=>s+=H(x0,x1,Y(v),v?'grid':'base')+(p?'':T(x0-8,Y(v)+5,v?neg(v,0):'high','','end')));
    const d0=a.map((v,i)=>[xi(i),Y(v)]),d2=n5.map((v,i)=>[xi(i),Y(v)]);
    s+=`<path d="M${x0} ${Y(0)}L${pathOf(d0).slice(1)}L${x1} ${Y(0)}Z" style="fill:var(--yours);fill-opacity:.26"/>`+solid(d2,'style="stroke-width:1.5"')+dashed(d0).replace('class="orange"','class="orange" style="stroke-width:2.25"');
    if(p)[-20,-40,-60].forEach(v=>s+=T(x1,Y(v)-4,neg(v,0),'','end',hal()));
    const N=(d,v,t,u,an='start',dx=8)=>T(X(ms(d))+dx,Y(v),t,'st',an,hal())+(u?T(X(ms(d))+dx,Y(v)+17,u,'',an,hal()):'');
    s+='<g class="note">'+N(dp.low,-66,p0(dp.pct)+' lost',dp.whole?'whole in '+monL(dp.whole):'not whole yet')+(p?'':N(G.deep10[1],-Math.max(G.deep10[0],F.ix10[0])-3.7,p0(G.deep10[0])+' in '+G.deep10[1].slice(0,4),'the index '+p0(F.ix10[0]))+N(lf.low,-lf.pct-6,p0(lf.pct)+' to '+monL(lf.low),'','end',4))+'</g>';
    s+=T(x0,cb-ch-5,OLD?'In cash: not counted yet for these rules':'In cash at each month’s end','st')+H(x0,x1,cb,'base');
    if(!OLD)cash.forEach(([d,v])=>{if(v>.5)s+=R(X(ms(d))-1.2,cb-v/100*ch,p?2:3,v/100*ch,INK)});
    if(!OLD)tops.forEach(([d,v],i)=>{const m=p?MON[+d.slice(5,7)-1].slice(0,3)+' '+d.slice(0,4):monL(d);s+=i?(p?T(X(ms(d))-5,cb-26,p0(v),'','end'):T(X(ms(d))+8,cb-19,p0(v)+' in '+m)):T(X(ms(d))+9,cb-ch+12,p0(v)+(p?w<350?'':', '+m:' in '+m))});
    return{h:cb+24,svg:s+yearsAt(X,cb+19,p?10:5)+'<g class="cur"></g>',x:xi,top,bot:cb,cur:i=>VL(xi(i),top,cb)+tip(xi(i),Y(n5[i]),BL)+tip(xi(i),Y(a[i]),OR)}}})}
$('#sum').addEventListener('input',e=>{const v=+e.target.value.replace(/\D/g,'').slice(0,12);if(v)e.target.value=v.toLocaleString('en-IN');sum()});
function sum(){const v=+$('#sum').value.replace(/\D/g,''),r=v*(1-G.deep.pct/100),q=Math.max(1,10**(Math.floor(Math.log10(r||1))-1)/2);put('sum',`at the high of ${monL(G.deep.from)} would have been about <b>${v?inr(Math.round(r/q)*q):NA}</b> at the low.`)}
const span3=(a,b)=>day(a,{y:a.slice(0,4)!==b.slice(0,4)})+' to '+day(b,{y:1});
/* two close looks at the cash: the fall first, the cash after it */
frame($('#c-cash'),{label:'Two close looks, 2008 to 2009 and 2020: depth below the last high each week, and the money in cash at each month end',how:'lines: how far below the last high. Columns: money in cash at that month’s end, of every ₹100.',
  draw(w,g){const p=w<NAR,gap=p?18:30,col=w-2*g-gap,wa=col*.62,wb=col*.38,top=30,Ht=p?230:250;let s='',z='';
    [['2008-01-01','2009-12-31',g,wa,'2008 and 2009'],['2020-01-01','2020-12-31',g+wa+gap,wb,'2020']].forEach(([a,b,x,ww,t],n)=>{const X=lin(ms(a),ms(b),x,x+ww),Y=lin(0,-70,top,Ht),ix=D.w.map((d,i)=>i).filter(i=>D.w[i]>=a&&D.w[i]<=b);
      s+=T(x,14,t,'st');[0,-20,-40,-60].forEach(v=>{s+=H(x,x+ww,Y(v),v?'grid':'base');if(!n&&v)z+=T(x,Y(v)-4,neg(v,0),'','start',hal())});
      const base=Ht+74,ch=58;s+=H(x,x+ww,base,'base');
      cash.filter(c=>c[0]>=a&&c[0]<=b).forEach(([d,v])=>{const cx=X(ms(d)),bw=p?6:10;s+=R(Math.min(cx-bw/2,x+ww-bw),base-Math.max(1,v/100*ch),bw,Math.max(1,v/100*ch),INK);if(v>=40&&!(v<85&&v>60&&(ww/24)<22))s+=T(cx,base-v/100*ch-5,v.toFixed(0),'n','middle')});
      s+=solid(ix.map(i=>[X(WD0[i]),Y(D.depth[2][i])]))+dashed(ix.map(i=>[X(WD0[i]),Y(D.depth[0][i])]));
      (n?[['2020-04-01','Apr'],['2020-10-01','Oct']]:[['2008-07-01','Jul 08'],['2009-01-01','Jan 09'],['2009-07-01','Jul 09']]).forEach(([d,q])=>s+=T(X(ms(d)),base+18,q,'','middle'))});
    return{h:Ht+98,svg:s+z}}});
{const K=J.cash,row=r=>[monL(r[0]),r[1]+'% in cash at the start',r[2],r[3]],v=[...K.spared,...K.missed].flatMap(r=>[r[2],r[3]]);if(v.length)pairs('#c-spared',[...(K.spared.length?[['Spared'],...K.spared.map(row)]:[]),...(K.missed.length?[['Missed'],...K.missed.map(row)]:[])],{min:Math.min(-5,...v)-5,max:Math.max(5,...v)+7,lw:180,label:'What the cash spared and what it missed, whole change in the month: rule and Nifty 500',how:'change in that one month; orange the rule, blue the Nifty 500.'})}
pairs('#c-nine',D.nine.map(r=>[NINE[r[1]],span3(r[1],r[2]),r[3],r[4]]),{min:-74,max:0,lw:200,rh:40,label:'Nine falls of the Nifty 500 from its own high to its own low, and the rule over the same days',how:'orange the rule, blue the Nifty 500, over the days in which the Nifty 500 fell.'});

/* ============ the years, the months ============ */
const part=y=>{const r=D.years.find(q=>q[0]===y),m=D.months.filter(q=>+q[0].slice(0,4)===y).map(q=>MON[+q[0].slice(5)-1]);return!r||!partYear(r)?'':m[0]==='January'?', to '+m.at(-1):', '+m[0]+' to '+m.at(-1)},partYears=D.years.filter(partYear).map(y=>y[0]);
/* the table of the years stands open on the computer, in two halves side by side; below 1024 px it waits behind "Figures" */
const WIDE=matchMedia('(min-width:64em)');
function openYears(){const h=$('#c-years'),b=$('.figs',h),t=$('.scroll',h);h.classList.toggle('opentab',WIDE.matches);if(!WIDE.matches)return;
  b.hidden=true;t.hidden=false;t.tabIndex=-1;t.fill();const A=$('table',t),B=A.cloneNode(true),n=Math.ceil(A.tBodies[0].rows.length/2),keep=(T,a,z)=>T.tBodies[0].replaceChildren(...[...T.tBodies[0].rows].slice(a,z));keep(A,0,n);keep(B,n);t.append(B)}
WIDE.addEventListener('change',()=>{theYears();if(HELD)hold(HELD)});
function theYears(){const k=me()+2,Yr=D.years,beh=y=>y[k]<y[4]-.05&&part(y[0])===''; // a part year is not counted
tf('#c-years',{n:Yr.length,day:i=>Yr[i][0]===LASTY?F.last:Yr[i][0]+'-12-31',at:d=>+d.slice(0,4)-Yr[0][0],read:'Read the years one by one',label:'Each calendar year from 1999 to '+LASTY+': the rule and the Nifty 500; the years in which the index did better stand on a tinted ground',
  tip:i=>{const y=Yr[i];return{h:y[0]+part(y[0]),r:[[OR,pc(y[k]),P()?'the rule':who(me()),'str'],[BL,pc(y[4]),'Nifty 500','bx'],[OR,pc(y[5-k]),who(1-me()),'dash thin']]}},
  how:`on a tinted ground the Nifty 500 did better.${partYears.length?` ${and(partYears)} ${partYears.length===1?'is a part year':'are part years'}, not counted.`:''}`,
  table:{head:['Year','The rule','Nifty 500','Gap, points','The other set','Nifty Total Market'],rows:Yr.map(y=>[y[0]+part(y[0]),pc(y[k]),pc(y[4]),pm(y[OLD?8:6]),pc(y[5-k]),y[7]==null?NA:pc(y[7])])},
  draw(w,g){const p=w<NAR,x0=g+(p?0:44),x1=w-g,h=p?270:320,mx=Math.max(...Yr.map(y=>Math.max(y[k],y[4])))*1.04,Y=lin(mx,-66,12,h),cw=(x1-x0)/Yr.length,sh=p||cw<34,xc=i=>x0+cw*(i+.5),bw=Math.min(17,Math.max(3,cw*.36)),[st,df]=stripe();let s=df;
    Yr.forEach((y,i)=>{if(beh(y))s+=R(x0+cw*i,6,cw,h-4,BL,'fill-opacity=".17"')});
    [100,50,0,-50].forEach(v=>s+=H(x0,x1,Y(v),v?'grid':'base')+(p?(v?T(x1,Y(v)-4,neg(v,0),'','end',hal()):''):T(x0-8,Y(v)+5,v?neg(v,0):'0','','end')));
    Yr.forEach((y,i)=>{const b=(v,x,c)=>R(x,Math.min(Y(0),Y(v)),bw,Math.max(1,Math.abs(Y(v)-Y(0))),c);s+=b(y[k],xc(i)-bw-.6,cw<14?OR:st)+b(y[4],xc(i)+.6,BL);
      const n=beh(y);if(sh?n&&!(beh(Yr[i-1]||[0,0,9,9,0])&&i):n||(y[0]%5===0&&!beh(Yr[i+1])&&!beh(Yr[i-1])))s+=T(xc(i),h+20,sh?'’'+String(y[0]).slice(2)+(beh(Yr[i+1]||[0,0,9,9,0])?', ’'+String(y[0]+1).slice(2):''):y[0],n?'st':'','middle')});
    return{h:h+28,svg:s+'<g class="cur"></g>',x:xc,top:6,bot:h+4,cur:i=>`<rect x="${(x0+cw*i).toFixed(1)}" y="6" width="${cw.toFixed(1)}" height="${h-4}" style="fill:none;stroke:var(--ink);stroke-width:1.75"/>`}}});openYears()}
const pm=v=>(Math.abs(v)<.05?'':v<0?'−':'+')+f1(Math.abs(v)),mEnd=m=>{const q=D.lists.find(r=>r[0].startsWith(m));return q?q[0]:m+'-28'};
const ORD=Object.fromEntries(D.ord.map(r=>[r[0],r]));
function theMonths(){const M=D.months,c1=OLD?2:1,at=d=>{const m=d.slice(0,7),i=M.findIndex(r=>r[0]===m);return i<0?0:i};
tf('#c-mgrid',{n:M.length,near:true,day:i=>mEnd(M[i][0]),at,rest:{h:M.length+' months',r:[[OR,String(G.ahead[0]),'the rule did better','bx'],[BL,String(G.ahead[1]-G.ahead[0]),'the Nifty 500','bx'],['','','']]},read:'Read the months one by one',label:'Each month since July 1999: orange where the rule did better, blue where the Nifty 500 did',how:'the larger the square, the wider the gap between the two.',
  tip:i=>({h:monL(M[i][0]),r:[[OR,pc(M[i][c1]),'the rule','bx'],[BL,pc(M[i][3]),'Nifty 500','bx'],OLD?['','','']:['',i===M.length-1?NA:(ORD[M[i][0]]?.[2]??NA)+' and '+(ORD[M[i][0]]?.[3]??NA),'bought and sold at its end']]}),
  draw(w,g){const p=w<NAR,x0=g+44,cw=Math.min(50,(w-g-x0)/12),rh=p?19:20,pts=[];let s='';MON.forEach((m,i)=>s+=T(x0+cw*(i+.5),12,cw<34?m[0]:m.slice(0,3),'','middle'));
    for(let y=1999;y<=LASTY;y++)s+=T(g,22+(y-1999)*rh+15,y,'');const NY=LASTY-1998;
    M.forEach(q=>{const d=q[0],a=q[c1],b=q[3],x=x0+cw*(+d.slice(5)-.5),y=22+(+d.slice(0,4)-1999)*rh+rh/2,r=clampf(1.6,Math.sqrt(Math.abs(a-b))*2.2,rh/2-.5);pts.push([x,y]);s+=R(x-r,y-r,2*r,2*r,a>=b?OR:BL)});
    return{h:22+NY*rh+4,svg:s+'<g class="cur"></g>',pts,top:18,bot:22+NY*rh,x:i=>pts[i][0],cur:i=>`<rect x="${pts[i][0]-rh/2-1}" y="${pts[i][1]-rh/2-1}" width="${rh+2}" height="${rh+2}" style="fill:none;stroke:var(--ink);stroke-width:2.25"/>`}}})}

/* ============ the lead ============ */
function theLead(){const A=D.lead[+OLD],B=D.leadb[+OLD],Q=G.waits,lo=Math.log10(Math.min(...A)*.92),hi=Math.log10(Math.max(...A)*1.2);
tf('#c-lead',{n:W,day:i=>D.w[i],at:weekAt,read:'Read the lead week by week',label:'The rule divided by the Nifty 500 since July 1999; waits of more than a year without a new best lead are shaded',
  tip:i=>({h:day(D.w[i],{y:1}),r:[[OR,(A[i]/100<10?f1(A[i]/100):String(Math.round(A[i]/100)))+' times','the index','dash'],['',B[i]>-.05?'at its best':neg(B[i]),B[i]>-.05?'':'from the best lead']]}),
  how:'the line rises while the rule does better than the Nifty 500. Shaded, with its months: more than a year without a new best lead.'+(Q.at(-1)?.[5]?' The last one has not ended.':''),
  table:{head:['Wait','Months','At the worst'],rows:Q.map(q=>[mon(q[0])+' to '+mon(q[1]),String(q[2]),neg(q[3])])},
  draw(w,g){const p=w<NAR,x0=g+(p?0:62),x1=w-g-(p?4:8),h=p?270:360,top=28,X=lin(T0,T1,x0,x1),Y=v=>h-(Math.log10(v)-lo)/(hi-lo)*(h-top-6),xi=i=>X(WD0[i]);let s='',z='';
    [[100,'level'],[200,'2 times'],[500,'5 times'],[1000,'10 times'],[2000,'20 times']].filter(q=>Y(q[0])>38).forEach(([v,t])=>{s+=H(x0,x1,Y(v),v===100?'base':'grid');z+=p?T(x0,Y(v)-4,t.replace(' times','×'),'','start',hal()):T(x0-10,Y(v)+5,t,'','end')});
    Q.forEach((q,k)=>{const a=X(ms(q[0])),b=X(ms(q[1])),z=k===Q.length-1;s+=R(a,top-6,b-a,h-top+6,OR,`fill-opacity="${z?.3:.14}"`)+T((a+b)/2,top-12,q[2]+(p||b-a<62?'':' months'),z?'st':'','middle')});
    s+=dashed(A.map((v,i)=>[xi(i),Y(v)]))+yearsAt(X,h+19,p?10:5)+z;
    return{h:h+26,svg:s+'<g class="cur"></g>',x:xi,top:top-6,bot:h,cur:i=>VL(xi(i),top-6,h)+tip(xi(i),Y(A[i]),OR)}}})}
function theNear(){const V=G.near,N=D.near.map((r,i)=>[r[0],r[1],G.gap[i],r[2]]);frame($('#c-near'),{n:N.length,near:true,rest:{h:N.length+' months',r:[['',pm(V[0])+' points','near the record, '+V[2]+' months'],['',pm(V[1])+' points','further below, '+V[3]+' months']]},read:'Read the months one by one',label:'By how much the rule did better each month, for months that began near the index record and for months that began further below',how:'one dot is one month: right of the line the rule did better. The upright marks are the averages. The dots overlap almost wholly.',
  tip:i=>({h:monL(N[i][0]),r:[['',pm(N[i][2])+' points','rule against index'],['',N[i][1]>-.05?'at its record':neg(N[i][1]),N[i][1]>-.05?'':'from its record at the start']]}),
  draw(w,g){const p=w<NAR,x0=g,x1=w-g,X=lin(-20,22,x0,x1),pts=[];let s=VL(X(0),20,200,'stroke:var(--ink2);stroke-width:1.25')+T(X(0)-8,14,p?'index better':'the index did better','bm','end')+T(X(0)+8,14,p?'rule better':'the rule did better','oy');
    const Yc={1:80,0:170};N.forEach((r,i)=>{const seed=(i*37%23)/23-.5,x=clampf(x0+3,X(r[2]),x1-3),y=Yc[r[3]]+seed*42;pts.push([x,y]);s+=`<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="2.6" style="fill:var(--ink2);fill-opacity:.66"/>`});
    s+=T(x0,46,p?'Began within 10% of the record':'Months that began within 10% of the record','st','start',hal(5))+T(x0,140,p?'Began further below':'Months that began further below','st','start',hal(5));
    [[V[0],80],[V[1],170]].forEach(([v,y])=>s+=R(X(v)-2.5,y-27,5,54,INK,'rx="2"'));
    s+=T(x0,226,'The averages, in points a month','st');const lo2=Math.min(0,...V.slice(0,2),...V.slice(4,6)),hi2=Math.max(1,...V.slice(0,2),...V.slice(4,6));[['Since 1999',V[0],V[1]],['Since 2010',V[4],V[5]]].forEach(([t,a,b],k)=>{const y=240+k*44,Z=lin(lo2,hi2,x0+(p?90:120),x1-(p?50:170)),bar2=(v,yy,c,o)=>R(Math.min(Z(0),Z(v)),yy,Math.max(1.5,Math.abs(Z(v)-Z(0))),13,c,o);s+=T(x0,y+20,t,'n')+bar2(a,y,INK,'')+bar2(b,y+17,I2,'fill-opacity=".72"')+T(Math.max(Z(a),Z(0)+2)+7,y+12,mn(a)+(p?'':' near the record'),'n')+T(Math.max(Z(b),Z(0)+2)+7,y+29,mn(b)+(p?'':' further below'),'n')});
    return{h:330,svg:s+'<g class="cur"></g>',pts,top:52,bot:200,x:i=>pts[i][0],cur:i=>dot(pts[i][0],pts[i][1],INK,6)}}})}
function theHalves(){const b=G.bl;marks('#c-halves',[['Before March 2013','from July 1999',...b['first half']],['Since March 2013','to '+monL(F.last),...b['second half']],['Before 2010','from July 1999',...b['before 2010']],['Since 2010','later part of the long run',...b['since 2010']],['Before 2020','from July 1999',...b['before 2020']],['Since 2020','to '+monL(F.last),...b['since 2020']]],{max:35,step:10,label:'A year in each part of the years: rule and Nifty 500',how:'% a year. Orange the rule, blue the Nifty 500.'})}
function theBlocks(){const B=G.blocks,v=B.flatMap(b=>[b[2],b[3]]);marks('#c-blocks',B.map(b=>[b[0]+' to '+b[1],'June to June',b[2],b[3]]),{min:Math.min(0,Math.floor(Math.min(...v)/10)*10),max:Math.ceil(Math.max(...v)/10)*10,step:10,label:cap(num(B.length))+' blocks of five years, a year: rule and Nifty 500',how:`% a year in ${num(B.length)} blocks that do not overlap.`});$('#blocks-h').textContent=cap(num(B.length))+' blocks of five years'}
function theCal(){const C=G.cal,vs=C.flatMap(c=>[c[2],c[3]]);frame($('#c-cal'),{n:12,read:'Read the twelve months',label:'Average change in each calendar month: rule and Nifty 500',how:'the average change in that calendar month.',tip:i=>{const c=C[i];return{h:MON[i],r:[[OR,pc(c[2]),'the rule','str'],[BL,pc(c[3]),'Nifty 500','bx'],['',c[4]+' of '+c[1],'times it did better']]}},
  draw(w,g){const p=w<NAR,x0=g,x1=w-g,cw=(x1-x0)/12,Y=lin(Math.max(...vs)+.4,Math.min(0,...vs)-.4,10,200),xc=i=>x0+cw*(i+.5),bw=Math.min(16,cw*.36),[st,df]=stripe();let s=df+H(x0,x1,Y(0),'base');C.forEach((c,i)=>{[[c[2],-bw-.7,st],[c[3],.7,BL]].forEach(([v,dx,col])=>s+=R(xc(i)+dx,Math.min(Y(0),Y(v)),bw,Math.max(1,Math.abs(Y(v)-Y(0))),col));s+=T(xc(i),222,p?MON[i][0]:MON[i].slice(0,3),'','middle')});return{h:228,svg:s+'<g class="cur"></g>',x:xc,top:8,bot:204,cur:i=>`<rect x="${x0+cw*i}" y="6" width="${cw}" height="200" style="fill:none;stroke:var(--ink);stroke-width:1.5"/>`}}})}
const tbl=(id,head,rows)=>{$(id).innerHTML=`<thead><tr>${head.map(h=>h?`<th scope="col">${h}</th>`:'<td></td>').join('')}</tr></thead><tbody>${rows.map(r=>`<tr>${r.map((v,i)=>i?`<td>${v}</td>`:`<th scope="row">${v}</th>`).join('')}</tr>`).join('')}</tbody>`};
function theTables(){
tbl('#t-mkt',['Average month','The rule','Nifty 500'],['Index rose over 2%','Within 2%','Index fell over 2%'].map((t,i)=>[t+`<br><small>${G.mk[i][2]} months</small>`,pc(G.mk[i][0]),pc(G.mk[i][1])]));
tbl('#t-roll',['After','The rule','Nifty 500'],['One year','Three years','Five years'].map((t,i)=>[t+`<br><small>of ${G.loss[i][2]} starts</small>`,String(G.loss[i][0]),String(G.loss[i][1])]));
tbl('#t-meas',['June 1999 to '+monL(F.last),'The rule','Nifty 500'],[['How much it swings in a year',1],['Average return divided by swing; no interest taken off',2],['The same, by the swings downward only (Sortino, target 0)',2],['How far it moves when the Nifty 500 moves 1% (beta)',2],['Middle depth below the high',1],['Average depth below the high',1],['Weeks of 100 at 20% or more below the high',0]].map(([t,k],i)=>[t,...G.meas[i].map((v,c)=>i===3&&c?'1':k===1?v.toFixed(1)+'%':v.toFixed(k))]))}

/* ============ the starts: months of waiting, up the rule, down the index ============ */
const START0=D.starts,KNOWN=START0.findIndex(r=>r[0]>RJ.st.known);
function theStart(){const S=START0.map((r,i)=>[r[0],G.wait[i],r[1]]),st=G.st;
tf('#c-start',{n:S.length,day:i=>mEnd(S[i][0]),at:d=>{const i=S.findIndex(r=>r[0]===d.slice(0,7));return i<0?S.length-1:i},read:'Choose the month of the start',label:'For each start month from June 1999: months until the sum stood above its beginning for good. Upwards the rule, downwards the Nifty 500',
  tip:i=>{const r=S[i],k=i<KNOWN,m=v=>v?v+(v===1?' month':' months'):'never';return{h:'Start at the end of '+mon(r[0]),r:k?[[OR,m(r[1]),'below its start','bx'],[BL,m(r[2]),'in the Nifty 500','bx']]:[['','not known yet','too short a time since then']]}},rest:(r=>({h:'Start at the end of '+mon(r[0]),r:[[OR,r[1]+' months','below its start','bx'],[BL,r[2]?r[2]+(r[2]===1?' month':' months'):'never','in the Nifty 500','bx']]}))(S.find(r=>r[0]===st.lw[0])),
  how:'one stroke is one start month. Up: how long the rule stood below its start; down, the Nifty 500.',
  table:{head:['Start at the end of','The rule, months','Nifty 500, months'],rows:S.slice(0,KNOWN).filter(r=>r[1]>12||r[2]>12).map(r=>[mon(r[0]),String(r[1]),String(r[2])])},
  draw(w,g){const p=w<NAR,x0=g+(p?0:74),x1=w-g,cw=(x1-x0)/S.length,u=(p?124:158)/Math.max(80,st.long[1]+4,st.long[0]+4),m=62*u+12,xc=i=>x0+cw*(i+.5);let s='';
    s+=R(xc(KNOWN),m-60*u,x1-xc(KNOWN),136*u,'url(#hat)','opacity=".7"');
    let z='';[24,48].forEach(v=>{s+=H(x0,x1,m-v*u)+H(x0,x1,m+v*u);z+=(p?T(x1,m-v*u+5,v+(v===24?' months':''),'n','end',hal(5)):T(x0-8,m-v*u+5,v+' months','','end')+T(x0-8,m+v*u+5,v+' months','','end'))});
    const a=[],b=[];S.slice(0,KNOWN).forEach((r,i)=>{if(r[1])a.push(`M${xc(i).toFixed(1)} ${m-1}V${(m-r[1]*u).toFixed(1)}`);if(r[2])b.push(`M${xc(i).toFixed(1)} ${m+1}V${(m+r[2]*u).toFixed(1)}`)});
    s+=`<path d="${b.join('')}" style="stroke:var(--mkt);stroke-width:${(cw*.78).toFixed(2)}"/><path d="${a.join('')}" style="stroke:var(--yours);stroke-width:${(cw*.78).toFixed(2)}"/>`+H(x0,x1,m,'base')+z;
    const q=k=>S.findIndex(r=>r[0]===st.lw[k]);s+='<g class="note">'+T(xc(q(0))+(p?8:12),m-st.long[0]*u+5,st.long[0]+(p?', start ':' months: a start in ')+(p?mon:monL)(st.lw[0]),'st','start',hal())+T(xc(q(1))+(p?10:14),m+st.long[1]*u,st.long[1]+(p?', start ':' months in the index: a start in ')+(p?mon:monL)(st.lw[1]),'st','start',hal())+'</g>'+T(x1,m-60*u-4,'not known yet','','end');
    for(let y=2000;y<=LASTY;y+=p?10:5)s+=T(xc((y-1999)*12-6),m+80*u+19,y,'','middle');
    return{h:m+80*u+26,svg:s+'<g class="cur"></g>',x:xc,top:m-60*u,bot:m+78*u,cur:i=>VL(xc(i),m-60*u,m+78*u)}}})}
let goStart=null;
{const sy=$('#sy'),sm=$('#sm');for(let y=1999;y<=LASTY;y++)sy.append(new Option(y,y));MON.forEach((m,i)=>sm.append(new Option(m,i+1)));sy.value=2000;sm.value=2;
const go=()=>{const k=sy.value+'-'+String(sm.value).padStart(2,'0'),i=START0.findIndex(q=>q[0]===k),e=$('#istart');if(i<0){e.textContent=`The test runs from June 1999 to ${monL(START0.at(-1)[0])}.`;return}const w1=G.wait[i],w2=START0[i][1],f5=G.five[i];
  const m=v=>v?`<b>${v} ${v===1?'month':'months'}</b> later`:null;
  e.innerHTML=i<KNOWN?`${w1?`would have been below its start until ${m(w1)}`:'would never have been below its start at a month’s end'}; in the Nifty 500 ${w2?'until '+m(w2):'never'}.${f5[0]!=null?` Five years on: ${pc(f5[0])} a year, the Nifty 500 ${pc(f5[1])}.`:''}`:'is too short a time ago: not known yet.'};
sy.onchange=sm.onchange=go;goStart=go}
function theRoll(){const Z={ends:D.roll.ends,n500:D.roll.n500,rule:G.roll1},n=Z.ends.length;tf('#c-roll',{n,day:i=>mEnd(Z.ends[i]),at:d=>{const i=Z.ends.indexOf(d.slice(0,7));return i<0?0:i},read:'Read the last twelve months at each month’s end',label:'Change over the last twelve months, read at each month’s end since June 2000: rule and Nifty 500',tip:i=>({h:'Twelve months to '+mon(Z.ends[i]),r:[[OR,pc(Z.rule[i]),'the rule','dash'],[BL,pc(Z.n500[i]),'Nifty 500','thin']]}),how:'above the line a holder of twelve months had gained, below it lost.',
  draw(w,g){const p=w<NAR,x0=g+(p?0:44),x1=w-g,X=i=>x0+(x1-x0)*i/(n-1),Y=lin(Math.max(170,...Z.rule,...Z.n500),Math.min(-65,...Z.rule),8,220);let s='';[150,100,50,0,-50].forEach(v=>s+=H(x0,x1,Y(v),v?'grid':'base')+(p?(v?T(x1,Y(v)-4,neg(v,0),'','end',hal()):''):T(x0-8,Y(v)+5,neg(v,0),'','end')));Z.ends.forEach((e,i)=>{if(e.endsWith('-01')&&+e.slice(0,4)%(p?10:5)===0)s+=T(X(i),240,e.slice(0,4),'','middle')});
    return{h:246,svg:s+solid(Z.n500.map((v,i)=>[X(i),Y(v)]),'style="stroke-width:1.5"')+dashed(Z.rule.map((v,i)=>[X(i),Y(v)])).replace('class="orange"','class="orange" style="stroke-width:2.25"')+'<g class="cur"></g>',x:X,top:8,bot:222,cur:i=>VL(X(i),8,222)+tip(X(i),Y(Z.n500[i]),BL)+tip(X(i),Y(Z.rule[i]),OR)}}})}
function theByStart(){const B=G.by_start;frame($('#c-bystart'),{n:B.length,read:'Read the start years',label:'Lead of the rule on the Nifty 500 to '+monL(F.last)+' in points a year, average of the starts of each year',tip:i=>({h:'Starts of '+B[i][0],r:[[INK,Math.abs(B[i][1])<.05?'level':f1(Math.abs(B[i][1]))+' points',Math.abs(B[i][1])<.05?'':'a year '+(B[i][1]>0?'ahead':'behind')+', on average','bx']]}),how:'points a year between the rule and the Nifty 500, from a start in that year to '+monL(F.last)+', on average. The latest starts are short.'+(B.some(b=>b[1]<0)?' Under the line: behind.':''),
  draw(w,g){const x0=g,x1=w-g,cw=(x1-x0)/B.length,Y=lin(18,Math.min(0,...B.map(b=>b[1]))-.5,10,130),xc=i=>x0+cw*(i+.5);let s=H(x0,x1,Y(0),'base');B.forEach(([y,v],i)=>s+=R(xc(i)-cw*.36,Math.min(Y(0),Y(v)),cw*.72,Math.max(1.5,Math.abs(Y(v)-Y(0))),I2)+(y%5===0?T(xc(i),152,y,'','middle'):''));return{h:158,svg:s+'<g class="cur"></g>',x:xc,top:8,bot:134,cur:i=>`<rect x="${x0+cw*i}" y="6" width="${cw}" height="130" style="fill:none;stroke:var(--ink);stroke-width:1.5"/>`}}})}

/* ============ luck: a hundred dots a row, the luckiest ringed ============ */
{const K=[D.luck.none,D.luck.filters,D.luck.sales],nm=['Random shares of the list','Random shares that pass the same filters','The rule’s purchases, sold at random'],ns=['Random shares of the list','Random, same filters','Our purchases, sold at random'],R0=RJ.pairs[0][0],N0=RJ.pairs[0][1];
const Q=K.map(k=>{const c=[];k.counts.forEach((v,i)=>{for(let j=0;j<v;j++)c.push(i)});return Array.from({length:100},(_,j)=>c[Math.floor((j+.5)/100*c.length)])});
frame($('#c-luck'),{n:3,near:true,read:'Read the three clouds',label:'Three clouds of random tries: '+K.map((k,i)=>nm[i]+', usually '+k.middle+', the luckiest '+k.best).join('; ')+'; the rule '+R0+'; Nifty 500 '+N0,rest:{h:'% a year since July 1999',r:[[OR,f1(R0)+'%','the rule','dash'],[INK,f1(K[1].best)+'%','luckiest, same filters','sq'],[BL,f1(N0)+'%','Nifty 500','thin']]},
  tip:i=>({h:nm[i]+', '+K[i].tries.toLocaleString('en-IN')+' tries',r:[[I2,f1(K[i].middle)+'%','usually','sq'],[INK,f1(K[i].best)+'%','the luckiest','sq'],[OR,K[i].ahead_of_the_rules?K[i].ahead_of_the_rules+' of '+K[i].tries:'none','did better','dash']]}),
  how:`each dot stands for one try in a hundred, by what it made a year. Ringed: the luckiest. Third row: ${K[2].ahead_of_the_rules||'none'} of ${K[2].tries} did better than the rule, usually ${f1(K[2].middle)}%.<span class="slim"> ${K[0].tries.toLocaleString('en-IN')}, ${K[1].tries.toLocaleString('en-IN')} and ${K[2].tries} tries.</span>`,
  table:{head:['% a year since July 1999','Worst','Usual','Luckiest'],rows:K.map((k,i)=>[nm[i],f1(k.worst),f1(k.middle),f1(k.best)])},
  draw(w,m){const p=w<NAR,x0=m+4,x1=w-m-4,lo=6,hi=30,X=lin(lo,hi,x0,x1),bin=X(.5)-X(0),r=p?Math.min(bin/2-.3,3.3):bin/4-.3,two=!p,top=32,most=Math.max(...Q.map(q=>Math.max(...Object.values(q.reduce((n,v)=>(n[v]=(n[v]||0)+1,n),{}))))),rows=Math.max(p?96:112,30+Math.ceil(most/(two?2:1))*r*2),h=top+rows*3+26;let s='';
    for(let v=10;v<=30;v+=5)s+=VL(X(v),top,top+rows*3,'stroke:var(--hair);stroke-width:1')+T(X(v),h-6,v+'%','',v===30?'end':'middle');
    s+=VL(X(N0),top-6,top+rows*3,'stroke:var(--mkt);stroke-width:2.25')+T(X(N0),top-12,'Nifty 500 '+f1(N0)+'%','bm','middle')+VL(X(R0),top-6,top+rows*3,'stroke:var(--yours);stroke-width:4;stroke-dasharray:9 4')+T(p?x1:X(R0),top-12,'the rule '+f1(R0)+'%','oy',p?'end':'middle');
    K.forEach((k,i)=>{const b=top+rows*(i+1)-6,n={};s+=H(x0,x1,b,'grid');Q[i].forEach(q=>{const c=n[q]=(n[q]||0)+1,cx=X(k.start+q*k.step+.25)+(two?(c%2?-1:1)*(r+.2):0),lv=two?Math.floor((c-1)/2):c-1;s+=`<circle cx="${cx.toFixed(1)}" cy="${(b-r-1-lv*r*2).toFixed(1)}" r="${(r*.86).toFixed(1)}" style="fill:var(--ink2)"/>`});
      s+=`<circle cx="${X(k.best).toFixed(1)}" cy="${(b-r-2).toFixed(1)}" r="${Math.max(r,4)+1}" style="fill:none;stroke:var(--ink);stroke-width:2.25"/>`+T(i===2?X(R0)+8:X(k.best),b-r*2-10,(p||i===2?'':'luckiest ')+f1(k.best)+'%','st',i===2?'start':'middle',hal())+T(x0,b-rows+22,(p?ns:nm)[i],'st','start',hal())+(p?'':T(x0,b-rows+40,k.tries.toLocaleString('en-IN')+' tries','','start',hal()))});
    return{h,svg:s+'<g class="cur"></g>',pts:K.map((k,i)=>[X(k.middle),top+rows*(i+.6)]),top,bot:top+rows*3,x:()=>0,cur:i=>`<rect x="${x0-2}" y="${top+rows*i+3}" width="${x1-x0+4}" height="${rows-5}" rx="3" style="fill:none;stroke:var(--ink);stroke-width:1.5"/>`}}})}

/* ============ orders ============ */
{const O=D.ord.filter(r=>r[4]!=null&&r[0]!==F.last.slice(0,7));
tf('#c-ord',{n:O.length,day:i=>mEnd(O[i][0]),at:d=>{const i=O.findIndex(r=>r[0]===d.slice(0,7));return i<0?(d>String(LASTY)?O.length-1:0):i},read:'Read the months one by one',label:'Orders in each month since July 1999, and below it how much the rule lost in that month; the months with 20 orders or more are strong',
  tip:i=>({h:monL(O[i][0]),r:[[INK,O[i][1]+(O[i][1]===1?' order':' orders'),P()?'at its end':'at the month’s end','bx'],[OR,pc(O[i][4]),'the rule','dash'],[BL,pc(O[i][5]),'Nifty 500','thin']]}),
  how:'above, orders at the month’s end; below, what the rule had lost in that month. Strong: 20 orders or more. Not counted: bringing back to equal parts, twice a year, up to '+J.even+' orders more a year.',
  draw(w,g){const p=w<NAR,x0=g+(p?0:66),x1=w-g,cw=(x1-x0)/O.length,xc=i=>x0+cw*(i+.5),u=(p?96:124)/30,m=32*u+14,q=(p?96:112)/30;let a='',b='',c='',d='',s='',z='';
    O.forEach((r,i)=>{const X=xc(i).toFixed(1),busy=r[1]>=20,t=`M${X} ${m-1}V${(m-1-r[1]*u).toFixed(1)}`;busy?a+=t:b+=t;if(r[4]<0){const l=`M${X} ${m+20}V${(m+20-r[4]*q).toFixed(1)}`;busy?c+=l:d+=l}});
    [10,20,30].forEach(v=>{s+=H(x0,x1,m-v*u);z+=p?T(x0,m-v*u-3,v+(v===30?' orders':''),'','start',hal()):T(x0-10,m-v*u+5,v+' orders','','end')});[-10,-20].forEach(v=>{s+=H(x0,x1,m+20-v*q);z+=p?T(x0,m+20-v*q-3,neg(v,0),'','start',hal()):T(x0-10,m+20-v*q+5,neg(v,0),'','end')});
    const L=(k,o,col,f=.8)=>`<path d="${k}" style="stroke:${col};stroke-width:${(cw*f).toFixed(2)};stroke-opacity:${o}"/>`;
    s+=L(b,.54,INK)+L(d,.92,OR,.7)+L(a,1,INK,1.25)+L(c,1,'var(--yours-t)',1.5)+H(x0,x1,m,'base')+H(x0,x1,m+20,'base')+z;for(let y=2000;y<=LASTY;y+=p?10:5)s+=T(xc((y-1999)*12-6),m+15,y,'','middle');
    const [tm,tn,tv]=J.ord.top,j=O.findIndex(r=>r[0]===tm);if(j>-1)s+='<g class="note">'+T(xc(j)-6,m-tn*u-3,p?mon(tm):monL(tm)+': '+tn+' orders, '+neg(tv),'n','end',hal())+'</g>';
    return{h:m+20+30*q,svg:s+'<g class="cur"></g>',x:xc,top:m-31*u,bot:m+20+29*q,cur:i=>VL(xc(i),m-31*u,m+20+29*q)}}})}
{const B=J.ord.stair.map(([a,z,v,n])=>[z>=99?a+' and more':a+' to '+z,v,n]),vs=B.map(b=>b[1]),late=J.ord.late,few=late<10;
frame($('#c-stair'),{label:'Average month of the rule by number of orders at its end: '+B.map(b=>b[0]+' orders '+pc(b[1])).join(', '),cap:`orders at the month’s end, and the average change in that month. ${few?`Only ${num(late)} of the ${J.ord.busy} busiest lie after March 2013: too few for a figure of their own.`:''}`,
  draw(w,g){const p=w<440,x0=g,x1=w-g,cw=(x1-x0)/5,Y=lin(Math.max(1,...vs)+1,Math.min(-1,...vs)-1.3,20,240),[st,df]=stripe();let s=df;
    B.forEach(([t,v,n],i)=>{const x=x0+cw*i+4,b=cw-8,y=Math.min(Y(0),Y(v)),h=Math.abs(Y(v)-Y(0));s+=R(x,y,b,h,st,'rx="2"')+T(x+b/2,v>0?y-7:y+h+19,pc(v),'v','middle')+T(x+b/2,v>0?Y(0)+19:Y(0)-22,p&&i===4?'20 +':t,'n','middle')+T(x+b/2,v>0?Y(0)+36:Y(0)-6,n+(p?'':' months'),'','middle')});
    return{h:272,svg:s+H(x0,x1,Y(0),'base')}}})}
frame($('#c-cost'),{label:'A year since 2010 before tax if a sale and its purchase together cost 0.1%, 0.3%, 0.5% or 1.0%',draw(w,g){const C=D.costs.map(c=>[c.cost_from_2010_pct,0,0,c.since_2010]),lw=w<440?104:150,X=lin(0,Math.max(...C.map(c=>c[3]))+2,g+lw,w-g-56),[st,df]=stripe();let s=df;C.forEach((r,i)=>{const y=6+i*40,on=r[0]===.3;s+=T(g,y+18,f1(r[0])+'%'+(on?', the test':''),on?'st':'n')+R(X(0),y,X(r[3])-X(0),26,st,`rx="2"`)+T(X(r[3])+8,y+19,un(r[3]),'v')});return{h:6+C.length*40,svg:s}}});
/* tax: what is left, and what went */
function theTax(){const X3=OLD?RJ:RO,x=[['The rule',me(),G.pairs[0][0],G.tax],['The other set',1-me(),X3.pairs[0][0],X3.tax],['Nifty 500',2,G.pairs[0][1],F.ixtax[0]]];
frame($('#c-tax'),{label:'% a year since July 1999 before and after tax: '+x.map(([t,k,b,a])=>t+' '+b+' and '+a).join('; '),how:'% a year since July 1999. Filled, and in bold: what would have been left after tax. The open part: what tax took from the figure before tax.',
  draw(w,g){const p=w<440,lw=p?0:150,X=lin(0,Math.max(28,...x.map(q=>q[2]+1)),g+lw,w-g-(p?104:112)),[st,df]=stripe(),rh=p?70:60;let s=df;x.forEach(([t,k,b,a],i)=>{const y=i*rh+(p?40:22),c=k===2?BL:st,nm=k===2?t:t+(p?', '+SH[k]:'');s+=p?T(g,y-24,nm,'st'):T(g,y+12,t,'st')+(k===2?'':T(g,y+29,SH[k]));s+=R(X(0),y,X(a)-X(0),24,c,'rx="2"')+`<rect x="${X(a)}" y="${y+.75}" width="${Math.max(0,X(b)-X(a))}" height="22.5" style="fill:none;stroke:${k===2?BL:OR};stroke-width:1.5;stroke-dasharray:4 3"/>`+VL(X(a),y-3,y+24,'stroke:var(--ink);stroke-width:1.5')+T(X(a),y-6,f1(a)+'%','v','end')+T(X(b)+7,y+17,f1(b)+'% before')});return{h:3*rh+(p?4:-6),svg:s}}})}
pairs('#c-m30',[['Since August 2020','',...F.m30[0]],['The last three years','to '+monL(F.last),...F.m30[1]]],{max:20,un:1,lw:170,c1:I2,t1:'st',label:'% a year: Nifty 200 Momentum 30 and Nifty 500, since August 2020 and in the last three years',how:'% a year. Grey: NSE’s Nifty 200 Momentum 30. Blue: the Nifty 500.'});
pairs('#c-yard',[['With dividends, on both sides'],['Since the end of 2009','% a year',...J.div[0]],['Since the end of 2002','% a year',...J.div[1]],['Against all shares of the list, held equally (blue)'],['Since July 1999','% a year',RJ.pairs[0][0],F.eq[0]],['Since the end of 2009','% a year',J.fresh[1],F.eq[1]]],{max:36,un:1,lw:190,label:'Other yardsticks: with dividends since 2010 and since 2003; the whole list held equally',how:'orange the rule, blue what it is set against.'});
frame($('#c-lock'),{label:'Eight real cases of a share closed at its limit: trading days waited',how:'one square is one trading day of waiting. At the right: what the whole purchase made.',
  draw(w,g){const NMS=t=>t.replace('The State Trading Corporation of India',w<620?'State Trading':'State Trading Corp. of India'),p=w<620,lw=p?0:230,rh=p?52:42,q=Math.min(10,(w-2*g-lw-(p?26:96))/46);let s='';D.case.forEach((r,i)=>{const y=i*rh+6,when=mon(r[0]==='sale'?r[3]:r[2]);s+=p?T(g,y+12,`<tspan style="fill:var(--ink);font-weight:600">${NMS(r[1])}</tspan> ${r[0]}, ${when}`)+T(w-g,y+12,pc(r[5]),'st','end'):T(g,y+13,NMS(r[1]),'st')+T(g,y+30,r[0]+', '+when)+T(w-g,y+22,pc(r[5]),'st','end');
    for(let k=0;k<r[4];k++)s+=R(g+lw+k*q,y+(p?19:9),q-1.6,15,OR);s+=T(g+lw+r[4]*q+6,y+(p?32:22),r[4],'n')});return{h:8*rh+4,svg:s}}});

/* ============ the purchases: one stroke each, by own result or by what each gave the list ============ */
const RU=['still held','sold past place 90','sold 20% under its high','sold by place and high','sold below both averages','it left the Nifty 500'],RUL=['still held','past place 90','20% below its high','past place 90 and 20% below its high','below both averages, of 200 and 50 days','left the Nifty 500'];
const SOLD=D.buys.filter(b=>b[2]),HELDB=D.buys.filter(b=>!b[2]);let byBook=0;
function theBuys(){const key=byBook?7:3,A=[...SOLD.slice().sort((a,b)=>a[key]-b[key]),...HELDB.slice().sort((a,b)=>a[key]-b[key])],n=SOLD.length,g1=v=>Math.log10(1+v/100);
frame($('#c-buys'),{n:A.length,read:'Read the purchases from the least to the most',label:n+' purchases, one stroke each, '+(byBook?'by the points each gave the whole book':'from the worst to the best result')+'; the 20 still held set apart',
  rest:(b=>({h:D.names[b[0]]+', bought at place '+b[4],r:[[OR,big(b[3]),mon(b[1])+' to '+mon(b[2]),'bx'],['',pm(b[7])+' points','for the list'],['',RU[b[5]],'']]}))(A[n-1]),
  tip:i=>{const b=A[i];return{h:D.names[b[0]]+', bought at place '+b[4],r:[[OR,big(b[3]),mon(b[1])+' to '+(b[2]?mon(b[2]):'now'),'bx'],['',pm(b[7])+' points','for the list'],['',RU[b[5]],'']]}},
  how:byBook?'one stroke is one purchase, by the points it gave the whole book. Most gave next to nothing; a few on the right tower. Apart, at the right: the 20 still held.':'one stroke is one purchase, worst to best, before costs and tax. Apart: the 20 still held.',
  draw(w,g){const p=w<NAR,x0=g+(p?0:74),x1=w-g,gap=p?10:24,hw=p?24:54,xm=x1-gap-hw,h=p?300:350,Y=byBook?lin(38,-6,16,h):(y=>v=>y(g1(v)))(lin(1.75,-1.02,16,h)),xc=i=>i<n?x0+(xm-x0)*(i+.5)/n:x1-hw+hw*(i-n+.5)/HELDB.length;let s='',z='';
    (byBook?[[0,'nothing'],[10,'10 points'],[20,'20 points'],[30,'30 points']]:[[-75,'−75%'],[-50,'−50%'],[0,'price paid'],[100,'doubled'],[900,'10 times'],[4900,'50 times']]).forEach(([v,t])=>{s+=H(x0,x1,Y(v),v?'grid':'base');z+=p?(v?T(x0,Y(v)-4,t,'','start',hal(v<0?8:4)):''):T(x0-10,Y(v)+5,t,'','end')});
    const ten=n-Math.round(n/10);s+=R(xc(ten),16,xm-xc(ten),h-16,OR,'fill-opacity=".13"');
    const st=(a,k)=>a.map((b,i)=>`M${xc(i+k).toFixed(2)} ${Y(0).toFixed(1)}V${Y(b[key]).toFixed(1)}`).join('');
    s+=`<path d="${st(A.slice(0,n),0)}" style="stroke:var(--yours);stroke-width:${Math.max(.6,(xm-x0)/n*.85).toFixed(2)}"/><path d="${st(A.slice(n),n)}" style="stroke:var(--ink2);stroke-width:${(hw/20*.6).toFixed(2)}"/>`+T(x1,h+19,p?'held':'still held','','end')+T(x0,h+19,`worst: ${D.names[A[0][0]]}, ${byBook?Math.round(A[0][7]*10)/10+' points':big(A[0][3])}`.replace('-','−'),'n')+z;
    s+='<g class="note">';const last=A[n-1];if(byBook)s+=T(xc(ten)-8,Y(12),'the best tenth gave '+J.buys.tenth+' of 100','n','end',hal())+T(xc(ten)-8,Y(12)+18,p?'points':'points of all it gained','n','end',hal())+T(xm-4,Y(last[7])+5,D.names[last[0]]+': '+Math.round(last[7])+' points','st','end',hal());
    else{const mid=xc(A.findIndex(b=>b[3]>=0)),won=Math.round(J.buys.won/n*100);s+=VL(mid,Y(0)-48,Y(0)+8)+T(mid-7,Y(0)-34,(100-won)+(p?' no gain':' of 100 did not gain'),'n','end')+T(mid+7,Y(0)-34,won+(p?' of 100 gained':' of 100 gained'),'n')+T(xm-4,Y(3200),D.names[last[0]],'st','end')+(p?'':T(xc(ten)-8,Y(900)-8,'the best tenth','n','end'))}
    return{h:h+26,svg:s+'</g><g class="cur"></g>',x:i=>x0+(x1-x0)*(i+.5)/A.length,top:16,bot:h,cur:i=>VL(xc(i),16,h)+tip(xc(i),Y(A[i][key]),INK)}}})}
$('#bch').addEventListener('change',e=>{byBook=+e.target.value;change(theBuys,byBook?'Now ordered by what each gave the list':'Now ordered by its own result')});
/* the table: newest first, the sales most wrong or most right in the month after, or a search */
{let mode='all';const narrow=matchMedia('(max-width:63.99em)'),wr=SOLD.filter(b=>b[9]!=null&&b[10]!=null).sort((a,b)=>(b[9]-b[10])-(a[9]-a[10])),all=D.buys.slice().sort((a,b)=>a[1]<b[1]?1:-1);
const go=()=>{const q=$('#pf').value.trim().toLowerCase(),src=mode==='all'?all:mode==='wrong'?wr:wr.slice().reverse(),r=q?src.filter(b=>D.names[b[0]].toLowerCase().includes(q)):src,m=mode!=='all',cut=r.slice(0,q?80:m?10:20);
  $('#pn').textContent=q?`${r.length} ${r.length===1?'purchase':'purchases'} found${r.length>80?', the first 80 shown':''}.`:m?`The ten sales after which, within a month, the share sold did ${mode==='wrong'?'most better':'most worse'} than the ones bought in its place. Single cases show how far a sale can go wrong or right, not how often.`:'The 20 newest. Type a name for the others; the file holds all of them.';
  /* the phone shows first what one asks first: the share, why it was sold, its result; the rest by a swipe. The sales most wrong and most right show all they have on every screen: what is no figure stands under the name */
  const inst=b=>and(b[11].slice(0,2).map(i=>D.names[i]))+(b[11].length>2?' and '+(b[11].length-2)+' more':''),slim=narrow.matches,own=['Its own result',b=>big(b[3])],C=m?[...(slim?[]:[['Bought',b=>mon(b[1])],['Sold',b=>mon(b[2])],own]),['A month later it made',b=>big(b[9])],['Bought instead made',b=>big(b[10])],...(slim?[]:[['Bought instead',inst]])]:[['Bought',b=>mon(b[1])],['Sold',b=>b[2]?mon(b[2]):'held'],['Place',b=>b[4]],own,['Points for the list',b=>pm(b[7])],['Days held',b=>b[8]],...(P()?[]:[['Closed because',b=>cap(RUL[b[5]])]])],K=P()&&!m?[3,0,1,2,4,5].map(i=>C[i]):C,
    nm=b=>`<th scope="row">${D.names[b[0]]}${m||P()?`<small>${cap(RUL[b[5]])}</small>`:''}${m&&slim?`<small>${mon(b[1])} to ${mon(b[2])}, its own result ${big(b[3])}</small><small>Bought instead: ${inst(b)}</small>`:''}</th>`;
  $('#t-all').className='num'+(m?' why':'');$('#t-all').innerHTML='<thead><tr><th scope="col">Share</th>'+K.map(c=>`<th scope="col">${c[0]}</th>`).join('')+'</tr></thead><tbody>'+cut.map(b=>'<tr>'+nm(b)+K.map(c=>`<td>${c[1](b)}</td>`).join('')+'</tr>').join('')+'</tbody>'};phone.addEventListener('change',()=>go());narrow.addEventListener('change',()=>go());
$('#pf').addEventListener('input',go);$('#pch').addEventListener('change',e=>{mode=e.target.value;go()});go()}
/* groups of purchases */
{const GN=[['rule_that_sold','Rule that sold',{'below 90th place':'Past place 90','20% below high':'20% under its high','both':'Both of these at once','below 200-day':'Below both averages, of 200 and 50 days','left the list':'Left the Nifty 500'}],['place','Place',{}],['size','Size',{'largest 100':'Largest 100','next 150':'Next 150','rest':'The other 250'}],['sector','Sector',SECN],['distance_from_52_week_high','From its high',{}]];
$('#gch').insertAdjacentHTML('beforeend',GN.map((g,i)=>`<label><input type="radio" name="grp" value="${i}"${i?'':' checked'}><span>${g[1]}</span></label>`).join(''));
const show=i=>{const[k,,m]=GN[i];$('#t-groups').innerHTML=`<div class="gbar h"><span>of the purchases sold again</span><span class="t" style="background:none"></span><span>won, of 100</span><span>the middle one</span></div>`+D.groups[k].map(r=>`<div class="gbar"><span>${m[r[0]]||cap(r[0])} <small>${r[1]}</small></span><span class="t"><i style="inline-size:${r[2]}%"></i></span><span>${r[2]}</span><span>${pc(r[3])}</span></div>`).join('')};show(0);
$('#gch').addEventListener('change',e=>show(+e.target.value))}
/* after a sale, with the band of chance */
frame($('#c-sell'),{label:'Three months after a sale: the shares sold, the shares bought instead, the Nifty 500, in two halves; and the difference with what chance alone can make',how:'change in the three months after a sale. The last line: bought instead minus sold; the pale band is what chance alone can make'+(t=>t===D.sell.length?', and the mark lies inside it both times.':t?', and the mark lies inside it once.':', and the mark lies outside it both times.')(D.sell.filter(r=>Math.abs(r[5])<=r[6]).length),
  draw(w,g){const p=w<440,lw=p?112:176,X=lin(0,8,g+lw,w-g-50),[st,df]=stripe();let s=df,y=4;D.sell.forEach(r=>{s+=T(g,y+14,r[0],'st')+T(w-g,y+14,r[1]+' sales','','end');y+=24;[['the shares sold','sold',r[2],I2],['the shares bought instead','bought instead',r[3],st],['Nifty 500','Nifty 500',r[4],BL]].forEach(([t,u,v,c])=>{s+=T(g,y+15,p?u:t,'n')+R(X(0),y+2,X(v)-X(0),16,c,'rx="2"')+T(X(v)+7,y+16,pc(v),'n');y+=23});
    const Z=lin(-4,4,g+lw,w-g-50),e=r[6];y+=6;s+=T(g,y+15,'difference','n')+R(Z(-e),y,Z(e)-Z(-e),20,'url(#hat)')+R(Z(-e),y,Z(e)-Z(-e),20,'var(--soft)')+VL(Z(0),y-3,y+23,'stroke:var(--ink2);stroke-width:1')+`<rect x="${Z(r[5])-3}" y="${y-3}" width="6" height="26" rx="2" style="fill:var(--ink);stroke:var(--bg);stroke-width:2"/>`+T(w-g,y+16,pm(r[5])+(p?'':' pt'),'n','end');y+=48});return{h:y-16,svg:s}}});
/* the list on a date */
{const ly=$('#ly'),lm=$('#lm');for(let y=LASTY;y>1998;y--)ly.append(new Option(y,y));MON.forEach((m,i)=>lm.append(new Option(m,i+1)));ly.value=LASTY;lm.value=+F.last.slice(5,7);let own=false;
const show=()=>{const k=ly.value+'-'+String(lm.value).padStart(2,'0'),r=D.lists.find(q=>q[0].startsWith(k));if(!r){$('#lhead').textContent=`The test runs from June 1999 to ${monL(F.last)}.`;$('#lst').innerHTML='';return}
  $('#lhead').innerHTML=`<b>${r[2].length} shares</b>${r[1]>=.5?', '+r[1].toFixed(0)+'% in cash':''}, with their part of the money`;$('#lst').innerHTML=r[2].map(x=>`<li><span>${D.names[x[0]]}</span><b>${f1(x[1])}%</b></li>`).join('')};ly.onchange=lm.onchange=()=>{own=true;show()};show();/* a day held at the top opens that month here, until a month is chosen here */onHold=d=>{if(own)return;const m=D.w[weekAt(d)].slice(0,7),r=D.lists.find(q=>q[0]>=d)||D.lists.at(-1);ly.value=+r[0].slice(0,4);lm.value=+r[0].slice(5,7);show()}}
/* what follows the choice at the top */
function whose(){say();theLine();theFall();sum();theYears();theMonths();theLead();theNear();theHalves();theCal();theTables();theStart();goStart();theRoll();theByStart();theBlocks();theTax();if(HELD)hold(HELD);else if($('#holdsay'))$('#holdsay').innerHTML=heldWords('2001-09-21')}
