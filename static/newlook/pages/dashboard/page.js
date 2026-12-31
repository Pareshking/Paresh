/* ---------- words, dates, numbers ---------- */
const D=FIGURES.data;
const $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)];
const MON=['January','February','March','April','May','June','July','August','September','October','November','December'];
const WD=['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'];
const dt=s=>{const[y,m,d]=s.slice(0,10).split('-').map(Number);return new Date(Date.UTC(y,m-1,d))};
const iso=d=>d.toISOString().slice(0,10);
const day=(s,o={})=>{const d=dt(s);return (o.wd?WD[d.getUTCDay()].slice(0,3)+' ':'')+d.getUTCDate()+'\u00a0'+MON[d.getUTCMonth()].slice(0,3)+(o.y?'\u00a0'+d.getUTCFullYear():'')};
const longDay=s=>dt(s).getUTCDate()+'\u00a0'+MON[dt(s).getUTCMonth()];
const wday=s=>WD[dt(s).getUTCDay()];
const NA='\u2013';
const sg=(v,p=1)=>v==null?NA:(Math.abs(v)<.5*10**-p?'':v>0?'+':'\u2212')+Math.abs(v).toFixed(p)+'%';
const un=(v,p=1)=>v==null?NA:Math.abs(v).toFixed(p)+'%';
const pt=v=>Math.abs(v).toFixed(1);
const NUM=['no','one','two','three','four','five','six','seven','eight','nine','ten','eleven','twelve'],num=n=>NUM[n]??String(n),cap=s=>s[0].toUpperCase()+s.slice(1);
const ord=n=>n+(n%100>10&&n%100<14?'th':['th','st','nd','rd'][n%10]||'th');
const and=a=>a.length<2?a.join(''):a.slice(0,-1).join(', ')+' and '+a.at(-1);
const cr=v=>'\u20B9'+(v<10?v.toFixed(1):Math.round(v).toLocaleString('en-IN'))+'\u00a0Cr';
const calm=matchMedia('(prefers-reduced-motion: reduce)');
const el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
const ico=n=>`<svg class="ic"><use href="#i-${n}"/></svg>`;
const howto=t=>`<p class="read"><b>How to read it:</b> ${t}</p>`,capt=t=>`<p class="read">${cap(t)}</p>`;
const phone=matchMedia('(max-width:47.99em)');
/* two forms of a line that changes with a question stand in one place, one of them unseen: nothing below them moves */
const turns=(host,a,on)=>{host.innerHTML=a.map((t,i)=>`<div${i===on?'':' class="off" aria-hidden="true"'}>${t}</div>`).join('')};
const sure=(k,t)=>put(k,t?`<b>How sure?</b> ${t}`:'');
const touch=matchMedia('(hover:none)').matches,POINT=touch?'Touch':'Point at';
const EX='<span class="ex">Example</span>';
const store={get(k){try{return localStorage.getItem(k)}catch{return null}},set(k,v){try{localStorage.setItem(k,v)}catch{}}};
const put=(n,h)=>$$(`[data-t="${n}"]`).forEach(e=>{e.innerHTML=h;e.toggleAttribute('hidden',!h)});
/* one definition for each figure: every place that prints one names it, and check.js fails when two places differ */
const f1=(key,text)=>`<span data-f="${key}">${text}</span>`;

/* ---------- the calendar: trading days, list days ---------- */
const HOL=['2026-12-25',D.hol[0]];
const trades=s=>{const w=dt(s).getUTCDay();return w>0&&w<6&&!HOL.includes(s)};
const step=(s,n)=>{const d=dt(s);d.setUTCDate(d.getUTCDate()+n);return iso(d)};
const tradingFrom=(s,n)=>{const a=[];for(;a.length<n;s=step(s,1))if(trades(s))a.push(s);return a};
const SCHED=[[D.act.next_ranked,D.act.next_bought],...D.act.later.map(x=>[x.slice(0,10),x.slice(0,8)+x.slice(-2)])];
const CLOSE_OUT='19:00';                    // closing prices are expected on the page by then, Indian time
const newest=now=>{let s=now.slice(0,10);if(!trades(s)||now.slice(11)<CLOSE_OUT)do s=step(s,-1);while(!trades(s));return s};
const daysLate=(asOf,now)=>{let n=0;for(let s=step(asOf,1);s<=newest(now);s=step(s,1))if(trades(s))n++;return n};
const SHUT='15:30';                         // the market closes: a list due 'today' is only overdue after this
const gone=(d,now)=>d<now.slice(0,10)||(d===now.slice(0,10)&&now.slice(11)>=SHUT);

