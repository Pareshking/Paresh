/* ================= portfolio.js: the Portfolio page's own script. Figures: data.js (approved.json, unchanged). frame, trace, T, H, VL, tip: theme.js ================= */
const S=(k,n)=>FACTS[k][n];
/* the last close, the day it went live, the day of the widest gap: from the data, never typed */
const LIVE=S('P24','live_by_day'),END=LIVE.at(-1)[0],LIVE0=LIVE[0][0],ED=day(END),GAP=LIVE.reduce((a,r)=>r[1]-r[2]<a[1]-a[2]?r:a)[0],LISTDAY=S('P28','by_list').at(-1)[0];
/* a scale keeps the size it was drawn for and grows when the data need more */
const lo_=(v,...a)=>Math.min(v,...a.flat()),hi_=(v,...a)=>Math.max(v,...a.flat());
const YO='var(--yours)',MK='var(--mkt)',I2='var(--ink2)',HL=HALO(4),CUR='<g class="cur"></g>';
const NAME={JBCHEPHARM:'J.B. Chemicals & Pharmaceuticals',SAILIFE:'Sai Life Sciences',LAURUSLABS:'Laurus Labs',DIVISLAB:'Divi’s Laboratories',CUPID:'Cupid',ATHERENERG:'Ather Energy',SHREEJISPG:'Shreeji Shipping',SANSERA:'Sansera Engineering',SONACOMS:'Sona BLW',SKYGOLD:'Sky Gold',PGIL:'Pearl Global',WELSPUNLIV:'Welspun Living',THELEELA:'Leela Palaces',GLAND:'Gland Pharma',ANANDRATHI:'Anand Rathi',PVRINOX:'PVR Inox',ACUTAAS:'Acutaas Chemicals',GREAVESCOT:'Greaves Cotton',MBAPL:'Madhya Bharat Agro',UTLSOLAR:'Fujiyama Power',RUBICON:'Rubicon Research',QUESS:'Quess',CPPLUS:'Aditya Infotech',RRKABEL:'R R Kabel',HONASA:'Honasa',SGMART:'SG Mart',KOTAKBANK:'Kotak Mahindra Bank',DIACABS:'Diamond Power',ABDL:'Allied Blenders',HFCL:'HFCL',SYRMA:'Syrma SGS',SHYAMMETL:'Shyam Metalics',AETHER:'Aether Industries',AVALON:'Avalon Technologies',STLTECH:'Sterlite Technologies',SHILPAMED:'Shilpa Medicare',WELCORP:'Welspun Corp',E2E:'E2E Networks',SIGMAADV:'Sigma Advanced',EMIL:'Electronics Mart',BBOX:'Black Box'};
const nm=(s,c)=>NAME[s]||(c||s).replace(/ (Ltd\.?|LTD\.?|Limited)$/,'');
const SECT={'Automobile and Auto Components':'Automobiles','Fast Moving Consumer Goods':'Everyday goods','Media Entertainment & Publication':'Media','Telecommunication':'Telecom','Information Technology':'Technology','Realty':'Property','Oil Gas & Consumable Fuels':'Oil and gas','Capital Goods':'Capital goods','Financial Services':'Finance','Consumer Durables':'Household goods','Consumer Services':'Consumer services','Metals & Mining':'Metals and mining','Construction Materials':'Building materials'},sec=s=>SECT[s.replace(/,/g,'')]||s;
/* figures: the statistician's own rounding; a real minus */
const rnd=(v,p)=>(Math.round(Math.abs(v)*10**p+1e-6)/10**p).toFixed(p),sp=(v,p=1)=>v==null?NA:(+rnd(v,p)===0?'':v>0?'+':'\u2212')+rnd(v,p),inr=(v,p=0)=>'\u20B9'+v.toLocaleString('en-IN',{minimumFractionDigits:p,maximumFractionDigits:p}),mon=(s,y)=>MON[+s.slice(5,7)-1]+(y?' '+s.slice(0,4):''),M3=i=>MON[i].slice(0,3);
const NARROW='style="font-stretch:75%"';/* the narrowest phones: a word that must stay inside its frame */
const YS='style="font-size:15px;fill:var(--yours-t);font-weight:600"',BS='style="font-size:15px;fill:var(--mkt-t);font-weight:600"',NS15='style="font-size:15px;font-weight:600"';
const rim=(x,y,w,h)=>`<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${Math.max(1,w).toFixed(1)}" height="${Math.max(1,h).toFixed(1)}" rx="3" style="fill:none;stroke:var(--ink);stroke-width:1.5"/>`;
/* ---------- one set of signs. L live: full. A worked out for January to September: hatched. B the years before: open, its rim broken. who: y the list, m the market, i what else one compares with ---------- */
let pid=0;
const inks=()=>{const id='st'+(++pid),pt=(n,c)=>`<pattern id="${id}${n}" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="2.3" height="5" style="fill:${c}"/></pattern>`;
  return{defs:`<defs>${pt('y',YO)}${pt('m',MK)}${pt('i',I2)}</defs>`,b(x,y,w,h,who,k,o=''){w=Math.max(1,w);h=Math.max(1,h);const c={y:YO,m:MK,i:I2}[who],at=d=>`x="${(x+d).toFixed(1)}" y="${(y+d).toFixed(1)}" width="${Math.max(.6,w-2*d).toFixed(1)}" height="${Math.max(.6,h-2*d).toFixed(1)}" rx="${Math.min(w,h)>7?2:0}"`;
    return k==='L'?`<rect ${at(0)} style="fill:${who==='i'?'color-mix(in srgb,var(--ink2) 62%,var(--bg))':c};${o}"/>`:k==='A'?`<rect ${at(.6)} style="fill:url(#${id}${who});stroke:${c};stroke-width:1.2"/>`:`<rect ${at(.7)} style="fill:none;stroke:${c};stroke-width:${w<7?1.2:1.6};stroke-dasharray:${w<7?'2.6 1.6':w<14?'3.4 2':'5 3'}"/>`}}};
const KEY={L:'ful',A:'hat',B:'hol'},KIND={L:'live',A:'worked out',B:'worked out'};
const fr=(id,o)=>{const h=$('#'+id);if(h)frame(h,o)};
/* a chart whose reading rests elsewhere than at its first point starts its arrow keys there */
const from=(id,i)=>{const r=$('#'+id+' input[type=range]');if(r)r.value=i};

/* ================= the strip: every month since November 2021, points ahead of or behind the Nifty Total Market ================= */
const MB=S('P2','months_before').map(r=>({m:r[0],a:r[1],b:r[2],x:r[3],k:'B'})),MY=S('P2','months_2026').map(r=>({m:r[0],a:r[1],b:r[2],x:r[3],k:r[4]==='worked out'?'A':'L',run:/running/.test(r[4])}));
const SOFAR=MY.at(-1).a;/* the running month, before an example day adds one */
const IX='Nifty Total Market',OWN={small:'Nifty Microcap 250',n1000:IX};/* the index beside each list */
const YR=S('P3','years').filter(r=>r[0].length===4);
function strip(id,D,label,few){
  const n=D.length,first=few?59+Math.max(3,n)-n:0;
  fr(id,{n,near:true,read:'Read the strip month by month',label,
    tip:i=>{const o=D[i];return{h:M3(+o.m.slice(5)-1)+' '+o.m.slice(0,4)+(o.run?', '+(o.to||'to the '+ord(dt(END).getUTCDate())):'')+', '+KIND[o.k]+': '+(+pt(o.x)===0?'level':(few?'':pt(o.x)+' points ')+(o.x>0?'ahead':'behind')),r:[[YO,sg(o.a),o.k==='B'?'the rule':'the list',KEY[o.k]],[MK,sg(o.b),IX,'ful']]}},
    how:few?'one column is one month: orange, the list was ahead of its index; blue, behind.':'one column is one month: orange, the list was ahead of the Nifty Total Market by so many points; blue, behind. Under each year: the rule, then the index.',
    table:{head:['Month','The list'+(few?'':' or rule'),IX,...(few?[]:['Points ahead']),'Kind'],rows:D.map(o=>[mon(o.m,1),sg(o.a),sg(o.b),...(few?[]:[sp(o.x)]),KIND[o.k]]).reverse()},
    draw(w,g){const q=inks(),sm=w<760,L=sm?8:0,pad=sm?4:12,G=sm?6:14,nl=Math.max(3,few?n:D.filter(o=>o.k==='L').length),pl=sm?9:pad,P=(w-2*L-4*pad-2*pl-2*G)/(59+nl),a0=L,b0=a0+2*pad+50*P,c0=b0+G,d0=c0+2*pad+9*P,e0=d0+G,f0=w-L,pn=[[a0,b0],[c0,d0],[e0,f0]],X=i=>i<50?a0+pad+(i+.5)*P:i<59?c0+pad+(i-49.5)*P:e0+pl+(i-58.5)*P;
      const fun=w>=880?24:0,h0=sm?20:20,ph=sm?142:140,yr=few?(sm?22:28):(sm?58:28),top=fun,bot=top+h0+ph+yr,up=hi_(15.5,D.map(o=>o.x+.3)),y=v=>top+h0+ph*(up-v)/(up+hi_(14.5,D.map(o=>.3-o.x)));let s=q.defs;
      const wear=(k,t)=>k===0&&!few?`<g class="night">${t}</g>`:`<g>${t}</g>`;
      /* from each card its frame runs down to its own stretch of the strip */
      if(fun){const box=$('#'+id).getBoundingClientRect(),cs=['before','work','live'].map(c=>$('.card.'+c,$('#'+id).closest('.wrap')).getBoundingClientRect());
        cs.forEach((r,k)=>{const e=1,f=w/box.width,a=(r.left-box.left)*f,b=(r.right-box.left)*f,[c,d]=pn[k],A=`M${a+e} -1C${a+e} ${fun*.6} ${c+e} ${fun*.4} ${c+e} ${top+1}`,B=`${d-e} ${top+1}C${d-e} ${fun*.4} ${b-e} ${fun*.6} ${b-e} -1`;
          s+=k===0&&!few?wear(0,`<path class="panel" d="M${a} -1C${a} ${fun*.6} ${c} ${fun*.4} ${c} ${top+1}L${d} ${top+1}C${d} ${fun*.4} ${b} ${fun*.6} ${b} -1Z"/>`):`<path class="rimline${k===2?'':' d'}" d="${A}M${B}"/>`})}
      pn.forEach(([a,b],k)=>{const i0=[0,50,59][k],i1=[50,59,59+nl][k],W=b-a;let t='';
        if(k===0&&!few)t+=`<rect class="panel" x="${a.toFixed(1)}" y="${top}" width="${W.toFixed(1)}" height="${bot-top}"${fun?'':' rx="3"'}/>`;
        else t+=`<path class="rimline${k===2?'':' d'}" d="${fun?`M${a+1} ${top}V${bot-1}H${b-1}V${top}`:`M${a+1} ${top+1}V${bot-1}H${b-1}V${top+1}Z`}"/>`;
        if(few&&k<2){t+=k===0?T(a+14,top+h0+ph/2,`no figures ${sm?'':'for this list '}before ${n<3?'November':'October'} 2026`,'n'):'';s+=wear(k,t);return}
        if(k===0){const c=X(38)-P/2;t+=`<rect class="softbox" x="${c.toFixed(1)}" y="${top+(sm?22:h0-4)}" width="${(12*P).toFixed(1)}" height="${bot-top-(sm?24:h0-2)}"/>`}
        t+=H(a+(k?2:0),b-(k?2:0),y(0),'base');if(k===0)[10,-10].forEach(v=>t+=H(a,b,y(v)));
        for(let i=Math.max(i0,first);i<i1;i++){const o=D[i-first];if(o)t+=q.b(X(i)-P*.38,Math.min(y(0),y(o.x)),P*.76,Math.max(1.5,Math.abs(y(o.x)-y(0))),o.x>=0?'y':'m',o.k)}
        if(k===0){YR.forEach((r,j)=>{const x0=X(2+12*j)-P/2,c=x0+6*P,yy=top+h0+ph,bad=r[0]==='2025';if(j)t+=VL(x0,yy+2,bot-4,'stroke:var(--hair);stroke-width:1');
            t+=sm?T(c,yy+14,r[0],bad?'v':'n','middle','style="font-size:15px"')+T(c,yy+31,sg(r[1]),'y','middle')+T(c,yy+48,sg(r[2]),'b','middle'):T(x0+8,yy+19,r[0],bad?'v':'n')+T(x0+(bad?52:50),yy+19,sg(r[1]),'y')+T(x0+(bad?112:106),yy+19,sg(r[2]),'b')});
          t+=sm?VL(X(.5),y(-1),y(-11.4),'stroke:var(--ink2);stroke-width:1')+T(a+4,y(-14.4),'Nov, Dec 2021','n'):VL(X(2)-P/2,top+h0+ph+7,bot-4,'stroke:var(--hair);stroke-width:1')+T(a+8,top+h0+ph+3,'Nov, Dec')+T(a+8,top+h0+ph+19,'2021');
          t+=T(X(37.4),y(12.4),sm?w<350?'ahead of it':'ahead of the market':'above the line: ahead of the market','n','end')+T(X(sm?27:9),y(-12.8),sm?'behind it':'below the line: behind it','n')+(sm?T(a+6,top+15,'The years before, worked out','n'):'')+T(X(2)+2,y(10)-4,'+10','num')+T(X(sm?20:17),y(-10)-4,'\u221210','num')}
        if(k===1)t+=(sm?T((a+b)/2,top+15,'Jan\u2013Sep','n','middle',w<350?NARROW:''):'')+(sm?T((a+b)/2,top+h0+ph+18,'worked','','middle',w<350?NARROW:'')+T((a+b)/2,top+h0+ph+35,'out','','middle'):T((a+b)/2,top+h0+ph+19,'January to September','n','middle'));
        if(k===2)t+=sm?T((a+b)/2,top+15,'Live','v','middle',`style="font-size:14px"`):T((a+b)/2,top+h0+ph+19,'Oct\u2013'+M3(+D[n-1].m.slice(5)-1),'n','middle');
        s+=wear(k,t)});
      return{h:bot+2,svg:s+CUR,pts:D.map((o,i)=>[X(i+first),y(0)]),top,bot,cur:i=>wear(D[i].k==='B'?0:2,rim(X(i+first)-P/2-1,top+h0-4,P+2,ph+6))}}});
}

