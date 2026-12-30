/* ================= actions.js: the Actions page. Everything it calls and does not define is in theme.js; the figures come from approved.json (A), live28.js (LIVE), data.json (U750, OUTW): see build.js ================= */
const A=id=>F[id],QS=new URLSearchParams(location.search);
const NEWS=['nobook','ended','few'].includes(QS.get('day'))?QS.get('day'):'';/* the two portfolios without a plan: before the first list, and at the end of a record */
const LIST=NEWS==='nobook'?'n1000':NEWS==='ended'?'comb':['n1000','small'].includes(QS.get('list'))?QS.get('list'):'tm',TM=LIST==='tm'&&!NEWS;
const VIEW=NEWS||(TM&&['one','check','after','missing','own'].includes(QS.get('day'))?QS.get('day'):'ordinary');
const DAY=['one','check','after','nobook','ended','few'].includes(VIEW)?VIEW:'ordinary',ONE=DAY==='one',CHECK=DAY==='check',AFTER=DAY==='after',EARLY=!CHECK&&!AFTER;
/* the evening and the list decide what stands on the page; the rest is taken out */
$$('[data-on],[data-list]').forEach(e=>{const a=e.dataset.on,b=e.dataset.list;if(a&&!a.split(' ').includes(DAY)||b&&!b.split(' ').includes(LIST))e.remove()});
document.documentElement.dataset.day=DAY;document.body.classList.toggle('few0',!TM);$('h1').id='h1';

/* ---------- names ---------- */
const SHORT={'SIGMA ADVANCED SYSTEMS LTD.':'Sigma','Cupid Ltd.':'Cupid','Shyam Metalics and Energy Ltd.':'Shyam Metalics','Welspun Living Ltd.':'Welspun','PVR INOX Ltd.':'PVR Inox','Kotak Mahindra Bank Ltd.':'Kotak','Leela Palaces Hotels & Resorts Ltd.':'Leela','Allied Blenders and Distillers Ltd.':'Allied Blenders','Gland Pharma Ltd.':'Gland','Anand Rathi Wealth Ltd.':'Anand Rathi','Madhya Bharat Agro Products Ltd.':'Madhya Bharat','Sona BLW Precision Forgings Ltd.':'Sona BLW','Greaves Cotton Ltd.':'Greaves','Shreeji Shipping Global Ltd.':'Shreeji','Ather Energy Ltd.':'Ather','Pearl Global Industries Ltd.':'Pearl Global','Sansera Engineering Ltd.':'Sansera',"Divi's Laboratories Ltd.":'Divi’s','Laurus Labs Ltd.':'Laurus','Sai Life Sciences Ltd.':'Sai Life','Navin Fluorine International Ltd.':'Navin Fluorine','Glenmark Pharmaceuticals Ltd.':'Glenmark','Akums Drugs and Pharmaceuticals Ltd.':'Akums','Rubicon Research Ltd.':'Rubicon','Indo Count Industries Ltd.':'Indo Count','Indian Hotels Co. Ltd.':'Indian Hotels','Saregama India Ltd':'Saregama','Punjab National Bank':'Punjab National','Emcure Pharmaceuticals Ltd.':'Emcure','Diamond Power Infrastructure Ltd.':'Diamond Power','Acutaas Chemicals Ltd.':'Acutaas','Shilpa Medicare Ltd.':'Shilpa','Syrma SGS Technology Ltd.':'Syrma','SKY GOLD AND DIAMONDS Ltd.':'Sky Gold','SUDEEP PHARMA LTD':'Sudeep Pharma',
'STEEL STRIPS WHEELS LTD.':'Steel Strips','TOURISM FINANCE CORP. OF':'Tourism Fin.','KPL':'Kwality','KRISHANA PHOSCHEM LIMITED':'Krishana','FILATEX INDIA LTD':'Filatex','RAYMOND LTD':'Raymond','STANDARD ENGNG TCNLGY LTD':'Standard Engg.','BAAZAR STYLE RETAIL LTD':'Baazar Style','RATNAVEER PRECISION ENG L':'Ratnaveer','SPECTRUM ELECTRIC IND LTD':'Spectrum','FINE ORGANIC IND. LTD.':'Fine Organic','ALEMBIC PHARMA LTD':'Alembic','BLS E-SERVICES LIMITED':'BLS E-Services','SYNCOM FORMU (I) LTD':'Syncom','CHEMPLAST SANMAR LIMITED':'Chemplast','MACPOWER CNC MACHINES LTD':'Macpower','SANGAM (INDIA) LTD':'Sangam','HMA AGRO INDUSTRIES LTD':'HMA Agro','KDDL LIMITED':'KDDL','KABRAEXTRUSION':'Kabra','AMIR CHAND JAG KUM (E) L':'Amir Chand','RAGHAV PRODUCTIVITY ENH L':'Raghav','SHUKRA MEDTECH LIMITED':'Shukra','ORIENT HOTELS LTD':'Oriental Hotels','NITIN SPINNERS LIMITED':'Nitin','SBC EXPORTS LIMITED':'SBC Exports','ALIVUS LIFE SCIENCES LTD':'Alivus','GRETEX CORPORATE SERVICES':'Gretex','BLISS GVS PHARMA LTD':'Bliss GVS'};
const FULL={'Shreeji Shipping Global Ltd.':'Shreeji Shipping','Gland Pharma Ltd.':'Gland Pharma','Ather Energy Ltd.':'Ather Energy','Laurus Labs Ltd.':'Laurus Labs',"Divi's Laboratories Ltd.":'Divi’s Laboratories','Anand Rathi Wealth Ltd.':'Anand Rathi Wealth','Madhya Bharat Agro Products Ltd.':'Madhya Bharat Agro','Sai Life Sciences Ltd.':'Sai Life Sciences','Sansera Engineering Ltd.':'Sansera Engineering','Rubicon Research Ltd.':'Rubicon Research','Syrma SGS Technology Ltd.':'Syrma SGS','SG Mart Ltd.':'SG Mart','SIGMA ADVANCED SYSTEMS LTD.':'Sigma Advanced Systems','Kotak Mahindra Bank Ltd.':'Kotak Mahindra Bank','Leela Palaces Hotels & Resorts Ltd.':'Leela Palaces','Greaves Cotton Ltd.':'Greaves Cotton','Welspun Living Ltd.':'Welspun Living','Punjab National Bank':'Punjab National Bank','Shilpa Medicare Ltd.':'Shilpa Medicare','STEEL STRIPS WHEELS LTD.':'Steel Strips Wheels','KPL':'Kwality Pharmaceuticals','TOURISM FINANCE CORP. OF':'Tourism Finance','STANDARD ENGNG TCNLGY LTD':'Standard Engineering','SPECTRUM ELECTRIC IND LTD':'Spectrum Electric','ALEMBIC PHARMA LTD':'Alembic Pharma'};
const nm=c=>SHORT[c]||c.replace(/ (Ltd\.?|LTD\.?|LIMITED|Limited)$/,''),fn=c=>FULL[c]||nm(c);
/* a name in a table is a link to that share's own page; in this single file it ends at the foot, where that is said. On the site: href="/stock?symbol=…" */
const link=(c,t=fn(c))=>`<a class="nl" href="#names">${t}</a>`;
const rs=v=>'\u20B9'+Math.round(v).toLocaleString('en-IN'),px=v=>v.toLocaleString('en-IN',{minimumFractionDigits:2,maximumFractionDigits:2}),lakh=v=>'\u20B9'+v/1e5+' lakh';

/* ---------- the evening's plan, one shape for every view ----------
   ins: the shares that stay, c company, p place, h and a: can fall so many % before the 20% line and before the 200-day average; was: place a month ago (23 November; 27 November on the 28th), was3: three months ago (24 September; 28 September on the 28th), "did not pass" when it did not pass the filters then */
const MV=A('AC13_climbed_and_fell').series,WAS={};[...MV.climbed_in,...MV.fell_out,...MV.stayed].forEach(r=>WAS[r.company]=r.place_23_nov);Object.assign(WAS,WASX);
const LINE=A('AC14_first_in_line').series.rows,row=r=>({c:r.company,p:r.place,h:r.can_fall_to_20pct_line,a:r.can_fall_to_200_day,was:TM&&WAS[r.company]?ord(WAS[r.company]):null,was3:TM&&r.company in WAS3?ago(WAS3[r.company]):null}),ago=v=>+v?ord(+v):'did not pass';
const TWENTY=A('AC4b_sigma').series.rows.map(row);
const PLAN=(()=>{
  if(!TM){const S=LIST==='n1000'?A('AC28_nifty_1000_tonight').series:A('AC29_smaller_companies_tonight').series;return{ins:S.stay_least_to_fall_first.map(row),out:S.would_leave.map(r=>({c:r.company,p:r.place,why:r.line==='place'?ord(r.place)+', past 90th place':un(r.below_high_pct)+' below its one-year high'})),come:S.would_come_in.map(r=>({c:r.company,p:r.place})),wait:S.then_in_line.map(r=>({c:r.company,p:r.place}))}}
  if(ONE)return{ins:LIVE.stays.map(([c,p,m1,m3,a,h])=>({c,p,h,a,was:ago(m1),was3:ago(m3)})),out:[{c:LIVE.leaves.company,why:'more than 20% below its one-year high'}],come:[{c:LIVE.comes.company,p:LIVE.comes.place}],wait:LIVE.wait.map(([c,p])=>({c,p}))};
  return{ins:TWENTY,out:[],come:[],wait:LINE.slice(0,5).map(r=>({c:r.company,p:r.place,was:ord(r.place_23_nov),b:un(r.below_high_pct)}))}})();