/* ---------- the day being shown: today, the clock, or a made-up day (always marked Example) ---------- */
const VIEWS={
  today:{now:'2026-12-28T09:00'},
  clock:{},
  late:{now:'2026-12-30T20:00',tag:true},
  missing:{now:'2026-12-28T09:00',tag:true,gap:true},
  nomonth:{now:'2026-12-28T09:00',tag:true,noMonth:true},
  nolist:{now:'2026-12-28T09:00',tag:true,none:true},
  evening:{now:'2026-12-30T20:00',tag:true,ex:true,add:[['2026-12-28',.6,.4],['2026-12-29',-.2,-.3],['2026-12-30',.4,.5]]},
  buying:{now:'2026-12-31T10:00',tag:true,ex:true,add:[['2026-12-28',.6,.4],['2026-12-29',-.2,-.3],['2026-12-30',.4,.5]]},
  badweek:{now:'2026-12-29T20:00',tag:true,ex:true,four:{from:'2026-12-22',days:['2026-12-28','2026-12-29'],list:[-10,-7.8],index:[-7.2,-6]}},
  /* for the checks only: a fall of between 5% and 7% chooses other words */
  fall6:{now:'2026-12-29T20:00',tag:true,ex:true,four:{from:'2026-12-22',days:['2026-12-28','2026-12-29'],list:[-8.6,-3.1],index:[-5.8,-2.4]}}
};
const OUT=[['Example Textiles','104th place; the limit is 90th'],['Example Chemicals','23% below its one-year high; the limit is 20%'],['Example Auto Parts','Below both its averages'],['Example Finance','97th place; the limit is 90th']];
const IN=[['Example Hospitals','6th place'],['Example Cables','9th place'],['Example Foods','12th place'],['Example Software','15th place']];
const MONTH_BASE='2026-11-30';
function look(id,k){
  const v={id,...VIEWS[id]},L=LISTS[k],U=L.use;
  if(!v.now){const q=new URLSearchParams(location.search).get('now');v.now=q||new Date(Date.now()+198e5).toISOString().slice(0,16)}
  /* a line: the day, the list, its own index, the market */
  const line=L.line.map(r=>[...r]);v.real=line.length;
  if(v.add)for(const[d,a,b]of v.add){const p=line.at(-1);line.push([d,p[1]*(1+a/100),p[2]*(1+b/100),p[3]*(1+b/100)])}
  if(v.four){const f=v.four,o=line.find(r=>r[0]===f.from),I=1+f.index[0]/100,e=[o[1]*(1+f.list[0]/100),o[2]*I,o[3]*I],J=1+f.index[1]/100;line.push([f.days[0],e[0]/(1+f.list[1]/100),e[1]/J,e[2]/J],[f.days[1],...e])}
  v.asOf=line.at(-1)[0];
  const n=line.length,ch=(i,c)=>(line[n-1][c]/line[n-1-i][c]-1)*100,m0=line.find(r=>r[0]===MONTH_BASE);
  v.listFour=ch(4,1);
  if(v.ex){v.now_=line[n-1][1]-100;v.idx=line[n-1][2]-100;v.mon=(line[n-1][1]/m0[1]-1)*100;v.monIdx=(line[n-1][2]/m0[2]-1)*100;v.four_=ch(4,3);v.one=ch(1,3)}
  else{v.now_=U.list_since_start_pct;v.idx=U.index_since_start_pct;v.mon=U.list_december_pct;v.monIdx=U.index_december_pct;v.four_=D.index.four_sessions_pct;v.one=D.index.one_day_pct}
  v.dayList=ch(1,1);v.dayIdx=ch(1,2);
  if(v.gap){line[n-1][2]=line[n-1][3]=null;v.idx=v.monIdx=v.four_=v.one=v.dayIdx=null}
  if(v.noMonth)v.mon=null;
  v.line=line;v.late=daysLate(v.asOf,v.now);
  const today=v.now.slice(0,10);
  v.next=SCHED.find(s=>s[1]>v.asOf)||SCHED.at(-1);
  v.phase=v.late?'late':v.next[0]<=v.asOf?(today===v.next[1]?'buying':'evening'):'between';
  /* prices that are late say nothing about now: the page then gives their date */
  v.now1=v.late?'on '+longDay(v.asOf):'now';
  v.days=tradingFrom(v.now.slice(11)>=CLOSE_OUT?step(today,1):today,4);
  return v;
}
/* the words about a fall come from the approved limits, never from the page */
const band=(t,v)=>v==null||v>=0?-1:t.findIndex(b=>-v<(b.below_pct??1/0));
function fallWords(v){
  const f=band(D.bad.four_days,+(v.four_?.toFixed(1)??NaN)||v.four_),o=band(D.bad.one_day,v.one==null?null:+v.one.toFixed(1));
  if(v.four_==null)return null;if(f<0&&o<0)return{rank:-1,say:''};
  if(f<1&&o<1&&v.four_>-1)return{rank:0,say:D.bad.four_days[0].sentence.split('. ')[0]+'.'};
  return f>=o?{rank:f,say:D.bad.four_days[f].sentence}:{rank:o,say:D.bad.one_day[o].sentence};
}
const often=t=>t>=2?`about ${num(t)} times a year`:t>=1?'about once a year':'about once in five years';
/* the words for a gap : level within 1 point, far beyond 10; worked out from the printed figures */
const r1=v=>+v.toFixed(1);
const gapOf=(a,b)=>r1(r1(a)-r1(b));
const versus=(a,b)=>{const g=gapOf(a,b),w=Math.abs(g)>10?'far ':'';return Math.abs(g)<=1?'level with':g>0?w+'ahead of':w+'behind'};

/* ---------- chart frame: SVG sized to its box, a fixed line of figures above it, a native slider to read it, its figures as a table ----------
   o.n points read along x; with o.near the pointer picks the nearest of g.pts instead */