/* ================= 1. the 39 shares since 30 September, by name ================= */
function who(){
  const A=S('P4','shares_since_30_september'),G=[A.filter(r=>r[4]==='held'),A.filter(r=>r[4]==='gone')],F4=S('P4','figures'),TOT=G.map(L=>L.reduce((a,r)=>a+r[3],0)),nh=G[0].length,twice=new Set(S('P28','every_trade').filter(r=>r[3]&&r[3]>LIVE0).map(r=>r[1])),R=[...G[0],...G[1]],on=Object.fromEntries(S('P8','holdings').map(r=>[r[1],r[3]]));
  fr('c-who',{n:R.length,near:true,read:`Read the ${R.length} shares one by one`,rest:{h:`All ${R.length} together`,r:[[YO,sp(F4.together),'before costs','ful'],[null,sp(F4.costs),'costs'],[null,sp(F4.october),'October as recorded'],[null,sp(LIVE.at(-1)[1]-100),'(rounded)']]},
    label:'Points each share added to the list since 30 September. '+R.map(r=>`${nm(r[0],r[1])} ${sp(r[3],2)}`).join('; ')+'.',
    tip:i=>({h:nm(R[i][0],R[i][1])+(i<nh?(twice.has(R[i][0])?', bought again ':', bought ')+day(on[R[i][0]]):', sold since'),r:[[YO,sp(R[i][3],2),'points','ful'],[null,'',sec(R[i][2])]]}),
    how:'one bar is one share: points of the value on 30 September it added, or took. All live, before costs.',
    table:{head:['Share','Points','Sector','Now'],rows:R.map(r=>[nm(r[0],r[1]),sp(r[3],2),sec(r[2]),r[4]==='held'?'held':'sold'])},
    draw(w,g){const q=inks(),sm=w<560,rh=sm?18:20,head=34,pts=[];let s=q.defs;
      const col=(L,x0,W,y0,title,big)=>{const nw=sm?146:142,lab=38,lo=lo_(-1.25,R.map(r=>r[3])),hi=hi_(2.25,R.map(r=>r[3])),x=v=>x0+nw+lab*.72+(v-lo)/(hi-lo)*(W-nw-lab*1.62);
        s+=T(x0,y0+20,big,'v xl')+T(x0+big.length*12.6,y0+20,title,'n fig','start','style="font-size:15px"')+H(x0,x0+W,y0+head-5);
        L.forEach((r,i)=>{const y=y0+head+i*rh,v=r[3],z=Math.abs(v)<.005;s+=T(x0,y+rh*.72,nm(r[0],r[1]),'nm')+(z?'':q.b(Math.min(x(0),x(v)),y+3,Math.abs(x(v)-x(0)),rh-6.5,'y','L'))+T(v<0?x(v)-5:x(v)+5,y+rh*.72,z?'0':sp(v,2),'num n',v<0?'end':'start');pts.push([x0+W/2,y+rh/2,x0,W])});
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
        r.v.forEach((z,j)=>{const Y=y+hd+(sm?5:7.5)+j*(bh+3),a=x(Math.min(0,z[0])),len=Math.max(1.5,Math.abs(x(z[0])-x(0)));s+=q.b(a,Y,len,bh,z[1],z[1]==='m'?'L':r.k)+T(z[0]<0?a-6:a+len+6,Y+bh/2+5.5,f(z[0]),'num',z[0]<0?'end':'start',`style="font-size:15px;font-weight:600;fill:${COL[z[1]]}"`)});
        s+=VL(x(0),y+hd+3,y+rh-4,'stroke:var(--ink);stroke-width:1.5');if(r.note)s+=T(W,sm?y+17:y+rh-6,r.note,'','end');pos.push([y,rh]);y+=rh});
      const m=Math.max(1,g-6);return{h:y+3,svg:s+H(g,W,y,'grid')+CUR,top:0,bot:y,pts:pos.map(p=>[w/2,p[0]+p[1]/2]),cur:i=>rim(m,pos[i][0]+2,w-2*m,pos[i][1]-4)}}});
}
/* upright bars. rows [label, value, kind, who] */
function cols(id,o){
  const R=o.rows,n=R.length,C={y:'var(--yours-t)',m:'var(--mkt-t)',i:'var(--ink)'};
  fr(id,{n,near:true,rest:o.home==null?undefined:o.tip(o.home),tip:o.tip,read:o.read||'Read the bars one by one',label:o.label,how:o.how,cap:o.cap,table:o.table,
    draw(w,g){const q=inks(),sm=w<560,h=sm?(o.hs||220):(o.h||270),t=26,b=o.two?44:28,gap=o.gapAt==null?0:sm?12:24,cw=(w-2*g-gap)/n,bw=Math.min(o.bw||54,cw-(sm?4:10)),y=v=>t+(h-t-b)*(o.hi-v)/o.hi,X=i=>g+i*cw+(o.gapAt!=null&&i>=o.gapAt?gap:0);let s=q.defs;
      R.forEach((r,i)=>{s+=(r[4]==null?q.b(X(i)+(cw-bw)/2,y(r[1]),bw,y(0)-y(r[1]),r[3]||'y',r[2]):q.b(X(i)+(cw-bw)/2,y(r[1]),bw,y(r[4])-y(r[1])-1,'y',r[2],'opacity:var(--pale)')+q.b(X(i)+(cw-bw)/2,y(r[4]),bw,y(0)-y(r[4]),'y',r[2])+(y(0)-y(r[4])<21?'':T(X(i)+cw/2,y(r[4])+17,o.f(r[4]),'num','middle',`style="font-size:${sm&&n>8?14:15}px;font-weight:600;fill:var(--bg)"`)))+T(X(i)+cw/2,y(r[1])-7,o.f(r[1]),'num','middle',`style="font-size:${sm&&n>8?14:15}px;font-weight:600;fill:${C[r[3]||'y']}"`)+T(X(i)+cw/2,h-b+20,sm?(o.xs||(a=>a))(r[0]):r[0],'ax','middle')});
      s+=H(g,o.gapAt==null?w-g:X(o.gapAt-1)+cw,y(0),'base')+(o.gapAt==null?'':H(X(o.gapAt),w-g,y(0),'base'))+(o.two?T(g,h-4,'worked out')+T(w-g,h-4,'live','','end'):'');
      return{h,svg:s+CUR,top:0,bot:h,pts:R.map((r,i)=>[X(i)+cw/2,h/2]),cur:i=>rim(X(i)+1,4,cw-2,h-b+2)}}});
}
/* ---------- folds of the first part ---------- */
function few(){
  const A=S('P6','one_bar_a_share'),W=A.filter(r=>r[2]).sort((a,b)=>b[2]-a[2]).map(r=>[r,r[2],'A']),PT=S('P4','shares_since_30_september'),L=[...PT].sort((a,b)=>b[3]-a[3]).map(r=>[r,r[3],'L']),pof=Object.fromEntries(PT.map(r=>[r[0],r[3]])),R=[...W,...L],nw=W.length,lk=v=>sp(v,2);
  const read=i=>({h:nm(R[i][0][0],R[i][0][1]),r:[i<nw?[YO,lk(R[i][1]),'points, January to September','hat']:[YO,sp(R[i][1],2),'points since 30 September','ful']]});
  fr('c-few',{n:R.length,near:true,rest:read(0),read:'Go along the shares, best first',tip:read,
    label:'Two pictures, one bar a share, best first: January to September, worked out, and since 30 September, live. In both the first five stand far above the rest.',
    how:'one bar is one share, best first, in points of the money at the start of each picture, before costs. Shaded: the five of the line above.',
    table:{head:['Share','January to September, points','Since 30 September, points'],rows:A.map(r=>[nm(r[0],r[1]),r[2]?sp(r[2],2):'–',pof[r[0]]==null?'–':sp(pof[r[0]],2)])},
    draw(w,g){const q=inks(),sm=w<560,u=sm?12:15,l=g,WW=w-2*g,up=(D,v)=>hi_(v,D.map(r=>r[1]+.2)),dn=(D,v)=>hi_(v,D.map(r=>.3-r[1])),p1=30,z1=p1+up(W,11.6)*u,p2=z1+dn(W,2.2)*u+46,z2=p2+up(L,2.4)*u,h=z2+dn(L,1.6)*u,pts=[];let s=q.defs;
      [[R.slice(0,nw),p1,z1,'January to September, worked out',0],[R.slice(nw),p2,z2,'Since 30 September, live',nw]].forEach(([D,t,z,ti,o])=>{const cw=WW/D.length,bw=Math.max(1.6,Math.min(cw-(sm?1:3),18));s+=T(l,t-12,ti,'n','start',NS15)+`<rect class="softbox" x="${l-2}" y="${t-4}" width="${(5*cw+2).toFixed(1)}" height="${(z-t+10).toFixed(1)}"/>`;
        D.forEach((r,i)=>{const X=l+i*cw+(cw-bw)/2,v=r[1];s+=q.b(X,v>0?z-v*u:z,bw,Math.max(1,Math.abs(v)*u),'y',r[2]);pts[o+i]=[l+(i+.5)*cw,z,cw,t,v<0?z-v*u:z]});s+=H(l,l+WW,z,'base');
        if(!o)D.slice(0,5).forEach((r,i)=>s+=T(l+Math.max(5*cw+14,90),t+16+i*19,(i+1)+'. '+nm(r[0][0],r[0][1]),'n'));else s+=T(l+5*cw+10,t+10,D.slice(0,5).map(r=>nm(r[0][0],r[0][1]).split(' ')[0]).join(', '),'n')});
      return{h,svg:s+CUR,top:0,bot:h,pts,cur:i=>rim(pts[i][0]-pts[i][2]/2-1,pts[i][3]-4,pts[i][2]+2,pts[i][4]-pts[i][3]+8)}}});
}
function turn(){
  const R=S('P5','sectors_two_parts'),all=Object.fromEntries(S('P4','sectors_since_30_september'));
  const read=i=>({h:sec(R[i][0]),r:[[YO,sp(R[i][1]),'to '+day(GAP),'pal'],[YO,sp(R[i][2]),'since','ful'],[null,sp(all[R[i][0]]),'in all']]});
  fr('c-turn',{n:R.length,near:true,read:'Read the sectors one by one',rest:read(0),tip:read,label:R.map(r=>`${sec(r[0])}: ${sp(r[1])} to ${longDay(GAP)}, ${sp(r[2])} since`).join('; ')+'.',
    how:'points added to the value, all live. Upper, pale bar: to '+longDay(GAP)+'. Lower bar: since then. At the right: since 30 September.',
    table:{head:['Sector','To '+longDay(GAP),'Since then','In all'],rows:R.map(r=>[sec(r[0]),sp(r[1],2),sp(r[2],2),sp(all[r[0]],2)])},
    draw(w,g){const q=inks(),sm=w<560,rh=37,nw=sm?g+128:180,rr=sm?g+40:56,lo=lo_(-3.1,R.map(r=>lo_(r[1],r[2]))),hi=hi_(3.4,R.map(r=>hi_(r[1],r[2]))),lab=34,x=v=>nw+lab+(v-lo)/(hi-lo)*(w-nw-rr-2*lab),pts=[],top=22,sh=t=>t;let s=q.defs+T(w-g,14,'in all','','end');
      R.forEach((r,i)=>{const y=top+i*rh;s+=H(g,w-g,y)+T(g,y+23.5,sh(sec(r[0])),'nm');[[r[1],y+5.5,'opacity:var(--pale)'],[r[2],y+20,'']].forEach(([v,Y,o],j)=>{if(Math.abs(v)<.005)return;s+=q.b(Math.min(x(0),x(v)),Y,Math.abs(x(v)-x(0)),10.5,'y','L',o);if(Math.abs(v)>=.7)s+=T(v<0?x(v)-5:x(v)+5,Y+10,sp(v),'num'+(j?' n':''),v<0?'end':'start')});s+=T(w-g,y+24,sp(all[r[0]]),'num v','end');pts.push([w/2,y+rh/2])});
      const h=top+R.length*rh,m=Math.max(1,g-6);s+=VL(x(0),top,h,'stroke:var(--ink);stroke-width:1.25');return{h:h+2,svg:s+CUR,pts,top:0,bot:h,cur:i=>rim(m,pts[i][1]-rh/2+1,w-2*m,rh-1)}}});
}
function others(){const R=S('P23','against_other_indices'),n=r=>({'Nifty 500, every company the same':'The 500, each counted the same','A mix in the list\'s own sizes':'A mix in the list’s own sizes','Nifty500 Momentum 50':'Momentum 50'})[r]||r;
  rows('c-others',{rows:R.map(r=>({n:n(r[0]),k:'L',v:[[r[1],/The list/.test(r[0])?'y':r[0]===IX?'m':'i','since 30 September']]})),nw:230,home:R.findIndex(r=>/The list/.test(r[0])),label:'Since 30 September: '+R.map(r=>n(r[0])+' '+sg(r[1])).join(', '),cap:'from the close of 30 September to '+longDay(END)+', live, without dividends. Orange: the list. Blue: the Nifty Total Market. Grey: other indices.'})}