PLAN.ins.forEach(q=>q.room=Math.min(q.h,q.a));
const NEAR=[...PLAN.ins].sort((a,b)=>a.room-b.room),NOW=ONE?'2026-12-28':'2026-12-24',MONTH=ONE?'on 27 Nov':'on 23 Nov',MONTH3=ONE?'on 28 Sep':'on 24 Sep';

/* ---------- drawing ---------- */
const rect=(x,y,w,h,st,r=4,c='')=>`<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${Math.max(0,w).toFixed(1)}" height="${Math.max(0,h).toFixed(1)}" rx="${r}" class="${c}" style="${st}"/>`;
const box=(x,y,w,h)=>rect(x,y,w,h,'fill:none;stroke:var(--ink);stroke-width:2');
const D=(x,y,c,r=6)=>`<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${r}" style="fill:${c}"/>`;
const O=(x,y,c,r=5.5)=>`<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${r}" style="fill:var(--bg);stroke:${c};stroke-width:2.25"/>`;
const CUR=(x,y,r=10)=>`<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${r}" style="fill:none;stroke:var(--ink);stroke-width:2.25"/>`;
const LN=(x1,y1,x2,y2,c='wall')=>`<line x1="${x1.toFixed(1)}" y1="${y1.toFixed(1)}" x2="${x2.toFixed(1)}" y2="${y2.toFixed(1)}" class="${c}"/>`;
const lines=(x,y,a,c='',step=19,an='start')=>a.map((t,i)=>T(x,y+i*step,t,c,an)).join('');
const arrow=(x,y,down)=>`<path class="wall thin" d="${down?`M${x} ${y}v14m-5 -5l5 5l5 -5`:`M${x} ${y}h14m-5 -5l5 5l-5 5`}"/>`;
const B6='style="font-weight:600"';

/* ---------- 1. the calendar: what the plan showed on the last evenings, tonight, the check, the trades ---------- */
function cal(){
  const host=$('#c-cal');if(!host)return;
  const RATE=k=>A('AC2_how_settled').series.total_market.find(r=>r.evenings_before===k),SHOWN=A('AC1_plan_tonight').series.rows,ev=k=>k===1?'one evening before':num(k)+' evenings before',BEFORE={'2026-12-24':3,'2026-12-28':2,'2026-12-29':1};
  const nobody=n=>n?cap(num(n)):'None',B=[];
  if(EARLY){
    const days=TM&&!phone.matches?['2026-12-21','2026-12-22','2026-12-23','2026-12-24','2026-12-28','2026-12-29']:['2026-12-24','2026-12-28','2026-12-29'];
    days.forEach(d=>{const now=d===NOW,past=d<NOW,r=SHOWN.find(q=>q.date===d),k=BEFORE[d],out=now?PLAN.out.length:r?r.leaves.length:0;
      const say=now?(PLAN.out.length?[['',PLAN.out.length>1?cap(num(PLAN.out.length)):fn(PLAN.out[0].c),'would leave'],['',PLAN.come.length>1?cap(num(PLAN.come.length)):fn(PLAN.come[0].c),'would come in']]:[['','None','would leave'],['','None','would come in']])
        :past?(r.leaves.length?[['',fn(r.leaves[0]),'would have left'],['',fn(r.comes[0]),'come in']]:[['','None','would have left']])
        :TM?[['',RATE(k).exits_happened_of_100+' of 100',phone.matches?'did leave':'shown leaving did'],['',RATE(k).arrivals_happened_of_100+' of 100',phone.matches?'came in':'shown coming in did']]:[['','Not decided','yet']];
      B.push({d,kind:now?'now':past?'past':'next',w:past||now?(out?num(out)+(phone.matches&&(innerWidth<350||out>1)?'':' shown'):'none'):'not yet',t:{h:day(d,{wd:1})+(now?', tonight':past?d<'2026-12-24'?', worked out afterwards':'':', '+ev(k)),r:say}})});
    B.push({d:'2026-12-30',kind:'due',w:'check',t:{h:'Wed 30\u00a0Dec, at the close',r:[['','The check:','the plan becomes final']]}},{d:'2026-12-31',kind:'due',w:'trades',t:{h:'Thu 31\u00a0Dec, at the close',r:[['','The trades','of what is decided']]}});
  }else B.push({d:'2026-11-30',kind:CHECK?'now':'due',w:'decided',t:{h:'Mon 30\u00a0Nov, at the close'+(CHECK?', tonight':''),r:[['','Decided','six and six']]}},{d:'2026-12-01',kind:AFTER?'now':'due',w:AFTER?'traded':'trades',t:{h:'Tue 1\u00a0Dec, at the close'+(AFTER?', tonight':''),r:[['',AFTER?'Traded':'The trades:','six and six']]}},{d:'2026-12-30',kind:'next',w:'next check',t:{h:'Wed 30\u00a0Dec, at the close',r:[['','Next check:','the plan becomes final']]}},{d:'2026-12-31',kind:'next',w:'its trades',t:{h:'Thu 31\u00a0Dec, at the close',r:[['','The trades','of what is decided']]}});
  const n=B.length,me=B.findIndex(b=>b.kind==='now');
  frame(host,{n,near:true,read:'Read the calendar day by day',rest:B[me].t,label:'The days around the check. '+B.map(b=>b.t.h+': '+b.t.r.map(r=>r[1]+' '+r[2]).join(', ')).join('. ')+'.',tip:i=>B[i].t,
    draw(w,g){const sm=w<560,gap=sm?5:7,l=g,cw=(w-2*g-gap*(n-1))/n,h=sm?76:78,x=i=>l+i*(cw+gap);let s='';
      B.forEach((b,i)=>{const X=x(i),pad=sm?8:11,d=dt(b.d),due=b.kind==='due',ink=due?'fill:var(--onfill)':b.kind==='past'?'fill:var(--ink2)':'fill:var(--ink)',lit=CHECK;
        s+=rect(X+1,1,cw-2,h-2,due?(lit?'fill:var(--fill-pale)':'fill:var(--fill)')+(AFTER?'':';stroke:var(--onfill);stroke-width:1.25;stroke-dasharray:4 3'):b.kind==='now'?'fill:var(--soft);stroke:var(--ink);stroke-width:2.25':b.kind==='next'?'fill:none;stroke:var(--ink2);stroke-width:1.25;stroke-dasharray:4 3':'fill:var(--soft)',6);
        const wd=WD[d.getUTCDay()].slice(0,3)+'';
        s+=T(X+pad,sm?19:20,b.kind==='now'&&(sm||cw<96)?'tonight':wd,'','start',`style="${ink};${b.kind==='now'?'font-weight:650':''}${cw<60?';font-stretch:80%':''}"`)+(b.kind==='now'&&!(sm||cw<96)?T(X+cw-pad,20,'tonight','','end',`style="${ink};font-weight:650"`):'')+T(X+pad,sm?44:45,d.getUTCDate()+(EARLY?'':` <tspan style="font-size:var(--pic-word)">${MON[d.getUTCMonth()].slice(0,3)}</tspan>`),'v','start',`style="font-size:var(--pic-big);${ink}"`)+T(X+pad,h-11,b.w,'','start',`style="${ink};${due||b.kind==='now'?'font-weight:600':''}${sm||cw<86?';font-stretch:'+(cw<60?75:80)+'%':''}"`)});
      return{h,svg:s+'<g class="cur"></g>',pts:B.map((b,i)=>[x(i)+cw/2,h/2]),top:0,bot:h,cur:i=>box(x(i)+1,1,cw-2,h-2)}}});
}

