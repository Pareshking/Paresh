const NB='\u00a0',R='\u20B9',CRO=NB+'Cr';
/* other income: dots */
const HAT='radial-gradient(circle at 50% 50%,var(--ink) 0 1.15px,transparent 1.5px) 0 0/4.5px 4.5px';
/* everything of one share, made by src/newlook/figures/stock.py: DATA what is drawn, W its sentences, HUNDRED where each \u20B9100 of its sales goes (running costs, wear and
   interest, tax, what its business keeps; beside them other income), PAID what is paid for a year's profit then and now, MONEY what came in and went out,
   MIDDLE the middle company of its sector, RULES the lines of the rule, META the days and lists */
const co=FIGURES.co,known=!!FIGURES.DATA,{DATA={},W={},HUNDRED={},PAID={},MONEY={},MIDDLE={},RULES={},META={}}=FIGURES,RN=FIGURES.rn,D50=RN.buy+'-day average',D200=RN.keep+'-day average',LATEAVE=`The ${D200} is drawn from the ${ord(RN.drawn)} trading day on; the rule counts with it from the ${ord(RN.first)}.`/* the same words as stock_words.late_average */,PARTS=RN.parts.slice(0,-1).join(', ')+' and '+RN.parts.at(-1);$('[data-rn]').textContent=RN.buy+'-day';$('[data-rk]').textContent=RN.keep+'-day';
lateTop(FIGURES.due);
/* whole rupees that add up to 100: wear and interest, tax and what is kept are each rounded for themselves, so the picture says what the words say; the running costs, the largest part, take what the rounding leaves */
const whole=a=>{const r=a.slice(1).map(Math.round);return[100-r.reduce((x,y)=>x+y,0),...r]};
/* ---------- the page: draws one company at a time ---------- */
const U=new URLSearchParams(location.search),AS_OF=FIGURES.as_of,END=()=>{const p=D().px.at(-1);return p?addD(D().d0,p[0]):AS_OF}; // the last day the share has a price of
const D=()=>DATA[co],Wd=()=>W[co],CO=()=>Wd().on?'var(--yours)':'var(--ink)';
const mn=(v,t)=>(v<0?'\u2212':'')+t,inr=(v,p=0)=>mn(v,R+inIN(Math.abs(v),p)),inrs=inr,amt=(v,p=0,u='')=>v<0?'a loss of '+inr(-v,p)+u:inr(v,p)+u; // an amount never drops its minus; a loss is called one
const OI='other income less one-off costs',PAPER='rules on paper, no real money';
const n0=(v,p=0)=>mn(v,inIN(Math.abs(v),p));
const S3=s=>MON[+s.slice(5,7)-1].slice(0,3),pc=v=>v==null?NA:sg(v,Math.abs(v)<10&&Math.abs(v)%1?1:0),wp=v=>v==null?NA:Math.abs(v)>=1000?(v<0?'\u2212':'+')+Math.round(Math.abs(v)).toLocaleString('en-IN')+'%':sg(v+Math.sign(v)*1e-6,0),tp1=v=>v==null?NA:sg(v+Math.sign(v)*1e-6);
const Q3=e=>({'03':['January to March','Jan\u2013Mar'],'06':['April to June','Apr\u2013Jun'],'09':['July to September','Jul\u2013Sep'],'12':['October to December','Oct\u2013Dec']})[e.slice(5,7)];
const qn=e=>Q3(e)[0]+' '+e.slice(0,4),qs=e=>Q3(e)[1]+' '+e.slice(0,4),addD=(d0,k)=>iso(new Date(dt(d0).getTime()+k*864e5));
const twin=e=>(+e.slice(0,4)-1)+e.slice(4),qOf=e=>D().q.find(r=>r.e===e),TTM='Twelve months to '+META.ttm,TO_=t=>t?'to '+S3(D().q.at(-1).e)+' \u2019'+D().q.at(-1).e.slice(2,4):''; // the last quarter is the end of the twelve months
/* as filed and not compared: a one-off is in the quarter, or its tax was under 0 or over 60 of 100, so its profit without other income cannot be told. A bank is as filed by nature */
const nc=r=>!!r&&!!(r.odd||r.asfiled&&!Wd().lender),ncWhy=r=>r.odd?'a one-off is in it':r.asfiled==='tax'?'its tax was under 0 or over 60 of 100':'what its business alone made cannot be told';
/* two quarters stand side by side by one way of counting: one from the filing, beside one that has none, as our own file counts it. Whole crores give a per cent from ₹30 Cr a year before (40 for twelve months), a filing's own figures always */
const fit=(r,o)=>r&&o&&!o.told&&r.alt?{...r,...r.alt}:r,LEAST=30,sure=(r,o)=>!!(r.exact&&o.exact);
const steps=(lo,hi,n)=>{const r=(hi-lo)/n,p=10**Math.floor(Math.log10(r)),s=[1,2,2.5,5,10].map(k=>k*p).find(k=>k>=r);const a=[];for(let v=Math.ceil(lo/s)*s;v<=hi+1e-9;v+=s)a.push(+v.toFixed(6));return a};
const rc=(x,y,w,h,c,s='')=>`<rect class="${c}" x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${Math.max(0,w).toFixed(1)}" height="${Math.max(0,h).toFixed(1)}" ${s}/>`;
const hatch=(x,y,w,h,old)=>h<.6||w<.6?'':`<rect class="hat" x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${w.toFixed(1)}" height="${h.toFixed(1)}" style="fill:url(#hat${old?'o':''});stroke:var(--ink);stroke-opacity:${old?.5:1};stroke-width:1"/>`;
const shareDot=(x,y,r=6,open)=>`<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${r}" style="fill:${open?'var(--bg)':CO()};stroke:${open?CO():'var(--bg)'};stroke-width:${open?3.5:2.5}"/>`;
const mark=(x,y,w,h)=>`<rect x="${(x-2).toFixed(1)}" y="${(y-2).toFixed(1)}" width="${(w+4).toFixed(1)}" height="${(h+4).toFixed(1)}" rx="3" style="fill:none;stroke:var(--ink);stroke-width:2.5"/>`;
const pick=(x,y,w,h)=>`<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${w.toFixed(1)}" height="${h.toFixed(1)}" rx="4" style="fill:var(--soft);stroke:var(--ink2)"/>`;
/* under ten lakh rupees it is said in lakh, as on the Dashboard */
const traded_=v=>v>0&&v<.1?`${R}${Math.max(1,Math.round(v*100))}\u00a0lakh`:inr(v,v<10?1:0)+CRO;
/* a lakh crore and over as "\u20B91.22 lakh Cr", as the sentences have it (stock_words.crore) */
const crs=v=>Math.round(Math.abs(v))<1e5?inr(v)+CRO:mn(v,R+(Math.abs(v)/1e5).toFixed(Math.abs(v)>=999500?1:2)+NB+'lakh'+CRO);
/* the round figures at which a picture of bars gets its lines: two of them at the least, nought not among them */
const levels=(lo,hi)=>{for(let p=7;p>-2;p--)for(const k of [5,2,1]){const s=k*10**p,a=[];for(let i=Math.ceil(lo/s-1e-9);i<=hi/s+1e-9;i++)if(i)a.push(+(i*s).toFixed(1));if(a.length>1)return a}return[]};
const px2=v=>inr(v,Math.abs(v)%1>1e-9?2:0);
/* how wide a word of a picture is at the most, in the site's letters (figures of 16 px; the large ones of 24 px are narrower: 20.6) */
const wide=(t,px=16)=>[...t].reduce((s,c)=>s+(/[.,\s]/.test(c)?.24:/\d/.test(c)?.61:c==='%'?.79:/[a-z]/i.test(c)?.47:.53),0)*px;
const halo=`style="${HALO(5)}"`,zone=e=>{const w=$('#share .wrap').getBoundingClientRect();return w.left+parseFloat(getComputedStyle($('#share .wrap')).paddingLeft)};
/* the space between two lines, in two sets: where the first lies higher, and where the second does */
const between=(A,B)=>{const up=[],dn=[];let run=[],s=0;const end=()=>{if(run.length>1)(s>0?up:dn).push('M'+run.map(p=>p[0].toFixed(1)+' '+p[1].toFixed(1)).join('L')+'L'+run.slice().reverse().map(p=>p[0].toFixed(1)+' '+p[2].toFixed(1)).join('L')+'Z')};
  A.forEach((a,i)=>{const b=B[i];if(!b||b[1]==null){end();run=[];s=0;return}const d=Math.sign(b[1]-a[1])||s||1;if(s&&d!==s){const p=run.at(-1),k=(p[2]-p[1])/((p[2]-p[1])-(b[1]-a[1])),x=p[0]+(a[0]-p[0])*k,y=p[1]+(a[1]-p[1])*k;run.push([x,y,y]);end();run=[[x,y,y]]}s=d;run.push([a[0],a[1],b[1]])});end();return[up.join(''),dn.join('')]};