/* the last twenty days, and how far the list led over five and twenty trading days */
function days(){
  const B=S('P27','last_20_days'),n=B.length,lead=(i,k)=>B[i][k===5?4:5];
  fr('c-days',{n,near:true,read:'Read the last 20 trading days',label:`The last ${n} trading days: the list less the Nifty Total Market, in points. Ahead on ${B.filter(r=>r[3]>0).length}.`,
    tip:i=>({h:day(B[i][0],{wd:1}),r:[[YO,sg(B[i][1]),'the list','ful'],[MK,sg(B[i][2]),'the market','ful'],[null,sp(B[i][3]),'points'],[null,sp(lead(i,5)),'over 5 days'],[null,sp(lead(i,20)),'over 20']]}),
    how:'one bar is one trading day: how many points the list was ahead of the market (orange) or behind it (blue). All live.',
    table:{head:['Day','The list',IX,'Points','Over 5 days','Over 20 days'],rows:B.map((r,i)=>[day(r[0]),sg(r[1]),sg(r[2]),sp(r[3]),sp(lead(i,5)),sp(lead(i,20))]).reverse()},
    draw(w,g){const q=inks(),sm=w<560,h=sm?210:250,l=sm?g+26:36,cw=(w-l-g)/n,mx=Math.max(...B.map(r=>Math.abs(r[3])))*1.12,t=10,b=26,y=v=>t+(h-t-b)*(mx-v)/(2*mx),x=i=>l+cw*i;let s=q.defs;
      const tk=mx<1.1?.5:mx<3?1:Math.ceil(mx/2.5);[tk,0,-tk].forEach(v=>s+=H(l,w-g,y(v),v?'grid':'base')+T(l-8,y(v)+5,v?sp(v,v%1?1:0):'0','num ax','end'));
      B.forEach((r,i)=>{s+=q.b(x(i)+cw*.14,Math.min(y(0),y(r[3])),cw*.72,Math.abs(y(r[3])-y(0)),r[3]>=0?'y':'m','L');if(i===0||i===n-1)s+=T(i?w-g:x(i),h-6,day(r[0]),'ax',i?'end':'start')});
      return{h,svg:s+CUR,top:0,bot:h,pts:B.map((r,i)=>[x(i)+cw/2,h/2]),cur:i=>rim(x(i)+1,t-4,cw-2,h-t-b+8)}}});
}

