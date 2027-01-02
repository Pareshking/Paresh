/* THE THEME'S SCRIPT: what every page needs, and nothing that knows a page's data. It stands first in the page's own script (src/build.js), so a page simply uses these names.
   frame() draws one picture; header(), folds(), slimBar(), tabs() wake the shared parts when the page calls them. How to: THEME.md.
   Day and night need no script: every colour is a name of theme.css, inside the pictures too, and the name changes with the device. */
/* ---------- words, dates, numbers ---------- */
/* $.in: where they look when nothing is named: the page, or for a moment a hidden copy of a part of it */
const $=(s,r=$.in)=>r.querySelector(s), $$=(s,r=$.in)=>[...r.querySelectorAll(s)];$.in=document;
const MON=['January','February','March','April','May','June','July','August','September','October','November','December'];
const WD=['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'];
const dt=s=>{const[y,m,d]=s.slice(0,10).split('-').map(Number);return new Date(Date.UTC(y,m-1,d))};
const iso=d=>d.toISOString().slice(0,10);
const day=(s,o={})=>{const d=dt(s);return (o.wd?WD[d.getUTCDay()].slice(0,3)+' ':'')+d.getUTCDate()+'\u00a0'+MON[d.getUTCMonth()].slice(0,3)+(o.y?'\u00a0'+d.getUTCFullYear():'')};
const longDay=s=>dt(s).getUTCDate()+'\u00a0'+MON[dt(s).getUTCMonth()];
const wday=s=>WD[dt(s).getUTCDay()];
const NA='\u2013';
/* a share can rise more than tenfold: from a thousand per cent on the figure has its comma */
const bigNum=(v,p)=>{const a=Math.abs(v);return +a.toFixed(p)<1000?a.toFixed(p):a.toLocaleString('en-IN',{minimumFractionDigits:p,maximumFractionDigits:p})};
const sg=(v,p=1)=>v==null?NA:(Math.abs(v)<.5*10**-p?'':v>0?'+':'\u2212')+bigNum(v,p)+'%';
const un=(v,p=1)=>v==null?NA:bigNum(v,p)+'%';
const pt=v=>Math.abs(v).toFixed(1);
const NUM=['no','one','two','three','four','five','six','seven','eight','nine','ten','eleven','twelve'],num=n=>NUM[n]??String(n),cap=s=>s[0].toUpperCase()+s.slice(1);
/* the list of smaller companies chose from others until December 2026: 11 of the 17 sold on 31 December left for that alone (S415) */
const SMALLPOOL='Until December 2026 this list chose from companies worth ₹2,000 crore or more outside the 750; since the check of 30 December from those worth ₹1,000 crore or more outside the Nifty 1000.';
/* the chosen list in an address, the same words on every page: ?list=total, nifty1000, nifty500, small. listWord(k): the word to write. listAsked(): what the address asks for, or null; older words are still understood, in any letters, and those of the site before (?sys=nano, 1000) */
/* hashId(): the part of a page the address names, '' when it names none or cannot be read (a % that is no code stopped eight pages) */
const hashId=()=>{try{return decodeURIComponent(location.hash.slice(1))}catch{return ''}};
const listWord=k=>({tm:'total',n1000:'nifty1000',n500:'nifty500'})[k]||k,listAsked=(v=(q=>q.get('list')||q.get('sys'))(new URLSearchParams(location.search)))=>({__proto__:null,750:'tm',1000:'n1000',500:'n500',nano:'small',total:'tm',tm:'tm',total_market:'tm',nifty1000:'n1000',n1000:'n1000',nifty_1000:'n1000',nifty500:'n500',n500:'n500',nifty_500:'n500',small:'small',smaller_companies:'small'})[String(v||'').toLowerCase()]||null;
/* the list a reader chose goes with him: kept in his browser for the other pages, and written into the address, so that Back, a reload and a link he sends open it (S415). listFirst(): what a page starts
   with: the list of the address; where the address says nothing the one this entry of the history was seen with (Back: another list may have been chosen since, S422), then the kept one, which it then says;
   else Total Market, which every link to a part of a page or a choice means (the menu's "Find a share" names a field, not a part: the kept one). What an address or an entry names is on the screen now, so it goes along from here */