const NS='http://www.w3.org/2000/svg';
function frame(host,o){
  host.replaceChildren();
  let rd=null;if(o.n){rd=el('p','rd num');rd.setAttribute('aria-hidden','true');host.append(rd)}
  const box=el('div','plot');host.append(box);
  const svg=document.createElementNS(NS,'svg');svg.setAttribute('role','img');svg.setAttribute('aria-label',o.label);box.append(svg);
  let g=null,rng=null,keep=null;
  const paint=()=>{const w=Math.floor(box.clientWidth);if(w<120)return;/* on the phone a picture runs from edge to edge; its words keep the margin */g=o.draw(w,phone.matches&&host.classList.contains('viz')?16:0);svg.setAttribute('viewBox',`0 0 ${w} ${g.h}`);svg.setAttribute('height',g.h);svg.innerHTML=g.svg;o.painted?.(svg,g,w);
    if(rng){if(o.near)Object.assign(rng.style,{left:0,width:'100%',top:(g.top||0)+'px',height:((g.bot||g.h)-(g.top||0))+'px'});
      else{const a=g.x(0),b=g.x(o.n-1);Object.assign(rng.style,{left:a+'px',width:Math.max(1,b-a)+'px',top:g.top+'px',height:(g.bot-g.top)+'px'})}}};
  if(o.n){
    const words=t=>t.h+': '+t.r.map(r=>r[2]+' '+r[1]).join(', ');
    const bits=t=>[el('b','',t.h),...t.r.map(([c,v,n,k])=>{const s=el('span');if(c){const m=el('i',k||'');m.style.background=c;s.append(m)}s.append(el('strong','',v),document.createTextNode(' '+n));return s})];
    const line=i=>{const t=i<0?o.rest:o.tip(i);rd.replaceChildren(...bits(t));return words(t)};
    /* room for the longest reading is kept from the start, so the picture never moves under a finger: every reading is laid out once, unseen, and the tallest counts */
    keep=()=>{[0,1,2].forEach(k=>rd.style.removeProperty('--w'+k));const all=el('div','rd-all');all.setAttribute('aria-hidden','true');const lay=t=>{const q=el('p','rd num');q.append(...bits(t));all.append(q)};for(let i=o.rest?-1:0;i<o.n;i++)lay(i<0?o.rest:o.tip(i));(o.also||[]).forEach(lay);host.append(all);
      const cs=getComputedStyle(rd);all.style.inlineSize=rd.getBoundingClientRect().width-parseFloat(cs.paddingLeft)-parseFloat(cs.paddingRight)+'px';
      const col=[0,0,0];all.childNodes.forEach(q=>[...q.children].filter(e=>e.tagName==='SPAN').forEach((e,k)=>col[k]=Math.max(col[k],Math.ceil(e.getBoundingClientRect().width))));
      col.forEach((v,k)=>[all,rd].forEach(e=>e.style.setProperty('--w'+k,Math.min(v,all.clientWidth)+'px')));
      let h=0;all.childNodes.forEach(q=>h=Math.max(h,q.getBoundingClientRect().height));all.remove();rd.style.minBlockSize=Math.ceil(h+parseFloat(cs.paddingTop)+parseFloat(cs.paddingBottom))+'px'};
    const home=o.rest?-1:o.n-1;
    rng=el('input','scrub');Object.assign(rng,{type:'range',min:0,max:o.n-1,step:1,value:o.rest?0:o.n-1});rng.setAttribute('aria-label',o.read||'Read the chart point by point');box.append(rng);
    const show=i=>{i=Math.max(0,Math.min(o.n-1,i));rng.value=i;rng.setAttribute('aria-valuetext',line(i));const cur=svg.querySelector('.cur');if(cur)cur.innerHTML=g.cur(i);box.classList.add('live')};
    const at=e=>{const r=rng.getBoundingClientRect();if(!o.near)return Math.round((e.clientX-r.left)/r.width*(o.n-1));
      const b=box.getBoundingClientRect(),x=e.clientX-b.left,y=e.clientY-b.top,R=[...new Set(g.pts.map(p=>Math.round(p[1])))].sort((a,b)=>a-b),k=R.every((v,i)=>!i||v-R[i-1]>19)?1e-6:1;/* rows under one another: the height says which, sideways only parts the marks of one row */let m=0,d=1e9;g.pts.forEach((p,i)=>{const q=k*(p[0]-x)**2+(p[1]-y)**2;if(q<d){d=q;m=i}});return m%o.n};
    rng.addEventListener('pointermove',e=>show(at(e)));rng.addEventListener('pointerdown',e=>{const i=at(e);show(i);if(o.near)requestAnimationFrame(()=>show(i))});
    rng.addEventListener('input',e=>{if(!(o.near&&rng.matches(':active')))show(+rng.value)});rng.addEventListener('focus',()=>{if(rng.matches(':focus-visible'))show(+rng.value)});
    const off=()=>{box.classList.remove('live');line(home)};
    rng.addEventListener('pointerleave',e=>{if(e.pointerType==='mouse'&&!rng.matches(':focus-visible'))off()});rng.addEventListener('blur',off);
    rng.addEventListener('keydown',e=>{if(e.key==='Escape')off()});
    rng.setAttribute('aria-valuetext',line(home));
  }
  paint();keep?.();if(keep&&document.fonts.status!=='loaded')document.fonts.ready.then(()=>host.contains(rd)&&keep());let last=box.clientWidth;
  if(host._ro)host._ro.disconnect();
  host._ro=new ResizeObserver(()=>{if(box.clientWidth!==last){last=box.clientWidth;box.classList.remove('live');paint();keep?.()}});host._ro.observe(box);
  host._paint=paint;
  under(host,o);
}
let uid=0;
function under(host,o){
  if(!o.how&&!o.cap&&!o.table&&!o.turns)return;
  const u=el('div','under');if(o.turns){const t=el('div','turns');turns(t,o.turns,o.on);u.append(t)}
  if(o.how)u.innerHTML=howto(o.how);else if(o.cap)u.innerHTML=capt(o.cap);
  if(o.table){const b=el('button','figs','Figures'),t=folded(o.table,o.label);t.id='fig'+(++uid);t.hidden=true;b.type='button';b.setAttribute('aria-expanded','false');b.setAttribute('aria-controls',t.id);b.setAttribute('aria-label','Figures behind this picture');
    b.addEventListener('click',()=>{t.hidden=!t.hidden;b.setAttribute('aria-expanded',!t.hidden);if(!t.firstChild)t.fill()});u.append(b,t)}
  host.append(u);
}
function folded(t0,label){
  const wr=el('div','scroll');wr.tabIndex=0;wr.setAttribute('role','region');wr.setAttribute('aria-label','Figures: '+label.split(/[.:]/)[0]);
  wr.fill=()=>{const t=el('table'),hd=el('tr');t0.head.forEach(h=>{const c=el('th','',h);c.scope='col';hd.append(c)});const th=el('thead');th.append(hd);t.append(th);
    const tb=el('tbody');t0.rows.forEach(r=>{const tr=el('tr');r.forEach((v,i)=>{const c=el(i?'td':'th','',v);if(!i)c.scope='row';tr.append(c)});tb.append(tr)});t.append(tb);wr.append(t)};
  return wr;
}
const pathOf=pts=>'M'+pts.map(p=>p[0].toFixed(1)+' '+p[1].toFixed(1)).join('L');
const T=(x,y,t,c='',a='start',s='')=>`<text x="${x.toFixed(1)}" y="${y.toFixed(1)}" class="${c}" text-anchor="${a}" ${s}>${t}</text>`;
const H=(x1,x2,y,c='grid')=>`<line x1="${x1}" x2="${x2}" y1="${y.toFixed(1)}" y2="${y.toFixed(1)}" class="${c}"/>`;
const VL=(x,y1,y2,s='stroke:var(--ink);stroke-width:1')=>`<line x1="${x.toFixed(1)}" x2="${x.toFixed(1)}" y1="${y1.toFixed(1)}" y2="${y2.toFixed(1)}" style="${s}"/>`;
const dot=(x,y,c,r=5)=>`<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${r}" style="fill:${c};stroke:var(--bg);stroke-width:2"/>`;
/* a line's end or reading point: a small upright bar, because a round dot is always one share */
const tip=(x,y,c)=>`<rect x="${(x-2.5).toFixed(1)}" y="${(y-7).toFixed(1)}" width="5" height="14" rx="2" style="fill:${c};stroke:var(--bg);stroke-width:2;paint-order:stroke"/>`;
const bar=(x,y,w,h,c,cls='')=>{const r=Math.min(3.5,Math.abs(w)/2),s=w<0?-1:1;return `<path ${cls} d="M${x.toFixed(1)} ${y.toFixed(1)}h${(w-s*r).toFixed(1)}q${s*r} 0 ${s*r} ${r}v${(h-2*r).toFixed(1)}q0 ${r} ${-s*r} ${r}h${(-(w-s*r)).toFixed(1)}z" style="fill:${c}"/>`};
/* a share the reader ticked is ringed wherever the 20 are drawn */
const ring=(s,x,y,r)=>`<circle class="mine${mine.has(s)?' on':''}" data-mine="${s}" cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${r.toFixed(1)}"/>`;
/* a name that must be readable over lines and dots */
const HALO=(w=4)=>`paint-order:stroke;stroke:var(--bg);stroke-width:${w}px;stroke-linejoin:round`;
const PAT=`<defs><pattern id="hatm" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><rect width="3" height="7" style="fill:var(--mkt)"/></pattern><pattern id="haty" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><rect width="3" height="7" style="fill:var(--yours)"/></pattern></defs>`;

/* ---------- which list ---------- */
const MKT='Nifty Total Market';
const LISTS={
  total_market:{name:'Total Market',from:'750'},
  nifty_1000:{name:'Nifty 1000',from:'1,000'},
  smaller_companies:{name:'Smaller companies',mid:'smaller-companies',from:'405'}
};
for(const k in LISTS){Object.assign(LISTS[k],D.lists[k]);LISTS[k].by=Object.fromEntries(LISTS[k].h.map(h=>[h.s,h]));
  /* the index beside a list: the market itself (the Nifty Total Market), or for the smaller companies the nearest there is. n: its full name; s, p: in a picture, on the phone; w: in a sentence */
  const n=LISTS[k].index;LISTS[k].ix=n===MKT?{n,s:'The market',p:'Market',w:'the market'}:{n,s:n.replace('Nifty ',''),p:n.replace(/^Nifty | \d+$/g,''),w:'its index',own:1}}
let mine=new Set(JSON.parse(store.get('mine')||'[]'));
/* as in theme.js: the one list of the reader's shares, and the Watchlist's rows beside it; a share's own page */
const keepMine=on=>{store.set('mine',JSON.stringify([...mine]));let w=null;try{w=JSON.parse(store.get('watch')||'null')}catch{}if(!Array.isArray(w)){if(!mine.size)return;w=[]}
  w.forEach(x=>{x.h=mine.has(x.c)});mine.forEach(c=>{if(!w.some(x=>x.c===c))w.push({c,h:true,d:on})});store.set('watch',JSON.stringify(w))};