/* ================= 2. the 20 shares: each bar runs from its purchase to today ================= */
const COLS=S('P19','all_columns');
let past=null; /* {s:'SIGMAADV',t:'past the 20% line since 28 Dec'} on the example day */
function hold(){
  const by=Object.fromEntries(COLS.map(r=>[r[1],r]));let A=S('P8','holdings').map(r=>({k:r[1],n:nm(r[1],r[0]),s:sec(r[2]),d:r[3],p:r[4],c:r[5],g:r[6],w:r[7],a:by[r[1]][9],b:by[r[1]][10],t:by[r[1]][11]}));
  if(past)A=[...A.filter(r=>r.k===past.s),...A.filter(r=>r.k!==past.s)];
  const t0=dt(A.reduce((a,r)=>r.d<a?r.d:a,END).slice(0,8)+'01'),t1=dt(END),lv=dt(LIVE0),pr=v=>inr(v,v<1000?2:0);
  const no=r=>r.k===dayHold;
  const read=i=>{const r=A[i];if(no(r))return{h:r.n+', '+r.s,r:[[null,pr(r.p),'paid '+day(r.d)],[null,'no price','of '+ED+' yet']]};return{h:r.n+', '+r.s+(past&&!i?', '+past.t:''),r:[[null,pr(r.p),'paid '+day(r.d)],[null,pr(r.c),'on '+ED],[null,sg(r.g),'since bought'],...(past&&!i?[[null,past.low,'from its high of the last year']]:[]),...(r.a!=null?[[YO,sg(r.a),'to 30\u00a0Sep','hat'],[YO,sg(r.b),'since then','ful']]:[])]}};
  fr('c-hold',{n:20,near:true,read:'Read the 20 shares one by one',label:'The 20 shares, each from the day it was bought to '+longDay(END)+'. '+A.map(r=>`${r.n}: bought ${day(r.d)}, ${no(r)?`no price of ${longDay(END)} yet, ${r.w}% of the money`:`${sg(r.g)}, ${r.w}% of the money, ${sg(r.t)} on ${longDay(END)}`}`).join('; ')+'.',
    rest:read(0),tip:read,how:'a bar runs from the purchase to '+longDay(END)+'. Hatched: worked out. Solid: live. Touch a share for both parts of its change. The two parts multiply, they do not add.',
    table:{head:['Share','Sector','Bought on','Price paid','Close of '+ED,'Change since','To '+day(LIVE0),'Since then','Part of the money','On '+ED],rows:A.map(r=>[r.n,r.s,day(r.d),inr(r.p,2),no(r)?'no price yet':inr(r.c,2),no(r)?NA:sg(r.g),r.a==null?NA:sg(r.a),r.a==null?NA:sg(r.b),r.w.toFixed(1)+'%',no(r)?NA:sg(r.t)])},
    draw(w,g){const q=inks(),md=w<1000,sm=w<620,rh=sm?46:30,t=sm?40:42,l=sm?g:270,cw=sm?[60,45,50]:md?[74,82,66]:[88,84,84,92,72,72],R=cw.reduce((a,b)=>a+b,0)+g,x=d=>l+(w-l-R-(sm?6:10))*(d-t0)/(t1-t0),/* the label of a share past a line: left of its bar where it fits, else under it */lw=past?Math.max(past.t.length*5.7,past.why.length*5.5)+18:0,beside=past&&x(dt(A[0].d))-l>=lw+8,ex=past?beside?16:44:0,h=t+20*rh+ex+6,Yi=i=>t+i*rh+(i?ex:0),cx=k=>w-g-cw.slice(k+1).reduce((a,b)=>a+b,0);let s=q.defs;
      const E2=['on '+dt(END).getUTCDate(),M3(dt(END).getUTCMonth())],HD=sm||md?[['change','since'],[sm?'of the':'part of',sm?'money':'the money'],E2]:[['bought',''],['price','paid'],['close of',ED],['change','since'],['part of','the money'],E2];
      HD.forEach((e,k)=>s+=(e[1]?T(cx(k),14,e[0],'','end')+T(cx(k),30,e[1],'','end'):T(cx(k),30,e[0],'','end')));
      /* phone: a month's line runs beside the bars only, never through the words above them */
      const rows=(X,st)=>sm?`<path d="${A.map((r,i)=>`M${X.toFixed(1)} ${Yi(i)+33.5}v11`).join('')}" style="fill:none;${st}"/>`:VL(X,t-8,h,st);
      const xl=x(lv);const MS=[];for(let c=t0;c<=t1;c=new Date(Date.UTC(c.getUTCFullYear(),c.getUTCMonth()+1,1)))MS.push(c);MS.forEach((c,k)=>{const X=x(c),m=c.getUTCMonth();if(k&&Math.abs(c-lv)>2*864e5)s+=rows(X,'stroke:var(--hair);stroke-width:1');s+=T(X+(k?3:0),30,sm||(x(t1)-x(t0))/MS.length<38?MON[m][0]:M3(m))});
      if(lv>=t0)s+=rows(xl,'stroke:var(--ink);stroke-width:1.5')+(sm?'':T(l,14,'worked out')+T(xl+3,14,'live','n'));if(sm)s+=T(l,14,'held');
      A.forEach((r,i)=>{const y=Yi(i),a=x(dt(r.d)),z=x(t1),bh=sm?8:13,by=y+(sm?34:9),old=dt(r.d)<lv,base=y+(sm?17:20);if(sm)s+=T(l,y+30,`${r.s} \u00b7 ${day(r.d)} \u00b7 ${pr(r.p)} to ${no(r)?'no price yet':pr(r.c)}`,'','start',`style="${HALO(4)}"`);
        s+=T(sm?l:0,y+(sm?17:20),r.n,'n','start',`style="font-size:15px;font-weight:600${sm?`;${HALO(4)}`:''}"`)+(sm?'':T(l-14,y+20,r.s,'','end'));
        if(old)s+=q.b(a,by,xl-a-1.5,bh,'y','A')+q.b(xl+1.5,by,z-xl-1.5,bh,'y','L');else s+=q.b(a,by,z-a,bh,'y','L');
        const F=sm||md?[sg(r.g),r.w.toFixed(1)+'%',sg(r.t)]:[day(r.d),pr(r.p),pr(r.c),sg(r.g),r.w.toFixed(1)+'%',sg(r.t)];if(no(r)){F[F.length-1]=F[F.length-3]=NA;if(F.length>3)F[2]='no price'}F.forEach((v,k)=>{const main=k===F.length-3;s+=T(cx(k),base,v,main?'v num':'n num','end',main?'style="font-size:15px"':'')});
        if(past&&!i){const lx=beside?x(dt(A[0].d))-lw-8:l,ly=sm?y+45:beside?y+3:y+31;s+=`<rect class="lblbox" x="${lx+1}" y="${ly}" width="${lw}" height="40" rx="4"/>`+T(lx+9,ly+16,past.t,'n','start','style="font-weight:600"')+T(lx+9,ly+33,past.why,'n')}
        if(i<19)s+=H(sm?g:0,w-g,Yi(i+1)+(sm?0:.5))});
      return{h,svg:s+CUR,pts:A.map((r,i)=>[w/2,Yi(i)+rh/2+(i?0:ex/2)]),top:t,bot:h,cur:i=>rim(sm?g-6:-4,Yi(i)+1,w-(sm?2*g-12:-6),rh-1+(i?0:ex))}}});
}
/* every column of the 20, sortable; a tap on a head sorts, a second tap turns it round */
const C19=[['Share',0,r=>shareLink(r[1],nm(r[1],r[0])),'t'],['Value',14,r=>r[14]==null?NA:inr(r[14])],['Below its one-year high',17,r=>r[17]==null?NA:r[17]===0?'0%':sg(r[17])],['Above its 200-day average',16,r=>sg(r[16])],['Place now',20,r=>r[1]===dayHold?NA:r[20]??'did not pass'],['Part of the money',12,r=>r[12].toFixed(1)+'%'],['Change since',8,r=>sg(r[8])],['On '+ED,11,r=>sg(r[11])],['Bought',4,r=>day(r[4])],['Trading days held',5,r=>r[5]],['Price paid',6,r=>inr(r[6],2)],['Close of '+ED,7,r=>r[7]==null?'no price yet':inr(r[7],2)],['of it to '+day(LIVE0),9,r=>r[9]==null?NA:sg(r[9])],['of it since',10,r=>r[10]==null?NA:sg(r[10])],['Gain since '+day(LISTDAY)+' or purchase',15,r=>r[15]==null?NA:(r[15]>0?'+':r[15]<0?'\u2212':'')+inr(Math.abs(r[15]))],['Shares',13,r=>r[13].toLocaleString('en-IN')],['Sector',2,r=>sec(r[2]),'t'],['Size group',3,r=>r[3],'t'],['Place a month ago',19,r=>r[19]??'did not pass'],['Place three months ago',18,r=>r[18]??'did not pass']];
let sortBy=12,sortDir=-1;
function all(){
  const t=$('#t-all');if(!t.tHead){t.innerHTML='<thead><tr>'+C19.map((c,i)=>`<th scope="col"${c[3]?' class="t"':''}><button class="sort" type="button" data-c="${i}">${c[0]}</button></th>`).join('')+'</tr></thead><tbody></tbody><tfoot></tfoot>';
    t.tFoot.innerHTML=`<tr><th scope="row">All 20, and ${inr(BOOK.cash)} cash${dayHold?'<small style="display:block">Ather at its price of 23 Dec</small>':''}</th>${C19.slice(1).map(c=>`<td>${{12:'100%',14:inr(BOOK.value_of_the_shares+BOOK.cash),15:'+'+inr(BOOK.gain_since_1_december)}[c[1]]||''}</td>`).join('')}</tr>`;
    t.addEventListener('click',e=>{const b=e.target.closest('.sort');if(!b)return;const c=C19[+b.dataset.c][1];if(sortBy===c)sortDir*=-1;else{sortBy=c;sortDir=[0,2,3,4,18,19,20].includes(c)?1:-1}all();$('#say').textContent='Sorted by '+b.textContent})}
  const v=(r,c)=>c===0?nm(r[1],r[0]):c===2?sec(r[2]):r[c];
  t.tBodies[0].innerHTML=[...COLS].sort((a,b)=>{const p=v(a,sortBy),q=v(b,sortBy);if(p==null||q==null)return(p==null)-(q==null);return(p<q?-1:p>q?1:0)*sortDir}).map(r=>'<tr>'+C19.map((c,i)=>i?`<td${c[3]?' class="t"':''}>${c[2](r)}</td>`:`<th scope="row">${c[2](r)}</th>`).join('')+'</tr>').join('');
  $$('.sort',t).forEach(b=>{const on=C19[+b.dataset.c][1]===sortBy;on?b.dataset.dir=sortDir<0?'down':'up':delete b.dataset.dir;b.parentElement.setAttribute('aria-sort',on?(sortDir<0?'descending':'ascending'):'none')});
}
/* ================= 3. sectors ================= */
function sectors(){
  const R=S('P9','sectors'),W=Object.fromEntries(S('P20','weights').map(r=>[sec(r[0]),r])),who={};S('P8','holdings').forEach(r=>(who[sec(r[2])]??=[]).push(nm(r[1],r[0])));
  const FIT=[[2,-15.2,28],[3,-7.9,8]].map(([k,a,z])=>[hi_(1,R.map(r=>r[k]/a)),hi_(1,R.map(r=>r[k]/z))]);
  const b=(v,lo,hi,k,held)=>{lo*=FIT[k][0];hi*=FIT[k][1];const z=-lo/(hi-lo)*100,q=Math.abs(v)/(hi-lo)*100,/* phone: a loss so long that its figure would lie on the column before it has it on the free side of zero */turn=v<0&&held&&phone.matches&&(z-q)/100*(innerWidth-51)*(k?1:1.15)/3.1+(innerWidth<350?6:10)<32;return `<span class="dv" style="--z:${z.toFixed(1)}%"><i style="inset-inline-start:${(v<0?z-q:z).toFixed(1)}%;inline-size:${q.toFixed(1)}%"></i><em class="${v<0&&!turn?'neg':''}" style="${turn?`inset-inline-start:${z.toFixed(1)}%`:v<0?`inset-inline-end:${(100-z+q).toFixed(1)}%`:`inset-inline-start:${(z+q).toFixed(1)}%`}">${Math.abs(v)<.05?'0':sp(v)}</em></span>`};
  const A={ahead:'Ahead',level:'Level',behind:'Behind'},L={gained:'gained',steady:'steady',lost:'lost'},sm=phone.matches;
  const sh=a=>(sm?a.length>2:a.length>3)?a.map(t=>t.replace(/ (Labs|Laboratories|Pharma|Sciences|Engineering|Energy|Metalics|Advanced|Cotton)$/,'')):a,row=r=>{const n=sec(r[0]),w=W[n]||[],mw=w[2]!=null?w[2].toFixed(1)+'%':'–';return `<div class="sr" role="row"><div class="sn" role="rowheader"><b>${n}</b><small>${who[n]?and(sh(who[n])):r[6]+' companies'}${n==='Media'?'; eight companies only':''}</small></div><div class="sw1" role="cell">${r[1]?`<b>${r[1].toFixed(1)}%</b>`:sm?'':'–'}${sm?`<span>${r[1]?' / ':''}${mw}</span>`:''}</div><div class="sw2" role="cell">${mw}</div><div class="s6" role="cell">${b(r[2],sm?innerWidth<350?-34:-22:innerWidth<1000?-38:-24,sm?innerWidth<350?60:52:innerWidth<1000?56:36,0,r[1])}</div><div class="s1" role="cell">${sm?b(r[3],innerWidth<350?-44:-26,innerWidth<350?56:48,1):b(r[3],innerWidth<1000?-24:-15,innerWidth<1000?30:20,1)}</div><div class="sd" role="cell"><b>${A[r[4]]},</b> ${L[r[5]]}</div></div>`};
  $('#t-str').innerHTML=R.filter(r=>r[1]).sort((a,b)=>b[1]-a[1]).map(row).join('');$('#t-str2').innerHTML=R.filter(r=>!r[1]).map(row).join('');
}
/* what it was made of, list by list */
const LM=i=>'List of '+MON[i]+(i<9?', worked out':', live');
function mix(){
  const Z=S('P21','size_by_list').slice(0,12);
  cols('c-size',{rows:Z.map((r,i)=>[M3(i),r[5],i<9?'A':'L']),hi:100,h:190,hs:170,f:v=>String(Math.round(v)),xs:a=>a[0],gapAt:9,home:11,read:'Read the twelve lists',tip:i=>({h:LM(i),r:[[YO,Z[i][5]+'%','in small and micro companies',i<9?'hat':'ful']]}),label:'Part of the money in small and micro companies at each of the twelve lists of 2026',cap:'of every ₹100 in the list, how much was in small and micro companies at each check.',
    table:{head:['List','Nifty 100','150 middle-sized','250 small','250 micro','The last two'],rows:S('P21','size_by_list').map((r,i)=>[i<12?MON[i]:r[0],...r.slice(1).map(v=>v+'%')])}});
  const A=S('P10','sector_by_list'),R=['Financial Services','Capital Goods','Healthcare','Metals & Mining','Automobile and Auto Components','Telecommunication'].map(k=>A.find(r=>r[0]===k)),n=12;
  fr('c-char',{n,near:true,read:'Read the twelve lists',label:'Six sectors over the twelve lists of 2026, in % of the money',tip:i=>({h:LM(i),r:[...A].map(r=>[r[0],r[i+1]]).sort((a,b)=>b[1]-a[1]).slice(0,3).map(([k,v],j)=>[j?null:YO,v+'%',sec(k),i<9?'hat':'ful'])}),
    how:'one column is one list, a full column 40% of the money. Hatched: worked out. Full: live. The other sectors are under Figures.',table:{head:['Sector',...MON.map(m=>m.slice(0,3)),ED],rows:A.map(r=>[sec(r[0]),...r.slice(1).map(v=>v?v+'%':'0')])},
    draw(w,g){const q=inks(),sm=w<560,nw=sm?g+122:160,gap=sm?8:10,rh=46,cw=(w-nw-g-gap)/n,X=i=>nw+cw*i+(i>8?gap:0),top=6;let s=q.defs;
      const mxc=hi_(40,R.flatMap(r=>r.slice(1,n+1)));R.forEach((r,k)=>{const y0=top+(k+1)*rh;s+=H(g,w-g,y0,'base')+T(g,y0-7,sec(r[0]),'nm');for(let i=0;i<n;i++){const v=r[i+1],h=v/mxc*(rh-17);if(v)s+=q.b(X(i)+1.5,y0-h,cw-3,h,'y',i<9?'A':'L')+((w<350?i===r.slice(1,13).indexOf(Math.max(...r.slice(1,13)))||i===11&&v>=20:v>=20||!sm)?T(X(i)+cw/2,y0-h-3,String(Math.round(v)),'num'+(v>=20?' n':''),'middle'):'')}});
      const h=top+R.length*rh+22;MON.forEach((m,i)=>s+=T(X(i)+cw/2,h-5,sm?m[0]:m.slice(0,3),'ax','middle'));return{h,svg:s+CUR,top:0,bot:h,pts:MON.map((m,i)=>[X(i)+cw/2,h/2]),cur:i=>rim(X(i),top,cw,h-top-20)}}});
}
/* ================= 4. January to September, then live: two lines each, from zero, never one ================= */
function year(){
  const A=S('P24','january_to_september_by_day').map(r=>[r[0],r[1]-100,r[2]-100,r[3]-100,'A']),B=S('P24','live_by_day').map(r=>[r[0],r[1]-100,r[2]-100,r[3]-100,'L']),D=[...A,...B],na=A.length,n=D.length,V=v=>Math.abs(v)<.05?'0%':sg(v),ZA=A.at(-1),ZB=B.at(-1),F=S('P7','falls');
  fr('c-year',{n,near:true,rest:{h:day(D[n-1][0],{wd:1,y:1})+', live',r:[[YO,V(D[n-1][1]),'the list',''],[MK,V(D[n-1][2]),IX,'thin'],[null,'','Momentum 50: touch']]},read:'Read 2026 day by day',label:'Two pictures side by side. January to September, worked out: the list '+V(ZA[1])+', the Nifty Total Market '+V(ZA[2])+'. Since 30 September, live, starting again at zero: '+V(ZB[1])+' and '+V(ZB[2])+'.',
    tip:i=>{const d=D[i];return{h:day(d[0],{wd:1,y:1})+(i<na?', worked out':', live'),r:[[YO,V(d[1]),'the list',i<na?'dash':''],[MK,V(d[2]),IX,'thin'],[I2,V(d[3]),'Momentum 50','thin']]}},
    how:'dashed: worked out. Solid: live, from 30 September. Shaded: the two falls below. Momentum 50: NSE’s own strong shares.',
    table:{head:['Close of','The list',IX,'Momentum 50','Counted from'],rows:D.map((d,i)=>[day(d[0],{y:1}),V(d[1]),V(d[2]),V(d[3]),i<na?'1 Jan, worked out':'30 Sep, live']).reverse()},
    draw(w,g){const sm=w<620,h=sm?300:400,l=sm?0:52,G=sm?12:28,r=sm?0:104,t=sm?28:32,b=26,pd=sm?8:16,U=(w-l-r-G-4*pd)/(n-2),x=i=>i<na?l+pd+U*i:l+3*pd+U*(na-1)+G+U*(i-na),up=hi_(50,D.map(q=>hi_(q[1],q[2])+5.5)),y=v=>t+(h-t-b)*(up-v)/(up+hi_(16,D.map(q=>1.5-lo_(q[1],q[2]))));let s='';
      const xa=[l,x(na-1)+pd],xb=[x(na)-pd,sm?w-1:x(n-1)+pd];
      [[xa,'d'],[xb,'']].forEach(([q,c])=>s+=`<rect class="rimline ${c}" style="stroke-width:1.5" x="${(q[0]+1).toFixed(1)}" y="1" width="${(q[1]-q[0]-2).toFixed(1)}" height="${h-b+3}" rx="3"/>`);
      [40,20,0,-10].forEach(v=>{s+=H(xa[0]+2,xa[1]-2,y(v),v?'grid':'base')+H(xb[0]+2,xb[1]-2,y(v),v?'grid':'base')+(sm?T(8,y(v)-4,v?sg(v,0):'0%','ax num'):T(l-8,y(v)+5,v?sg(v,0):'0%','ax num','end'))});
      const ix=d=>D.findIndex(q=>q[0]===d),band=(a,z,f1,f2)=>{const p=x(ix(a)),q=x(ix(z)),top=y(sm?36:35),nar=sm&&q-p<40,low=[40,20,0,-10].some(v=>[18,36].some(k=>Math.abs(y(v)-4-top-k)<15)),c=nar?xb[0]+6:sm&&low?Math.max(74,(p+q)/2):(p+q)/2,an=nar?'start':'middle';return `<rect class="softbox" x="${p.toFixed(1)}" y="${top.toFixed(1)}" width="${(q-p).toFixed(1)}" height="${(h-b-top).toFixed(1)}"/>`+T(c,top+18,f1,'y num',an)+T(c,top+36,f2,'b num',an)};
      F.forEach(f=>s+=band(f[0],f[1],sg(f[2]),sg(f[3])));
      const L=(k,a,z,c)=>trace(D.slice(a,z).map((q,i)=>[x(a+i),y(q[k])]),c),R_=sm?' replay sm':' replay';
      s+=L(2,0,na,'mkt')+L(1,0,na,'yours'+R_)+L(2,na,n,'mkt')+L(1,na,n,'yours');
      s+=T(xa[0]+(sm?8:12),sm?19:22,sm?'January to September':'January to September, worked out in October','n','start',NS15)+T(xb[0]+(sm?6:12),sm?19:22,'Live','n','start',NS15);
      s+=tip(x(na-1),y(D[na-1][1]),YO)+tip(x(n-1),y(D[n-1][2]),MK)+tip(x(n-1),y(D[n-1][1]),YO);
      /* on the narrowest phones under the line, wherever it runs above the figure */
      const under=y(Math.min(...A.slice(-Math.ceil(64/U)).map(q=>q[1])))+20;s+=T(x(na-1)+4,w<350?under:y(ZA[1]-(sm?14.4:11.4)),V(ZA[1]),'y num fb','end')+T(x(na-1)+4,y(ZA[2])+(sm?20:24),V(ZA[2]),'b num fb','end');
      const at0=Math.max(y(hi_(14,B.map(q=>hi_(q[1],q[2])+4.1))),y(36)+70),uy=ZB[1]>=ZB[2];/* the higher of the two stands above */
      s+=sm?T(xb[1]-6,at0-18,V(ZB[1]),'y num','end')+T(xb[1]-6,at0,V(ZB[2]),'b num','end'):T(x(n-1)+pd+8,y(ZB[1])+(uy?-5:15),V(ZB[1])+' list','y num')+T(x(n-1)+pd+8,y(ZB[2])+(uy?15:-5),V(ZB[2])+' market','b num');
      s+=T(sm?8:x(0),h-5,day(A[0][0]),'ax')+T(x(na-1),h-5,day(ZA[0]),'ax','end')+(sm?'':T(x(na),h-5,day(LIVE0),'ax'))+T(xb[1]-(sm?6:0),h-5,ED,'ax','end');
      return{h,svg:s+CUR,pts:D.map((q,i)=>[x(i),h/2]),top:0,bot:h-b,cur:i=>VL(x(i),t,h-b)+tip(x(i),y(D[i][3]),I2)+tip(x(i),y(D[i][2]),MK)+tip(x(i),y(D[i][1]),YO)}}});
}
function falls(){
  const F=S('P7','falls'),E=S('P3','fall_table')[0],av=S('P7','october_beside')[2][1],gone=(k,r)=>{const V=S('P26',k),ix=x=>V.findIndex(v=>v[0]===x);return ix(r[4])-ix(r[0])},R=[[...F[1].slice(0,5),gone('below_high_live',F[1]),'L','Live'],[...F[0].slice(0,5),gone('below_high_january_to_september',F[0]),'A','Worked out'],[E[0],E[1],E[3],E[4],E[2],null,'B','The rule, worked out']],y4=r=>r[0].slice(0,4)!=='2026',span=r=>day(r[0],{y:y4(r)})+' to '+day(r[1],{y:y4(r)});
  const read=i=>({h:span(R[i]),r:[[YO,sg(R[i][2]),i>1?'the rule':'the list',KEY[R[i][6]]],[MK,sg(R[i][3]),'the market','ful'],...(i?[]:[[I2,sg(av),'average share','ful i']]),[null,day(R[i][4],{y:i>1}),'back']]});
  fr('c-falls',{n:3,near:true,read:'Read the three falls',rest:read(0),label:R.map(r=>`${r[7]}: ${span(r)}, the list ${sg(r[2])}, the Nifty Total Market ${sg(r[3])}${r[6]==='L'?', the average share '+sg(av):''}, back on ${day(r[4])}${r[5]?', '+r[5]+' trading days after its old high':''}`).join('; ')+'.',
    tip:read,how:'the longer the bar, the deeper the fall. Blue: the market. Grey: the 750 on average.',
    draw(w,g){const q=inks(),sm=w<560,W=w-2*g,RH=[103,84,84],Y0=i=>RH.slice(0,i).reduce((a,v)=>a+v,0),HH=Y0(3),k=(W-64)/hi_(42,R.map(r=>1-r[2])),z0=g+W-1,pts=[];let s=q.defs;
      R.forEach((r,i)=>{const y=Y0(i),rh=RH[i];s+=H(g,g+W,y+1)+T(g,y+20,span(r),'n','start',NS15)+T(g+W,y+20,sm?r[7].replace('The rule, worked','Worked'):r[7],'','end');[[r[2],'y',y+28],[r[3],'m',y+47],...(i?[]:[[av,'i',y+66]])].forEach(([v,wh,Y])=>s+=q.b(z0+v*k,Y,-v*k,16,wh,wh==='y'?r[6]:'L')+T(z0+v*k-7,Y+13.5,(wh==='i'?'average share ':'')+sg(v),'num','end',wh==='y'?YS:wh==='m'?BS:NS15));s+=VL(z0,y+25,y+rh-18,'stroke:var(--ink);stroke-width:1.5');
        s+=T(g+W,y+rh-6,r[5]?`back on ${day(r[4])}, ${r[5]} trading days after its old high`:`back on ${day(r[4],{y:1})}`,'','end');pts.push([w/2,y+rh/2])});
      const m=Math.max(1,g-6);return{h:HH+4,svg:s+H(g,g+W,HH)+CUR,pts,top:0,bot:HH,cur:i=>rim(m,Y0(i)+2,w-2*m,RH[i]-3)}}});
}
function october(){const O=S('P7','october_beside'),q=['The list','The 50 strongest shares, average','All 750 shares, average',IX];
  rows('c-oct',{rows:O.map((r,i)=>({n:q[i],k:'L',v:[[r[1],i?i===3?'m':'i':'y','7 to 23 October']]})),nw:240,lb:8,label:'7 to 23 October: '+O.map((r,i)=>q[i]+' '+sg(r[1])).join(', '),cap:'the longer the bar, the more it lost. Grey: averages in which every share counts the same; the Nifty Total Market counts large companies more.'})}