/* ================= 1. the price: a landscape. The dark ground is where today's rule sells: 20% under the one-year high, or both averages, whichever is higher that day. A share on no list has no such ground: its price stands on one plain foot ================= */
let span='365',over='none',nearRes=null;
function openRes(k){nearRes=k;$('#openres').innerHTML=`Open the result: ${qs(k)} <svg class="ic"><use href="#i-down"/></svg>`}
let room4=()=>{};
function life(){
  const none=!D().px.length;for(const e of [$('#c-life'),$('#life .picks'),$('#own .after'),$('#notes')])e.hidden=none;if(none)return; // no prices: the words above say it
  for(const [v,k] of [['market',4],['traded',5]]){const no=!D().px.some(p=>p[k]!=null);$(`[name=over][value=${v}]`).parentElement.hidden=no;if(no&&over===v){over='none';$('[name=over][value=none]').checked=true}}
  const d=D(),w0=Wd(),C=CO(),old=span==='all'&&!!d.n5,IX=old?'Nifty 500':'Nifty Total Market',all=d.px.map((r,i)=>({t:addD(d.d0,r[0]),c:r[1],e:r[2],f:r[3],n:old?d.n5[i]:r[4],v:r[5],s:r[6]??null})),end=all.at(-1),stk=new Set(d.stuck),res=new Map(d.rd.map(r=>[r[2],r]));
  const spanN=span==='all'?1e9:+span;let P=span==='all'?all:all.filter(p=>p.t>=addD(end.t,-span));const P0=P;if(over==='market')P=P.filter(p=>p.n!=null);
  const notes=w0.notes.map((n,i)=>({t:n[0],k:i+1,s:noteLine(n[2])})).filter(n=>n.t>=P[0].t),hiT=P.reduce((a,p)=>p.c>=a.c?p:a).t;
  /* one close a week where the line is long, and where it begins with one a week (the smaller companies before October 2024): a year is as wide as the next */
  const long=spanN>1e8&&(dt(end.t)-dt(P[0].t))/864e5>2200||P.length>30&&P.slice(1,11).filter((p,i)=>dt(p.t)-dt(P[i].t)>4.5*864e5).length>5,wk_=t=>Math.floor((dt(t)/864e5+3)/7);if(long)res.clear();
  if(long)P=P.filter((p,i)=>i===P.length-1||i===0||wk_(p.t)!==wk_(P[i+1].t)||p.t===hiT||p.t===d.first||notes.some(n=>n.t===p.t));
  else if(P.length>1100){const k=Math.ceil(P.length/900);P=P.filter((p,i)=>i%k===0||i===P.length-1||i===0||res.has(p.t)||p.t===hiT||p.t===d.first||notes.some(n=>n.t===p.t))}
  const N=P.length,p1=P.find(p=>p.n!=null)??P[0],n1=p1.n,M=over==='market',A=over==='none'||over==='traded',S=w0.on&&!M,mk=P.map(p=>p.n==null?null:p.n/n1*p1.c),fi=new Map(notes.map(n=>[P.findIndex(p=>p.t>=n.t),n]));
  const ev=v=>w0.stuck?'about '+inr(Math.round(v/10)*10):inr(v),ab=(a,b,t)=>Math.abs(a/b-1)<.01?['','at','its '+t]:['',un((a/b-1)*100,0),(a>b?'above':'below')+' its '+t];
  const nt=new Map([...fi].map(([i,n])=>[P[i].t,n])),tip_=(i,ov=over)=>tipP(P[i],ov),tipP=(p,ov)=>{const r=res.get(p.t),x=[[C,inr(p.c,p.c<1000?2:0),'a share']],tm=k=>k>=11?n0(k,k<100?1:0)+' times':sm((k-1)*100);if(ov!=='market'&&P[0].c>0)x.push(['',tm(p.c/P[0].c),'since '+day(P[0].t,{y:1})]);
    if(ov==='market'){x.push([C,tm(p.c/p1.c),'since '+day(p1.t,{y:1})],['var(--mkt)',tm(p.n/n1),IX])}
    else{if(w0.on)x.push(p.s==null?['','no selling line',`yet: it needs ${RN.minhigh} trading days`]:['var(--sells)',inr(p.s,p.s<20?2:0),'its selling line','bx gx']);
      if(ov==='fifty')x.push(p.f==null?['','no '+D50,`yet: it needs ${RN.first} trading days`]:['var(--ink)',inr(p.f,p.c<20?2:0),D50,'thin']);
      else if(ov==='traded')x.push(['var(--ink2)',p.v==null?NA:traded_(p.v),p.t<=d.tw?'traded a day, average of that week':'traded that day','bx']);
      else x.push(p.e==null?['','the '+D200,`is drawn from the ${ord(RN.drawn)} trading day on`]:w0.on?['var(--ink)',p===end?ev(p.e):inr(p.e,p.c<20?2:0),D200,'thin']:ab(p.c,p.e,D200))}
    if(r)x.push(['var(--fill)',tp1(r[3]),'on the trading day after the result of '+qs(r[0]+'-30'),'bx']);else if(nt.has(p.t))x.push(['','Note '+nt.get(p.t).k+':',nt.get(p.t).s]);else if(stk.has(p.t))x.push(['var(--fill)','stuck','one price all day','bx']);return{h:day(p.t,{y:1,wd:1}),r:x}};
  const led=P.filter((p,i)=>mk[i]>p.c*1.04).length>mk.filter(v=>v!=null).length*.06,byAvg=P.some(p=>p.s!=null&&p.e!=null&&p.f!=null&&Math.abs(p.s/Math.min(p.e,p.f)-1)<.002),any=[...res.keys()].some(t=>t>=P[0].t),opens=r=>d.q.some(q=>q.e.slice(0,7)===r[0]),open1=[...res.values()].some(r=>r[2]>=P[0].t&&opens(r)),
    dark='the stepped edge is its selling line, under which the rule would sell: '+RN.high+'% below the one-year high'+(byAvg?' or, where that is higher, its '+D200:'')+(P[0].t>=RN.since?'.':`. It counts since the check of ${longDay(RN.since)} ${RN.since.slice(0,4)}; before that day there was another.`);
  /* the picture begins just under the lowest price, not at \u20B90: said where that makes a fall look larger than it is (a share that rose tenfold in the picture begins near enough) */
  const cut=Math.min(...P.map(p=>p.c))>Math.max(...P.map(p=>p.c))*.1;
  /* why one share's picture is orange with a dark ground and another's is not (S435: the user asked) */
  const why=w0.on?'orange, because it is in the paper portfolio. ':/not known just now/.test(w0.rule)?'no selling line, because we do not know just now whether a paper portfolio holds it; a share in one is drawn in orange. ':'no selling line, because it is not in the paper portfolio; a share in it is drawn in orange. ',up=q=>q.replace(/^./,c=>c.toUpperCase());
  const HOW={none:why+(w0.on?up(dark)+(end.e==null?' '+LATEAVE:` Thin line: the average of ${RN.keep} days, in which recent days count more.`):end.e==null?LATEAVE:`The thin line is the average price of ${RN.keep} days, in which recent days count more.`),fifty:why+(w0.on?up(dark)+' ':'')+`The thin line is the average price of ${RN.buy} days, in which recent days count more; the rule buys only above it.`,market:'blue is the '+IX+', set to the same start'+(old?': the Nifty Total Market began in October 2021.':'.')+(led?' Where the space between is blue, the market leads.':''),traded:why+(w0.on?up(dark)+' ':'')+'The pale bars at the foot are the rupees traded that day, cut off on the few busiest.'+(P[0].t<=d.tw?` Up to ${day(d.tw,{y:1})} each day has the average of its week: of those days we have the week\u2019s money only.`:'')},OV=Object.keys(HOW);
  frame($('#c-life'),{n:N,read:'Read the price day by day',label:`The price of ${w0.full}, ${longDay(P[0].t)} ${P[0].t.slice(0,4)} to ${longDay(end.t)} ${end.t.slice(0,4)}`,tip:tip_,
    turns:OV.map(k=>howto(HOW[k].replace(/^./,q=>q.toLowerCase())+(cut?' The scale starts above \u20B90, so a fall looks larger than it is.':'')+(any?` Yellow: results days${open1?'; touch one, then open it':''}.`:''))),on:OV.indexOf(over),
    table:{head:['Day','Price',...(w0.on?['Selling line']:[]),D200,D50,'Traded, \u20B9 Cr'],rows:P.filter((p,i)=>i%Math.max(1,Math.round(N/60))===0||i===N-1).reverse().map(p=>[day(p.t,{y:1}),inr(p.c,2),...(w0.on?[p.s==null?NA:inr(p.s,p.s<20?2:0)]:[]),p.e==null?NA:p===end?ev(p.e):inr(p.e,p.c<20?2:0),p.f==null?NA:inr(p.f,p.c<20?2:0),p.v==null?NA:n0(p.v,1)])},
    draw(w){
      /* the third part: the month our closes of it begin, where it may have stood higher before; "step": by our own measure of an action since; no figure where our records do not agree */const AH=d.ath&&d.ath.map((v,i)=>i===2&&v==='step'?null:v),top_=d.ath?.[2]==='step'?'all-time high by our count':AH&&AH[2]?`highest since ${MON[+AH[2].slice(5,7)-1]} ${AH[2].slice(0,4)}`:'all-time high',ph=w<700,tell=!!AH&&!(ph&&AH[2])/* a phone has no room for "since": the sentence over the picture says it */,out=tell&&AH[1]<P[0].t,pad=zone(),h=ph?424:w<1100?520:600,G=over==='traded'?(ph?130:170):ph?84:112,top=(ph?44:64)+(out&&ph?18:0),Rr=w-(ph?84:pad+(w<1100?100:140)),bot=h-34;
      /* every line of the picture lies in it: the market's may run far under the price, an average far over it */const lo=Math.min(...P.map((p,i)=>Math.min(p.c,M?mk[i]??1e9:1e9,S?p.s??1e9:1e9,A?p.e??1e9:1e9,over==='fifty'?p.f??1e9:1e9))),mx=Math.max(...P.map((p,i)=>Math.max(p.c,M?mk[i]:0,A?p.e??0:0,over==='fifty'?p.f??0:0))),fy=h-G+(ph?8:12),y=v=>top+(mx-v)/(mx-lo||1)*(h-G-top),x=i=>i/(N-1)*Rr;
      const Y=P.map((p,i)=>[x(i),y(p.c)]),line=k=>P.map((p,i)=>[x(i),p[k]==null?null:y(p[k])]).filter(p=>p[1]!=null),E=A?line('e'):[],F=over==='fifty'?line('f'):[],MK=M?P.map((p,i)=>[x(i),y(mk[i])]):[];
      const gy=P.map(p=>S&&p.s!=null?y(p.s):fy),edge=S?P.map((p,i)=>[x(i),gy[i]]).filter((q,i)=>P[i].s!=null):[];
      let g_='M0 '+gy[0].toFixed(1);gy.forEach((v,i)=>{if(i&&P[i].s!=null&&P[i-1].s==null&&S)g_+=`H${x(i).toFixed(1)}`;g_+=`L${x(i).toFixed(1)} ${v.toFixed(1)}`});
      const ground=`${g_}V${fy.toFixed(1)}H${w}V${h}H0Z`;   // it ends at the last day; to its right only the foot goes on
      /* words stand only where no line runs: tries places along a level or a line, first free one wins */
      /* at least two marks, three where they fit: a scale with one mark says nothing (ITC: only ₹400) */const inn_=v=>y(v)>top-20&&y(v)<fy-4,av=[ph?3:4,5,7].map(n=>steps(lo,mx,n).filter(inn_)).find((a,i,all)=>a.length>2||i===all.length-1);
      const boxes=[...fi.keys()].map(i=>{const X=Math.max(12,Math.min(x(i),Rr));return[X-3,X+3,0,h]}),lines=[Y,E,F,MK,edge,...(S?[[[Rr,gy[N-1]],[Rr,fy]]]:[])].filter(q=>q.length),grid=av.map(v=>[[0,y(v)],[Rr,y(v)]]);
      const ih=P.findIndex(p=>p.t===hiT);let hiL='';if(ih<N-1&&(AH||span!=='all')/* over its whole life that is the high our records do not agree on */){const hx=x(ih),l=hx<w*.35,an=l?'start':hx>Rr-90?'end':'middle',X=l?Math.max(hx,ph?8:pad):hx,of={183:'6 months',365:'12 months',1096:'3 years',1826:'5 years'}[span]??'years'/* as far back as the market's index goes */,y0=Y[ih][1],a1=out?`${top_} ${inr(AH[0])}, ${day(AH[1],{y:1})}`:'',t2=out?`of these ${of}, ${day(hiT,{y:1})}${ph?'':'; '+a1}`:(!(AH&&hiT===AH[1])&&span!=='all'?`of these ${of}, `:'')+day(hiT,{y:1})+(tell&&hiT===AH[1]?', the '+top_:'');const t1=px2(P[ih].c)+(w0.few?', highest of these':', highest close'),bw_=Math.max(16*8,wide(t1)+4,t2.length*7,ph&&out?a1.length*7:0),x0_=an==='start'?X:an==='end'?X-bw_:X-bw_/2,
        /* on a narrow phone the longest of the lines is as wide as the picture: they begin where all of it is seen */tw_=Math.max(wide(t1),wide(t2,15),wide(a1,15))+6,in_=!ph||(an==='start'?X+tw_<=w:an==='end'?X>=tw_:X-tw_/2>=0&&X+tw_/2<=w),a_=in_?an:'start',X_=in_?X:Math.max(4,Math.min(an==='start'?X:an==='end'?X-tw_:X-tw_/2,w-tw_)),xb=in_?x0_:X_;
        /* no line runs through these words: they go up until none does, and where there is no such place they get the page's colour as their ground */
        const b_=xb+Math.max(bw_,in_?0:tw_),t_=y0-(ph&&out?64:50),cut_=d=>[E,F,MK].some(L=>L.some((q,i)=>{const n=L[i+1]||q;return n[0]>xb-5&&q[0]<b_+5&&Math.max(q[1],n[1])>t_-d-4&&Math.min(q[1],n[1])<y0-5-d}));let up=0;while(cut_(up)&&t_-up>-20)up+=3;const no_=t_-up<=-20;if(no_)up=0;const Y0=y0-up;
        hiL=(no_?rc(xb-4,t_,b_-xb+8,y0-9-t_,'sky'):'')+(up&&hx<xb?`<path d="M${Math.max(1,hx).toFixed(1)} ${(y0-4).toFixed(1)}V${(Y0-30).toFixed(1)}H${(xb-5).toFixed(1)}" style="fill:none;stroke:var(--ink);stroke-width:1.5"/>`:VL(hx,y0-4,Y0-12,'stroke:var(--ink);stroke-width:1.5'))+T(X_,Y0-(ph?out?49:31:34),t1,'hd',a_,halo)+T(X_,Y0-(ph&&out?33:16),t2,'',a_,halo)+(ph&&out?T(X_,Y0-16,a1,'',a_,halo):'');boxes.push([xb,b_,t_-up,Y0-8])}
      const free=(a,b,t,u,over_)=>!boxes.some(q=>a<q[1]+4&&b>q[0]-4&&t<q[3]+2&&u>q[2]-2)&&u<fy+2&&(over_?lines:[...lines,...grid]).every(L=>L.every((q,i)=>{const n=L[i+1]||q;if(n[0]<a-7||q[0]>b+7)return true;return Math.max(q[1],n[1])<t-3||Math.min(q[1],n[1])>u+3}));
      /* how much of a word lies on the dark ground: a word wholly on it or wholly off it can be read; only where there is no such place may it lie on both, and then it gets the colour of most of it and a rim */
      const darkAt=(a,b,t)=>{const v=S?gy.filter((_,i)=>x(i)>=a&&x(i)<=b):[];return v.length?v.filter(q=>q<t).length/v.length:0},inDark=(a,b,t)=>darkAt(a,b,t)>.5,both_=(a,b,t)=>{const q=darkAt(a,b,t);return q>0&&q<1};
      const put_=(t,cls,tw,at,right)=>{for(const any of [0,1])for(const offs of[[-9,18],[-26,36],[-44,54]])for(let k=0;k<160;k++)for(const off of offs){const a=right?Rr-tw-10-k*8:pad+k*8;if(a<4||a+tw>Rr-6)continue;const yy=at(a,a+tw,off);if(yy==null||yy<14||!any&&both_(a,a+tw,yy-5))continue;if(free(a,a+tw,yy-14,yy+4)){boxes.push([a,a+tw,yy-14,yy+4]);return`<g class="${inDark(a,a+tw,yy-5)?'night':''}">${T(a,yy,t,cls,'start',any&&both_(a,a+tw,yy-5)?halo:'')}</g>`}}return''};
      const along=L=>(a,b,off)=>{const s=L.filter(q=>q[0]>=a-6&&q[0]<=b+6).map(q=>q[1]);if(!s.length)return null;return off<0?Math.min(...s)+off+2:Math.max(...s)+off+1};
      let s=`<linearGradient id="lit" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="${top}" y2="${h-G}"><stop offset="0" style="stop-color:${C};stop-opacity:${w0.on?.8:.42}"/><stop offset="1" style="stop-color:${C};stop-opacity:${w0.on?.4:.12}"/></linearGradient><clipPath id="gnd"><path d="${ground}"/></clipPath>`+rc(0,-1,w,h,'sky'),both='',txt='';
      av.forEach(v=>{s+=H(0,Rr,y(v))});
      if(M){const[up,dn]=between(Y,MK);s+=`<path class="bnd full_" d="${up}" style="fill:url(#lit)"/><path class="bndm" d="${dn}"/>`}
      /* between the price and its selling line: how far it is from a sale. Without that line nothing is filled: the picture does not begin at \u20B90, and a ground down to its foot would show a fall of 18% as one of two thirds (ITC) */
      else if(S)s+=`<path class="bnd full_" d="${between(Y,P.map((p,i)=>[x(i),p.s==null?null:gy[i]]))[0]}" style="fill:url(#lit)"/>`;
      s+=`<path class="ground" d="${ground}"/>`+rc(0,fy,w,h-fy+1,'foot_');
      if(over==='traded'){const vs=P.map(p=>p.v||0).sort((a,b)=>a-b),vm=Math.min(vs.at(-1),vs[Math.floor(vs.length*.97)]*1.5),bw=Math.max(1,Rr/N*.7);s+=`<g class="night">`+P.map((p,i)=>p.v?(q=>rc(x(i)-bw/2,bot-q,bw,q,i===N-1?'now':'sect'))(Math.min(1,p.v/vm)*(G-52)):'').join('')+`</g>`}
      /* the level: since when it was this high */
      const i0=P.findIndex(p=>p.t===d.first),yl=y(end.c),lvl=d.first!==end.t&&!M;if(lvl)both+=H(d.first<P[0].t?0:x(i0),Rr,yl,'lvl');
      if(E.length)both+=`<path class="avg" d="${pathOf(E)}"/>`;if(F.length)both+=`<path class="fifty" d="${pathOf(F)}"/>`;if(M)both+=`<path class="line" d="${pathOf(MK)}"/>`;
      s+=`<g>${both}</g><g class="night" clip-path="url(#gnd)">${both}</g>${S?`<path class="rim" d="${g_}"/>`:''}<g class="draw"><path class="line life ${w0.on?'yours':''}" d="${pathOf(Y)}"/></g>`+(S?`<g class="night" clip-path="url(#gnd)"><path class="line life yours" d="${pathOf(Y)}"/></g>`:'');
      const cw=ph?7:7.4;
      if(lvl&&AH&&!(AH[2]&&d.first===d.d0)/* our first close of it is not the day it was first this high */){let g='';const X0=d.first<P[0].t?-1:x(i0);for(const t of['Its price was first this high on ','first this high on ','first on '].slice(ph?1:0).map(q=>q+day(d.first,{y:1}))){const tw=t.length*cw,a=X0-tw-10;if(X0>0&&a>6&&!both_(a,a+tw,yl)&&free(a,a+tw,yl-9,yl+9,true)){boxes.push([a,a+tw,yl-9,yl+9]);g=`<g class="${inDark(a,a+tw,yl)?'night':''}">${T(a,yl+5,t,'nm','start',halo)}</g>`}else g=put_(t,'nm',tw,(a,b,off)=>off>-10&&off<20?yl+off+1:null);if(g)break}txt+=g}
      if(E.length&&end.e!=null){const t=D200+' '+ev(end.e);const on=along(E),off_=(a,b,o)=>{const q=on(a,b,o);return q!=null&&lvl&&Math.abs(q-5-yl)<10?null:q};      /* never on the level's line */
        txt+=put_(t,'',t.length*(cw-.4),off_,true)||put_(t,'',t.length*(cw-.4),on,true)}
      if(F.length){const t=D50+' '+inr(end.f),on=along(F);txt+=put_(t,'nm',t.length*cw,(a,b,o)=>{const q=on(a,b,o);return q!=null&&lvl&&Math.abs(q-5-yl)<10?null:q},true)||put_(t,'nm',t.length*cw,on,true)}
      /* years or months along the foot */
      let foot='',lx=-99;const yr=(dt(end.t)-dt(P[0].t))/864e5>800,cutT=yr?4:7,ts=P.map((p,i)=>i).filter(i=>i&&P[i].t.slice(0,cutT)!==P[i-1].t.slice(0,cutT)),ys=yr?ts:[],each=Math.max(1,Math.ceil((ph?49:56)/Math.min(...ys.slice(1).map((i,k)=>x(i)-x(ys[k])),999)));/* the month the line begins in has its name too, with the year; a first year only where it has the room */
      const i1=ts.filter(i=>x(i)<14).at(-1)??0,t1_=(yr?'':S3(P[i1].t)+'\u00a0')+P[i1].t.slice(0,4),nx=ts.find(i=>i>i1),r1=!yr||nx==null||x(nx)>wide(t1_,14)+26?wide(t1_,14)+9:0;if(r1)foot+=T(4,h-10,t1_,yr?'':'n','start');
      P.forEach((p,i)=>{const k=p.t.slice(0,cutT),q=i?P[i-1].t.slice(0,cutT):k;if(k!==q){foot+=VL(x(i),bot,bot+5,'stroke:var(--ink2);stroke-width:1');const t=yr?k:k.endsWith('-01')?(ph?'':'Jan ')+k.slice(0,4)/* a year begins: its figure stands there, on the phone in the place of the month */:S3(k+'-01');if((yr?ys.indexOf(i)%each===0:x(i)-lx>(ph?42:64))&&x(i)<w-40&&(!r1||x(i)-wide(t,14)/2>r1)){foot+=T(Math.max(x(i),x(i)<34?8:0),h-10,t,k.endsWith('-01')&&!yr?'n':'',x(i)<34?'start':'middle');lx=x(i)}}});
      foot+=H(0,Rr,bot,'base');P.forEach((p,i)=>{if(res.has(p.t))foot+=rc(x(i)-2,bot-12,4,12,'due')});
      /* two notes on neighbouring days: their numbers stand side by side, each line ends at its own day */
      const NX=[...fi.keys()].map(i=>Math.max(12,Math.min(x(i),Rr)));for(let q=0;q<9;q++)for(let k=1;k<NX.length;k++){const d=(23-NX[k]+NX[k-1])/2;if(d>.05){NX[k-1]-=d;NX[k]+=d}}if(NX[0]<12){NX.forEach((v,k)=>NX[k]=Math.max(v,12+k*23))}
      [...fi].forEach(([i,n],k)=>{const X=Math.max(12,Math.min(x(i),Rr)),b=Math.max(Y[i][1],gy[i]);s+=VL(X,Y[i][1],b,'stroke:var(--ink);stroke-width:1.25');foot+=VL(X,b,bot-36,'stroke:var(--ink2);stroke-width:1.25')+rc(NX[k]-10,bot-36,20,20,'now','rx="4"')+T(NX[k],bot-21,n.k,'inv','middle')});
      s+=`<g class="night">${foot}</g>`+txt;
      /* right of the last day: the price, and the price at which the rule sells; then the rupees of the scale where they have room */
      const RX=Rr+(ph?13:18),R_=[],lab=(y0,a)=>{a.forEach(([t,c,dy],i)=>{y0+=dy;s+=T(RX,y0,t,c,'start');R_.push([y0-(i?12:16),y0+3,i?RX+wide(t,15):w])})};
      const pl=[[ph?inr(end.c,0):px2(end.c),ph?'hd':'bg',0],[w0.stuck?'stuck':ih===N-1?w0.few||AH&&AH[0]>end.c*1.0005?ph?day(end.t).replace('\u00a0',' '):'the highest of these':ph?'highest':'its highest close':day(end.t).replace('\u00a0',' '),'',ph?17:20]],sl=S&&end.s!=null?[[inr(end.s),'hd',0],...(ph?[['its selling','',16],['line','',15]]:[['its selling line','',18]])]:null,ht=a=>a.reduce((q,k)=>q+k[2],0);
      let py=yl+(ph?5:7);if(!sl||end.s<=end.c)py=Math.min(py,fy-ht(pl)-8);
      if(sl){const up=end.s>end.c;let sy=gy[N-1]+(up?5:5);if(up){sy=Math.min(sy,py-(ph?16:24)-ht(sl)-8);py=Math.min(py,fy-ht(pl)-8);sy=Math.min(sy,py-(ph?16:24)-ht(sl)-6)}else{sy=Math.max(sy,py+ht(pl)+(ph?22:26));if(sy+ht(sl)>fy-6){const k=sy+ht(sl)-fy+6;sy-=k;py=Math.min(py,sy-ht(pl)-(ph?22:26))}}
        s+=`<path d="M${Rr} ${gy[N-1].toFixed(1)}H${Rr+(ph?9:14)}" style="fill:none;stroke:var(--ink);stroke-width:1.5"/>`;lab(sy,sl)}
      s+=shareDot(Rr,yl,ph?7:9,w0.stuck);lab(py,pl);
      if(M){const my=MK[N-1][1];let ly=my+5;if(ly>py-(ph?18:26)&&ly-14<py+ht(pl)+4)ly=my<yl?py-(ph?22:30):py+ht(pl)+20;s+=T(RX,ly,ph?(old?'Nifty 500':'Market'):w<1100?IX.replace('Nifty Total','Total'):IX,'v','start','style="fill:var(--mkt-t)"');R_.push([ly-14,ly+4,w])}
      /* a mark is left out only where it would touch those words; beside the price itself it would say the same again */
      const xr=ph?w-8:w-pad;av.forEach(v=>{const yy=y(v)+5,a=xr-wide(inr(v),14);if(!R_.some(q=>yy+3>q[0]-1&&yy-11<q[1]+1&&a<q[2]+10))s+=T(xr,yy,inr(v),'','end')});
      if(cut)s+=`<g class="night">${(ph?['starts','above \u20B90']:['starts above \u20B90']).map((t,i)=>T(xr,fy+19+i*15,t,'','end')).join('')}</g>`;
      /* the highest close of the picture, and the highest ever where that lies outside */
      s+=hiL;
      /* from where the dark is the larger part of what lies under the phone's tabs, at the left */const half=gy.filter((v,i)=>x(i)<250).sort((a,b)=>a-b);
      return{h,svg:s+'<g class="cur"></g>',x,top:0,bot:h,lies:[['deep',half[half.length>>1]??fy,h]],cur:i=>{let b=null;P.forEach((p,k)=>{if(res.has(p.t)&&Math.abs(x(k)-x(i))<14&&(b==null||Math.abs(k-i)<Math.abs(b-i)))b=k});if(b!=null&&opens(res.get(P[b].t)))openRes(res.get(P[b].t)[0]+'-30');
        return VL(x(i),0,gy[i])+`<g class="night">${VL(x(i),gy[i],bot)}${b!=null?rc(x(b)-3.5,bot-17,7,17,'due'):''}</g>`+(M?tip(x(i),MK[i][1],'var(--mkt)'):over==='fifty'&&P[i].f!=null?tip(x(i),y(P[i].f),'var(--ink)'):'')+tip(x(i),Y[i][1],C)}}}});
  $('#c-life .under').classList.add('night','darkink');
  /* the reading keeps the room of the longest one of all four choices: a press on the choices under the picture moves nothing */
  room4=()=>{const f=$('#c-life'),rd=$('.rd',f);if(!rd)return;rd.style.removeProperty('block-size');const cs=getComputedStyle(rd),pb=parseFloat(cs.paddingTop)+parseFloat(cs.paddingBottom),wd=rd.getBoundingClientRect().width-parseFloat(cs.paddingLeft)-parseFloat(cs.paddingRight),box=el('div');let H_=0;
    const four=OV.filter(k=>k!=='market'||n1).map(k=>{const all=el('div','rd-all'),A=P0.filter(p=>k!=='market'||p.n!=null).map(p=>tipP(p,k)).map(q=>[q,q.h.length+q.r.reduce((a,r)=>a+r[1].length+r[2].length,0)]).sort((a,b)=>b[1]-a[1]),most=Math.max(0,...A.map(([q])=>q.r.length));   // the longest, and every reading with the most parts (the results days): under set columns those can need a line more
      A.filter(([q],i)=>i<14||q.r.length===most).slice(0,60).forEach(([q])=>{const e=el('p','rd num');e.append(el('b','',q.h),...q.r.map(r=>{const s=el('span');if(r[0])s.append(el('i',r[3]||''));s.append(el('strong','',r[1]),document.createTextNode(' '+r[2]));return s}));all.append(e)});all.style.cssText=`inline-size:${wd}px;contain:strict`;return all});
    box.style.display='contents';box.append(...four);f.append(box);
    const V=four.map(all=>{const m=[0,0,0];[...all.children].forEach(e=>e.querySelectorAll('span').forEach((s,c)=>{if(c<3)m[c]=Math.max(m[c],s.getBoundingClientRect().width)}));return m});
    four.forEach((all,i)=>V[i].forEach((m,c)=>all.style.setProperty('--w'+c,Math.min(Math.ceil(m),wd)+'px')));
    four.forEach(all=>all.childNodes.forEach(e=>H_=Math.max(H_,e.getBoundingClientRect().height)));box.remove();
    rd.style.setProperty('block-size',Math.ceil(H_+pb)+'px')};QUEUE.do($('#c-life'),()=>room4());
  const lr=d.q.filter(r=>r.a).at(-1)??d.q.at(-1);$('.openres').hidden=!lr;if(lr)openRes(nearRes&&d.q.some(r=>r.e.slice(0,7)===nearRes.slice(0,7))?nearRes:lr.e);
}
/* a span as a figure, for heads and under bars; in sentences it stays words (S437) */
const noteLine=t=>String(t??'').split(/\.(?:\s|<|$)/)[0].replace(/<[^>]*>/g,'')/* what happened that day, in the words of the note under the picture */,SP=m=>m===12?'1Y':m+'M',SPW=t=>({'1 month':'1M','3 months':'3M','6 months':'6M','12 months':'1Y'})[t]||t;
const sm=v=>v==null?NA:Math.abs(v)<1||Math.abs(v)%1===.5?tp1(v):wp(v);
/* a held share: the rules that sell it at this close, or how far away the nearest price is. Three rules, each looked at: 20% under the high, both averages, past 90th */
function selling(){
  const d=D(),e=d.px.at(-1),c=e?.[1],wk=d.week.at(-1),both=e&&e[2]!=null&&e[3]!=null&&c<Math.min(e[2],e[3]),out=[];if(e?.[6]==null)return null;
  if(Wd().offlist)return{out:['<b>It is no longer in its index:</b> '+Wd().goes],gap:0};
  if(c<(1-RN.high/100)*d.hi[0])out.push(`<b>${un((1-c/d.hi[0])*100,0)}</b> below its high; the rule sells at ${RN.high}%`);
  if(both)out.push(`<b>Below its ${D200}:</b> `+Wd().goes);
  if(wk&&wk[1]>RN.line)out.push(`<b>${ord(wk[1])} of the shares the rule counts, past ${ord(RN.line)}:</b> ${Wd().goes}`);
  return{out,gap:(1-e[6]/c)*100}}