/* ---------- 2. the room: 20 inside, a door for those who come, two walls for those who leave ---------- */
const BANDS=[[1,40],[41,60],[61,75],[76,90]],rowOf=p=>BANDS.findIndex(b=>p<=b[1]),colOf=r=>r>10?0:r>=5?1:2;
function room(){
  const host=$('#c-room');if(!host)return;const {ins,out,come,wait}=PLAN,queue=[...come.map(q=>({...q,in:1})),...(phone.matches&&ONE?wait.slice(0,3):wait)],pts=[...ins,...out.map(q=>({...q,out:1})),...queue.map(q=>({...q,q:1}))];
  const fall=(v,t)=>['','can fall '+un(v),'before '+t],K=ins.length;
  frame(host,{n:pts.length,near:true,read:'Read the picture share by share',
    label:`Inside: ${K} shares that would stay, sorted by place and by how far each can fall before it reaches a price line; nearest ${fn(NEAR[0].c)}, ${un(NEAR[0].room)}. Would leave: ${out.map(q=>fn(q.c)+', '+q.why).join('; ')||'none'}. ${come.length?'Would come in: '+and(come.map(q=>fn(q.c)))+'. ':''}First in line then: ${and(wait.map(q=>fn(q.c)))}.`,
    rest:!out.length?{h:'Nearest to a line',r:[['var(--yours)',nm(NEAR[0].c),'can fall '+un(NEAR[0].room),'sq']]}:{h:'Tonight',r:[['var(--yours)',String(K),out.length?'would stay':'inside','sq'],...(phone.matches?[]:[['',out.length?cap(num(out.length)):'None','would leave']]),['var(--mkt)',String(come.length||wait.length),come.length?'would come in':'first in line','sq']]},
    tip:i=>{const q=pts[i];return q.out?{h:fn(q.c)+' would leave: '+q.why,r:[]}:q.q?{h:fn(q.c)+(q.in?', would come in':', in line'),r:[['var(--mkt)',ord(q.p),'tonight','sq'],...(q.was?[['',q.was,MONTH]]:[]),...(q.b?[['',q.b,'below its high']]:[])]}
      :{h:(phone.matches?nm(q.c):fn(q.c))+': '+ord(q.p)+(q.was?', '+q.was+' '+MONTH:''),r:[['','can fall '+un(q.h),'before the 20% line'],['',un(q.a),'before it is below both averages']]}},
    how:'one dot is one share. Down: a lower place. To the right: less room to fall. '+(out.length?'Dashed: not decided. ':'')+'Orange: on the list. Blue: not on it.',
    table:{head:['Share','Can fall before the 20% line','Place',...(TM?['Place '+MONTH]:[]),'Before it is below both averages',''],rows:pts.map(q=>[fn(q.c),q.h?un(q.h):NA,q.p?ord(q.p):NA,...(TM?[q.was||NA]:[]),q.a?un(q.a):NA,q.out?'would leave: '+q.why:q.q?q.in?'would come in':'in line':'stays'])},
    draw(w,g){const sm=w<1080,P=[];let s='',h;
      const cell=(r,c)=>ins.filter(q=>rowOf(q.p)===r&&colOf(q.room)===c).sort((a,b)=>a.p-b.p),place=b=>ord(b[0])+' to '+ord(b[1]);
      const plan=(cx,cols,top,rh,step,pad)=>{let y=top;BANDS.forEach((b,r)=>{[0,1,2].forEach(c=>{const a=cell(r,c),n=cols[c],cw=(cx[c+1]-cx[c]-(c?0:!sm?15:w<375?8:0))/n,per=Math.max(1,Math.ceil(a.length/n));a.forEach((q,i)=>{const X=cx[c]+Math.floor(i/per)*cw+8,Y=y+pad+(i%per)*(c&&sm?38:step);
          s+=D(X,Y,'var(--yours)',sm?5.5:6.5)+T(X+(sm?9:13),Y+5,nm(q.c)+(c&&!sm?` <tspan style="font-weight:650">${un(q.room)}</tspan>`:''),'nm','start',sm?`style="font-stretch:${nm(q.c).length>12?w<375?75:78:nm(q.c).length>11&&w<375?78:88}%"`:'');if(c)s+=sm?T(X+9,Y+21,un(q.room),'n num'):'';P[ins.indexOf(q)]=[X,Y]})});y+=rh[r]});return y};
      const need=(r,cols,step,base,min)=>{const m=Math.max(...[0,1,2].map(c=>{const k=Math.ceil(cell(r,c).length/cols[c]);return k*(c&&sm?38:step)}));return Math.max(min,m+base)};
      if(!sm){const G=Math.max(232,Math.round(w*.2)),R=w-Math.max(226,Math.round(w*.185)),top=62,cols=[w>=1208?3:2,1,1],cw=w>1200?132:120,cx=[G+114,R-2*cw-14,R-cw-14,R],rh=BANDS.map((b,r)=>need(r,cols,27,13,34)),RH=rh.reduce((a,b)=>a+b),yb=top+RH,CS=come.length?16:0,gh=Math.max(42,(come.length*16+wait.length*9)/2+10),gy=top+Math.max(gh+(come.length?26:8),Math.min(74,RH/3));h=yb+30;
        s+=rect(G,top,R-G,RH,'fill:var(--soft)',0)+T(0,15,come.length?'Would come in':'First in line at the door','hd')+T(G,15,out.length?`Inside: ${K} would stay`:'Inside: the 20','hd')+T(R+26,15,'Would leave tonight','hd');
        s+=T(G+14,50,'place')+T(cx[0],32,'can fall so much before it reaches a price line')+['over 10%','5 to 10%','under 5%'].map((t,i)=>T(cx[i],50,t,'n','start',B6)).join('');
        BANDS.forEach((b,r)=>{const y=top+rh.slice(0,r).reduce((a,q)=>a+q,0);s+=T(G+14,y+23,place(b),'n','start',B6)+(r?LN(G,y,R,y,'grid'):'')+([0,1,2].some(c=>cell(r,c).length)?'':T(cx[0],y+23,'none tonight'))});
        [1,2].forEach(i=>s+=LN(cx[i]-8,top,cx[i]-8,yb,'grid'));plan(cx,cols,top,rh,27,19);
        s+=`<path class="wall" d="M${G} ${gy-gh}V${top}H${R}V${yb}H${G}V${gy+gh}"/>`+LN(G,gy-gh,G,gy+gh,'gate');
        const X=G-78;let y=44;const rows=[];queue.forEach((q,i)=>{if(i===come.length&&come.length){y+=30;s+=T(0,y-5,'Then in line','hd');y+=24}rows.push([q,y]);y+=q.in?32:28});
        rows.forEach(([q,yy],i)=>{const y1=yy,y2=come.length?gy-gh+12+(i<come.length?i*16:come.length*16+(i-come.length)*9):gy-28+i*(56/Math.max(1,rows.length-1)),m=(X+G)/2,e=q.in?G+24:G-6;s+=`<path class="way${q.in?' in':''}" d="M${X+8} ${y1}C${m} ${y1} ${m} ${y2.toFixed(1)} ${G-6} ${y2.toFixed(1)}${q.in?'H'+(G+18):''}"/>`+D(X,y1,'var(--mkt)',6.5)+(q.in?O(G+25,y2,'var(--yours)',5.5):'')+T(30,y1+5,ord(q.p),'num','end')+T(40,y1+5,nm(q.c),'nm','start',q.in?'style="font-weight:650"':'');P[K+out.length+i]=[X,y1]});
        s+=lines(0,Math.max(y+6,yb-24),come.length?['None comes in unless','one leaves.']:['The door is shut: none comes','in unless one leaves.'],'',18);
        const x0=R+26;if(out.length){out.forEach((q,i)=>{const yy=top+20+i*66,cut=q.why.indexOf(' its ')<0?q.why.length:q.why.indexOf(' its ')+4;s+=`<path class="way out" d="M${R+7} ${yy}H${R+28}"/>`+D(R,yy,'var(--yours)',6.5)+O(R+34,yy,'var(--mkt)',5.5)+T(R+48,yy+5,nm(q.c),'nm','start','style="font-weight:650"')+lines(R+48,yy+23,[q.why.slice(0,cut),q.why.slice(cut).trim()].filter(Boolean),'',17);P[K+i]=[R+34,yy]})}
        else s+=T(x0,46,'None','none0');
        const yn=out.length?top+20+out.length*66+12:80;s+=T(x0,yn,'Nearest to a line','n','start',B6)+lines(x0,yn+20,[`${nm(NEAR[0].c)} can fall ${un(NEAR[0].room)}`,'before it reaches the 20%',`line; then ${nm(NEAR[1].c)}, ${un(NEAR[1].room)}.`],'',18);
        const yl=Math.max(yn+92,yb-66);s+=arrow(R+6,yl-5)+T(x0,yl,'Past a price line it leaves:','n','start',B6)+lines(x0,yl+18,['over 20% below its one-year','high, or below both its','averages, of 200 and 50 days.'],'',18);
        s+=arrow(cx[0]-8,yb+8,1)+T(cx[0]+4,yb+23,'Past 90th place it leaves too','n','start',B6);h=Math.max(h,yl+60);
      }else{const l=g,r=w-g,nar=w<350,big=w>600,cols=[nar?1:big?3:2,1,1],long=ins.some(q=>colOf(q.room)&&nm(q.c).length>10),cx=big?[l+8,r-260,r-130,r]:long?[l+8,r-152,r-86,r]:[l+8,r-134,r-67,r],step=23;let y=14;
        s+=T(l,y,'Would leave tonight','hd');
        if(!out.length){s+=T(l,y+30,'None','none0')+T(l+74,y+20,'Nearest to a line: ','n','start',B6)+T(l+74,y+38,`${nm(NEAR[0].c)} can fall ${un(NEAR[0].room)}, ${nm(NEAR[1].c)} ${un(NEAR[1].room)}`);y+=54}
        else{out.forEach((q,i)=>{const yy=y+26+i*42;s+=T(l,yy+5,nm(q.c),'nm','start','style="font-weight:650;font-size:var(--pic-fig)"')+T(l,yy+22,q.why);P[K+i]=[r-14-i*20,yy]});y+=out.length*42+28;s+=lines(l,y,[`Then nearest: ${nm(NEAR[0].c)} can fall ${un(NEAR[0].room)}`],'')+'';y+=16}
        const top=y+4,rh=BANDS.map((b,k)=>need(k,cols,step,30,30)),t2=top+46,yb=t2+rh.reduce((a,b)=>a+b)+(come.length?34:0);
        s+=rect(l,top,r-l,yb-top,'fill:var(--soft)',0)+T(l+8,top+18,'can fall before it reaches a price line')+['over 10%','5 to 10%','under 5%'].map((t,i)=>T(cx[i],top+37,t,'n','start','style="font-weight:600;font-stretch:88%"')).join('');
        BANDS.forEach((b,k)=>{const yy=t2+rh.slice(0,k).reduce((a,q)=>a+q,0);s+=T(l+8,yy+19,place(b)+' place','n','start',B6)+LN(l,yy,r,yy,'grid')+([0,1,2].some(c=>cell(k,c).length)?'':cx[1]-l>208?T(cx[1]-14,yy+19,'none tonight','','end'):T(cx[1],yy+19,'none'))});
        [1,2].forEach(i=>s+=LN(cx[i]-6,top+24,cx[i]-6,yb,'grid'));plan(cx,cols,t2,rh,step,38);
        const gx=l+30;s+=`<path class="wall" d="M${gx-24} ${yb}H${l}V${top}H${r}V${yb}H${gx+24}"/>`+LN(gx-24,yb,gx+24,yb,'gate');
        out.forEach((q,i)=>{const [X,Y]=P[K+i];s+=`<path class="way out" d="M${X} ${Y+7}V${top-7}"/>`+D(X,top,'var(--yours)',5.5)+O(X,Y,'var(--mkt)',5.5)});
        if(come.length)s+=LN(l,yb-34,r,yb-34,'grid');const wide=w>=380,ex=['or past a price line: over','20% below its one-year','high, or below both its','200- and 50-day averages'];s+=arrow(wide?r-162:l+68,yb+7,1)+(wide?T(r,yb+21,'It leaves past 90th place','n','end',B6)+lines(r,yb+40,ex,'',18,'end'):'');
        let y2=yb+(wide?26:48);if(!wide)s+=T(l+84,yb+21,'past 90th place it leaves','n','start',B6);s+=T(l+52,y2,come.length?'Would come in':'First in line','hd');y2+=27;const Y=[];queue.forEach((q,i)=>{if(i===come.length&&come.length){y2+=24;s+=T(l+52,y2-3,'Then in line','hd');y2+=24}Y.push(y2);y2+=25});
        s+=`<path class="way" d="M${gx} ${Y.at(-1)}V${yb+8}"/>`;if(come.length){s+=LN(gx,yb+8,gx,Y[0],'veil')+`<path class="way in" d="M${gx} ${yb-12}V${Y[0]}"/>`;come.forEach((q,i)=>s+=O(gx+i*17,yb-18,'var(--yours)',5.5))}
        queue.forEach((q,i)=>{s+=D(gx,Y[i],'var(--mkt)',6)+T(l+84,Y[i]+5,ord(q.p),'num','end')+T(l+94,Y[i]+5,nm(q.c),'nm','start',q.in?'style="font-weight:650"':'');P[K+out.length+i]=[gx,Y[i]]});
        s+=T(l+52,y2+2,'None comes in unless one leaves.');y2+=10;if(!wide){s+=lines(l,y2+22,['Past a price line it leaves too: over 20%','below its high, or below both its averages.'],'',18);y2+=44}h=Math.max(y2,yb+100)}
      return{h,svg:s+'<g class="cur"></g>',pts:P,top:0,bot:h,cur:i=>CUR(...P[i])}}});
}