/* how far below its high, in two pieces */
function below(){
  const A=S('P26','below_high_january_to_september'),B=S('P26','below_high_live'),D=[...A,...B],na=A.length,n=D.length,z=v=>v?sg(v):'0%',O=S('P7','falls')[1],/* the recorded October: the day of the low as the falls have it */lw=d=>d[0]===O[1]?O[2]:d[1],mn=V=>sg(Math.min(...V.map(lw))).slice(1);
  fr('c-below',{n,near:true,read:'Read day by day how far below its high',label:'How far below its highest close so far: January to September at most '+mn(A)+', live at most '+mn(B)+', now '+z(B.at(-1)[1]).replace('\u2212','')+'.',
    tip:i=>{const d=D[i],v=lw(d);return{h:day(d[0],{wd:1})+(i<na?', worked out':', live'),r:[[YO,z(v),'the list',i<na?'dash':''],[MK,z(d[2]),'the market','thin'],[I2,z(d[3]),'Momentum 50','thin']]}},
    how:'0% is the highest close so far, counted from 1 January in the left piece, from 30 September in the right one. Dashed: worked out. Solid: live.',
    draw(w,g){const sm=w<620,h=sm?230:270,l=sm?0:48,G=sm?12:26,pd=8,U=(w-l-G-4*pd)/(n-2),x=i=>i<na?l+pd+U*i:l+3*pd+U*(na-1)+G+U*(i-na),t=28,b=26,y=v=>t+(h-t-b)*(-v)/hi_(15.5,D.map(r=>.6-lo_(r[1],r[2]))),xa=[l,x(na-1)+pd],xb=[x(na)-pd,w-1];let s='';
      [0,-5,-10].forEach(v=>s+=H(xa[0],xa[1],y(v),v?'grid':'base')+H(xb[0],xb[1],y(v),v?'grid':'base')+(sm?(v?T(6,y(v)-4,sg(v,0),'ax num'):''):T(l-8,y(v)+5,v?sg(v,0):'0%','ax num','end')));
      const P=(k,a,z)=>D.slice(a,z).map((r,i)=>[x(a+i),y(r[k])]),R_=' replay sm';s+=trace(P(2,0,na),'mkt')+trace(P(1,0,na),'yours'+R_)+trace(P(2,na,n),'mkt')+trace(P(1,na,n),'yours');
      s+=T(xa[0]+(sm?8:0),17,'January to September, worked out','n')+T(xb[0]+2,17,'Live','n','start','style="font-weight:600"')+T(xa[0]+8,h-6,day(A[0][0]),'ax')+T(xa[1],h-6,day(A.at(-1)[0]),'ax','end')+T(xb[1]-(sm?6:0),h-6,ED,'ax','end');
      return{h,svg:s+CUR,pts:D.map((r,i)=>[x(i),h/2]),top:0,bot:h,cur:i=>VL(x(i),t,h-b)+tip(x(i),y(D[i][2]),MK)+tip(x(i),y(D[i][1]),YO)}}});
}
/* ================= 5. the years before ================= */
function years(){
  const R=YR,n=4;
  fr('c-years',{n,near:true,read:'Read the four years',label:R.map(r=>`${r[0]}: the rule ${sg(r[1])}, the Nifty Total Market ${sg(r[2])}`).join('; ')+'.',
    tip:i=>({h:R[i][0]+', worked out',r:[[YO,sg(R[i][1]),'the rule','hol'],[MK,sg(R[i][2]),'Nifty Total Market','ful']]}),how:'open, with a broken rim: the rule, worked out. Blue: the Nifty Total Market. <span class="wide">The picture ends before 2026, whose two parts are of another kind.</span>',
    table:{head:['Year','The rule','Nifty Total Market'],rows:R.map(r=>[r[0],sg(r[1]),sg(r[2])])},
    draw(w,g){const q=inks(),sm=w<620,h=sm?285:350,l=sm?g:48,rb=sm?g+50:170,cw=(w-l-rb)/4,t=26,b=26,top_=hi_(58,R.map(r=>hi_(r[1],r[2])+(sm?13:4))),low_=hi_(sm?45:41,R.map(r=>17-lo_(r[1],r[2]))),y=v=>t+(h-t-b)*(top_-v)/(top_+low_),x=i=>l+cw*(i+.5),bw=Math.min(84,cw*(sm?.38:.36));let s=q.defs+`<rect class="softbox" x="${(x(3)-cw/2+2).toFixed(1)}" y="0" width="${(cw-4).toFixed(1)}" height="${h}" rx="4"/>`;
      [40,20,0,-20].forEach(v=>s+=H(l,l+4*cw,y(v),v?'grid':'base')+(sm?(v>0?T(l,y(v)-4,sg(v,0),'ax num'):''):T(l-8,y(v)+5,v?sg(v,0):'0%','ax num','end')));
      R.forEach((r,i)=>{const bad=i===3;[[r[1],'y','B',x(i)-bw-2],[r[2],'m','L',x(i)+2]].forEach(([v,wh,k,X],j)=>{s+=q.b(X,Math.min(y(0),y(v)),bw,Math.max(2,Math.abs(y(v)-y(0))),wh,k)+T(sm&&r[1]*r[2]>0?x(i):X+bw/2+(j?2:bad&&sm?8:-2),v<0?y(v)+(bad?26:18)+(sm&&r[1]<0&&r[2]<0?j?y(Math.min(r[1],r[2]))-y(v)+17:y(Math.min(r[1],r[2]))-y(v):0):sm&&r[1]>0&&r[2]>0?y(Math.max(r[1],r[2]))-(j?7:25):y(v)-7-(!sm&&cw<150&&!j&&v<r[2]&&v>0?18:0),sg(v),(wh==='y'?'y':'b')+' num'+(bad&&!j?' xl':sm?'':' fb'),'middle',`style="${HALO(4)}"`)});s+=T(x(i),h-8,r[0],bad?'v':'n','middle',bad?'':'style="font-size:15px"')});
      const X=l+4*cw+(sm?10:16);s+=VL(X,0,h,'stroke:var(--ink2);stroke-width:2')+VL(X+5,0,h,'stroke:var(--ink2);stroke-width:2')+(sm?T(X+11,y(0)-14,'2026:','n')+T(X+11,y(0)+4,'see')+T(X+11,y(0)+21,'Record'):T(X+18,y(0)-14,'2026 has two parts','n')+T(X+18,y(0)+5,'of another kind:')+T(X+18,y(0)+24,'see Record, above'));
      return{h,svg:s+CUR,pts:R.map((r,i)=>[x(i),h/2]),top:0,bot:h,cur:i=>rim(x(i)-cw/2+3,1,cw-6,h-2)}}});
}
/* six strips of random lists: a thin line is one list in a hundred; the mark is the rule in the same time */
function luck(){
  const Q=S('P13','strip_shape'),R=S('P13','strips'),K=['B','B','B','B','A','L'],LG=[12,12,12,12,9,Math.max(1,Math.round((dt(END)-dt(LIVE0))/864e5/30.4))].map(m=>m+(m===1?' month':' months')),NMS=['2022','2023','2024','2025','January to September 2026','Since 30 September 2026'],BT=R.map((r,i)=>r[8]>=99.95?'beat all 2,000':r[8]<1?'beat almost none':i===5&&r[8]>=5&&r[8]<95?`beat about ${Math.round(r[8]/10)||1} in 10`:'beat '+Math.round(r[8])+' of 100');
  const read=i=>({h:NMS[i].replace('January to September','Jan to Sep').replace('30 September','30 Sep')+', '+(i<5?'worked out':'live')+': '+BT[i]+(/none/.test(BT[i])?' of the lists':' lists'),r:[[null,sg(R[i][5]),'the middle list'],[null,sg(R[i][3])+' to '+sg(R[i][7]),'90 of 100 lists'],...(i>3?[[YO,sg(R[i][2]),'the list',KEY[K[i]]]]:[])]});
  fr('c-luck',{n:6,near:true,rest:read(5),tip:read,read:'Read the six strips',label:NMS.map((q,i)=>`${q}, ${LG[i]}: ${BT[i]} random lists`).join('; ')+'.',
    how:'a thin line is one in a hundred random lists, further right the better; orange is the rule. Compare each mark with its own strip only: the lengths of time differ. From 2022 to 2025 a strip runs from January’s first list to the next, the picture above by calendar year: so 2022 stands a little lower here.',
    table:{head:['Time','Months','Lists beaten','5 of 100 below','Middle list','95 of 100 below'],rows:R.map((r,i)=>[NMS[i],LG[i],BT[i].slice(5),sg(r[3]),sg(r[5]),sg(r[7])])},
    draw(w,g){const q=inks(),sm=w<560,rh=sm?58:56,gap=sm?16:26,l=sm?g+2:200,rr=sm?g+6:146,lo=lo_(-31,Q.flatMap(p=>p.slice(1).map(v=>v-2)),R.map(r=>r[2]-2)),hi=hi_(83,Q.flatMap(p=>p.slice(1).map(v=>v+2)),R.map(r=>r[2]+2)),TK=Array.from({length:Math.floor(hi/20)-Math.ceil(lo/20)+1},(_,k)=>20*(Math.ceil(lo/20)+k)),x=v=>l+(w-l-rr)*(v-lo)/(hi-lo),top=20,Y=i=>top+i*rh+(i>4?gap:0),h=Y(5)+rh;let s=q.defs;
      TK.forEach(v=>s+=VL(x(v),top-2,Y(4)+rh-4,v?'stroke:var(--hair);stroke-width:1':'stroke:var(--ink2);stroke-width:1.25')+VL(x(v),Y(5)+4,h,v?'stroke:var(--hair);stroke-width:1':'stroke:var(--ink2);stroke-width:1.25')+T(x(v),13,v?sg(v,0):'0%','ax num','middle'));
      s+=H(sm?g:0,w-g,Y(5)-gap/2+2,'base');
      R.forEach((r,i)=>{const y=Y(i)+(sm?27:13),bh=sm?22:28;Q.forEach(p=>s+=VL(x(p[i+1]),y,y+bh,'stroke:var(--ink2);stroke-width:1.25;opacity:.62'));s+=VL(x(r[5]),y-4,y+bh+4,'stroke:var(--ink);stroke-width:2.5');
        const X=x(r[2]);s+=`<rect x="${(X-6).toFixed(1)}" y="${y-6}" width="12" height="${bh+12}" rx="2" style="fill:var(--bg)"/>`+q.b(X-4.5,y-4.5,9,bh+9,'y',K[i]);
        s+=sm?T(g,y-10,NMS[i].replace('January to September','Jan to Sep').replace('30 September','30 Sep'),'n','start',NS15)+T(g+(i<4?42:i===4?122:148),y-10,i>3&&w<350?'':LG[i],'','start',`style="${HALO(4)}"`)+T(w-g,y-10,BT[i],'n','end','style="font-weight:600"'):T(0,y+12,NMS[i],'n','start',NS15)+T(0,y+30,LG[i]+(i>4?', live':i>3?', worked out':''))+T(w,y+19,BT[i],'n','end',NS15)});
      const m=Math.max(1,g-6);return{h:h+2,svg:s+CUR,pts:R.map((r,i)=>[w/2,Y(i)+rh/2]),top:0,bot:h,cur:i=>rim(m,Y(i)+2,w-2*m,rh-3)}}});
}
/* ================= 6. how fast everyone could sell ================= */
function sell(){const F=S('P12','limits').map((r,i)=>[r[0],r[1],i<9?'A':'L']),n=F.length,DS=S('P12','each_share'),now=[3,4].map(k=>Math.min(...DS.map(r=>r[k]))),EV=[...F.map(r=>r[1]),...now];
  cols('c-sell',{rows:[...F.map((r,i)=>[M3(i),r[1],r[2]]),[ED,now[1],'L','y',now[0]]],hi:hi_(108,EV.map(v=>v*1.04)),h:300,hs:225,f:v=>String(v),xs:a=>a===ED?ord(dt(END).getUTCDate()):a[0],gapAt:9,two:1,home:n,tip:i=>i===n?{h:longDay(END)+', live',r:[[YO,'\u20B9'+now[0]+' to '+now[1]+' Cr','in one day','ful']]}:{h:'List of '+longDay(F[i][0]),r:[[YO,'\u20B9'+F[i][1]+' Cr','in one day',i<9?'hat':'ful']]},label:'What could have been sold in one day at each of the twelve lists of 2026, in ₹ Cr: between '+Math.min(...F.map(r=>r[1]))+' and '+Math.max(...F.map(r=>r[1]))+'; on '+longDay(END)+' between '+now[0]+' and '+now[1],how:'₹ Cr that could have been sold in one day, at each check. '+longDay(END)+': by 60 days of trading; darker: by 20.',read:'Read the twelve lists and '+longDay(END)})}