/* its sector in small letters; '' where the exchange's files name none */
const SEC=()=>{const s=Wd().sec1;return s&&!/^not given$/i.test(s)?s:''};
/* share, sector, market over the periods it has */
function three(){
  const b=D().bars,stk=Wd().stuck,n=b.length,C=CO(),mk=b.some(r=>r[4]!=null),sc=!!SEC()&&b.some(r=>r[3]!=null),part=$('#c-three').closest('.part');part.hidden=!n;if(!n)return;
  frame($('#c-three'),{n,near:true,read:'Read the periods',label:'Share, sector and market over one, three, six and twelve months',
    tip:i=>({h:SPW(b[i][0])+', from '+day(b[i][1],{y:1}),r:[[C,sm(b[i][2]),stk?'this share, stuck':'this share',stk?'bx oo':'bx'],...(sc?[['color-mix(in srgb,var(--ink2) 68%,transparent)',sm(b[i][3]),Wd().sector,'bx']]:[]),...(mk?[['var(--mkt)',sm(b[i][4]),'Nifty Total Market','bx']]:[])]}),
    how:'this share first'+(stk?', in outline because its price is stuck':'')+(sc?', then its sector in grey':'')+(mk?', then the market in blue.':'.'),
    table:{head:['Over','This share',...(SEC()?[cap(Wd().sector)]:[]),'Nifty Total Market'],rows:b.map(r=>[SPW(r[0])+', from '+day(r[1],{y:1}),pc(r[2]),...(SEC()?[pc(r[3])]:[]),pc(r[4])])},
    draw(w,g){const h=w<600?236:340,top=28,bot=h-26,L=g,v=b.flatMap(r=>[r[2],...(sc?[r[3]]:[]),...(mk?[r[4]]:[])]),mx=Math.max(0,...v),mi=Math.min(0,...v),y=k=>top+(mx-k)/(mx-mi)*(bot-top-22),at_=levels(mi,mx),Rr=w-g-Math.max(0,...at_.map(k=>wide(sm(k),14)))-8,gw=Math.min(200,(Rr-L)/n),bw=Math.min(52,gw/3.7);let s=at_.map(k=>H(L,L+gw*n,y(k))+T(L+gw*n+6,y(k)+5,sm(k))).join('');const pts=[];
      b.forEach((r,i)=>{const c=L+gw*(i+.5),x0=c-bw*1.5-3;[Wd().on?'own'+(stk?' open':''):'now',sc?'sect':'',...(mk?['mark']:[])].forEach((k,j)=>{if(!k)return;const a=y(Math.max(0,r[2+j])),z=y(Math.min(0,r[2+j]));s+=rc(x0+j*(bw+3),a,bw,Math.max(2,z-a),k)});
        const nb=r[2]*r[3]>0&&Math.abs(r[3])>Math.abs(r[2])*.6;s+=T(nb?Math.max(x0+bw+1,wide(sm(r[2]))+1)/* not past the left edge of a narrow phone */:x0+bw/2,r[2]<0?y(r[2])+18:y(r[2])-8,sm(r[2]),'v',nb?'end':'middle',halo);s+=T(c,h-5,SPW(r[0]),'n','middle');pts.push([c,(top+bot)/2])});
      s+=H(L,L+gw*n,y(0),'base');return{h,svg:s+'<g class="cur"></g>',pts,top,bot,cur:i=>pick(L+gw*i+2,top-22,gw-4,bot-top+30)}}});
}
/* its place among those that pass, a week at a time: first at the top; a week it does not pass is a gap */
function place(){
  const p=D().week,N=p.length,last=p.findLastIndex(q=>q[1]!=null),no=N<2||last<0;$('#c-place').hidden=no;$('#placepart').classList.toggle('bare',no);if(no)return; // no week with a place: nothing to draw, the words say it
  const few=N<30,mxp=few?Math.max(90,...p.map(r=>r[1]||0)):Math.max(...p.map(r=>r[1]||0),100),C=CO(),st=Wd().stuck;
  frame($('#c-place'),{n:N,read:'Read its place week by week',label:'Its place among the shares that pass, week by week, first at the top',
    tip:i=>({h:day(p[i][0],{y:1}),r:p[i][1]==null?[['','no place:',p[i][3]]]:[[C,ord(p[i][1]),`of the ${p[i][2]} shares the rule counts`]]}),
    how:`higher is better; the first places stand wider apart${p.some(q=>q[1]==null)?'; grey, the weeks it did not pass':''}. Counted with today’s rule, each week over the shares that passed both filters${D().ranked>D().pass?'; today’s place also over those the portfolio holds':''}${few?'; '+({joined:'it is in this group only since ',young:'it has enough prices for a place only since '}[(D().begun||[])[0]]||'we have this group of companies only since ')+MON[+(D().begun?D().begun[1]:p[0][0]).slice(5,7)-1]:''}.`,
    table:{head:['Week to','Place','Of so many counted'],rows:p.slice().reverse().map((r,i)=>[day(r[0],{y:1}),r[1]==null?'none: '+r[3]:ord(r[1]),r[2]])},
    draw(w,g){const h=w<600?256:360,top=22,bot=h-28,L=g+38,now_=p[N-1][1],Rr=w-Math.max(g+46,g&&now_!=null?wide(ord(now_),20.6)+15:0)/* a place of three figures keeps inside a phone's screen */,y=v=>top+(Math.sqrt(v)-1)/(Math.sqrt(mxp*1.05)-1)*(bot-top),x=i=>L+i/(N-1)*(Rr-L);let s='';
      [1,...(few?[10]:[]),20,50,90,150,200].filter(v=>v<=mxp).forEach(v=>{const t=v===20||v===90;s+=t?H(L,Rr,y(v),'lvl'):H(L,Rr,y(v));s+=T(L-7,y(v)+5,ord(v),t?'n':'','end')});
      const runs=[],nots=[];let r=[];p.forEach((q,i)=>{if(q[1]==null){if(r.length)runs.push(r);r=[]}else r.push(i)});if(r.length)runs.push(r);
      const all_=p.flatMap((q,i)=>{const A=[x(i),q[1]==null?null:y(q[1])],n=p[i+1];if(!n||q[1]==null||n[1]==null)return[A];return[0,.25,.5,.75].map(k=>[x(i+k),A[1]+(y(n[1])-A[1])*k])}),spot=(t,yy)=>{const tw=t.length*6.4;for(const over of [0,1])for(const dy of [-7,18])for(let a=L+6;a+tw<Rr-6;a+=6)if(!nots.some(([c,z])=>yy+dy>bot-38&&c+z>a&&c-z<a+tw)&&all_.every(q=>q[1]==null?(over||q[0]<a-10||q[0]>a+tw+10):q[0]<a-9||q[0]>a+tw+9||q[1]<yy+dy-17||q[1]>yy+dy+6))return[a,yy+dy];return[L+6,yy-7]};let g0=null;p.forEach((q,i)=>{if(q[1]==null){g0??=i;if(i===N-1||p[i+1][1]!=null){const a=g0?x(g0-.5):x(0),b=i===N-1?Rr:x(i+.5);s+=rc(a,top,Math.max(5,b-a),bot-top,'pale edged');if(b-a>64){const k=i-g0+1,far=b-a>104;s+=T((a+b)/2,bot-24,far?'did not pass':'did not','','middle')+T((a+b)/2,bot-8,far?`in ${k} week${k===1?'':'s'}`:'pass','','middle');nots.push([(a+b)/2,far?46:28])}g0=null}}});
      runs.forEach(r=>{const Y=r.map(i=>[x(i),y(p[i][1])]);s+=`<path class="bnd" style="fill:${C}" d="${pathOf(Y)}L${Y.at(-1)[0].toFixed(1)} ${bot}L${Y[0][0].toFixed(1)} ${bot}Z"/><path class="line life ${Wd().on?'yours':''}" d="${pathOf(Y.length>1?Y:[Y[0],[Y[0][0]+2,Y[0][1]]])}"/>`});
      [[w<600?'buys to here':'buys down to here',20],[w<600?'keeps to here':'keeps down to here',90]].forEach(([t,v])=>{const q=spot(t,y(v));s+=T(q[0],q[1],t,'n','start',halo)});
      const e=p[N-1];s+=T(L,h-5,day(p[0][0],{y:1}))+T(Rr,h-5,day(p[N-1][0]).replace('\u00a0',' '),'','end');
      if(e[1]!=null)s+=shareDot(Rr,y(e[1]),8)+T(Rr+13,y(e[1])+6,ord(e[1]),'bg');else{const q=p[last],w1=ord(q[1])+', '+day(q[0]);const clear=nots.some(([c,z])=>c+z-2>x(last)-6-wide(w1)&&c-z+2<x(last))?bot-44:bot;s+=(last===N-2?T(x(last)-6,Math.min(clear+9,y(q[1]),...all_.filter(A=>A[1]!=null&&A[0]>x(last)-w1.length*8.4-10).map(A=>A[1]))-9,w1,'v','end',halo):T(Rr,top-7,'last '+w1,'v','end'))+T(Rr+6,top+(bot-top)*.52,'now:','n')+T(Rr+6,top+(bot-top)*.52+16,'no','')+T(Rr+6,top+(bot-top)*.52+31,'place','')}
      return{h,svg:s+'<g class="cur"></g>',x,top,bot,cur:i=>VL(x(i),top,bot)+(p[i][1]==null?'':tip(x(i),y(p[i][1]),C))}}});
}
/* ================= 2. what it earns ================= */
/* ₹100 of sales are the whole width of the page. The dark page runs out into the light: three parts are spent on the way, one arrives */
/* a loss, or a tax that came back, cannot be drawn as a part of ₹100: then no picture, and the words say it */
const all100=z=>!!z&&z[0].every(v=>v>=0);
function hundred(){
  const z=HUNDRED[co],hide=!all100(z);$('#c-hundred').hidden=$('#hundred').hidden=hide;if(hide)return;
  const V=whole(z[0]),N4=['Materials, people, power and all other running costs','Wear of its buildings and machines, and interest','Tax','Its business keeps'],N1=['running costs','wear, interest','tax','its business keeps'],oi=Math.max(0,Math.round(z[1]));
  const tp=i=>i<4?{h:N4[i],r:[['',R+V[i],'of each \u20B9100 it sells']]}:{h:cap(OI),r:[[HAT.replace(/--ink/g,'--page-ink'),R+oi,'more, beside the \u20B9100','hx']]};
  frame($('#c-hundred'),{n:oi?5:4,near:true,read:'Read where the 100 rupees go',label:`Of each 100 rupees of sales: ${V.map((v,i)=>v+' '+N1[i]).join(', ')}`,rest:{h:TTM,r:[['',crs(z[2]),'of sales, drawn as \u20B9100']]},tip:tp,
    how:'the whole width is \u20B9100 of sales. What is spent fades out; the full pillar is what is left.'+(oi?' Dotted: '+OI+', not in it.':''),
    table:{head:['Of each \u20B9100 of sales','Rupees'],rows:[...N4.map((n,i)=>[n,V[i]]),[cap(OI)+', beside it',oi||(z[1]<0?'under 0':'under 1')]]},
    draw(w){const ph=w<700,pad=zone(),h=ph?280:390,b=ph?74:92,side=(ph?12:Math.max(28,pad*.6))+7,U_=oi>30?(w-side)/(100+oi)/* other income larger than a third of the sales (VERANDA: three times) has to fit beside them */:(w-side-oi*w/100)/100,k4=100*U_,k3=k4-V[3]*U_,X=[0,V[0]*U_,(V[0]+V[1])*U_,k3],end=h-2;let s=`<linearGradient id="fade" x1="0" x2="0" y1="0" y2="1"><stop offset="0" class="pour1"/><stop offset=".25" class="pour1"/><stop offset="1" class="pour1" style="stop-opacity:0"/></linearGradient><linearGradient id="fadeline" x1="0" x2="0" y1="0" y2="1"><stop offset="0" style="stop-color:var(--ink2)"/><stop offset=".3" style="stop-color:var(--ink2)"/><stop offset="1" style="stop-color:var(--ink2);stop-opacity:0"/></linearGradient>`;
      s+=rc(0,b-1,w,h-b+2,'sky')+rc(0,-1,w,b+1,'ground');const D_=[ph?130:190,ph?96:136,ph?66:96];
      [0,1,2].forEach(i=>{const a=X[i]+(i?1.5:0),W1=V[i]*U_-(i?3:1.5),y1=b+D_[i],t=Math.min(W1*.12,ph?18:46);s+=`<path style="fill:url(#fade)" d="M${a.toFixed(1)} ${b-.5}C${a.toFixed(1)} ${(b+D_[i]*.6).toFixed(1)} ${(a+t).toFixed(1)} ${(y1-10).toFixed(1)} ${(a+t).toFixed(1)} ${y1}L${(a+W1-t).toFixed(1)} ${y1}C${(a+W1-t).toFixed(1)} ${(y1-10).toFixed(1)} ${(a+W1).toFixed(1)} ${(b+D_[i]*.6).toFixed(1)} ${(a+W1).toFixed(1)} ${b-.5}Z"/><path class="rimf" d="M${a.toFixed(1)} ${b-.5}C${a.toFixed(1)} ${(b+D_[i]*.6).toFixed(1)} ${(a+t).toFixed(1)} ${(y1-10).toFixed(1)} ${(a+t).toFixed(1)} ${y1}M${(a+W1).toFixed(1)} ${b-.5}C${(a+W1).toFixed(1)} ${(b+D_[i]*.6).toFixed(1)} ${(a+W1-t).toFixed(1)} ${(y1-10).toFixed(1)} ${(a+W1-t).toFixed(1)} ${y1}"/>`});
      /* what is kept comes through as a pillar with light on both sides, its words in it or, where it is thin, against it; other income is the dotted strip behind it */
      const cw=k4-k3-1.5;s+=rc(k3+1.5,b-1,cw,end-b+1,'ground keep')+`<path class="rim" d="M${(k3+1.5).toFixed(1)} ${b-1}V${end}M${k4.toFixed(1)} ${b-1}V${end}"/>`+`<g class="dawn">${oi?hatch(k4+5,end-(ph?96:130),oi*U_,ph?96:130):''}${H(0,w,end,'base')}</g>`;
      /* the names stand in the dark, over their part */
      const lab=(x,a,v,n,t='start')=>T(x,a,R+v,'bg',t)+T(x,a+20,n,'',t);
      /* each name ends before the next begins: where the parts are thin the first two take their short names, and then they stand side by side from the left, not each at its part */
      const x0=ph?16:pad,LONG='materials, people, power and all other running costs',SHORT='running costs',WEAR='machine wear, interest',w14=t=>wide(t,14),ends=t=>x0+Math.max(w14(t),wide(R+V[0],20.6))+12,a1=(X[1]+X[2])/2,a2=(X[2]+k3)/2;
      if(!ph&&V[2]*U_>=40&&V[1]*U_>=140&&ends(SHORT)<=a1-w14(WEAR)/2)s+=lab(x0,36,V[0],ends(LONG)<=a1-w14(WEAR)/2?LONG:SHORT)+T(a1,36,R+V[1],'bg','middle')+T(a1,56,WEAR,'','middle')+T(a2,36,R+V[2],'bg','middle')+T(a2,56,'tax','','middle');
      else{let tx=Math.min(X[2]+4,k4-24);const[n0,n1]=[...(ph?[]:[[LONG,WEAR]]),[SHORT,WEAR],[SHORT,'wear, interest']].find(([a,c])=>ends(a)<=tx-10-w14(c)&&(!ph||w>=364||c!==WEAR))??[SHORT,'wear, interest'];tx=Math.max(tx,ends(n0)+w14(n1)+10);
        const f1=wide(R+V[1]),in_=V[1]>7&&a1+f1/2+6<=tx&&a1-f1/2-8>=x0+wide(R+V[0],20.6);s+=lab(x0,ph?28:36,V[0],n0)+T(in_?a1:tx-10,28,R+V[1],'v',in_?'middle':'end')+T(tx-10,48,n1,'','end')+T(tx,28,R+V[2],'v')+T(tx,48,'tax','')}
      const m=k3+1.5+cw/2,out_=cw<=(ph?46:170)&&k3<(ph?150:210)?k4+10:0;if(out_)/* no room left of the pillar: its words stand right of it, over the dotted strip */s+=`<g class="dawn">${ph?T(out_,end-130,R+V[3],'bg')+T(out_,end-111,'stays with its business','nm'):T(out_,end-196,R+V[3],'huge')+T(out_,end-171,'stays with its business','hd')+T(out_,end-149,'of each \u20B9100 it sells','')}</g>`;
      else if(ph){s+=cw>46?T(m,end-44,R+V[3],'bg','middle')+T(m,end-25,cw>110?'stays with it':'stays','nm','middle'):`<g class="dawn">${T(k3-8,end-44,R+V[3],'bg','end')}${T(k3-8,end-25,'stays with its business','nm','end')}</g>`}
      else s+=cw>170?T(k3+18,end-66,R+V[3],'huge')+T(k3+18,end-41,'stays with its business','hd')+T(k3+18,end-19,'of each \u20B9100 it sells','n'):`<g class="dawn">${T(k3-14,end-66,R+V[3],'huge','end')}${T(k3-14,end-41,'stays with its business','hd','end')}${T(k3-14,end-19,'of each \u20B9100 it sells','','end')}</g>`;
      const pts=[[V[0]*U_/2,b/2],[(X[1]+X[2])/2,b],[(X[2]+k3)/2,b],[m,h/2],[k4+5+oi*U_/2,end-40]];
      return{h,svg:s+`<g class="cur"></g>`,pts,top:0,bot:h,lies:[['deep',0,b+D_[0]*.45],['z1',b+D_[0]*.45,h]],cur:i=>i<3?rc(X[i]+2.5,b-7,V[i]*U_-5,7,'now'):i===3?`<rect x="${(k3+4).toFixed(1)}" y="${b}" width="${(cw-5).toFixed(1)}" height="${(end-b-4).toFixed(1)}" rx="3" style="fill:none;stroke:var(--ink);stroke-width:2.5"/>`:`<g class="dawn">${mark(k4+5,end-(ph?96:130),oi*U_,ph?94:128)}</g>`}}});
}
/* the last result against a year before, step by step. Small profits as amounts: in whole Cr no per cent is true */
function stepsOf(){const b0=D().q.at(-1),a=b0&&qOf(twin(b0.e)),b=fit(b0,a),ok=(v,r)=>v>=LEAST||r%1!==0;if(!a)return null;const g=(x,y)=>x>0&&y>0?(x/y-1)*100:null,bad=nc(b)?b:nc(a)?a:null;
  /* name, change, change as filed, a year before, now, for each share, stands as filed (or a small one in whole crores) */
  const rows=[['Sales',a.sales,b.sales],['Operating profit',a.op,b.op],['Before tax',a.pbt-a.oi,b.pbt-b.oi,ok(a.pbt,a.pbt)?g(b.pbt,a.pbt):null],['After tax',a.x,b.x,g(b.net,a.net)],['For each share',a.ex,b.ex,g(b.eps,a.eps)]].map((r,i)=>[r[0],g(r[2],r[1]),r[3]??null,r[1],r[2],i===4,i>2&&bad||i===1&&!ok(a.op,a.op)&&!ok(0,b.op)&&{whole:1}]).filter(r=>r[3]!=null&&r[4]!=null&&r[3]===r[3]&&r[4]===r[4]).map(r=>r[6]?[r[0],null,null,...r.slice(3)]:r);
  const loss=rows.some(r=>r[3]<=0||r[4]<=0);return{a,b,bad,loss,small:!sure(a,b)&&a.x<LEAST||loss,rows}}