/* ---------- 3. the orders of the check, for any sum: whole shares from the exact weights of 1 December ---------- */
const S16=A('AC16_sums').series,CLOSE=S16.closes_of_1_december,FREED=.2803669,X27=A('AC27_lines_crossed_30_november').series.rows,CAME=Object.keys(CLOSE.came);
let SUM=1e6;const SUMS=[1e5,2e5,5e5,1e6,25e5];
/* 5% of what the whole was worth when all shares last went back to 5% (1 October), as a part of what it was worth on 1 December: WHOLE from daily_value.csv, see data.py. On 1 December it does not bind (4.78% against 4.67%) */
const LIMIT=.05*WHOLE;
const orders=s=>{const freed=s*FREED,each=Math.min(freed/6,s*LIMIT),q=CAME.map(c=>({c,n:Math.floor(each/CLOSE.came[c]),k:CLOSE.came[c]})),o=X27.map(r=>({c:r.company,n:Math.floor(s*OUTW[r.company]/100/r.close_1_dec),k:r.close_1_dec,why:/place/.test(r.line_crossed_on_30_nov)?r.by+', past 40th place':r.by.replace(' below','')+' below its 50-day average'}));return{freed,each,q,o,over:freed-q.reduce((a,r)=>a+r.n*r.k,0)}};
/* "5 lakh", "2.5 crore", "₹ 5,00,000": what a reader types; null when it is no sum */
const sumOf=t=>{const m=/^\s*(?:₹|rs\.?)?\s*(\d[\d,]*(?:\.\d+)?|\.\d+)\s*(l|la|lak|lakhs?|lacs?|c|cr|cro|cror|crores?|k|thousand)?\s*$/i.exec(t);if(!m)return null;const v=Math.round(+m[1].replace(/,/g,'')*({l:1e5,c:1e7,k:1e3,t:1e3}[(m[2]||'').charAt(0).toLowerCase()]||1));return v>0?Math.min(v,999999999):null};
/* a total is the sum of the rupees printed above it */
const rup=r=>Math.round(r.n*r.k),total=R=>R.reduce((a,r)=>a+rup(r),0),gap=(b,s)=>b===s?'as much as':`${rs(Math.abs(b-s))} ${b>s?'more':'less'} than`;
const both=(t,longest)=>`<span>${t}</span><span class="off" aria-hidden="true">${longest}</span>`;
function desk(){
  if(!$('#orders'))return;const none=!SUM,c=orders(SUM||0),D1=AFTER,v=t=>none?NA:t;
  $('#flow').innerHTML=`<div><dt>${D1?'The six that left freed':'The six that leave free'}<small>in exact parts, not whole shares</small></dt><dd>${v(rs(c.freed))}</dd></div><div><dt>Each newcomer ${D1?'got':'gets'}<small>an equal part, 4.67% of the whole</small></dt><dd>${v(rs(c.each))}</dd></div><div class="last"><dt>Left over<small>cash: shares cannot be split</small></dt><dd>${v(rs(c.over))}</dd></div>`;
  const tb=(R,w)=>`<table class="tbl num ord${SUM>=1e7?' longsum':''}"><thead><tr><td></td><th scope="col"><span class="wide">Whole </span>shares</th><th scope="col">Close of 1\u00a0Dec,\u00a0₹</th><th scope="col">Rupees</th></tr></thead><tbody>${R.map(r=>`<tr><th scope="row">${link(r.c)}${w&&r.why?`<small>${r.why}</small>`:D1&&/SIGMA/.test(r.c)?'<small>closed at its price limit</small>':''}</th><td class="k">${v(r.n.toLocaleString('en-IN'))}</td><td>${px(r.k)}</td><td>${v(rs(rup(r)))}</td></tr>`).join('')}</tbody><tfoot><tr><th scope="row">All six</th><td colspan="3">${v(rs(total(R)))}</td></tr></tfoot></table>`;
  const T0='<b>Type a sum.</b>',n0=c.o.filter(r=>!r.n).length,n1=c.q.filter(r=>!r.n).length,are=k=>k>1?'are':'is';
  const held=k=>k?`<b>${cap(num(k))} of the six ${are(k)} not held</b> for this sum: the part is smaller than one share.`:'<b>All six are held</b> in whole shares for this sum.';
  const fit=k=>k?`<b>${cap(num(k))} of the six ${k>1?'do':'does'} not fit:</b> one share costs more than each newcomer’s part.`:'<b>All six fit</b> in whole shares for this sum.';
  const tale=c=>{const s=total(c.o),b=total(c.q);return`In whole shares the six ${D1?'brought':'bring'} ${rs(s)}. The other ${rs(c.freed-s)} of their part ${D1?'was':'is'} cash already, because shares cannot be split. With it ${rs(c.over)} ${D1?'was':'is'} left over. <b>The six purchases cost ${gap(b,s)} the six sales ${D1?'brought':'bring'}.</b>`};
  $('#orders').innerHTML=`${CHECK?'<p class="fine over"><b>Counted at the closes of 1 December,</b> which nobody knows on the evening of the check; from one close to the next a share usually moves 1.6%.</p>':''}<div><h2 class="h3">${D1?'Did leave':'Leave'}: the whole holding</h2>${tb(c.o,1)}<p class="fine turns">${both(none?T0:held(n0),held(6))}</p></div><div class="came0"><h2 class="h3">${D1?'Came':'Come'} in: an equal part each</h2>${tb(c.q)}<p class="fine turns">${both(none?'':fit(n1),fit(6))}</p></div><p class="say over turns">${both(none?'':tale(c),tale(orders(999999999)))}</p>`;
  $$('#sums input').forEach(i=>i.checked=+i.value===SUM);const e=$('#sum');if(e!==document.activeElement)e.value=SUM?SUM.toLocaleString('en-IN'):'';filebox();
}
/* the order file: the columns the site's file has today. SELL and BUY stand only here, because the broker needs them.
   For the sum: the model's six and six. My own counts: sales are what I hold of the six, purchases are the newcomers for the sum above, by the same rule; the model has no rule for own shares */
let OWNFILE=false;const FILECOLS='Instrument,Exchange,Order Type,Action,Quantity,Price,ProductType,TriggerPrice',SY=c=>U750.find(u=>u.c===c).s,typed=c=>MINE.find(m=>m.s===SY(c));
function fileRows(){const c=orders(SUM||0),small='part under one share';
  return{out:c.o.map(r=>{const m=typed(r.c);return!OWNFILE?{...r,note:r.n?'':small+', none held'}:{...r,n:m&&m.q||0,note:!m?'you hold none':m.q?'':'no count typed'}}),come:c.q.map(r=>{const m=OWNFILE&&typed(r.c);return{...r,note:[m?'you hold '+(m.q?m.q.toLocaleString('en-IN'):'it'):'',r.n?'':SUM?small:'no sum typed'].filter(Boolean).join(', ')}})}}
