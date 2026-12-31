/* THE THEME'S SCRIPT: what every page needs, and nothing that knows a page's data. It stands first in the page's own script (src/build.js), so a page simply uses these names.
   frame() draws one picture; header(), folds(), slimBar(), tabs() wake the shared parts when the page calls them. How to: THEME.md.
   Day and night need no script: every colour is a name of theme.css, inside the pictures too, and the name changes with the device. */
/* ---------- words, dates, numbers ---------- */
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
const EASE='cubic-bezier(.3,.1,.2,1)'; // the same as --ease in theme.css, for marks that a script moves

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
    /* room for the longest reading is kept from the start, so the picture never moves under a finger: every reading is laid out once, unseen, and the tallest counts; where there are a thousand, only those a page names (longest: their numbers) */
    keep=()=>{[0,1,2].forEach(k=>rd.style.removeProperty('--w'+k));const all=el('div','rd-all');all.setAttribute('aria-hidden','true');const lay=t=>{const q=el('p','rd num');q.append(...bits(t));all.append(q)};if(o.longest)[...(o.rest?[o.rest]:[]),...o.longest.map(o.tip)].forEach(lay);else for(let i=o.rest?-1:0;i<o.n;i++)lay(i<0?o.rest:o.tip(i));(o.also||[]).forEach(lay);host.append(all);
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
/* ---------- drawing: small pieces of SVG as text. x to the right, y down, both in px ---------- */
const pathOf=pts=>'M'+pts.map(p=>p[0].toFixed(1)+' '+p[1].toFixed(1)).join('L');
/* a line of figures. kind: 'yours', 'mkt', 'yours replay', and 'yours replay sm' in a narrow picture */
const trace=(pts,kind)=>`<path class="line ${kind}" d="${pathOf(pts)}"/>`;
/* a bar. kind: 'yours', 'mkt', 'mkt open' */
const bar=(x,y,w,h,kind)=>`<rect class="mark ${kind}" x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${w.toFixed(1)}" height="${h}" rx="2"/>`;
/* T: words, H: a line across, VL: an upright line, dot: one share, tip: the end of a line and the point being read */
const T=(x,y,t,c='',a='start',s='')=>`<text x="${x.toFixed(1)}" y="${y.toFixed(1)}" class="${c}" text-anchor="${a}" ${s}>${t}</text>`;
const H=(x1,x2,y,c='grid')=>`<line x1="${x1}" x2="${x2}" y1="${y.toFixed(1)}" y2="${y.toFixed(1)}" class="${c}"/>`;
const VL=(x,y1,y2,s='stroke:var(--ink);stroke-width:1')=>`<line x1="${x.toFixed(1)}" x2="${x.toFixed(1)}" y1="${y1.toFixed(1)}" y2="${y2.toFixed(1)}" style="${s}"/>`;
const dot=(x,y,c,r=5)=>`<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${r}" style="fill:${c};stroke:var(--bg);stroke-width:2"/>`;
/* a line's end or reading point: a small upright bar, because a round dot is always one share */
const tip=(x,y,c)=>`<rect x="${(x-2.5).toFixed(1)}" y="${(y-7).toFixed(1)}" width="5" height="14" rx="2" style="fill:${c};stroke:var(--bg);stroke-width:2;paint-order:stroke"/>`;
/* the shares the reader ticked, kept on this device under one name for the whole site; each is ringed wherever it is drawn */
let mine=new Set(JSON.parse(store.get('mine')||'[]'));
const ring=(s,x,y,r)=>`<circle class="mine${mine.has(s)?' on':''}" data-mine="${s}" cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${r.toFixed(1)}"/>`;
/* the one list of the reader's shares. mine: the codes he holds. The Watchlist keeps its own rows beside it ('watch': {c code, h held, d day it was put in}); a page that changes mine calls keepMine(day of the prices), and both are written, so that no page forgets what another was told */
const keepMine=on=>{store.set('mine',JSON.stringify([...mine]));let w=null;try{w=JSON.parse(store.get('watch')||'null')}catch{}if(!Array.isArray(w)){if(!mine.size)return;w=[]}
  w.forEach(x=>{x.h=mine.has(x.c)});mine.forEach(c=>{if(!w.some(x=>x.c===c))w.push({c,h:true,d:on})});store.set('watch',JSON.stringify(w))};
/* a share's name as a link to its own page: the class .nl. Its address stands here, once. more: what else the link carries, as 'data-go="…"'; small: a second line inside it */
const toShare=c=>'stock?stock='+encodeURIComponent(c);
const shareLink=(c,name,small='',more='')=>`<a class="nl" href="${toShare(c)}" ${more}><span>${name}</span>${small?`<small>${small}</small>`:''}</a>`;
/* signs a page may not have in its own drawer: a file to take along (never the arrow down, which means "further down this page"), the glass of a field */
{const S={'i-file':'<symbol id="i-file" viewBox="0 0 20 20"><path d="M4.5 2.4h7l4 4.2v11h-11Z M11.3 2.6v4.2h4" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/><path d="M7.4 10.6h5.2M7.4 13.8h5.2" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></symbol>','i-find':'<symbol id="i-find" viewBox="0 0 24 24"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="2.2"/><path d="M15.5 15.5 21 21" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></symbol>'},d=$('symbol')?.parentNode;if(d)for(const k in S)if(!document.getElementById(k))d.insertAdjacentHTML('beforeend',S[k])}
/* ---------- a field that finds a share while one types ----------
   seekBox(id, what it is for, words in the empty field) gives the markup; seek(host,{find,pick,none,miss}) wakes it.
   find(letters only, as typed) gives rows {k: code, html}; pick(row, input); none(as typed) the words when nothing fits; miss(as typed), if wanted, when one leaves or presses Enter with nothing found.
   finder([[code, name], …]) is a find() for a page's own shares: the exact code or name first, then what begins with the word, then a later word of a name */
const seekBox=(id,label,hint='Name or code')=>`<div class="seek" id="${id}"><label class="vh" for="${id}-q">${label}</label>${ico('find').replace('<svg','<svg aria-hidden="true"')}<input id="${id}-q" type="text" role="combobox" aria-expanded="false" aria-controls="${id}-l" aria-autocomplete="list" autocomplete="off" spellcheck="false" placeholder="${hint}"><div class="hits" id="${id}-l" role="listbox" aria-label="Shares found" hidden></div></div>`;
const finder=(all,row=(c,n)=>`<b>${n}</b> <small>${c}</small>`)=>{const L=t=>t.toLowerCase().replace(/&amp;|&/g,'and').replace(/[^a-z0-9]/g,''),W=t=>t.toLowerCase().replace(/&amp;|&/g,' and ').replace(/[^a-z0-9]+/g,' ').trim(),R=all.map(([c,n])=>({k:c,html:row(c,n),c:L(c),n:L(n),w:' '+W(n)}));
  return(q,raw)=>{const w=W(raw),O=new Set();[r=>r.c===q,r=>r.n===q,r=>r.c.startsWith(q)||r.n.startsWith(q),r=>r.w.includes(' '+w)].forEach(f=>R.forEach(r=>f(r)&&O.add(r)));return[...O]}};
function seek(host,o){
  const inp=$('input',host),hits=$('.hits',host),bare=t=>t.toLowerCase().replace(/&/g,'and').replace(/[^a-z0-9]/g,'');let on=-1,rows=[];
  const shut=()=>{hits.hidden=true;inp.setAttribute('aria-expanded',false)};
  const show=()=>{const q=bare(inp.value),all=q?o.find(q,inp.value.trim()):[];rows=all.slice(0,6);on=-1;hits.hidden=!q;inp.setAttribute('aria-expanded',!!q);inp.removeAttribute('aria-activedescendant');hits.innerHTML=rows.length?(all.lead?`<p class="no">${all.lead}</p>`:'')+rows.map((r,i)=>`<button type="button" role="option" id="${hits.id}${i}" data-i="${i}" tabindex="-1">${r.html}</button>`).join(''):q?`<p>${o.none?o.none(inp.value.trim()):'No share found.'}</p>`:''};
  const go=i=>{const r=rows[i];if(!r)return;shut();o.pick(r,inp)};
  const mark=()=>{$$('button',hits).forEach((b,i)=>b.setAttribute('aria-selected',i===on));on<0?inp.removeAttribute('aria-activedescendant'):inp.setAttribute('aria-activedescendant',hits.id+on)};
  inp.addEventListener('input',show);inp.addEventListener('focus',()=>inp.value&&show());
  inp.addEventListener('keydown',e=>{if(e.key==='ArrowDown'||e.key==='ArrowUp'){if(!rows.length)return;e.preventDefault();on=(on+(e.key==='ArrowDown'?1:-1)+rows.length)%rows.length;mark()}else if(e.key==='Enter'){e.preventDefault();rows.length?go(on<0?0:on):o.miss&&bare(inp.value)&&(shut(),o.miss(inp.value.trim()))}else if(e.key==='Escape')shut()});
  hits.addEventListener('pointerdown',e=>e.preventDefault());hits.addEventListener('click',e=>{const b=e.target.closest('button');if(b)go(+b.dataset.i)});
  inp.addEventListener('blur',()=>setTimeout(()=>{if(host.contains(document.activeElement))return;const said=!hits.hidden&&!rows.length&&bare(inp.value);shut();if(said&&o.miss)o.miss(inp.value.trim())},120));
}
/* a name that must be readable over lines and dots */
const HALO=(w=4)=>`paint-order:stroke;stroke:var(--bg);stroke-width:${w}px;stroke-linejoin:round`;

/* ---------- header ----------
   one navigation list: in a row where it fits, behind a button where it does not */
function header(){
  const menu=$('#menu'),site=$('#site'),hdr=$('#bar');let hw=0;
  function fit(){const W=hdr.clientWidth;if(W===hw)return;hw=W;menu.removeAttribute('popover');hdr.classList.add('is-wide');const ok=menu.scrollWidth<=menu.clientWidth+1;hdr.classList.toggle('is-wide',ok);if(!ok)menu.setAttribute('popover','auto');
    /* the part of the header that scrolls away; what is left is the page's own choice */
    document.documentElement.style.setProperty('--navh',(ok||phone.matches?site.offsetHeight:0)+'px')}
  fit();new ResizeObserver(fit).observe(hdr);document.fonts.ready.then(()=>{hw=0;fit()});
}
/* ---------- folds ----------
   what is folded on the phone stands open on a larger screen; there its heading replaces the line to tap.
   Gives back the function to call at the start and whenever the phone's width is crossed. also(wide): what else changes place then */
function folds(also){
  const all=$$('details.rest,details.look');
  addEventListener('beforeprint',()=>all.forEach(d=>d.open=true));
  return()=>{const w=!phone.matches;all.forEach(d=>{d.open=w;const s=$('summary',d);w?s.setAttribute('tabindex','-1'):s.removeAttribute('tabindex')});also?.(w)};
}
/* ---------- nothing moves under a finger ----------
   what stands in the middle of the screen stays there when a choice changes. holds(): what else on this page may be held, beside pictures and headings */
let quiet=0,HOLD='figure.viz,.part>h2,.part>.one';
const holds=more=>{HOLD+=','+more};
const still=fn=>{const mid=innerHeight*.45;let a=null,d0=1e9;if(scrollY>40)$$(HOLD).forEach(e=>{const r=e.getBoundingClientRect();if(r.height<2)return;const d=r.top<=mid&&r.bottom>=mid?0:Math.min(Math.abs(r.top-mid),Math.abs(r.bottom-mid));if(d<d0){d0=d;a=e}});
  const t=a?.getBoundingClientRect().top;fn();if(!a)return;const n=a.getBoundingClientRect();if(n.height>1&&Math.abs(n.top-t)>.5){quiet=performance.now()+300;scrollBy({top:n.top-t,behavior:'instant'})}};
/* change(what to do, what to say to a reader who listens) */
const change=(fn,say)=>{const run=()=>{still(fn);$('#say').textContent=say};if(document.startViewTransition&&!calm.matches){const t=document.startViewTransition(run);[t.ready,t.finished].forEach(q=>q.catch(()=>{}))}else run()};
/* ---------- slim bar ----------
   phone: the choice leaves with the page and comes back, as a slim bar, as soon as the reader scrolls up */
function slimBar(){
  const hdr=$('#bar');let lastY=scrollY,ran=0;
  addEventListener('scroll',()=>{const y=scrollY,d=y-lastY;if(performance.now()<quiet){lastY=y;return}ran=d*ran<0?d:ran+d;lastY=y;if(y<hdr.offsetHeight)hdr.classList.remove('away');else if(ran>6)hdr.classList.add('away');else if(ran<-6)hdr.classList.remove('away')},{passive:true});
}
/* ---------- Back ----------
   a touch on a link inside the page notes how far the reader was; Back puts him there again, not at the top of the last tab. Two frames later, so that it comes after the browser's own jump and a page's */
addEventListener('click',e=>{if(e.target.closest?.('a[href^="#"]'))try{history.replaceState({...history.state,y:scrollY},'')}catch{}},true);
addEventListener('popstate',e=>{const y=e.state?.y;if(y!=null)requestAnimationFrame(()=>requestAnimationFrame(()=>scrollTo({top:y,behavior:'instant'})))});
/* ---------- tabs ----------
   the tab of the part being read is marked. A tab's link names its part; more: parts that belong to a tab without being its link, as [['market','.deep']] */
function tabs(more=[]){
  const links=$$('.stops a'),spots=[...links.map(a=>[a.hash.slice(1),a.hash]),...more];
  const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting)links.forEach(a=>{const on=a.hash==='#'+e.target.dataset.stop;on?a.setAttribute('aria-current','true'):a.removeAttribute('aria-current')})}),{rootMargin:'-45% 0px -54% 0px'});
  spots.forEach(([id,s])=>{const e=$(s);e.dataset.stop=id;io.observe(e)});
  /* the tabs and the slim bar take the colour of the part they lie on */
  const parts=[...$$('.zone'),$('.foot')].filter(Boolean),tone=e=>e.matches('.deep')?'deep':['z1','z2','z3'].find(z=>e.classList.contains(z))||'z1';
  [[$('.stops'),'-96% 0px -3% 0px'],[$('#bar'),'-3% 0px -96% 0px']].forEach(([bar,m])=>{const o=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting)bar.dataset.on=tone(e.target)}),{rootMargin:m});parts.forEach(p=>o.observe(p))});
  /* at the very top the bar lies on no part: it takes the first one's colour, after a jump too */
  addEventListener('scroll',()=>{const h=$('#bar');if(scrollY<h.offsetHeight)h.dataset.on=tone(parts[0])},{passive:true});
}