function stepsC(){
  const f=$('#c-steps');f.hidden=false;if(Wd().lender){f.hidden=!D().rd.length;return D().rd.length?rdays(f):0}
  const o=stepsOf();if(!o){f.hidden=true;return} // no quarter a year before: nothing to compare
  /* what stands as filed is the filed figure on both sides, never the business's */
  const {bad,b:now}=o,FILED={'After tax':'net','For each share':'eps'},a=o.rows.map(r=>r[6]&&FILED[r[0]]?[r[0],null,null,o.a[FILED[r[0]]],now[FILED[r[0]]],r[5],r[6]]:r).filter(r=>r[3]!=null&&r[4]!=null),loss=a.some(r=>r[3]<=0||r[4]<=0),small=loss||(o.loss?!sure(o.a,now)&&o.a.x<LEAST:o.small),N=a.length,qN=qn(now.e),am=(r,v)=>r[5]?amt(v,2):amt(v,0,small?'':CRO),cr_=r=>small&&!r[5]?CRO:'',e_=a.at(-1),b0=D().q.at(-1),like_=!bad&&b0.ex!=null&&now.ex!=null&&b0.ex.toFixed(2)!==now.ex.toFixed(2)?` We do not have the filing of the year before, so both are counted by our file here: ${inr(now.ex,2)} for each share, by its own filing ${inr(b0.ex,2)}.`:'',why=bad?`${N>4?'After tax and for each share':'After tax'} it stands as filed and is not compared: in ${qn(bad.e)} ${ncWhy(bad)}.`:'';
  frame(f,{n:N,near:true,read:'Read the five steps',label:`${qN} against a year before: `+a.map(r=>r[0].toLowerCase()).join(', '),
    rest:{h:e_[0]+', '+qN,r:[['var(--ink)',am(e_,e_[4])+cr_(e_),e_[6]?'as filed':'without other income','bx'],['',am(e_,e_[3])+cr_(e_),'a year before']]},
    tip:i=>{const r=a[i];return{h:r[0]+', '+qN,r:[['var(--ink)',am(r,r[4])+cr_(r),r[6]?'as filed':i>1?'without other income':'in that quarter','bx'],['',am(r,r[3])+cr_(r),'a year before'],...(r[6]?[['','not compared',r[6].whole?'we have it in whole \u20B9 Cr':ncWhy(bad)]]:small?[]:[['',wp(r[1]),'on a year before'],...(r[2]==null?[]:[['',wp(r[2]),'as filed']])])]}},
    how:(loss?`full: ${qN}, in \u20B9 Cr; pale: a year before; an outline: a loss. Each pair has its own scale. A loss has no per cents.`:small?`full: ${qN}, in \u20B9 Cr; pale: a year before. Each pair has its own scale. The profits are too small for per cents: we have them in whole ₹ Cr.`:'the bars leave out other income; the thin line is the profit as filed.')+(why?' '+why:'')+like_,
    table:{head:['Step','A year before','Now',...(small?[]:['Change','As filed'])],rows:a.map(r=>[r[0],r[5]?inr(r[3],2):n0(r[3]),r[5]?inr(r[4],2):n0(r[4]),...(small?[]:[r[6]?'not compared':wp(r[1]),r[2]==null?NA:wp(r[2])])])},
    draw(w,g){const rh=w<600?50:62,h=rh*N,L=g,Rr=w-g;let s='';const pts=[];
      if(small){a.forEach((r,i)=>{const y0=i*rh+20,m=Math.max(Math.abs(r[3]),Math.abs(r[4]))||1,W1=(Rr-L)*(loss?.5:.8),bb=Math.abs(r[4])/m*W1,aa=Math.abs(r[3])/m*W1;s+=T(g,y0-4,r[0],'n')+rc(L+(r[3]<0?1:0),y0+2,aa,8,r[3]<0?'gap':'was')+rc(L+(r[4]<0?1:0),y0+12,bb,16,r[4]<0?'openb':'now')+T(L+Math.max(aa,bb)+10,y0+26,am(r,r[4]),'v')+T(w-g,y0-4,(i?''/* the first row says what the grey figure is of: it is of the same day in all */:loss&&w<350?'before ':'a year before ')+am(r,r[3]),'','end');pts.push([w/2,y0+12])});
        return{h,svg:s+'<g class="cur"></g>',pts,top:0,bot:h,cur:i=>pick(g+.5-6*(g<10),i*rh+.5,w-2*g-1,rh-4)}}
      const v=a.filter(r=>!r[6]).flatMap(r=>[r[1],r[2]??0]),mx=Math.max(0,...v),mi=Math.min(0,...v),Re=Rr-(mi<0&&mx>0?46:0),x=k=>L+(k-mi)/(mx-mi||1)*(Re-L);
      a.forEach((r,i)=>{const y0=i*rh+20;pts.push([w/2,y0+12]);if(r[6]){s+=T(g,y0-4,r[0],'n')+T(g,y0+20,r[6].whole?`${am(r,r[4])}, before ${am(r,r[3])}: too small for a per cent`:`as filed ${am(r,r[4])}, before ${am(r,r[3])}; not compared`,'');return}
        const A=x(Math.min(0,r[1])),B=x(Math.max(0,r[1])),up=r[1]>=0,ins=B-A>58;s+=T(g,y0-4,r[0],'n')+(r[2]!=null?T(w-g,y0-4,'as filed '+wp(r[2]),'','end'):'')+rc(A,y0+3,Math.max(2,B-A),26,r[5]?'now':'was');
        if(r[2]!=null)s+=VL(x(r[2]),y0,y0+32,'stroke:var(--bg);stroke-width:6')+VL(x(r[2]),y0,y0+32,'stroke:var(--ink);stroke-width:2.5');
        const past=g&&!up&&!ins&&A-8-wide(wp(r[1]))<2;s+=T(ins?(up?A+9:B-9):up||past?B+8:A-8,y0+22,wp(r[1]),ins&&r[5]?'inv':'v',up||past?'start':'end',past?halo:'')+VL(x(0),y0,y0+32,'stroke:var(--ink2);stroke-width:1.25')});
      return{h,svg:s+'<g class="cur"></g>',pts,top:0,bot:h,cur:i=>pick(g+.5,i*rh+.5,w-2*g-1,rh-4)}}});
}
function rdays(host){
  const a=D().rd.slice(-8),mv=D().mv.map(r=>Math.abs(r[1])).sort((p,q)=>p-q),o=D().ordinary?.[0]??(mv.length?+mv[mv.length>>1].toFixed(1):null)/* a share of under 60 trading days has no ordinary day */,n=a.length,wd=r=>r[0]+'-30';
  frame(host,{n,near:true,read:'Read the last results days',label:'The move of the trading day after each of the last results',rest:{h:'After '+qs(wd(a[n-1])),r:[['var(--ink)',tp1(a[n-1][3]),'in its price, '+day(a[n-1][2],{y:1}),'bx']]},
    tip:i=>({h:'After '+qs(wd(a[i])),r:[['var(--ink)',tp1(a[i][3]),'in its price, '+day(a[i][2],{y:1}),'bx']]}),
    how:'the change of the price in the trading day after each result.'+(o==null?'':` The band: ${+o.toFixed(1)}% up or down; half of its days move less.`),table:{head:['Result','Trading day','Its price'],rows:a.slice().reverse().map(r=>[qs(wd(r)),day(r[2],{y:1}),tp1(r[3])])},
    draw(w,g){const h=w<600?230:270,top=26,v=a.map(r=>r[3]),mx=Math.max(o,...v),mi=Math.min(-o,...v),low=q=>q<0&&top+(mx-q)/(mx-mi)*(h-44-top)>h-62,bot=h-44-(low(v[n-1])||low(v.reduce((m,q)=>Math.abs(q)>Math.abs(m)?q:m,0))?18:0)/* a figure under the lowest bar stands clear of the months (Concord Biotech: "\u221219.9%" over "Feb") */,y=k=>top+(mx-k)/(mx-mi||1)*(bot-top),L=g,Rr=w-g,gw=(Rr-L)/n,bw=Math.min(54,gw*.6);let s=o==null?'':rc(L,y(o),Rr-L,y(-o)-y(o),'pale edged'),pts=[];
      a.forEach((r,i)=>{const c=L+gw*(i+.5),A=y(Math.max(0,r[3])),B=y(Math.min(0,r[3]));s+=rc(c-bw/2,A,bw,Math.max(1.5,B-A),i===n-1?'now':'was');pts.push([c,(top+bot)/2]);s+=T(c,h-22,S3(r[2]),'','middle');if(!i||r[2].slice(0,4)!==a[i-1][2].slice(0,4))s+=T(c,h-5,r[2].slice(0,4),'n','middle')});
      const big=a.reduce((m,r,i)=>Math.abs(r[3])>Math.abs(a[m][3])?i:m,0);if(big<n-1&&(big<n-2||gw>=58)){const v=a[big][3];s+=T(Math.max(pts[big][0],L+24),v<0?y(v)+17:y(v)-8,tp1(v),'','middle',halo)}
      const zz=a[n-1];s+=H(L,Rr,y(0),'base')+`<g class="note">${T(Math.min(pts[n-1][0],Rr-24),zz[3]<0?y(zz[3])+17:y(zz[3])-8,tp1(zz[3]),'v','middle')}</g>`;
      return{h,svg:s+'<g class="cur"></g>',pts,top:0,bot:h,cur:i=>pick(L+gw*i+1,top-16,gw-2,bot-top+26)}}});
  if(host.id==='c-steps')host.prepend(el('h3','q dayafter','What the price did the day after each result'));
}
/* the pairs: each quarter beside its twins, or the years; other income dotted on top */
let by='q',what='share';
/* what is drawn and said of a quarter or a year: [the business's figure, the filed one]. What stands as filed (`asfiled`, figures/stock.py) has one figure, the filed one: what its business made of it cannot be told.
   One whose tax was under 0 or over 60 of 100 ('tax') is counted with 25, here as in the years and in the times of a year's profit on top (S459), and compared with nothing. Where outside owners hold
   a part of its companies the times and these pictures can still part: then the words under "What is paid for it?" name both figures (stock_words.two_counts) */
const asf=r=>!!r.asfiled&&(r.asfiled!=='tax'||!!r.odd),drawn=(r,k)=>{const v=val(r,k);return asf(r)?[v[1],v[1]]:v};
const WHAT=()=>({share:['Profit for each share, in rupees',2],net:['Whole profit, \u20B9 Cr',0],sales:[(Wd().lender?'Income':'Sales')+', \u20B9 Cr',0],m:['What its business keeps of each \u20B9100 it sells',1]});
const val=(r,k)=>k==='share'?[r.ex,r.eps]:k==='net'?[r.x,r.net]:k==='sales'?[r.sales,r.sales]:[r.mx,r.m];
/* settled.json P7: whole per cents; S364: below LEAST none from whole crores */
const growth=(a,b,base,min)=>b==null||a==null?null:b===0?(a>0?'from nothing':a<0?'to a loss':null):b<0?(a>0?'from a loss':'still a loss'):a<0?'to a loss':base<min?null:(a/b-1)*100>200?'over 3 times':wp((a/b-1)*100);
/* "Mar 2026" in full, and what the company's years are called: most end in March, some in December or September */
const S12=MON.map(m=>m.slice(0,3)),long3=e=>{const i=S12.indexOf(e.slice(0,3));return i<0?e:MON[i]+e.slice(3)},YEARS=()=>{const m=new Set(D().y.filter(r=>r.e!=='TTM').map(r=>r.e.slice(0,3)));return m.size===1?'years to '+long3([...m][0]):'its own years'};
let pairIdx=new Map();
/* one choice of the pairs: its bars, and what is read of each */
function pairsOf(isQ,k){
  const d=D(),wh=WHAT(),src=isQ?d.q.slice(-12):d.y,p=wh[k][1],fm=v=>v==null?NA:k==='sales'||k==='net'?inrs(v):inrs(v,p),all=isQ?d.q:d.y,prev=(r,n)=>{const o=all[all.indexOf(r)-n];return isQ&&o&&(dt(r.e)-dt(o.e))/864e5>95?null:o},bank=Wd().lender;
  const rows=src.filter(r=>drawn(r,k)[0]!=null);
  const cmp=(r,n)=>{const o=n===4?all.find(q=>q.e.slice(5)===r.e.slice(5)&&+q.e.slice(0,4)===r.e.slice(0,4)-1):prev(r,n);if(!o||r.e==='TTM'||(k!=='sales'||bank)&&(r.odd||o.odd)||k!=='sales'&&(nc(r)||nc(o)))return null;const a=val(fit(r,o),k)[0],b=val(o,k)[0];if(a==null||b==null)return null;if(k==='m')return Math.abs(a-b)<.05?'the same':(a>=b?'+':'\u2212')+R+Math.abs(a-b).toFixed(1);return growth(a,b,k==='sales'||sure(r,o)?1e9:o.x,isQ?LEAST:40)};
  const nm=r=>isQ?qn(r.e):r.e==='TTM'?TTM:'Year to '+long3(r.e);
  const tipOf=i=>{const r=rows[i],[a,b]=drawn(r,k),x=[['var(--ink)',fm(a),k==='sales'?(bank?'of income':'of sales'):r.odd?'as filed, with a one-off; not compared':asf(r)?nc(r)?'as filed; not compared':'as filed':nc(r)?'from the business, with 25% for tax; not compared':'from the business',r.odd&&k!=='sales'?'hx':'bx']];if(r.odd&&k!=='sales')x[0][0]=HAT;if(k!=='sales'&&!asf(r))x.push([HAT,fm(b-a),nc(r)?'other income, one-off costs and the odd tax':OI,'hx'],['',fm(b),'as filed']);const g=cmp(r,isQ?4:1),h=isQ?cmp(r,1):null;const o4=isQ&&k!=='sales'?qOf(twin(r.e)):null,like=o4?fm(val(fit(r,o4),k)[0]):'';if(g)x.push(['',g,(isQ?'on a year before':'on the year before')+(o4&&like!==fm(a)?`, counted as that is, at ${like}`:'')]);if(h)x.push(['',h,'on the quarter before']);return{h:nm(r),r:x}};
  return{d,wh,src,p,fm,all,prev,bank,rows,cmp,tipOf}}