const fileLines=()=>{const F=fileRows();return[...F.out.map(r=>['SELL',r]),...F.come.map(r=>['BUY',r])].filter(q=>q[1].n)};
function filebox(){const b=$('#filebox');if(!b)return;const F=fileRows(),o=F.out.filter(r=>r.n).length,q=F.come.filter(r=>r.n).length,k=o+q,s=total(F.out),t=total(F.come),pl=(n,w)=>`${n?num(n):'no'} ${w}${n===1?'':'s'}`;
  const part=(R,w,n)=>`<tr class="group0"><th scope="rowgroup" colspan="2">${cap(pl(n,w))}</th><td>${rs(total(R))}</td></tr>`+R.map(r=>`<tr${r.n?'':' class="none2"'}><th scope="row">${fn(r.c)}<small>${SY(r.c)}${r.note?' · '+r.note:''}</small></th><td class="k">${r.n?r.n.toLocaleString('en-IN'):NA}</td><td>${r.n?rs(rup(r)):NA}</td></tr>`).join('');
  const cash=t>s?`It buys for ${gap(t,s)} it sells; that money must be in the account.`:`It buys for ${gap(t,s)} it sells.`,own='<b>Sales: what you hold of the six. Purchases: for the sum above.</b> The model has no rule for own shares.',plain='<b>The model’s six and six,</b> for the sum above.';
  b.innerHTML=`<fieldset class="chips"><legend class="vh">Counted for</legend><label><input type="radio" name="ff" value="sum"${OWNFILE?'':' checked'}><span>The sum above</span></label><label><input type="radio" name="ff" value="own"${OWNFILE?' checked':''}><span>My own counts</span></label></fieldset><p class="say turns">${both(`<b>The file has ${pl(k,'line')}:</b> ${pl(o,'sale')}, ${pl(q,'purchase')}.`,'<b>The file has eleven lines:</b> three sales, three purchases.')}</p><table class="tbl num filed${SUM>=1e7?' longsum':''}"><thead><tr><td></td><th scope="col">Shares</th><th scope="col">Rupees</th></tr></thead><tbody>${part(F.out,'sale',o)}</tbody><tbody>${part(F.come,'purchase',q)}</tbody></table><p class="say turns">${both((OWNFILE?own:plain)+' '+cash,own+' '+'It buys for ₹99,99,99,999 more than it sells; that money must be in the account.')}</p><button class="btn" id="getfile" type="button"${k?'':' disabled'}>Download the order file</button><p class="fine"><b>The file holds market orders:</b> they trade at the price of the moment they are sent, not at the close the model uses. In the file the words are SELL and BUY, because the broker’s form needs them. Nothing is sent from here.</p>`}
const save=(name,text)=>{const a=el('a');a.href=URL.createObjectURL(new Blob([text],{type:'text/csv'}));a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),2000)};

/* ---------- 4. the model's plan, and the 20 in their three lines ---------- */
const P2=EARLY?PLAN:{...PLAN,ins:TWENTY,out:[],come:[],wait:PLAN.wait},near2=[...P2.ins].sort((a,b)=>a.room-b.room);
function planBox(){
  if(!$('#plan'))return;
  const li=(t,v)=>`<div><dt>${t}</dt><dd>${v}</dd></div>`,o=P2.out,c=P2.come,k=P2.ins.length;
  $('#plan').innerHTML=li('Would leave',o.length?o.map(q=>`${link(q.c)}<small>${q.why}</small>`).join(''):'None')+li('Would come in',c.length?c.map(q=>`${link(q.c)}<small>${ord(q.p)}${ONE?', with '+LIVE.comes.weight+'% of the whole':''}</small>`).join(''):`None<small>first in line: ${link(P2.wait[0].c)}, ${ord(P2.wait[0].p)}</small>`)+li('Would stay',`${o.length?cap(num(k)===String(k)?String(k):num(k)):'All 20'}<small>nearest to a line: ${link(near2[0].c)}, can fall ${un(near2[0].room)} before it reaches it</small>`);
  put('twenty0',`The ${k===20?20:k+' that stay'} in their three lines`);put('twenty1',`${near2.slice(0,3).map(q=>nm(q.c)+' '+un(q.room)).join(', ')} to fall, then the rest.`);
}
/* three upright lines; left of a line is inside. The same picture for the model's shares and for the reader's */
function gate(w,g,n,rh,nw,right){const l=g,R=w-g-right,gap=w<420?8:14,gw=(R-l-nw-2*gap)/3,top=44,h=top+n*rh+4,gx=k=>l+nw+k*(gw+gap),ln=k=>gx(k)+gw*.8,sm=w<420;let s='';
  [['Place','90th'],[sm?'High':'From its high','\u221220%'],['Averages','both']].forEach(([a,b],k)=>{s+=rect(gx(k),top-4,gw*.8,n*rh+4,'fill:var(--soft)',0)+VL(ln(k),top-6,top+n*rh,'stroke:var(--ink);stroke-width:2.25')+T(gx(k),13,a,'','start',sm?'style="font-stretch:88%"':'')+T(k===2?gx(k)+gw:ln(k),top-11,b,'n',k===2?'end':'middle',`style="font-weight:650${w<350?';font-stretch:78%':''}"`)});return{l,R,gw,gx,ln,top,h,s,rh}}
const at=(G,k,p)=>G.gx(k)+8+Math.max(0,Math.min(1,p))*(G.gw*.8-15);
function model(){const host=$('#c-model');if(!host?.closest('details').open)return;const R=near2,n=R.length;
  frame(host,{n,near:true,read:'Read the shares one by one',label:R.map(q=>`${fn(q.c)}: ${ord(q.p)}, can fall ${un(q.h)} before the 20% line, ${un(q.a)} before it is below both averages`).join('; ')+'.',rest:{h:'Least room first',r:[['var(--yours)',String(n),'inside all three lines','sq']]},
    tip:i=>({h:fn(R[i].c)+', '+ord(R[i].p),r:[['','can fall '+un(R[i].h),'before the 20% line'],['',un(R[i].a),'before it is below both averages']]}),how:'a dot is one share. Left of an upright line is inside; the nearer the dot, the less room.',
    draw(w,g){const G=gate(w,g,n,26,w<420?104:122,0),pts=[];let s=G.s;R.forEach((q,i)=>{const y=G.top+(i+.5)*26;s+=T(G.l,y+5,nm(q.c),'nm')+H(G.l,w-g,y+13,'grid');[[q.p/90,q.p>40?ord(q.p):''],[1-q.h/20.5,q.h<15?un(q.h):''],[1-q.a/46,'']].forEach(([p,t],k)=>{const x=at(G,k,p);s+=D(x,y,'var(--yours)',5.5);if(t)s+=x-G.gx(k)>t.length*7+14?T(x-9,y+5,t,'n num','end'):G.gw>110?T(x+9,y+5,t,'n num'):''});pts.push([w/2,y])});
      return{h:G.h,svg:s+'<g class="cur"></g>',pts,top:0,bot:G.h,cur:i=>box(G.l-5,G.top+i*26+1,w-2*g+10,24)}}})}

/* ---------- 5. the reader's own shares: typed, or read from the broker's file; kept in this browser only ----------
   mt_holdings_v1 is the name and the form today's site saves under ("SYMBOL" or "SYMBOL@price", commas between): such a list opens here. The counts stand beside it, under a name of their own */
const KEY='mt_holdings_v1',KEYQ='mt_holdings_count_v1',EXAMPLE=VIEW==='own';let MINE=[],BAD=[],EDIT=false;
const parts=t=>t.replace(/(\d),(?=\d{2,3}(?!\d))/g,'$1').split(/[\n,;]+/).map(p=>p.trim()).filter(Boolean)/* a comma between digits belongs to the number: 1,200 */,clean=s=>s.toUpperCase().replace(/\b(LTD|LIMITED)\b\.?/g,'').replace(/[^A-Z0-9&]+/g,' ').trim();
/* a share is taken only by its symbol, its whole name, or a name this page prints when only one of the 750 begins so. Anything else is not saved, with what it may have meant: Raymond is not Raymond Lifestyle */
const starts=c=>U750.filter(u=>(clean(u.c)+' ').startsWith(c+' ')||c.length>3&&clean(u.c).startsWith(c));
const find=t=>{const a=t.toUpperCase().trim(),c=clean(t),u=U750.find(u=>u.s===a)||U750.find(u=>clean(u.c)===c);if(u)return{u};if(c.length<2)return{like:[]};const like=starts(c);return like.length===1&&[SHORT[like[0].c],FULL[like[0].c]].some(n=>n&&clean(n)===c)?{u:like[0]}:{like}};
function read(text){const ok=[],bad=[];parts(text).forEach(p=>{const m=/^(.*?)(?:\s*@\s*₹?\s*([\d.]+))?$/.exec(p);let t=m[1].trim(),price=m[2]?+m[2]:null,q=null;const k=/^(.*?\D)[\s:x*]+(\d+)$/.exec(t);if(k){t=k[1].trim();q=+k[2]}
  const f=find(t);if(f.u){const o=ok.find(o=>o.s===f.u.s);if(!o)ok.push({s:f.u.s,q,price});else bad.push([p,`${f.u.s} stands in the list twice; the first line counts`])}else if(f.like.length===1)bad.push([p,`not among the 750; ${f.like[0].c.replace(/ (Ltd\.?|LTD\.?|LIMITED|Limited)$/,'')} is ${f.like[0].s}`]);else if(f.like.length)bad.push([p,`${num(f.like.length)} names begin so: ${f.like.slice(0,3).map(u=>u.s).join(', ')}`]);else if(/^[A-Z0-9&-]{2,}$/.test(t))ok.push({s:t,q,price});else bad.push([p,'no such name among the 750'])});return{ok:ok.slice(0,200),bad}}
