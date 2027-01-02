const DATA=FIGURES.DATA;
/* ---------- the search for a name: the rules of Watchlist, Data and Guide (small_pages/src/family.js), so that both can be one file later. Knows no page.
   Ltd, Limited, The and India may stand or not; & is "and"; first the exact code or name, then a name that begins with the word, then old codes and old names, then a later word of a name.
   A word is never found across two words ("rcom" is not in "Motor Company") ---------- */
const plainN=t=>t.toLowerCase().replace(/&/g,'and').replace(/[^a-z0-9]/g,''),wordsN=t=>t.toLowerCase().replace(/&/g,' and ').replace(/[.'\u2019]/g,'').replace(/[^a-z0-9]+/g,' ').trim();
const bareN=t=>{let w=wordsN(t).replace(/^the /,'');for(let q;(q=w.replace(/ (private limited|pvt ltd|limited|ltd|lim|limi|limit|limite)$/,''))!==w;)w=q;return w};
/* rows: [code, name] of every share, the larger company first, those without a place last. X: {nick, full, on, oc} from names.py */
function hunter(rows,X){
  const all=rows.map(([k,n])=>({k,c:plainN(k),n:bareN(n),p:plainN(bareN(n))})),at=new Map(all.map((a,i)=>[a.k,i])),also=[...X.nick,...X.full].filter(a=>at.has(a[1])).map(([n,k])=>({k,n:bareN(n),p:plainN(bareN(n))})),
    past=[...X.on.map(([n,k,d])=>({k,o:n,d,n:bareN(n),p:plainN(bareN(n)),t:'name'})),...X.oc.map(([c,k,d])=>({k,o:c,d,n:'',p:plainN(c),t:'code'}))].filter(a=>at.has(a.k)),noIndia=w=>w.replace(/ (india|of india)$/,'');
  return raw=>{
    const w=bareN(raw),q=plainN(w),O=[],S=new Set(),add=(k,was)=>{if(!S.has(k)){S.add(k);O.push({k,was})}},big=(a,b)=>at.get(a.k)-at.get(b.k);if(!q)return O;
    const pass=(w,q)=>{
      all.forEach(a=>a.c===q&&add(a.k));[...all,...also].filter(a=>a.p===q).sort(big).forEach(a=>add(a.k));past.filter(a=>a.p===q).forEach(a=>add(a.k,a));
      const st=[...all.filter(a=>a.c.startsWith(q)||a.n.startsWith(w)||q.length>2&&a.p.startsWith(q)),...also.filter(a=>a.n.startsWith(w)||q.length>2&&a.p.startsWith(q))].sort(big);
      /* a whole word before a part of one: "Vedanta" before "Vedantaland", "ITC" before "ITCONS" */
      st.filter(a=>(a.n+' ').startsWith(w+' ')).forEach(a=>add(a.k));st.forEach(a=>add(a.k));
      if(q.length>1)past.filter(a=>a.n?a.n.startsWith(w):q.length>3&&a.p.startsWith(q)).forEach(a=>add(a.k,a));
      if(q.length>1){const l=[...all,...also].filter(a=>a.n.includes(' '+w)).sort(big);l.forEach(a=>add(a.k));
        const ws=w.split(' ');if(ws.length>1)[...all,...also].filter(a=>ws.every(x=>(' '+a.n).includes(' '+x))).sort(big).forEach(a=>add(a.k))}
    };
    pass(w,q);const v=noIndia(w);if(!O.length&&v!==w)pass(v,plainN(v));return O}
}

/* ---------- the rules, once. Everything the page says about them is built from these ---------- */
const RN=DATA.meta.rn,RULE={buy:RN.n,keep:DATA.meta.rule.keep,high:DATA.meta.rule.high,near:5,places:RN.n,sector:RN.sector,each:RN.each},D50=RN.buy+'-day average',D200=RN.keep+'-day average',FULL=Math.floor(RN.n*RN.sector/100),monthsAre=a=>a.map(m=>MON[m-1]).join(' or ');   // near: "close to a line", per cent (S369, item 3: the user has not yet confirmed)
const M=DATA.meta,R$='\u20B9',MI='\u2212',nk=v=>inIN(Math.round(v)),low=s=>/^[A-Z][a-z]/.test(s)?s[0].toLowerCase()+s.slice(1):s;
listFirst();                                                               // before the address is read: it writes the list kept in this browser into it
const HASH=location.hash,Q=new URLSearchParams(location.search);
/* what is missing goes, nothing stands empty or as a nought: a list whose shares cannot be read, the results, what past years say is usual. (The places are always there: the site ranks anew when no published order is.) */
const NOBOOK=k=>M.nobook.includes(k),PART=!M.quarter,ST=M.study;
/* the quarter of the newest results in words */
const toDay=s=>longDay(s)+' '+s.slice(0,4);
if(M.quarter){const e=dt(M.quarter),m=e.getUTCMonth(),y=e.getUTCFullYear();M.q=MON[m-2].slice(0,3)+'\u2013'+MON[m].slice(0,3);M.qlong=MON[m-2]+' to '+MON[m];M.q0=String(y-1);M.q1=String(y);M.to=toDay(M.quarter);
  /* a year’s profit ends with the newest quarter each company has reported: in the weeks of results that is not the same one for all. tq: [the quarter, how many companies] */
  M.newer=M.tq?.some(r=>r[0]!==M.quarter);M.four='four quarters'+(M.newer?', '+and(M.tq.map(([d,n],i)=>`to ${toDay(d)} for ${nk(n)}${i?'':n===1?' company':' companies'}`)):' to '+M.to)}
/* what an opened row says besides, and the search and the five periods, come when they are asked for: want(codes, then) */
const ROWS=FIGURES._rows||{};
const want=(codes,then,lost='This could not be read just now. Try it once more in a minute.')=>{const w=FIGURES._take?.(codes);if(!w)return then();w.then(()=>{if(!document.getElementById('bd'))return;codes.length>1||codes[0]in ROWS?then():tell(lost)})};
const filled=s=>{const b=BASE.get(s);if(b.sp!==undefined)return true;const a=ROWS[s];if(!a)return false;const c=Object.fromEntries(DATA.card.map((k,i)=>[k,a[i]]));Object.assign(b,c);Object.values(LS).forEach(l=>{const r=l.by.get(s);if(r)Object.assign(r,c)});return true};
/* the day of the next list, as long as it has not come: once it is past, by the prices or by the reader's own clock, nothing here names it */
const CHK=M.check>M.asof&&new Date().toLocaleDateString('en-CA',{timeZone:'Asia/Kolkata'})<=M.check?longDay(M.check):null;
const BASE=new Map(DATA.r.map(a=>{const o={};DATA.f.forEach((k,i)=>o[k]=a[i]);return[o.s,o]}));
const LISTS={tm:{n:'Total Market',of:'the Nifty Total Market index'},n1000:{n:'Nifty 1000',of:'the 750 and 250 more'},n500:{n:'Nifty 500',of:'the Nifty 500 index'},small:{n:'Smaller companies',of:M.small.rule?'companies outside the Nifty 1000':'companies outside the 750'}};
const SIZES=['Nifty 50','Next 50','Midcap 150','Smallcap 250','Microcap 250','Outside the 750'];
/* a size in plain words, as on the other pages: of one share, and of the group. The address and the file keep the exchange’s own name; the filter and the head of the column say both */
/* NSE's name of a size always stands; the plain word comes before it, never alone */
const SIZE1={'Midcap 150':'Middle-sized','Smallcap 250':'Small','Microcap 250':'Micro'};
const LS={};
/* one list: its shares in order of place. What the rows do not carry is worked out here, by the same rule for every list */
function listOf(k){
  if(LS[k])return LS[k];
  const rows=DATA.lists[k].map(([s,place,before,p3,pp,held,score,since])=>{const b=BASE.get(s),r={...b,place,before,p3,pp,held:!!held,score,hsince:since,site:place,sitepp:pp};
    if(PART){['sales','profit','share','keeps','times'].forEach(f=>r[f]=null);r.marks=b.marks.filter(m=>/^place from|^listed|part split|large dividend|delivered|^last close|closes are missing/.test(m))}if(r.below==null)r.d200=null;r.hr=r.held?r.room:null;
    if(!b.full)r.profit_why=null;else if(r.profit==null){if(r.profit_why==='loss now'&&r.np1>0)r.profit_why='loss without it';else if(r.profit_why==='loss a year ago'&&r.np0>0)r.profit_why='loss without it a year ago'}
    /* the figure as filed stays in the card and the file; where the business itself lost money, the column says so and the share stands after those with a figure */
    r.tf=r.times;if(r.times!=null&&b.loss_without_other){r.times=null;r.times_why='oneoff'}
    r.kf=r.keeps;r.kf0=r.keeps_before;if(Math.abs(r.keeps)>100)r.keeps=null;if(Math.abs(r.keeps_before)>100)r.keeps_before=null;r.gain=before==null?null:before-place;r.i5=SIZES.indexOf(r.size);return r}).sort((a,b)=>a.place-b.place);
  const cnt=key=>{const m=new Map();rows.forEach(r=>m.set(r[key],(m.get(r[key])||0)+1));return[...m].sort((a,b)=>b[1]-a[1]||String(a[0]).localeCompare(b[0]))};
  return LS[k]={k,rows,N:rows.length,by:new Map(rows.map(r=>[r.s,r])),secs:cnt('sec'),sizes:SIZES.filter(s=>rows.some(r=>r.size===s)),mixed:rows.filter(r=>r.full).length>=20,full:rows.every(r=>r.full),buys:new Set(rows.filter(r=>r.passes).slice(0,RULE.buy).map(r=>r.s)),some:!PART&&rows.filter(r=>r.full&&r.times!=null).length>=20,out:rows.filter(r=>!r.full).length,young:rows.filter(r=>r.below==null).length,held:rows.some(r=>r.held)};
}
/* with the reader's own order set, nothing speaks of the site's: not our list, its room, its lines, the places before. */
const alone=()=>!!S.w,ours=r=>r.held&&!S.w,oursL=()=>L.held&&!S.w,SITEONLY=['before','p1','p3','pp'],away=k=>k!=='before'&&SITEONLY.includes(k);
const mid=a=>{a=a.filter(v=>v!=null).sort((x,y)=>x-y);const n=a.length;return n?n%2?a[n>>1]:(a[n/2-1]+a[n/2])/2:null};
/* ---------- figures as the table writes them: no unit, the head names it ---------- */
const pm=v=>{if(v==null)return NA;const a=Math.abs(v),t=a>=99.95?nk(a):a.toFixed(1);return(a<.05?'':v>0?'+':MI)+t},pmp=v=>v==null?NA:pm(v)+'%';
/* under ten lakh rupees a sum is said in lakh: "0.0" would say nothing at all */
const amt=v=>v==null?NA:v<9.95?v.toFixed(1):nk(v),inLakh=v=>v>0&&v<.1,lakh=v=>Math.max(1,Math.round(v*100))+'\u00A0lakh',crores=v=>R$+(inLakh(v)?lakh(v):amt(v)+' Cr'),price=v=>v==null?NA:v>=1000?nk(v):v.toFixed(v<100?2:1),rupee=v=>R$+(v>=100?nk(v):v.toFixed(2)),exact=v=>R$+inIN(v,2);
const tms=v=>v>200?'over 200':v>=9.95?nk(v):v.toFixed(1),d1=v=>Math.abs(v).toFixed(1),pl=(n,a,b)=>n===1?a:b;
/* the two filters are decided by the rule itself, not by the rounded figure: 20.02% below the high is out, and is then printed with both its places (S11) */
const over20=r=>r.below!=null&&r.fails.includes('high'),in20=r=>r.below!=null&&!r.fails.includes('high'),under50=r=>r.fails.includes('average');
const bl=r=>Math.abs(Math.abs(r.below)-RULE.high)<.05?(100-r.close/r.hi*100).toFixed(2):d1(r.below),pc=m=>Math.abs(m)<.05?Math.abs(m).toFixed(2):d1(m);
const crore=v=>v>=1e5?R$+(v/1e5).toFixed(v<1e6?1:0)+'\u00a0lakh\u00a0Cr':R$+(v<9.95?v.toFixed(1):nk(v))+'\u00a0Cr';
/* ---------- the state: which list, which wish, which order. All of it stands in the address ---------- */
const S={list:'tm',view:'table',cols:'over',map:'size',sort:'place',dir:1,f:{},open:null,shown:50,w:null,group:'ready',fresh:null};
let L=listOf('tm'),FIT=[],WATCH=[];
const has=k=>!!S.f[k]?.length,wished=()=>Object.keys(S.f).some(has);
/* ---------- the keys of a wish. many: 'or' any of them, 'and' all of them. g: the group in the bar. w: its words in the headline; c: on its chip ---------- */
const orList=a=>a.length<2?a.join(''):a.slice(0,-1).join(', ')+' and '+a.at(-1),MONTHS={1:'1 month',3:'3 months',6:'6 months',12:'12 months'},SP={1:'1M',3:'3M',6:'6M',9:'9M',12:'1Y'}/* a span as a figure: in heads, chips, cards and under bars; in a sentence it stays words (S437) */;
/* a step is decided on the unrounded figure: where the tenth on the screen would tip a share over it, data.py sends the figure along */
const val=(r,k)=>DATA.edge[k]?.[r.s]??r[k];
const chg=(k,m)=>({g:'change',test:(r,v)=>r[k]!=null&&(v[0]==='u'?val(r,k)>=+v.slice(1):val(r,k)<0),w:v=>v[0][0]==='u'?`up ${v[0].slice(1)}% or more in ${MONTHS[m]}`:`down over ${MONTHS[m]}`,c:v=>SP[m]+(v[0][0]==='u'?' +'+v[0].slice(1)+'%':' down')});
const grw=(k,t)=>({g:'growth',test:(r,v)=>r[k]!=null&&(v==='d'?val(r,k)<0:val(r,k)>=+v),w:v=>v[0]==='d'?`${t} down against a year ago`:`${t} up ${v[0]}% or more`,c:v=>cap(t)+(v[0]==='d'?' down':' +'+v[0]+'%')});
const BANDS=[['u15','under 15',0,15],['15-30','15 to 30',15,30],['30-50','30 to 50',30,50],['50-100','50 to 100',50,100],['o100','over 100',100,1e9]];
const K={
  size:{g:'size',many:'or',test:(r,v)=>r.size===v,c:v=>v.join(', ')},
  sector:{g:'sector',many:'or',test:(r,v)=>r.sec===v,w:v=>v.length>3?`in ${num(v.length)} sectors`:'in '+orList(v),c:v=>v.length>2?v.length+' sectors':v.join(', ')},
  industry:{g:'sector',many:'or',test:(r,v)=>r.ind.includes(DATA.fine.indexOf(v)),w:v=>'in '+orList(v),c:v=>v.join(', ')},
  place:{g:'place',test:(r,v)=>r.place<=+v,w:v=>`among the strongest ${v[0]}`,c:v=>'Strongest '+v[0]},
  moved:{g:'place',test:(r,v)=>v==='new'?r.place<=50&&(r.before==null||r.before>50):r.place>50&&r.before!=null&&r.before<=50,w:v=>v[0]==='new'?`new in the strongest 50 since ${longDay(M.month)}`:`gone from the strongest 50 since ${longDay(M.month)}`,c:v=>v[0]==='new'?'New in the strongest 50':'Left the strongest 50'},
  high:{g:'high',test:(r,v)=>r.below!=null&&(v==='10-20'?val(r,'below')<=-10&&in20(r):v==='o20'?over20(r):v==='20'?in20(r):val(r,'below')>=-v),w:v=>v[0]==='10-20'?'10 to 20% below the high':v[0]==='o20'?'more than 20% below the high':`within ${v[0]}% of the high`,c:v=>v[0]==='10-20'?'10 to 20% below':v[0]==='o20'?'Over 20% below':`Within ${v[0]}% of the high`},
  fresh:{g:'high',test:(r,v)=>!!r[v],w:v=>`with a new ${v[0]} in 20 trading days`,c:v=>'New '+v[0]},
  c1:chg('c1',1),c3:chg('c3',3),c6:chg('c6',6),c12:chg('c12',12),
  ahead:{g:'ahead',many:'and',test:(r,v)=>!!r['ahead'+v],w:v=>`ahead of the market over ${orList([...v].sort((a,b)=>a-b))} ${v.length===1&&v[0]==='1'?'month':'months'}`,c:v=>`Ahead over ${orList([...v].sort((a,b)=>a-b).map(m=>SP[m]))}`},
  sales:grw('sales','sales'),profit:grw('profit','profit'),
  times:{g:'times',many:'or',test:(r,v)=>v==='none'?r.times==null:r.times!=null&&(b=>r.times>=b[2]&&r.times<b[3])(BANDS.find(b=>b[0]===v)),w:v=>v.join()==='none'?'without a price to profit':orList(v.map(x=>x==='none'?'no figure':BANDS.find(b=>b[0]===x)[1]))+' times a year’s profit',c:v=>v.join()==='none'?'No price to profit':orList(v.map(x=>x==='none'?'no figure':BANDS.find(b=>b[0]===x)[1]))+' times'},
  traded:{g:'traded',test:(r,v)=>r.traded!=null&&val(r,'traded')>=+v,w:v=>`${R$}${v[0]} Cr or more traded a day`,c:v=>`${R$}${v[0]} Cr a day`},
  busy:{g:'traded',test:r=>!!r.busy,w:()=>`traded 1.5 times as many shares as on an average day of 20, on ${longDay(M.asof)}`,c:()=>'1.5 times as many shares as usual'},
  rule:{g:'rules',test:(r,v)=>v==='pass'?!!r.passes:v==='fail'?!r.passes:v==='high'?over20(r):r.fails.includes(v),w:v=>({pass:'passing the rule’s filters',fail:'failing one or both of the rule’s filters',high:`more than ${RULE.high}% below the high`,average:`under the ${D50}`})[v[0]],c:v=>({pass:'Passes the rule’s filters',fail:'Fails one or both',high:`Over ${RULE.high}% below`,average:`Under its ${D50}`})[v[0]]},
  marks:{g:'rules',test:(r,v)=>v==='only'?r.marks.length>0:!r.marks.length,w:v=>v[0]==='only'?'with a flag':'without a flag',c:v=>v[0]==='only'?'Only with a flag':'Without a flag'},
  held:{g:'rules',test:r=>r.held,w:()=>'in the portfolio',c:()=>'In the portfolio'},
  mine:{g:'ready',test:r=>mine.has(r.s),w:()=>'that you hold',c:()=>'Shares I hold'},
  since:{g:'ready',test:(r,v)=>v==='new'&&!!KEPT?.fresh.has(r.s),w:()=>'new since you kept the choice',c:()=>'New since you kept it'},
  mix:{g:'ready',test:r=>r.mix!=null,w:()=>'Best mix may buy',c:()=>'Best mix, practice'}
};
const KS=Object.keys(K),ok=(r,k,v)=>!v?.length||(K[k].many==='or'?v.some(x=>K[k].test(r,x)):v.every(x=>K[k].test(r,x)));
const fits=(r,f)=>{for(const k in f)if(!ok(r,k,f[k]))return false;return true};
let KEPT=null;
/* ---------- the bar: ten groups, and the ready wishes before them ---------- */
const noSize=()=>L.rows.filter(r=>r.i5<0||r.i5>4).length;
const O=(k,v,l)=>({k,v,l}),upto=(k,a,t)=>a.map(v=>O(k,v,t(v)));
const G=[
  {id:'ready',t:'Ready choices'},
  {id:'size',t:'Size',o:()=>[L.sizes.map(s=>O('size',s,SIZE1[s]?`${SIZE1[s]} (${s})`:s))],n:()=>L.mixed?`The exchange’s own indices, not a measure of today: ${num(L.rows.filter(r=>r.i5===0).length-L.rows.slice().sort((a,b)=>b.value-a.value).slice(0,50).filter(r=>r.i5===0).length)} of the Nifty 50 are not among the 50 largest.${L.k==='n1000'?` ${nk(noSize())} stand outside them.`:''} Press several to add them.`:(n=>`${n?`All but ${num(n)}`:'All'} of these companies stand outside the five size indices of the exchange.`)(L.N-noSize())},
  {id:'sector',t:'Sector',o:()=>[L.secs.map(([s])=>O('sector',s,s))]},
  {id:'place',t:'Place',o:()=>[upto('place',['20','50','100','200','300'],v=>'Strongest '+v),alone()?[]:[O('moved','new','New in the strongest 50'),O('moved','left','Left the strongest 50')]],n:()=>`${S.w?'Your own order of':'Place among'} all ${nk(L.N)} on ${longDay(M.asof)}.${alone()?'':` <a href="#f-moved">New and left</a> since ${longDay(M.month)}${tm1()?`: usually ${ST.fresh50[0]}, eight times in ten ${ST.fresh50[1]} to ${ST.fresh50[2]}`:''}.`}${tm1()&&!alone()?` Places 101 to 300 move by ${ST.moves[3][2]} in five trading days.`:''}`},
  {id:'high',t:'From its high',o:()=>[[...upto('high',['2','5','10','20'],v=>`Within ${v}%`),O('high','10-20','10 to 20% below'),O('high','o20','More than 20% below')],[O('fresh','high','New high'),O('fresh','low','New low')]],n:()=>`Below the highest close of one year. New: ${longDay(M.hl[0])} to ${longDay(M.hl[1])}, within 0.1%.${youngNew(1)}`},
  {id:'change',t:'Change',o:()=>[1,3,6,12].map(m=>({h:SP[m],a:[...upto('c'+m,m<6?['10','25']:['25','50','100'],v=>`+${v}%`).map(o=>({...o,v:'u'+o.v})),O('c'+m,'d','down')]})),n:()=>`Closing prices to ${longDay(M.asof)}, dividends left out.${(a=>a.length?` Too young for a period, a share fits none of its choices: ${orList(a.map(([m,n])=>`${n} for ${MONTHS[m]}`))}.`:'')([3,6,12].map(m=>[m,L.rows.filter(r=>r['c'+m]==null).length]).filter(a=>a[1]))}`},
  {id:'ahead',t:'Ahead of the market',o:()=>M.ix[1]==null?[]:[['1','6','12'].map(m=>O('ahead',m,'over '+SP[m]))],n:()=>M.ix[1]==null?`Not here yet: the close of the Nifty Total Market on ${longDay(M.asof)}.`:`The market is the Nifty Total Market: ${[1,6,12].map(m=>`${pmp(M.ix[m])} in ${MONTHS[m]}`).join(', ')}. Press two and both must hold.`},
  {id:'growth',t:'Growth',o:()=>[{h:'Sales',a:[...upto('sales',['10','20','50'],v=>`+${v}% or more`),O('sales','d','down')]},{h:'Profit',a:[...upto('profit',['10','20','50'],v=>`+${v}% or more`),O('profit','d','down')]}],n:()=>`${M.qlong} against the same months of ${M.q0}. Profit without other income; lenders, insurers and holding companies as filed.${(a=>a[0]+a[1]?` No figure, as after a loss or without results: ${orList([[a[0],'sales'],[a[1],'profit']].filter(x=>x[0]).map(([n,w])=>`${nk(n)} for ${w}`)).replace(' or ',' and ')}.`:'')(['sales','profit'].map(k=>L.rows.filter(r=>r[k]==null).length))}`},
  {id:'times',t:'Price to profit',o:()=>[[...BANDS.map(b=>O('times',b[0],b[1])),O('times','none','no figure')]],n:()=>!L.some?'Worked out for the 750 only.':(a=>`A share’s price over its profit of four quarters, as filed. A low figure alone misleads: of the ${a.length} under 15, ${a.filter(r=>r.sec==='Finance').length} are in finance and ${a.filter(r=>r.marks.length).length} carry a flag.${L.out?` Counted for the 750 only: the other ${L.out} stand under “no figure”.`:''}`)(L.rows.filter(r=>r.times!=null&&r.times<15))},
  {id:'traded',t:'Traded a day',o:()=>[upto('traded',['5','10','30','100'],v=>`${R$}${v} Cr or more`),[O('busy','1',`1.5 times as many shares as on an average day of 20, on ${day(M.asof)}`)]],n:()=>'Rupees that change hands on a usual day: the middle one of the last 20 trading days, days without a trade left out.'},
  {id:'rules',t:'Rules and flags',o:()=>[{h:'The rule’s two filters',a:[O('rule','pass','Passes both'),O('rule','fail','Fails one or both'),O('rule','high',`More than ${RULE.high}% below its high`),O('rule','average',`Under its ${D50}`)]},{h:'',a:[O('marks','without','Without a flag'),O('marks','only','Only with a flag'),...(oursL()?[O('held','1','In the portfolio')]:[])]}],n:()=>'A flag: read one of its figures with care; open the row to see why.'+(oursL()?' In the portfolio: the rule holds it, on paper.':'')+(L.young?` ${L.young} are too young for a one-year high and count as failing.`:'')}
].filter(g=>!(PART&&(g.id==='growth'||g.id==='times')));
/* what is usual was counted on the Total Market list */
const tm1=()=>L.k==='tm'&&!!ST;
const READY=()=>[
  {l:'Passes the rule’s filters',s:'The rule’s filters',f:{rule:['pass']},n:`At most ${RULE.high}% below the one-year high and above its ${D50}: the rule buys from these.${tm1()?` Usual are ${ST.passes[0]}, eight times in ten ${ST.passes[1]} to ${ST.passes[2]} (at the checks since ${month(ST.from)}).`:''}`,many:ST?.passes[0]},
  {l:'New high',f:{fresh:['high']}},{l:'New low',f:{fresh:['low']}},
  ...(PART?[]:[{l:'Sales and profit up 20%',s:'Sales and profit +20%',f:{sales:['20'],profit:['20']},n:(a=>`${nk(a.filter(r=>val(r,'sales')>=20&&val(r,'profit')>=20).length)} of the ${nk(a.length)} with both figures, ${M.qlong} against the same months of ${M.q0}${L.k==='tm'&&M.grew?`; a year ago ${nk(M.grew[0])} of ${nk(M.grew[1])}`:''}. The middle company sold ${Math.round(mid(L.rows.map(r=>r.sales)))}% more. ${nk(L.N-a.length)} had a loss, no result or too small a profit.`)(L.rows.filter(r=>r.sales!=null&&r.profit!=null))}]),
  {l:'Shares I hold',f:{mine:['1']},always:1},
  ...(L.full&&L.rows.some(r=>r.mix!=null)?[{l:'Best mix, practice',f:{mix:['1']},sort:'mix'}]:[])];
const onReady=w=>Object.entries(w.f).every(([k,v])=>S.f[k]?.join()===v.join());
/* ---------- orders ---------- */
const by=(k,d=-1)=>(a,b)=>{const x=a[k],y=b[k];if(x==null||y==null)return x==null&&y==null?a.place-b.place:x==null?1:-1;return(x<y?-1:x>y?1:0)*d||a.place-b.place};
/* beside another order, his own or Best mix, the places of the site are named as the site's */
const sitey=()=>!!S.w||S.sort==='mix',SITEH=['Site’s place'];
/* a column: its name, its unit and date, first direction, its words in the headline both ways, its explanation */
const dayS=s=>day(s);
const RETMAX={c1:30,c3:60,c6:120,c12:200},BARS=k=>S.cols==='ret'?` The bar is full at ${RETMAX[k]}%, up or down; one that runs on is broken near its end. The diamond is the market: the Nifty Total Market.`:'';
const C={
  place:{h:'Place',u:()=>UNDER?day(M.month):S.w?'your order':`of ${nk(L.N)}`,d:1,w:['strongest first','weakest first'],x:()=>S.w?`${S.sort==='place'&&S.dir<0?'Weakest':'Strongest'} first, by your own order.`:`${S.sort==='place'&&S.dir<0?'Weakest':'Strongest'} first: its place among all ${nk(L.N)}, by a score of five periods.`},
  before:{get h(){return sitey()?'Site’s place':'1M ago'},p:'Before',u:()=>sitey()?'1M ago':day(M.month),get key(){return S.w?'before':'gain'},get d(){return S.w?1:-1},get w(){return S.w?['by the site’s place a month ago','by the site’s place a month ago, backwards']:['most places gained first','most places lost first']},x:()=>S.w?`Its place in the site’s own order on ${longDay(M.month)}. Your order was not counted then.`:`Its place among all on ${longDay(M.month)}, in the site’s own order. ${ACTS} Press once: who climbed most stands first. Press again: who fell most.`},
  sec:{h:'Sector',u:()=>'',d:1,left:1,w:['by sector','by sector, backwards'],x:()=>'The exchange’s own sectors, in short words.'},
  size:{h:'Size',u:()=>'index',key:'i5',d:1,left:1,w:['by size index, Nifty 50 first','by size index, backwards'],x:()=>'The exchange’s own index it stands in: Nifty 50, Next 50, then the middle-sized (Midcap 150), the small (Smallcap 250) and the micro (Microcap 250).'},
  value:{h:'Worth',q:R$+' Cr',u:()=>`the company, ${R$} Cr`,d:-1,w:['largest companies first','smallest companies first'],x:()=>`The closing price times all shares, ${M.worth_on===0?'as we last had it; the day’s values are not here yet':'on '+longDay(M.worth_on||M.asof)}, in Cr of rupees.`},
  below:{h:'From its high',p:'From high',u:()=>'one year, %',d:-1,w:['nearest to the high first','furthest below the high first'],x:()=>`How far the close stands below the highest close of one year. The thin line in the bar stands at ${RULE.high}%: beyond it the rule does not buy, and sells.`},
  c1:{h:'1M',u:()=>'%',d:-1,w:['largest rise in 1 month first','largest fall in 1 month first'],x:()=>`Closing price against that of ${longDay(M.month)}, dividends left out.${BARS('c1')}`},
  c3:{h:'3M',u:()=>'%',d:-1,w:['largest rise in 3 months first','largest fall in 3 months first'],x:()=>`Closing price against that of ${longDay(M.three)}, dividends left out.${BARS('c3')}`},
  c6:{h:'6M',u:()=>'%',d:-1,w:['largest rise in 6 months first','largest fall in 6 months first'],x:()=>`Closing price against that of six months before ${longDay(M.asof)}, dividends left out.${BARS('c6')}`},
  c12:{h:'1Y',u:()=>'%',d:-1,w:['largest rise in 12 months first','largest fall in 12 months first'],x:()=>`Closing price against that of a year before ${longDay(M.asof)}, dividends left out.${BARS('c12')}`},
  sales:{h:'Sales',q:M.q+', %',u:()=>`${M.q} against ${M.q0}, %`,d:-1,w:['fastest growing sales first','sales down most first'],x:()=>`Sales of ${M.qlong} against the same months of ${M.q0}.`},
  profit:{h:'Profit',q:'without other<br>income, %',u:()=>'without other income, %',d:-1,w:['fastest growing profit first','profit down most first'],x:()=>`Profit of the whole company, ${M.qlong} against the same months of ${M.q0}, without other income (interest, investments, one-off gains); lenders, insurers and holding companies as filed. “Loss without it”: the profit filed came from other income alone. “Too small”: it earned under ₹30 Cr a year ago, and we have that in whole crores only.`},
  share:{h:'Profit a share',q:M.q+', %',p:'A share',u:()=>`${M.q} against ${M.q0}, %`,d:-1,w:['fastest growing profit a share first','profit a share down most first'],x:()=>'The same growth for each share, counted as the profit beside it: lower than the profit where new shares were issued. Shares split or given free are taken out. Where outside owners hold a part of the group, the two can go different ways.'},
  keeps:{h:'Keeps of '+R$+'100',q:'of '+R$+'100',p:'Keeps',u:()=>`sales, 12 months, ${R$}`,d:-1,w:['keeps most of its sales first','keeps least of its sales first'],x:()=>`What is left as profit of each ${R$}100 sold, four quarters to ${M.to}, other income counted. Not said of finance, nor where there were hardly any sales.`},
  times:{h:'Price to profit',p:'Price',q:'to profit,<br>as filed',u:()=>'of a year, as filed',d:1,w:['lowest price to profit first','highest price to profit first'],x:()=>`The price of a share over what it earned for its owners in ${M.four}, as filed: other income (interest, investments, one-off gains) counted. A share’s own page leaves it out; the opened row here has both. “One-off”: without other income it made a loss, so its figure stands in the opened row alone. “Not clear”: many new shares came within the year. Lower is not better: <a href="#f-marks">what a flag beside a name says</a>.`},
  traded:{h:'Traded a day',q:R$+' Cr a day',p:'Traded',u:()=>`20 trading days, ${R$} Cr`,d:-1,w:['most traded first','least traded first'],x:()=>`₹ Cr changing hands on a usual day: the middle one of 20 trading days to ${longDay(M.asof)}, days without a trade left out.`},
  close:{h:'Price '+R$,u:()=>day(M.asof),d:-1,w:['highest price first','lowest price first'],x:()=>'The closing price of one share. It says nothing about the size of the company.'},
  pp:{h:'Place among',q:'those counted',u:()=>`the ${placesN()} the<br>rule counts`,d:1,w:['by place among those the rule counts','by place among those the rule counts, backwards'],x:()=>`Its place among the ${placesN()} shares the rule counts: the ${placesN()-keepN()} that pass both filters${L.held&&keepN()?`, and ${num(keepN())} more of the portfolio that ${pl(keepN(),'is','are')} past no other selling limit`:''}. The selling limit at ${ord(RULE.keep)} is a place among these, not among all ${nk(L.N)}.`},
  p1:{get h(){return sitey()?'Site’s, 1M ago':'1M ago'},p:'Before',q:day(M.month),u:()=>`of ${nk(L.N)}, ${day(M.month)}`,key:'before',d:1,w:['by place a month ago','by place a month ago, backwards'],x:()=>`Its place among all ${nk(L.N)} on ${longDay(M.month)}. ${ACTS}`},
  p3:{get h(){return sitey()?'Site’s, 3M ago':'3M ago'},u:()=>`of ${nk(L.N)}, ${day(M.three)}`,d:1,w:['by place three months ago','by place three months ago, backwards'],x:()=>`Its place among all ${nk(L.N)} on ${longDay(M.three)}.`},
  d50:{h:`To its ${RN.buy}-day`,p:`To ${RN.buy}-day`,u:()=>'average, %',d:-1,w:[`furthest above its ${D50} first`,`furthest below its ${D50} first`],x:()=>`The close against its average of about ${RN.buy} days, recent days counting more. Below it, the rule does not buy.`},
  d200:{h:`To its ${RN.keep}-day`,p:`To ${RN.keep}-day`,u:()=>'average, %',d:-1,w:[`furthest above its ${D200} first`,`furthest below its ${D200} first`],x:()=>`The close against its average of about ${RN.keep} days. Below it, the rule sells.`},
  dd:{h:'Deepest fall',p:'Fall',q:'1Y, %',u:()=>'1Y, %',d:1,w:['deepest fall first','smallest fall first'],x:()=>'The largest fall from a high to a later low within the last 12 months, by closing prices.'},
  room:{h:'Portfolio: room',p:'Room',q:'to its<br>line, %',u:()=>'to its selling limit, %',key:'hr',d:1,w:['in the portfolio, least room first','in the portfolio, most room first'],x:()=>`For the shares of the portfolio: how far its selling limit stands below the price. The limit is the higher of two: ${RULE.high}% under the high, or its ${D200}.${CHK?` Next check: ${CHK}.`:''} Its place can also sell it, past ${RULE.keep}th.`},
  mix:{h:'Best mix',u:()=>'its own order',d:1,w:['in its own order, practice only','in its own order backwards, practice only'],x:()=>`Best mix would hold the first ${RULE.places} of these ${L.rows.filter(r=>r.mix!=null).length}. Practice only, not the portfolio’s rule: its order leaves out the last five trading days and the companies of the Nifty 100.`}
};
const SETS={over:['close','place','before','sec','size','below','c6','profit','times','traded'],ret:['place','c1','c3','c6','c12','dd'],rule:['close','place','p1','p3','pp','d50','d200','below','room'],grow:['place','sales','profit','share','keeps','times']};
const MIDSET={over:['place','below','c6','profit','times','traded'],ret:['place','c1','c3','c6','c12','dd'],rule:['place','p1','pp','d50','d200','below','room'],grow:['place','sales','profit','share','keeps','times']};
const SMALL={over:['place','below','c6'],ret:['c1','c3','c6','c12'],rule:['pp','below','d50'],grow:['sales','profit','times']};
const placesN=()=>L.rows.filter(r=>r.pp!=null).length;
/* why Actions tells another place of the same day */
const ACTS='<a href="actions">Actions</a> counts only the shares that passed both filters on that day, so a place there can be a few lower in number.';
const wideQ=matchMedia('(min-width:75em)'),roomQ=matchMedia('(min-width:86em)'),barQ=matchMedia('(min-width:64em)'),n350=matchMedia('(max-width:349.98px)'),n380=matchMedia('(max-width:379.98px)');
/* the columns shown now; the one the list is ordered by always stands among them */
function cols(){const a=(phone.matches?S.cols==='rule'&&alone()?{rule:['below','d50','d200']}:SMALL:wideQ.matches?SETS:MIDSET)[S.cols].map(k=>k==='size'&&!L.mixed?'value':k==='times'&&!L.some&&S.cols==='over'?'c12':k==='times'&&!L.some?'value':k).filter(k=>!(k==='room'&&!oursL())&&!(alone()&&away(k))&&!(PART&&/^(sales|profit|times|share|keeps)$/.test(k))&&!(!L.some&&(k==='share'||k==='keeps'))),k=S.sort,ask=phone.matches&&S.cols==='over'?Object.keys(S.f).filter(q=>/^(sales|profit|times)$/.test(q)&&has(q)).at(-1):null;if(ask)a[a.length-1]=ask;if(!a.includes(k)&&k!=='place')a[k==='mix'||k==='before'?Math.max(0,a.indexOf('place')):ask?1:a.length-1]=k;return a}
/* ---------- the count each choice would leave: one pass over the list ---------- */
let CNT=null;
function recount(){
  const act=KS.filter(has),none=[],one={};act.forEach(k=>one[k]=[]);
  for(const r of L.rows){let bad=null,n=0;for(const k of act)if(!ok(r,k,S.f[k])){bad=k;if(++n>1)break}if(!n)none.push(r);else if(n===1)one[bad].push(r)}
  CNT={none,one};FIT=none.slice().sort(by(C[S.sort].key||S.sort,S.dir));
}
/* what a choice would leave, or for a second one of the same kind, what it would add */
function left(o){
  const k=o.k,cur=S.f[k]||[],on=cur.includes(o.v),rows=CNT.one[k]?CNT.none.concat(CNT.one[k]):CNT.none,t=r=>K[k].test(r,o.v);
  if(K[k].many==='or'&&cur.length)return{n:rows.filter(t).length-(on?0:rows.filter(r=>t(r)&&ok(r,k,cur)).length),add:!on};
  if(K[k].many==='and'&&cur.length&&!on)return{n:CNT.none.filter(t).length};
  return{n:(K[k].many==='and'&&on?CNT.none:rows).filter(t).length};
}
const readyLeft=w=>{const f={...S.f,...w.f};return L.rows.reduce((n,r)=>n+(fits(r,f)?1:0),0)};
/* ---------- the wish in words ---------- */
/* the last word and its arrow never part */
const arrow=t=>t.replace(/(\S+)$/,'<span class="nb">$1<i class="wa"></i></span>');
const word=(g,t,on)=>`<span class="w${on?' on':''}" role="button" tabindex="0" data-g="${g}">${arrow(t)}</span>`;
function phrase(n,short){
  const out=[],sz=S.f.size||[],one=n===1,a=L.sizes.filter(s=>sz.includes(s)),ix=a.filter(s=>s!==SIZES[5]);
  const noun=a.length?word('size',(one?'company':'companies')+(ix.length?short&&ix.length>1?' of '+num(ix.length)+' sizes':' of the '+orList(ix):'')+(a.length>ix.length?(ix.length?' and':'')+' outside the 750':''),1):null;
  KS.forEach(k=>{if(k!=='size'&&has(k))out.push([k,word(K[k].g,K[k].w(S.f[k]),1)])});
  const sec=out.filter(o=>o[0]==='sector'||o[0]==='industry').map(o=>o[1]).join(' and '),rest=out.filter(o=>o[0]!=='sector'&&o[0]!=='industry').map(o=>o[1]);
  return[(noun||(one?'share':'shares'))+(sec?' '+sec:''),...rest];
}
const orderWords=()=>S.w&&S.sort==='place'?`${S.dir>0?'strongest':'weakest'} first by your own order`:C[S.sort].w[(S.dir===C[S.sort].d)?0:1];
function headline(){
  /* its size is chosen for a box of a fixed height; after that the box may grow, for who sets the letters wider apart */$('#h1').classList.add('fit');
  const n=FIT.length,p=phrase(n),o=word('order',orderWords(),S.sort!=='place'||S.dir<0),e=$('#h1'),set=s=>e.innerHTML=s.replace(/<i class="wa"><\/i><\/span><\/(span|em)>([,.])/g,'<i class="wa"></i><i class="pt">$2</i></span></$1>'),/* these two lead to the words about the lists at the foot: no arrow, which stands only where a choice opens */lists=t=>`<span class="w" role="link" tabindex="0" data-do="lists">${t}</span>`,count=`<em class="mk w" role="link" tabindex="0" data-do="lists"><u>${nk(n)}</u></em>`;let h;
  /* the number says which list: it opens what the lists are */
  if(!wished())h=`All ${count} ${L.k==='small'?lists('smaller companies'):word('size','shares')}, ${o}.`;
  else h=`${n?count:'No'} ${p.join(', ').replace(/, ((?:<[^>]+>)*that )/,' $1')}${n>1?', '+o:''}.`;
  const full=()=>e.scrollHeight>e.clientHeight+3;set(h);for(const c of ['a','b','c','d']){e.dataset.fit=c;if(!full())break}
  /* a wish too long for its place: its first parts, and how many more; the chips below hold them all */
  const put=(q,k,w=' more filter'+(q.length-k>1?'s':''))=>set(`${n?count:'No'} ${q.slice(0,k).join(', ')}${k<q.length?`, and ${word('more',num(q.length-k)+w,1)}`:''}${n?', '+o:''}.`),sh=phrase(n,1);
  for(let k=p.length;k>0&&full();k--){if(k<p.length)put(p,k);if(full()&&sh[0]!==p[0])put(sh,k)}
  if(full()&&p.length>1)put(sh,1,' more');
  if(full())set(`${n?count:'No'} ${pl(n,'share','shares')}, ${word('more',num(p.length)+' filter'+(p.length>1?'s':''),1)}${n?', '+o:''}.`);
  e.classList.remove('fit');
  document.title='Screener: '+(wished()?`${nk(n)} of ${nk(L.N)} shares fit`:`${nk(L.N)} shares`);
}
/* one quiet line under the headline. A wish that chooses by place or by gains is told what such a choice was worth (S10) */
const TESTLINE=`The paper portfolio: ${RULE.places} shares by a rule, no real money.`;
const GAINS=()=>has('place')||has('ahead')||has('mix')||S.f.moved?.[0]==='new'||['c1','c3','c6','c12'].some(k=>S.f[k]?.[0][0]==='u');
/* near the high, and the rule's filters, are gains already made as well; so is any order by a rise (data scientist 1) */
const NEAR=()=>has('high')&&!/^(10-20|o20)$/.test(S.f.high[0])?['high','near the high']:S.f.rule?.[0]==='pass'?['rule','passing the rule’s filters']:null,RISE=()=>(/^c\d/.test(S.sort)||S.sort==='below'||S.sort==='before')&&S.dir===C[S.sort].d&&!S.w;
const rose6=a=>{a=a.filter(r=>r.c6!=null);return Math.round(a.filter(r=>r.c6>0).length/a.length*100)};
/* what came with the wish, unasked: what its middle company costs (strategist) */
const COST=()=>{if(PART||!L.some||has('times')||FIT.length<5)return'';const a=FIT.map(r=>r.times).filter(v=>v!=null);return a.length<5?'':` The middle one${roomQ.matches?' of these':''} costs ${tms(mid(a))} times its profit as filed; of ${L.out?'the 750':'all'}, ${tms(mid(L.rows.map(r=>r.times)))}.`};
/* a month ago: who fitted this very choice at the closes of that day, by the same tests (data_r4.py), and how many still do. Not for a choice by profit, sales, flags or one's own shares: these were not kept.
   "Usually" stands only where that very choice was counted, on the 750, over 61 months (data scientist) */
const BIT=new Map(M.steps.map((k,i)=>[k,2**i])),wasSo=(r,k)=>r.then!=null&&Math.floor(r.then/BIT.get(k))%2===1,MOVING=['high','fresh','c1','c3','c6','c12','ahead','traded','rule'],STILL=['size','sector','industry'];
const fitThen=r=>KS.filter(has).every(k=>{const v=S.f[k];return STILL.includes(k)?ok(r,k,v):k==='place'?r.before!=null&&r.before<=+v[0]:v[K[k].many==='or'?'some':'every'](x=>wasSo(r,k+x))});
function monthAgo(){const ks=KS.filter(has);if(alone()||!ks.some(k=>k==='place'||MOVING.includes(k))||ks.some(k=>k!=='place'&&!MOVING.includes(k)&&!STILL.includes(k)))return null;const a=L.rows.filter(fitThen);return{a,n:a.length,still:a.filter(r=>fits(r,S.f)).length}}
const AGO=()=>{const m=monthAgo();if(!m)return'';const {n,still}=m,of=L.k==='tm'?'':' of today’s companies',ks=KS.filter(has),u=tm1()&&ks.length===1?ST[ks[0]+S.f[ks[0]].join()]:null;
  return n===0?` A month ago no share${of} fitted this.`:n===1?` A month ago one share${of} fitted this; it ${still?'still does':'no longer does'}.`:` A month ago ${nk(n)} shares${of} fitted this; ${still===n?'all of them still do':still?`${nk(still)}${n380.matches||barQ.matches&&!roomQ.matches?'':' of them'} still ${pl(still,'does','do')}`:'none of them still does'}.${u?` Usually ${u} of 100 still do.`:''}`};
/* a wish that leaves out a part of the list says so, and offers it (strategist) */
const LEFT=()=>L.k==='n1000'&&has('size')&&!S.f.size.includes(SIZES[5])?` The ${nk(noSize())} of the Nifty 1000 that stand outside the 750 have no size here and are left out. <button type="button" class="tx in" data-k="size" data-v="${SIZES[5]}">Add them</button>`:L.k==='n1000'&&(has('times')&&!S.f.times.includes('none'))?` The ${nk(L.out)} outside the 750 have no price to profit here and are left out.`:'';
/* a share the rule holds may have left the list since: no row shows it, so a wish for the shares it holds says so, or the count does not add up */
const AWAY=()=>{if(!has('held'))return'';const a=Object.entries(M.away[L.k]||{}),n=a.reduce((s,q)=>s+q[1],0);if(!n)return'';const to=a.length===1&&{tm:'Total Market',n1000:'the Nifty 1000',small:'the smaller companies'}[a[0][0]];
  return` The rule holds ${num(n)} more: ${pl(n,'it','they')} moved ${to?'to '+to:'out of its index'} and ${pl(n,'is','are')} sold on ${longDay(M.sold)}.`};
function lineUnder(){
  const on750=L.k==='tm'?'':' Counted on the 750.',next=ST?`<a href="#f-worth">Of the strongest 100, ${ST.rose[0]} in 100 rose the next month; of all, ${ST.rose[1]}.</a>${on750}`:'',nr=NEAR();
  const g=wished()&&GAINS()?`Chosen for gains already made. ${next}`:S.f.fresh?.[0]==='high'?`Chosen for gains already made. <a href="#f-highs">After a new high the difference is too small to tell</a>${L.k==='tm'?'.':' (counted on the 750).'}`:wished()&&nr?`Chosen for gains already made: ${nr[1]}, ${rose6(L.rows.filter(r=>ok(r,nr[0],S.f[nr[0]])))} in 100 rose in six months; of all, ${rose6(L.rows)}.`:RISE()?`In the order of gains already made. ${S.w?'':next}`:'';
  let w=(S.w?`Your own order: 1, 3, 6, 9 and 12 months count ${orList(S.w)}. <button type="button" class="tx in" data-do="site">Back to the site’s own</button>`:g),W=(cost,ago)=>w+(wished()?(cost?COST():'')+(ago?AGO():'')+AWAY()+LEFT():'');
  /* below the width of the bar it stands under the chips of the wish: so the chip just touched keeps its place */
  const u=$('#under1'),up=barQ.matches?$('#h1'):$('#chosen');if(up.nextElementSibling!==u)up.after(u);
  const lines=()=>Math.round(u.scrollHeight/parseFloat(getComputedStyle(u).lineHeight));
  /* on the computer three lines at most: what the middle one costs stands in the table too, so it goes first */
  for(const [a,b] of [[1,1],[0,1],[0,0]]){u.innerHTML=W(a,b)||(barQ.matches?'Press a word with an arrow to change the choice.':wished()?'':TESTLINE);if(!barQ.matches||lines()<=3)break}w=W(1,1);u.classList.toggle('has',!!w);
  /* on the computer a second line takes its room from the headline: so nothing below moves when a wish is set */
  $('.hl').style.setProperty('--ul',barQ.matches?Math.max(0,lines()-1):0);
}
/* ---------- the bar of filters and the choices of the open one ---------- */
/* a count beside its choice: a margin parts the two for the eye, this for the ear ("Nifty 50" and 50 was heard as "Nifty 5050") */
const BESIDE='<span class="vh">: </span><small>';
const chipB=(o,x)=>{const on=S.f[o.k]?.includes(o.v),c=left(o);return`<button type="button" class="ch" aria-pressed="${!!on}" data-k="${o.k}" data-v="${o.v}"${!c.n&&!on?' data-zero':''}>${o.l}${BESIDE}${c.add?'+':''}${nk(c.n)}${usual(o.k==='moved'&&o.v==='new')}</small></button>`};
/* 22 new ones in a month is no news: the usual number stands beside it, as long as no other wish is set */
const usual=on=>on&&tm1()&&KS.filter(has).every(k=>k==='moved')?`, usually ${ST.fresh50[0]}`:'';
const readyB=(w,i,slim)=>{const on=onReady(w),n=readyLeft(w);return`<button type="button" class="ch" aria-pressed="${on}" data-r="${i}"${!n&&!on&&!w.always?' data-zero':''}>${slim&&w.s||w.l}${BESIDE}${nk(n)}${usual(w.usual)}${w.many&&!slim&&tm1()&&!wished()?`, usually ${w.many}`:''}</small></button>`};
const groupB=g=>g.id==='ready'?`<div class="chs">${READY().map((w,i)=>readyB(w,i)).join('')}</div>`:g.o().map(a=>Array.isArray(a)?`<div class="chs">${a.map(chipB).join('')}</div>`:`<div class="chs"${a.h?` role="group" aria-label="${a.h}"`:''}>${a.h?`<b>${a.h}</b>`:''}${a.a.map(chipB).join('')}</div>`).join('');
const MIXED=()=>READY().some(q=>q.f.mix)?' Best mix: a practice rule, not the one the paper portfolio follows.':'';
const readyNote=()=>{const w=READY().find(onReady);if(w?.f.mine)return mine.size?'The shares you ticked “I hold it” in a row. Kept in this browser only.':'Tick “I hold it” in an opened row, or paste your symbols in the field here; it is kept in this browser only.';return w?.n||(w?.f.mix?C.mix.x():w?.f.fresh?G.find(g=>g.id==='high').n():null)||(barQ.matches&&!roomQ.matches&&wideQ.matches?`${wished()?'The rule':TESTLINE+' The rule'} buys only shares at most ${RULE.high}% below the one-year high and above the ${D50}.${alone()?'':' <a href="#f-moved">Who came in, who left</a>.'}`:`${wished()?'':TESTLINE+' '}The rule’s two filters: at most ${RULE.high}% below the one-year high, and above the ${D50}. It buys only from these.${alone()?'':' <a href="#f-moved">Who came into the strongest 50, and who left</a>.'}`)+(w?'':MIXED())};
function fbar(){
  const set=new Set(KS.filter(has).map(k=>K[k].g));
  $('#fa').innerHTML=G.map(g=>`<button type="button" role="tab" id="fa-${g.id}" aria-selected="${g.id===S.group}" aria-controls="fb" tabindex="${g.id===S.group?0:-1}" data-tab="${g.id}">${g.t}${g.id!=='ready'&&set.has(g.id)?'<i class="set"></i><span class="vh">, set</span>':''}</button>`).join('');
  zone();
}
function zone(){
  const g=G.find(x=>x.id===S.group),note=g.id==='ready'?readyNote():g.n?.();
  $('#fb').className='fb '+g.id;$('#fb').setAttribute('aria-labelledby','fa-'+g.id);
  $('#fb').innerHTML=`<div class="grp">${groupB(g)}</div>${g.id==='ready'&&S.f.mine?pasteBox():''}${note?`<p class="fine">${note}</p>`:''}`;
}
const pasteBox=()=>`<form class="paste" data-paste><label class="vh" for="pst">Paste symbols or names</label><input id="pst" type="text" autocomplete="off" placeholder="Symbols, with commas between"><button class="tx" type="submit">Add</button></form>`;
/* the wishes that are set, each with a cross; without one, what the order means: then the note of the sorted head only says the order (`headNote`) */
let ABOVE=false;
const headNote=k=>`<b>${C[k].h}.</b> ${ABOVE&&k===S.sort&&!(S.w&&k==='place')?`Now ${orderWords()}. Press again to turn it round. What it counts stands above the table.`:C[k].x()}`;
function chosen(){
  const ks=KS.filter(has),ph=phone.matches,rw=READY();
  ABOVE=!ks.length&&!ph;
  $('#chosen').innerHTML=ks.length?`<button type="button" class="tx" data-do="clear">Clear</button>`+ks.map(k=>`<button type="button" class="wc" data-drop="${k}" aria-label="Drop: ${K[k].c(S.f[k])}">${K[k].c(S.f[k])}<svg class="ic"><use href="#i-x"/></svg></button>`).join('')
    :ph?readyB(rw[0],0,1)+readyB(rw[1],1,1)+`<button type="button" class="ch all" data-sheet="ready">Ready choices</button>`:`<p class="fine">${C[S.sort].x()}${S.sort==='place'&&!S.w?' <a href="#f-made">How it is made</a>':''}</p>`;
  $('#fcount').textContent=ks.length?ks.length:'';$('#openf').setAttribute('aria-label',ks.length?`Filters, ${ks.length} set`:'Filters');
}
/* ---------- the table ---------- */
/* the place of a month ago stands small under the place wherever it has no column of its own */
let UNDER=false;
const why=(t,x)=>`<small class="why"${x?` title="${x}"`:''}>${t}</small>`;
const div=(v,mx)=>`<i class="dv${v<0?' l':''}${Math.abs(v)>mx?' cut':''}" style="--v:${(Math.min(Math.abs(v)/mx,1)*50).toFixed(1)}%"></i>`;
/* on the phone and the tablet the bar stands under its figure */
const stacked=()=>!barQ.matches,duo=(bar,fig)=>stacked()?fig+bar:bar+fig;
const CELL={
  place:r=>`<b>${r.place}</b>`+(UNDER?`<small class="then">${r.before??'new'}</small>`:'')/* the head names the day once, over the small figures */,
  before:r=>(r.before??NA)+(S.sort==='before'&&!S.w&&r.gain!=null?`<small class="then">${r.gain>0?'up '+nk(r.gain):r.gain<0?'down '+nk(-r.gain):'no change'}</small>`:''),p1:r=>r.before??NA,p3:r=>r.p3??NA,sec:r=>r.sec,size:r=>r.i5===5?'Outside 750':r.size,value:r=>r.value==null?NA:nk(r.value),
  below:r=>r.below==null?why('too young'):duo(`<i class="hb" style="--a:${Math.min(100,-r.below/50*100).toFixed(1)}%"></i>`,`<span class="fg">${r.below>-.05?'at high':MI+d1(r.below)}</span>`),
  profit:r=>r.profit==null?r.profit_why?why(r.profit_why):NA:pm(r.profit),
  share:r=>r.share==null?r.share_why||r.profit_why?why(r.share_why||r.profit_why):NA:pm(r.share),
  sales:r=>pm(r.sales),
  keeps:r=>r.keeps==null?r.kf!=null?why(r.tiny?'hardly any sales':r.kf<0?'loss above sales':'above its sales'):r.lender||r.sec==='Finance'?why('finance'):NA:`${r.keeps<0?MI:''}${d1(r.keeps)}${r.keeps_before!=null?`<small class="was">was ${r.keeps_before<0?MI:''}${d1(r.keeps_before)}</small>`:''}`,
  times:r=>r.times==null?r.times_why?why(r.times_why==='oneoff'?'one-off':r.times_why==='loss'?'loss':/^fewer|missing$/.test(r.times_why)?'too few results':/^not clear/.test(r.times_why)?'not clear':'split off'):NA:tms(r.times),
  traded:r=>inLakh(r.traded)?lakh(r.traded):amt(r.traded),close:r=>price(r.close)+(r.pday?`<small class="then">of ${day(r.pday)}</small>`:''),pp:r=>r.pp==null?why(r.below==null?'too young':'no place'):`<b>${r.pp}</b>`,
  d50:r=>r.d50<0?`<u>${pm(r.d50)}</u>`:pm(r.d50),d200:r=>r.d200==null?why('too young'):r.d200<0?`<u>${pm(r.d200)}</u>`:pm(r.d200),dd:r=>r.dd==null?NA:MI+d1(r.dd),
  room:r=>!r.held?'':r.room<0?'<b class="past">past it</b>':duo(`<i class="rb" style="--a:${Math.min(100,r.room/RULE.high*100).toFixed(1)}%"></i>`,`<b>${d1(r.room)}</b>`),
  mix:r=>`<b>${r.mix??NA}</b>`
};
[1,3,6,12].forEach(m=>CELL['c'+m]=r=>S.cols==='ret'?(r['c'+m]==null?why('too young'):duo(div(r['c'+m],RETMAX['c'+m]),`<span class="fg">${pm(r['c'+m])}</span>`)):r['c'+m]==null?why('too young'):pm(r['c'+m]));
/* a share outside the 750 takes the list along: its own page leads on, and back, to that list */
const HREF=s=>`stock?stock=${encodeURIComponent(s)}${S.list==='tm'||BASE.get(s)?.full?'':'&list='+listWord(S.list)}`;
const cost1=r=>`<span class="pr"><i class="sp">·</i> ${R$}${price(r.close)}${r.pday?' of '+day(r.pday):''}</span>`;
const sub=r=>{const nw=KEPT?.fresh.has(r.s)&&KEPT.show?'<span class="newtag">new</span> ':'',a=[];if(!wideQ.matches&&!r.stuck)return`<span class="sl">${nw}${ours(r)?'<i class="dk y"></i><span class="vh">in the portfolio, </span>':''}<span class="se">${r.sec}</span>${cost1(r)}</span>`;
  if(r.stuck)a.push(`could hardly be sold on ${longDay(M.asof)}`);if(ours(r))a.push('<span class="onl"><i class="dk y"></i>In the portfolio</span>');return nw+a.join(' <i class="sp">·</i> ')+(wideQ.matches?'':cost1(r))};
const flag=r=>r.marks.length?`<button type="button" class="fl" tabindex="-1" data-flag="${r.s}" aria-label="${r.n}: read one of its figures with care. ${r.marks.map(m=>m.replace(/\d{4}-\d\d-\d\d/g,toDay)).join('; ')}"><svg class="ic"><use href="#i-flag"/></svg></button>`:'';
function row(r,cs){const op=S.open===r.s;return`<tr class="r${op?' op':''}${r.stuck?' stuck':''}${mine.has(r.s)?' my':''}" role="row" data-s="${r.s}" tabindex="-1" aria-expanded="${op}" aria-label="${r.n}, ${ord(r.place)}${ours(r)?', in the portfolio':''}"><th scope="row" role="rowheader"><span class="nm${/\S{14}/.test(r.n)?' lw':''}"><a href="${HREF(r.s)}" tabindex="-1" data-go="${r.s}">${mine.has(r.s)?'<span class="vh">you hold it, </span>':''}<span>${r.marks.length?r.n.replace(/\S+$/,'<span class="lwd">$&</span>')/* the flag keeps to the last word */:r.n}</span></a>${flag(r)}${(b=>b?`<small>${b}</small>`:'')(sub(r))}</span></th>${cs.map(k=>`<td role="gridcell" class="k-${k}${C[k].left?' lf':''}${k===S.sort?' by':''}">${CELL[k](r)}</td>`).join('')}</tr>`+(op?cardRow(r,cs.length+1):'')}
const lineRow=(n,t)=>`<tr class="ln-row"><td colspan="${n}"><p>${t}</p></td></tr>`;
/* the two marked rows of the rule, only in the order of place with no other wish set */
function marksAt(){
  if(wished()||S.sort!=='place'||S.dir<0||alone())return{};const a=L.by.get([...L.buys][RULE.buy-1]),b=L.rows.filter(r=>r.pp!=null).sort((x,y)=>x.pp-y.pp)[RULE.keep-1],o={};
  if(a){const no=a.place-RULE.buy;o[a.s]=`<b>The rule buys from the top down.</b> Most months it stops here; where a sector is full (${FULL} of ${RULE.places} shares) it goes further down. `+(no?`Above this line stand the ${RULE.buy} strongest that pass the rule’s filters; the other ${no} ${pl(no,'fails','fail')} and ${pl(no,'is','are')} passed over.`:`These are the ${RULE.buy} strongest that pass the rule’s filters.`)}
  if(b)o[b.s]=`<b>Below this row a share of the portfolio is sold;</b> above it too, if it is more than ${RULE.high}% below its high, or below its ${D200}.`;
  return o;
}
function head(cs){
  UNDER=!alone()&&!cs.includes('before')&&!cs.includes('p1');
  $('#tb').classList.toggle('st',stacked());
  const w=wideQ.matches,thin=phone.matches&&n380.matches&&S.cols!=='grow'&&cs.includes('profit'),nameW=phone.matches?(thin?n350.matches?38:38:S.cols==='ret'?n350.matches?37:36:cs.includes('place')?n350.matches&&!/^(value|close)$/.test(S.sort)?39:n350.matches?41:40:43):w?S.cols==='over'&&roomQ.matches?20:21:S.cols==='rule'?26:28,rest=100-nameW,wt={before:1.25,value:1.1,sec:1.5,size:1.05,place:1.25,below:1.4,c6:.85,room:1.6,profit:1.55,share:1.25,sales:1.25,times:1.3,traded:1.15,keeps:1.2,pp:1.55,p1:1.15,p3:1.2,d50:1.2,d200:1.25,dd:1.15,close:S.sort==='close'?1.18:1.02},W=cs.map(k=>phone.matches?(S.cols==='grow'?{profit:1.22,sales:S.sort==='sales'?1.04:.94,times:1.1,value:1.22}[k]||1:S.cols==='ret'?/* beside the row's arrow: the last column has less room for its figure */{c12:1.3}[k]||1:cs.includes('place')?{place:n350.matches?1.1:1.36,profit:n380.matches?1.24:1.16,times:1.1,below:n350.matches?1:.92,c6:n350.matches?1.15:.9,sales:k===S.sort?1.1:.94,value:n350.matches?1.42:1.36,close:1.26}[k]||1:1):(w?S.cols==='over'?roomQ.matches?{close:S.sort==='close'?1.05:.9,place:.76,before:1.04,sec:1.62,size:1.2,below:1.3,c6:.8,profit:1.45,times:1.42}:{close:S.sort==='close'?1.3:.98,place:.76,before:1.14,sec:1.55,size:1.12,below:1.3,times:1.34,profit:1.2,c6:.86,value:1.32,sales:1.42}:{place:1.05,profit:1.45,times:1.5}:{c6:1.05,d200:1.35,profit:1.3,...(barQ.matches?{}:{place:1.45,value:1.5})})[k]||wt[k]||1),sum=W.reduce((a,b)=>a+b,0);
  $('#cg').innerHTML=`<col style="inline-size:${nameW}%">`+W.map(v=>`<col style="inline-size:${(v/sum*rest).toFixed(2)}%">`).join('');
  const n5=S.cols==='ret'?`<tr class="n5" role="row"><th scope="row" role="rowheader"><span><i class="dk m sq"></i>${phone.matches?'<span>The market<small>Nifty Total Market</small></span>':'Nifty Total Market'}</span></th>${cs.map(k=>`<td role="gridcell">${/^c\d/.test(k)?duo(M.ix[k.slice(1)]==null?'':`<i class="dv mk" style="--m:${(50+Math.max(-1,Math.min(1,M.ix[k.slice(1)]/RETMAX[k]))*50).toFixed(1)}%"></i>`,`<span class="fg">${pm(M.ix[k.slice(1)])}</span>`):''}</td>`).join('')}</tr>`:'';
  $('#th').innerHTML=`<tr role="row"><th scope="col" role="columnheader" class="cnt"><b>${nk(FIT.length)}</b> ${wished()?'of '+nk(L.N):pl(FIT.length,'share','shares')}${!wideQ.matches&&oursL()?'<small><i class="dk y"></i>in the portfolio</small>':''}<small class="ways${phone.matches&&n380.matches&&(cs.includes('place')||S.cols==='ret')?' one':''}">${touch?'Touch':'Click'} a name for its page<span>,${phone.matches?'<br>':' '}a row for more${wideQ.matches?' on it here':''}</span></small></th>${cs.map(k=>{const c=C[k],on=k===S.sort;return`<th scope="col" role="columnheader" class="${c.left?'lf':''}${on?' by':''}" aria-sort="${on?(S.dir>0?'ascending':'descending'):'none'}"><button type="button" data-sort="${k}"><span>${on?`<i class="ar${S.dir<0?' d':''}"></i>`:''}${!wideQ.matches&&c.p||c.h}</span>${UNDER&&k==='place'?`<small class="mkw">of ${nk(L.N)}</small>`:''}<small>${(!wideQ.matches||!roomQ.matches&&S.cols==='over'&&k==='profit')&&c.q||c.u()}</small>${stacked()&&k==='below'?`<small class="mkw">tick: −${RULE.high}%</small>`:!wideQ.matches&&k==='pp'?`<small class="mkw">of ${placesN()}</small>`:''}</button></th>`}).join('')}</tr>${n5}`;
  if(n5)$('#th').style.setProperty('--hh',$('#th tr').getBoundingClientRect().height-1+'px');
}
function table(){
  /* who stands on a row stays on it when the rows are drawn anew (its figures came later): the next Tab went to the first row, pages above */const on=document.activeElement?.closest?.('#bd tr')&&(document.activeElement.closest('#bd tr.r')?.dataset.s||S.open);
  const cs=cols(),mk=marksAt(),n=FIT.length,show=Math.min(n,S.shown);head(cs);
  $('#bd').innerHTML=n?FIT.slice(0,show).map(r=>row(r,cs)+(mk[r.s]?lineRow(cs.length+1,mk[r.s]):'')).join(''):`<tr class="none"><td colspan="${cs.length+1}">${nothing()}</td></tr>`;
  roving();if(on&&$(`#bd tr.r[data-s="${CSS.escape(on)}"]`)){roving(on);refocus($('#bd'),`tr.r[data-s="${CSS.escape(on)}"]`)}after(n,show);
}
const roving=s=>{const a=$$('#bd tr.r');a.forEach(t=>t.tabIndex=-1);const t=(s&&a.find(x=>x.dataset.s===s))||a[0];if(t)t.tabIndex=0};
function after(n,show){
  $('#after').innerHTML=(n?`<p class="fine">${show<n?`${nk(show)} of ${nk(n)} shown.`:n>10?`All ${nk(n)} shown.`:''}</p>`:'')+`<div class="morebtn">${show<n?`<button type="button" class="btn" data-more="50">50 more</button><button type="button" class="btn" data-more="all">All ${nk(n)}</button>`:''}</div><div class="acts ph"><button class="tx" type="button" data-do="keep">Keep this choice</button><button class="tx" type="button" data-do="file">Save as a file</button><button class="tx" type="button" data-do="link">Copy the link<span class="vh">: it opens this choice, at the newest prices</span></button></div>`;
}
/* nothing fits: which wish to drop, and how many come back */
function nothing(){
  const a=KS.filter(has).map(k=>{const f={...S.f};delete f[k];return[k,L.rows.filter(r=>fits(r,f)).length]}).sort((x,y)=>y[1]-x[1]);
  const some=a.filter(x=>x[1]),f=S.f.mine&&!mine.size;
  return`<div class="nofit"><h3>${f?'You have ticked no share yet.':'Nothing fits this choice.'}</h3><p class="say">${f?'Open a row and tick “I hold it”, or <button type="button" class="tx in" data-g="ready">paste your symbols</button>. They are kept in this browser and sent nowhere.':some.length?'Drop one part of it, and so many come back:':'No single part brings one back. Clear the choice and start again.'}</p><div class="chs">${(f?[]:some).map(([k,n])=>`<button type="button" class="ch" data-drop="${k}">without “${K[k].c(S.f[k])}”${BESIDE}${nk(n)}</small></button>`).join('')}<button type="button" class="ch" data-do="clear">Clear all${BESIDE}${nk(L.N)}</small></button></div></div>`;
}
/* ---------- the card of a row ---------- */
const SIG=M.signs,hiP=r=>r.hi;
function yearPic(r,w,h){
  const yg=r.below==null;if(!r.sp||yg&&!r.top)return'';const hi=yg?r.top:hiP(r),lo=hi*r.lo/100,v=[...r.sp].map(c=>c===' '?null:lo+(hi-lo)*SIG.indexOf(c)/(SIG.length-1)),n=v.length,t=20,b=h-22,line=hi*(1-RULE.high/100),avg=Math.min(r.e50,r.e200),L0=ours(r)?Math.max(line,avg):line,hd=yg?r.tdate:r.hdate,mn=yg?lo:Math.min(lo,L0),x=i=>2+i/(n-1)*(w-58),y=p=>b-(p-mn)/(hi-mn)*(b-t);
  const pts=v.map((p,i)=>p==null?null:[x(i),y(p)]).filter(Boolean),c=ours(r)?'yours':'mkt',ih=v.indexOf(Math.max(...v.filter(q=>q!=null))),yl=y(L0),e=pts.at(-1),near=!yg&&Math.abs(e[1]-yl)<17;
  let s=`<path d="M${pts[0][0].toFixed(1)} ${b}L${pts.map(p=>p[0].toFixed(1)+' '+p[1].toFixed(1)).join('L')}L${e[0].toFixed(1)} ${b}Z" class="ar-${c}"/>`+(yg?'':H(0,w-60,yl,'rule'))+trace(pts,c+' yr');
  s+=(yg?'':T(w-52,near?(e[1]<yl?yl+13:yl-5):yl+4.5,rupee(L0),'','start')+freeText(pts,yl,w-60,t,b,ours(r)?'below it the rule sells':`${RULE.high}% under the high`))+T(w-52,near?(e[1]<yl?e[1]-3:e[1]+12):Math.max(12,Math.min(b,e[1]+5)),rupee(r.close),'n','start');
  s+=dot(e[0],e[1],ours(r)?'var(--yours)':'var(--mkt)',5);if(ih<n-4)s+=`<circle cx="${x(ih).toFixed(1)}" cy="${y(hi).toFixed(1)}" r="3" class="hp"/>`+T(Math.max(0,Math.min(x(ih),w-150)),12,`${yg?'highest':'high'} ${rupee(hi)}, ${day(hd)}`,'',x(ih)<70?'start':'middle');
  s+=T(0,h-4,day(M.year,{y:1}))+T(w-58,h-4,day(M.asof,{y:1}),'','end');
  return`<svg viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" role="img" aria-label="${r.n}, closing prices ${yg?'since it was listed':'of one year'}: ${rupee(r.close)} on ${longDay(M.asof)}, highest ${rupee(hi)} on ${longDay(hd)}">${s}</svg>`;
}
/* the words of the line stand where the price does not run through them */
function freeText(P,yl,x1,t,b,s){const wd=s.length*6.9,c=[[0,yl+15],[0,yl-6],[x1-wd,yl+15],[x1-wd,yl-6],[(x1-wd)/2,yl+15],[(x1-wd)/2,yl-6]].filter(q=>q[1]>t&&q[1]<b+2).map(q=>[P.filter(p=>p[0]>q[0]-4&&p[0]<q[0]+wd+4&&p[1]>q[1]-14&&p[1]<q[1]+5).length,q]).sort((a,z)=>a[0]-z[0])[0];return c?T(c[1][0],c[1][1],s,'','start',`style="${HALO(3)}"`):''}
/* a share on the list keeps its place after it stops passing: so there are more places than shares that pass */
const keepN=()=>L.rows.filter(q=>q.sitepp!=null&&!q.passes).length,ofPass=()=>{const n=L.rows.filter(q=>q.sitepp!=null).length,k=keepN();return`of ${n}`+(k?`: ${n-k} pass, ${k} more of the portfolio keep a place`:'')};
/* the profit as filed, where it tells the other way round than the one without other income */
const filedSay=r=>{const a=r.np1,b=r.np0,c=v=>R$+amt(Math.abs(v))+' Cr';return a==null?'':a>0&&b>0?`; as filed ${pmp((a/b-1)*100)}, ${c(a)} after ${c(b)}`:a<=0?`; as filed a loss of ${c(a)}${b>0?' after '+c(b):''}`:`; as filed ${c(a)} after a loss of ${c(b)}`};
/* whose figure it is: results of the whole group, or of the company alone; an amount a share under one rupee in paise; what was kept or lost of ₹100 sold */
const WHO=r=>r.grp?'the whole group':'the company',/* its group files accounts too: said at its profit and its price to profit (S461) */WHOSE=r=>r.alone?'the company alone, without its group':WHO(r),paise=v=>Math.abs(v)<1?`${Math.round(v*100)} paise`:`${R$}${v.toFixed(2)}`,keepW=v=>v<0?`lost ${R$}${d1(-v)} on each ${R$}100 sold`:`kept ${R$}${d1(v)} of ${R$}100 sold`;
const keepSay=(v,tiny,x)=>Math.abs(v)<=100?(v<0?MI:'')+d1(v):tiny?'hardly any sales, so not counted':v<0?'a loss larger than its sales':'more than it sold';
const two=(m,a,n,b)=>`<span class="m1"><i>${SP[m]}</i> ${pmp(a)}</span> <span class="m1"><i>${SP[n]}</i> ${pmp(b)}</span>`;
/* the profit of the group and that of a share stand side by side, on two columns and on four: where the fact on the rule is not told, one stands before them less */
const PAIR=([a,b,c,d])=>alone()?[a,b,c,d]:[b,c,a,d];
function facts(r){
  const D=(t,v,s)=>`<div><dt>${t}</dt><dd><b>${v}</b>${s?`<small>${s}</small>`:''}</dd></div>`,yg=r.below==null,out=r.fails.length?r.fails.map(f=>f==='high'?`${bl(r)}% below its high`:`${pc(r.d50)}% under its ${D50}`).join(', '):'',UNREAD='not read',upTo='could not be read just now';
  /* eight quarters, each against the one a year before it, without other income, a lender's as filed; a smaller loss is not growth. The quietest month: the lowest middle day of 20 sessions in a row */
  const Q8=!r.full?'':r.q8==null?'. Earned more than a year before: too few quarters to count':`. Earned more than a year before in ${r.q8===8?'all':r.q8||'none'} of the last 8 quarters. The middle company: ${M.mid8}`,YR=r.quiet1?'since it was listed':'of the year',QM=r.quiet==null?'':r.quiet===0?`in its quietest month ${YR} none on most days`:r.quiet>=r.traded*.995?`its quietest month ${YR} is this one`:`in its quietest month ${YR} ${crores(r.quiet)}`;
  return[
   D('Place',`${ord(r.place)} of ${nk(L.N)}`,S.w?`your own order; the site’s: ${ord(r.site)}`:`${r.before?'1M ago '+ord(r.before):'new'}${r.p3?`, 3M ago ${ord(r.p3)}`:''}; score ${r.score<0?MI:''}${Math.abs(r.score).toFixed(2)}, the highest ${Math.max(...L.rows.map(q=>q.score)).toFixed(2)}`),
   ...(alone()?[]:[yg?D('Among those the rule counts','no place yet','no one-year high yet'):D('Among those the rule counts',r.sitepp!=null?ord(r.sitepp):r.held?'no place now':'no place',r.held&&r.sitepp==null?over20(r)?`more than ${RULE.high}% below its high`:`below its ${D200}`:out?(r.sitepp!=null?'counted because it is in the portfolio; '+out:out):ofPass())]),
   D('Price',r.stuck?exact(r.close)+', stuck':exact(r.close),`the whole company: ${crore(r.value)}`),
   D('From its one-year high',yg?'none yet':r.below>-.05?'at it':MI+bl(r)+'%',yg?`it needs ${M.need} trading days, about half a year; it has ${r.sess}`:`${rupee(hiP(r))} on ${day(r.hdate,{y:1})}`),
   D('Change',two(1,r.c1,3,r.c3),`Nifty Total Market: <bdi>${two(1,M.ix[1],3,M.ix[3])}</bdi>`),
   D('Longer change',r.c6==null&&r.c12==null?'none yet':two(6,r.c6,12,r.c12),r.c12==null?`less than a year of prices${r.c6==null?`: ${r.sess} closes`:''}`:`Nifty Total Market: <bdi>${two(6,M.ix[6],12,M.ix[12])}</bdi>`),
   D('Deepest fall, 1Y',r.dd==null?NA:MI+d1(r.dd)+'%',r.day==null?'too young for an ordinary day':`on an ordinary day it moves ${r.day.toFixed(1)}%`),
   D('Traded a day',r.traded==null?NA:crores(r.traded),r.stuck?`on ${day(M.asof)}: ${r.last==null?NA:crores(r.last)}${QM?'; '+QM:''}`:r.busy?`${QM}${QM?'; ':''}1.5 times as many shares as on an average day, on ${day(M.asof)}`:`${QM}${QM?'; ':''}middle day of 20 trading days`),
   ...PAIR(PART?[['Sales'],['Profit'],['Profit a share'],['Price to profit']].map(([t])=>D(t,UNREAD,upTo)):[
   D('Sales',pmp(r.sales),`${r.alone&&r.profit==null&&!r.profit_why?WHOSE(r)+', ':''/* where its profit does not say so */}${M.q} against ${M.q0}`),
   D('Profit',r.profit==null?(r.profit_why||NA):pmp(r.profit),r.profit==null&&!r.profit_why?'a loss, no result or too small a profit in one of the two years'+Q8:`${r.profit_why==='too small'?`for a per cent: a year before it earned under ${R$}30 Cr, which we have in whole crores only; `:''}${WHOSE(r)}, ${M.q} against ${M.q0}, ${r.lender?'as filed':'without other income'}${r.profit_why==='not compared'?': in one of them or both its tax was under 0 or over 60 of 100, so that profit cannot be told':''}${r.bore?`; as filed it lost ${R$}${amt(-r.bore[0])} Cr. Outside owners bore that loss: each share earned ${paise(r.bore[1])}`:filedSay(r)}${Q8}`),
   D('Profit a share',r.share==null?(r.full?r.share_why||r.profit_why||NA:NA):pmp(r.share),!r.full?'counted for the 750 only':`${r.share_why==='not comparable'?'its shares changed before it was listed. ':r.share_why==='not compared'?'the same tax. ':`${M.q} against ${M.q0}${r.lender||r.share_why?', as filed':', without other income'}${r.bore?`: ${paise(r.bore[2])} after ${paise(r.bore[3]).replace(' paise','')}`:''}. `}`+(r.kf==null?r.lender||r.sec==='Finance'?'What it keeps of its sales is not counted for finance.':'':Math.abs(r.kf)>100?`What ${WHO(r)} kept of ${R$}100 sold: ${keepSay(r.kf,r.tiny)}.`:`Over four quarters ${WHO(r)} ${keepW(r.kf)}, other income counted${r.kf0==null?'':(t0=>`; a year before ${r.kbx==null?t0:Math.abs(r.kf0)>100?t0+', by a one-time gain':`${r.kbx<0?'a loss':r.kbx>=9.95?Math.round(r.kbx):d1(r.kbx)}, with a one-time gain ${t0}`}`)(Math.abs(r.kf0)>100?keepSay(r.kf0):(r.kf0<0)===(r.kf<0)?d1(Math.abs(r.kf0)):`it ${r.kf0<0?'lost':'kept'} ${R$}${d1(Math.abs(r.kf0))}`)}`)),
   D('Price to profit',r.tf==null?NA:tms(r.tf),(r.alone&&(r.tf!=null||r.times_why==='loss')?'of the company alone; ':'')+(r.tf==null?(r.times_why?{loss:'a loss over four quarters'+(r.times_wo?`, as filed; without other income not clear: ${r.times_wo}`:'')}[r.times_why]||low(r.times_why).replace(/ on (\d{4}-\d\d-\d\d)/,(m,d)=>' on '+day(d,{y:1})):r.full?'':'counted for the 750 only'):r.times_kind==='lender'?'as filed: a lender’s fees are its business':r.times_kind?'as filed: its investments are its business':r.loss_without_other?'one-off: as filed, other income counted; without it a loss':`${r.other>=25?`as filed. ${r.other}% of this profit is other income${r.other_was?', '+r.other_was:''}`:'as filed, other income counted'}; ${r.timesx!=null?`<b>${tms(r.timesx)}</b> without it, as on its own page`:`without it not clear: ${r.times_wo}`}`)+(r.tq&&r.tq!==M.quarter?`. Its four quarters end on ${toDay(r.tq)}`:''))])].join('');
}
/* the line it is past at these closes, in words: any one of the three sells a share the rule holds */
const pastLine=r=>r.below==null?'':over20(r)?`${bl(r)}% below its one-year high, more than ${RULE.high}%`:r.close<Math.min(r.e50,r.e200)?`below its ${D200}`:r.sitepp!=null&&r.sitepp>RULE.keep?`${ord(r.sitepp)} of those the rule counts, past the ${RULE.keep}th`:'';
/* so many places would be free at these closes: the shares of the list that are past a line */
const freeN=()=>L.rows.filter(q=>q.held&&(q.past||q.sitepp>RULE.keep)).length+RULE.buy-L.rows.filter(q=>q.held).length;
/* where a share stands with the rule, by its own rules: two before it buys, three that sell. The first words, then the reason */
function stand(r){
  if(r.below==null)return['No one-year high yet',`it needs ${M.need} trading days, about half a year; ${r.n} has ${r.sess}. Until then the rule does not buy it.`];
  const p=r.sitepp,u=`${pc(r.d50)}% under its ${D50}`,keeps=r.close<r.e200&&r.close>=r.e50?` It is below its ${D200}, but above its ${D50}: that keeps it.`:'',past=pastLine(r),of=p!=null?`${ord(p)} of the ${placesN()} the rule counts`:'';
  if(NOBOOK(L.k))return past?['The rule would not hold it',`it stands ${past}.`]:r.passes?['It passes the rule’s filters',`it is ${of}. Whether it is in the portfolio cannot be read now.`]:['The rule would not buy it now',`it stands ${u}. Whether it is in the portfolio cannot be read now.`];
  if(r.held)return past?['In the portfolio. At these closes the rule would sell it',`it stands ${past}.`]:r.passes?['In the portfolio. At these closes the rule would keep it',keeps?`it is ${of}.`+keeps:`it is ${of}, and past none of the three selling limits.`]:['In the portfolio. At these closes the rule would keep it, but not buy it',`it stands ${u}.`];
  if(past)return['The rule would not hold it',`it stands ${past}.`];
  if(L.buys.has(r.s))return['The rule may buy it',`it is ${of}, so among the ${RULE.buy} it buys from, and not in the portfolio of ${{tm:'Total Market',n1000:'the Nifty 1000',n500:'the Nifty 500',small:'the smaller companies'}[L.k]} yet. At these closes ${(n=>n?`${num(n)} ${pl(n,'place is','places are')} free, filled from the strongest down`:'no place is free')(freeN())}.`];
  if(r.passes)return['The rule would keep it, but would not buy it now',`it is ${of}, and the rule buys from the top down: most months it stops at ${ord(RULE.buy)}.`];
  return['The rule would not buy it now',`it stands ${u}.`];
}
function rules(r){
  if(r.below==null)return`<p class="fine">The rule’s lines are not worked out for it yet: it has ${r.sess} closes, the one-year high needs ${M.need}.</p>`;
  const c=r.close,a5=r.e50,a2=r.e200,l20=hiP(r)*(1-RULE.high/100),la=Math.min(a5,a2),f=v=>(1-v/c)*100,hi=l20>=la;
  const P=(k,t,v)=>`<li class="${k?'':'fails'}"><span>${t.replace(/\d+-day average,?/g,'<bdi>$&</bdi>')}</span><b>${v}</b></li>`,nr=Math.max(l20,la),sell=(t,l,end)=>{const x=f(l),m=Math.abs(x)<.05?x:l===nr?r.room:x;return[t+(end?`: ${rupee(l)}, ${end}`:`, ${rupee(l)}`),m<0?`past it; a rise of ${pc(m)}% brings it back`:`${pc(m)}% before it sells${r.held&&m<RULE.near?', close':''}`,m>=0]};
  const s1=sell(`More than ${RULE.high}% under its high`,l20),/* below the longer average it stays as long as it is above the shorter one: where the shorter one is lower, both have to be passed */s2=a5<a2?sell(`Below both averages, ${RN.buy} and ${RN.keep} days`,la,'the lower one'):sell(`Below its ${D200}`,la),p=r.sitepp,s3=[`Past ${RULE.keep}th of those the rule counts`,p==null?'it has no place':p>RULE.keep?`${ord(p)}: past it by ${p-RULE.keep}`:p===RULE.keep?`${ord(p)}: the last that stays`:`${ord(p)}: ${RULE.keep-p} ${pl(RULE.keep-p,'place','places')} away`,p!=null&&p<=RULE.keep];
  const lines=[s1,s2];if(!hi)lines.reverse();lines.push(s3);
  return`<div class="ru"><h4>Both must hold before the rule buys</h4><ul>${P(in20(r),`Within ${RULE.high}% of its one-year high`,r.below>-.05?'passes: at it':`${in20(r)?'passes':'out'}: ${bl(r)}% below it`)}${P(!under50(r),`Above its ${D50}, ${rupee(a5)}`,!under50(r)?`passes: ${pc(r.d50)}% above`:`out: ${pc(r.d50)}% under its ${D50}`)}</ul></div>
   <div class="ru"><h4>${r.held?`Any one of these ${CHK?'on '+CHK:'at its next check'}, and the rule sells`:'Any one of these sells a share the rule holds'}</h4><ul>${lines.map(x=>P(x[2],x[0],x[1])).join('')}</ul></div>`;
}
const markSay=(m,was)=>{const n=/^(\d+)%/.exec(m)?.[1];
  return/^last close/.test(m)?`It has no close of ${longDay(M.asof)}. Its last one is of ${day(m.slice(-10),{y:1})}: its price, its place and every change here are of that day.`:/closes are missing/.test(m)?'More than one close in ten of the last 12 months is missing: its changes, its averages and its place rest on fewer prices.':/one quarter/.test(m)?'One quarter made over half of the year’s profit, so its price to profit says little.':/more shares/.test(m)?`Its results count ${n}% more shares than a year ago: each share’s part of the profit grew less than the profit.`:/is other income/.test(m)?(+n>=100?`Other income (interest, investments, one-off gains) was ${n}% of the year’s profit: more than all of it.`:`${n}% of the year’s profit is other income${was?', '+was:': interest, investments, one-off gains'}.`):/^a loss/.test(m)?'A loss over the last four quarters, so it has no price to profit.':/made a loss$/.test(m)?'Without other income it made a loss over four quarters.':/are not clear$/.test(m)?`${/^its/.test(m)?'Its':'Without other income its'} price to profit is not clear: many new shares came within the year, or its newest split is not here yet.`:/^fewer/.test(m)?'Fewer than four quarters filed in a row, so it has no price to profit yet.':/^place from/.test(m)?`Its place comes from ${m.match(/\d/)[0]} of 5 periods: it is too young for the rest.`:/^listed here/.test(m)?`Listed on this exchange on ${day(m.slice(-10),{y:1})} and traded elsewhere before: its figures of one year reach back to those prices.`:/^listed/.test(m)?`Listed on ${day(m.slice(-10),{y:1})}: its figures of one year count from then.`:/^small part/.test(m)?'A small part of the company, under a tenth of its price, was split off within the last four quarters: its older quarters still count that part.':/^part split/.test(m)?'A part of the company was split off within the last four quarters: profit and price do not match yet.':/large dividend/.test(m)?`It paid a very large dividend on ${longDay(m.slice(-10))}. Its place, its changes and its one-year high still count the fall of that day; the highest close ever leaves it out.`:/delivered/.test(m)?'For delivery only: bought shares must be taken, no sale on the same day.':cap(m)+'.'};
/* how often it closed at a new high of its year, and the highest close ever: where our closes cannot settle that, words and no day */
const everLine=r=>{const w=r.evw,y=r.nh3==null?`counted once it has ${M.need} closes; it has ${r.sess}`:!r.nh3?'none in the last three months':`${r.nh1||'none'} in the last month, ${r.nh3} in three`;
  return`New one-year highs: ${y}. Highest ever: ${w==='day'?'not certain, as our records do not agree on it.':w==='step'?`<b>${rupee(r.ev)}</b> on ${longDay(r.evd)}\u00a0${r.evd.slice(0,4)}, by our own measure of a part split off, a rights issue or a large payout since.`:w?`not certain. Our closes of it begin in ${month(w)}, and it may have stood higher before. Since then <b>${rupee(r.ev)}</b> on ${longDay(r.evd)}\u00a0${r.evd.slice(0,4)}.`:`<b>${rupee(r.ev)}</b> on ${longDay(r.evd)}\u00a0${r.evd.slice(0,4)}.`}`};
const month=m=>`${MON[+m.slice(5,7)-1]}\u00a0${m.slice(0,4)}`;
function cardRow(r,n){
  if(!filled(r.s)){want([r.s],()=>{if(S.open===r.s&&filled(r.s))table()});return''}
  const ph=phone.matches,hl=r.line==='high',ln=hl?r.hi*(1-RULE.high/100):Math.min(r.e50,r.e200),st=stand(r),last=r.sitepp>RULE.keep,room=ours(r)?`<div class="near"><p class="near1">${r.room>=0?`<i style="--w:${Math.min(1,r.room/RULE.high).toFixed(3)}"></i><u></u><span><b>${pc(r.room)}%</b> before ${last?'its selling limit, but its place sells it':'the rule sells'}</span>`:`<svg class="ic"><use href="#i-care"/></svg><span><b>${pc(r.room)}% past</b> its selling limit: the rule would sell</span>`}</p>
   <p class="roomline">Its selling limit stands at ${rupee(ln)}, ${hl?`${RULE.high}% below its high`:(r.e50<r.e200?`the lower of its two averages, ${RN.buy} and ${RN.keep} days`:`its ${D200}`)}.${r.room>=0&&r.room<RULE.near?' That is close.':''}${r.day==null?'':` An ordinary day is ${r.day.toFixed(1)}%.`}${CHK?` Next check: ${CHK}.`:''} ${r.sitepp==null?'The rule does not count it now.':`Past ${RULE.keep}th of those it counts it sells too; it is ${ord(r.sitepp)}.`}<small>In the portfolio since ${day(r.hsince,{y:1})}.</small></p></div>`:'';
  const w=ph?Math.min(innerWidth-32,560):420,nt=[...(r.stuck?[`Stuck since ${longDay(r.since)} at its lowest allowed price, one price all day.${r.last==null?'':` ${crores(r.last)} changed hands on ${longDay(M.asof)}.`} No one can count on this price.`]:[]),...r.marks.map(m=>markSay(m,r.other_was)),...(r.below20!=null?[`At the same price it would stand ${Math.round(-r.below20)}% below its high in 20 trading days, not ${Math.round(-r.below)}%: the old high leaves the year.`]:[])];
  return`<tr class="card" role="row"><td colspan="${n}" role="gridcell"><div class="cd"><p class="stand">${S.w?`<b>${ord(r.place)} in your own order, ${ord(r.site)} in the site’s.</b> The rule and its portfolio go by the site’s. <button type="button" class="tx in" data-do="site">Back to it</button>`:`<b>${st[0]}:</b> ${st[1]}`}</p><div class="cl"><div class="yp plot">${yearPic(r,w,ph?150:172)}</div><p class="ever">${everLine(r)}</p>${room}${nt.length?`<ul class="nts">${nt.map(t=>`<li>${t}</li>`).join('')}</ul>`:''}<div class="cact"><a class="on-link" href="${HREF(r.s)}" data-go="${r.s}">${r.n}: its own page <svg class="ic"><use href="#i-right"/></svg></a><a class="on-link" href="watchlist">Compare your shares in figures <svg class="ic"><use href="#i-right"/></svg></a><label class="hold"><input type="checkbox" data-hold="${r.s}"${mine.has(r.s)?' checked':''}><span></span>I hold it</label></div></div><dl class="f12">${facts(r)}</dl>${alone()?'':`<div class="r5">${rules(r)}</div>`}<p class="shut"><button type="button" class="tx" data-do="shut">Close</button></p></div></td></tr>`;
}
/* ---------- the phone's sheet: every filter in one place, the live count on its button ---------- */
const ORDERS=['place','gain','below','c1','c6','c12','sales','profit','times','traded'];
function sheet(){
  const n=FIT.length;$('#sh-h').textContent=wished()?`${nk(n)} of ${nk(L.N)} left`:`All ${nk(L.N)} shares`;$('#shgo').textContent=n?`Show ${nk(n)} ${pl(n,'share','shares')}`:'Nothing fits: back';
  $('#shin').innerHTML=G.map(g=>{const note=g.id==='ready'?readyNote():g.n?.();return`<section id="sh-${g.id}"><h3>${g.t}</h3>${groupB(g)}${g.id==='ready'&&S.f.mine?pasteBox():''}${note?`<p class="fine">${note}</p>`:''}</section>`}).join('')+
   `<section id="sh-order"><h3>Order</h3><div class="chs">${ORDERS.filter(k=>!(alone()&&k==='gain')&&!(PART&&/^(sales|profit|times)$/.test(k))&&!(k==='times'&&!L.some)).map(k=>k==='gain'?'before':k).map(k=>`<button type="button" class="ch" aria-pressed="${S.sort===k&&S.dir===C[k].d}" data-sort="${k}" data-first>${cap(C[k].w[0].replace(/ first$/,''))}</button>`).join('')}</div></section>`;
}
const openSheet=g=>{sheet();const d=$('#sheet');if(!d.open){const h=now();stood();write({kind:'sheet',was:keyOf()+'|'+(S.open||''),from:h.kind},1);d.showModal()}const e=$('#sh-'+g);$('#shin').scrollTop=e?e.offsetTop:0};
/* ---------- one small box for every explanation: a column's head, a flag. It lies over the page and moves nothing ---------- */
const POP=$('#pop');let popFor=null;
/* a head's note lies on no row it has just put in order and on no control: it stands over the head where there is a free place, else at the foot of the screen. After a touch it goes by itself */
/* a head's note is told by ear as the words that belong to the head, and by mouse it stays while the pointer is on its way to it or rests on it */
let letGo=0,going=0;
const goes=()=>{clearTimeout(going);if(popFor&&C[popFor])going=setTimeout(()=>{if(popFor&&C[popFor])unpop()},POP.dataset.near==null?1200:350)};
POP.addEventListener('pointerenter',()=>clearTimeout(going));POP.addEventListener('pointerleave',goes);
function pop(at,html,k){clearTimeout(going);undescribe();if(C[k]||k==='order')at.setAttribute('aria-describedby','pop');POP.innerHTML=html;if(!POP.matches(':popover-open'))POP.showPopover();popFor=k;const r=at.getBoundingClientRect(),w=POP.offsetWidth,h=POP.offsetHeight,W=document.documentElement.clientWidth,hd=!!C[k]||k==='order',bar=$('#bar').getBoundingClientRect().bottom,up=r.top-h-8;
  let x=Math.max(8,Math.min(W-w-8,r.left+r.width/2-w/2)),y=hd?innerHeight-h-(barQ.matches?16:72):r.bottom+h+10>innerHeight?up:r.bottom+8;
  if(hd&&up>Math.max(4,bar)){const taken=[...$$('#fb button,#fb input,#fa button,.wishrow button,.wishrow a,.wishrow label,.side button,.side input,.side label,.under1 a')].map(e=>e.getBoundingClientRect()).filter(q=>q.width),free=x=>!taken.some(q=>q.left<x+w+4&&q.right>x-4&&q.top<up+h+2&&q.bottom>up-2);for(let t=x;t>8;t-=16)if(free(t)){x=t;y=up;break}}
  POP.toggleAttribute('data-near',y===up||!hd);
  POP.style.left=x+'px';POP.style.top=y+'px';clearTimeout(letGo);if(hd&&lastTouch)letGo=setTimeout(unpop,6e3)}
const undescribe=()=>$$('[aria-describedby=pop]').forEach(e=>e.removeAttribute('aria-describedby')),unpop=()=>{if(popFor){popFor=null;undescribe();POP.hidePopover()}};
/* ---------- the search: a share, a sector, an industry; and why one has no place here. The rules for names stand in names.js ---------- */
const plain=s=>wordsN(s);
/* the one table of names of the site (names.py): old codes and names too, and why a share has no place here */
let NM=null,HUNT=null;
function theNames(){
  if(NM)return NM;const t=ROWS['~names'];if(!t)return null;const at=k=>t.now[k]?.[2],NO=new Map();
  t.wait.forEach(([k,n,c,d])=>{if(!BASE.has(k))NO.set(k,{n,wait:c,on:d})});t.l.forEach(([k,n])=>{if(!BASE.has(k)&&!NO.has(k))NO.set(k,{n,on:t.new[k]})});t.gone.forEach(([k,n,d])=>{if(!BASE.has(k)&&!NO.has(k))NO.set(k,{n,gone:d})});
  const oc=[...Object.entries(t.oc),...t.two.flatMap(q=>q.into.map(k=>[q.typed,k])),...Object.entries(t.nc).map(([k,c])=>[c,k])].map(([o,k])=>[o,k,t.now[k]?.[0]===o?at(k):t.two.find(q=>q.typed===o)?.date]),on=[...t.on,...t.two.flatMap(q=>q.into.map(k=>[q.name,k]))].map(([n,k])=>[n,k,null]);
  HUNT=hunter([...[...BASE.values()].sort((a,b)=>(b.value||0)-(a.value||0)).map(r=>[r.s,r.n]),...[...NO].map(([k,v])=>[k,v.n])],{nick:t.nick,full:[...t.full,...Object.entries(t.nc).map(([k])=>[t.now[k]?.[1]||t.nc[k],k])],on,oc});
  return NM={NO,nc:t.nc,two:t.two}}
const hunt=t=>theNames()?HUNT(t):[];
/* words people use for a sector */
const SAME={Healthcare:'medicine medicines drug drugs pharma pharmaceutical pharmaceuticals hospital hospitals medical health',Technology:'it software computer computers tech',Automobiles:'auto autos car cars vehicle vehicles automobile',Finance:'bank banks banking nbfc insurance financial loans lender lenders',Property:'real estate realty housing builder builders',Telecom:'telephone mobile phone',Power:'electricity energy',Textiles:'cloth clothes garments textile','Metals and mining':'metal steel mining','Oil and gas':'oil gas petrol','Everyday goods':'fmcg food foods consumer goods','Consumer services':'hotels hotel retail travel',Construction:'infrastructure infra construction',Chemicals:'chemical fertiliser fertilisers fertilizer','Building materials':'cement tiles paints'};
const elsewhere=s=>Object.keys(DATA.lists).filter(k=>k!==S.list).map(k=>[k,DATA.lists[k].find(a=>a[0]===s)]).find(a=>a[1]);
const UNKNOWN='We do not know this name. Try the company’s name or its NSE code.',theDayBefore=d=>new Date(Date.parse(d+'T00:00:00Z')-864e5).toISOString().slice(0,10),wasOf=w=>{if(!w)return'';const d=w.d&&theDayBefore(w.d);return`${w.t==='code'?'had the symbol':'was'} ${w.o}${d?` until ${longDay(d)}\u00a0${d.slice(0,4)}`:''}`};
/* a share without a place: the reason, in full */
const whyNot=k=>{const w=NM.NO.get(k);if(!w)return'';
  if(w.gone)return`not traded now: its last close was that of ${longDay(w.gone)}\u00a0${w.gone.slice(0,4)}.`;
  if(w.wait!=null)return w.wait?`no place yet. It has ${w.wait} ${pl(w.wait,'close','closes')}; a place needs ${RN.minrank}${w.on?`: on ${longDay(w.on)}`:''}.`:'in one of our four groups of companies, but we have no price of it yet.';
  return w.on?`listed on ${longDay(w.on)}, after we last chose the smaller companies.`:`listed, but in none of our groups of companies. It is no member of the index, and ${M.madeon?`it was not among the smaller companies chosen on ${longDay(M.madeon)}`:'it is not among our smaller companies'}.`};
/* `ASK`: the typed word belongs to two companies, so Enter alone opens neither */
let HITS=[],cur=-1,ASK=false,SAYS=0;
/* what was found, or that nothing was, is said once the typing rests: a list that appears is silent. A list without a choice in it is no list to choose from */
const sayFound=()=>{const b=$('#found');HITS.length?b.setAttribute('role','listbox'):b.removeAttribute('role');clearTimeout(SAYS);SAYS=setTimeout(()=>{if(!b.hidden)$('#say').textContent=HITS.length?`${ASK?'Which one do you mean? ':''}${HITS.length} found`:UNKNOWN},500)};
function found(){
  if(!theNames())return want(["~names"],()=>theNames()&&found());
  const t=$('#find').value,box=$('#found'),q=plain(t);HITS=[];cur=-1;ASK=false;if(!q&&t.trim()){box.innerHTML=`<p class="fine">${UNKNOWN}</p>`;box.hidden=false;sayFound();return}if(!q){box.hidden=true;$('#find').setAttribute('aria-expanded','false');return}
  const all=hunt(t),names=all.filter(h=>BASE.has(h.k)).slice(0,6).map(h=>{const r=L.by.get(h.k),b=BASE.get(h.k),w=wasOf(h.was);if(r)return{s:h.k,h:b.n,x:(w?w+': ':'')+ord(r.place)+' of '+nk(L.N)};const e=elsewhere(h.k);return{s:h.k,list:e[0],h:b.n,x:(w?w+': ':'')+`${ord(e[1][1])} of ${nk(DATA.lists[e[0]].length)} in ${LISTS[e[0]].n}`}}),
    none=all.filter(h=>!BASE.has(h.k)).map(h=>({no:1,h:NM.NO.get(h.k).n,k:h.k,was:h.was,x:(h.was?wasOf(h.was)+'; ':'')+whyNot(h.k)}));
  const same=L.secs.filter(([s])=>(' '+(SAME[s]||'')+' ').includes(' '+q+' ')||q.length>1&&plain(s)===q),sec=q.length>1?[...same,...L.secs.filter(([s])=>!same.some(a=>a[0]===s)&&plain(s).startsWith(q))].slice(0,2).map(([s,n])=>({f:['sector',s],h:s,x:`sector, ${n} ${pl(n,'share','shares')}`})):[],
    ind=q.length>1?DATA.fine.map((f,i)=>[f,i]).filter(([f])=>(' '+plain(f)).includes(' '+q)).map(([f,i])=>[f,L.rows.filter(r=>r.ind.includes(i)).length]).filter(a=>a[1]&&!L.secs.some(s=>s[0].toLowerCase()===a[0].toLowerCase())).slice(0,2).map(([f,n])=>({f:['industry',f],h:f,x:`industry, ${n} ${pl(n,'share','shares')}`})):[];
  /* the name typed in full stands first, whether it has a place here or not; a sector stands before names only when its own word is typed */
  const exact=all[0]&&(plainN(all[0].k)===plainN(q)||plainN(NM.NO.get(all[0].k)?.n??BASE.get(all[0].k)?.n??'')===plainN(bareN(t))||all[0].was&&plainN(all[0].was.o)===plainN(q)),ne=exact&&!BASE.has(all[0].k)?1:0;
  /* an industry called just as the word typed stands before the sector it is part of */
  const own=ind.filter(h=>[q,q+'s'].includes(plain(h.h))&&!L.secs.some(([s])=>plain(s)===q)),sorts=[...own,...sec,...ind.filter(h=>!own.includes(h))];
  HITS=[...none.slice(0,ne),...(same.length&&!exact?[...sorts,...names]:[...names,...sorts]),...none.slice(ne,ne+(names.length>3?1:names.length?2:4))];
  const both=NM.two.find(w=>[w.name,w.typed].some(n=>plainN(bareN(n))===plainN(bareN(t))))?.into||[];ASK=both.length>1&&both.every(k=>all.some(h=>h.k===k));
  box.innerHTML=HITS.length?(ASK?'<p class="fine">Which one do you mean?</p>':'')+HITS.map((h,i)=>`<div role="option" id="hit${i}" data-hit="${i}" aria-selected="false"${h.no?' class="no"':''}><b>${h.h}</b><small>${h.x}</small></div>`).join(''):`<p class="fine">${UNKNOWN}</p>`;
  box.hidden=false;$('#find').setAttribute('aria-expanded','true');sayFound();
}
const mark=i=>{cur=(i+HITS.length)%HITS.length;$$('#found [role=option]').forEach((e,j)=>e.setAttribute('aria-selected',j===cur));$('#find').setAttribute('aria-activedescendant','hit'+cur);$('#hit'+cur)?.scrollIntoView({block:'nearest'})};
let WAS='';
function take(h){
  if(!h)return;if(h.no){$('#say').textContent=h.h+': '+h.x;return}$('#found').hidden=true;$('#find').setAttribute('aria-expanded','false');$('#find').removeAttribute('aria-activedescendant');
  
  $('#find').value='';if(h.f){S.f[h.f[0]]=[h.f[1]];go(`${h.h}: `);return}
  const was=JSON.stringify({list:S.list,f:S.f,sort:S.sort,dir:S.dir}),had=wished();let lost=false;
  if(h.list){S.f={};setList(h.list);lost=had}
  recount();if(!FIT.some(r=>r.s===h.s)){S.f={};S.sort='place';S.dir=1;recount();lost=had}
  if(lost){WAS=was;tell(`${BASE.get(h.s).n} does not fit your choice: all shares are shown.`,'unlose')}
  const i=FIT.findIndex(r=>r.s===h.s);if(i>=S.shown)S.shown=Math.ceil((i+1)/50)*50;S.open=h.s;S.view='table';draw();
  const t=$(`#bd tr.r[data-s="${CSS.escape(h.s)}"]`);t.scrollIntoView({block:'center',behavior:'instant'});roving(h.s);t.focus({preventScroll:true});$('#say').textContent=BASE.get(h.s).n+': opened';
}
/* ---------- the map: every share of the list one dot, the wish in colour ---------- */
const mapKey=()=>S.list+S.map+(wished()?1:0)+(S.w||'');let MAPPED=null,STEP='about three';
const dec=(a,b)=>{const o=[];for(let e=Math.floor(Math.log10(a));e<=Math.ceil(Math.log10(b));e++)for(const m of [1,3])o.push(m*10**e);return o.filter(v=>v>=a&&v<=b)};
const rupees=v=>v>=1e5?R$+(v/1e5).toFixed(0)+' lakh Cr':R$+nk(v)+' Cr';
const MAP={
  size:{t:'size and place',set:r=>r.value>0,
    how:()=>`higher is a stronger place, 1st on top. To the right the company is worth more; each line is ${STEP} times the one before.`,
    tip:r=>[['',ord(r.place),`of all ${nk(L.N)}`],['',crore(r.value),'is its worth'],['',r.size,'by size']]},
  price:{t:'price and profit',set:r=>r.times!=null&&r.profit!=null,
    how:()=>`further right, profit grew faster, ${M.q} against ${M.q0}. Higher up, the company costs more times its yearly profit, as filed; each step is about double the one before.`,
    tip:r=>[['',ord(r.place),`of all ${nk(L.N)}`],['',tms(r.times),'times a year’s profit, as filed'],['',pmp(r.profit),'profit against a year ago']]},
  grow:{t:'sales and profit',set:r=>r.sales!=null&&r.profit!=null,
    how:()=>`to the right sales grew faster, higher up profit did, ${M.q} against ${M.q0}. The box: both up 20% or more.`,
    tip:r=>[['',ord(r.place),`of all ${nk(L.N)}`],['',pmp(r.sales),'sales against a year ago'],['',pmp(r.profit),'profit against a year ago']]}
};
function map(){
  MAPPED=mapKey();const m=MAP[S.map],R=L.rows.filter(m.set),f=$('#c-map');
  frame(f,{n:R.length,near:1,read:'Read the map share by share, strongest first',label:`${nk(R.length)} shares by ${m.t}; the ones that fit the choice in colour.`,
    rest:{h:`${POINT} a dot for its name`,r:[...(wished()?[['var(--mkt)','','fits','sq'],['var(--mktl)','','does not','sq']]:[]),...(oursL()?[['var(--yours)','','in the portfolio, larger','sq']]:[])]},
    tip:i=>({h:R[i].n,r:m.tip(R[i])}),get how(){return m.how()+` Named are ${oursL()?'the shares of the paper portfolio and ':''}the strongest${wished()?' that fit':''}, where a name can stand by its own dot.`+(POINT==='Touch'/* a finger, on a wide screen too */?' Touch a dot: its name shows above. Touch the name to open its details.':' Point at a dot: its name shows above. Click it for where it stands.')},
    draw(w,g){const ph=phone.matches,h=ph?500:w<1100?600:Math.round(Math.min(780,Math.max(620,w*.5))),x0=ph?(L.N>999?54:46):Math.max(72,(w-1440)/2+72),x1=w-(ph?14:Math.max(56,(w-1440)/2+56)),t=S.map==='size'?(ph?16:26):ph?30:36,b=h-(ph?44:52),fit=new Set(FIT.map(r=>r.s)),rad=(ph?4:w<1100?5.5:7)*(L.N>800?.9:1);let s='',X,Y,xs,ys;
      const ax=(v,y)=>T(x0-(ph?6:10),y+5,v,'','end'),bx=(v,x)=>T(x,b+22,v,'','middle');
      if(S.map==='size'){const v=R.map(r=>r.value),a=Math.min(...v)*.9,z=Math.max(...v)*1.12,lx=Math.log(z/a);X=r=>x0+Math.log(r.value/a)/lx*(x1-x0);Y=r=>t+(r.place-1)/(L.N-1)*(b-t);
        let last=-99;const tk=dec(a,z).filter((d,i,q)=>!ph||String(d)[0]==='1'||q.filter(v=>String(v)[0]==='1').length<2);STEP=tk[1]/tk[0]>5?'ten':'about three';tk.forEach(d=>{const x=x0+Math.log(d/a)/lx*(x1-x0);s+=VL(x,t,b,'stroke:var(--hair)');if(x-last>(ph?70:96)&&x<x1-24){s+=bx(rupees(d),x);last=x}});
        [1,100,...(L.N>500?[250,500]:[200,300]),L.N].forEach(p=>{const y=t+(p-1)/(L.N-1)*(b-t);s+=H(x0,x1,y,'grid')+ax(ord(p),y)});s+=T((x0+x1)/2,h-6,'what the company is worth','','middle')}
      else if(S.map==='price'){const lo=5,hi=200,B=(ph?40:120),xb=x1-B;xs=v=>x0+(Math.max(-100,Math.min(200,v))+100)/300*(xb-x0-10);ys=v=>b-Math.log(Math.max(lo,Math.min(260,v))/lo)/Math.log(260/lo)*(b-t);
        s+=`<rect x="${xb}" y="${t}" width="${B}" height="${b-t}" class="bandg"/>`;[-100,-50,0,50,100,150,200].filter(v=>!ph||v%100===0&&v<200).forEach(v=>{s+=VL(xs(v),t,b,v?'stroke:var(--hair)':'stroke:var(--ink2);stroke-width:1.25')+bx(v?pm(v).replace('.0','')+'%':'0',xs(v))});
        [5,10,20,50,100,200].forEach(v=>{s+=H(x0,x1,ys(v))+ax(v,ys(v))});const q=mid(L.rows.map(r=>r.times));s+=H(x0,x1,ys(q),'midl');
        s+=T((xb+x1)/2,b+22,ph?'over':'over +200%','','middle')+(ph?T((xb+x1)/2,b+38,'+200%','','middle'):'')+T((x0+xb)/2,h-6,'profit against a year ago','','middle')+T(x0,t-(ph?14:18),'times a year’s profit, as filed','','start');
        X=(r,i)=>r.profit>200?xb+10+(i*37%(B-20)):xs(r.profit);Y=r=>ys(r.times);R.mid=[T(x1-4,ys(q)-7,`Middle of ${L.out?'the 750':'all'}: ${q.toFixed(0)}`,'n','end',`style="${HALO()};font-weight:var(--w-name)"`),ys(q)]}
      else{const B=ph?34:110,xb=x1-B,yb=t+(ph?34:64);xs=v=>x0+(Math.max(-60,Math.min(100,v))+60)/160*(xb-x0-8);ys=v=>b-(Math.max(-100,Math.min(200,v))+100)/300*(b-yb-8);
        s+=`<rect x="${xb}" y="${t}" width="${B}" height="${b-t}" class="bandg"/><rect x="${x0}" y="${t}" width="${xb-x0}" height="${yb-t}" class="bandg"/>`;[-50,0,50,100].forEach(v=>{s+=VL(xs(v),t,b,v?'stroke:var(--hair)':'stroke:var(--ink2);stroke-width:1.25')+(ph&&v>50?'':bx(v?pm(v).replace('.0','')+'%':'0',xs(v)))});[-100,0,100,200].forEach(v=>{s+=H(x0,x1,ys(v),v?'grid':'base')+ax(v?pm(v).replace('.0','')+(ph?'':'%'):'0',ys(v))});
        s+=T((xb+x1)/2,b+22,'more','','middle')+T(x0-10,(t+yb)/2+5,'more','','end')+T((x0+xb)/2,h-6,'sales against a year ago','','middle')+T(x0,t-(ph?14:18),'profit against a year ago','','start')+`<path d="M${xs(20)} ${t+3}V${ys(20)}H${x1-3}" class="boxl"/>`;
        X=(r,i)=>r.sales>100?xb+8+(i*37%(B-16)):xs(r.sales);Y=(r,i)=>r.profit>200?t+8+(i*23%(yb-t-14)):ys(r.profit)}
      /* the shares of the list are larger as well: who cannot tell the two colours apart finds them too */const P=R.map((r,i)=>[X(r,i),Y(r,i)]),size=r=>ours(r)?rad*1.35:rad,one=(r,i,c)=>`<circle cx="${P[i][0].toFixed(1)}" cy="${P[i][1].toFixed(1)}" r="${size(r).toFixed(1)}" class="d ${c}"/>`;let a='',c='',o='',mi='';
      R.forEach((r,i)=>{const y=fit.has(r.s);if(ours(r))o+=one(r,i,y?'h':'h no');else if(y)c+=one(r,i,'f');else a+=one(r,i,'no');if(mine.has(r.s))mi+=`<circle class="mine on" cx="${P[i][0].toFixed(1)}" cy="${P[i][1].toFixed(1)}" r="${(size(r)+3).toFixed(1)}"/>`});
      /* names: the strongest that fit, those that find a free place; the shares of the list first */
      const used=[],hit=(q)=>used.some(u=>q[0]<u[2]&&q[2]>u[0]&&q[1]<u[3]&&q[3]>u[1]),max=ph?6:w<1100?12:22;let nm='',k=0;if(R.mid){used.push([x1-150,R.mid[1]-24,x1,R.mid[1]+2])}if(S.map!=='size')used.push([x0,0,x0+190,t-8],[xs(0)-1,t,xs(0)+1,b]);if(R.mid)used.push([x0,R.mid[1]-1,x1,R.mid[1]+1]);if(S.map==='grow')used.push([x0,ys(0)-1,x1,ys(0)+1],[xs(20)-1,t,xs(20)+1,ys(20)],[xs(20),ys(20)-1,x1,ys(20)+1]);
      const order=R.map((r,i)=>[r,i]).filter(([r])=>fit.has(r.s)).sort((p,q)=>ours(q[0])-ours(p[0])||p[0].place-q[0].place).slice(0,ph?40:160),on=R.map(r=>fit.has(r.s)||ours(r));
      /* a name covers no bright dot, and three pale ones at most */
      const near=(q,i)=>P.reduce((n,p,j)=>n+(j!==i&&p[0]>q[0]-rad&&p[0]<q[2]+rad&&p[1]>q[1]-rad&&p[1]<q[3]+rad?on[j]?9:1:0),0);
      /* and stands by its own dot: no other bright dot is as near to it, and an orange one is more than twice as far from a name that is not held ("Eternal" beside an orange dot read as held) */
      const gap=(p,q)=>Math.hypot(Math.max(q[0]-p[0],0,p[0]-q[2]),Math.max(q[1]-p[1],0,p[1]-q[3])),astray=(q,i)=>{const own=gap(P[i],q);return P.some((p,j)=>j!==i&&on[j]&&gap(p,q)<own*(ours(R[j])&&!ours(R[i])?2.2:1))};
      for(const [r,i] of order){if(k>=max)break;const wd=r.n.length*7.1+6,[x,y]=P[i],up=y-rad-20,dn=y+rad+2,cs=[[x+rad+4,y-9,x+rad+4+wd,y+9,'start',x+rad+5],[x-rad-4-wd,y-9,x-rad-4,y+9,'end',x-rad-5],[x-wd/2,up,x+wd/2,up+18,'middle',x],[x-wd/2,dn,x+wd/2,dn+18,'middle',x]].filter(q=>q[0]>x0+2&&q[2]<x1&&q[1]>2&&q[3]<b&&!hit(q)&&!astray(q,i)).map(q=>[near(q,i),q]).sort((p,q)=>p[0]-q[0]);if(!cs.length||cs[0][0]>3)continue;const q=cs[0][1];used.push(q);nm+=T(q[5],q[1]+14,r.n,'n nm',q[4],`style="${HALO(4)}"`);k++}
      s+=`<g class="dots">${a}${c}${o}${mi}</g>`+(R.mid?R.mid[0]:'')+`<g class="note">${nm}</g><g class="cur"></g>`;
      return{h,svg:s,pts:P,top:0,bot:h,cur:i=>{const r=R[i],[x,y]=P[i],wd=r.n.length*7.8,e=x>w*.6?x-rad-10-wd>2:x+rad+10+wd>w-2&&x-rad-10-wd>2,mid=!e&&x+rad+10+wd>w-2;f._i=i;
        /* a name too long for either side of its dot stands over it, wholly inside the picture */
        return`<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${(size(r)+2.5).toFixed(1)}" class="now${ours(r)?' h':''}"/>`+T(mid?Math.max(wd/2+4,Math.min(w-wd/2-4,x)):e?x-rad-8:x+rad+8,mid?(y>t+30?y-rad-9:y+rad+19):y+5,r.n,'n',mid?'middle':e?'end':'start',`style="${HALO(5)};font-weight:var(--w-strong)"`)}}}});
  f._R=R;f._i=null;MAPPED=mapKey();
}
/* the dot that is read leads to its card: the mouse by a click on it, the finger by its name in the line above, the keys by Enter */
const toCard=()=>{const f=$('#c-map');if(f._i!=null&&$('.plot.live',f))take({s:f._R[f._i].s})};
$('#c-map').addEventListener('mousedown',e=>{if(e.target.closest('.rd')&&$('#c-map .plot.live'))e.preventDefault()});
/* a click leaves the map where it is: the small box beside the dot says where the share stands, and leads to its row */
const besideDot=()=>{const f=$('#c-map'),at=$('.cur circle',f);if(f._i==null||!at||!$('.plot.live',f))return;const r=f._R[f._i];pop(at,`<b>${r.n}</b>: ${ord(r.place)} of ${nk(L.N)}. ${stand(r)[0]}.<span class="todo"><button type="button" class="tx" data-take="${r.s}">Open its row in the table</button> <a class="on-link" href="${HREF(r.s)}" data-go="${r.s}">Its own page</a></span>`,'dot')};
$('#c-map').addEventListener('click',e=>{if(e.target.closest('.rd b'))toCard();else if(!lastTouch&&e.target.matches('.scrub'))/* after the page's own click, which shuts a box */setTimeout(besideDot)});
$('#c-map').addEventListener('keydown',e=>{if(e.key==='Enter'&&e.target.matches('.scrub')){e.preventDefault();toCard()}});
const mapWords=()=>{
  const n=FIT.length,w=wished(),b1=L.rows.filter(r=>r.place<=100),drawn=L.rows.filter(MAP[S.map].set).length,not=L.N-drawn,out=L.k==='n1000',is=r=>/^(Small|Micro)/.test(r.size)||out&&r.i5===5,sm=a=>a.filter(is).length,all=`of all ${nk(L.N)}`;let h,s;
  if(S.map==='size'){h=w?n?has('place')&&+S.f.place[0]<=100?`${nk(n)} ${pl(n,'fits','fit')}; the middle one is worth ${crore(mid(FIT.map(r=>r.value)))}.`:`${nk(n)} ${pl(n,'fits','fit')}, ${FIT.filter(r=>r.place<=100).length} among the strongest 100.`:'Nothing fits this choice.':L.mixed?`${(d=>Math.abs(d)<=8?'Size makes little difference':d>0?'More small companies than usual':'Fewer small companies than usual')(sm(b1)-Math.round(sm(L.rows)/L.N*100))}: ${sm(b1)} of the strongest 100 are in the Smallcap 250${out?', the Microcap 250 or the 250 outside the 750':L.k==='n500'?'':' or the Microcap 250'}; ${all}, ${Math.round(sm(L.rows)/L.N*100)} in 100.`:`The middle one of the strongest 100 is worth ${crore(mid(b1.map(r=>r.value)))}; ${all}, ${crore(mid(L.rows.map(r=>r.value)))}.`;s=`One dot is one share, by what the company is worth and its place among all ${nk(L.N)}.`}
  else if(S.map==='price'){const a=mid(L.rows.map(r=>r.times)),q=mid((w?FIT:b1).map(r=>r.times)),of=L.out?'of the 750':'of all';const G3=[r=>val(r,'profit')<0,r=>val(r,'profit')>=0&&val(r,'profit')<=50,r=>val(r,'profit')>50].map(f=>mid(L.rows.filter(r=>r.times!=null&&r.profit!=null&&f(r)).map(r=>r.times))),like=Math.max(...G3)-Math.min(...G3)<=2;h=w&&!n?'Nothing fits this choice.':w?q==null?'None of these has such a figure.':`The middle one of these costs ${tms(q)} times its profit as filed; ${of}, ${tms(a)}.`:like?`Profit up or down, the middle company${L.out?' of the 750':''} costs about ${Math.round(mid(G3)/5)*5} times.`:`The middle company${L.out?' of the 750':''} costs ${tms(a)} times its profit.`;s=`Price over a year’s profit as filed, and how the last quarter’s profit grew. ${w||L.out?'':`In the strongest 100 the middle one costs ${tms(q)} times. `}${L.out?'Counted for the 750 only: ':''}${nk(not-L.out)} ${L.out?'of them ':''}not drawn: a loss, a one-off, too few results, many new shares, or a part split off.`}
  else{const g=a=>a.filter(r=>r.sales!=null&&r.profit!=null&&val(r,'sales')>=20&&val(r,'profit')>=20).length,bf=a=>a.filter(MAP.grow.set).length,b=bf(FIT);h=w?n?b?`${g(FIT)} of ${nk(b)} ${pl(b,'company','companies')} had at least 20% more sales and 20% more profit; of all, ${Math.round(g(L.rows)/bf(L.rows)*100)} in 100.`:'None of these has both figures.':'Nothing fits this choice.':`${nk(g(L.rows))} of ${nk(b)} sold and earned 20% more.`;s=`${M.qlong} against the same months of ${M.q0}. ${nk(not)} shares are not drawn: a loss, or no result.`}
  $('#h-map').textContent=h;$('#mapsay').textContent=s;
};
/* drawn anew only when it is near the screen: a wish changed far above it waits until the reader comes down */
let DIRTY=false;
const noMap=k=>PART?k!=='size':k==='price'&&!L.some;
function drawMap(now){if(noMap(S.map))S.map='size';$('#maps').hidden=PART;$$('#maps input').forEach(i=>{i.checked=i.value===S.map;i.closest('label').hidden=noMap(i.value)});mapWords();if(MAPPED===null)return;const b=$('#c-map').getBoundingClientRect();if(!now&&MAPPED&&(b.top>innerHeight+300||b.bottom<-300)){DIRTY=true;return}DIRTY=false;if(MAPPED!==mapKey())map();else $('#c-map')._paint()}
/* ---------- many shares, or one bet? only when a wish is set ---------- */
const barLine=(t,n,mx,ref,x='')=>`<div class="bl"><span>${t}</span><i style="--v:${(n/mx*100).toFixed(1)}%${ref!=null?`;--m:${(ref/mx*100).toFixed(1)}%`:''}"></i><b>${nk(n)}${x}</b></div>`;
const andMore=(n,k)=>`<p class="fine">And ${nk(n)} ${pl(n,'share','shares')} in ${nk(k)} more ${pl(k,'sector','sectors')}.</p>`;
function bet(){
  const e=$('#bet'),n=FIT.length;e.hidden=!wished()||n<2;if(e.hidden)return;
  const cnt=(rows,k)=>{const m={};rows.forEach(r=>m[r[k]]=(m[r[k]]||0)+1);return m},s=cnt(FIT,'sec'),z=cnt(FIT,'size'),secs=Object.keys(s).sort((a,b)=>s[b]-s[a]||a.localeCompare(b)),top=secs[0],all=cnt(L.rows,'sec'),share=s[top]/n;
  const tie=secs.filter(k=>s[k]===s[top]),h=secs.length===1?`One: all ${nk(n)} are in ${top}.`:share>=2/3&&n>=5?`Nearly one: ${nk(s[top])} of ${nk(n)} are in ${top}.`
    :tie.length===secs.length?`${cap(num(secs.length))} sectors, ${s[top]===1?'one share':nk(s[top])} in each.`:tie.length>3?`${cap(num(secs.length))} sectors, none with more than ${num(s[top])}.`:tie.length>1?`${secs.length}\u00a0sectors, ${orList(tie)} the largest, ${nk(s[top])} each.`:`${nk(s[top])} of ${nk(n)} are in ${top}, ${num(secs.length)} sectors in all.`;
  const show=secs.slice(0,8),mx=Math.max(...show.map(k=>Math.max(s[k],all[k]/L.N*n)))*1.05,zs=L.mixed?L.sizes:[],zx=Math.max(...zs.map(k=>Math.max(z[k]||0,L.rows.filter(r=>r.size===k).length/L.N*n)),1)*1.05;
  /* where the choice is a place, a month ago stands in the first panel, and the third, the same bars once more, goes */
  const ago=has('place')?monthAgo():null,sect=(a,b)=>{const now=cnt(a,'sec'),was=cnt(b,'sec'),all8=[...new Set([...Object.keys(now),...Object.keys(was)])].sort((x,y)=>(now[y]||0)-(now[x]||0)||x.localeCompare(y)),both=all8.slice(0,8),bx=Math.max(...both.map(k=>Math.max(now[k]||0,was[k]||0)))*1.05,mv=both.map(k=>[k,(now[k]||0)-(was[k]||0)]).sort((x,y)=>y[1]-x[1]),say=k=>`${k}: ${was[k]||0}, now ${now[k]||0}.`,up=mv[0][0],dn=mv.at(-1)[0];
    return{bars:both.map(k=>barLine(k,now[k]||0,bx,was[k]||0)).join(''),rest:both.reduce((t,k)=>t+(now[k]||0),0),more:Object.keys(now).filter(k=>!both.includes(k)).length,read:`<p class="read"><b>How to read it:</b> the bar is ${longDay(M.asof)}, the upright mark ${longDay(M.month)}. ${say(up)}${up===dn?'':' '+say(dn)}</p>`}};
  const line=`${secs.slice(0,2).map(k=>`${nk(s[k])} ${k}`).join(', ')}${secs.length>2?`, ${secs.length-2} more ${pl(secs.length-2,'sector','sectors')}`:''}`,mine1=ago?sect(FIT,ago.a):null,blind=`<p class="read"><b>How to read it:</b> the bar counts the shares that fit. The upright mark: so many it would be, had you picked blindly from all ${nk(L.N)}.</p>`,hun=ago?null:alone()?null:sect(L.rows.filter(r=>r.place<=100),L.rows.filter(r=>r.before!=null&&r.before<=100));
  const P1=ago?`<div><h3 class="h4">Your choice, by sector</h3>${mine1.bars}${mine1.more?andMore(n-mine1.rest,mine1.more):''}${mine1.read}</div>`:`<div><h3 class="h4">Your choice, by sector</h3>${show.map(k=>barLine(k,s[k],mx,all[k]/L.N*n)).join('')}${secs.length>8?andMore(n-show.reduce((t,k)=>t+s[k],0),secs.length-8):''}</div>`;
  const P2=zs.length?`<div><h3 class="h4">Your choice, by size</h3>${zs.map(k=>barLine(k,z[k]||0,zx,L.rows.filter(r=>r.size===k).length/L.N*n)).join('')}${blind}</div>`:ago?'':`<div>${blind}</div>`;
  const P3=ago?'':`<div><h3 class="h4">The strongest 100 of all ${nk(L.N)}, by sector</h3>${alone()?`<p class="fine">Not counted in your own order.</p>`:hun.bars+hun.read}</div>`,PS=[P1,P2,P3].filter(Boolean);
  const html=`<div class="three n${PS.length}">${PS.join('')}</div>`;
  const op=$('#betd')?.open;
  $('#betin').innerHTML=`<div class="maphead"><h2 id="h-bet" class="big2"><span class="askq">Many shares, or one bet?</span> ${h}</h2><p class="say one">On the ${M.fell[0]} days of the last year when the middle share${L.k==='tm'?'':' of the 750'} fell more than 1%, ${M.fell[1]} in 100 fell with it. Many sectors are little shelter.</p></div>${phone.matches?`<details class="rest" id="betd"${op?' open':''}><summary>${line}</summary><div class="more">${html}</div></details>`:html}`;
}
/* ---------- the folds: each line carries its answer, all of it counted from the rows ---------- */
const youngNew=short=>{const n=c=>L.rows.filter(r=>r.yn?.includes(c)).length,a=n('h'),b=n('l'),at=(n,w)=>pl(n,'its','their')+' '+w;return short&&a&&b?` Too young to count: ${a} at ${at(a,'highest')} since listing, ${b} at ${at(b,'lowest')}.`:a||b?` ${a||b} younger ${pl(a||b,'share','shares')} at ${a?at(a,'highest'):at(b,'lowest')} since listing${a&&b?` and ${b} at ${at(b,'lowest')}`:''} ${a+b>1?'are':'is'} not counted.`:''};
const NEWS=()=>{const h=L.rows.filter(r=>r.high),l=L.rows.filter(r=>r.low);return{h,l}};
/* who came into the strongest 50 since a month ago, and who left: the place then, the place now, what the price did between the two */
const MOVED=()=>({n:L.rows.filter(r=>K.moved.test(r,'new')).sort((a,b)=>a.site-b.site),o:L.rows.filter(r=>K.moved.test(r,'left')).sort((a,b)=>a.before-b.before)});
function foldMoved(){
  const f=$('#f-moved');f.hidden=alone();if(f.hidden)return;const {n,o}=MOVED(),t=(h,a,by)=>`<div><h3 class="h4">${h}: ${a.length}</h3><div class="push"><table class="tbl num mvt"><thead><tr><th scope="col">Share</th><th scope="col">${day(M.month)}</th><th scope="col">${day(M.asof)}</th><th scope="col">Price since, %</th></tr></thead><tbody>${a.map(r=>`<tr><th scope="row"><a href="${HREF(r.s)}" data-go="${r.s}">${r.n}</a></th><td>${r.before==null?'new':ord(r.before)}</td><td><b>${ord(r.site)}</b></td><td>${pm(r.c1)}</td></tr>`).join('')}</tbody></table></div>${a.length?`<p class="out"><button type="button" class="tx" data-wish="moved=${by}">Show ${a.length===1?'this one':`these ${a.length}`} in the table</button></p>`:''}</div>`;
  put('moved0',`${n.length} came in, ${o.length} left in a month${tm1()?`; usually ${ST.fresh50[0]}`:''}.`);
  put('moved1',`<div class="mvl">${t('Came in',n,'new')}${t('Left',o,'left')}</div><p class="read"><b>How to read it:</b> the place among all ${nk(L.N)} on ${longDay(M.month)} and on ${longDay(M.asof)}, and the change of the price between the two, dividends left out. Who comes in has risen: that is how a share comes in, not what it will do next.</p>`);
}
/* to the shares with a new high or a new low: no button for none, one share in the singular */
const freshBtns=(h,l)=>h||l?`<p class="out">${h?`<button type="button" class="tx" data-wish="fresh=high">Show the ${h===1?'one new high':`${nk(h)} new highs`} in the table</button>`:''}${l?`<button type="button" class="tx" data-wish="fresh=low">Show the ${l===1?'one new low':`${nk(l)} new lows`}${h?'':' in the table'}</button>`:''}</p>`:'';
function folds1(){
  foldMoved();
  const {h,l}=NEWS(),N=nk(L.N),st=ST,rows=L.secs.map(([s,n])=>({s,n,h:h.filter(r=>r.sec===s).sort((a,b)=>a.place-b.place),l:l.filter(r=>r.sec===s).sort((a,b)=>a.place-b.place)})).filter(r=>r.h.length||r.l.length).sort((a,b)=>b.h.length-b.l.length-(a.h.length-a.l.length)||b.n-a.n),mx=Math.max(...rows.flatMap(r=>[r.h.length,r.l.length]));
  const on=h.filter(r=>r.high===M.asof).length,ol=l.filter(r=>r.low===M.asof).length,nam=a=>a.map(r=>`<a href="${HREF(r.s)}" data-go="${r.s}">${r.n}</a> ${day(r.high&&a===h||a.kind==='h'?r.high:r.low)}`).join(', ');
  put('hl0',`${h.length>1?nk(h.length):h.length?'One':'None'} of the ${N} made a new one-year high in the last 20 trading days, ${l.length>1?nk(l.length):l.length?'one':'none'} a new low.${tm1()?` Usually about ${st.highs[0]} make a new high and ${st.lows[0]} a new low. Eight times in ten: ${st.highs[1]} to ${st.highs[2]} highs, ${st.lows[1]} to ${st.lows[2]} lows.`:''}`);
  put('hl1',`<div class="hls"><p class="hlh" aria-hidden="true"><span></span><span>new low</span><span>new high</span></p>${rows.map(r=>{r.h.kind='h';return`<details class="hlr"><summary><span>${r.s}</span><i class="l" style="--v:${(r.l.length/mx*100).toFixed(1)}%"><b>${r.l.length||''}</b></i><i class="h" style="--v:${(r.h.length/mx*100).toFixed(1)}%"><b>${r.h.length||''}</b></i></summary><div>${r.h.length?`<p><b>New high:</b> ${nam(r.h)}</p>`:''}${r.l.length?`<p><b>New low:</b> ${nam(r.l)}</p>`:''}</div></details>`}).join('')}</div>
   <div class="why2"><p class="read"><b>How to read it:</b> each line is a sector; to the right, companies with a new high, to the left with a new low. Press a line for names and dates. Closes of ${longDay(M.hl[0])} to ${longDay(M.hl[1])}, within 0.1% of the highest or lowest of a year.${youngNew()} On ${longDay(M.asof)} alone: ${on||'none'} and ${ol||'none'}.</p>
   <p class="sure"><b>What came after?</b> Shares with a new low did about one point worse than the average share in the month after; about half of them rose all the same. After a new high the difference is too small to tell. Counted once, on the 750, over the 61 months from November 2021 to November 2026.</p>
   ${freshBtns(h.length,l.length)}</div>`);
  const w100=n=>`<span class="w100" aria-hidden="true">${Array.from({length:100},(_,i)=>`<i${i<n?'':' class="o"'}></i>`).join('')}</span>`;
  /* these counts are made on the 750; the other lists say so in the closed line already */
  const off=L.k==='tm'?'':' Counted on the 750, not on these companies.';
  $('#f-worth').hidden=!!S.w||!st;if(st)put('worth0',`Of the strongest 100, ${st.rose[0]} in 100 rose the next month; of all shares, ${st.rose[1]}. After a month ${st.still[0]} of the 100 are still there, after a year ${st.still[3]}.${off}`);
  if(st)put('worth1',`<div class="four">${['1M','3M','6M','1Y'].map((t,i)=>`<div>${w100(st.still[i])}<b>${st.still[i]}</b><small>after ${t}</small></div>`).join('')}</div>
   <div class="why2"><p class="read"><b>How to read it:</b> each square is the strongest 100 of a day; the filled dots are still among the strongest 100 later.</p><div class="push"><table class="tbl num mv"><thead><tr><th scope="col">Places</th><th scope="col">Usual move, 1 day</th><th scope="col">5 days</th><th scope="col">1M</th></tr></thead><tbody>${st.moves.map(m=>`<tr><th scope="row">${m[0].replace('-',' to ')}</th>${m.slice(1).map(v=>`<td>${v}</td>`).join('')}</tr>`).join('')}</tbody></table></div>
   <p class="fine">Do not weigh single places: the first 200 did much alike a month later. Counted on the 750, the members of each day, over the ${st.months} months from ${month(st.from)} to ${month(st.to)}; before costs and tax. An average: single months ran from ${st.single[0]} to ${st.single[1]}, eight in ten from ${st.single[2]} to ${st.single[3]}. The strongest 100 did better in ${st.better} of ${st.months}.${L.k==='tm'?'':' For these companies it is not counted.'} Past months, no promise.</p></div>`);
  const wt=S.w||M.weights,P5=[1,3,6,9,12],few=L.rows.filter(r=>r.marks.some(m=>/^place from/.test(m))),fw=n=>few.filter(r=>r.marks.some(m=>m.startsWith('place from '+n))).length;
  put('made0',`A score of five periods, how steadily a share rose in each, set against all ${N}.`);
  put('made1',`<div class="wbars" role="img" aria-label="Weights: ${P5.map((m,i)=>`${m} ${pl(m,'month','months')} ${M.weights[i]}`).join(', ')}">${P5.map((m,i)=>`<div><i style="--v:${M.weights[i]/Math.max(...M.weights)*100}%"></i><b>${M.weights[i]}</b><small>${SP[m]}</small></div>`).join('')}</div>
   <div class="why2"><ol class="steps"><li><b>For each period,</b> the change of the price is set against its swings (the Sharpe figure): a steady rise counts more than a wild one.</li><li><b>Each is compared</b> with all ${N} shares, so that no single period runs away with the sum.</li><li><b>The five are added,</b> counting ${orList(M.weights)} in 100. The largest sum stands 1st.</li></ol>
   <p class="fine">Closing prices: splits, free shares (a bonus issue), rights and split-offs taken out, dividends left out. ${few.length?`${few.length} of the ${N} are scored on fewer periods, because they are young: ${orList([4,3,2,1].filter(fw).map(n=>`${fw(n)} on ${num(n)}`))}. They carry <a href="#f-marks">a flag</a>.`:`All ${N} have all five periods.`}</p>
   <p class="out"><a href="#f-order">What if the months counted otherwise?</a></p></div>`);
  const mk=L.rows.filter(r=>r.marks.length),kinds=[[/one quarter/,'One quarter made over half of the year’s profit'],[/other income$/,'Over half of the year’s profit is other income'],[/more shares/,'Over 10% more shares than a year ago'],[/^a loss/,'A loss over the last four quarters'],[/made a loss$/,'Without other income it made a loss'],[/are not clear$/,'Its price to profit is not clear, as filed or without other income'],[/^place from/,`Its place comes from ${(a=>a[0]===a.at(-1)?num(a[0]):num(a[0])+(a.length>2?' to ':' or ')+num(a.at(-1)))([1,2,3,4].filter(fw).concat(few.length?[]:[4]))} of five periods`],[/^listed/,'Listed within the year'],[/^fewer/,'Fewer than four quarters filed in a row'],[/part split/,'A part was split off within the last four quarters'],[/large dividend/,'A very large dividend counts as a fall'],[/delivered/,'Delivery only: bought shares must be taken, no sale on the same day'],[/^traded once a week/,'Traded once a week for a time'],[/^last close/,'No close of the day: its last one is older'],[/closes are missing/,'More than one close in ten of the year is missing']].map(([x,t])=>[t,L.rows.filter(r=>r.marks.some(m=>x.test(m))).length]).filter(a=>a[1]).sort((a,b)=>b[1]-a[1]),stk=L.rows.filter(r=>r.stuck),NOTHERE=M.limits?(stk.length?`${cap(num(stk.length))} ${pl(stk.length,'share is','shares are')} stuck at the lowest allowed price on ${longDay(M.asof)} and ${pl(stk.length,'stands','stand')} pale: ${orList(stk.map(r=>r.n))}.`:`None of the ${N} is stuck at its lowest allowed price on ${longDay(M.asof)}.`):'We do not know which shares stood at their lowest allowed price all day, so that hardly anyone could sell.';
  /* the foot: of the shares of this list, whose price is not of the day, whose prices have gaps, who is too young for a one-year high */
  const old=L.rows.filter(r=>r.pday),gaps=L.rows.filter(r=>r.marks.includes('many closes are missing')).length,who=old.length>6?'':`: ${orList(old.map(r=>`${r.n}, last one ${day(r.pday)}`))}`;
  put('ages2',`Of these ${N} shares ${old.length?`${num(old.length)} ${pl(old.length,'has','have')} no close of ${longDay(M.asof)}${who}`:`every one has a close of ${longDay(M.asof)}`}. ${gaps?`${cap(num(gaps))} ${pl(gaps,'misses','miss')}`:'None misses'} more than one close in ten of the last 12 months. ${L.young?`${cap(num(L.young))} ${pl(L.young,'is','are')}`:'None is'} too young for a one-year high.`);
  put('marks0',`Read one of its figures with care; open the row to see why. ${nk(mk.length)} of the ${N} carry one, ${mk.filter(r=>r.place<=100).length} of the strongest 100.`);
  put('marks1',`<div class="kindsof">${kinds.map(([t,n])=>barLine(t,n,kinds[0][1])).join('')}</div><div class="why2"><p class="say">The flag says the figure is odd, not that the company is. Press it, or open the row, to read which.</p><p class="fine">A share can have two reasons, so the bars add to more than ${nk(mk.length)}.${L.full?'':' Not checked here outside the 750: profits, and parts split off.'}${PART?' The flags that rest on profit are left out with it.':''} ${NOTHERE}</p><p class="out"><button type="button" class="tx" data-wish="marks=without">Show the ${nk(L.N-mk.length)} without a flag in the table</button></p></div>`);
  const inTm=k=>listOf(k).rows.filter(r=>listOf('tm').by.has(r.s)).length,twoIn=(k,n)=>{const b=inTm(k);return`${b===listOf('tm').N?'the same':`${nk(b)} of them`} and ${nk(n-b)} smaller ones`};
  const T=Object.keys(LISTS).filter(k=>DATA.lists[k]).map(k=>{const q=listOf(k);return[LISTS[k].n,nk(q.N),{tm:'members of the Nifty Total Market',n1000:k==='n1000'?twoIn(k,q.N):'',n500:'the larger ones of the same 750',small:(M.small.rule?'outside the Nifty 1000':'outside the 750')+(M.small.floor==null?'':`, worth ${R$}${nk(M.small.floor)} Cr or more when they were chosen`)}[k],crore(mid(q.rows.map(r=>r.value))),R$+amt(mid(q.rows.map(r=>r.traded)))+' Cr',q.rows.filter(r=>r.passes).length]});
  put('lists0',`${orList(T.map(t=>`${t[1]}${t[0]===LISTS.tm.n?' shares':''} in ${t[0]}`))}. The same rule for each: ${RULE.places} shares, two filters, three selling limits.`);
  put('lists1',`<div class="push"><table class="tbl num lt"><thead><tr><th scope="col">Companies</th><th scope="col">Shares</th><th scope="col">Worth, the middle one of all</th><th scope="col">Traded a day, the middle one of all</th><th scope="col">Pass both filters</th></tr></thead><tbody>${T.map(t=>`<tr><th scope="row"><b>${t[0]}</b><small>${t[2]}</small></th><td>${t[1]}</td><td>${t[3]}</td><td>${t[4]}</td><td>${t[5]}</td></tr>`).join('')}</tbody></table></div>
   <dl class="set"><div><dt>Dates</dt><dd>Prices to the close of ${longDay(M.asof)}; the next are those of ${longDay(M.next)}. The rule looks once a month${CHK?`, next on ${CHK}`:''}.</dd></div><div><dt>Prices</dt><dd>Closing prices of the National Stock Exchange: splits, free shares, rights and split-offs taken out. Dividends are in no change. Money traded counts both exchanges, the National and the Bombay Stock Exchange.</dd></div><div><dt>Two filters</dt><dd>At most ${RULE.high}% below the one-year high, and above the ${D50}.</dd></div><div><dt>What is held</dt><dd>${RULE.places} shares; a new one gets at most ${100/RULE.places}% of what the portfolio was worth when its shares were last made equal, in ${monthsAre(RN.back)}; at each check at most ${RULE.sector}% in one sector.</dd></div><div><dt>What is sold</dt><dd>Past ${RULE.keep}th of those the rule counts (they pass both filters, or the portfolio holds them); more than ${RULE.high}% below the high; or below its ${D200}.</dd></div><div><dt>No line drawn</dt><dd>For money traded: a share that trades little can stand here. The filter <button type="button" class="tx in" data-g="traded">Traded a day</button> is yours to set.</dd></div></dl>
   <p class="fine">You choose the companies above every table; a size of company is the filter <button type="button" class="tx in" data-g="size">Size</button>. There a share keeps its place among all ${N}. What the rules earned on past prices stands on <a href="backtest">Backtest</a>, since when each portfolio has a record on <a href="portfolio">Portfolio</a>.</p>`);
  put('absent0',`${nk(M.listed)} companies are on the exchange’s main list. ${nk(listOf('tm').N)} stand in Total Market${DATA.lists.small?`, ${nk(listOf('small').N)} in the smaller companies${inTm('small')?` (${num(inTm('small'))} in both)`:''}${DATA.lists.n1000?`, ${nk(listOf('n1000').rows.filter(r=>!listOf('tm').by.has(r.s)&&!listOf('small').by.has(r.s)).length)} only in Nifty 1000`:''}, ${M.wait} more are too young for a place, ${nk(M.nowhere)} in none of our groups`:'; who stands in the other groups cannot be read now'}.`);
  put('absent1',`<div><p class="say">Type its name or symbol above, in “Find a name”: the answer says where it stands, or why it does not.</p><p class="out"><button type="button" class="tx" data-do="find">Find a name</button></p></div>
   <div class="why2"><p class="say">A group holds the members of an index, or ${M.small.floor==null?'companies above a worth when they were chosen: how much is not here yet':`companies worth ${R$}${nk(M.small.floor)} Cr or more when they were chosen`}${M.madeon?`: the last of these is of ${longDay(M.madeon)}`:''}. All others have no place here, whatever their price did. Shares of the exchange’s SME market are in none of our groups.</p><p class="fine">${M.trusts?`${cap(num(M.trusts))} of ours ${pl(M.trusts,'is a property trust, which is','are property trusts, which are')} not in the exchange’s list of companies.`:''} ${`${nk(M.old[L.k])} of the ${N} once had another symbol; the old one finds them too.`}</p></div>`);
}
/* ---------- the months counted otherwise: his own order, on this page alone ---------- */
const P5=[1,3,6,9,12],SITE=()=>M.weights,PRE=[['The site’s own',null],['All equal',[20,20,20,20,20]],['Only 12 months',[0,0,0,0,100]]];let TRY=[...M.weights];
/* kept by the name of the share, not by its row: the rows change their places */
const periods=()=>ROWS['~months'];
const ZC={};function zs(l=L){return ZC[l.k]??=periods()[l.k].map(p=>new Map(DATA.lists[l.k].map((a,i)=>[a[0],p[i]])))}
function orderBy(w,l=L){const z=zs(l),a=l.rows.map((r,i)=>{let s=0,t=0;w.forEach((q,k)=>{const v=z[k].get(r.s);if(v!=null){s+=v*q;t+=q}});return[r,t?s/t:null]});return a.sort((x,y)=>x[1]==null?1:y[1]==null?-1:y[1]-x[1]||(x[0].s<y[0].s?-1:1))}
const same=(a,b)=>a.every((v,i)=>v===b[i]);
/* who came by the old address of Configuration (S366) is told where its other parts went */
const OLDCF=/configuration$/.test(location.pathname)?'<p class="fine full"><b>Looking for Configuration?</b> Its rules, limits and ready sets are on the <a href="backtest#rule">Backtest</a>; when the files were last read, on <a href="data">Data</a>; what each of the four portfolios is, in the <a href="guide">Guide</a>.</p>':'';
function own(){
  put('order0',`With all five periods equal, ${M.equal[L.k]===0?`the strongest ${RULE.buy} would be the same`:M.equal[L.k]===1?`one of the strongest ${RULE.buy} would be another`:`${M.equal[L.k]} of the strongest ${RULE.buy} would be others`}. Nothing you choose here changes the paper portfolios.`);
  /* the site's own order needs nothing more, so the fold never opens empty; for any other the five periods are read first (months) */
  const site=same(TRY,SITE()),reads=!site&&!periods(),o=site||reads?null:orderBy(TRY),b0=L.rows.slice().sort((a,b)=>a.site-b.site).slice(0,RULE.buy),b1=o?o.slice(0,RULE.buy).map(x=>x[0]):b0,out=b0.filter(r=>!b1.includes(r)),inn=b1.filter(r=>!b0.includes(r));
  const sum=TRY.reduce((a,b)=>a+b,0);
  put('order1',`<div><div class="chs" role="group" aria-label="Ready weights">${PRE.map(([t,w],i)=>`<button type="button" class="ch" aria-pressed="${same(TRY,w||SITE())}" data-pre="${i}">${t}</button>`).join('')}</div>
   <div class="stp num">${P5.map((m,i)=>`<div><span class="sb"><i style="--v:${TRY[i]}%"></i></span><b>${TRY[i]}</b><small>${SP[m]}</small><span class="pmb"><button type="button" data-step="${i},-5" aria-label="${m} ${pl(m,'month','months')}: 5 less"${TRY[i]<5?' disabled':''}>${MI}</button><button type="button" data-step="${i},5" aria-label="${m} ${pl(m,'month','months')}: 5 more"${TRY[i]>95?' disabled':''}>+</button></span></div>`).join('')}</div>
   <p class="fine">Steps of 5, always 100 in all: what one period gains, the largest other gives.${sum!==100?'':''}</p></div>
   <div><ol class="tw" aria-label="The strongest ${RULE.buy} in the site’s own order">${b0.map((r,i)=>`<li${out.includes(r)?' class="o"':''}><small>${i+1}</small><i class="dk m"></i>${r.n}${out.includes(r)?'<span class="vh">, not among them in your order</span>':''}</li>`).join('')}</ol>
   <p class="say own2">${reads?MISSED?'The five periods could not be read just now. Try it once more in a minute.':'The five periods of every share are being read.':site?`This is the order every page uses.`:inn.length?`<b>${inn.length} of the strongest ${RULE.buy} would be others:</b> ${orList(inn.map(r=>r.n))} instead of the open dots.`:`The same ${RULE.buy} shares, in another order.`}</p>
   <p class="fine">${ST?`<b>Is that a lot?</b> With nothing changed, a usual week changes ${num(ST.week)} of the strongest 20, a month ${num(ST.month)}${L.k==='tm'?'':' (counted on the 750, not on these companies)'}. `:''}Which months count best, nobody can tell: of 72 mixes tried on the Nifty 500, January 2010 to September 2026, none was better in a way that lasted.</p>
   <div class="acts2"><button type="button" class="btn solid" data-do="use"${reads||(S.w?same(TRY,S.w):site)?' disabled':''}>Use this order here</button><button type="button" class="btn" data-do="site"${S.w?'':' disabled'}>Back to the site’s own</button></div><p class="fine">Your own order holds on this page alone and is kept in this browser. “4th of 750” means the same on every other page.</p></div>${OLDCF}`);
}
/* the five periods come when they are wanted: the fold is opened (by a touch, a link, the address), a weight is touched, a weighting was kept. Who touched a weight before they were here gets his answer when they are, in its place */
let MISSED=0,ASKING=0;
/* what the chosen weights change is said once (S464) */
const sayOrder=()=>{$('#say').textContent=($('#f-order .own2')?.textContent??'').replace(' instead of the open dots','')};
const months=()=>{if(periods()||ASKING)return;ASKING=1;MISSED=0;const w=FIGURES._take?.(['~months']),end=()=>{ASKING=0;if(!document.getElementById('bd'))return;MISSED=periods()?0:1;if(!same(TRY,SITE())){const f=document.activeElement?.closest?.('#f-order button'),k=f&&['pre','step','do'].find(k=>f.dataset[k]);steady('#f-order summary',own);if(k){refocus(document,`#f-order [data-${k}="${f.dataset[k]}"]`);sayOrder()}}};w?w.then(end):end()};
$('#f-order').addEventListener('toggle',e=>{if(e.target.open)months()});
function useOrder(w){
  if(w&&!periods()){want(['~months'],()=>{if(!periods())return;TRY=[...w];useOrder(w);KEPT=kept();MAPPED=MAPPED?'x':MAPPED;notices();draw();own()});return}
  S.w=w&&!same(w,SITE())?[...w]:null;if(S.w){delete S.f.held;delete S.f.moved;if([...SITEONLY,'gain','room'].includes(S.sort)&&S.sort!=='before'){S.sort='place';S.dir=1}}$('#f-worth').hidden=!!S.w||!ST;foldMoved();store.set('order',S.w?S.w.join():'');
  if(S.w){orderBy(S.w).forEach(([r],i)=>r.place=i+1);let p=0;L.rows.sort((a,b)=>a.place-b.place)}else{L.rows.forEach(r=>r.place=r.site);L.rows.sort((a,b)=>a.place-b.place)}
}
const shift=(i,d)=>{const n=[...TRY];if(n[i]+d<0||n[i]+d>100)return;let j=-1;n.forEach((v,k)=>{if(k!==i&&(d>0?v>=5&&(j<0||v>n[j]):v+5<=100&&(j<0||v<n[j])))j=k});if(j<0)return;n[i]+=d;n[j]-=d;TRY=n};
/* ---------- keeping a wish, its file, its link ---------- */
const COLW={over:'overview',ret:'returns',rule:'rules',grow:'growth'};
const query=(full=1)=>{const q=[];if(S.list!=='tm')q.push('list='+listWord(S.list));KS.filter(has).forEach(k=>q.push(k+'='+S.f[k].map(encodeURIComponent).join(',')));if(S.sort!=='place'||S.dir<0)q.push('order='+S.sort+(S.dir===C[S.sort].d?'':'-back'));if(full){if(S.cols!=='over')q.push('columns='+COLW[S.cols]);if(S.view==='map')q.push('view=map');if(S.map!=='size')q.push('map='+S.map);if(S.open)q.push('open='+encodeURIComponent(S.open))}return q.length?'?'+q.join('&'):''};
const RQ=()=>`${M.q} ${+M.q0+1} against ${M.q0}`,ONLY=(r,v)=>PART?'not read':v!=null?v:r.full?'':'counted for the 750 only';
const FILE=[['Companies of',()=>LISTS[S.list].n],['Symbol',r=>M.nc[r.s]||r.s],['Name',r=>r.n],['Sector',r=>r.sec],['Industries',r=>r.ind.map(i=>DATA.fine[i]).join('; ')],['Size',r=>r.size],['Place',r=>r.site],['Place a month ago',r=>r.before],['Place 2 months ago',r=>r.ago[L.k]?.[0]],['Place 3 months ago',r=>r.p3],['Place 6 months ago',r=>r.ago[L.k]?.[1]],['Place among those the rule counts',r=>r.sitepp],...['a month','2 months','3 months','6 months'].map((t,i)=>[`Place of those that passed ${t} ago`,r=>r.ago[L.k]?.[2+i]]),['Score',r=>r.score],['In the portfolio',r=>NOBOOK(L.k)?'not read':r.held?'yes':''],['Held since',r=>r.held?r.hsince:''],['Close Rs',r=>r.close],['Value Rs Cr',r=>r.value],['1 month %',r=>r.c1],['3 months %',r=>r.c3],['6 months %',r=>r.c6],['9 months %',r=>r.c9],['12 months %',r=>r.c12],['Against Nifty Total Market 1 month',r=>r.vs1],['Against Nifty Total Market 6 months',r=>r.vs6],['Against Nifty Total Market 12 months',r=>r.vs12],...P5.map(m=>[`Sharpe ${m} month${m>1?'s':''}`,r=>r['sh'+m]]),...P5.map(m=>[`Deepest fall ${m} month${m>1?'s':''} %`,r=>m===12?r.dd:r['dd'+m]]),['Periods scored',r=>r.per],['Days up in 6 months %',r=>r.pers],['One-year high Rs',r=>r.hi],['From one-year high %',r=>r.below],['Date of the high',r=>r.hdate],['New one-year highs in 1 month',r=>r.nh1],['New one-year highs in 3 months',r=>r.nh3],['Highest ever Rs',r=>r.evw&&r.evw!=='step'?'not certain':r.ev],['Highest since our closes of it begin Rs',r=>r.ev],['Date of that',r=>r.evd],['From it %',r=>r.ath],[`Against ${D50} %`,r=>r.d50],[`Against ${D200} %`,r=>r.d200],['Passes both filters',r=>r.passes?'yes':'no'],['Fails',r=>r.fails.join(' and ')],['Room before a selling limit %',r=>r.room],['New high in 20 trading days',r=>r.high],['New low in 20 trading days',r=>r.low],['Ordinary day %',r=>r.day],['Traded a day Rs Cr',r=>r.traded],['1.5 times as many shares as usual',r=>r.busy?'yes':''],['Quarter of sales and profit',()=>PART?'not read':RQ()],['Sales against a year ago %',r=>PART?'not read':r.sales],['Profit against a year ago % (without other income; lenders, insurers and holding companies as filed)',r=>PART?'not read':r.profit],['Why no profit growth',r=>r.profit_why||(r.profit==null&&!PART?'a loss, no result or too small a profit in one of the two years':'')],['Profit a share against a year ago %',r=>ONLY(r,r.share)],['Why no profit a share',r=>PART||r.share!=null||!r.full?'':r.share_why||r.profit_why],['Profit of each Rs 100 sold',r=>ONLY(r,r.keeps)],['Price to profit, as filed',r=>ONLY(r,r.tf)],['Price to profit, without other income',r=>r.full&&r.times!=null&&r.times_kind?r.times_kind==='lender'?'as filed: a lender':'as filed: its investments are its business':r.times_wo&&!PART?'not clear: '+r.times_wo:ONLY(r,r.timesx)],['Why no price to profit',r=>({oneoff:'one-off: a loss without other income',loss:'a loss over four quarters'})[r.times_why]||r.times_why||(r.full?'':'counted for the 750 only')],['Filled closes %',r=>r.filled],['Marks',r=>r.marks.join('; ')],['Stuck since',r=>r.since],['Best mix',r=>r.mix],['Prices of',()=>M.asof]];
const cols4=()=>S.w?[...FILE.slice(0,6),['Your own order',r=>r.place],...FILE.slice(6)]:FILE;
/* the decimals of each column are the page's own; a figure may come with more, for the page rounds it when it shows it (book_figures.to_show) */
const DP=h=>/^Score/.test(h)?4:/^Sharpe/.test(h)?3:/ Rs$/.test(h)?2:1;
const csv=()=>{const FILE=cols4(),q=v=>v==null?'':/[",\n]/.test(v)?`"${String(v).replace(/"/g,'""')}"`:String(v);return'\ufeff'+[FILE.map(f=>q(f[0])).join(','),...FIT.map(r=>FILE.map(f=>{const v=f[1](r);return q(typeof v==='number'?+v.toFixed(DP(f[0])):v)}).join(','))].join('\r\n')};
const file=()=>want(L.rows.map(r=>r.s),()=>{if(!L.rows.every(r=>filled(r.s)))return tell('The file could not be made just now: a part of its figures did not come. Try it once more in a minute.');save1()});
function save1(){const a=el('a');a.href=URL.createObjectURL(new Blob([csv()],{type:'text/csv'}));a.download=`screener_${{tm:'total-market',n1000:'nifty-1000',n500:'nifty-500',small:'smaller-companies'}[S.list]}_${M.asof}_${FIT.length}_${pl(FIT.length,'share','shares')}.csv`;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),4e3);tell(`The file holds ${nk(FIT.length)} ${pl(FIT.length,'share','shares')} and ${cols4().length} columns.`)}
let telling=0;const tell=(t,undo)=>{const e=$('#told');e.textContent=t;if(undo)e.insertAdjacentHTML('beforeend',` <button type="button" class="tx" data-do="${undo}">Undo</button>`);e.toggleAttribute('aria-hidden',!undo);e.classList.toggle('act',!!undo);e.classList.add('on');clearTimeout(telling);telling=setTimeout(()=>e.classList.remove('on'),undo?9e3:3600);$('#say').textContent=t};
/* a second wish takes the place of the first, and says so; the first can be had back. The order it was kept in is kept with it: only in that order can new and gone be counted */
let BEFORE='';
const words=st=>KS.filter(k=>st.f[k]?.length).map(k=>K[k].c(st.f[k])).join(', ')||'All shares';
const keep=()=>{let old=null;BEFORE=store.get('wish')||'';try{old=JSON.parse(BEFORE||'null');if(old?.q)old.q=old.q.replace(/\blist=n1000\b/,'list=nifty1000')}catch{}
  const q=query(0);store.set('wish',JSON.stringify({q,on:M.asof,s:FIT.map(r=>r.s),w:S.w}));
  old&&old.q!==q?tell(`Kept in place of: ${words(read(new URLSearchParams(old.q)))}.`,'unkeep'):tell('Kept in this browser. Next time: how many are new, how many gone.')};
/* ---------- a kept wish, and a day whose closes have not come in: they are late from nine the next morning (as on Data), unless newer figures are on their way ---------- */
const LATE=!FIGURES._busy&&Date.now()>Date.parse(M.next+'T09:00:00+05:30')+864e5;
function kept(){
  let w=null;try{w=JSON.parse(store.get('wish')||'null')}catch{}
  if(!Array.isArray(w?.s)||typeof w.q!=='string'||!w.on||w.w&&!periods())return null;const st=read(new URLSearchParams(w.q)),l=listOf(st.list),own=w.w?new Map(orderBy(w.w,l).map(([r],i)=>[r.s,i+1])):null,now=l.rows.filter(r=>fits({...r,place:own?own.get(r.s):r.site},st.f)).map(r=>r.s),a=new Set(w.s),b=new Set(now);
  return{...w,st,n:now.length,fresh:new Set(now.filter(s=>!a.has(s))),gone:w.s.filter(s=>!b.has(s)),words:words(st),show:0};
}
function notices(){
  const out=[];
  if(LATE)out.push(`<div class="box"><svg class="ic"><use href="#i-care"/></svg><div><p><b>${Date.now()>Date.parse(M.next+'T09:00:00+05:30')+4*864e5?'Several trading days late.':'One trading day late.'}</b> The closes of ${wday(M.next)}, ${longDay(M.next)}, have not come in. Every price, place and change here is of ${longDay(M.asof)} until they do.</p></div></div>`);
  const miss=(h,t)=>out.push(`<div class="box"><svg class="ic"><use href="#i-care"/></svg><div><p><b>${h}</b> ${t}</p></div></div>`);
  const gone=Object.keys(LISTS).filter(k=>!DATA.lists[k]);
  if(LATER)miss(`${LISTS[LATER].n} ${LATER==='small'?'are':'is'} still being read.`,'Until then this is Total Market; the page changes by itself.');
  if(gone.length&&!M.part)miss(`${gone.length>1?cap(num(gone.length))+' groups of companies':LISTS[gone[0]].n} cannot be read.`,`${cap(orList(gone.map(k=>LISTS[k].n)))} ${gone.length>1?'are':'is'} left out until ${gone.length>1?'they':'it'} can; what stands here is of ${longDay(M.asof)}, as always.`);
  if(M.nobook.length)miss(M.nobook.length===Object.keys(DATA.lists).length?'The portfolios cannot be read.':`The portfolio of ${orList(M.nobook.map(k=>LISTS[k].n))} cannot be read.`,`Now the page does not know which shares it holds, so none is marked in orange; prices, places and the rule’s filters are those of ${longDay(M.asof)}, as always.`);
  if(LOST.length)miss(`This link asks for ${and([...new Set(LOST)].slice(0,4).map(x=>`“${el('i','',x.slice(0,40)).innerHTML}”`))}, which ${LOST.length>1?'are no choices':'is no choice'} here.`,'It was left out of the choice below.');
  if(PART)miss('Sales and profit are missing.',`They could not be read just now, so their columns, filters and maps are left out; prices, places and the rule’s filters are those of ${longDay(M.asof)}, as always.`);
  if(KEPT)out.push(`<div class="kept"><p><b>Your choice: ${KEPT.words}${KEPT.st.list===S.list?'':{tm:' of Total Market',n1000:' of the Nifty 1000',n500:' of the Nifty 500',small:' of the smaller companies'}[KEPT.st.list]}.</b> ${KEPT.on===M.asof?`Kept at the closes of ${longDay(KEPT.on)}: the next closes will show who is new and who is gone.`:`Since you kept it, at the closes of ${longDay(KEPT.on)}: ${KEPT.fresh.size} new, ${KEPT.gone.length} gone.`}${KEPT.w?' In your own order.':''}</p><p class="kacts">${KEPT.fresh.size?`<button type="button" class="tx" data-do="knew">Show what is new</button>`:''}${KEPT.gone.length?`<button type="button" class="tx" data-do="kgone">Show what is gone</button>`:''}<button type="button" class="tx" data-do="kall">Show all ${KEPT.n}</button><button type="button" class="tx" data-do="kforget">Forget</button></p></div>`);
  $('#notices').innerHTML=out.join('');
}
/* ---------- the address: read once, written after every change ---------- */
/* the words these sizes had here until 30 December: a link or a kept wish of before still opens */
const OLDSIZE={'50 largest':'Nifty 50','middle 150':'Midcap 150','small 250':'Smallcap 250','micro 250':'Microcap 250'};
const LONG={'automobile and auto components':'Automobiles','fast moving consumer goods':'Everyday goods','consumer durables':'Household goods','realty':'Property','information technology':'Technology','financial services':'Finance','capital goods':'Capital goods','consumer services':'Consumer services','metals & mining':'Metals and mining','oil, gas & consumable fuels':'Oil and gas','oil gas & consumable fuels':'Oil and gas','telecommunication':'Telecom','construction materials':'Building materials','media, entertainment & publication':'Media','media entertainment & publication':'Media','forest materials':'Forest products'};
/* what the address asks for and is no choice here: told above the list until the reader makes a choice of his own */
let LOST=[];
/* the names of a choice, commas between; a name that holds a comma itself ("Gems, Jewellery And Watches") is taken whole */
function namesIn(v,known){const out=[];let r=v.trim();while(r){const t=r.toLowerCase(),n=known.filter(x=>t===x||t.startsWith(x+',')).sort((a,b)=>b.length-a.length)[0],l=n?n.length:(t+',').indexOf(',');out.push(r.slice(0,l).trim());r=r.slice(l+1).trim()}return out}
function read(q){
  const st={list:DATA.lists[listAsked(q.get('list')||q.get('sys'))]?listAsked(q.get('list')||q.get('sys')):'tm',f:{},lost:q.get('list')&&!listAsked(q.get('list'))?[q.get('list')]:[]},l=listOf(st.list),bare={size:l.sizes,sector:l.secs.map(s=>s[0]),industry:DATA.fine,mine:['1'],mix:l.full?['1']:[],held:['1'],busy:['1'],since:['new']};
  const opt={place:['20','50','100','200','300'],moved:['new','left'],high:['2','5','10','20','10-20','o20'],fresh:['high','low'],ahead:M.ix[1]==null?[]:['1','6','12'],sales:['10','20','50','d'],profit:['10','20','50','d'],times:[...BANDS.map(b=>b[0]),'none'],traded:['5','10','30','100'],rule:['pass','fail','high','average'],marks:['without','only'],...bare};
  ['c1','c3','c6','c12'].forEach(k=>opt[k]=['u10','u25','u50','u100','d']);
  KS.forEach(k=>{const v=q.get(k);if(!v)return;const a=namesIn(v,[...opt[k].map(o=>o.toLowerCase()),...k==='sector'?Object.keys(LONG):[]]).map(x=>k==='size'?OLDSIZE[x.trim().toLowerCase()]||x:x).map(x=>LONG[x.trim().toLowerCase()]&&k==='sector'?LONG[x.trim().toLowerCase()]:opt[k].find(o=>o.toLowerCase()===x.trim().toLowerCase())||void st.lost.push(x.trim())).filter(Boolean);if(a.length)st.f[k]=K[k].many?[...new Set(a)]:[a[0]]});
  return st;
}
/* Back undoes the last choice. Every choice is a step of its own in the browser's history: a filter, an order, a list, a set of columns, a card opened, a jump to a part of the page; on the phone all that was
   chosen in the sheet is one. The address holds the whole choice, so a step back only has to read it again. A card that is shut, a sheet that is left as it was, take their step with them: so the reader
   is back where he came from after no more steps than he took. No step: typing, more rows, a tick, another row in place of the open one.
   Of each entry: key, the choice without the open row; open; kind: 'step', 'card', 'sheet', 'jump'; y, where the reader stood */
history.scrollRestoration='manual';
let LOCK=1,SIL=0;const now=()=>history.state||{},keyOf=()=>query().replace(/[?&]open=[^&]*$/,'')+'~'+(S.w||'');
/* the first part holds one list only: a link to another one keeps its address, and leads there when the rest has come */
let LATER=M.part&&!DATA.lists[listAsked()]?listAsked():null;
const write=(o,push)=>{if(push){LATER=null;if(LOST.length){LOST=[];notices()}}history[push?'pushState':'replaceState']({...o,key:keyOf(),open:S.open||null,w:S.w,shown:S.shown,list:S.list},'',LATER||LOST.length?location.href:query()||location.pathname)};
const stepOff=()=>{SIL=1;history.back()},stood=()=>history.replaceState({...now(),y:Y0},'');
/* where the reader stood when he chose: before anything is drawn anew, and the page perhaps shorter */
let Y0=0;QUEUE.do($('#bar'),()=>{Y0=scrollY});['click','change','submit','keydown'].forEach(t=>addEventListener(t,()=>{Y0=scrollY},true));
function save(x={}){
  if(SIL)return;const h=now(),op=S.open||null,same=h.key===keyOf();
  if(LOCK||h.kind==='sheet'||same&&op===h.open||same&&op&&h.open)return write({...h,...x});
  if(same&&!op)return h.kind==='card'?stepOff():write({...h,...x});
  stood();write({kind:same?'card':'step',...x},1);
}
const jump=id=>{stood();write({kind:'jump'},1);land(id)};
addEventListener('popstate',()=>{
  if(SIL){SIL=0;save();return}
  if(location.hash.length>1){const id=location.hash.slice(1);write({kind:'jump'});land(id);return}
  const h=now(),was=S.open;LOCK=1;if($('#sheet').open)$('#sheet').close();unpop();
  if(h.key!==keyOf()){const l=S.list,w=String(S.w||'');fromAddress(new URLSearchParams(location.search));S.shown=h.shown||50;TRY=[...(h.w||SITE())];useOrder(h.w||null);if(S.list!==l||String(S.w||'')!==w){MAPPED=MAPPED?'x':MAPPED;folds1();own();notices()}draw()}
  else if((h.open||null)!==(was||null)){S.open=h.open||null;table()}
  if(h.y!=null){quiet=performance.now()+300;scrollTo({top:h.y,behavior:'instant'})}
  if(was&&!S.open){roving(was);$(`#bd tr.r[data-s="${CSS.escape(was)}"]`)?.focus({preventScroll:true})}
  LOCK=0;write(h);listKeep(S.list);here();
});
/* the open row closes; its line comes back into sight if the card had pushed it off */
function shut(){const s=S.open;if(!s)return;toggle(s);const t=$(`#bd tr.r[data-s="${CSS.escape(s)}"]`);if(!t)return;const y=t.getBoundingClientRect().top,top=(parseFloat(getComputedStyle($('#th th')).top)||0)+$('#th').offsetHeight+6;if(y<top){quiet=performance.now()+300;scrollBy({top:y-top,behavior:'instant'})}}
/* everything the address holds, into the state; what is missing today is asked for no more, whatever the address says */
function fromAddress(q){
  const st=read(q),o=q.get('order')||'',k=o.replace(/-back$/,'');/* until the list asked for has come nothing can be called missing: this runs again then */LOST=LATER?[]:st.lost.filter(Boolean);S.list=st.list;S.f=st.f;L=listOf(S.list);S.sort='place';S.dir=1;
  if(C[k]&&(k!=='mix'||L.full)){S.sort=k;S.dir=/-back$/.test(o)?-C[k].d:C[k].d}else if(has('mix'))S.sort='mix';
  S.cols=Object.keys(COLW).find(k=>COLW[k]===q.get('columns'))||'over';S.map=MAP[q.get('map')]?q.get('map'):'size';S.view=q.get('view')==='map'?'map':'table';const op=q.get('open')?.toUpperCase();S.open=op&&L.by.has(op)?op:null;
  if(PART){['sales','profit','times'].forEach(k=>{S.f[k]=[]});if(/^(sales|profit|times|share|keeps)$/.test(S.sort)){S.sort='place';S.dir=1}if(S.cols==='grow')S.cols='over'}
  if(NOBOOK(S.list)){S.f.held=[];if(S.sort==='room'){S.sort='place';S.dir=1}}
  S.f=Object.fromEntries(Object.entries(S.f).filter(([,v])=>v.length));
}
/* the tab of the part that stands on the screen, after a jump, a step back and a change of table and map: the map chosen first makes the top of the page the map's */
function here(){$('#list').dataset.stop=S.view==='map'?'map':'list';const y=innerHeight*.455,e=$$('[data-stop]').find(e=>{const r=e.getBoundingClientRect();return r.top<=y&&r.bottom>y});if(e)$$('.stops a').forEach(a=>{if(a.hash==='#'+e.dataset.stop)a.setAttribute('aria-current','true');else a.removeAttribute('aria-current')})}
/* ---------- one drawing of everything that follows the wish ---------- */
let TIME=0;
function draw(){
  /* the way on opens the same list there */
  $('#to-actions').href='actions'+(S.list==='tm'?'':'?list='+listWord(S.list))+'#tonight';
  const t=performance.now();recount();lineUnder();headline();fbar();chosen();table();bet();drawMap();if($('#sheet').open)sheet();
  document.body.dataset.cols=S.cols;document.body.classList.toggle('wished',wished());document.body.classList.toggle('asmap',S.view==='map');$$('#maps input').forEach(i=>i.checked=i.value===S.map);$$('#sets input').forEach(i=>i.checked=i.value===S.cols);$$('#lists input').forEach(i=>i.checked=i.value===S.list&&!LATER);
  $('#mapfirst').textContent=S.view==='map'?'Table on top again':'Put the map under the filters';$('#mapfirst').hidden=phone.matches;const m=$('#map'),r=$('#rows');if(S.view==='map'?m.nextElementSibling!==r:r.nextElementSibling!==m)S.view==='map'?r.before(m):r.after(m);
  save();TIME=performance.now()-t;
}
function go(say){S.shown=50;S.open=null;const y=$('#rows').getBoundingClientRect().top;draw();if(y<0&&!$('#sheet').open)$('#list').scrollIntoView({block:'start',behavior:'instant'});$('#say').textContent=(say||'')+(FIT.length?`${nk(FIT.length)} of ${nk(L.N)} shares fit`:'nothing fits')}
/* what is under the finger stays there while the rest is drawn anew; the keyboard stays on its key */
function steady(sel,fn){const a=$(sel),y=a?.getBoundingClientRect().top;fn();const b=$(sel);if(a&&b){const d=b.getBoundingClientRect().top-y;if(Math.abs(d)>.5){quiet=performance.now()+300;scrollBy({top:d,behavior:'instant'})}}return b}
/* a press in the sheet changes the numbers in the chips above it and with them their rows: the pressed one stays under the finger (S1) */
const inPlace=(t,sel,fn)=>{const on=!!t.closest('#sheet'),y=t.getBoundingClientRect().top;fn();const b=on&&$(sel,$('#sheet'));if(b)$('#shin').scrollTop+=b.getBoundingClientRect().top-y};
function set(k,v){const c=S.f[k]||[],on=c.includes(v);S.f[k]=on?c.filter(x=>x!==v):K[k].many?[...c,v]:[v];if(!S.f[k].length)delete S.f[k]}
const reSort=k=>{const c=C[k];if(S.sort===k){if(S.dir===c.d)S.dir=-c.d;else if(k==='place')S.dir=1;else{S.sort='place';S.dir=1}}else{S.sort=k;S.dir=c.d}};
/* the key pressed, where it can be seen; the phone has the filters in another place */
const refocus=(root,q)=>{const e=$(q,root)?.offsetParent?$(q,root):$$(q).find(x=>x.offsetParent)||(root===document||root===$('#sheet')?null:$('#chosen button')||$('#openf'));if(e)e.focus({preventScroll:true})};
const clear=()=>{S.f={};S.sort='place';S.dir=1;if(KEPT)KEPT.show=0};
function toggle(s){if(S.open!==s&&!filled(s))return want([s],()=>filled(s)&&toggle(s));const sel=`#bd tr.r[data-s="${CSS.escape(s)}"]`,on=S.open===s;S.open=on?null:s;const b=steady(sel,()=>{table();save()});roving(s);if(b)$(sel).focus({preventScroll:true});$('#say').textContent=on?'Closed':BASE.get(s).n+': opened'}
const leave=s=>save({y:scrollY,row:s});
const setList=k=>{LATER=null;S.list=k;L=listOf(k);TRY=[...(S.w||M.weights)];useOrder(S.w);const f={};Object.entries(S.f).forEach(([q,v])=>{const l=q==='size'?v.filter(x=>L.sizes.includes(x)):q==='mix'&&!L.full?[]:q==='held'&&!oursL()||q==='times'&&!L.some?[]:v;if(l.length)f[q]=l});S.f=f;if(S.sort==='mix'&&!L.full){S.sort='place';S.dir=1}folds1();own();notices()};
/* ---------- touch, mouse and keys ---------- */
document.addEventListener('click',e=>{
  const t=e.target.closest('[data-k],[data-r],[data-tab],[data-drop],[data-do],[data-g],[data-sort],[data-more],[data-flag],[data-go],[data-hit],[data-sheet],[data-wish],[data-pre],[data-step],[data-hold],[data-take],a[href^="#"]');
  if(popFor&&!(t&&(t.dataset.flag||t.dataset.sort)))unpop();
  if(!e.target.closest('.find'))$('#found').hidden=true;
  if(!t){const r=e.target.closest('#bd tr.r');if(r&&!getSelection().toString())toggle(r.dataset.s);return}
  const d=t.dataset,inSheet=!!t.closest('#sheet');
  if(d.go){leave(d.go);return}
  if(d.hold)return;
  if(d.take){take({s:d.take});return}
  if(d.k){inPlace(t,`[data-k="${d.k}"][data-v="${CSS.escape(d.v)}"]`,()=>{set(d.k,d.v);go()});refocus(inSheet?$('#sheet'):$('#fb'),`[data-k="${d.k}"][data-v="${CSS.escape(d.v)}"]`)}
  else if(d.r){const w=READY()[+d.r],on=onReady(w);Object.keys(w.f).forEach(k=>delete S.f[k]);if(on){if(w.sort&&S.sort===w.sort){S.sort='place';S.dir=1}}else{Object.assign(S.f,JSON.parse(JSON.stringify(w.f)));if(w.sort){S.sort=w.sort;S.dir=1}}inPlace(t,`[data-r="${d.r}"]`,()=>go());refocus(inSheet?$('#sheet'):$('#fb'),`[data-r="${d.r}"]`)}
  else if(d.tab){S.group=d.tab;fbar();refocus(document,'#fa-'+d.tab)}
  else if(d.drop){delete S.f[d.drop];if(d.drop==='mix'){S.sort='place';S.dir=1}go();refocus(document,'#chosen button');/* the last one is gone: the keys go to the list (S464) */if(document.activeElement===document.body)$('#list').focus({preventScroll:true})}
  else if(d.g){if(d.g==='more')d.g=G.find(g=>KS.some(k=>has(k)&&K[k].g===g.id))?.id||'ready';if(d.g==='order'){if(!barQ.matches)openSheet('order');else{const h=$(`#th [data-sort="${S.sort}"]`);if(h)pop(h,'<b>The order.</b> Press the head of a column to change it. Press it again to turn it round.','order')}}else if(!barQ.matches)openSheet(d.g);else{S.group=d.g;fbar();if(t.closest('details'))$('#list').scrollIntoView({block:'start',behavior:'instant'});$('#fb button')?.focus({preventScroll:true})}}
  else if(d.sort){const k=d.sort;if(d.first!=null){S.sort=k;S.dir=C[k].d;S.shown=50;inPlace(t,`[data-sort="${k}"]`,draw);refocus($('#sheet'),`[data-sort="${k}"]`)}else{reSort(k);S.shown=50;S.open=null;const y=$('#tb').getBoundingClientRect().top;draw();if(y<-40)$('#rows').scrollIntoView({block:'start',behavior:'instant'});const h=$(`#th [data-sort="${k}"]`);if(h){h.focus({preventScroll:true});if(e.detail===0||touch||lastTouch)pop(h,headNote(k),k)}$('#say').textContent=orderWords()}}
  else if(d.more){const n=S.shown;S.shown=d.more==='all'?FIT.length:S.shown+50;const y=scrollY;table();save();scrollTo({top:y,behavior:'instant'});const r=$$('#bd tr.r')[n];if(r&&e.detail===0){roving(r.dataset.s);r.focus()}}
  else if(d.flag){if(popFor===d.flag){unpop();return}pop(t,`<b>${BASE.get(d.flag).n}</b><ul>${L.by.get(d.flag).marks.map(m=>`<li>${markSay(m)}</li>`).join('')}</ul>`,d.flag)}
  else if(d.hit)take(HITS[+d.hit]);
  else if(d.sheet)openSheet(d.sheet);
  else if(d.wish){const[k,v]=d.wish.split('=');clear();S.f[k]=[v];S.view='table'/* the button promises the table */;go();$('#list').scrollIntoView({block:'start',behavior:'instant'})}
  else if(d.pre){TRY=[...(PRE[+d.pre][1]||SITE())];months();steady(`[data-pre="${d.pre}"]`,own);refocus(document,`[data-pre="${d.pre}"]`);sayOrder()}
  else if(d.step){const[i,v]=d.step.split(',').map(Number);shift(i,v);months();steady(`[data-step="${d.step}"]`,own);refocus(document,`[data-step="${d.step}"]`);sayOrder()}
  else if(d.do==='lists')jump('f-lists');
  else if(d.do==='mapfirst'){S.view=S.view==='map'?'table':'map';if(MAPPED===null)MAPPED=0;draw();if(DIRTY)drawMap(1);if(S.view==='map')$('#list').scrollIntoView({block:'start',behavior:'instant'});else $('#map').scrollIntoView({block:'start',behavior:'instant'});$('#mapfirst').focus({preventScroll:true});here();$('#say').textContent=S.view==='map'?'The map stands first now':'The table stands first now'}
  else if(d.do==='find'){$('#list').scrollIntoView({block:'start',behavior:'instant'});$('#find').focus({preventScroll:true})}
  else if(d.do==='clear'){clear();go();if(!inSheet)refocus($('#fa'),'#fa [aria-selected=true]')}
  else if(d.do==='close')$('#sheet').close();else if(d.do==='shut')shut();
  else if(d.do==='file')file();else if(d.do==='keep')keep();
  else if(d.do==='link'){const a=new URL(location.href);if(!a.searchParams.has('list'))a.searchParams.set('list',listWord(S.list));const u=a.href;(navigator.clipboard?.writeText(u)||Promise.reject()).then(()=>tell('The link is copied: it opens this choice, at the newest prices.'),()=>tell('The address of this page opens this choice, at the newest prices: copy it from the top of the browser.'))}
  else if(d.do==='use'){steady('#f-order [data-do="use"]',()=>{useOrder(TRY);S.sort='place';S.dir=1;MAPPED=MAPPED?'x':MAPPED;notices();draw();if(DIRTY)drawMap(1);folds1();own()});refocus($('#f-order'),'[data-do="site"]');tell('The shares now stand in your own order.')}
  else if(d.do==='site'){const f=!!t.closest('#f-order');steady(f?'#f-order [data-do="site"]':'#rows',()=>{TRY=[...SITE()];useOrder(null);MAPPED=MAPPED?'x':MAPPED;notices();draw();if(DIRTY)drawMap(1);folds1();own()});if(f)refocus($('#f-order'),'[aria-pressed="true"]');tell('Back to the site’s own order.')}
  else if(d.do==='unlose'){const o=JSON.parse(WAS);if(o.list!==S.list)setList(o.list);S.f=o.f;S.sort=o.sort;S.dir=o.dir;go();tell('Your choice is back.')}
  else if(d.do==='unkeep'){store.set('wish',BEFORE);tell('The choice kept before is back.')}
  else if(d.do==='knew'){inOrder();apply(KEPT.st);S.f.since=['new'];KEPT.show=1;go()}
  else if(d.do==='kall'){inOrder();apply(KEPT.st);KEPT.show=1;go()}
  else if(d.do==='kgone'){const go=()=>pop(t,`<b>Gone since ${longDay(KEPT.on)}</b><ul>${KEPT.gone.map(goneNow).join('')}</ul>`,'gone');KEPT.gone.every(s=>BASE.has(s))?go():want(['~names'],()=>{theNames();go()})}
  else if(d.do==='kforget'){if(!KEPT.ex)store.set('wish','');KEPT=null;delete S.f.since;notices();draw()}
  else if(t.matches('a[href^="#"]')&&!e.defaultPrevented){e.preventDefault();const id=t.getAttribute('href').slice(1);if(id==='list'&&S.view==='map'){S.view='table';draw()}if(inSheet){$('#sheet').close();setTimeout(()=>jump(id),140)}else jump(id)}
});
/* a kept wish opens in the order it was kept in */
/* where a share stands that no longer fits the kept choice: it may have left the list, or all of them */
const goneNow=s=>{const t=ROWS['~names'],two=t?.two.find(q=>q.typed===s),as=BASE.has(s)?[]:two?two.into:t?.oc[s]?[t.oc[s]]:[],p=listOf(KEPT.st.list).by.get(s)?.place,o=NM?.NO.get(s);
  return`<li>${BASE.get(s)?.n||o?.n||two?.name||BASE.get(as[0])?.n||s}: ${p?'now '+ord(p):BASE.has(s)?'no longer among these companies':o?.gone?'not traded now':as.length?'now traded as '+and(as):'now in none of our four groups'}</li>`};
const inOrder=()=>{const w=KEPT.w||null;if(String(w)===String(S.w))return;if(KEPT.st.list!==S.list)setList(KEPT.st.list);TRY=[...(w||SITE())];useOrder(w);MAPPED=MAPPED?'x':MAPPED;own()};
const apply=st=>{if(st.list!==S.list)setList(st.list);S.f=JSON.parse(JSON.stringify(st.f));S.sort='place';S.dir=1};
const land=id=>{const d=document.getElementById(id);if(!d)return;if(d.tagName==='DETAILS')d.open=true;d.scrollIntoView({block:'start',behavior:d.tagName==='DETAILS'?'instant':'auto'});const s=$('summary',d),to=!s||s.getClientRects().length?s||d:$('.deskhead',d)||d;/* wide, a fold stands open under a heading and its own line is not drawn: then the heading takes the keys */if(to!==s&&to.tabIndex<0)to.tabIndex=-1;to.focus({preventScroll:true});
  /* what is drawn late above it (the map) may push it away: for most of a second it is brought back, unless the reader has moved */
  if(d.tagName==='DETAILS'){const at=d.getBoundingClientRect().top,t0=performance.now(),C=new AbortController(),hold=()=>{if(C.signal.aborted)return;if(Math.abs(d.getBoundingClientRect().top-at)>3)d.scrollIntoView({block:'start',behavior:'instant'});/* on a slow phone the map may take longer than that: it waits for it */const t=performance.now()-t0;if(t>800&&(MAPPED!==null||t>5000))return C.abort();setTimeout(hold,50)};
    ['wheel','touchstart','pointerdown','keydown','click','input','popstate'].forEach(t=>addEventListener(t,e=>{if(e.timeStamp>t0)C.abort()},{passive:true,capture:true,signal:C.signal}));setTimeout(hold,50)}};
let lastTouch=false;addEventListener('pointerdown',e=>{lastTouch=e.pointerType!=='mouse'},{passive:true,capture:true});
addEventListener('keydown',e=>{
  if(e.key==='Escape'){if(popFor)unpop();else if(S.open&&!$('#sheet').open&&!$(':popover-open')&&!e.target.closest?.('input[type=search],input[type=text],.scrub')){e.preventDefault();shut()}return}
  const w=e.target.closest?.('.w');if(w&&(e.key==='Enter'||e.key===' ')){e.preventDefault();w.click();return}
  const tab=e.target.closest?.('#fa [role=tab]');if(tab&&/^Arrow(Left|Right)$|^Home$|^End$/.test(e.key)){e.preventDefault();const i=G.findIndex(g=>g.id===S.group),n=e.key==='Home'?0:e.key==='End'?G.length-1:(i+(e.key==='ArrowRight'?1:-1)+G.length)%G.length;S.group=G[n].id;fbar();$('#fa-'+S.group).focus({preventScroll:true});return}
  const r=e.target.closest?.('#bd tr.r');if(!r||e.target!==r)return;const all=$$('#bd tr.r'),i=all.indexOf(r),to=n=>{const x=all[Math.max(0,Math.min(all.length-1,n))];e.preventDefault();roving(x.dataset.s);x.focus({preventScroll:true});const b=x.getBoundingClientRect(),top=(parseFloat(getComputedStyle($('#th th')).top)||0)+$('#th').offsetHeight+6;if(b.top<top)scrollBy({top:b.top-top,behavior:'instant'});else if(b.bottom>innerHeight-70)scrollBy({top:b.bottom-innerHeight+70,behavior:'instant'})};
  if(e.key==='ArrowDown')to(i+1);else if(e.key==='ArrowUp')to(i-1);else if(e.key==='Home')to(0);else if(e.key==='End')to(all.length-1);else if(e.key==='Enter'||e.key===' '||!(e.altKey||e.ctrlKey||e.metaKey)&&e.key===(r.getAttribute('aria-expanded')==='true'?'ArrowLeft':'ArrowRight')){e.preventDefault();toggle(r.dataset.s)}
});
/* the mouse rests on a head: its explanation */
let hov=0;$('#tb').addEventListener('pointerover',e=>{if(e.pointerType!=='mouse')return;const h=e.target.closest('#th [data-sort]');clearTimeout(hov);if(h)hov=setTimeout(()=>h.isConnected&&pop(h,headNote(h.dataset.sort),h.dataset.sort),280);else if(!e.target.closest('[data-flag]'))goes()});
$('#tb').addEventListener('pointerleave',()=>{clearTimeout(hov);goes()});
$('#th').addEventListener('focusin',e=>{const h=e.target.closest('[data-sort]');if(h&&h.matches(':focus-visible'))pop(h,headNote(h.dataset.sort),h.dataset.sort)});
$('#th').addEventListener('focusout',()=>{if(C[popFor])unpop()});
addEventListener('scroll',()=>{if(popFor&&performance.now()>quiet)unpop()},{passive:true});
document.addEventListener('change',e=>{const t=e.target;
  if(t.name==='list'){setList(t.value);go(LISTS[t.value].n+': ');listKeep(t.value)/* after the step is made: before it, the entry one goes Back to took the new list (S8) */}
  else if(t.name==='cols'){S.cols=t.value;const y=$('#sets').getBoundingClientRect().top;const c=cols();unpop();table();save();document.body.dataset.cols=S.cols;$('#say').textContent=c.map(k=>C[k].h).join(', ')}
  else if(t.name==='map'){steady(`#maps input[value="${t.value}"]`,()=>{S.map=t.value;drawMap(1);save()});$('#say').textContent='Now showing '+MAP[S.map].t}
  else if(t.dataset.hold){const s=t.dataset.hold;t.checked?mine.add(s):mine.delete(s);keepMine(M.asof);$(`#bd tr.r[data-s="${CSS.escape(s)}"]`)?.classList.toggle('my',t.checked);steady(`[data-hold="${CSS.escape(s)}"]`,table);refocus(document,`[data-hold="${CSS.escape(s)}"]`);if(MAPPED)$('#c-map')._paint();fbar();$('#say').textContent=t.checked?'Ticked: it is ringed on the map and stands in “Shares I hold”':'Tick taken away'}
});
document.addEventListener('submit',e=>{const f=e.target.closest('[data-paste]');if(!f)return;e.preventDefault();const v=$('input',f).value.split(/[,;\n\t]+/).map(x=>x.trim()).filter(Boolean),bad=[];if(!v.length)return;/* the names are read before one is looked up (S14) */want(['~names'],()=>{v.forEach(x=>{const h=BASE.has(x.toUpperCase())?{k:x.toUpperCase()}:hunt(x).find(h=>BASE.has(h.k));h?mine.add(h.k):bad.push(x)});keepMine(M.asof);go();const say=[v.length>bad.length?`${v.length-bad.length} added, kept in this browser.`:'',bad.length?`Not found: ${bad.join(', ')}.`:''].filter(Boolean).join(' ');tell(say);/* the sheet lies over that notice: there it stands under the field (S15) */const at=$('#sheet').open&&$('#sheet [data-paste]');if(at){const p=el('p');p.className='fine';p.textContent=say;at.after(p)}})});
const fi=$('#find');fi.addEventListener('input',found);fi.addEventListener('focus',()=>{if(fi.value)found()});
fi.addEventListener('keydown',e=>{if(e.key==='ArrowDown'&&HITS.length){e.preventDefault();mark(cur+1)}else if(e.key==='ArrowUp'&&HITS.length){e.preventDefault();mark(cur-1)}else if(e.key==='Enter'){e.preventDefault();if(ASK&&cur<0)$('#say').textContent='Which one do you mean?';else if(!HITS.length&&fi.value.trim())$('#say').textContent=UNKNOWN;else take(HITS[Math.max(0,cur)])}else if(e.key==='Escape'){fi.value='';found()}});
$('#found').addEventListener('pointerdown',e=>e.preventDefault());
$('#openf').addEventListener('click',()=>openSheet(KS.filter(has).map(k=>K[k].g)[0]||'size'));
$('#sheet').addEventListener('click',e=>{if(e.target===e.currentTarget)e.currentTarget.close()});
/* Show, the cross and a touch beside the sheet keep what was chosen in it; Back and Escape leave it as it was before */
$('#sheet').addEventListener('cancel',e=>{e.preventDefault();history.back()});
$('#sheet').addEventListener('close',()=>{const h=now();if(h.kind!=='sheet')return;if(h.was===keyOf()+'|'+(S.open||''))return stepOff();write({...h,kind:'step'});if($('#rows').getBoundingClientRect().top<0)$('#list').scrollIntoView({block:'start',behavior:'instant'})});
addEventListener('pagehide',()=>leave(S.open));
/* ---------- the start ---------- */
(function start(){
  fromAddress(Q);
  if(PART)$('#sets [value=grow]').closest('label').hidden=true;
  KEPT=kept();
  const w=(store.get('order')||'').split(',').map(Number);if(w.length===5&&w.reduce((a,b)=>a+b,0)===100){TRY=w;useOrder(w)}
  /* a choice kept in an order of his own, while the page stands in the site's: its line needs the five periods too */
  else if(!KEPT&&/"w":\[/.test(store.get('wish')||''))want(['~months'],()=>{KEPT=kept();if(KEPT)still(notices)});
  const h=history.state;if(h?.shown)S.shown=h.shown;
  if(has('sector')&&!barQ.matches===false)S.group='sector';else{const g=KS.filter(has)[0];if(g&&g!=='size')S.group=K[g].g}
  put('asof',day(M.asof,{wd:1})+`<span class="wide"> ${M.asof.slice(0,4)}</span>`);if(LATE){const a=$('.asof a');a.classList.add('old');a.insertAdjacentHTML('afterbegin',ico('care'))}
  $$('[name=list]').forEach(i=>{i.disabled=!DATA.lists[i.value];i.closest('label').classList.toggle('off',i.disabled)});
  $$('[data-n]').forEach(e=>e.textContent=DATA.lists[e.dataset.n]?nk(DATA.lists[e.dataset.n].length):'');
  put('ages0',`Prices of ${longDay(M.asof)}. ${PART?'Profits not read.':`Profits to ${M.to}.`}`);
  put('ages1',[...(M.nobook.length?[['The shares of the portfolios','Could not be read just now']]:[]),['Prices, places, highs, averages',`Close of ${day(M.asof,{y:1})}`],['A month and three months ago',`Closes of ${day(M.month,{y:1})} and ${day(M.three,{y:1})}`],['New highs and lows',`${day(M.hl[0])} to ${day(M.hl[1],{y:1})}`],['New one-year highs in an opened row',`Closes from ${day(M.nh[0])} and from ${day(M.nh[1])} to ${day(M.asof,{y:1})}, each within 0.1% of the highest of a year`],['Highest ever',M.ever?'NSE’s closes since August 1997, and BSE’s from before a share came to NSE, by our rules for splits, parts split off and large dividends; not certain for a share that was traded before our closes of it begin':'NSE’s closes since January 2008, held against the highs the site holds; not certain for a share that was traded before'],['Traded a day',`20 trading days to ${day(M.asof,{y:1})}`],['Sales and profit',PART?'Could not be read just now':`${M.qlong} ${M.q1} against ${M.q0}`],...(PART||!M.filed?[]:[['Profit without other income',`Line by line from the companies’ own filings: ${M.filed[0]?nk(M.filed[0]):'none'} of ${nk(M.filed[1])}. For the others, one-off gains and costs and the profit of part-owned companies count as other income and are left out with it`]]),['Price to profit, what it keeps',PART?'Could not be read just now':M.newer?`${cap(M.four)}; what it keeps, to ${M.to} for all`:`Four quarters to ${M.to}`],['Dividends','Left out everywhere']].map(([a,b])=>`<tr><th scope="row">${a}</th><td>${b}</td></tr>`).join(''));
  notices();{const h=$('#h-more');Object.keys(DATA.lists).forEach(k=>QUEUE.do(h,()=>listOf(k)));QUEUE.do(h,folds1);QUEUE.do(h,own)}
  const fold=folds();fold();draw();LOCK=0;if(h?.kind==='sheet')write({...now(),kind:'step'});
  /* a link that names a share brings its row into sight, however far down it stands */
  if(S.open&&!h&&S.view!=='map'&&FIT.some(r=>r.s===S.open)){const e=$(`#bd tr.r[data-s="${CSS.escape(S.open)}"]`);if(!e||e.getBoundingClientRect().top>innerHeight*.7)setTimeout(()=>take({s:S.open,h:BASE.get(S.open).n}),60)}
header();slimBar();tabs([['list','#rows'],['map','#bet'],['more','#footer']]);QUEUE.do($('#bar'),here);
  /* the head of the table stands under the header where the header stays */
  const top=()=>{const b=$('#bar'),stick=getComputedStyle(b).position==='sticky',nav=parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--navh'))||0;document.documentElement.style.setProperty('--top',(stick?b.offsetHeight-nav-1:0)+'px')};
  QUEUE.do($('#bar'),top);new ResizeObserver(top).observe($('#bar'));document.fonts.ready.then(()=>{top();lineUnder();headline()});
  [phone,wideQ,barQ,roomQ].forEach(m=>m.addEventListener('change',()=>{fold();MAPPED=MAPPED?'x':MAPPED;draw()}));let W=0;QUEUE.do($('#bar'),()=>{W=innerWidth});addEventListener('resize',()=>{if(W&&innerWidth!==W){W=innerWidth;lineUnder();headline()}});
  const m=()=>{if(MAPPED===null){MAPPED=0;drawMap()}};new IntersectionObserver(e=>{if(DIRTY&&e.some(x=>x.isIntersecting))drawMap(1)},{rootMargin:'280px 0px'}).observe($('#c-map'));S.view==='map'?m():(window.requestIdleCallback||setTimeout)(m,{timeout:600});addEventListener('beforeprint',m);
  if(h?.y!=null){scrollTo({top:h.y,behavior:'instant'});requestAnimationFrame(()=>{scrollTo({top:h.y,behavior:'instant'});if(h.row){roving(h.row);$(`#bd tr.r[data-s="${CSS.escape(h.row)}"]`)?.classList.add('back')}})}
  else if(HASH.length>1){m();setTimeout(()=>{m();land(HASH.slice(1))},60)}/* the map first: drawn afterwards it would push the answer away */
})();