function pairs(){
  const some=D().q.length||D().y.length;$('#pairs').hidden=!some;if(!some)return;
  const k=what,isQ=by==='q',{d,wh,src,p,fm,all,prev,bank,rows,cmp,tipOf}=pairsOf(isQ,k),N=rows.length;
  put('what',wh[k][0]+(isQ?'':', '+YEARS()));pairIdx=new Map(rows.map((r,i)=>[r.e,i]));
  if(!N){$('#c-quarters').innerHTML=`<p class="fine">We do not have it ${isQ?'by quarter':'by year'}.</p>`;return}
  /* the line over the bars keeps the room of the longest one of all the choices: a press on another one moves no bar */
  const also=()=>['q',...(d.y.length?['y']:[])].flatMap(b=>Object.keys(wh).filter(q=>(b==='q')!==isQ||q!==k).flatMap(q=>{const o=pairsOf(b==='q',q);return bank&&q==='m'?[]:o.rows.map((r,i)=>o.tipOf(i))}));
  const T8=d.q.slice(-8).reverse(),yo=r=>d.q.find(q=>q.e.slice(5)===r.e.slice(5)&&+q.e.slice(0,4)===r.e.slice(0,4)-1),gq=(r,f,m)=>{const o=yo(r);if(m!=null&&o&&(nc(r)||nc(o)||r.odd||o.odd))return r.odd||o.odd?'one-off':'not compared';return o?growth(f(fit(r,o)),f(o),m?sure(r,o)?1e9:o.x:f(o)%1?1e9:f(o),LEAST)||(m&&o.x>0&&f(r)>0?'after '+inr(f(o)):NA):NA};
  frame($('#c-quarters'),{n:N,near:true,rest:tipOf(N-1),also:also(),read:'Read the bars one by one',label:wh[k][0]+(isQ?', quarter by quarter':', by year'),tip:tipOf,
    how:pairsHow(rows,src,cmp),
    table:isQ?{head:['Quarter',bank?'Income, \u20B9 Cr':'Sales, \u20B9 Cr','On a year before',...(bank?[]:['Operating profit','On a year before']),bank?'Profit':'Profit from the business','On a year before',...(bank?[]:[cap(OI),'Profit as filed']),'A share, our count','Reported'],rows:T8.map(r=>[qs(r.e),n0(r.sales),gq(r,q=>q.sales,bank?0:null),...(bank?[]:[n0(r.op),gq(r,q=>q.op)]),n0(drawn(r,'net')[0]),gq(r,q=>q.x,1),...(bank?[]:[asf(r)?NA:n0(r.net-r.x),n0(r.net)]),r.eps==null?NA:inr(r.eps,2),r.a?day(r.a,{y:1}):NA])}
      :{head:['Year','From the business',cap(OI),'As filed','On the year before'],rows:rows.slice().reverse().map(r=>{const[a,b]=drawn(r,k),q=k==='sales'||asf(r)?[fm(a),NA,fm(b)]:[fm(a),fm(b-a),fm(b)];return[r.e==='TTM'?'12 months '+TO_(1):r.e,...q,cmp(r,1)||(k!=='sales'&&(r.odd||prev(r,1)?.odd)?'one-off':NA)]})},
    draw(w,g){
      const ph=w<600,h=ph?316:470,top=ph?44:56,L=g,Rr=w-g,Vv=rows.map(r=>drawn(r,k)),low=!isQ&&Vv.at(-1)[0]<0?20:0/* a loss has its figure under the bar, over the years */,bot=h-(isQ?(ph?70:52):34)-low,tops=Vv.map(([a,b],i)=>asf(rows[i])?Math.max(0,b):Math.max(0,a)+(b-a>0?b-a:0)),so=tops.slice().sort((a,b)=>b-a);
      const cut=so[0]>so[1]*2.2?so[1]*1.32:null,mx=cut||so[0],mi=Math.min(0,...Vv.map(v=>v[0])),y=v=>bot-(Math.min(v,cut?mx*1.06:1e12)-mi)/(mx-mi||1)*(bot-top);let s='';const pts=[],X=[];
      let groups;if(isQ){groups=[];rows.forEach((r,i)=>{const m=r.e.slice(5,7);(groups.find(q=>q.m===m)||groups[groups.push({m,a:[]})-1]).a.push(i)});groups.sort((a,b)=>a.a.at(-1)-b.a.at(-1))}else groups=[{a:rows.map((r,i)=>i)}];
      const most=Math.max(...groups.map(q=>q.a.length)),gg=isQ?(ph?14:48):0,gw=(Rr-L-gg*(groups.length-1))/groups.length,bw=Math.min(isQ?(ph?36:112):N<5?(ph?74:190):104,gw/most-(ph?4:isQ?7:14)),pit=isQ?bw+(ph?4:7):N<5?Math.min(gw/most,300):Math.min(gw/most,bw*1.9);
      /* the last bar's own figure: in the bar where it is full and has the room (2 large, 1 small), else over it (0): light words on dots, or wider than their bar, are not read */
      const room=i=>{const t=fm(Vv[i][0]),tall=y(0)-y(Vv[i][0]);return rows[i].odd&&k!=='sales'||tall<=(isQ?58:40)||isQ&&bw<=44?0:isQ&&bw>60&&wide(t,20.6)<bw-2?2:wide(t)<bw-4?1:0},over=i=>{if(!isQ)return!room(i)&&Math.abs(tops[i]-Vv[i][0])>=.5*10**-p;const c=!ph&&cmp(rows[i],4);return!!c&&(!room(i)||/^[+\u2212]|^the/.test(c)&&wide(c)>=bw-4)},at=(x,t)=>Math.max(4+wide(t)/2,Math.min(x,w-4-wide(t)/2));
      groups.forEach((q,gi)=>{const x0=L+gi*(gw+gg)+(isQ?(gw-pit*q.a.length)/2:0);
        q.a.forEach((i,j)=>{const r=rows[i],[a,b]=Vv[i],xb=x0+j*pit+(pit-bw)/2,lastOf=j===q.a.length-1,cls=lastOf?'now':j===q.a.length-2&&isQ?'was':isQ?'was2':'was',f=a,A=y(Math.max(0,f)),B=y(Math.min(0,f));s+=r.odd&&k!=='sales'?hatch(xb,A,bw,Math.max(1.5,B-A),!lastOf):rc(xb,A,bw,Math.max(1.5,B-A),cls);
          if(!asf(r)&&k!=='sales'&&b-a>0)s+=hatch(xb,y(Math.max(0,a)+b-a),bw,y(Math.max(0,a))-y(Math.max(0,a)+b-a),!lastOf);
          if(cut&&tops[i]>mx){const yb=y(mx)+16;s+=`<path d="M${xb-5} ${yb+5}l${bw+10} -9v7l${-(bw+10)} 9Z" style="fill:var(--bg)"/>`+T(at(xb+bw/2,fm(tops[i])),y(mx*1.06)-7-(lastOf&&over(i)?17:0),fm(tops[i]),'v','middle',halo)}
          X[i]=[xb,Math.min(A,y(tops[i])),B];pts[i]=[xb+bw/2,(A+B)/2];s+=T(xb+bw/2,bot+18+low,isQ?'\u2019'+r.e.slice(2,4):r.e==='TTM'?(ph?'now':TO_(1)):'\u2019'+r.e.slice(6),lastOf?'n':'','middle')});
        const li=q.a.at(-1),c=isQ?cmp(rows[li],4):null,c1=c&&/^[+\u2212]|^the/.test(c)?c:null;
        if(isQ){s+=T(x0+pit*q.a.length/2,h-(ph?27:8),ph?Q3(rows[li].e)[1]:Q3(rows[li].e)[0],'nm','middle');if(c&&ph){const own=gw+gg-3,tight=wide(c)>own;/* two long ones side by side on the narrowest phone: smaller, and where that is not enough shorter */s+=T(x0+pit*q.a.length/2,h-7,tight&&wide(c,14)>own?c.replace(' times','\u00d7'):c,'v','middle',tight?'style="font-size:var(--pic-word)"':'')}else if(!ph){const yi=y(Vv[li][0]),deep=room(li);if(deep){s+=T(X[li][0]+bw/2,yi+(deep>1?26:22),fm(Vv[li][0]),deep>1?'bg inv':'inv','middle');if(c1){const in_=wide(c1)<bw-4;s+=T(X[li][0]+bw/2,in_?yi+(deep>1?46:40):X[li][1]-9,c1,in_?'inv':'v','middle',in_?'':halo)}}else if(c||!(cut&&tops[li]>mx))s+=T(X[li][0]+bw/2,X[li][1]-9,c||fm(Vv[li][0]),'v','middle',halo)}}
        else{const t=fm(Vv[li][0]),inn=room(li);if(inn||over(li)||!(cut&&tops[li]>mx)){
          /* a figure wider than its bar stands clear of the bars beside it too: over them, or under them at a loss (T8) */
          const xm=X[li][0]+bw/2,cx=inn?xm:at(Math.max(xm,Math.min(xm+12,(X[li-1]?.[0]??-99)+bw+2+wide(t)/2)),t),by_=q.a.filter(i=>i===li||Math.abs(X[i][0]+bw/2-cx)<(bw+wide(t))/2+1&&!(cut&&tops[i]>mx)),yt=inn?y(Vv[li][0])+21:low?Math.max(...by_.map(i=>X[i][2]))+17:Math.min(...by_.map(i=>X[i][1]))-9;
          if(!inn&&!low&&yt<X[li][1]-16)s+=VL(xm,yt+4,X[li][1]-3);s+=T(cx,yt,t,inn?'inv':'v','middle',inn?'':halo)}}});
      s+=H(L,Rr,y(0),'base');
      return{h,svg:s+'<g class="cur"></g>',pts,top:0,bot:h,cur:i=>`<rect x="${(X[i][0]-4).toFixed(1)}" y="${(X[i][1]-4).toFixed(1)}" width="${(bw+8).toFixed(1)}" height="${(Math.max(y(0),y(Math.min(0,Vv[i][0])))-X[i][1]+8).toFixed(1)}" rx="4" style="fill:none;stroke:var(--ink);stroke-width:2.5"/>`}}});
}
/* how long its results go back: three quarters, one year, two years */
const SPAN_=()=>{const n=D().q.length,y=Math.floor(n/4),s=(k,w)=>num(k)+' '+w+(k===1?'':'s');return y?s(y,'year'):s(n,'quarter')};
/* the line under the pairs: every part of it from what is drawn */
function pairsHow(rows,src,cmp){
  const d=D(),k=what,isQ=by==='q',bank=Wd().lender,strip=k!=='sales'&&!bank,name=r=>isQ?qn(r.e):'the year to '+long3(r.e),out=[],of_=rows.filter(r=>r.odd||k!=='sales'&&nc(r)),told=isQ?rows.map(r=>cmp(r,4)):[],small=strip&&k!=='m'&&isQ&&rows.some((r,i)=>{const o=qOf(twin(r.e));return !told[i]&&o&&!nc(r)&&!nc(o)&&!sure(r,o)&&o.x>0&&o.x<LEAST});
  const less=strip?rows.filter(r=>!asf(r)&&val(r,k)[1]-val(r,k)[0]<-.004):[];
  if(strip)out.push(`full is the business, dotted is ${OI}, together the profit as filed.`+(less.length?` Where the costs${less.some(nc)?' or the tax':''} were larger there are no dots, and the profit as filed is lower.`:''));
  if(isQ){if(Wd().young||Wd().fresh)out.push((k==='sales'?'The sales':'The profits')+' before the listing are from its first filing'+(Wd().fresh?'s.':'.'));
    else{if(bank&&k==='sales')out.push('interest and all else it earns.');
      out.push(small&&!told.some(q=>q&&/%|times/.test(q))?'No per cents under them: the profits are too small.':(k==='m'?'The change is in rupees, on the same quarter a year before.':strip?'The change is of the full part, on the same quarter a year before.':'The change is on the same quarter a year before.')+(small?` None where we have that profit in whole crores alone and it was under \u20B9${LEAST} Cr.`:''))}}
  else{if(k==='share'&&src.some(r=>r.e!=='TTM'&&val(r,k)[0]==null))out.push('We have it for each share only since the listing.');else{const n=d.y.filter(r=>r.e!=='TTM').length;if(n&&n<4)out.push(`We have ${num(n)} year${n===1?'':'s'} of its results.`)}
    if(rows.at(-1)?.e==='TTM')out.push('The last bar is twelve months, not '+(YEARS().startsWith('years to')?YEARS().replace('years','a year'):'one of its years')+'.')}
  if(k!=='sales'||bank){const o1=of_.filter(r=>r.odd),o2=of_.filter(r=>!r.odd&&!asf(r)),o3=of_.filter(r=>!r.odd&&asf(r)),these=o=>o.length>2?cap(num(o.length))+' of these '+(isQ?'quarters':'years'):cap(and(o.map(said))),said=r=>r.e==='TTM'?'the last bar':name(r);
    const many=o1.length>1,ys=many&&!isQ&&o1.every(r=>r.e!=='TTM'&&long3(r.e).slice(0,-5)===long3(o1[0].e).slice(0,-5))?'the years to '+long3(o1[0].e).slice(0,-5)+' '+and(o1.map(r=>long3(r.e).slice(-4))):and(o1.map(said));
    if(o1.length)out.push(cap(ys)+(o1.some(r=>r.like)?many?' look as if a one-off is in them':' looks as if a one-off is in it':many?' include one-off gains':' includes a one-off gain')+`, so nothing is compared with ${many?'them':'it'}.`);
    if(o2.length)out.push(these(o2)+` had a tax under 0 or over 60 of 100: ${strip?'the full part counts':'we count'} 25 of 100 there, and nothing is compared with ${o2.length>1?'them':'it'}.`);
    if(o3.length)out.push(these(o3)+(o3.length>1?' stand':' stands')+' as filed: what the business alone made cannot be told, so nothing is compared with '+(o3.length>1?'them.':'it.'))}
  return out.join(' ').replace(/^(The|We|No) /,q=>q.toLowerCase());
}
/* how many of the last four quarters beat the year before: the pairs the picture compares, one count for words and picture. One without a twin, or not compared, is not counted. "Clearly": some are higher by no more than the rounding to whole crores can make */
function beat(whole_){
  let can=0,up=0,near=0;D().q.slice(-4).forEach(r=>{const o=qOf(twin(r.e));if(!o||nc(r)||nc(o)||r.odd||o.odd)return;const t=fit(r,o),sh=!whole_&&t.ex!=null&&o.ex!=null,a=sh?t.ex:t.x,b=sh?o.ex:o.x;if(a==null||b==null)return;can++;const d=a-b;if(d<=0)return;d<=Math.max(.02,sure(r,o)?0:1/Math.max(1,Math.abs(o.x)))*Math.abs(b)?near++:up++});return{can,up,near}}
function beatWords(){
  const L=Math.min(4,D().q.length),s=beat(),t=beat(1),cl=s.near?' clearly':'',each=s.up!==t.up?'For each share, ':'',lc=q=>each?each+q[0].toLowerCase()+q.slice(1):q,did=n=>cl+' beat the year before.';
  const four_='last four quarters'+(Wd().older?' we have':'');
  if(L<4)return`Its ${num(L)} quarters so far.`;if(!s.can)return`None of the ${four_} can be compared with the year before.`;
  if(s.can===4)return lc((s.up===4?'All':s.up?cap(num(s.up)):'None')+' of the '+four_+did());
  if(s.can===1)return lc('The one quarter that can be compared '+(s.up?cl.trim()+(cl?' ':'')+'beat':'did not'+cl+' beat')+' the year before.');
  return lc((s.up===s.can?s.can===2?'Both':'All '+num(s.can):(s.up?cap(num(s.up)):s.can===2?'Neither':'None')+' of the '+num(s.can))+' quarters that can be compared'+did())}
/* what other income less one-off costs was of the profit: no per cent under 0, over 100 or in a loss */
function oiWords(){
  let L=D().q.slice(-4);if(D().q.length>=4)L=L.slice(L.findLastIndex((r,i)=>i&&(dt(r.e)-dt(L[i-1].e))/864e5>95)<0?0:L.findLastIndex((r,i)=>i&&(dt(r.e)-dt(L[i-1].e))/864e5>95)); // only quarters in a row are one stretch
  const net=L.reduce((a,k)=>a+k.net,0),x=L.reduce((a,k)=>a+k.x,0),p=Math.round((1-x/net)*100),eps=L.every(k=>k.eps!=null)?L.reduce((a,k)=>a+k.eps,0):0,odd=L.filter(k=>k.asfiled==='tax'&&!k.odd).length,four=D().q.length<4?'these quarters':`the last ${num(L.length)} quarters`;
  return`${cap(OI)} is dotted and is no growth. `+(net<=0?eps>=.005?`Together ${four} made a loss for the whole group, and for its owners a profit of ${inr(eps,2)} a share, as filed: others own a part of its companies.`:`Together ${four} made a loss.`:x<=0?`Without it ${four} made a loss.`:p<0?`In ${four} those costs were the larger.`:`Of the profit of ${four} it was ${p}%${odd?`, part of it an unusual tax: for ${num(odd)} of them 25 of 100 is counted`:''}.`)}
