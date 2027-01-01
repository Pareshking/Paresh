/* ---------- words, dates, numbers ---------- */
const D=JSON.parse(document.getElementById('data').textContent);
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
const toShare=c=>'../fin_stock/stock.html?s='+encodeURIComponent(c);
/* ---------- Back ----------
   a touch on a link inside the page notes how far the reader was; Back puts him there again, not at the top of the last tab. Two frames later, so that it comes after the browser's own jump and a page's */
addEventListener('click',e=>{if(e.target.closest?.('a[href^="#"]'))try{history.replaceState({...history.state,y:scrollY},'')}catch{}},true);
addEventListener('popstate',e=>{const y=e.state?.y;if(y!=null)requestAnimationFrame(()=>requestAnimationFrame(()=>scrollTo({top:y,behavior:'instant'})))});