const keep=()=>{if(EXAMPLE)return;store.set(KEY,MINE.map(m=>m.price?m.s+'@'+m.price:m.s).join(','));store.set(KEYQ,MINE.filter(m=>m.q).map(m=>m.s+':'+m.q).join(','))};
function load(){if(EXAMPLE){MINE=[['CUPID',130],['KOTAKBANK',40],['ETERNAL',200],['ICICIBANK',30],['RELIANCE',25]].map(([s,q])=>({s,q,price:null}));return}
  const t=store.get(KEY);if(!t)return;const q={};(store.get(KEYQ)||'').split(',').forEach(p=>{const[s,n]=p.split(':');if(+n)q[s]=+n});MINE=t.split(',').map(p=>{const[s,v]=p.trim().split(/[@ ]+/);return s?{s:s.toUpperCase(),q:q[s.toUpperCase()]||null,price:+v||null}:null}).filter(Boolean)}
const HELD=new Set(TWENTY.map(q=>q.c));
/* what is known of a share. Its place is printed down to 96th only: to there it is the same among all 750 as among the shares that pass both filters.
   28 December: for the model's 20 and Navin Fluorine that evening's own answer; the others stay on 24 December */
const placed=p=>p<=96?ord(p):'behind 90th',room20=b=>(1-.8/(1+b/100))*100,EVE=new Map();
if(ONE){PLAN.ins.forEach(q=>EVE.set(q.c,{p:q.p,room:q.h}));EVE.set(LIVE.comes.company,{p:LIVE.comes.place,room:room20(-LIVE.comes.below)});EVE.set(LIVE.leaves.company,{gone:1})}
const now=u=>{if(!u)return null;const e=EVE.get(u.c);return e?{...e,past:[0,e.gone?1:0,0],eve:1}:{p:u.p,b:u.b,room:room20(u.b),past:[u.p>90,!u.h,!u.a].map(Number)}};
const LINES0=['behind 90th place','past the 20% line','below both its averages'];
const answer=(v,short)=>{if(!v)return'not ranked'+(short?'':': not among the 750');if(v.gone)return short?'past the 20% line, 28 Dec':'inside on 24 December, past the 20% line on 28 December';const a=[1,0,2].filter(i=>v.past[i]).map(i=>LINES0[i]);if(!a.length)return'inside';const t=short?a[0].replace('both its averages','both averages'):a[0];return t+(a.length>1?short?`, ${a.length-1} more`:` and ${num(a.length-1)} more`:'')};
const rowsOf=()=>MINE.map(m=>{const u=U750.find(q=>q.s===m.s),v=now(u);return{...m,u,v,x:v?v.past.filter(Boolean).length:9,n:u?fn(u.c):m.s,held:u&&HELD.has(u.c)}}).sort((a,b)=>a.x-b.x||(a.v?.p||999)-(b.v?.p||999));
function own(){
  const b=$('#mine');if(!TM){b.innerHTML='<h3>Yours</h3><p class="say">Your own shares are read on the Total Market list, which ranks 750 shares.</p><p class="out"><a href="?day=ordinary#yours">Your shares, on the Total Market '+ico('right')+'</a></p>';return}
  const text=MINE.map(m=>m.s+(m.q?' '+m.q:'')+(m.price?' @ '+m.price:'')).join('\n'),full=MINE.length&&!EDIT,R=rowsOf(),inside=R.filter(r=>r.x===0).length,un0=R.filter(r=>!r.u).length;
  const file=`<details class="ask" id="broker"><summary><b>Read your broker’s holdings file</b> <span>Instead of typing: the list of holdings as a CSV file.</span></summary><div class="inside one1"><div class="words"><label class="btn pickfile"><input type="file" id="csv" accept=".csv,text/csv" aria-label="Choose the holdings file"><span>Choose the file</span></label><p class="fine">It needs a column Instrument or Symbol; the number of shares and the average price are read when they are there. The file stays on your device.</p></div></div></details>`;
  const prices=`<details class="ask" id="prices"><summary><b>Your buy prices</b> <span>Only kept for the Portfolio page. No line here looks at them.</span></summary><div class="inside one1"><div class="words">${full?`<div class="prices">${R.map(r=>`<label class="field"><span>${r.n}, ₹ a share</span><input type="text" inputmode="decimal" class="num" data-price="${r.s}" value="${r.price??''}"></label>`).join('')}</div>`:'<p class="say">Put your shares in first; then each has a place for its price. Or type it after the count: Titan 5 @ 3500.</p>'}</div></div></details>`;
  const warn=BAD.length?`<div class="box" id="unsaved"><svg class="ic"><use href="#i-care"/></svg><div><p><b>Not saved:</b> ${BAD.slice(0,5).map(([p,w])=>`“${el('i','',p).innerHTML}” (${w})`).join('; ')}${BAD.length>5?` and ${BAD.length-5} more`:''}. Write the exchange’s symbol, then the count: TITAN 5.</p></div></div>`:'';
  const sure='<p class="sure"><b>Outside does not mean it will fall:</b> half of the shares outside these lines rose in the month after, and 54 of 100 of those inside.</p>',usual='<p class="fine"><b>These lines keep few shares:</b> about 90 of the 750 are inside on 24 December. Of 20 drawn at random two are inside, and none to five is ordinary.</p>',at24=ONE?'<p class="fine"><b>On the closes of 24 December,</b> except the model’s 20 and Navin Fluorine: for them the answer is that of 28 December. The places of all 750 are not at hand for that evening.</p>':'',gone=!EARLY?X27.filter(r=>typed(r.company)).map(r=>fn(r.company)):[],old=gone.length?`<p class="fine"><b>${and(gone)}</b> left on 30 November, by the old lines. The answer here is that of 24 December, by the new ones.</p>`:'';
  b.innerHTML=full?`<h3>Yours${EXAMPLE?' <span class="ex">Example</span>':''}</h3><p class="count"><b class="num">${inside} of ${R.length}</b> inside all three lines${un0?`, ${num(un0)} not ranked`:''}</p>${sure}${warn}${at24}${old}<figure id="c-yours" class="viz"></figure><div class="acts"><button class="btn" id="edit" type="button">Change the list</button><button class="btn" id="clear" type="button">Clear it</button></div><p class="fine">${EXAMPLE?'Five made-up holdings; nothing is saved.':'Kept in this browser only; nothing is sent.'}</p>${prices}${file}${usual}`
    :`<h3>Yours</h3><label class="field"><span>One share a line: name or symbol, then how many you hold</span><textarea id="mytext" rows="5" placeholder="Titan 5&#10;Eternal 200" spellcheck="false" autocapitalize="off"></textarea></label><button class="btn go" id="go" type="button">Put them beside the plan</button><p class="fine">Kept in this browser once you press the button; nothing is sent.</p>${warn}${prices}${file}${at24}${usual}`;
  const t=$('#mytext');if(t)t.value=text;if(full){yours(R);const d=$('#twenty');if(!d.dataset.seen){d.open=true;d.dataset.seen=1}model()}filebox();
}
/* a long company name keeps its first words, never half a word */
const trim=(t,k)=>{const w=t.split(' ');while(w.length>1&&w.join(' ').length>k)w.pop();return w.join(' ').replace(/ (&|and|of|the)$/,'')};
function yours(R){const n=R.length,rh=44;
  frame($('#c-yours'),{n,near:true,read:'Read your shares one by one',label:R.map(r=>`${r.n}: ${answer(r.v)}`).join('; ')+'.',rest:{h:ONE?'24 and 28 December':'On 24 December',r:[['',String(R.filter(r=>r.x===0).length),'inside'],['',String(R.filter(r=>r.x>0&&r.x<9).length),'past a line']]},
    tip:i=>{const u=R[i].u,v=R[i].v;return{h:R[i].n+(R[i].held?', on the model’s list':''),r:!v?[['','not ranked','not among the 750']]:v.gone?[['','inside','on 24 December'],['','past the 20% line','on 28 December']]:[['',placed(v.p),'place'+(v.eve?', 28 Dec':'')],v.eve?['',un(v.room),'before the 20% line']:['',un(v.b),'below its high'],...(v.eve?[]:[['',u.a?'not below':'below','both its averages']])]}},
    how:'left of a line, full: inside. Right of it, open: past the line. Orange: also on the model’s list. The third dot tells the side only.',
    table:{head:['Share','Answer','How many','Place','Below its high','Its averages, 200 and 50 days'],rows:R.map(r=>[r.n,answer(r.v),r.q?r.q.toLocaleString('en-IN'):NA,r.v?.p?placed(r.v.p):NA,r.v?.b!=null?un(r.v.b):NA,r.v&&!r.v.eve?r.u.a?'not below both':'below both':NA])},
    draw(w,g){const sm=w<420,G=gate(w,g,n,rh,sm?Math.min(158,w*.42):Math.min(230,w*.42),0),pts=[];let s=G.s;R.forEach((r,i)=>{const y=G.top+(i+.5)*rh,c=r.held?'var(--yours)':'var(--mkt)',v=r.v,cut=trim(r.n,sm?21:27);
        s+=T(G.l,y-3,cut.replace(/&/g,'&amp;'),'nm','start',`style="font-weight:${r.x?400:650}${sm?';font-stretch:86%':''}"`)+T(G.l,y+15,(r.q?r.q.toLocaleString('en-IN')+' · ':'')+answer(v,sm||v?.gone),'','start',sm?'style="font-stretch:86%"':'')+H(G.l,w-g,y+rh/2,'grid');
        if(v)v.past.forEach((past,k)=>{if(v.gone&&k!==1)return;s+=past?O(G.ln(k)+G.gw*.1+1,y,c,4.75):D(at(G,k,[v.p/90,1-v.room/20.5,.5][k]),y,c,5.5)});else s+=rect(G.gx(0)-2,y-rh/2+1,G.R-G.gx(0)+6,rh-2,'fill:var(--bg)',0)+T(G.gx(0)+6,y+5,'not ranked');pts.push([w/2,y])});
      return{h:G.h,svg:s+'<g class="cur"></g>',pts,top:0,bot:G.h,cur:i=>box(G.l-5,G.top+i*rh+1,w-2*g+10,rh-2)}}})}