const toShare=c=>'stock?stock='+encodeURIComponent(c);
/* ---------- Back ----------
   a touch on a link inside the page notes how far the reader was; Back puts him there again, not at the top of the last tab. Two frames later, so that it comes after the browser's own jump and a page's */
addEventListener('click',e=>{if(e.target.closest?.('a[href^="#"]'))try{history.replaceState({...history.state,y:scrollY},'')}catch{}},true);
addEventListener('popstate',e=>{const y=e.state?.y;if(y!=null)requestAnimationFrame(()=>requestAnimationFrame(()=>scrollTo({top:y,behavior:'instant'})))});

/* ================= today: where the list stands, must anything be done, when ================= */
let first=true;
/* the same list by the name the other pages give it in their address; '' for the Total Market, which they open by themselves */
const LQ={total_market:'',nifty_1000:'n1000',smaller_companies:'small'};
const soonDay=(s,v)=>{const n=(dt(s)-dt(v.now))/864e5;return n<7&&n>0?wday(s):day(s)};
function hero(v,k,L){
  const tm=k==='total_market',ex=v.ex?EX:'',exq=ex?' '+ex:'',fw=fallWords(v),date=day(v.asOf),W=v.next[0],B=v.next[1];
  $$('[data-if="ex"]').forEach(e=>{e.hidden=e.classList.contains('ex')?!v.tag:!v.ex});
  /* no portfolio yet: one sentence and two ways on, nothing else (inventory D51) */
  $$('[data-if="list"]').forEach(e=>e.hidden=!!v.none);$$('[data-if="nolist"]').forEach(e=>e.hidden=!v.none);$('#stops').hidden=!!v.none;$('.pick').hidden=!!v.none;$('#asof').hidden=!!v.none;
  if(v.none){put('kick','Dashboard');$('#h1').textContent='There is no paper list yet.';put('intro','It forms once the system has about 18 months of prices. Until then there is no result, no share and no date to show.');$('#warn').innerHTML='';$('#band').classList.remove('lit');document.title='No paper list yet';return}
  put('kick','Paper list: '+L.name);
  $('#asof').innerHTML=`<a href="#ages"${v.late?' class="old"':''}>${v.late?ico('care'):''}<span class="wide">Prices to the close of </span><span class="slim">Close of </span><b><time datetime="${v.asOf}">${day(v.asOf,{wd:1})}<span class="wide">\u00a0${v.asOf.slice(0,4)}</span></time></b></a>`;
  document.title=`${L.name} paper list and the market: ${v.ex?'example, ':''}close of ${day(v.asOf,{y:1})}`;
  /* the headline carries the chart's two colours; the band is lit on list evening and buying day only */
  $('#band').classList.toggle('lit',v.phase==='evening'||v.phase==='buying');
  $('#h1').innerHTML=v.phase==='late'?`These prices are <em class="date">${num(v.late)} trading day${v.late>1?'s':''} late.</em>`
    :v.phase==='evening'?`Tonight\u2019s list: ${num(OUT.length)} leave, ${num(IN.length)} join.`
    :v.phase==='buying'?'The new list is bought at today\u2019s close.'
    :`<span>The <em class="li">list</em> is ${v.idx==null?`${v.now_<0?'down':'up'} ${un(v.now_)} since ${longDay(L.start)}`:`${versus(v.now_,v.idx)} ${L.ix.own?'its <em class="mk">index</em>':'the <em class="mk">market</em>'}`}.</span> <span>No trades before ${soonDay(B,v)}.</span>`;
  put('intro',v.phase==='evening'?`The list changes at the close of <b>${day(B,{wd:1})}</b>. It is the first one made by the rules from January 2027.`
    :v.phase==='buying'?`${cap(num(OUT.length))} shares leave and ${num(IN.length)} join. ${EX} The names are on <a href="actions${LQ[k]?'?list='+LQ[k]+'#tonight':'?day=after'}">Actions</a>.`
    :`<span class="wide">Once a month a fixed rule ranks shares by how strongly and steadily they have risen, and picks 20. <a class="how" href="guide#made">How the rule works, in the <span class="nb">Guide${ico('right')}</span></a> This page follows them on paper: no real money is in them.</span><span class="slim">Once a month a fixed rule ranks shares by how strongly and steadily they have risen, and picks 20: on paper, with no real money. <a class="how" href="guide#made">How the rule works, in the <span class="nb">Guide${ico('right')}</span></a></span>`);
  /* one box, most urgent line first */
  const box=[];
  if(v.phase==='late')box.push(`<b>Everything below is from ${day(v.asOf,{wd:1})}.</b> ${gone(B,v.now)?`A new list was due to be bought on ${day(B,{wd:1})}; this is still the old one.`:v.now.slice(0,10)===B?'A new list is due to be bought at today\u2019s close. We cannot show it until the prices arrive.':newest(v.now)>=W?`The next check was due at the close of ${day(W,{wd:1})}. We cannot show it until the prices arrive.`:'We cannot say what has happened since.'}`);
  if(v.gap)box.push(L.ix.own?`<b>One file has not arrived:</b> the index closes of ${date}. Wherever one is needed you will see \u201c${NA}\u201d, and we compare nothing with it.`:`<b>One figure has not arrived:</b> the ${L.ix.n}\u2019s close of ${date}. Wherever it is needed you will see \u201c${NA}\u201d, and we compare nothing with it.`);
  if(v.noMonth)box.push(`<b>One figure has not arrived:</b> what the list made in December. Wherever it is needed you will see \u201c${NA}\u201d. The other figures stand.`);
  if(fw&&fw.rank>=2)box.push(`<b>${fw.say.split('. ')[0]}.</b> ${fw.say.split('. ').slice(1).join('. ')} ${ex}`);
  const bad=L.h.filter(h=>h.st==='sell');
  if(bad.length){
    /* beside made-up days a real share carries its real date */
    const made=v.phase==='evening'||v.phase==='buying',jam=bad.find(h=>h.s==='RATNAVEER'),real=`On ${day(D.as_of)}\u2019s real prices`,rest=and(bad.filter(h=>h!==jam).map(h=>h.z)),dec=v.phase==='between'?`${soonDay(W,v)===day(W)?'The close of '+day(W):soonDay(W,v)+'\u2019s close'} decides.`:'';
    if(jam)box.push(`<b>Ratnaveer may be impossible to sell.</b> It was stuck at its lowest allowed price on 23 and 24\u00a0Dec and has lost ${-D.stuckv.fall_from_21_dec_pct}% in three days. ${made?`${real} it met a selling rule. The four names in the example are made up.`:v.ex?`${real} it met a selling rule, as did ${rest}.`:`With ${rest} it meets a selling rule.`}`);
    else if(!made)box.push(v.ex?`<b>${real} ${num(bad.length)} shares met a selling rule:</b> ${and(bad.map(h=>h.z))}. ${dec}`:`<b>${cap(num(bad.length))} shares meet a selling rule:</b> ${and(bad.map(h=>h.z))}. ${dec}`);
  }
  $('#warn').innerHTML=box.length?`<div class="box">${ico('care')}<div>${box.map(t=>`<p>${t}</p>`).join('')}</div></div>`:'';
  /* two warnings on the first screen: on the phone the explanations give way, so that the four days stay in sight */
  const tight=box.length>1,short=$('[data-t=intro] .slim');$('.score').classList.toggle('tight',tight);if(tight&&short)short.firstChild.textContent='A fixed rule picks 20 shares a month, on paper, with no real money. ';
  $('#swap').innerHTML=v.phase!=='evening'?'':`<div class="swap"><div><h2>Leaving ${EX}</h2><ul>${OUT.map(r=>`<li><b>${r[0]}</b><span>${r[1]}</span></li>`).join('')}</ul></div><div><h2>Joining ${EX}</h2><ul>${IN.map(r=>`<li><b>${r[0]}</b><span>${r[1]}</span></li>`).join('')}</ul></div></div><p class="out"><a href="actions${LQ[k]?'?list='+LQ[k]+'#tonight':'?day=check'}">The plan, share by share, on Actions ${ico('right')}</a></p><p class="fine">Place: a share\u2019s rank for how strongly and steadily it has risen. 200-day average: its average price over 200 trading days.</p>`;
  /* two by two: the list and the index always over the same days */
  const r=v.ex?'x':'',cell=(key,x)=>`<td>${f1(r+key,sg(x))}</td>`;
  const small=(l,a,b)=>`<tr class="lite"><th scope="row">${l}</th>${a}${b}</tr>`;
  /* the index beside the list is explained once, here */
  const what=L.ix.own?[`The ${L.ix.n} is the nearest index there is: these companies are smaller still.`,`${L.ix.n}, the nearest there is: these companies are smaller still.`]
    :k==='nifty_1000'?[`The market is the ${L.ix.n}, 750 companies: the Nifty 1000\u2019s own index has a history only from January 2027.`,`The market: ${L.ix.n}, until the Nifty 1000 has a history of its own (January 2027).`]
    :[`The market is the ${L.ix.n}, 750 Indian companies: the larger one is, the more it counts.`,`The market: ${L.ix.n}, 750 companies.`];
  /* two figures of ten or more need more room: they stand a little smaller where there is little */
  $('#score').classList.toggle('two-digit',[v.now_,v.idx].some(x=>Math.abs(x)>=9.95));
  $('#score').innerHTML=`<table class="num"><caption class="vh">The list beside the ${L.ix.n}, over the same days</caption><thead><tr><td>${exq}</td><th scope="col"><i class="key yours"></i>The list</th><th scope="col"><i class="key mkt"></i>${L.ix.s.replace(/ (?=\d)/,'<span class="b3"> </span>')}</th></tr></thead><tbody>
    <tr><th scope="row">Since ${day(L.start)}<small>live record</small></th>${cell('list_since',v.now_)}${cell('idx_since',v.idx)}</tr>
    ${small('December so far',cell('list_month',v.mon),cell('idx_month',v.monIdx))}${small(`On ${day(v.asOf,{wd:1})} alone`,cell('list_day',v.dayList),cell('idx_day',v.dayIdx))}</tbody></table>
    <p class="fine"><span class="wide">After trading costs, before tax. ${what[0]}</span><span class="slim">${what[1]}</span></p>`;
  ruler(v,k,fw,exq);
  sure('sure1',`${k==='nifty_1000'?'Under two months is':'Three months is'} too short to judge. On past prices ${tm?'this rule':'the Total Market list\u2019s rule'} <a href="#long-run"><span class="wide">fell ${D.falls.since_october_2021_pct}% at worst since October 2021, ${D.falls.since_july_1999_pct}% since July 1999</span><span class="slim">once fell ${D.falls.since_october_2021_pct}%, on older ones ${D.falls.since_july_1999_pct}%</span></a>.`);
  put('next',v.phase==='late'?`<span class="wideonly">We do not know until the prices arrive. The check, when the rule ranks again, ${newest(v.now)>=W?'was':'is'} due at the close of <b class="nb">${day(W,{wd:1})}</b>; it ${gone(B,v.now)?'was to buy and sell':'buys and sells'} at the close of <b class="nb">${day(B,{wd:1})}</b>.</span>`
    :v.phase==='between'?`<span class="wideonly">The next check, when the rule ranks again, is at the close of <b class="nb">${day(W,{wd:1})}</b>; it buys and sells at the close of <b class="nb">${day(B,{wd:1})}</b>.</span> ${v.ex||bad.length?'':`<span class="wide">On ${date}\u2019s prices <b>no share would leave</b>.</span><span class="slim">On ${date}\u2019s prices no share would leave.</span>`}`
    :`<span class="wideonly">The new list is bought at the close of <b>${day(B,{wd:1})}</b>. The next check is on <b>${day(SCHED[SCHED.indexOf(v.next)+1][0],{wd:1})}</b>.</span>`);
  $('#days').innerHTML=v.days.map(d=>{const s=SCHED.find(x=>x.includes(d)),t=!s?'Nothing':v.phase==='late'?(s[0]===d?(gone(d,v.now)?'The check was due':'The check is due'):gone(d,v.now)?'The trades were due':'Trades due at the close'):s[0]===d?'<span class="wide">Next check at the close</span><span class="slim">Next check: the rule ranks again</span>':v.phase==='between'?'<span class="wide">Trades at the close</span><span class="slim">It buys and sells at the close</span>':'New list bought at the close';
    return `<div${s?' class="on"':''}><span class="d">${WD[dt(d).getUTCDay()].slice(0,3)} <b>${dt(d).getUTCDate()}</b></span><span class="w">${t}</span></div>`}).join('');
  put('stop1',v.late?'<b>That is all we know</b> until new prices arrive.':'<b>That is today.</b> You can stop here.');
  put('done',`<b>That is everything.</b> The next reason to open this page is ${v.phase==='between'?(soonDay(W,v)===day(W)?'the close of '+day(W):wday(W)+'\u2019s close'):v.phase==='late'?'the arrival of new prices':'the close of '+day(B,{wd:1})}.`);
  liveChart(v,L);
}
/* how rare is this fall: four-day falls only, one count everywhere */
function ruler(v,k,fw,exq){
  const lf=r1(v.listFour),i4=v.four_==null?null:r1(v.four_),worse=i4!=null&&lf<i4-.05,tm=k==='total_market';
  const list=lf>=0?`The list rose ${f1('list_four',un(lf))}`:`The list fell ${f1('list_four',un(lf))}`,W4=D.fix.list_fall,T4=D.bad.for_the_list_itself.four_days;
  /* for the Total Market list five past years were worked out; for the other two nothing was */
  const count=-lf>=10?`. Worked out over ${W4.years} past years, falls of 10% or more over four days came ${W4.ten}.`:-lf>=8?`. On past prices, falls of 8% or more over four days came ${W4.eight}.`:-lf>=5?`. On past prices, falls of 5% or more over four days came ${often(T4[1].times_a_year)}.`:', more than the market.';
  const tail=lf>=0||!worse?'.':tm?count:`, ${-lf>=2*-i4?'more than twice as much':'more than the market'}; we have not counted how often it does.`;
  const word=i4==null?'':fw.rank<0?`The market ${i4>0?'rose':'did not fall'}.`:fw.rank>=2?`${fw.say.split('.')[0]}. ${v.one<=-1.5?`On the last day alone: ${sg(v.one)}.`:''}`:worse&&fw.rank===0?fw.say.replace(/^[^.]*\./,'Ordinary for the market.'):fw.say;
  const zones=[['ordinary',0,3,'under 3%'],['bad',3,5,'3 to 5%'],['rare',5,7,'5 to 7%'],['extreme',7,9,'7% or more']],on=i4==null||i4>=0?-1:Math.min(-i4,8.9);
  $('#four').innerHTML=`<h2 class="q">${v.late?`Four trading days to ${day(v.asOf)}`:'The last four trading days'}${exq}</h2>
    <p class="fourfig num"><span><i class="key mkt"></i>${MKT} <b>${f1('idx_four',sg(i4))}</b></span></p>
    <div class="rule4" role="img" aria-label="${i4==null?`The ${MKT}\u2019s fall cannot be placed: its close is missing.`:`Falls over four trading days: under 3% ordinary, 3 to 5% bad, 5 to 7% rare, 7% or more extreme. ${i4<0?`This one, ${un(i4)}, is ${zones.find(z=>-i4>=z[1]&&-i4<z[2]||z[1]===7)[0]}.`:'The market did not fall.'}`}">
      ${on<0?'':`<i class="at" style="left:${(on/9*100).toFixed(1)}%"></i>`}${zones.map(z=>`<span class="${on>=z[1]&&on<z[2]?'in':''}" style="flex:${z[2]-z[1]}"><b>${z[0]}</b><small>${z[3]}</small></span>`).join('')}</div>
    <p class="say">${i4==null?'The index\u2019s close is missing.':word} ${list}${tail}</p>`;
}
function liveChart(v,L){
  const rows=v.line.map(r=>[r[0],r[1]-100,r[2]==null?null:r[2]-100]),n=rows.length,q0=v.real;
  const all=rows.flatMap(r=>[r[1],r[2]]).filter(x=>x!=null),lo=Math.min(...all)-.8,hi=Math.max(...all)+.8;
  const intro=first?' class="draw"':'';first=false;const isEx=i=>i>=q0;
  /* the widest gap is found by the data; check.js compares it with the facts */
  let wi=0;rows.forEach((r,i)=>{if(r[2]!=null&&Math.abs(r[1]-r[2])>Math.abs(rows[wi][1]-rows[wi][2]))wi=i});
  const wg=r1(rows[wi][1]-rows[wi][2]),side=wg<0?'behind':'ahead',now=v.idx==null?null:gapOf(v.now_,v.idx);
  const head=now==null?`${pt(wg)} points ${side} at the widest`:`${pt(wg)} points ${side} on ${longDay(rows[wi][0])}, ${Math.abs(now)<=1?'level '+v.now1:wi===n-1?'the widest so far':`${pt(now)}\u00a0${now<0?'behind':'ahead'} ${v.now1}`}`;
  const host=$('#c-live');
  frame(host,{n,read:'Read the chart day by day',
    label:`The list and the ${L.ix.n} each day since ${day(L.start)}. On ${day(v.asOf)}: the list ${sg(v.now_)}, ${L.ix.n} ${v.idx==null?'missing':sg(v.idx)}. The widest gap was ${pt(wg)} points, the list ${side}, on ${day(rows[wi][0])}.${v.ex?' The last days are an example.':''}`,
    tip:i=>({h:day(rows[i][0],{wd:1})+(isEx(i)?' (example)':''),r:[['var(--yours)',sg(rows[i][1]),'The list'],['var(--mkt)',rows[i][2]==null?NA:sg(rows[i][2]),L.ix.s,'thin']]}),
    cap:`orange between the lines: the list leads. Blue: ${L.ix.w} does.`,
    table:{head:['Close of','The list',L.ix.n],rows:rows.map((r,i)=>[day(r[0],{y:1})+(isEx(i)?' (example)':''),sg(r[1]),r[2]==null?NA:sg(r[2])]).reverse()},
    draw(w,g){
      const sm=w<560,h=sm?272:Math.min(360,Math.max(280,innerHeight*.36)),l=sm?g+40:44,r=sm?g+66:L.ix.own?98:92,t=10,b=sm?44:46;
      const x=i=>l+(w-l-r)*i/(n-1),y=q=>t+(h-t-b)*(hi-q)/(hi-lo);
      let s='';for(let q=Math.ceil(lo/5)*5;q<=hi;q+=5)s+=sm?H(0,w,y(q),q===0?'base':'grid')+T(g,y(q)-4,q===0?'0%':sg(q,0),'num'):H(l,w-r,y(q),q===0?'base':'grid')+T(l-8,y(q)+5,q===0?'0%':sg(q,0),'num','end');
      rows.forEach(([d],i)=>{if(i>5&&i<n-(sm?11:7)&&d.slice(0,7)!==rows[i-1][0].slice(0,7))s+=T(x(i),h-b+20,day(d),'','middle')});
      s+=T(l,h-b+20,day(rows[0][0]))+T(x(n-1),h-b+20,day(rows[n-1][0]),'n','middle');
      /* the last four days: a bracket under the chart, no band */
      s+=`<path d="M${x(n-5).toFixed(1)} ${h-b+27}v5H${x(n-1).toFixed(1)}v-5" style="fill:none;stroke:var(--ink2);stroke-width:1.5"/>`+T(x(n-1),h-b+46,v.late?'four days to '+day(v.asOf):'last four days','','end');
      const A=rows.map((q,i)=>[x(i),y(q[1])]),M=rows.map((q,i)=>q[2]==null?null:[x(i),y(q[2])]);
      /* the gap, filled by who leads; crossings worked out, made-up days left unfilled */
      const runs=[];let run=null;
      for(let i=0;i<Math.min(q0,n)-1;i++){if(!M[i]||!M[i+1])break;const d0=rows[i][1]-rows[i][2],d1=rows[i+1][1]-rows[i+1][2],s0=Math.sign(d0)||Math.sign(d1),s1=Math.sign(d1)||s0;
        const open=g=>{run={g,a:[],m:[]};runs.push(run)};if(!run||run.g!==s0){open(s0);run.a.push(A[i]);run.m.push(M[i])}
        if(s1!==s0){const f=d0/(d0-d1),c=[A[i][0]+(A[i+1][0]-A[i][0])*f,A[i][1]+(A[i+1][1]-A[i][1])*f];run.a.push(c);run.m.push(c);open(s1);run.a.push(c);run.m.push(c)}
        run.a.push(A[i+1]);run.m.push(M[i+1])}
      s+=`<g${intro}>`+runs.map(q=>`<path d="${pathOf([...q.a,...q.m.reverse()])}Z" style="fill:${q.g>0?'var(--yours)':'var(--mkt)'};opacity:${q.g>0?'var(--tint1)':'var(--tint2)'}"/>`).join('');
      /* real days solid, made-up days dotted: never one line */
      const line=(P,c,wd)=>`<path d="${pathOf(P.slice(0,q0))}" style="fill:none;stroke:${c};stroke-width:${wd};stroke-linejoin:round;stroke-linecap:round"/>`+(P.length>q0?`<path class="made" d="${pathOf(P.slice(q0-1))}" style="fill:none;stroke:${c};stroke-width:${wd+.5};stroke-linecap:round;stroke-dasharray:.1 ${wd+3}"/>`:'');
      s+=line(M.filter(Boolean),'var(--mkt)',2.25)+line(A,'var(--yours)',3.5)+'</g>';
      /* the widest gap, named and dated */
      const gx=x(wi),ya=A[wi][1],ym=M[wi][1],low=Math.max(ya,ym),up=Math.min(ya,ym),mid=(ya+ym)/2,F=sm?15:17;
      /* its words go to the first place where they cross neither line: under it, inside the gap, over it */
      const two=[`${pt(wg)} points ${side}`,`widest, ${day(rows[wi][0])}`],tri=[`${pt(wg)} points`,`${side} on`,day(rows[wi][0])],wide=L=>Math.max(L[0].length*F*.455,...L.slice(1).map(q=>q.length*6.6))+3;
      const hits=([x0,x1,y0,y1])=>x0<(sm?0:l)||x1>w-r+4||y1>h-b-1||y0<t-6?99:[A,M].reduce((c,P)=>{for(let i=0;i<n-1;i++){if(!P[i]||!P[i+1])continue;for(let f=0;f<1;f+=.1){const X=P[i][0]+(P[i+1][0]-P[i][0])*f,Y=P[i][1]+(P[i+1][1]-P[i][1])*f;if(X>x0&&X<x1&&Y>y0&&Y<y1)c++}}return c},0);
      const spots=[[two,'middle',gx,low+6],...[mid-20,y(0)+7,y(0)-44].flatMap(Y=>[[two,'start',gx+9,Y],[two,'end',gx-9,Y]]),...[mid-29,y(0)+7,y(0)-62].flatMap(Y=>[[tri,'start',gx+9,Y],[tri,'end',gx-9,Y]]),[two,'middle',gx,up-46]].map(([L,an,X,Y],i)=>{const W=wide(L),x0=an==='middle'?X-W/2:an==='end'?X-W:X;return{L,an,X,Y,c:hits([x0,x0+W,Y,Y+6+L.length*17])+(y(0)>Y&&y(0)<Y+6+L.length*17?.5:0)+i*.01}}).sort((p,q)=>p.c-q.c)[0];
      const cap2=()=>`style="stroke:var(--ink);stroke-width:1.75"`;
      s+=`<g class="note">${VL(gx,up,low,'stroke:var(--ink);stroke-width:1.75')}${[ya,ym].map(q=>H(gx-5,gx+5,q).replace('class="grid"',cap2())).join('')}${spots.c>=1?'':spots.L.map((q,i)=>T(spots.X,spots.Y+F-1+i*17,q,i?'n':'v',spots.an,i?'':`style="font-size:${F}px"`)).join('')}</g>`;
      const a=A.at(-1),m=M.filter(Boolean).at(-1);s+=tip(...m,'var(--mkt)')+tip(...a,'var(--yours)');
      const gap=18;let la=a[1],lb=m[1];if(Math.abs(la-lb)<gap){const c=(la+lb)/2,u=la<=lb?-1:1;la=c+u*gap/2;lb=c-u*gap/2}
      s+=T(x(n-1)+10,la+5,'The list','v','start','style="fill:var(--yours-t)"')+T(x(n-1)+10,lb+5,sm?L.ix.p:L.ix.s,'n','start','style="font-size:15px;fill:var(--mkt-t);font-weight:600"')+'<g class="cur"></g>';
      return{h,svg:s,x,top:t-6,bot:h-b,cur:i=>VL(x(i),t-6,h-b)+(rows[i][2]==null?'':tip(x(i),y(rows[i][2]),'var(--mkt)'))+tip(x(i),y(rows[i][1]),'var(--yours)')};
    }});
  const hd=el('h2','live-head',head+'.');host.prepend(hd);
  const tg=el('p','fine live-tag');tg.innerHTML=`<span class="tag"><svg class="ln"><use href="#k-live"/></svg>Live</span> Earned by the old rules for selling, in force until December 2026.${v.ex?` Live to ${day(D.as_of)}; the dotted end is an example.`:''}`;host.append(tg);
}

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
  B('#c-b4',{label:`Vodafone Idea had ${z.shares_crore_then} crore shares in December 2018 and has ${z.shares_crore_now.toLocaleString('en-IN')} crore now`,cap:'one square is 874 Cr shares.',draw(w,e){const l=e+60,g=4,a=Math.min(34,(w-e-l-6*g)/7),yy=[4,4+a+22];let s='';const sq=(x,y,f)=>`<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${(a*f).toFixed(1)}" height="${a.toFixed(1)}" rx="2" style="fill:var(--mkt)"/>`;
      s+=T(e,yy[0]+a/2+5,'2018','n')+sq(l,yy[0],1)+T(l+a+10,yy[0]+a/2+6,`${z.shares_crore_then} Cr`,'v num');
      s+=T(e,yy[1]+a/2+5,'Now','n');for(let i=0;i<Math.ceil(ix);i++)s+=sq(l+(i%7)*(a+g),yy[1]+Math.floor(i/7)*(a+g),Math.min(1,ix-i));
      const lx=l+(Math.ceil(ix)%7)*(a+g),y2=yy[1]+(a+g);s+=T(l,y2+a+22,`${z.shares_crore_now.toLocaleString('en-IN')} Cr`,'v num');
      return{h:y2+a+28,svg:s}}});
}
function ages(v){
  const R=[['Prices, the list, the index',`Close of ${day(v.asOf,{wd:1,y:1})}${v.late?`, ${num(v.late)} trading days late`:''}${v.ex?` (example); real prices to ${day(D.as_of,{y:1})}`:''}`],['The 20 shares of each list','Bought or kept on 1\u00a0Dec 2026'],['Company profits','Quarter to 30\u00a0Sep 2026'],['Results dates','As announced by 28\u00a0Dec 2026'],['Foreign money','By trading day, to 24\u00a0Dec 2026'],['Live record',`Since ${day(LISTS[cur].start,{y:1})}`],['Worked out on past prices','From 1999, 2010 or December 2021, to November 2026'],['Past patterns','From 1999, 2000 or 2010, as each one says']];
  put('ageShort',`Prices of ${day(v.asOf)}${v.late?', late':''}. Profits to 30\u00a0Sep.`);
  $('#age').innerHTML=`<tbody>${R.map(r=>`<tr><th scope="row">${r[0]}</th><td>${r[1]}</td></tr>`).join('')}</tbody>`;
}