const listHold=k=>{try{localStorage.setItem('list',k)}catch{}};
const listKeep=k=>{listHold(k);const u=new URL(location.href);u.searchParams.delete('sys');u.searchParams.set('list',listWord(k));try{history.replaceState({...history.state,list:k},'',u);const f=window.__newlook;if(f)f.S.search=location.search/* the page is drawn with it already: a tap on a tab draws nothing again */}catch{}};
const listFirst=()=>{let k=listAsked();if(k)listHold(k);else if(!location.search&&/^(#find)?$/.test(location.hash)){k=listAsked(history.state?.list||'');if(k)listHold(k);else{try{k=listAsked(localStorage.getItem('list')||'')}catch{}if(k)listKeep(k);else try{history.replaceState({...history.state,list:'tm'},'',location.href)}catch{}}}return k||'tm'};
/* a number with the commas of India and p figures after the point: the same words as toLocaleString('en-IN',{both digits: p}) (2 million numbers compared, ties among them), without its rules, which take a phone 15 ms to read for each p */
const NFIN=[],inIN=(v,p=0)=>{const a=Math.abs(v),s=a+'';if(!(a<1e13)||s.includes('e'))return(NFIN[p]??=new Intl.NumberFormat('en-IN',{minimumFractionDigits:p,maximumFractionDigits:p})).format(v);
  let[i,f='']=s.split('.');if(f.length>p){const up=f[p]>'4';f=f.slice(0,p);if(up){const n=(+(i+f)+1+'').padStart(p+1,'0');i=n.slice(0,n.length-p);f=p?n.slice(-p):''}}else f=f.padEnd(p,'0');
  if(i.length>3)i=i.slice(0,-3).replace(/\B(?=(\d\d)+$)/g,',')+','+i.slice(-3);return(v<0||Object.is(v,-0)?'-':'')+i+(p?'.'+f:'')};
const ord=n=>n+(n%100>10&&n%100<14?'th':['th','st','nd','rd'][n%10]||'th');
const and=a=>a.length<2?a.join(''):a.slice(0,-1).join(', ')+' and '+a.at(-1);
const cr=v=>'\u20B9'+(v<10?v.toFixed(1):Math.round(v).toLocaleString('en-IN'))+'\u00a0Cr';
const calm=matchMedia('(prefers-reduced-motion: reduce)');
const el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
const ico=n=>`<svg class="ic" aria-hidden="true"><use href="#i-${n}"/></svg>`;
const howto=t=>`<p class="read"><b>How to read it:</b> ${t}</p>`,capt=t=>`<p class="read">${cap(t)}</p>`;
const phone=matchMedia('(max-width:47.99em)');
/* a list that holds no share at all, as at the end of October 2008: e is emptied() of src/newlook/lib/book_figures.py. The same words on Dashboard, Actions and Portfolio */
/* closes that are overdue: a trading day's are due by nine the next morning, Indian time. '' while they are in time, else the Dashboard's own warning. dates: [the check,
   the close it buys at], the next one first; shut: the holidays; busy: newer figures are on their way */
const NOWIN=()=>new Date(Date.now()+198e5).toISOString().slice(0,16),isPast=(d,now=NOWIN())=>now>=d+'T15:30';
/* is it still the evening of these closes, or the night after, until six? Only then are they "today's" and is it "tonight"; on a weekend or the next morning the day is named */
const NIGHTOF=(d,now=NOWIN())=>iso(new Date(+dt(now)-(now.slice(11)<'06:00'?864e5:0)))===d;
const overdue=(last,dates,shut,busy,now=NOWIN())=>{const to=+dt(now)-(now.slice(11)>='09:00'?1:2)*864e5,off=new Set(shut);let late=false;
  for(let t=+dt(last)+864e5;t<=to;t+=864e5)if(new Date(t).getUTCDay()%6&&!off.has(iso(new Date(t))))late=true;if(busy||!late)return'';
  const[W,B]=dates.find(s=>s[1]>last)||[];return`<b>Everything below is from ${day(last,{wd:1})}.</b> ${B&&isPast(B,now)?`A new list was due to be bought on ${day(B,{wd:1})}; this is still the old one.`:B===now.slice(0,10)?'A new list is due to be bought at today\u2019s close. We cannot show it until the prices arrive.':W&&isPast(W,now)?`The next check was due at the close of ${day(W,{wd:1})}. We cannot show it until the prices arrive.`:'We cannot say what has happened since.'}`};
/* the same warning at the top of a page that tells of no list: due is the calendar of the Dashboard (figures/dashboard.py, calendar) */
const lateTop=c=>{const t=c?overdue(FIGURES.as_of,c.dates,c.shut.map(r=>r[0]),FIGURES._busy):'',b=$('main .lead-band');if(t&&b)(b.querySelector('.wrap')||b).insertAdjacentHTML('afterbegin',`<div class="box"><svg class="ic"><use href="#i-care"/></svg><div><p>${t}</p></div></div>`)};
const INCASH=e=>`At the close of ${longDay(e.day)} its last ${e.sold===1?'share was':num(e.sold)+' shares were'} sold: each was past a line of the rule, and no share passed both filters. All its money is cash, on paper. Since ${longDay(e.since)} it ${Math.abs(e.a)<.05?'made nothing':(e.a<0?'lost ':'gained ')+un(e.a)}${e.b==null?'':`; ${e.joined?'its index':'the '+(e.ix||'market')} ${Math.abs(e.b)<.05?'stood still':(e.b<0?'lost ':'gained ')+un(e.b)}`}.${e.joined&&e.b!=null?' '+e.joined[2]:''}`;
/* two forms of a line that changes with a question stand in one place, one of them unseen: nothing below them moves */
const turns=(host,a,on)=>{host.innerHTML=a.map((t,i)=>`<div${i===on?'':' class="off" aria-hidden="true"'}>${t}</div>`).join('')};
const sure=(k,t)=>put(k,t?`<b>How sure?</b> ${t}`:'');
const touch=matchMedia('(hover:none)').matches,POINT=touch?'Touch':'Point at';
const EX='<span class="ex">Example</span>';
const store={get(k){try{return localStorage.getItem(k)}catch{return null}},set(k,v){try{localStorage.setItem(k,v)}catch{}}};
/* a heading's lines: the short first word of a sentence goes with what follows it, the short last one with what stands before it; neither is left alone */
const HEAD=h=>String(h??'').replace(/([.?!:](?:<\/\w+>)*\s(?:<\w+[^>]*>)*[A-Z]\w{0,4}) /g,'$1\u00a0').replace(/ (\w{1,4}[.?!])(?=(?:<\/\w+>|\s)*$)/,'\u00a0$1');
const put=(n,h)=>$$(`[data-t="${n}"]`).forEach(e=>{const H=e.closest('h1,h2,h3');e.innerHTML=h;if(H&&h){const a=H.offsetHeight;e.innerHTML=HEAD(h);if(H.offsetHeight>a+2)e.innerHTML=h/* not at the price of one more line */}e.toggleAttribute('hidden',!h)});
const EASE='cubic-bezier(.3,.1,.2,1)'; // the same as --ease in theme.css, for marks that a script moves

/* ---------- chart frame: SVG sized to its box, a fixed line of figures above it, a native slider to read it, its figures as a table ----------
   o.n points read along x; with o.near the pointer picks the nearest of g.pts instead */
const NS='http://www.w3.org/2000/svg';
/* ---------- whose turn it is ----------
   While a page's script runs for the first time frame() only sets a picture's parts up; it is drawn when the script has ended: what stands on the first screen just before the browser paints; the rest from the top down, a few at a time, each task about 12 ms, folded ones last.
   Nothing moves by it: whatever lies above the reader is drawn before he gets there (a scroll, a link inside the page, a fold being opened, printing), and a page that is entered at a part, gone back to or loaded again is drawn down to there first. Later calls of frame() (a choice, a turned phone) draw at once, as ever.
   The width of several pictures is read together, then they are measured and drawn, then all is written: the page is laid out once for all of them, not three times for each.
   QUEUE.now(host): this picture at once, for a script that reads what is in it. QUEUE.to(element): everything down to a screen below it, before a script goes there. QUEUE.do(host, f): any other work of the page that may wait like a picture. QUEUE.guard(f, bad): f(), and bad(error) also when a picture f set up fails at its turn. QUEUE.wait(promise): work that still changes the page.
   When all of it is done the page says so, for the checks: performance.mark('drawn') */
const QUEUE=(()=>{
  let L=[],first=true,going=false,said=false,holds=0,bad=null;
  const shut=h=>h.closest('details:not([open])'),before=(a,b)=>a===b?0:a.compareDocumentPosition(b)&4?-1:1;
  /* open ones first, in the order of the page */
  const sort=()=>{L.forEach(q=>q.s=shut(q.h)?1:0);L.sort((a,b)=>a.s-b.s||before(a.h,b.h))};
  const fail=(q,e)=>{if(q.bad)q.bad(e);else setTimeout(()=>{throw e})};
  /* a few together: read, then measure and draw, then write. until: when to stop taking more (those left keep their turn) */
  const run=(a,until=1/0)=>{a.forEach(q=>q.m=q.read?.());const W=[];for(const q of a){const i=L.indexOf(q);if(i<0)continue;L.splice(i,1);try{W.push([q,q.f(q.m)])}catch(e){fail(q,e)}if(performance.now()>until)break}W.forEach(([q,w])=>{try{if(typeof w==='function')w()}catch(e){fail(q,e)}})};
  /* everything that lies above a height of the screen, and what comes before it */
  const near=(q,y)=>!q.s&&!(q.h.getClientRects().length&&q.h.getBoundingClientRect().top>y);
  const down=y=>{sort();for(;;){const a=[];for(const q of L){if(a.length>3||!near(q,y))break;a.push(q)}if(!a.length)return;run(a)}};
  const to=e=>{sort();run(L.filter(q=>e.contains(q.h)||!q.s&&before(q.h,e)<0));down(e.getBoundingClientRect().top+innerHeight*1.5)};
  const all=()=>{while(L.length)run([...L])};
  const next=()=>{if(!L.length&&!holds&&!said){said=true;performance.mark('drawn')}if(going||!L.length)return;going=true;setTimeout(()=>{going=false;const t=performance.now()+(document.hidden?60:12);sort();while(L.length&&performance.now()<t){const s=L[0].s;run(L.slice(0,5).filter(q=>q.s===s),t)}next()})};
  const wait=p=>{holds++;const ok=()=>{holds--;next()};p.then(ok,ok)};
  /* what was measured before the letters came is measured once more with them: on the screen and above it at once, the rest in its turn */
  let late=null;const letters=(h,f,read)=>{if(document.fonts.status==='loaded')return;if(!late){late=[];wait(document.fonts.ready.then(()=>{L.push(...late);late=null;down(innerHeight)}))}late.push({h,f,read,own:1})};
  const target=()=>{const h=hashId();return h&&document.getElementById(h)};
  /* the script has ended. A plain visit: what is on the screen is drawn just before the browser paints, as a task of its own. A visit to a part, a way back or a reload: everything down to there at once, before the browser looks for the place */
  queueMicrotask(()=>{first=false;wait(document.fonts.ready.then(()=>{}));const n=performance.getEntriesByType?.('navigation')[0]?.type,e=target(),back=n&&n!=='navigate';let begun=false;
    const start=()=>{if(begun)return;begun=true;down(innerHeight);if(back){sort();run(L.filter(q=>!q.s))}else if(e)to(e);next()};
    if(back||e||document.hidden)start();else{requestAnimationFrame(start);setTimeout(start,120)}});
  addEventListener('scroll',()=>L.length&&down(innerHeight*1.5),{passive:true});
  addEventListener('click',e=>{if(!L.length)return;const s=e.target.closest?.('summary'),a=e.target.closest?.('a[href^="#"]'),t=a&&a.hash.length>1&&document.getElementById(a.hash.slice(1));if(s)run(L.filter(q=>s.parentNode.contains(q.h)));if(t)to(t)},true);
  addEventListener('toggle',e=>{if(L.length&&e.target.open)run(L.filter(q=>e.target.contains(q.h)&&!shut(q.h)))},true);
  addEventListener('beforeprint',all);
  return{add(h,f,read){L=L.filter(q=>q.h!==h||q.own);if(first)L.push({h,f,read,bad});else f(read())?.()},do(h,f){if(first)L.push({h,f:()=>{f()},bad,own:1});else f()},later(h,f){L.push({h,f:()=>{f()},own:1});next()},now(h){run(L.filter(q=>q.h===h))},to,all,wait,letters,guard(f,b){const was=bad;bad=b;try{return f()}catch(e){b(e)}finally{bad=was}}};
})();
/* the letters of a reading line, by its size: how wide a word is, asked once for each word */
const LETTERS={};
/* a picture whose ground is not its part's (dark in a light part, or the other way) says so: g.lies = [[tone, from, to], ...] in px of the picture, with the tones of tabs(); what is written under it lies on the last. tabs() watches these strips as it does the parts, so that the phone's tabs are never light on the dark */
let LIES=()=>{};
const lies=(box,a)=>{const S=[...box.querySelectorAll('.lies')];a.forEach(([t,y0,y1],i)=>{const e=S[i]||el('i','lies');e.dataset.tone=t;e.style.top=y0.toFixed(1)+'px';e.style.height=(y1-y0).toFixed(1)+'px';if(!S[i]){e.setAttribute('aria-hidden','true');box.append(e)}LIES(e)});
  const u=box.parentNode.querySelector(':scope>.under');if(u&&a.length){u.dataset.tone=a.at(-1)[0];LIES(u)}};
function frame(host,o){
  host.replaceChildren();
  let rd=null;if(o.n){rd=el('p','rd num');rd.setAttribute('aria-hidden','true');host.append(rd)}
  const box=el('div','plot');host.append(box);
  const svg=document.createElementNS(NS,'svg');svg.setAttribute('role','img');svg.setAttribute('aria-label',o.label);box.append(svg);
  let g=null,rng=null,keep=null,drawn=false,last=0;
  const paint=(w=Math.floor(box.clientWidth))=>{if(w<120)return;/* on the phone a picture runs from edge to edge; its words keep the margin */g=o.draw(w,phone.matches&&host.classList.contains('viz')?16:0);svg.setAttribute('viewBox',`0 0 ${w} ${g.h}`);svg.setAttribute('height',g.h);svg.innerHTML=g.svg;if(g.lies)lies(box,g.lies);o.painted?.(svg,g,w);
    if(rng){if(o.near)Object.assign(rng.style,{left:0,width:'100%',top:(g.top||0)+'px',height:((g.bot||g.h)-(g.top||0))+'px'});
      else{const a=g.x(0),b=g.x(o.n-1);Object.assign(rng.style,{left:100*a/w+'%',width:100*Math.max(1,b-a)/w+'%',top:g.top+'px',height:(g.bot-g.top)+'px'})}}};
  if(o.n){
    const words=t=>t.h+': '+t.r.map(r=>r[2]+' '+r[1]).join(', ');
    const bits=t=>[el('b','',t.h),...t.r.map(([c,v,n,k])=>{const s=el('span');if(c){const m=el('i',k||'');m.style.background=c;s.append(m)}s.append(el('strong','',v),document.createTextNode(' '+n));return s})];
    const line=i=>{const t=i<0?o.rest:o.tip(i);rd.replaceChildren(...bits(t));return words(t)};
    /* room for the longest reading is kept from the start, so the picture never moves under a finger: the readings are laid out once, unseen, and the tallest counts. Only those that can be it: all figures are equally wide (.num), so of the readings that differ only in their figures one stands for all; and of many words for one place only the widest count, or may need a second line. Their widths are asked of the letters, with 4 px to spare for what a drawn word and a measured one differ by (1.1 px at most, over 15,000 words of these pages). A few instead of thousands; the room is the same */
    const same=x=>String(x).replace(/\d/g,'0'),few=(w,font)=>{const S=[new Map,new Map,new Map],H=new Map,out=new Set,P=q=>(q[0]?'i'+(q[3]||''):'')+'|'+same(q[1])+'|'+same(q[2]);
      const take=t=>{t.r.slice(0,3).forEach((q,j)=>{const k=P(q);if(!S[j].has(k))S[j].set(k,t)});const n=t.r.length,k=[same(t.h),...t.r.slice(3).map(P)].join('|');if(!H.has(n))H.set(n,new Map);if(!H.get(n).has(k))H.get(n).set(k,t)};
      if(o.rest)take(o.rest);for(let i=0;i<o.n;i++)take(o.tip(i));(o.also||[]).forEach(take);
      const wide=(f,x)=>{x=same(x);const{F,W,cx}=font(),k=f+x;let v=W.get(k);if(v==null){if(cx.now!==F[f][0])cx.font=cx.now=F[f][0];W.set(k,v=cx.measureText(x).width+(x.split('0').length-1)*F[f][1])}return v},span=q=>wide(1,q[1])+wide(2,q[2]),mark=q=>q[0]?'i'+(q[3]||''):'';
      /* a column is as wide as its widest word, at most the line */
      S.forEach((m,j)=>{const G=new Map;m.forEach(t=>{const k=mark(t.r[j]);G.has(k)?G.get(k).push(t):G.set(k,[t])});G.forEach(a=>{if(a.length>3&&w>60){const W=a.map(t=>span(t.r[j])),x=Math.max(...W);a=x-4>w?[a[W.indexOf(x)]]:a.filter((_,i)=>W[i]>=Math.min(x,w)-4)}a.forEach(t=>out.add(t))})});
      /* the height: the first three words of a reading have one width in all of them; so its head (its width, or its number of lines: at least, at most) and what comes after those three decide. A reading is left out when another one is as high for certain */
      const rows=(x,r,lw)=>{let n=1,l='';for(const q of x.split(r)){if(l&&wide(0,(l+q).trimEnd())>lw){n++;l=q}else l+=q}return n};
      for(const m of H.values()){let a=[...m.values()];if(a.length>60&&w>60&&!a[0].r[3]){/* hundreds of names: a rough width first, the sum of the letters */const R=a.map(t=>{let v=0;for(const c of same(t.h))v+=wide(0,c);return v}),x=Math.max(...R);a=a.filter((_,i)=>R[i]>Math.min(x,w)*.92-8)}if(a.length>3&&w>60){const front=[];a=a.map(t=>{const h=same(t.h),v=wide(0,h),far=v>w-4;return{t,v,lo:far?rows(h,/(?<=[^\p{L}\p{N}])/u,w+4):1,hi:far?rows(h,/(?<= )/,w-4):1,r:t.r.slice(3).map(q=>[P(q),span(q)+(q[0]?20:0),mark(q)])}}).sort((p,q)=>q.lo-p.lo||q.r.reduce((x,y)=>x+y[1],q.v)-p.r.reduce((x,y)=>x+y[1],p.v)).filter(e=>{if(front.some(q=>(q.lo>1?q.lo>=e.hi:e.hi<2&&q.v-4>e.v)&&q.r.every((v,i)=>v[0]===e.r[i][0]||v[1]-(v[2]===e.r[i][2]?4:24)>e.r[i][1])))return false;front.push(e);return true}).map(e=>e.t)}a.forEach(t=>out.add(t))}
      return[...out]};
    /* m: the width and the edges of the line, read before anything is changed (read). Gives back what is to be written: the room itself */
    keep=m=>{const all=el('div','rd-all');all.setAttribute('aria-hidden','true');all.style.cssText=`inline-size:${m.rw}px;contain:strict`;host.append(all);
      const set=few(m.rw,()=>{const k=m.fs+document.fonts.status;if(!LETTERS[k]){const q=el('p','rd num'),o='0'.repeat(20),e=el('span'),t=el('strong','',o),b=el('b','',o);e.append(t,document.createTextNode(o));q.append(b,e);all.append(q);const cx=document.createElement('canvas').getContext('2d'),r=document.createRange(),F=[[b,b.firstChild],[t,t.firstChild],[e,e.lastChild]].map(([x,n])=>{const c=getComputedStyle(x),v=cx.font=`${c.fontWeight} ${c.fontSize} ${c.fontFamily}`;r.selectNodeContents(n);return[v,r.getBoundingClientRect().width/20-cx.measureText('0').width]});q.remove();LETTERS[k]={F,cx,W:new Map}}return LETTERS[k]});
      all.append(...set.map(t=>{const q=el('p','rd num');q.append(...bits(t));return q}));
      const col=[0,0,0],Q=[...all.children],cw=all.clientWidth;Q.forEach(q=>[...q.children].filter(e=>e.tagName==='SPAN').forEach((e,k)=>col[k]=Math.max(col[k],Math.ceil(e.getBoundingClientRect().width))));
      const V=col.map(v=>Math.min(v,cw)+'px');V.forEach((v,k)=>all.style.setProperty('--w'+k,v));
      let h=0;Q.forEach(q=>h=Math.max(h,q.getBoundingClientRect().height));all.remove();
      return()=>{V.forEach((v,k)=>rd.style.setProperty('--w'+k,v));rd.style.minBlockSize=Math.ceil(h+m.pb)+'px'}};
    const home=o.rest?-1:o.n-1;
    rng=el('input','scrub');Object.assign(rng,{type:'range',min:0,max:o.n-1,step:1,value:o.rest?0:o.n-1});rng.setAttribute('aria-label',o.read||'Read the chart point by point');box.append(rng);
    const show=i=>{if(!drawn)QUEUE.now(host);i=Math.max(0,Math.min(o.n-1,i));rng.value=i;rng.setAttribute('aria-valuetext',line(i));const cur=svg.querySelector('.cur');if(cur)cur.innerHTML=g.cur(i);box.classList.add('live')};
    const at=e=>{if(!drawn)QUEUE.now(host);const r=rng.getBoundingClientRect();if(!o.near)return Math.round((e.clientX-r.left)/r.width*(o.n-1));
      const b=box.getBoundingClientRect(),x=e.clientX-b.left,y=e.clientY-b.top,R=[...new Set(g.pts.map(p=>Math.round(p[1])))].sort((a,b)=>a-b),k=R.every((v,i)=>!i||v-R[i-1]>19)?1e-6:1;/* rows under one another: the height says which, sideways only parts the marks of one row */let m=0,d=1e9;g.pts.forEach((p,i)=>{const q=k*(p[0]-x)**2+(p[1]-y)**2;if(q<d){d=q;m=i}});return m%o.n};
    rng.addEventListener('pointermove',e=>show(at(e)));rng.addEventListener('pointerdown',e=>{const i=at(e);show(i);if(o.near)requestAnimationFrame(()=>show(i))});
    rng.addEventListener('input',e=>{if(!(o.near&&rng.matches(':active')))show(+rng.value)});rng.addEventListener('focus',()=>{if(rng.matches(':focus-visible'))show(+rng.value)});
    const off=()=>{box.classList.remove('live');line(home)};
    rng.addEventListener('pointerleave',e=>{if(e.pointerType==='mouse'&&!rng.matches(':focus-visible'))off()});rng.addEventListener('blur',off);
    rng.addEventListener('keydown',e=>{if(e.key==='Escape')off()});
    rng.setAttribute('aria-valuetext',line(home));
  }
  /* what is asked of the page before it is changed */
  const read=()=>{const w=Math.floor(box.clientWidth);if(!rd)return{w};const c=getComputedStyle(rd),n=k=>parseFloat(c[k]);return{w,fs:c.fontSize,rw:rd.getBoundingClientRect().width-n('paddingLeft')-n('paddingRight'),pb:n('paddingTop')+n('paddingBottom')}};
  if(host._ro)host._ro.disconnect();
  host._ro=new ResizeObserver(()=>{if(box.clientWidth!==last){last=box.clientWidth;box.classList.remove('live');const m=read(),k=keep?.(m);paint(m.w);k?.()}});
  host._paint=()=>drawn?paint():QUEUE.now(host);
  under(host,o);const said=()=>o.how?howto(o.how):o.cap?capt(o.cap):'',was=said();
  QUEUE.add(host,m=>{drawn=true;last=m.w;const k=keep?.(m);return()=>{paint(m.w);k?.();host._ro.observe(box);
    /* words that follow the drawing (a scale chosen while drawing) */
    const now=said();if(now!==was){const p=host.querySelector(':scope>.under>.read');if(p)p.outerHTML=now}
    /* the letters came later: the room is measured once more, with them */
    if(keep)QUEUE.letters(host,m=>host.contains(rd)?keep(m):null,()=>host.contains(rd)&&read())}},read);
}
/* a tall picture on a phone: when the line of figures above it has left the screen, a touch brings that line to the upper edge, over the picture; nothing else moves. It goes back when
   the touched place leaves the screen or something else is touched (S422: fourteen pictures of 578 to 854 px were read blind) */
const barFoot=()=>Math.max(0,$('#bar')?.getBoundingClientRect().bottom||0),nearRd=h=>{$('.rd',h).style.insetBlockStart=barFoot()+'px'};
addEventListener('pointerdown',e=>{const h=e.target.closest?.('figure.viz');$$('.rd-far').forEach(q=>q.closest('figure')!==h&&q.classList.remove('rd-far'));const r=h&&phone.matches&&e.target.closest('.plot')&&$('.rd:not(.held)',h);if(!r||r.parentElement!==h)return;
  if(r.classList.contains('rd-far')||r.getBoundingClientRect().top<barFoot()){r.classList.add('rd-far');nearRd(h)}},{capture:true,passive:true});
addEventListener('scroll',()=>$$('.rd-far').forEach(q=>{const h=q.closest('figure'),c=$('.cur',h)?.getBoundingClientRect();if(!c||!c.height||c.bottom<q.getBoundingClientRect().bottom||c.top>innerHeight)q.classList.remove('rd-far');else nearRd(h)}),{passive:true});
let uid=0;
/* the pictures whose table of figures is open, by name: a switch draws the picture anew, and its table stays open with the new figures in it, until the reader shuts it */
const OPENFIGS=new Set;
function under(host,o){
  if(!o.how&&!o.cap&&!o.table&&!o.turns)return;
  const u=el('div','under');if(o.turns){const t=el('div','turns');turns(t,o.turns,o.on);u.append(t)}
  if(o.how)u.innerHTML=howto(o.how);else if(o.cap)u.innerHTML=capt(o.cap);
  if(o.table){const b=el('button','figs','Figures'),t=folded(o.table,o.label);t.id='fig'+(++uid);t.hidden=true;b.type='button';b.setAttribute('aria-expanded','false');b.setAttribute('aria-controls',t.id);b.setAttribute('aria-label','Figures: '+o.label.split(/[.:]/)[0]);
    const k=host.id||host,show=on=>{t.hidden=!on;b.setAttribute('aria-expanded',on);if(on)t.fill();on?OPENFIGS.add(k):OPENFIGS.delete(k)};
    b.addEventListener('click',()=>show(t.hidden));u.append(b,t);if(OPENFIGS.has(k))show(true)}
  host.append(u);
}
function folded(t0,label){
  const wr=el('div','scroll');wr.tabIndex=0;wr.setAttribute('role','region');wr.setAttribute('aria-label','Figures: '+label.split(/[.:]/)[0]);
  wr.fill=()=>{if(wr.firstChild)return;const t=el('table'),hd=el('tr');t0.head.forEach(h=>{const c=el('th','',h);c.scope='col';hd.append(c)});const th=el('thead');th.append(hd);t.append(th);
    const tb=el('tbody');t0.rows.forEach(r=>{const tr=el('tr');r.forEach((v,i)=>{const c=el(i?'td':'th','',v);if(!i)c.scope='row';tr.append(c)});tb.append(tr)});t.append(tb);wr.append(t);wr.classList.toggle('short',[...tb.rows].every(r=>r.cells[0].textContent.length<15));queueMicrotask(()=>wr.parentNode&&sideways([wr]))};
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
/* a list the browser kept: lines without the form of one are left out; null: none is kept */
const keptList=k=>{try{const v=JSON.parse(store.get(k)||'null');return Array.isArray(v)?v.filter(x=>k==='mine'?typeof x==='string':typeof x?.c==='string'):null}catch{return null}};
let mine=new Set(keptList('mine')||[]);
/* another tab changed them: taken over here, or the next tick would write this tab's older list over it (S415) */
addEventListener('storage',e=>{if(e.key!=='mine'&&e.key!==null)return;const a=keptList('mine')||[];mine.clear();a.forEach(c=>mine.add(c));document.querySelectorAll('[data-mine]').forEach(c=>c.classList.toggle('on',mine.has(c.dataset.mine)));document.querySelectorAll('input[data-hold]').forEach(i=>i.checked=mine.has(i.dataset.hold))});
const ring=(s,x,y,r)=>`<circle class="mine${mine.has(s)?' on':''}" data-mine="${s}" cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${r.toFixed(1)}"/>`;
/* the one list of the reader's shares. mine: the codes he holds. The Watchlist keeps its own rows beside it ('watch': {c code, h held, d day it was put in}); a page that changes mine calls keepMine(day of the prices), and both are written, so that no page forgets what another was told */
const keepMine=on=>{store.set('mine',JSON.stringify([...mine]));let w=keptList('watch');if(!w){if(!mine.size)return;w=[]}
  w.forEach(x=>{x.h=mine.has(x.c)});mine.forEach(c=>{if(!w.some(x=>x.c===c))w.push({c,h:true,d:on})});store.set('watch',JSON.stringify(w))};
/* a share's name as a link to its own page: the class .nl. Its address stands here, once. more: what else the link carries, as 'data-go="…"'; small: a second line inside it */
const toShare=c=>'stock?stock='+encodeURIComponent(c);
const shareLink=(c,name,small='',more='')=>`<a class="nl" href="${toShare(c)}" ${more}><span>${name}</span>${small?`<small>${small}</small>`:''}</a>`;
/* signs a page may not have in its own drawer: a file to take along (never the arrow down, which means "further down this page"), the glass of a field */
{const S={'i-file':'<symbol id="i-file" viewBox="0 0 20 20"><path d="M4.5 2.4h7l4 4.2v11h-11Z M11.3 2.6v4.2h4" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/><path d="M7.4 10.6h5.2M7.4 13.8h5.2" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></symbol>','i-find':'<symbol id="i-find" viewBox="0 0 24 24"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="2.2"/><path d="M15.5 15.5 21 21" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></symbol>'},d=$('symbol')?.parentNode;if(d)for(const k in S)if(!document.getElementById(k))d.insertAdjacentHTML('beforeend',S[k])}
/* the words of a picture of many shares, for who listens: the first three, and where the others are read; two thousand letters in one breath help nobody */
const firstOf=(A,n=3)=>A.slice(0,n).join('; ')+(A.length>n?`. All ${A.length}, one by one, with the slider.`:'.');
/* ---------- a field that finds a share while one types ----------
   seekBox(id, what it is for, words in the empty field) gives the markup; seek(host,{find,pick,none,miss}) wakes it.
   find(letters only, as typed) gives rows {k: code, html}; pick(row, input); none(as typed) the words when nothing fits; miss(as typed), if wanted, when one leaves or presses Enter with nothing found.
   finder([[code, name], …]) is a find() for a page's own shares: the exact code or name first, then what begins with the word, then a later word of a name */
const seekBox=(id,label,hint='Name or code')=>`<div class="seek" id="${id}"><label class="vh" for="${id}-q">${label}</label>${ico('find')}<input id="${id}-q" type="text" role="combobox" aria-expanded="false" aria-controls="${id}-l" aria-autocomplete="list" autocomplete="off" spellcheck="false" placeholder="${hint}"><div class="hits" id="${id}-l" role="listbox" aria-label="Shares found" hidden></div></div>`;
const finder=(all,row=(c,n)=>`<b>${n}</b> <small>${c}</small>`)=>{const L=t=>t.toLowerCase().replace(/&amp;|&/g,'and').replace(/[^a-z0-9]/g,''),W=t=>t.toLowerCase().replace(/&amp;|&/g,' and ').replace(/[^a-z0-9]+/g,' ').trim(),R=all.map(([c,n])=>({k:c,html:row(c,n),c:L(c),n:L(n),w:' '+W(n)}));
  return(q,raw)=>{const w=W(raw),O=new Set();[r=>r.c===q,r=>r.n===q,r=>r.c.startsWith(q)||r.n.startsWith(q),r=>r.w.includes(' '+w)].forEach(f=>R.forEach(r=>f(r)&&O.add(r)));return[...O]}};
function seek(host,o){
  const inp=$('input',host),hits=$('.hits',host),bare=t=>t.toLowerCase().replace(/&/g,'and').replace(/[^a-z0-9]/g,'');let on=-1,rows=[],later;
  /* what was found is said as well, once the typing rests: a list that appears is silent */const tell=n=>{clearTimeout(later);later=setTimeout(()=>{const s=$('#say');if(s&&!hits.hidden)s.textContent=n?n+' found':hits.textContent},500)};
  const shut=()=>{hits.hidden=true;inp.setAttribute('aria-expanded',false)};
  /* a word in another script has no letter we know: it is said, not met with silence */const other=()=>!bare(inp.value)&&/\p{L}/u.test(inp.value);
  const show=()=>{const q=bare(inp.value),odd=other(),all=q?o.find(q,inp.value.trim()):[];rows=all.slice(0,6);on=-1;hits.hidden=!q&&!odd;inp.setAttribute('aria-expanded',!!q||odd);inp.removeAttribute('aria-activedescendant');hits.innerHTML=rows.length?(all.lead?`<p class="no">${all.lead}</p>`:'')+rows.map((r,i)=>`<button type="button" role="option" id="${hits.id}${i}" data-i="${i}" tabindex="-1">${r.html}</button>`).join(''):q?`<p>${o.none?o.none(inp.value.trim()):'No share found.'}</p>`:odd?'<p>Nothing found. Names and codes are here in English letters only.</p>':'';tell(all.lead?0:all.length)};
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
  /* a link of the menu to a part of this page: the menu does not stay over it */
  menu.addEventListener('click',e=>{if(e.target.closest('a')&&menu.matches(':popover-open'))menu.hidePopover()});
  /* nor over what the Tab key reaches after its last link */
  menu.addEventListener('focusout',e=>{const to=e.relatedTarget;if(to&&!menu.contains(to)&&!to.matches('.menu-btn')&&menu.matches(':popover-open'))menu.hidePopover()});
  function fit(){const W=hdr.clientWidth;if(W===hw)return;hw=W;menu.removeAttribute('popover');hdr.classList.add('is-wide');const ok=menu.scrollWidth<=menu.clientWidth+1;hdr.classList.toggle('is-wide',ok);if(!ok)menu.setAttribute('popover','auto');
    /* the part of the header that scrolls away; what is left is the page's own choice */
    document.documentElement.style.setProperty('--navh',(ok||phone.matches?site.offsetHeight:0)+'px')}
  QUEUE.do(hdr,()=>{fit();new ResizeObserver(fit).observe(hdr)});document.fonts.ready.then(()=>{hw=0;fit()});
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
/* ---------- the bar comes back ----------
   on its way down a page the bar leaves with it, and comes back whole, the menu with it, as soon as the reader scrolls up a little (.full); on the way down it goes again (.away). It lies over the page:
   nothing of the page moves. At the top it stands as it always did. A jump to a part of the page brings none, or it would lie on the heading one jumped to; an open menu keeps it, and so do the keys
   when they stand in it (theme.css). --barh: how high it is, for what sticks under it */
function slimBar(){
  const hdr=$('#bar'),menu=$('#menu'),root=document.documentElement;let lastY=null,ran=0,jump=0;QUEUE.do(hdr,()=>{lastY??=scrollY;const h=()=>root.style.setProperty('--barh',hdr.offsetHeight+'px');h();new ResizeObserver(h).observe(hdr)});
  const is=(full,away)=>{hdr.classList.toggle('full',full);hdr.classList.toggle('away',away)};
  addEventListener('click',e=>{if(e.target.closest?.('a[href^="#"]'))jump=performance.now()+1500},true);addEventListener('popstate',()=>{jump=performance.now()+1500});for(const t of['wheel','touchmove','pointerdown'])addEventListener(t,()=>{jump=0},{passive:true});
  addEventListener('scroll',()=>{const y=scrollY,d=y-(lastY??y),now=performance.now(),h=hdr.offsetHeight;lastY=y;if(now<quiet)return;
    if(y<2){ran=0;return is(false,false)}if(now<jump){jump=now+250;ran=0;return is(false,y>=h)}
    /* the frame is bringing him to his place (Back, a reload) */const F=window.__newlook?.S;if(F?.stay&&!F.hands)return;
    ran=d*ran<0?d:ran+d;if(y<h)hdr.classList.remove('away');else if(ran>6){if(!menu?.matches(':popover-open'))is(false,true)}else if(ran<-6)is(true,false)},{passive:true});
  /* a reading line that stands at the bar's foot goes with it */
  hdr.addEventListener('transitionend',()=>$$('.rd-far').forEach(q=>nearRd(q.closest('figure'))));
}
/* ---------- Back ----------
   a touch on a link inside the page notes how far the reader was; Back puts him there again, not at the top of the last tab. Two frames later, so that it comes after the browser's own jump and a page's */
addEventListener('click',e=>{if(e.target.closest?.('a[href^="#"]'))try{history.replaceState({...history.state,y:scrollY},'')}catch{}},true);
addEventListener('popstate',e=>{const y=e.state?.y;if(y!=null)requestAnimationFrame(()=>requestAnimationFrame(()=>scrollTo({top:y,behavior:'instant'})))});
/* a table wider than its box says so, in a line above it, at every width, once. The tables of Figures ask for it themselves (folded), a page's other boxes of the class .scroll get it from tabs(): when the page is drawn, and when a fold is opened */
const sideways=boxes=>boxes.forEach(t=>{if(t._told)return;t._told=1;const p=el('p','fine','More columns to the right: push the table sideways.'),o=new ResizeObserver(()=>{p.hidden=t.scrollWidth<=t.clientWidth+1});p.hidden=true;t.before(p);o.observe(t);if(t.firstElementChild)o.observe(t.firstElementChild)});
/* ---------- tabs ----------
   the tab of the part being read is marked, at the foot of the page that of the last part. A tab's link names its part; more: parts that belong to a tab without being its link, as [['market','.deep']] */
function tabs(more=[]){
  const wide=()=>sideways($$('main .scroll').filter(t=>$('table',t)));QUEUE.do($('#bar'),wide);addEventListener('toggle',()=>requestAnimationFrame(wide),true);
  const links=$$('.stops a'),spots=[...links.map(a=>[a.hash.slice(1),a.hash]),...more];
  const mark=h=>links.forEach(a=>a.hash===h?a.setAttribute('aria-current','true'):a.removeAttribute('aria-current')),atTop=()=>scrollY<10&&links[0]/* a short first part: the line at 45% of the screen is in the second already */;
  /* the last part on the page, whichever tab it has: one reads it, or what stands under it, when the page can go no further */
  const end=spots.map(([id,s])=>[id,$(s)]).sort((a,b)=>a[1].compareDocumentPosition(b[1])&4?-1:1).at(-1)[0],foot=$('.foot'),atEnd=()=>scrollY>10&&scrollY+innerHeight>=document.documentElement.scrollHeight-4;if(foot&&!spots.some(([,s])=>$(s)===foot))spots.push([end,'.foot']);
  const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting)mark(atTop()?links[0].hash:'#'+(atEnd()?end:e.target.dataset.stop))}),{rootMargin:'-45% 0px -54% 0px'});
  spots.forEach(([id,s])=>{const e=$(s);e.dataset.stop=id;io.observe(e)});
  /* the tabs and the slim bar take the colour of the part they lie on */
  const parts=[...$$('.zone,.zone~:is(aside,figure),:is(aside,figure):has(~.zone)'),$('.foot')].filter(Boolean),tone=e=>e.dataset.tone||(e.matches('.deep')?'deep':e.matches('.s2')?'z2':['z1','z2','z3'].find(z=>e.classList.contains(z))||'z1');
  const eyes=[[$('.stops'),'-96% 0px -3% 0px'],[$('#bar'),'-3% 0px -96% 0px']].map(([bar,m])=>{const on=new Set,o=new IntersectionObserver(es=>{es.forEach(({target:t,isIntersecting:i})=>{on.delete(t);if(i)on.add(t);else if(!t.isConnected)o.unobserve(t)});const a=[...on],e=a.filter(t=>t.matches('.lies,.under')).pop()||a.pop();if(e)bar.dataset.on=tone(e)},{rootMargin:m});parts.forEach(p=>o.observe(p));return o});
  /* a picture with a ground of its own (lies) counts before the part it stands in */
  LIES=e=>eyes.forEach(o=>o.observe(e));$$('.lies,.under[data-tone]').forEach(LIES);
  /* at the very top the bar lies on no part: it takes the first one's colour, after a jump too */
  addEventListener('scroll',()=>{const h=$('#bar');if(scrollY<h.offsetHeight)h.dataset.on=tone(parts[0]);if(atTop())mark(links[0].hash);else if(atEnd())mark('#'+end)},{passive:true});
}