/* the broker's file: the head line may stand lower down; columns by their names */
function csv(text){const L=text.replace(/^\uFEFF/,'').split(/\r?\n/).map(l=>(l.match(/("([^"]|"")*"|[^,]*)(,|$)/g)||[]).map(c=>c.replace(/,$/,'').replace(/^"|"$/g,'').trim())),k=L.findIndex(r=>r.some(c=>/^(instrument|symbol|tradingsymbol)$/i.test(c)));if(k<0)return null;const H0=L[k].map(c=>c.toLowerCase()),i=H0.findIndex(c=>/^(instrument|symbol|tradingsymbol)$/.test(c)),q=H0.findIndex(c=>/^(qty|quantity)/.test(c)),p=H0.findIndex(c=>/(avg|average)/.test(c)),nr=v=>+String(v||'').replace(/[^\d.]/g,'')||null;
  return L.slice(k+1).filter(r=>r[i]).map(r=>({s:r[i].toUpperCase().replace(/-(EQ|BE)$/,''),q:q<0?null:nr(r[q]),price:p<0?null:nr(r[p])}))}

/* ---------- 6. climbed in, fell out: an open ring on 23 November, a dot on 24 December ---------- */
function climb(id,R,up){const wait=new Map(LINE.slice(0,5).map((q,i)=>[q.company,i+1]));
  frame($(id),{n:R.length,near:true,read:'Read the twelve shares one by one',label:R.map(r=>`${fn(r.company)} from ${ord(r.place_23_nov)} to ${ord(r.place_24_dec)}`).join('; ')+'.',rest:{h:'23 November to 24 December',r:[['var(--yours)',String(R.filter(r=>r.held).length),'on the list','sq'],['var(--mkt)',String(R.filter(r=>!r.held).length),'not on it','sq']]},
    tip:i=>({h:fn(R[i].company),r:[[R[i].held?'var(--yours)':'var(--mkt)',`${ord(R[i].place_23_nov)} to ${ord(R[i].place_24_dec)}`,R[i].held?'on the list':wait.has(R[i].company)?`${ord(wait.get(R[i].company))} in line`:'not on it','sq']]}),
    how:up?'the ring is 23 November, the dot 24 December; to the right is a better place. Not a list of purchases.':'the same picture. The seven on the list are inside the three lines and stay.',
    table:{head:['Share','23 Nov','24 Dec','On the list'],rows:R.map(r=>[fn(r.company),ord(r.place_23_nov),ord(r.place_24_dec),r.held?'yes':'no'])},
    draw(w,g){const l=g,x1=l+118,x2=w-g-86,lg=Math.log,x=p=>x2-(x2-x1)*(lg(p)-lg(5.5))/(lg(210)-lg(5.5)),rh=26,top=24,h=top+R.length*rh+2,pts=[];let s='';
      [[20,'20th'],[90,'90th']].forEach(([p,t])=>s+=VL(x(p),top-5,h,p===90?'stroke:var(--ink);stroke-width:2':'stroke:var(--ink2);stroke-width:1.25')+T(x(p),13,t,'n','middle'));
      R.forEach((r,i)=>{const y=top+rh*(i+.5),c=r.held?'var(--yours)':'var(--mkt)',a=x(r.place_23_nov),b=x(r.place_24_dec);s+=T(l,y+5,nm(r.company),'nm')+`<line x1="${a.toFixed(1)}" x2="${b.toFixed(1)}" y1="${y}" y2="${y}" style="stroke:${c};stroke-width:2.5"/>`+O(a,y,c,4)+D(b,y,c,6)+T(w-g,y+5,`${r.place_23_nov} to ${r.place_24_dec}`,'nm num','end')+H(l,w-g,y+rh/2,'grid');pts.push([w/2,y])});
      return{h,svg:s+'<g class="cur"></g>',pts,top:0,bot:h,cur:i=>box(l-5,top+rh*i+1,w-2*g+10,rh-2)}}})}
/* ---------- 7. first in line ---------- */
function queue(){const R=ONE?[[LIVE.comes.company,LIVE.comes.place,'would come in'],...LIVE.wait.map(([c,p])=>[c,p,''])]:LINE.slice(0,5).map(q=>[q.company,q.place,q.place_23_nov,q.below_high_pct]);
  $('#queue').innerHTML=ONE?`<thead><tr><td></td><th scope="col">28 Dec</th><th scope="col">If one leaves</th></tr></thead><tbody>${R.map((r,i)=>`<tr${i>2?' class="extra"':''}><th scope="row">${link(r[0])}</th><td>${ord(r[1])}</td><td class="q0">${r[2]||'waits'}</td></tr>`).join('')}</tbody>`
    :`<thead><tr><td></td><th scope="col">24 Dec</th><th scope="col">23 Nov</th><th scope="col">Below its high</th></tr></thead><tbody>${R.map(r=>`<tr><th scope="row">${link(r[0])}</th><td>${ord(r[1])}</td><td class="q0">${ord(r[2])}</td><td class="q0">${un(r[3])}</td></tr>`).join('')}</tbody>`}
/* ---------- 8. since the last change, day by day ---------- */
function last(){const Y=A('AC7_since_1_december').series,V=Y.daily,n=V.date.length,f=A('AC7_since_1_december').figures;
  frame($('#c-last'),{n,read:'Read day by day',label:'Average change since 1 December: the six that left, the six that came in, and the Nifty 500.',tip:i=>({h:day(V.date[i]),r:[['var(--ink)',sg(V.left[i]),'left'],['var(--yours)',sg(V.came[i]),'came in'],['var(--mkt)',sg(V.nifty_500[i]),'Nifty 500','thin']]}),
    how:'average change since the close of 1 December, live. Dark: the six that left. Orange: the six that came in. Under the old lines, before costs.',
    table:{head:['Share','','1 to 24 December'],rows:[...Y.left.map(r=>[fn(r.company),'left',sg(r.change_pct)]),...Y.came.map(r=>[fn(r.company),'came in',sg(r.change_pct)])]},
    draw(w,g){const sm=w<560,l=sm?g:44,r=w-(sm?g:112),top=18,bot=sm?212:252,h=bot+26,lo=-4,hi=5.6,x=i=>l+(r-l)*i/(n-1),y=v=>bot-(bot-top)*(v-lo)/(hi-lo),P=k=>V[k].map((v,i)=>[x(i),y(v)]);let s='';
      [-4,-2,0,2,4].forEach(v=>s+=H(sm?0:l,sm?w:r,y(v),v?'grid':'base')+T(sm?g:l-8,y(v)-(sm?4:-5),v?sg(v,0):'0%','num ax',sm?'start':'end'));
      s+=trace(P('nifty_500'),'mkt')+`<path class="line" style="stroke:var(--ink);stroke-width:2.75" d="${pathOf(P('left'))}"/>`+trace(P('came'),'yours');
      const nmx=(X,Y,t,c,a)=>T(X,Y,t,'n',a,`style="fill:${c};font-weight:650;font-size:var(--pic-name);${HALO()}"`);
      s+=sm?nmx(w-g,y(f.left)-24,'left','var(--ink)','end')+nmx(x(3)+3,y(-3.05),'came in','var(--yours-t)','start')+nmx(w-g,y(f.nifty500)+21,'Nifty 500','var(--mkt-t)','end'):nmx(r+10,y(f.left)+5,'left','var(--ink)','start')+nmx(r+10,y(f.came)+5,'came in','var(--yours-t)','start')+nmx(r+10,y(f.nifty500)+7,'Nifty 500','var(--mkt-t)','start');
      [0,8,17].forEach((i,k)=>s+=T(x(i),h-5,day(V.date[i]),'num ax',['start','middle','end'][k]));
      return{h,svg:s+'<g class="cur"></g>',x,top,bot,cur:i=>VL(x(i),top,bot)+tip(x(i),y(V.left[i]),'var(--ink)')+tip(x(i),y(V.came[i]),'var(--yours)')+tip(x(i),y(V.nifty_500[i]),'var(--mkt)')}}});
  $('#sixty').innerHTML=[...Array(60)].map((_,i)=>`<i class="${i<29?'ahead':''}"></i>`).join('')}

/* ---------- 9. what is looked up ---------- */
function tables(){
  if(!$('#t-all'))return;
  const R=near2,sec=TM;$('#t-all').innerHTML=`<thead><tr><th scope="col">Share</th><th scope="col">Can fall before the 20% line</th><th scope="col">Place</th>${TM?`<th scope="col">Place ${MONTH}</th><th scope="col">Place ${MONTH3}</th>`:''}<th scope="col">Places to the 90th</th><th scope="col">Before it is below both averages</th>${sec?'<th scope="col">Sector</th>':''}</tr></thead><tbody>${R.map(q=>`<tr><th scope="row">${link(q.c)}</th><td>${un(q.h)}</td><td class="now">${ord(q.p)}</td>${TM?`<td>${q.was||NA}</td><td>${q.was3||NA}</td>`:''}<td class="left90">${90-q.p}</td><td>${un(q.a)}</td>${sec?`<td>${LIVE.sector[q.c]||NA}</td>`:''}</tr>`).join('')}</tbody>`;
  put('all1',`${R.length===20?'The 20':'The '+R.length+' that stay'}: ${TM?'place now, one month ago and three months ago':'place now'}, room to each line, least room first. A place counts only the shares that pass the filters.${phone.matches?` Swipe for all ${TM?'eight':'five'} columns.`:''}`);
  put('all2',ONE?`<p class="say"><b>Cupid,</b> which would leave, is on the list since ${LIVE.leaves.since}, until September worked out afterwards.</p><p class="say"><b>Navin Fluorine,</b> which would come in: ${ord(LIVE.comes.place)}, ${LIVE.comes.m3} in three months, ${LIVE.comes.m6} in six, ${un(LIVE.comes.below)} below its one-year high.</p>`:'');
  const e=$('#t-early');if(e){e.innerHTML=`<thead><tr><th scope="col">Seen so many evenings before</th><th scope="col">Shown leaving, did leave</th><th scope="col">Shown coming in, did come in</th></tr></thead><tbody>${A('AC2_how_settled').series.total_market.filter(r=>r.evenings_before<20).map(r=>`<tr><th scope="row">${r.evenings_before}</th><td>${r.exits_happened_of_100} of 100</td><td>${r.arrivals_happened_of_100} of 100</td></tr>`).join('')}</tbody>`;
    put('month','<b>This month:</b> on 21 December the plan would have shown Allied Blenders leaving and Navin Fluorine coming in; on every other evening from 1 to 24 December, nobody.'+(ONE?' On 28 December it shows Cupid and Navin Fluorine.':''))}
  const b=$('#t-book');if(b)b.innerHTML=`<thead><tr><td></td><th scope="col">Now</th><th scope="col">After</th><th scope="col">Change, points</th></tr></thead><tbody>${LIVE.book.map(r=>`<tr><th scope="row">${r[0]}</th><td>${r[1]}</td><td>${r[2]}</td><td>${r[3]}</td></tr>`).join('')}</tbody>`;
  const q=$('#t-qual');if(q){const L=[...MV.stayed,...MV.climbed_in].filter(r=>r.passes_both_filters).sort((a,b)=>a.place_24_dec-b.place_24_dec).slice(0,10);q.innerHTML=`<thead><tr><td></td><th scope="col">24 Dec</th><th scope="col">On the model’s list</th></tr></thead><tbody>${L.map(r=>`<tr><th scope="row">${link(r.company)}</th><td>${ord(r.place_24_dec)}</td><td>${r.held?'yes':'no'}</td></tr>`).join('')}</tbody>`}
}
/* the words that change with the evening */
const dated=d=>({ordinary:'Thu 24 Dec',ended:'Thu 24 Dec',few:'a made-up evening',one:'Mon 28 Dec',check:'Mon 30 Nov',after:'Tue 1 Dec',nobook:'October'}[d])+(d==='few'?'':'<span class="wide"> 2026</span>');
function words(){
  put('tab1',CHECK?'Orders':AFTER?'Done':'Plan');put('asof',dated(DAY));
  const miss=VIEW==='missing';
  put('dates1',miss?'The file of company dates is missing tonight, so nothing can be said.':TM?`Our lists show none before 31 December.`:'Not looked up for this list yet.');
  put('dates2',miss?'<p class="say">This does not mean that none is announced. The dates are asked for again tomorrow evening.</p>':!TM?'<p class="say">Only the Total Market’s 20 were looked up.</p>':ONE?`<p class="say">No board meeting and no split or dividend is announced for these shares before the trades of 31 December.</p><p class="fine"><b>How far each list reaches:</b> board meetings to ${LIVE.dates.boards}, splits and dividends to ${LIVE.dates.ex}. Dates are as the companies announced them and can move.</p>`:'<p class="say">None for these 20 before the trades of 31 December. The first is Kotak Mahindra Bank’s results on 23 January.</p><p class="fine"><b>How far each list reaches:</b> looked up on 28 December; the list of splits and dividends ends on 11 December, later ones come from the log.</p>');
  if(miss){const d=$('#dates');d.classList.add('late0');d.open=true}
  const E=[['ordinary','24 December'],['one','28 December'],['check','The check evening'],['after','The evening after']];
  put('evnote',{ordinary:'See how it looks when one share is past a line, and on the two evenings of a check, by the example of 30 November.',one:'The figures of 28 December are those of the site that evening.',check:'You see the check of 30 November, the last one that really happened.',after:'You see the evening of 1 December, when shares were last changed.'}[DAY]);
  const n=$('#evs');if(n)n.innerHTML=E.map(([k,t])=>`<a href="?day=${k}"${k===DAY?' aria-current="page"':''}>${t}</a>`).join('');
  put('ages1',NEWS?'No price stands in this part of the page.':ONE?'The plan: 28 December. The rest: 24 December.':EARLY?'One date for the whole page: 24 December.':'The example: 30 November and 1 December. The rest: 24 December.');
  put('ages2',NEWS?`<tr><th scope="row">The dates</th><td>${NEWS==='ended'?'Those of the check of 30 December 2026':NEWS==='few'?'None: the evening is made up':'Those of October 2026, as an example'}</td></tr>`:(ONE?[['The plan, the room, the line','Close of Mon 28 Dec 2026'],['Who climbed, your own shares','Close of Thu 24 Dec 2026']]:EARLY?[['Prices, places, the lines','Close of Thu 24 Dec 2026']]:[['The orders','Decided at the close of Mon 30 Nov, prices of Tue 1 Dec 2026'],['Everything below them','Close of Thu 24 Dec 2026']]).concat(TM?[['Earlier places','Close of Mon 23 Nov 2026'],['Past checks','29 Nov 2021 to 27 Nov 2026, worked out in December 2026'],['Company dates',VIEW==='missing'?'The file is missing tonight':'Looked up on 28 Dec 2026']]:[]).map(r=>`<tr><th scope="row">${r[0]}</th><td>${r[1]}</td></tr>`).join(''));
}

/* ---------- start ---------- */
function render(){cal();room();desk();model();if(MINE.length&&!EDIT&&TM)yours(rowsOf());if($('#moves')){climb('#c-in',MV.climbed_in,true);climb('#c-out',MV.fell_out,false);last()}}
words();planBox();tables();if($('#moves'))queue();load();
if($('#sums'))$('#sums').insertAdjacentHTML('beforeend',SUMS.map(v=>`<label><input type="radio" name="sums" value="${v}"><span>${lakh(v)}</span></label>`).join(''));
own();const fold=folds();fold();render();header();holds('.bench,.ask,.orders');slimBar();tabs();
/* the date at the top follows the part being read: under the example, and under 28 December, some parts show 24 December */
{const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting)put('asof',dated(e.target.dataset.asof))}),{rootMargin:'-45% 0px -54% 0px'}),of=(s,d)=>$$(s).forEach(e=>{e.dataset.asof=d;io.observe(e)}),late=EARLY?DAY:'ordinary';
 of('#tonight',DAY);of('#yours,#line,#why58,#lookup',late);of('#climbers,#since',ONE?'ordinary':late);of('.foot',DAY)}