/* ================= wire up ================= */
let cur='total_market',V=null,dayId='today';
function render(){
  const L=LISTS[cur];V=look(dayId,cur);
  put('real',`<b>Example day.</b> From here down, every figure is the real one of ${day(D.as_of,{y:1})}.`);put('real2',`<b>Example day.</b> The market below is the real one of ${day(D.as_of,{y:1})}, not the example.`);
  hero(V,cur,L);if(V.none)return;
  /* the two ways on open the list being read; the young lists have no picture of moves and no table of months there: they open at the top part */
  $('#to-actions').href='actions'+(LQ[cur]?`?list=${LQ[cur]}#tonight`:'#moves');$('#to-portfolio').href='portfolio'+(LQ[cur]?`?list=${LQ[cur]}#result`:'#months');results(V,cur,L);know(cur);steps(V,cur,L);next(V,cur,L);beads(V,cur,L);rows(cur,L);dates(V,cur);back(cur,L);leaders(cur,L);market(V,cur,L);fall(V,cur,L);longRun(V,cur,L);ages(V);
}
const P0=new URLSearchParams(location.search);
let saved=store.get('list');if(LISTS[P0.get('list')])saved=P0.get('list');
if(LISTS[saved]){cur=saved;$(`input[name=list][value=${saved}]`).checked=true}
if(VIEWS[P0.get('day')])dayId=P0.get('day');
if(P0.get('strip')==='0'){$('#pv').remove();if(!P0.get('day'))dayId='clock'}else $('#pv-day').value=dayId;
/* the site's own pages: links that lead nowhere in this preview, and say so */
$('#menu').innerHTML=['Dashboard','Actions','Screener','Portfolio','Market','Indices','Sectors','Watchlist','Backtest','Data','Guide'].map((p,i)=>`<li><a href="#${p.toLowerCase()}-page" ${i?`data-page="${p}"`:'aria-current="page"'}>${p}</a></li>`).join('');
let soonT;document.addEventListener('click',e=>{const a=e.target.closest('a[data-page],.menu a');if(!a)return;e.preventDefault();const m=$('#menu');if(m.hasAttribute('popover')&&m.matches(':popover-open'))m.hidePopover();
  if(!a.dataset.page){$('#today').scrollIntoView();return}const s=$('#soon');s.textContent=`${a.dataset.page} opens on the finished site.`;s.classList.add('on');clearTimeout(soonT);soonT=setTimeout(()=>s.classList.remove('on'),3200)});