/* the Screener counts quarters too, by another rule: said where the two counts do not fit each other */
function beatElse(){const s=beat(),q=Wd().q8,L=D().q.length;return q==null||Wd().lender||L<4||!(q<s.up+s.near||s.can<4)?'':`<a href="screener${(l=>l?l+'&':'?')(LISTQ[LISTIN()])}open=${encodeURIComponent(co)}">The Screener</a> says ${q||'none'} of the last eight: it counts the profit of the whole company, also in quarters with an odd tax.`}
/* ================= 3. what is paid: the price as an area, a year's profit for each share wide, the times paid for it high ================= */
function area(){
  const f=$('#c-area'),a=PAID[co];$('#timespart').hidden=!a||!D().times.length;f.hidden=false;
  if(!a)return Wd().stuck?sharesC(f):f.hidden=true;
  const [p0,p1]=a.p,[e0,e1]=a.e,[t0,t1]=a.t,W_=[['The price',inr(p0,p0<1000&&p0%1?2:0),px2(p1),a.g[0]],['Its business earns, for each share in a year',inr(e0,2),inr(e1,2),a.g[1]],['Paid for each rupee of that',R+t0,R+t1,a.g[2]]];
  frame(f,{n:3,near:true,read:'Read the price, the profit and what is paid for it',label:`In ${a.when} the price went from ${W_[0][1]} to ${W_[0][2]}, a year\u2019s profit for each share from ${W_[1][1]} to ${W_[1][2]}, the times paid from ${t0} to ${t1}`,
    rest:{h:'The price in '+a.when,r:[['var(--ink)',wp(a.g[0]),`from ${W_[0][1]} to ${W_[0][2]}`,'bx']]},tip:i=>({h:W_[i][0]+', in '+a.when,r:[['var(--ink)',wp(W_[i][3]),`from ${W_[i][1]} to ${W_[i][2]}`,'bx']]}),
    how:'width is what it earns for each share in a year, height how many times that is paid. Width times height is the price.',table:{head:['In '+a.when,'From','To','Change'],rows:W_.map(r=>[r[0],r[1],r[2],wp(r[3])])},
    draw(w,g){const ph=w<600,h=ph?288:390,L=g+(ph?40:52),Rr=w-g-(ph?6:20),top=38,bot=h-48,mw=Math.max(e0,e1),mh=Math.max(t0,t1),X=v=>L+v/mw*(Rr-L),Y=v=>bot-v/mh*(bot-top),grew=e1>=e0&&t1>=t0;
      let s=grew?rc(L,Y(t1),X(e1)-L,bot-Y(t1),'now'):rc(L,Y(t0),X(e0)-L,bot-Y(t0),'pale edged')+rc(L,Y(t1),X(e1)-L,bot-Y(t1),'now');
      const near=Math.abs(Y(t0)-Y(t1))<34;
      s+=`<rect x="${(L+1).toFixed(1)}" y="${(Y(t0)+1).toFixed(1)}" width="${(X(e0)-L-2).toFixed(1)}" height="${(bot-Y(t0)-2).toFixed(1)}" style="fill:${grew?'var(--bg)':'none'};fill-opacity:.16;stroke:${grew?'var(--bg)':'var(--ink2)'};stroke-width:1.75"/>`;
      /* two prices, each in its own part where that has the room, else over it: never one over the other, never light words beside the dark */
      const then=cap(a.ago)+' '+W_[0][1],now=W_[0][2],tall=v=>bot-Y(v)>=62;
      if(grew){s+=tall(t0)?T(L+14,Y(t0)+30,cap(a.ago),'inv')+T(L+14,Y(t0)+56,W_[0][1],'bg inv'):T(L+14,Y(t0)-9,then,'inv');
        if(Y(t0)-Y(t1)>=62)s+=T(L+14,Y(t1)+28,'Now','inv')+T(L+14,Y(t1)+54,now,'bg inv');else s+=T(X(e1),Y(t1)-9,'Now '+now,'v','end')}
      else{s+=Y(t1)-Y(t0)>=34?T(L+14,Y(t0)+26,then,'hd'):T(X(mw),Math.min(Y(t0),Y(t1))-9,then,'hd','end');
        if(!tall(t1))s+=T(L+14,Y(t1)-9,'Now '+now,'v');else if(X(e1)-L<wide(now,20.6)+20)s+=T(X(e1)+10,Y(t1)+30,'Now','v')+T(X(e1)+10,Y(t1)+56,now,'bg');else s+=T(L+14,Y(t1)+30,'Now','inv')+T(L+14,Y(t1)+56,now,'bg inv')}
      const cy=near?[Y(t0)+(t0<t1?16:-6),Y(t1)+(t0<t1?-2:14)]:[Y(t0)+5,Y(t1)+5];
      s+=T(L-8,cy[0],t0,'','end')+T(L-8,cy[1],t1,'v','end')+T(g,14,'times a year\u2019s profit, '+wp(a.g[2]),'n');
      const E0=inr(e0,2),far=e0>e1&&X(e0)-wide(E0,14)-8>=X(e1);s+=H(L,Rr,bot,'base')+T(far?X(e0):Math.min(X(e0),X(e1)-wide(inr(e1,2))-8),bot+18,E0,'','end')+T(X(e1),bot+18,inr(e1,2),'v','end')+T(Rr,h-8,'earned for each share in a year, '+wp(a.g[1]),'n','end');
      return{h,svg:s+'<g class="cur"></g>',pts:[[(L+Rr)/2,Y(t1)+(bot-Y(t1))*.35],[(L+Rr)/2,bot+10],[L-14,(top+bot)/2]],top:0,bot:h,cur:i=>i===0?mark(L,Y(t1),X(e1)-L,bot-Y(t1)):i===1?`<path d="M${X(Math.min(e0,e1)).toFixed(1)} ${bot+1}H${X(Math.max(e0,e1)).toFixed(1)}" style="stroke:var(--ink);stroke-width:7"/>`:`<path d="M${L-1} ${Y(t0).toFixed(1)}V${Y(t1).toFixed(1)}" style="stroke:var(--ink);stroke-width:7"/>`}}});
}
/* from when a result counts in the line (times_by_day in figures/stock.py): the trading day that answered it, and where we do not have its hour the last day the law allows */
const COUNTS=()=>' A result counts from the first trading day after it became known'+(D().q.slice(-5).every(r=>r.a)?'.':'; where we do not have that day, from the last day allowed for it.');
/* two counts stand on this site: each place says which */
const KINDOF=()=>Wd().lender?'as filed':'without other income';
function times(){
  const a=PAID[co];if(!a||!D().times.length)return;const t=D().times,N=t.length,md=MIDDLE[co];
  frame($('#c-times'),{n:N,read:'Read the times day by day',label:'How many times a year\u2019s profit was paid, day by day',tip:i=>({h:day(t[i][0],{y:1,wd:1}),r:[['var(--ink)',t[i][1].toFixed(0),(Math.round(t[i][1])===1?'time':'times')+' a year\u2019s profit, '+KINDOF()]]}),
    how:(Wd().lender?'the price over the profit of the last four quarters, as filed.':'the price over the last four quarters\u2019 profit without other income.')+COUNTS()+(md?' For the middle company, one with a loss counts as the dearest.':''),
    table:{head:['Day','Price to profit, '+KINDOF()],rows:t.filter((r,i)=>i%10===0||i===N-1).reverse().map(r=>[day(r[0],{y:1}),r[1].toFixed(1)])},
    draw(w,g){const ph=w<600,h=ph?196:300,top=22,bot=h-26,L=g+34,Rr=w-g-50,mx=Math.max(...t.map(r=>r[1]),md?md[1]:0)*1.06,y=v=>bot-v/mx*(bot-top),x=i=>L+i/(N-1)*(Rr-L);let s='';
      steps(0,mx,4).forEach(v=>{s+=H(L,Rr,y(v))+T(L-6,y(v)+5,n0(v),'','end')});const Y=t.map((r,i)=>[x(i),y(r[1])]);s+=`<path class="areaf" d="${pathOf(Y)}L${Rr} ${bot}L${L} ${bot}Z"/>`;
      if(md){const over_=md[1]>Math.max(...t.map(r=>r[1]))||y(md[1])+18>bot;s+=`<line x1="${L}" x2="${Rr}" y1="${y(md[1]).toFixed(1)}" y2="${y(md[1]).toFixed(1)}" style="stroke:var(--ink2);stroke-width:2"/>`+T(L+6,y(md[1])+(over_?-7:18),`${w<345&&md[0].length>32?md[0].replace(' company',''):md[0]}, ${md[2]||''}${md[1]}`,'n','start',over_?halo:'')}
      s+=`<path class="line life" d="${pathOf(Y)}"/>`+tip(Rr,Y[N-1][1],'var(--ink)')+T(Rr+10,Y[N-1][1]+7,n0(Math.round(t[N-1][1])),'bg')+T(L,h-5,day(t[0][0],{y:1}))+T(Rr,h-5,day(t[N-1][0],{y:1}).replaceAll('\u00a0',' '),'','end')+H(L,Rr,bot,'base');return{h,svg:s+'<g class="cur"></g>',x,top,bot,cur:i=>VL(x(i),top,bot)+tip(x(i),Y[i][1],'var(--ink)')}}});
}
/* while the share is stuck: what stands in its place */
function sharesC(host){
  const o=D().shares||[],N=o.length;if(N<2){host.hidden=true;return}
  frame(host,{n:N,near:true,rest:{h:'End of '+o[N-1][0],r:[['var(--ink)',o[N-1][1].toFixed(2),'crore shares','bx'],...(N>4?[['',un((o[N-1][1]/o[N-5][1]-1)*100,0),'more than a year before']]:[])]},read:'Read the number of shares',label:'The number of its shares, quarter by quarter',tip:i=>({h:'End of '+o[i][0],r:[['var(--ink)',o[i][1].toFixed(2),'crore shares','bx']]}),how:'all shares of the company at the end of each quarter, in crore. A year\u2019s profit belongs to all of them.',table:{head:['Quarter to','Shares, crore'],rows:o.slice().reverse().map(r=>[r[0],r[1].toFixed(2)])},
    draw(w,g){const h=w<600?260:330,top=30,bot=h-42,L=g,Rr=w-g,mx=o[N-1][1],gw=(Rr-L)/N,bw=gw*.7;let s='';const pts=[];o.forEach((r,i)=>{const c=L+gw*(i+.5),y0=bot-r[1]/mx*(bot-top);s+=rc(c-bw/2,y0,bw,bot-y0,i===N-1?'now':'was');pts.push([c,(y0+bot)/2]);if(i===N-1||i===N-5)s+=T(c,y0-8,r[1].toFixed(1),'v','middle');if(i%2===1||w>600)s+=T(c,h-22,r[0].slice(0,3),'','middle');if(r[0].startsWith('Mar'))s+=T(c,h-5,r[0].slice(4),'n','middle')});
      s+=H(L,Rr,bot,'base');return{h,svg:s+'<g class="cur"></g>',pts,top:0,bot:h,cur:i=>mark(L+gw*(i+.5)-bw/2,bot-o[i][1]/mx*(bot-top),bw,o[i][1]/mx*(bot-top))}}});
}
/* ================= 4. the money ================= */
function money(){
  const a=MONEY[co],f=$('#c-money');f.hidden=!a;if(!a)return;const mx=Math.max(1,...a.map(r=>r[1])),[n3,TO3]=D().window,c3=D().cash.filter(r=>!r[0].startsWith('half')).slice(-n3),y3=c3.map(r=>r[0].slice(-4)),each=j=>c3.map(r=>r[j]),paid=-c3.reduce((q,r)=>q+r[3],0);
  frame(f,{n:a.length,near:true,rest:{h:TO3,r:a.slice(0,2).map((r,i)=>[i?'color-mix(in srgb,var(--ink) 50%,transparent)':'var(--ink)',crs(r[1]),i?'into buildings, machines':'came in','bx'])},read:'Read the bars',label:'Money, '+TO3.charAt(0).toLowerCase()+TO3.slice(1)+': '+a.map(r=>r[0]+' '+r[1]+' Cr').join(', '),
    tip:i=>({h:a[i][0]+(n3>1?', by year':''),r:each(i+1).map((v,k,A)=>['',A.some(q=>Math.abs(q)>=1e5)?crs(v):inrs(v)+(k===n3-1?CRO:''),'in '+y3[k]])}),
    how:'one scale for every bar'+(n3>1?`; the cuts are the ${num(n3)} years`:'')+'. Before interest and rent on leases.',table:{head:[TO3+', \u20B9 Cr',...y3,'Together'],rows:a.map((r,i)=>[r[0],...each(i+1).map(v=>n0(v)),n0(r[1])])},
    draw(w,g){const rh=w<600?92:112,bh=w<600?50:66,h=rh*a.length+4,L=g,Rr=w-g,x=v=>L+Math.max(0,v)/mx*(Rr-L);let s='';const pts=[];
      a.forEach((r,i)=>{const y0=i*rh+26,X=x(r[1]),e=each(i+1);s+=T(L,y0-8,r[0],'nm')+rc(L,y0,X-L,bh,['now','was','sect'][i])+T(Rr,y0-8,crs(r[1]),'hd','end')+(r[1]>0?'':VL(L+1,y0,y0+bh,'stroke:var(--ink);stroke-width:2'));
        if(n3>1&&e.every(v=>v>0)){let c=L;e.forEach((v,k)=>{const n=c+v/mx*(Rr-L);if(k<n3-1)s+=VL(n,y0-1,y0+bh+1,'stroke:var(--bg);stroke-width:3');if(n-c>44)s+=T(c+9,y0+bh/2+5,y3[k],i?'n':'inv');c=n})}
        pts.push([(L+X)/2,y0+bh/2]);if(i===1&&a[0][1]>0){const c=x(a[0][1]);if(c>X+90)s+=rc(X+3,y0+1,c-X-4,bh-2,'gap')+T((X+c)/2,y0+bh/2+5,c-X>250&&paid>=.9*(a[0][1]-a[1][1])?'the rest: to owners and lenders':'the rest','nm','middle');else if(X-c>140&&!e.every(v=>v>0))s+=T(c+10,y0+bh/2+5,'more than came in','n')}});
      return{h,svg:s+'<g class="cur"></g>',pts,top:0,bot:h,cur:i=>mark(L,i*rh+26,x(a[i][1])-L,bh)}}});
}
function cash(){
  const c=D().cash,N=c.length;$('#cashfold').hidden=!N;if(!N)return;const half=r=>r[0].startsWith('half'),nm=r=>half(r)?'Half-year to '+r[0].slice(5):cap(r[0].replace(/[A-Z][a-z]{2} \d{4}$/,long3)),ends=[...new Set(c.filter(r=>!half(r)).map(r=>r[0].slice(0,-5)))],tp=r=>({h:nm(r),r:[['var(--ink)',crs(r[1]||0),'came in','bx'],...(r[2]==null?[]:[['var(--ink)',crs(r[2]),'into buildings, machines','bx ox']]),...(r[3]==null?[]:[['',crs(Math.abs(r[3])),(r[3]<0?'went to':'came from')+' lenders and owners']])]});
  frame($('#c-cash'),{n:N,near:true,rest:tp(c.filter(r=>!half(r)).at(-1)),tip:i=>tp(c[i]),read:'Read year by year',label:'Money in from the business and money spent on buildings and machines, year by year',how:'full came in from the business, outlined went into buildings and machines.'+(half(c[N-1])?' The last pair is half a year.':''),
    table:{head:['\u20B9 Cr','Came in','Into buildings, machines','From (+) or to (\u2212) lenders and owners'],rows:c.slice().reverse().map(r=>[nm(r),n0(r[1]||0),r[2]==null?NA:n0(r[2]),r[3]==null?NA:n0(r[3])])},
    draw(w,g){const ph=w<600,h=ph?250:310,top=14,bot=h-44,L=g,v=c.flatMap(r=>[r[1]||0,r[2]||0]),mx=Math.max(1,...v),mi=Math.min(0,...v),y=k=>top+(mx-k)/(mx-mi)*(bot-top),at_=levels(mi,mx).map(k=>[k,Math.abs(k)<1e5?n0(k):mn(k,+(Math.abs(k)/1e5).toFixed(2)+NB+'lakh')]),Rr=w-g-Math.max(0,...at_.map(k=>wide(k[1],14)))-8,gw=(Rr-L)/N,bw=Math.min(40,gw*.36);let s=at_.map(([k,t])=>H(L,Rr,y(k))+T(Rr+6,y(k)+5,t)).join('');const pts=[];
      c.forEach((r,i)=>{const X=L+gw*(i+.5),A=y(Math.max(0,r[1]||0)),B=y(Math.min(0,r[1]||0)),hf=half(r);s+=rc(X-bw-1,A,bw,Math.max(1.5,B-A),hf?'was':'now')+(r[2]==null?'':rc(X+2,y(Math.max(0,r[2]))+1,bw-2,Math.max(1.5,Math.abs(y(0)-y(r[2]))-1),'openb'));pts.push([X,(top+bot)/2]);if(N<10||w>700||i%2===(N-1)%2)s+=T(hf?Math.min(X,Rr-16):X,h-20,hf?(ph?'half':'to Sep'):'\u2019'+r[0].slice(-2),hf?'n':'','middle')});
      s+=H(L,Rr,y(0),'base')+T(L,h-3,ends.length===1&&ends[0].startsWith('year')?'years to '+long3(ends[0].slice(8)):'its own years')+(at_.length?T(Rr+6,h-3,'\u20B9 Cr'):'')+(half(c[N-1])?T(Rr,h-3,ph?'to '+c[N-1][0].slice(5).replace(/ \d\d(\d\d)$/,' \u2019$1'):'half a year','','end'):'');return{h,svg:s+'<g class="cur"></g>',pts,top:0,bot:h,cur:i=>pick(L+gw*i+1,top-6,gw-2,bot-top+30)}}});
}
function lend(){
  /* false: a year that earned nothing before interest and tax; there is no part of nothing, so no column. alone: other income made most of it and is left out, as in the sentence */
  const all=D().y.filter(r=>r.lend!=null),a=all.slice(Math.max(0,all.findIndex(r=>r.lend!==false))),N=a.length,none=a.some(r=>r.lend===false);$('#lendfold').hidden=!a.some(r=>r.lend!==false);if($('#lendfold').hidden)return;const nm=r=>r.e==='TTM'?TTM:'Year to '+long3(r.e),f=v=>v===false?NA:v<.05?R+'0':v<1?R+v.toFixed(1):R+Math.round(v),tp=r=>({h:nm(r),r:r.lend===false?[['','no part',r.alone?'without other income it earned nothing':'it earned nothing']]:[['var(--ink)',f(r.lend),'of each \u20B9100 went to lenders','bx']]});
  frame($('#c-lend'),{n:N,near:true,rest:tp(a[N-1]),tip:i=>tp(a[i]),read:'Read year by year',label:'Of each 100 rupees earned before interest and tax, what went to lenders',how:'each column is \u20B9100 earned before interest and tax; the full part at its foot went to lenders.'+(a.some(r=>r.alone)?' Other income is left out of a year in which it made most of that.':'')+(none?' A year without a column earned nothing.':''),table:{head:['Year','To lenders, of \u20B9100'],rows:a.slice().reverse().map(r=>[r.e==='TTM'?'12 months '+TO_(1):r.e,f(r.lend)])},
    draw(w,g){const h=Math.max(...a.map(r=>r.lend))<5?170:280,top=w<600&&a[N-1].lend>90&&a.some((r,i)=>i<N-1&&r.lend>90)?42:26/* room for two figures, one over the other */,bot=h-28,L=g,Rr=w-g,gw=(Rr-L)/N,bw=Math.min(90,gw*.74),y=v=>bot-Math.min(100,v)/100*(bot-top);let s='';const pts=[],pk=a.reduce((m,r,i)=>r.lend>a[m].lend?i:m,0),shown_=[N-1,...(N-1-pk>0&&a[pk].lend>5?[pk]:[])].filter(i=>a[i].lend!==false).map(i=>[L+gw*(i+.5),a[i].lend,f(a[i].lend),i]),two_=shown_.length>1&&Math.abs(y(shown_[0][1])-y(shown_[1][1]))<16&&shown_[0][0]-shown_[1][0]<(wide(shown_[0][2])+wide(shown_[1][2]))/2+4;
      a.forEach((r,i)=>{const X=L+gw*(i+.5),no=r.lend===false;s+=no?T(X,bot-7,'\u2013','n','middle'):rc(X-bw/2,top,bw,bot-top,'pale edged')+rc(X-bw/2,y(r.lend),bw,Math.max(1.5,bot-y(r.lend)),i===N-1?'now':'was');pts.push([X,(top+bot)/2]);if(!no&&(i===N-1||(i===pk&&N-1-pk>0&&r.lend>5)))s+=T(X,y(r.lend)-7-(two_&&i===pk?16:0),f(r.lend),'v','middle');if(N<10||w>600||i%2===(N-1)%2)s+=T(X,h-8,r.e==='TTM'?(w<600?'now':TO_(1)):'\u2019'+r.e.slice(6),i===N-1?'n':'','middle')});
      s+=H(L,Rr,bot,'base')+(shown_.some(([x,v,t])=>v>88&&x-wide(t)/2<L+36)?'':T(L,top-8,R+'100'));return{h,svg:s+'<g class="cur"></g>',pts,top:0,bot:h,cur:i=>mark(L+gw*(i+.5)-bw/2,top,bw,bot-top)}}});
}
/* ================= 5. who holds it: columns over the whole width ================= */
function owners(){
  $('#c-own').hidden=!D().own.length;if(!D().own.length)return;
  const U100=!D().counted,o=D().own,N=o.length,K=[[2,Wd().owners||'Main owners',7],[3,'Foreign holders',8],[4,'Indian funds, insurers',9],[5,'All others',10]].filter(k=>o[0][k[0]]!=null||o[N-1][k[0]]!=null),big=o[N-1][1]>100,P2=v=>v==null?'0':U100?(v>0&&v<.5?'under 1':String(Math.round(v))):big&&v>0&&v<.5?'under 1':n0(v,big?0:2),op={2:1,3:.66,4:.5,5:.16},CL={2:'a1',3:'a2',4:'a3',5:'a4'};
  const on_=r=>r[11]?day(r[11],{y:1}):'End of '+r[0],tp=r=>({h:on_(r)+(U100?', of 100 shares':', crore shares'),r:[...K.map(k=>[`color-mix(in srgb,var(--ink) ${op[k[0]]*100}%,transparent)`,P2(r[k[0]]),({2:(Wd().owners||'Main owners').replace(/^(?!Gov)./,c=>c.toLowerCase()),3:'foreign holders',4:'Indian funds, insurers',5:'all others'})[k[0]]+(U100?'':' ('+(r[k[2]]==null?0:r[k[2]].toFixed(0))+'%)'),'bx']),...(r[6]?[['',r[6].toLocaleString('en-IN'),'holders']]:[])]});
  frame($('#c-own'),{n:N,near:true,rest:tp(o[N-1]),tip:i=>tp(o[i]),read:'Read quarter by quarter',label:'Shares held by '+K.map(k=>k[1].replace(/^(?!Gov|Ind)./,q=>q.toLowerCase())).join(', '),how:(N===1?'the column is all shares of the company. One count shows no change yet.':U100?'each column is all shares of the company, drawn as 100. How many there were each time we do not have: a part gets smaller by a sale, and by new shares too. A count on two days shows no trades: not who sold, not who bought.':'each column is all shares of the company, so new shares make it taller. A count on two days shows no trades: not who sold, not who bought.'),
    table:{head:[o.some(r=>r[11])?'Counted on':'End of',...K.map(k=>k[1]),...(U100?[]:['All shares']),'Holders'],rows:o.slice().reverse().map(r=>[r[11]?on_(r):r[0],...K.map(k=>U100?(r[k[0]]==null?'0':r[k[0]].toFixed(2)+'%'):P2(r[k[0]])),...(U100?[]:[P2(r[1])]),r[6]?r[6].toLocaleString('en-IN'):NA])},
    draw(w){const ph=w<700,pad=zone(),h=ph?380:w<1100?460:540,top=34,bot=h-44,L=0,Rr=w-(ph?106:pad+196),mx=Math.max(...o.map(r=>r[1])),y=v=>bot-v/mx*(bot-top),gw=Math.min(ph?90:260,Rr/N),X0=N*gw<Rr?(ph?16:pad):0,bw=gw*(ph?.86:.9);let s='';const pts=[],lab=[],cx=i=>X0+gw*(i+.5);
      o.forEach((r,i)=>{let a=0;const X=cx(i);K.forEach(k=>{const v=r[k[0]]||0;s+=rc(X-bw/2,y(a+v)+1,bw,Math.max(0,y(a)-y(a+v)-2),CL[k[0]]);if(i===N-1)lab.push([y(a+v/2),k[1],v]);a+=v});pts.push([X,(top+bot)/2]);if(!ph||i%2===(N-1)%2)s+=T(Math.max(X,14),h-23,r[0].slice(0,3),i===N-1?'n':'','middle');if(r[0].startsWith('Mar')||(!i&&!(o[1]&&o[1][0].startsWith('Mar'))))s+=T(Math.max(X,18),h-5,r[0].slice(4),'n','middle')});
      if(U100)s+=T(cx(N-1),y(100)-9,'100','','middle');else if(N>1){/* the first count is wider than its column: where the next columns are taller it stands over them, a thin line down to its own (Shyam Metalics: 25.51) */const t=n0(o[0][1],big?0:2),c=Math.max(cx(0),ph?22:26),y0=y(o[0][1]),yt=Math.min(...o.filter((r,i)=>cx(i)-bw/2<c+wide(t,14)/2+2).map(r=>y(r[1])));s+=(yt<y0-3?VL(cx(0),yt-5,y0-1,'stroke:var(--ink2);stroke-width:1'):'')+T(c,yt-9,t,'','middle')}
      for(let q=0;q<30;q++)for(let i=1;i<lab.length;i++){const d=lab[i-1][0]-lab[i][0];if(d<44){lab[i-1][0]+=(44-d)/2;lab[i][0]-=(44-d)/2}}
      const ov=Math.max(0,...lab.map(l=>l[0]+(ph?22:26)-bot))/* the second line of the lowest name stays over the base line */,xl=cx(N-1)+bw/2+(ph?8:18);lab.forEach((l,i)=>{l[0]=Math.max(l[0]-ov,18+44*(lab.length-1-i))/* three small parts over a large one: the top word stays in the picture */});lab.forEach(l=>{s+=T(xl,l[0]-3,ph&&l[1].startsWith('Indian')?'Indian funds':l[1],'nm')+T(xl,l[0]+(ph?16:20),P2(l[2])+(U100?' of 100':' crore'),ph?'v':'bg')});
      /* all shares, over the last column; to its left where the name beside the column stands as high */
      if(!U100){const t=n0(o[N-1][1],big?0:2),Y=y(o[N-1][1])-9;s+=T(cx(N-1)-(lab.at(-1)[0]-15<Y?Math.max(0,cx(N-1)+wide(t)/2-xl+2):0),Y,t,'v','middle')}
      s+=H(0,w,bot,'base');return{h,svg:s+'<g class="cur"></g>',pts,top:0,bot:h,cur:i=>mark(cx(i)-bw/2,y(o[i][1]),bw,bot-y(o[i][1]))}}});
}
function traded(){
  $('#c-tr').hidden=!D().tr.length;if(!D().tr.length)return;
  const t=D().tr.map(r=>[...r]),stk=Wd().stuck,N=t.length,one=r=>r[0].length>7,nm=r=>one(r)?longDay(r[0])+' '+r[0].slice(0,4):MON[+r[0].slice(5,7)-1]+' '+r[0].slice(0,4),tp=r=>({h:nm(r),r:[['var(--ink)',traded_(r[1]),one(r)?'traded on that day':'traded on a usual day','bx']]});
  /* under a crore in every month: in lakh, as the words over it say it ("₹3 lakh", and bars of 0.03) */
  const lakh_=Math.max(...t.map(r=>r[1]))<1,unit=lakh_?'\u20B9 lakh':'\u20B9 Cr',figure=v=>lakh_?n0(v*100,v<.01?1:0):n0(v,v<10?1:0);
  frame($('#c-tr'),{n:N,near:true,rest:tp(t[N-1]),tip:i=>tp(t[i]),read:'Read month by month',label:'Traded on a usual day of each month',how:'in '+unit+', the middle day of each month; '+(stk?'the last bar is the last day alone.':Wd().young||Wd().fresh?(k=>`${MON[+t[0][0].slice(5,7)-1]} has its first ${num(k)} trading days${Wd().fresh?'; the last bar is '+(D().px.length<20?'its '+D().px.length:'the 20')+' trading days to '+longDay(END()):''}.`)(D().px.filter(r=>addD(D().d0,r[0]).slice(0,7)===t[0][0]).length):`for the first and the last bar, of the 20 trading days to ${longDay(END())}.`),table:{head:['Month','A usual day, '+unit],rows:t.slice().reverse().map(r=>[nm(r),lakh_?figure(r[1]):n0(r[1],one(r)||r[1]<10?1:0)])},
    draw(w,g){const h=w<600?212:320,top=28,bot=h-42,L=g,Rr=w-g,mx=Math.max(...t.map(r=>r[1])),gw=Math.min(130,(Rr-L)/N),bw=gw*.72,y=v=>bot-v/mx*(bot-top);let s='';const pts=[];
      t.forEach((r,i)=>{const X=L+gw*(i+.5);s+=rc(X-bw/2,y(r[1]),bw,Math.max(2,bot-y(r[1])),i===N-1?(one(r)?'due':'now'):'was');pts.push([X,(y(r[1])+bot)/2]);if(i===N-1||i===0||(one(t[N-1])&&i===N-2)||r[1]===mx)s+=T(X,y(r[1])-7,figure(r[1]),'v','middle');if(one(r))s+=T(X,h-22,'last day','n','middle');else if(w>600||N<8||i%2===(N-1-(stk?1:0))%2&&!(stk&&i===N-2))s+=T(X,h-22,S3(r[0]+'-01'),'','middle');if((!i&&w>600)||r[0].endsWith('-01'))s+=T(X,h-5,r[0].slice(0,4),'n','middle')});
      s+=H(L,L+gw*N,bot,'base');return{h,svg:s+'<g class="cur"></g>',pts,top:0,bot:h,cur:i=>mark(L+gw*(i+.5)-bw/2,y(t[i][1]),bw,bot-y(t[i][1]))}}});
}
/* ---------- the five small pictures over the answers ---------- */
/* the profit a share of a quarter and of the one a year before: both as filed where one of them stands so */
const pair2=(a,b)=>[a,b].map(r=>nc(a)||nc(b)?r.eps:r.ex);
function minis(){
  const d=D(),w0=Wd(),wd=[1,2,3,4,5].map(k=>Math.max(80,Math.floor($('#m'+k).clientWidth))),big=matchMedia('(min-width:64em)').matches,h=big?116:62,out=(k,s)=>{$('#m'+k).innerHTML=s?`<svg viewBox="0 0 ${wd[k-1]} ${h}" height="${h}">${s}</svg>`:''};
  if(!d.px.length)out(1,'');else{const w=wd[0],from=(+END().slice(0,4)-1)+END().slice(4),p=d.px.filter(r=>addD(d.d0,r[0])>=from),b0=p[0][1],n_=p[0][4],a=p.map(r=>r[1]/b0),m=n_==null?a.map(()=>1):p.map(r=>r[4]/n_),mx=Math.max(...a,...m),mi=Math.min(...a,...m),x=i=>2+i/(p.length-1)*(w-14),y=v=>h-6-(v-mi)/((mx-mi)||1)*(h-16),A=a.map((v,i)=>[x(i),y(v)]),M=m.map((v,i)=>[x(i),y(v)]),[u,dn]=between(A,M);
    out(1,(n_==null?'':`<path class="bnd" style="fill:${CO()}" d="${u}"/><path class="bndm" d="${dn}"/>`)+`${n_==null?'':`<path class="line" style="stroke-width:2" d="${pathOf(M)}"/>`}<path class="line life ${w0.on?'yours':''}" style="stroke-width:3" d="${pathOf(A)}"/>`+shareDot(x(p.length-1),A.at(-1)[1],6,w0.stuck))}
  if(all100(HUNDRED[co])){const k=whole(HUNDRED[co][0])[3],c=(h-2)/10,s=c-(big?2.5:1.6);let o='';for(let i=0;i<100;i++){const row=9-Math.floor(i/10);o+=rc((i%10)*c,row*c+1,s,s,i<k?'now':'pale','rx="1"')}out(2,o)}
  else if(HUNDRED[co]||!d.q.length||!qOf(twin(d.q.at(-1).e))||!pair2(qOf(twin(d.q.at(-1).e)),d.q.at(-1)).every(v=>v>0))out(2,'');
  else{const l=d.q.at(-1),b=qOf(twin(l.e)),[v0,v1]=pair2(b,l),mx=Math.max(v0,v1),bw=Math.min(64,wd[1]*.34),y=v=>h-3-v/mx*(h-24);out(2,rc(0,y(v0),bw,h-3-y(v0),'was')+rc(bw+8,y(v1),bw,h-3-y(v1),'now')+T(bw/2,y(v0)-5,v0.toFixed(2),'','middle')+T(bw*1.5+8,y(v1)-5,v1.toFixed(2),'v','middle')+H(0,bw*2+8,h-3,'base'))}
  {const w=wd[2],a=PAID[co];if(a){const mw=Math.max(...a.e),mh=Math.max(...a.t),W1=Math.min(w-2,h*1.5),X=v=>v/mw*W1,Y=v=>h-2-v/mh*(h-4),gr=a.p[1]>a.p[0];out(3,(gr?'':rc(1,Y(a.t[0]),X(a.e[0]),h-2-Y(a.t[0]),'pale'))+rc(1,Y(a.t[1]),X(a.e[1]),h-2-Y(a.t[1]),'now')+`<rect class="edge3" x="2" y="${(Y(a.t[0])+1).toFixed(1)}" width="${(X(a.e[0])-2).toFixed(1)}" height="${(h-4-Y(a.t[0])).toFixed(1)}" style="fill:${gr?'var(--bg)':'none'};fill-opacity:.16;stroke:${gr?'var(--bg)':'var(--ink2)'};stroke-width:1.75"/>`+T(9,gr?Y(a.t[1])+20:h-10,a.t[1],'inv'))}
    else if(w0.stuck&&d.shares?.length>1){const o=d.shares.map(r=>r[1]),mx=Math.max(...o),g=w/o.length;out(3,o.map((v,i)=>rc(i*g+1,h-3-v/mx*(h-22),g*.74,v/mx*(h-22),i===o.length-1?'now':'was')).join('')+T(w-g*.6,14,o.at(-1).toFixed(1),'v','middle')+H(0,w,h-3,'base'))}
    else if(w0.n3>0&&MIDDLE[co]){/* not compared with a year ago: beside the middle company of its sector, as the bars of the fourth answer */const v=[w0.n3,MIDDLE[co][1]],mx=Math.max(...v),rh=(h-4)/3,bh=Math.min(big?34:20,rh-6);out(3,v.map((q,i)=>{const y0=h-3-(2-i)*rh+(rh-bh),W1=Math.max(1.5,q/mx*(w-2)),ins=W1>(i?112:36),t=i?ins||W1+8+wide('the middle one')<=w?'the middle one':'middle'/* five boxes on a small laptop leave it less room than its letters take */:String(Math.round(q));return rc(1,y0,W1,bh,i?'was':'now')+(big?T(ins?10:W1+8,y0+bh/2+5,t,ins&&!i?'inv':'nm'):'')}).join(''))}
    else out(3,'')}
  {const w=wd[3],a=MONEY[co];if(a){const mx=Math.max(1,...a.map(r=>r[1])),n=a.length,rh=(h-4)/n,bh=Math.min(big?34:20,rh-6);out(4,a.map((r,i)=>{const y0=h-3-(n-i)*rh+(rh-bh),W1=Math.max(1.5,r[1]/mx*(w-2)),ins=W1>80;return rc(1,y0,W1,bh,i===0?'now':i===1?'was':'sect')+(big?T(ins?10:W1+8,y0+bh/2+5,['in','buildings, machines','lent, new shares'][i],ins&&i===0?'inv':'nm'):'')}).join(''))}else out(4,'')}
  if(!d.tr.length)out(5,'');else{const w=wd[4],t=d.tr.map(r=>r[1]);const mx=Math.max(...t),g=Math.min(40,w/t.length);out(5,t.map((v,i)=>rc(i*g+1,h-3-v/mx*(h-12),g*.72,Math.max(1.5,v/mx*(h-12)),i===t.length-1?(w0.stuck?'due':'now'):'was')).join('')+H(0,g*t.length,h-3,'base'))}
}
/* the middle share of a period: in the index of 750, of its members of the first day; of the smaller companies we have only the list of today */
function middleOf(){
  const d=D(),p=d.per.at(-1);if(p[8]==null)return'';
  if(d.first_day)return`Middle: the middle one of ${GROUP()} on the first day of the period.`;
  return`Middle: the middle one of today’s ${OF_(d.of)}; those that fell out are missing${p[10]<d.of?`, and only ${p[10]} have ${p[0]===12?'a year':p[0]===1?'a month':num(p[0])+' months'} of prices`:''}.`;
}
/* the exchange may ask for every trade in a share to be delivered: said where the page asks whether it can be sold */
const limitedLine=()=>D().limited?`<b>The exchange has limited its trading since ${longDay(D().limited)}${END()>addD(D().limited,330)?' '+D().limited.slice(0,4):''}:</b> every trade must be delivered, so it cannot be bought and sold on the same day.`:'';
/* ---------- the two folds of the rule ---------- */
const OF_=n=>n==null?n:n.toLocaleString('en-IN');
const OFALL=()=>META.main==='n1000'?'of the Nifty 1000':'of all '+LISTW();
/* the group its place is counted in, by the name every page has for it: "the list" is the 20 held on paper */
const GROUP=()=>({n1000:'the Nifty 1000',small:'the smaller companies'}[META.main]||'the 750');
const LISTW=()=>OF_(D().of)+({n1000:' of the Nifty 1000',small:' smaller companies'}[META.main]||'');
function test(){
  const d=D(),r=RULES[co],row=a=>`<tr><th scope="row">${a[0]}</th><td><b>${a[1]}</b></td><td>${a[2]}</td></tr>`,tb=(h,a)=>`<h3>${h}</h3><div class="push"><table class="tbl num"><thead><tr><th scope="col">Rule</th><th scope="col">Line</th><th scope="col">Now</th></tr></thead><tbody>${a.map(row).join('')}</tbody></table></div>`;
  if(!r){put('rules',`<p class="say">${Wd().norules}</p>`);put('rulehead',Wd().rulehead)}
  else{put('rules',(r.sell?tb('Any one of these sells',r.sell):`<p class="say">${Wd().nobook||'It is not held, so none of the three selling limits counts for it.'}</p>`)+tb('Both must hold before it is bought',r.buy)+`<p class="fine">The rule fills free places with the best of those that pass, at most ${Math.floor(RN.n*RN.sector/100)} of its ${RN.n} in one sector.${Wd().notranked||d.of==null?'':` ${r.pass||'None'} of the ${r.small?OF_(r.of)+' smaller companies':OF_(r.of)} pass${r.pass<2?'es':''}.`} Closing prices of ${longDay(END())}; the averages move each day. It looks once a month, next on ${r.next}${r.sell?', so a sale can come far below a selling limit':''}.</p>`);
  put('rulehead',r.sell?`${cap(num(r.sell.length))} that sell${r.sell.length===1?'s':''}, two that buy, each with its price.`:'Two that buy, each with its price.')}
  if(Wd().notranked||d.of==null){put('made',`<p class="say">${Wd().notranked||'It is in none of our four groups of companies, so it has no score and no rank.'}</p>`);put('madehead',Wd().madehead||'Not ranked.');return}
  if(!d.per.length){put('made',`<p class="say">A place needs ${RN.minrank} trading days of prices; this share has ${d.px.length}.</p>`);put('madehead','Not made yet.');return}
  const n5=d.per.length,was=d.five.slice(0,4).map((v,i)=>v==null?null:[['6M','3M','2M','1M'][i],ord(v)]).filter(Boolean);
  put('madehead',`${ord(d.place)} ${OFALL()} by a score of ${n5===5?'five':'the '+num(n5)} periods${n5===5?'':' it has'}.`);
  const tb2=(h,cols,f)=>`<div><h3>${h}</h3><div class="push"><table class="tbl num"><thead><tr>${['Over',...cols].map(c=>`<th scope="col">${c}</th>`).join('')}</tr></thead><tbody>${d.per.map(p=>`<tr><th scope="row">${SP(p[0])}</th>${f(p).map(v=>`<td>${v}</td>`).join('')}</tr>`).join('')}</tbody></table></div></div>`;
  put('made','<div class="twotab">'+tb2('Its change',['Share','Market','Lead','Middle'],p=>[`<b>${pc(p[2])}</b>`,pc(p[3]),p[4]==null?NA:mn(p[4],(p[4]<0?'':'+')+Math.abs(p[4]).toFixed(1)),pc(p[8])])+tb2('Its place and its falls',['By change','<a href="guide#sharpe">Sharpe</a>','Deepest fall','Middle'],p=>[ord(p[5]),mn(p[6],Math.abs(p[6]).toFixed(2)),sg(p[7]),sg(p[9])])+'</div>'+(was.length?`<div><h3>Its place before</h3><div class="push"><table class="tbl num" id="wasplace"><thead><tr>${['Ago',...was.map(q=>q[0]),'Now'].map(c=>`<th scope="col">${c}</th>`).join('')}</tr></thead><tbody><tr><th scope="row">Place</th>${was.map(q=>`<td>${q[1]}</td>`).join('')}<td><b>${ord(d.place)}</b></td></tr></tbody></table></div></div>`:'')+
    `<p class="say"><b>Its score is ${mn(d.score,Math.abs(d.score).toFixed(2))}.</b> For each period the Sharpe, how steadily it rose, is set against all ${OF_(d.of)} shares; ${n5===5?`the five count ${PARTS} of 100.`:`the five would count ${PARTS} of 100; it has the first ${num(n5)}, and they alone count.`} By this score it is ${ord(d.place)} ${OFALL()}; ${was.length?`its places before, counted over today\u2019s ${OF_(d.of)}, stand in the table.`:'we have no earlier place of it.'}${d.other.length?' In the other groups: '+d.other.map(o=>`${ord(o[1])} of the ${o[2].toLocaleString('en-IN')} of ${o[0]}`).join(', ')+'.':''}</p><p class="fine">${middleOf()} Changes are of closing prices, without dividends, from the last trading day on or before the same date. Lead: points over the Nifty Total Market. Sharpe is the change over its swings, not for a year.${d.week.length>30?' Places of past weeks are counted with today\u2019s rule.':''}</p>`);
}
/* the profit of the last quarter for each share: two figures side by side, without other income and as filed, by one rule for every share that is no lender. A change is a per cent only where a per cent is true (S364: from LEAST, or finer than whole crores) */
function twoProfits(){
  const w=Wd(),b0=D().q.at(-1);if(w.lender||!b0)return null;const a=qOf(twin(b0.e)),b=fit(b0,a),Q=w.older?qn(b.e):Q3(b.e)[0],r=(v,p=1)=>v<0?`a loss of ${inr(-v,2)}`:p?inr(v,2):v.toFixed(2),bad=nc(b)?b:a&&nc(a)?a:null,s6=t=>[t,'A share\u2019s profit as filed is our count, the owners\u2019 profit over all its shares; the company\u2019s own figure can be another.',w.s6x].filter(Boolean).join(' ');
  if(!a||a.eps==null||bad)return{h6:`Profit a share as filed: ${r(b.eps)}${a?.eps==null?'':` after ${r(a.eps,0)}`}.`,s6:s6(bad?`${Q} against a year before. Not compared: in ${qn(bad.e)} ${ncWhy(bad)}.`:`${Q}. We do not have the quarter a year before.`),l2:[`Profit a share, ${Q}, as filed: ${r(b.eps)}.`,w.l2x].filter(Boolean).join(' ')};
  const say=(x,y)=>{const g=(y/x-1)*100,n=Math.round(Math.abs(g));return x<=0?[y>0?`from ${x<0?'a loss':'nothing'} to ${r(y)}`:x<0?`still ${r(y)}`:r(y)]:y<=0?[`${r(y)} after ${r(x)}`]:Math.abs(g)<2?['about the same']:!sure(a,b)&&a.x<LEAST?[`${g>0?'up':'down'} from ${r(x)} to ${r(y,0)}`]:g>200?['over 3 times as much']:[`${n}% ${g>0?'more':'less'}`,`${n}%`]},
    /* the picture under it has the filing's own figure of the quarter; where the change is the same to a per cent, or is told in rupees alone, it is told here too (Sigma Advanced: 2.02, not 2.05) */
    m0=say(a.ex,b.ex),m9=b0.ex!=null&&Math.abs(b0.ex/b.ex-1)<.02?say(a.ex,b0.ex):null,asPic=!!m9&&(m9[0]===m0[0]||!m0[1]),m=asPic?m9:m0,own=asPic?b0.ex:b.ex,f=say(a.eps,b.eps),same='about the same',two=m[0]===same&&f[0]===same?'about the same, for its own business and as filed':`its own business ${m[0]}; as filed ${f[0]}`,o1=b.eps-b.ex,o0=a.eps-a.ex,part=m[0]===f[0]||r(o1)===r(o0)?'':` They differ because ${OI} came to ${inr(o1,2)} a share after ${inr(o0,2)}; that is no growth.`;/* first what the business did, then the filed figure and why it is another (S448) */
  /* the rupees under it, where the heading has not said both of them */
  /* a quarter with a filing beside one without is counted in two ways: the picture under it, the year and the times have the filing's figure, so that one is told, and then the one that is compared (Vedanta: 8.68, and 8.76 after 3.20) */
  const drawn_=b0.ex!=null&&!asPic&&r(b0.ex)!==r(b.ex)?r(b0.ex):'',M0=/₹/.test(m[0])&&a.ex>0;
  const M_=M0?'':`its own business ${drawn_?`${drawn_}; counted as the year before is, `:''}${r(own)} after ${r(a.ex,0)}`,F_=/₹/.test(f[0])&&a.eps>0?'':`as filed ${r(b.eps,M_?0:1)} after ${r(a.eps,0)}`,
    told=(F_||M_?cap([M_,F_].filter(Boolean).join(', '))+'.':'')+part+(M0&&drawn_?`${F_||part?' ':''}By its own filing it is ${drawn_} for the business alone, as in <a href="#c-quarters">the picture below</a>; we do not have that of the year before, so the two are counted by our file here.`:'');
  /* the four figures as two rows (and why they differ as a third); only where one count holds for both quarters */
  const ch=(t,x,y)=>!/₹/.test(t)?t:y===0?'nothing now':y<0?x<0?'still a loss':'to a loss':x<0?'from a loss':x===0?'from nothing':y>x?'more':'less',row=(n,y,x,c)=>`<tr><th scope="row">${n}: ${c}</th><td><b>${inr(y,2)}</b></td><td>${inr(x,2)}</td></tr>`,
    rows6=drawn_?'':`<table class="tbl num"><thead><tr><th scope="col"><span class="vh">For each share</span></th><th scope="col">${qs(b.e)}</th><th scope="col">A year before</th></tr></thead><tbody>${row('Its own business',own,a.ex,ch(m[0],a.ex,own))}${part?row(cap(OI),o1,o0,'no growth'):''}${row('As filed',b.eps,a.eps,ch(f[0],a.eps,b.eps))}</tbody></table>`;
  return{rows6,h6:`Profit a share: ${two}.`,s6:s6((rows6?`${Q} against a year before.`:`${Q} against a year before. ${told}`)+(m[0]===same&&Math.abs(b.x/a.x-1)>=.05?` In all ${inr(b.x)} Cr after ${n0(a.x)}, spread over ${b.x>a.x?'more':'fewer'} shares.`:'')),l2:[/for each share$/.test(w.k2)?`${Q}, its own business; as filed ${f[0]}.`:`Profit a share, ${Q}: ${two}.`,w.l2x].filter(Boolean).join(' ')}}