function exact(){const V=S('P16','versions'),e=V.length-1,w=V.map((v,i)=>i===e?'now':ord(i+1));
  cols('c-exact',{rows:V.map((v,i)=>[w[i],v,'A']),hi:hi_(46,V.map(v=>v+.8)),h:210,hs:190,f:v=>sg(v),home:e,tip:i=>({h:i===e?'The version in use':'The '+w[i]+' time',r:[[YO,sg(V[i]),'January to August','hat']]}),label:'January to August 2026 worked out '+num(V.length)+' times: '+V.slice(0,-1).map(v=>pt(v)).join(', ')+' and now '+pt(V[e])+'%',cap:'the gain from January to August each time it was worked out. None of it was recorded at the time.'})}
function alone(){const R=S('P6b','januaries'),K=['B','B','B','B','A','L'],N=i=>i<4?String(R[i][0]):i===4?'January to September 2026':'Since 30 September 2026';
  rows('c-alone',{rows:R.map((r,i)=>({n:N(i),head:i===4?'2026':i?'':'The years before',hsub:i===4?'worked out, then live':i?'':'worked out',k:K[i],v:[[r[2],'y','the rules'],[r[1],'i','left alone']]})),nw:200,home:5,label:'The rules against January’s list left alone: '+R.map((r,i)=>`${N(i)} ${sg(r[2])} and ${sg(r[1])}`).join('; '),cap:'orange: the rules, with their monthly changes. Grey: January’s shares, never changed.'})}