/* one navigation list: in a row where it fits, behind a button where it does not */
const menu=$('#menu'),site=$('#site'),hdr=$('#bar');let hw=0;
function fit(){const W=hdr.clientWidth;if(W===hw)return;hw=W;menu.removeAttribute('popover');hdr.classList.add('is-wide');const ok=menu.scrollWidth<=menu.clientWidth+1;hdr.classList.toggle('is-wide',ok);if(!ok)menu.setAttribute('popover','auto');
  /* the part of the header that scrolls away; what is left is the choice of list */
  document.documentElement.style.setProperty('--navh',(ok||phone.matches?site.offsetHeight:0)+'px')}
/* what is folded on the phone stands open on a larger screen; there its heading replaces the line to tap */
const folds=$$('details.rest,details.look'),wideNow=()=>{const w=!phone.matches;folds.forEach(d=>{d.open=w;const s=$('summary',d);w?s.setAttribute('tabindex','-1'):s.removeAttribute('tabindex')});
  /* one heading, two places: above the fall on the phone, under it on the computer */
  $(w?'#slot-wide':'#slot-phone').append($('#fall-words'))};
wideNow();render();fit();new ResizeObserver(fit).observe(hdr);document.fonts.ready.then(()=>{hw=0;fit()});
/* nothing moves under a finger: what stands in the middle of the screen stays there when a list, a question or an order changes */
let quiet=0;
const still=fn=>{const mid=innerHeight*.45;let a=null,d0=1e9;if(scrollY>40)$$('figure.viz,.fall,#res,#know,#rows,#c-usual,#c-ways,.part>h2,.part>.one,.hero>div').forEach(e=>{const r=e.getBoundingClientRect();if(r.height<2)return;const d=r.top<=mid&&r.bottom>=mid?0:Math.min(Math.abs(r.top-mid),Math.abs(r.bottom-mid));if(d<d0){d0=d;a=e}});
  const t=a?.getBoundingClientRect().top;fn();if(!a)return;const n=a.getBoundingClientRect();if(n.height>1&&Math.abs(n.top-t)>.5){quiet=performance.now()+300;scrollBy({top:n.top-t,behavior:'instant'})}};