/* ---------- the whole page for one company ---------- */
/* the list a share outside the 750 stands in: every way out takes it along, to the plan, the Screener, the menu. ?list= says from which list one came, when it stands there too */
{const l=listAsked();if(l)listHold(l)}
const LISTIN=()=>{const L=META.lists||{},l=listAsked();return l in L?l:L.tm?'':L.small?'small':L.n1000?'n1000':''};
const LISTQ={'':'',n1000:'?list=nifty1000',n500:'?list=nifty500',small:'?list=small'},DASHQ={'':'',n1000:'?list=nifty_1000',n500:'?list=nifty_500',small:'?list=smaller_companies'};
/* the row of its sector on Sectors: that page opens it by its name there */
const SECID={healthcare:'healthcare',automobiles:'automobile-and-auto-components','consumer services':'consumer-services',property:'realty',textiles:'textiles','oil and gas':'oil-gas-consumable-fuels',services:'services',technology:'information-technology','everyday goods':'fast-moving-consumer-goods','household goods':'consumer-durables',finance:'financial-services','capital goods':'capital-goods',chemicals:'chemicals',telecom:'telecommunication',power:'power','metals and mining':'metals-mining','building materials':'construction-materials',construction:'construction',media:'media-entertainment-publication','forest products':'forest-materials',diversified:'diversified',utilities:'utilities'};
function wayOut(){
  const l=LISTIN(),q=LISTQ[l],sec=SEC(),file=a=>(a.dataset.file??=a.getAttribute('href').split(/[?#]/)[0]);
  $$('#menu a').forEach(a=>{const f=file(a);a.href=f+(/dashboard/.test(f)?DASHQ[l]:/actions|screener|portfolio/.test(f)?q:'')});
  $('#toplan').href=file($('#toplan'))+(LISTQ[META.plan==='tm'?'':META.plan]??q)+'#tonight';$('#toall').href=file($('#toall'))+q;$('#tosec').href=file($('#tosec'))+'#'+(SECID[sec]?'s-'+SECID[sec]:'list');
  $('#toplan').hidden=!(Wd().on||Wd().inplan||mine.has(Wd().codes[0]));      // the plan has a word only on a share of the portfolio, one it would buy, and one the reader ticked as held
  put('seclinks',!sec?'':`<a href="screener${q?q+'&':'?'}sector=${encodeURIComponent(SECT[sec]||cap(sec))}">All of ${sec}, on the Screener <svg class="ic"><use href="#i-right"/></svg></a>`);
  /* a menu's entry is its page's name and, on a phone, a line under it */
  const b=$('#backto'),m=$$('#menu a').find(x=>x.textContent?.startsWith('Screener'));if(m)b.href=m.getAttribute('href')}
/* the sector's name in the Screener's address */
const SECT={'everyday goods':'Everyday goods','oil and gas':'Oil and gas','capital goods':'Capital goods'};
const NAMES=['band','h1','intro','rule','k1','k2','k3','k4','k5','l1','l2','l3','l4','l5','h1a','s1','spanall','h3','s3','h5','s5','lasts','back','backhead','h2','s2','h6','s6','rdhead','rdnot','roc','rochead','h8','s8','h8b','s8b','small','divi','h9','s9','lend','lendhead','cashhead','h11','s11','h12','s12','t1','twice'];
const CHECKED='As of December 2026, figures before March 2026 are not yet checked against annual reports.',WHY='We have no data on news or orders',PLEDGED='We have no data on pledged shares.';
const fill=t=>t.replace(/\{(\w+)\}/g,(m,k)=>({mid:MIDDLE[co]?.[1],})[k]??m);
const askNo=(n,q)=>`<span class="ask-no"><i>${n}</i>${q} </span>`;
const tellLink=t=>{$('#shortlink').textContent=t;const s=$('#say');if(s)s.textContent=t};
const safe=t=>String(t).replace(/[&<>"]/g,c=>'&#'+c.charCodeAt(0)+';');
function other(){
  const two=FIGURES.two,c=safe(FIGURES.typed);
  put('h1',two?`${safe(two[0])} became two companies.`:`We know no share with the code <span>${c||'(none)'}.</span>`);
  put('intro',two?`On ${two[1]}. Which one do you mean?`:'It may be a name and not a code, a share of another exchange, or one that left the exchange long ago. The search on the Screener knows names, codes and many old names.');
  put('rule',(two?two[2].map(([k,n])=>`<a class="on-link" href="stock?stock=${encodeURIComponent(k)}">${safe(n)} <svg class="ic"><use href="#i-right"/></svg></a>`).join(' '):'<a class="on-link" href="screener">Search on the Screener <svg class="ic"><use href="#i-right"/></svg></a>'));
  for(const e of [$('.kick'),$('#ruled .out'),$('#ruled .near1'),$('#answers'),$('#life'),$('#c-life'),$('#own'),$('#profit'),$('#money'),$('#owners'),$('.stops'),$('#watch'),$('.foot .ftop'),$('.acts [popovertarget]')])e?.remove();
  $('#ruled').classList.add('none');$('.asof b').innerHTML=day(AS_OF,{wd:1})+`<span class="wide"> ${AS_OF.slice(0,4)}</span>`;$('.asof a').removeAttribute('href');document.title=two?two[0]:'No such share';header()}
function render(){
  const w={...Wd(),...twoProfits()},d=D(),add=(k,t)=>w[k]=[w[k],t].filter(Boolean).join(' '),y=d.per.at(-1),fell=d.px.length?1-d.px.at(-1)[1]/d.hi[0]:0;
  /* why it moved: said at the price. What is not checked: at the first picture of its results. A share that doubled in a year, in the index of 750 the count was made for: what became of such shares */
  if(!(U.get('stock')||'').trim())w.intro='No share was named, so here stands the one in first place today. Name another in <a href="screener#find">the search of the Screener</a>. '+(w.intro||'');
  /* its quarters are of the company alone and its group files accounts too: said before the first figure of its profit (S461) */if(w.alone)w.l2=[w.alone,w.l2].filter(Boolean).join(' ');
  add('s1',WHY+(d.px.length?' and do not know why it moved.':'.'));add('s11',PLEDGED);{if(all100(HUNDRED[co]))add('s2',w.taxed);const k=all100(HUNDRED[co])?'s2':d.q.length?'s6':MONEY[co]?'s9':'';if(k)add(k,CHECKED)}
  if(y?.[0]===12&&y[2]>=100&&META.twice){const T_={up:[META.twice.up[0],0,META.twice.up[1]],fell:[META.twice.fell[0],0,META.twice.fell[1]],since:META.since},n=v=>Math.round(v);w.twice=`Of 100 shares that had doubled in a year, ${n(T_.up[0])} stood higher a year later, of all shares ${n(T_.up[2])}. ${n(T_.fell[0])>=n(T_.fell[2])?'But':'And only'} ${n(T_.fell[0])} once fell 30% from a later high, of all ${n(T_.fell[2])}. <small>Nifty 500 since ${T_.since}.</small>`}
  
  /* a part of this page or another page that is named can be pressed (S442) */
  {const card=`<a href="screener${(q=>q?q+'&':'?')(LISTQ[LISTIN()])}open=${encodeURIComponent(co)}">`;if(w.small)w.small=w.small.replace(/on the Screener/,m=>card+m+'</a>');if(w.s8)w.s8=w.s8.replace(/[Bb]y the charts of its profit/,m=>m.slice(0,3)+'<a href="#pairs">'+m.slice(3)+'</a>')}
  $('#twosix').hidden=!w.rows6;$('#twosix').innerHTML=w.rows6||'';
  NAMES.forEach(k=>{put(k,fill(w[k]||''));document.querySelectorAll('p[data-t='+k+']').forEach(e=>e.hidden=!w[k])});document.title=w.full+': Stock';
  if(d.limited){put('s12',(w.s12||'')+' '+limitedLine());$('p[data-t=s12]').hidden=false}
  
  {const g=selling();put('room',!g?'':!g.out.length?`<i style="--w:${Math.max(0,Math.min(1,g.gap/20)).toFixed(3)}"></i><u></u><span>It can fall <b>${un(g.gap,0)}</b> before it reaches its selling limit. The rule looks once a month, so it can fall much further before it is sold; there is no stop-loss.</span>`:`<svg class="ic"><use href="#i-care"/></svg><span>${g.out.join('. ')}</span>`);$('#ruled .near1').classList.toggle('past',!!g&&g.out.length>0)}
  put('kick',`<b>${w.codes[0]}</b>${SEC()&&w.codes[1]?`<span>${w.codes[1]}</span>`:''}<span>${w.codes[2]}</span>`+(w.codes[3]?`<span>${w.codes[3]}</span>`:'')+(w.on?`<span class="onl"><i class="sdot"></i>In the paper portfolio</span>`:''));
  $('.codes').classList.toggle('four',!!w.codes[3]);put('agesum',w.agesum);$('#stuck').hidden=!w.band;{$('.asof b').innerHTML=w.asof||day(AS_OF,{wd:1})+`<span class="wide"> ${AS_OF.slice(0,4)}</span>`}put('agpx',w.agpx);$('#moneypart').classList.toggle('bare',!MONEY[co]);$('#paidpart').classList.toggle('bare',!PAID[co]&&!w.stuck);$('#ruled').classList.toggle('none',!w.on);
  $('#notes').innerHTML=w.notes.map((n,i)=>`<li><i>${i+1}</i><span><b>${n[1]}.</b> ${n[2]}</span></li>`).join('');
  put('falls',d.per.length?`<div><dt>Its deepest fall<small>in ${d.per.at(-1)[0]===1?'one month':num(d.per.at(-1)[0])+' months'}</small></dt><dd>${un(d.per.at(-1)[7],0)}</dd></div><div><dt>The middle share’s deepest<small>${d.first_day?`of ${GROUP()} when these months began`:'of today’s '+LISTW()}</small></dt><dd>${un(d.per.at(-1)[9],0)}</dd></div>`.replace(/<div><dt>The middle share.*/,q=>d.per.at(-1)[9]==null?'':q):'');
  put('tosector',`${SEC()?'The sector, '+SEC():'All sectors'}: Sectors ${ico('right')}`);wayOut();
  put('when',w.when.map(([a,b])=>`<div><dt>${a}</dt><dd>${b}</dd></div>`).join(''));put('bank',w.bank?w.bank.map(([a,b])=>`<div><dt>${a}</dt><dd>${b}</dd></div>`).join(''):'');
  put('salesword',w.lender?'Income':'Sales');{const rs=$$('[name=what]'),has=k=>!(w.lender&&k==='m')&&[...d.q,...d.y].some(r=>val(r,k)[0]!=null);rs.forEach(r=>r.closest('label').hidden=!has(r.value));/* a choice without a single figure is not offered */if(!has(what)){const r=rs.find(r=>has(r.value));if(r){what=r.value;r.checked=true}}}
  $('#byset').hidden=!d.y.length||!d.q.length;if(!d.y.length)by='q';else if(!d.q.length){by='y';$$('[name=by]').forEach(r=>r.checked=r.value==='y')}
  $('#backfold').hidden=!w.back;$('#rdfold').hidden=!d.q.length;$('#c-rd').hidden=!d.rd.length;$('#rocfold').hidden=!w.roc;
  for(const [k,v] of [['agres',w.res],['agwhat',w.agwhat],['agcash',w.agcash],['agown',w.agown],['checks',w.checks]])put(k,v||'We do not have it');
  /* a check that failed is not left behind a closed fold */
  $('#ages').open=!!w.amiss||!phone.matches; /* the computer has no line to open it by: there it always stands open */
  /* how far back: only what the share has */
  const age=(dt(AS_OF)-dt(d.d0||AS_OF))/864e5;$$('[name=span]').forEach(r=>{const v=r.value;r.parentElement.hidden=v!=='all'&&+v>age-20});if(span!=='all'&&+span>age-20)span='all';$$('[name=span]').forEach(r=>r.checked=r.value===span);
  /* without the picture of ₹100 the second question begins in the light */
  $$('[data-q2]').forEach(a=>a.setAttribute('href',all100(HUNDRED[co])?'#hundred':'#result'));
  put('q2b',all100(HUNDRED[co])?'':askNo(2,'What does it earn?'));
  {const z=HUNDRED[co];if(z&&!all100(z))put('s6',(z[0][3]<0?Math.round(-z[0][3])<1?'Over twelve months it loses less than \u20B91 on each \u20B9100 it sells. ':`Over twelve months it loses ${R}${Math.round(-z[0][3])} on each \u20B9100 it sells. `:`Over twelve months its business keeps ${z[0][3]<.5?'less than '+R+'1':R+Math.round(z[0][3])} of each \u20B9100 it sells; ${z[0][2]<0?'tax came back':'one of the parts is under nought'}, so there is no picture of the parts. `)+(z[0][0]>=100&&z[0][3]>=.5?`That is not from what it sells: its running costs alone took ${R}${Math.round(z[0][0])}. `:'')+(w.taxed?w.taxed+' ':'')+(w.s6||''))}
  /* a stuck share: can I sell comes first in its part */
  const t=$('#traded');w.stuck?$('#sellslot').append(t):$('#holds').after(t);put('q5b',w.stuck?askNo(5,'Can I sell?'):'');put('q5',w.stuck?askNo(5,w.on?'Who else holds it?':'Who holds it?'):askNo(5,w.on?'Who else holds it, and can I sell?':'Who holds it, and can I sell?'));
  if(!d.q.length&&d.y.length){/* its years alone: what its last one made, and then the picture of all of them */const[o,l]=[d.y.at(-2),d.y.at(-1)],ok=o&&o.net!=null&&+l.e.slice(4)- +o.e.slice(4)===1,lo=v=>v<0?'a loss of '+crs(-v):crs(v);put('h7',l.net==null?cap(YEARS())+'.':`A ${l.net<0?'loss':'profit'} of ${crs(Math.abs(l.net))} in the year to ${long3(l.e)}${ok?`, after ${lo(o.net)}`:''}.`);
    put('s7',[l.sales==null?'':`${w.lender?'Income':'Sales'}: ${crs(l.sales)}${ok&&o.sales!=null?' after '+crs(o.sales):''}.`,'Its years as filed; we do not have its quarters.',CHECKED].filter(Boolean).join(' '))}
  if(d.q.length)put('h7',beatWords());if(d.q.length)put('s7',w.lender?`For each share, as filed. ${cap(SPAN_())} ${/^one /.test(SPAN_())?'is':'are'} shown.`:[oiWords(),beatElse()].filter(Boolean).join(' '));
  $('#lendfold').open=(d.y.at(-1)?.lend||0)>=30;
  test();QUEUE.do($('#m1'),()=>minis());life();three();place();hundred();stepsC();pairs();if(d.rd.length)rdays($('#c-rd'));area();times();money();cash();lend();owners();traded();
}
HOLD='figure.viz,.fiveband'; // when the choice changes, the picture one looks at stays where it is
if(!known)other();else{
const fold=folds();fold();render();header();
$$('[name=span]').forEach(r=>r.addEventListener('change',()=>{span=r.value;change(life,'The line now shows '+r.nextElementSibling.innerText)}));
$$('[name=over]').forEach(r=>r.addEventListener('change',()=>{over=r.value;change(life,'The picture now shows '+r.nextElementSibling.innerText/* of its long and its short word the one that is seen */)}));
$$('[name=by],[name=what]').forEach(r=>r.addEventListener('change',()=>{by=$('[name=by]:checked').value;what=$('[name=what]:checked').value;change(pairs,WHAT()[what][0]+(by==='q'?', by quarter':', by year'))}));
/* on the watchlist is not "I hold it": the share goes among the Watchlist's own rows, unheld; taken off, it is held no more either, and a second press brings back what it was */
{const b=$('#watch'),k=Wd().codes[0],rows=()=>keptList('watch')||[...mine].map(c=>({c,h:true,d:''})),on=()=>rows().some(x=>x.c===k&&!x.o),say=()=>b.setAttribute('aria-pressed',on());let was=null;say();
  b.addEventListener('click',()=>{const w=rows(),r=on()?w.find(x=>x.c===k):null;store.set('watch',JSON.stringify([...w.filter(x=>x.c!==k),...(r?[]:[was??{c:k,h:false,d:AS_OF}])]));if(r)was=r;const h=r?false:!!was?.h;if(mine.has(k)!==h){h?mine.add(k):mine.delete(k);store.set('mine',JSON.stringify([...mine]))}say()})}
/* a results day opens its result: the pairs show that quarter */
$('#openres').addEventListener('click',e=>{e.preventDefault();by='q';$('[name=by][value=q]').checked=true;pairs();const end=nearRes.slice(0,8)+({'03':'31','06':'30','09':'30','12':'31'})[nearRes.slice(5,7)],i=pairIdx.get(end);$('#pairs').scrollIntoView({block:'start'});if(i!=null){const r=$('#c-quarters .scrub');r.focus({preventScroll:true});r.value=i;r.dispatchEvent(new Event('input',{bubbles:true}))}});
/* a link that leads into a fold opens it */
addEventListener('click',e=>{const a=e.target.closest('a[href^="#"]');const t=a&&a.hash.length>1&&document.getElementById(a.hash.slice(1));if(t?.matches('details'))t.open=true});
let mw=0;QUEUE.do($('#bar'),()=>{mw=innerWidth});addEventListener('resize',()=>{if(mw&&innerWidth!==mw){mw=innerWidth;minis();room4()}});document.fonts.ready.then(()=>{QUEUE.later($('#m1'),()=>minis());QUEUE.later($('#c-life'),()=>room4())});
phone.addEventListener('change',()=>{fold();render()});
$('#chart').href='https://www.tradingview.com/chart/?symbol=NSE:'+encodeURIComponent(FIGURES.code.replace(/[&-]/g,'_'));
slimBar();tabs([['share','#own'],['profit','#paid']]);
$('#shortlink').addEventListener('click',()=>{const u=new URL('./?stock='+encodeURIComponent(FIGURES.code),location.href.replace(/[^/]*$/,'')).href;(navigator.clipboard?.writeText(u)||Promise.reject()).then(()=>tellLink('Copied'),()=>tellLink(u))});
}
/* back to the page one came from, when it was one of this site's: ?from=watchlist, or the step before (frame.js) */
{const P={actions:'Actions',watchlist:'Watchlist',portfolio:'Portfolio',sectors:'Sectors',market:'Market',dashboard:'Dashboard',indices:'Indices',data:'Data',guide:'Guide',backtest:'Backtest',screener:'Screener'},step=history.state?.from,f=(U.get('from')||step||'').toLowerCase(),a=$('#backto');
  /* an arrow back only to where he was: who opened the address itself has a plain link to all shares */
  if(P[f]){$('svg',a)?.removeAttribute('hidden');$('span',a).textContent=P[f];const m=$$('#menu a').find(x=>x.textContent?.startsWith(P[f]));if(m)a.href=m.getAttribute('href');if(step===f)a.addEventListener('click',e=>{e.preventDefault();e.stopPropagation();history.back()})}}