phone.addEventListener('change',()=>{fold();render()});
$$('input[name=list]').forEach(i=>i.checked=i.value===LIST);$$('input[name=list]').forEach(i=>i.addEventListener('change',()=>{location.href=location.pathname+(i.value==='tm'?'':'?list='+i.value)}));
$('#twenty')?.addEventListener('toggle',()=>model());
/* a link to a fold opens it, on the page and from outside */
const goTo=h=>{const t=h.length>1&&document.getElementById(h.slice(1));if(!t)return;for(let d=t.matches('details')?t:t.closest('details');d;d=d.parentElement.closest('details'))d.open=true};
document.addEventListener('click',e=>{const a=e.target.closest('a[href^="#"]');if(a)goTo(a.hash)});goTo(location.hash);
document.addEventListener('click',e=>{const b=e.target.closest('#go,#edit,#clear,#getfile');if(!b)return;
  if(b.id==='getfile')save(`orders_30_november_${(OWNFILE?'own_counts_':'')+(SUM||0)}.csv`,[FILECOLS,...fileLines().map(([a,r])=>[SY(r.c),'NSE','MARKET',a,r.n,0,'CNC',0].join(','))].join('\r\n'));
  else if(b.id==='go'){const r=read($('#mytext').value);change(()=>{MINE=r.ok;BAD=r.bad;EDIT=false;keep();own()},MINE.length?'Your shares stand beside the plan':'Your list is empty')}
  else if(b.id==='edit')change(()=>{EDIT=true;BAD=[];own()},'You can change the list');
  else change(()=>{MINE=[];BAD=[];EDIT=false;keep();own()},'Your list is empty')});
document.addEventListener('input',e=>{const t=e.target;if(t.id==='sum'){SUM=sumOf(t.value);if(SUM&&/^[\d,]+$/.test(t.value))t.value=SUM.toLocaleString('en-IN');desk()}else if(t.name==='sums'){SUM=+t.value;desk()}else if(t.name==='ff'){OWNFILE=t.value==='own';filebox();$(`#filebox input[value=${t.value}]`).focus()}else if(t.dataset.price){const m=MINE.find(q=>q.s===t.dataset.price);m.price=+t.value.replace(/[^\d.]/g,'')||null;keep()}});
document.addEventListener('change',e=>{if(e.target.id==='sum'&&SUM)e.target.value=SUM.toLocaleString('en-IN')});
document.addEventListener('change',e=>{if(e.target.id!=='csv'||!e.target.files[0])return;e.target.files[0].text().then(x=>{const r=csv(x);change(()=>{if(r&&r.length){MINE=r.slice(0,200);BAD=[];EDIT=false;keep()}else BAD=[[e.target.files[0]?.name||'the file','no column Instrument or Symbol; your list is unchanged']];own()},r?'Your holdings were read':'The file could not be read')})});