const change=(fn,say)=>{const run=()=>{still(fn);$('#say').textContent=say};if(document.startViewTransition&&!calm.matches){const t=document.startViewTransition(run);[t.ready,t.finished].forEach(q=>q.catch(()=>{}))}else run()};
$$('input[name=list]').forEach(i=>i.addEventListener('change',()=>{cur=i.value;store.set('list',cur);beadAt=null;change(render,`Now showing the ${LISTS[cur].mid||LISTS[cur].name} list`)}));
$('#pv-day')?.addEventListener('change',e=>{dayId=e.target.value;change(render,'Preview changed')});
$$('input[name=ask]').forEach(i=>i.addEventListener('change',()=>{ask=i.value;beads(V,cur,LISTS[cur],true)}));
$$('input[name=order]').forEach(i=>i.addEventListener('change',()=>{order=i.value;rows(cur,LISTS[cur],true);$('#say').textContent=order==='room'?'Rows in order of least room':'Rows in order of the change this month'}));
$('#all20').addEventListener('click',e=>{all20=!all20;const b=e.currentTarget,t=b.getBoundingClientRect().top,row1=()=>$('#rows .row[data-s]').getBoundingClientRect().top,r0=row1();if(!all20&&order!=='room'){order='room';$('input[name=order][value=room]').checked=true}rows(cur,LISTS[cur]);/* opened, the choice of order appears above the rows: the rows stay where they were. Shut, the button does */quiet=performance.now()+300;scrollBy({top:all20?row1()-r0:b.getBoundingClientRect().top-t,behavior:'instant'})});
phone.addEventListener('change',()=>{wideNow();render()});
document.addEventListener('click',e=>{const a=e.target.closest('a[href="#ages"]');if(a)$('#ages').open=true});
addEventListener('beforeprint',()=>folds.forEach(d=>d.open=true));
/* phone: the choice of list leaves with the page and comes back, as a slim bar, as soon as the reader scrolls up */
let lastY=scrollY,ran=0;addEventListener('scroll',()=>{const y=scrollY,d=y-lastY;if(performance.now()<quiet){lastY=y;return}ran=d*ran<0?d:ran+d;lastY=y;if(y<hdr.offsetHeight)hdr.classList.remove('away');else if(ran>6)hdr.classList.add('away');else if(ran<-6)hdr.classList.remove('away')},{passive:true});
const links=$$('.stops a'),spots=[['today','#today'],['list','#list'],['market','#market'],['market','.deep']];
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting)links.forEach(a=>{const on=a.hash==='#'+e.target.dataset.stop;on?a.setAttribute('aria-current','true'):a.removeAttribute('aria-current')})}),{rootMargin:'-45% 0px -54% 0px'});
spots.forEach(([id,s])=>{const e=$(s);e.dataset.stop=id;io.observe(e)});
/* the tabs and the slim bar take the colour of the part they lie on */
const parts=[...$$('.zone'),$('.foot')].filter(Boolean),tone=e=>e.matches('.deep')?'deep':['z1','z2','z3'].find(z=>e.classList.contains(z))||'z1';
[[$('.stops'),'-96% 0px -3% 0px'],[hdr,'-3% 0px -96% 0px']].forEach(([bar,m])=>{const o=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting)bar.dataset.on=tone(e.target)}),{rootMargin:m});parts.forEach(p=>o.observe(p))});
/* at the very top the bar lies on no part: it takes the first one's colour, after a jump too */
addEventListener('scroll',()=>{const h=$('#bar');if(scrollY<h.offsetHeight)h.dataset.on=tone(parts[0])},{passive:true});