/* ================= tables ================= */
const tb=(id,head,rows,t=[])=>{$('#'+id).innerHTML=`<thead><tr>${head.map((h,i)=>`<th scope="col"${t.includes(i-1)?' class="t"':''}>${h}</th>`).join('')}</tr></thead><tbody>${rows}</tbody>`},tr=(h,c,t=[],k='')=>`<tr${k?` class="${k}"`:''}><th scope="row">${h}</th>${c.map((v,i)=>`<td${t.includes(i)?' class="t"':''}>${v}</td>`).join('')}</tr>`;
const SG=k=>`<i class="sw ${/worked/.test(k)?'after':'live'}"></i>`,LIK='<i class="key yours"></i>',MKK='<i class="key mkt"></i>';
function tables(){
  const M=S('P25','months'),Q=S('P25','quarters'),row=(r,k)=>tr(SG(r[1])+r[0]+(/running/.test(r[1])?', to the '+ord(dt(END).getUTCDate()):''),[`<b>${sg(r[2])}</b>`,sg(r[3]),sp(r[4]),sg(r[5]),sp(r[6]),sg(r[7])],[],k);
  tb('t-months',['Month or quarter',LIK+'The list',MKK+IX,'Points ahead','Nifty 500','Points ahead of it','Momentum 50'],[0,1,2,3].map(k=>M.slice(3*k,3*k+3).map(r=>row(r)).join('')+row(Q[k],'sum')).join(''));
  tb('t-made',['Month','Kind','Ranked at the close of','Bought at the close of','Frozen on','The list'],S('P34','how_each_month_was_made').map(r=>tr(SG(r[1])+mon(r[0]),[r[1],day(r[2],{y:r[2][3]==='5'}),day(r[3]),r[5]?day(r[5]):'still running',r[6]==null?sg(SOFAR)+' so far':sg(r[6])],[0])).join(''),[0]);
  const T4=(h,R)=>`<table class="tbl num mini"><thead><tr><td></td>${h.map(q=>`<th scope="col">${q}</th>`).join('')}</tr></thead><tbody>${R.map(r=>`<tr><th scope="row">${r[0]}</th>${r.slice(1).map((v,i)=>`<td${i?' class="l"':''}>${v}</td>`).join('')}</tr>`).join('')}</tbody></table>`;
  $('#t-periods').innerHTML=T4([LIK+'The list',MKK+IX,'Nifty 500','Momentum 50'],S('P22','live_periods').map((r,i)=>[[longDay(END),'Five trading days',MON[dt(END).getUTCMonth()]+' so far','Since 30 September'][i],sg(r[2]),sg(r[3]),sg(r[5]),sg(r[6])]));
  $('#t-later').innerHTML=T4([LIK+'The list',MKK+IX],S('P14','starts').map(r=>['From the close of '+longDay(r[0]),sg(r[1]),sg(r[2])]));
  $('#t-four').innerHTML=T4(['Since 2 Nov',MON[dt(END).getUTCMonth()]+' so far','Finished months'],S('P29','four_side_by_side').filter(r=>!['Combined','Nifty 500'].includes(r[0])).map(r=>[r[0]==='Total Market'?LIK+'This list':r[0]===IX?MKK+r[0]:r[0],sg(r[4]),sg(r[3]),r[5]??'']));
  $('#t-pairs').innerHTML='<p class="q">The three closest pairs, 90 trading days to '+longDay(END)+'</p>'+T4(['Link, 0 to 1'],S('P31','pairs').slice(0,3).map(r=>{const s=c=>nm(COLS.find(q=>q[0]===c)?.[1]||c,c);return[s(r[0])+' and '+s(r[1]),r[2].toFixed(2)]}));
  const L=S('P28','by_list'),TR=S('P28','every_trade');
  tb('t-lists',['List of','Bought','Sold','Kept'],L.map(r=>tr(SG(r[1]==='worked out'?'worked out':'live')+day(r[0]),[r[5],r[6],r[7]])).join(''));
  tb('t-trades',['Share','Bought','Sold','Price paid','Price sold','Change','Days held','Sold because<br>(rules until December 2026)','Kind'],TR.map(r=>tr(shareLink(r[1],nm(r[1],r[0])),[day(r[2]),r[3]?day(r[3]):'held',inr(r[4],2),r[3]?inr(r[5],2):r[5]==null?'no price yet':inr(r[5],2)+' now',r[6]==null?NA:sg(r[6]),r[7],r[3]?r[8]:NA,r[9]==='held'?'still held':r[9]],[6,7])).join(''),[6,7]);
}
/* the two files to check us with, made from the same figures */
function files(){
  const csv=R=>'\ufeff'+R.map(r=>r.map(v=>v==null?'':/[",\n]/.test(v)?'"'+String(v).replace(/"/g,'""')+'"':v).join(',')).join('\n'),put=(id,name,R)=>{const a=$('#'+id);a.href=URL.createObjectURL(new Blob([csv(R)],{type:'text/csv'}));a.download=name};
  put('get-months','portfolio_months.csv',[['month','kind','list %','Nifty Total Market %','difference, points','Nifty 500 %, as the record was kept','difference to the Nifty 500, points','Momentum 50 %'],...S('P25','months')]);
  put('get-trades','portfolio_trades.csv',[['company','symbol','bought','sold','price paid, restated for later splits and bonuses','price sold, or of '+longDay(END).replace('\u00a0',' '),'change %, before costs','trading days held','sold because','kind'],...S('P28','every_trade')]);
}
/* ================= the page ================= */
const ym=r=>({m:'2026-'+String(MON.findIndex(m=>r[0].startsWith(m))+1).padStart(2,'0'),a:r[1],b:r[2],x:r[1]-r[2],k:'L',run:/to the/.test(r[0])}),YL={small:S('P32','months').map(ym),n1000:S('P33','months').map(ym)};
const list=()=>document.documentElement.dataset.list||'tm';
/* a picture whose figures are missing or broken says so in its own place; all the others are drawn */
const draw=(id,f)=>{try{f()}catch(e){const h=$('#'+id);if(h)(h.closest('table')||h).innerHTML='<p class="none lost">The figures of this part have not come. Everything else on the page stands.</p>';console.error(id,e)}};
function render(){
  if(list()!=='tm'){const L=list(),YM=S({small:'P32',n1000:'P33'}[L],'months'),MNAME=(r,i)=>{const d=parseInt(r[3]);return i||d===1?r[0]:r[0]+', from the '+ord(d)};draw('c-'+L,()=>rows('c-'+L,{rows:YM.map((r,i)=>({n:MNAME(r,i),k:'L',v:[[r[1],'y','the list'],[r[2],'m',L==='small'?'the index':'the market']]})),nw:178,home:0,label:'The live months: '+YM.map((r,i)=>`${MNAME(r,i)}: the list ${sg(r[1])}, the ${OWN[L]} ${sg(r[2])}`).join('; ')+'.',how:'one row is one live month. Orange: the list. Blue: the index. Left of the line: a loss.',table:{head:['Month','The list',L==='small'?'The index':'The market','Nifty 500'],rows:YM.map((r,i)=>[i&&/to the/.test(r[0])?'To '+ED:MNAME(r,i),sg(r[1]),sg(r[2]),sg(r[4])])},read:'Read the live months'}));from('c-'+L,0);return}
  const LV=MY.filter(r=>r.k==='L');const WM=MY.filter(r=>r.k==='A'),up=L=>L.filter(r=>r.a>r.b).length;draw('c-strip',()=>strip('c-strip',[...MB,...MY],'Each month since November 2021: the list ahead of or behind the Nifty Total Market. In the years before ahead in '+MB.filter(r=>r.x>0).length+' of '+MB.length+' months, worked out; January to September 2026 in '+up(WM)+' of '+WM.length+', worked out afterwards; live in '+LV.filter(r=>!r.run&&r.a>r.b).length+' of '+LV.filter(r=>!r.run).length+' finished months, '+new Date(LV.at(-1).m+'-15').toLocaleString('en-GB',{month:'long'})+' '+(LV.at(-1).a>LV.at(-1).b?'ahead':'behind')+' so far.'));
  [['c-who',who],['c-few',few],['c-turn',turn],['c-others',others],['c-days',days],['c-hold',hold],['t-all',all],['t-str',sectors],['c-size',mix],['c-year',year],['c-falls',falls],['c-oct',october],['c-below',below],['c-years',years],['c-luck',luck],['c-sell',sell],['c-exact',exact],['c-alone',alone]].forEach(([id,f])=>draw(id,f));
  /* where the arrow keys start; a picture without figures has no such place */
  [['c-others',()=>S('P23','against_other_indices').findIndex(r=>/The list/.test(r[0]))],['c-year',()=>S('P24','january_to_september_by_day').length+LIVE.length-1],['c-luck',()=>5],['c-sell',()=>S('P12','limits').length],['c-size',()=>11],['c-exact',()=>S('P16','versions').length-1],['c-alone',()=>5]].forEach(([id,i])=>{try{from(id,i())}catch(e){console.error(id,e)}});
}
const Q=new URLSearchParams(location.search),DAY=Q.get('day')||'today';
/*DAYS*/
/* ================= THE DAY, by address: for looking at days that are not today. Made-up figures carry "Example" ================= */
let dayHold=null;
function theDay(){
  if(DAY==='today')return;const set=(id,h)=>{const e=$('#'+id);if(e)e.innerHTML=h};
  /* how old each figure is: the line and the first row, by list (t: this one, k: the list of a thousand, s: the smaller companies; left out: as it is) */
  const ages=(o,l,r)=>[['tm','t'],['n1000','k'],['small','s']].forEach(([c,k])=>{if(!o.includes(k))return;$('#ages summary .only-'+c).innerHTML=l;$(`#ages .only-${c} .ages td`).innerHTML=r});
  if(DAY!=='late')$$('.ex.day').forEach(e=>e.hidden=false);
  if(DAY==='late'){const a=$('#asof');a.classList.add('old');a.innerHTML=ico('care')+'<span class="wide">Prices are one trading day late: </span><span class="slim">One day late: </span><b>Thu 24 Dec<span class="wide"> 2026</span></b>'}
  if(DAY==='past'){ /* one share past a selling line: first row, words in a label, a link from the first screen. Made up: only its one-year high (1,200 instead of 1,130.60), so every price and every sum stays the real one. Past the line it no longer passes the filters: no place, and those behind it move up by one */
    past={s:'SIGMAADV',t:'past the 20% line since 24 Dec'};/* two measures: the line counts from the high of the last year, the change beside it from the purchase */const A=COLS.find(r=>r[1]===past.s),n=A[20];A[17]=(A[7]/1200-1)*100;past.low=sg(A[17]);past.why=past.low.slice(1)+' below its high of the last year';A[20]=null;COLS.forEach(r=>{if(r[20]>n)r[20]--});
    set('t-line','<b>One share is past a selling line:</b> Sigma. <a href="#hold">See it</a>');set('t-near','<b>Sigma is past the 20% line since 24 December:</b> '+past.low.slice(1)+' below its high of the last year. Its '+sg(A[8])+' counts from the purchase on '+longDay(A[4])+'.'+(LIMITED[past.s]?' Its trading is limited since '+longDay(LIMITED[past.s])+'.':'')+' Only the close of Wed 30 December decides: a share that is back by then stays.');set('t-keeps','today Shyam Metalics')}
  if(DAY==='missing'){ /* one share has no price of this day: it shows none anywhere, and every sum counts its last one. Made up: that Ather's is missing. Its last one is 0.70 rupees lower (2,159.90), so of all sums only the two in rupees move */
    dayHold='ATHERENERG';set('t-line','For Ather no price of 24 December has come. Of the other 19 none is past a selling line. <a href="#hold">See the 20</a>');
    set('t-near','Ather has no price of 24 December: its last one, of 23 December, counts until it comes. Of the other 19 shares none is past a line.');set('t-rose','Since then 15 have risen and 4 have fallen; Ather has no price.');
    ages('tk','24 December; Ather’s price is of 23 December.','Close of Thu 24 Dec 2026; Ather of 23 Dec');
    const A=COLS.find(r=>r[1]===dayHold),less=A[13]*(A[7]-2159.9);BOOK.value_of_the_shares=Math.round(BOOK.value_of_the_shares-less);BOOK.gain_since_1_december=Math.round(BOOK.gain_since_1_december-less);
    [7,8,11,14,15,16,17,20].forEach(k=>A[k]=null);S('P28','every_trade').forEach(r=>{if(r[1]===dayHold&&!r[3])r[5]=r[6]=null});
    /* the list of a thousand holds it too */
    const o=$$('.only-n1000 .twenty tbody tr').find(r=>r.cells[0].textContent==='Ather Energy');o.cells[3].textContent='no price';o.cells[4].textContent=NA;$('#h20-n1000').insertAdjacentHTML('beforeend',' <span class="ex">Example</span>');$('#h20-n1000+p').append(' Ather counts at its price of 23 December.')}
  if(DAY==='january'){ /* the first days of January 2027: December finished, three finished months, the first list under the new rule. Made up: December and January (1 January +0.2 and +0.2, 4 January +0.4 and +0.1); since 30 September and the distance from the high of 18 December follow from them */
    /* only this list is shown on that day: the two young ones keep their own date */
    const a=$('#asof'),was=a.innerHTML;a.innerHTML='<span class="only-tm" id="asof-tm"><span class="wide">Prices to the close of </span><span class="slim">Close of </span><b>Mon 4 Jan<span class="wide"> 2027</span></b></span><span class="only-small">'+was+'</span><span class="only-n1000">'+was+'</span>';
    ages('t','First view 4 January, made up; the rest 24 December.','Close of Thu 24 Dec 2026; the first view of 4 Jan 2027, made up');
    /* below the line "From here on the figures are the real ones" the date is theirs */
    const at=$('#asof-tm'),own=at.innerHTML,real=$('#newreal');let low=false;const which=()=>{const l=real.getBoundingClientRect().top<innerHeight*.45;if(l!==low){low=l;at.innerHTML=l?was:own}};addEventListener('scroll',which,{passive:true});addEventListener('resize',which);
    const dd=$$('.card.live .two dd');dd[0].textContent='+8.0%';dd[1].textContent='+7.4%';set('t-live','<b>Ahead in one of three finished months,</b> December. Too short to judge.');set('t-old','<b>To December, all of this was earned by the old rules for selling, in force until December 2026.</b>');
    set('n-day-t','4 January');const pair=(a,b)=>`<b>${a}</b><span><i class="key mkt" role="img" aria-label="market"></i>${b}</span>`;set('n-day',pair('+0.4%','+0.1%'));set('n-mon-t','January so far');set('n-mon',pair('+0.6%','+0.3%'));set('n-high','<b>0.2%</b>');
    set('t-line','The first list by the rules from January 2027 was bought on 31 December. <a href="#new">What is new</a>');
    MY[11]={m:'2026-12',a:3.4,b:-2.5,x:5.9,k:'L'};MY.push({m:'2027-01',a:.6,b:.3,x:.3,k:'L',run:1,to:'to the 4th'});$('#new').hidden=false;$('#newreal').hidden=false;$$('.q .ex.day').forEach(e=>e.textContent='24 Dec')}
}
/*END*/
const pick=v=>{if(v==='tm')delete document.documentElement.dataset.list;else document.documentElement.dataset.list=v;$$('input[name=list]').forEach(i=>i.checked=i.value===v);document.title='Portfolio: '+{tm:'Total Market',n1000:'Nifty 1000',small:'Smaller companies'}[v]};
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
if(['small','n1000'].includes(Q.get('list')))pick(Q.get('list'));
draw('',theDay);const fold=folds();fold();draw('t-months',tables);draw('',files);render();header();
$$('input[name=list]').forEach(i=>i.addEventListener('change',()=>change(()=>{pick(i.value);scrollTo({top:0,behavior:'instant'});render()},'Now showing another portfolio')));
phone.addEventListener('change',()=>{fold();render()});document.fonts.ready.then(()=>{$('#c-strip')._paint?.()});
slimBar();tabs();openIt();
/* on the narrowest phones the three results do not fit above the tabs: there the tabs come in when the results have passed them */
const tiny=matchMedia('(max-width:22.4em)'),wait=()=>{const c=$('.only-tm .cards');document.documentElement.classList.toggle('tabs-wait',tiny.matches&&!!c&&c.getBoundingClientRect().bottom>innerHeight-64)};
addEventListener('scroll',wait,{passive:true});addEventListener('resize',wait);wait();
