/* ---------- Indices and Sectors: words, lists whose rows open, small pieces of picture. Nothing here knows which page it is on ---------- */
const CO={HDFCBANK:'HDFC Bank',ICICIBANK:'ICICI Bank',RELIANCE:'Reliance Industries',BHARTIARTL:'Bharti Airtel',LT:'Larsen & Toubro',SBIN:'State Bank of India',AXISBANK:'Axis Bank',ETERNAL:'Eternal',INFY:'Infosys',KOTAKBANK:'Kotak Mahindra Bank'};
/* one set of sector names for the whole site */
const SEC={'Healthcare':'Healthcare','Automobile and Auto Components':'Automobiles','Consumer Services':'Consumer services','Realty':'Property','Textiles':'Textiles','Oil Gas & Consumable Fuels':'Oil and gas','Services':'Services','Information Technology':'Technology','Fast Moving Consumer Goods':'Everyday goods','Consumer Durables':'Household goods','Financial Services':'Finance','Capital Goods':'Capital goods','Chemicals':'Chemicals','Telecommunication':'Telecom','Power':'Power','Metals & Mining':'Metals and mining','Construction Materials':'Building materials','Construction':'Construction','Media Entertainment & Publication':'Media','Forest Materials':'Forest products','Diversified':'Diversified','Utilities':'Utilities'};
const S=id=>C[id]?.series,amp=t=>String(t).replace(/&/g,'&amp;');
const MK='var(--mkt)',MP='var(--mktp)',ML='var(--mktl)',INK='var(--ink)',I2='var(--ink2)';
/* +1.2 and +1.2%; p0 whole numbers; lev: within a tenth of an average is level, not above or below */
const p0=(v,u='')=>{if(v==null)return NA;const r=Math.round(v);return(r>0?'+':r<0?'\u2212':'')+Math.abs(r)+u},p1=(v,u='')=>v==null?NA:(Math.abs(v)<.05?'':v>0?'+':'\u2212')+Math.abs(v).toFixed(1)+u;
/* a figure of a table that fits a phone without its sign: the head says percent there */
const pu=v=>v==null?NA:p1(v)+'<span class="u">%</span>',lu=v=>v!=null&&Math.abs(v)<.1?'level':pu(v);
const lev=v=>v!=null&&Math.abs(v)<.1?'level':p1(v,'%'),inr=(v,d=0)=>v==null?NA:inIN(v,d);
const X=(a,b,x0,x1)=>v=>x0+(v-a)/(b-a)*(x1-x0);
/* a line kept as text by data.py: two letters a value, two spaces a gap */
const AB=Array.from({length:94},(_,i)=>String.fromCharCode(33+i)).filter(c=>!'"\\<&'.includes(c)).slice(0,90).join('');
const line=([lo,hi,s])=>{const k=(hi-lo)||1,o=[];for(let i=0;i<s.length;i+=2)o.push(s[i]===' '?null:lo+(AB.indexOf(s[i])*90+AB.indexOf(s[i+1]))/8099*k);return o};
/* a line with gaps, as one path */
const gapPath=(pts)=>{let d='',on=0;pts.forEach(p=>{if(p[1]==null||Number.isNaN(p[1])){on=0;return}d+=(on?'L':'M')+p[0].toFixed(1)+' '+p[1].toFixed(1);on=1});return d};
const stroke=(d,c,w=2,x='')=>`<path d="${d}" style="fill:none;stroke:${c};stroke-width:${w};stroke-linejoin:round;stroke-linecap:round;${x}"/>`;
/* blue is the market and its parts: MK the market (the Nifty Total Market; the Nifty 500 where a picture begins before October 2021), or an index alone in its picture; MP an index beside it; ML one of many that is not counted. Ink: axes, words, what was worked out afterwards.
   Marks: an upright bar is an index or a sector (full now, hollow a month ago), a diamond the market, a square one index among many */
const nib=(x,y,h,c=MP,w=6)=>`<rect x="${(x-w/2).toFixed(1)}" y="${(y-h/2).toFixed(1)}" width="${w}" height="${h}" rx="2" style="fill:${c};stroke:var(--bg);stroke-width:1.5;paint-order:stroke"/>`;
const hol=(x,y,h,c=MP,w=6)=>`<rect x="${(x-w/2).toFixed(1)}" y="${(y-h/2).toFixed(1)}" width="${w}" height="${h}" rx="2" style="fill:var(--bg);stroke:${c};stroke-width:1.5"/>`;
const dia=(x,y,r=7,c=MK,open)=>`<path d="M${x.toFixed(1)} ${(y-r).toFixed(1)}l${r} ${r}l${-r} ${r}l${-r} ${-r}Z" style="${open?`fill:var(--bg);stroke:${c};stroke-width:1.75`:`fill:${c};stroke:var(--bg);stroke-width:1.5;paint-order:stroke`}"/>`;
const sq=(x,y,s,c=MP,o=1)=>`<rect x="${(x-s/2).toFixed(1)}" y="${(y-s/2).toFixed(1)}" width="${s}" height="${s}" rx="2" style="fill:${c};fill-opacity:${o};stroke:var(--bg);stroke-width:1.25"/>`;
const box=(x,y,w,h,c=MP,open)=>`<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${Math.max(1.5,w).toFixed(1)}" height="${h.toFixed?h.toFixed(1):h}" rx="2" style="${open?`fill:var(--bg);stroke:${c};stroke-width:1.75`:'fill:'+c}"/>`;
const around=(x,y,w,h)=>`<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${w.toFixed(1)}" height="${h.toFixed(1)}" rx="4" style="fill:none;stroke:var(--ink);stroke-width:1.75"/>`;
/* a name that keeps its number, and a shorter form of it for a phone's picture */
const whole1=n=>n.replace(/ (\d+)$/,'\u00a0$1'),brief=n=>phone.matches?n.replace('Low Volatility','Low Vol.').replace('Midcap 150 Quality','Midcap Quality').replace('Nifty 100 ESG Sector','ESG Sector'):n;
/* the first of a month or a year on an axis of dates; days: ISO strings */
/* a mark from before the first day is left out */
const ticks=(days,marks,x,bot,y,fit=1e9)=>marks.map(([d,t])=>{const i=days.findIndex(q=>q>=d);if(i<0||days[0].slice(0,d.length)>d)return'';return VL(x(i),bot,bot+5,'stroke:var(--ink2);stroke-width:1')+T(Math.min(fit,x(i)),y,t,'','middle')}).join('');
/* which marks an axis of dates gets, by its length: the months, every third month, or the years; January carries its year where the line is longer than one */
const marksOf=days=>{const a=days[0],z=days.at(-1),ys=+z.slice(0,4)-a.slice(0,4),n=(ys*12)+(+z.slice(5,7))-a.slice(5,7);if(n>=24){const st=ys>8?2:1,o=[];for(let y=+z.slice(0,4)-(st>1?z.slice(0,4)%2:0);y>=+a.slice(0,4);y-=st)o.unshift([String(y),String(y)]);return o}
  const st=n>6?3:1,o=[];for(let q=0;q<=n;q++){const m=(+a.slice(5,7)-1+q)%12,y=+a.slice(0,4)+Math.floor((+a.slice(5,7)-1+q)/12);if(m%st===0)o.push([`${y}-${String(m+1).padStart(2,'0')}`,m===0&&n>12?String(y):MON[m].slice(0,3)])}return o};
/* a small picture in a row, drawn to its own width and again when that changes */
/* several at once: all widths are read first, then all are drawn, so the page is laid out once and not once a row; a picture whose width has not changed is not drawn again */
const picAll=a=>{const W=a.map(([host])=>Math.floor(host.clientWidth));a.forEach(([host,h,draw],i)=>{host._w=null;host._go=w=>{if(w===host._w)return;host._w=w;if(w>40)host.innerHTML=`<div class="plot"><svg viewBox="0 0 ${w} ${h}" height="${h}" aria-hidden="true">${draw(w,h)}</svg></div>`};host._go(W[i])})},pic=(host,h,draw)=>picAll([[host,h,draw]]);
const picsAgain=()=>{const a=$$('.pc').filter(e=>e._go),W=a.map(e=>Math.floor(e.clientWidth));a.forEach((e,i)=>e._go(W[i]))};
let lw=0;QUEUE.do($('#bar'),()=>{lw=innerWidth});addEventListener('resize',()=>{if(lw&&innerWidth!==lw){lw=innerWidth;picsAgain()}});document.fonts.ready.then(picsAgain);
/* a row that opens into its own answer, drawn the first time it is opened. head: the line's own HTML */
function row(k,head,inside,cls=''){const d=el('details','it '+cls);d.dataset.k=k;d.innerHTML=`<summary>${head}</summary><div class="in"></div>`;d.addEventListener('toggle',()=>{if(d.open&&!d.dataset.done){d.dataset.done=1;part($('.in',d),()=>inside($('.in',d),k))}});return d}
const facts=rows=>`<dl class="fx">${rows.filter(Boolean).map(([a,b,c])=>`<div><dt>${a}</dt><dd><b>${b}</b>${c?`<span class="vh">; </span><span class="sub">${c}</span>`:''}</dd></div>`).join('')}</dl>`;
/* each part stands alone: without its figures it says so, and everything else is drawn */
const part=(id,fn)=>QUEUE.guard(fn,()=>{const f=typeof id==='string'?$('#'+id):id;if(f)f.innerHTML='<p class="fine"><b>This part is missing:</b> its figures did not come in with today’s prices.</p>'});
/* a picture inside a fold is drawn when the fold is first opened */
const late=(id,fn)=>{const f=$('#'+id),d=f.closest('details');const go=()=>{if(!d.dataset['d'+id.replace(/-/g,'')]){d.dataset['d'+id.replace(/-/g,'')]=1;part(id,()=>fn(f))}};d.addEventListener('toggle',()=>d.open&&go());if(d.open)go()};
/* one picture for a line of closes over twelve months: price in words, the change since the first day */
function yearChart(f,o0){/* a day without a close is left out, never drawn as nothing */const on=o0.v.map((v,i)=>v==null?-1:i).filter(i=>i>=0),at1=a=>a&&on.map(i=>a[i]),o={...o0,v:at1(o0.v),days:at1(o0.days),avg:at1(o0.avg),month:o0.month==null?null:on.indexOf(o0.month)},V=o.v,n=V.length,i0=V.findIndex(v=>v!=null),A=o.avg||[],has=[...V,...A].filter(v=>v!=null),mn=Math.min(...has),mx=Math.max(...has),c=o.c||MK,chg=i=>i===n-1&&o.end!=null?o.end:(V[i]/V[i0]-1)*100;/* o.end: the exact change to the last day; the line itself is kept a little coarser */
  frame(f,{n:n-i0,read:'Read the year day by day',label:o.label,tip:k=>{const i=k+i0;return{h:day(o.days[i],{y:1}),r:[[c,inr(V[i],V[i]<1000?1:0),'close'],[null,p1(chg(i),'%'),'since '+day(o.days[i0],{y:1})],...(o.avg?[[I2,inr(A[i],0),'average','thin']]:[])]}},how:o.how,
   table:{head:['At the end of','Close','Since '+day(o.days[i0],{y:1})],rows:o.days.map((d,i)=>i).filter(i=>i>=i0&&(i===n-1||o.days[i+1].slice(0,7)!==o.days[i].slice(0,7))).reverse().map(i=>[day(o.days[i],{y:1}),inr(V[i],V[i]<1000?1:0),p1(chg(i),'%')])},
   draw(w,g){const h=phone.matches?200:250,top=o.top?24:12,bot=h-26,x=X(i0,Math.max(n-1,i0+1),g+2,w-g-4),y=X(mn,mx,bot-4,top+4);let s=H(g,w-g,y(V[i0]),'grid');
     if(o.top)s+=H(g,w-g,y(Math.max(...V.filter(v=>v!=null))),'grid')+T(Math.min(w-g-62,Math.max(g+62,x(V.indexOf(Math.max(...V.filter(v=>v!=null)))))),top-9,o.top,'n','middle');
     if(o.avg)s+=stroke(pathOf(A.slice(i0).map((v,k)=>[x(k+i0),y(v)])),I2,1.5);
     s+=stroke(pathOf(V.slice(i0).map((v,k)=>[x(k+i0),y(v)])),c,2.25)+tip(x(n-1),y(V[n-1]),c)+ticks(o.days,marksOf(o.days.slice(i0)).filter(m=>m[0]>o.days[i0].slice(0,7)),x,bot,h-6);
     if(o.month!=null&&o.month>i0)s+=hol(x(o.month),y(V[o.month]),14,c);
     return{h,svg:s+'<g class="cur"></g>',x:k=>x(k+i0),top,bot,cur:k=>VL(x(k+i0),top,bot)+tip(x(k+i0),y(V[k+i0]),c)}}})}
/* rows of bars from one zero line. R rows; o.v one or two values of a row, o.name, o.fig, o.color(r), o.nw room for the names */
function bars(f,R,o){frame(f,{n:R.length,near:true,read:o.read,label:o.label,rest:o.rest?o.rest:o.tip(o.first||0),tip:o.tip,how:o.how,table:o.table,
  draw(w,g){const nw=g+(phone.matches?o.pw||o.nw:o.nw),two=o.v(R[0]).length>1,Rw=o.rh||(two?46:32),mx=o.max??Math.max(0,...R.flatMap(o.v)),mn=o.min??Math.min(0,...R.flatMap(o.v)),x=X(mn,mx,nw+(mn<0?46:0),w-g-(o.tail||48)),pts=[],t0=o.top||4;let s=(o.back?.(x,t0,t0+R.length*Rw,w,g)||'');
    R.forEach((r,i)=>{const m=t0+i*Rw+Rw/2,v=o.v(r),c=k=>o.color?.(r,k)||MP;s+=T(g,m+(o.small?.(r)?-3:5),amp(o.name(r)),o.strong?.(r)?'v':'n')+(o.small?.(r)?T(g,m+13,o.small(r)):'');
      v.forEach((q,k)=>{const h=two?Math.min(20,Rw*.37):Math.min(26,Rw*.6),y=two?m-h-1+k*(h+2):m-h/2,z=o.open?.(r,k);if(q==null){s+=T(x(0)+7,y+h/2+5,NA,'n');return}s+=box(Math.min(x(0),x(q)),y,Math.abs(x(q)-x(0)),h,c(k),z)+T(q<0?x(q)-6:x(q)+7,y+h/2+5,o.fig(r,k),k?'':'n',q<0?'end':'start',k?'':'style="font-weight:600"')});pts.push([(x(0)+x(v[0]))/2,m])});
    s+=VL(x(0),t0-2,t0+R.length*Rw,`stroke:${o.zero||INK};stroke-width:${o.zero?2:1.25}`);
    return{h:t0+R.length*Rw+4,svg:s+'<g class="cur"></g>',pts,cur:i=>around(phone.matches?6:-6,t0+i*Rw+1,phone.matches?w-12:w+12,Rw-2)}}})}
/* a long list: sorts by a touch on its head, keeps to what is typed (find), keeps to one kind, and each row opens into its line. Its box keeps its height, so nothing below it moves.
   cols: [head, value, how it is written, first direction]; o.kind(r), o.open(host,r), o.by the column it starts with */
function longList(host,cols,rows,o){
  let s=o.by,dr=-1,kind='',word='';const plain=t=>t.toLowerCase().replace(/&/g,'and').replace(/[^a-z0-9]/g,'');const fit=()=>host.style.setProperty('--lw',host.clientWidth+'px');new ResizeObserver(fit).observe(host);fit();const t=el('table','ll'),bd=el('tbody'),hd=el('thead');t.append(hd,bd);host.append(t);
  hd.innerHTML=`<tr>${cols.map((c,i)=>`<th scope="col"><button type="button" data-i="${i}">${c[0]}<i></i></button></th>`).join('')}</tr>`;
  const TR=rows.map(r=>{const a=el('tr','r');a.innerHTML=cols.map((c,i)=>{const v=c[1](r);return i?`<td>${v==null?(c[4]?.(r)??NA):c[2](v,r)}</td>`:`<th scope="row"><button type="button" aria-expanded="false">${c[2](v,r)}</button></th>`}).join('');a._r=r;a._b=null;return a});
  const flip=a=>{const b=$('button',a),on=b.getAttribute('aria-expanded')==='true';b.setAttribute('aria-expanded',!on);a.classList.toggle('on',!on);if(on){a._b.remove();return}if(!a._b){a._b=el('tr','x');a._b.innerHTML=`<td colspan="${cols.length}"><div class="xin"></div></td>`}a.after(a._b);if(!a._b.dataset.done){a._b.dataset.done=1;part($('.xin',a._b),()=>o.open($('.xin',a._b),a._r))}};
  const go=()=>{const v=a=>cols[s][1](a._r);[...TR].sort((a,b)=>{const x=v(a),y=v(b);if(x==null||y==null)return(x==null)-(y==null);return(typeof x==='string'?x.localeCompare(y):x-y)*dr}).forEach(a=>{const see=(!kind||o.kind(a._r)===kind)&&(!word||plain(o.words?o.words(a._r):cols[0][1](a._r)).includes(word));if(see){bd.append(a);if(a.classList.contains('on'))bd.append(a._b)}else{a.remove();a._b?.remove()}});
    $$('th',hd).forEach((h,i)=>{h.setAttribute('aria-sort',i===s?(dr<0?'descending':'ascending'):'none');$('i',h).textContent=i===s?(dr<0?'\u2193':'\u2191'):''})};
  hd.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const i=+b.dataset.i;dr=i===s?-dr:cols[i][3]||-1;s=i;go();host.scrollTop=0});
  bd.addEventListener('click',e=>{const a=e.target.closest('tr.r');if(a&&!getSelection().toString())flip(a)});
  go();return{keep(k){kind=k;go();host.scrollTop=0;return bd.querySelectorAll('tr.r').length},find(t){word=plain(t);go();host.scrollTop=0;return bd.querySelectorAll('tr.r').length},sort(i,d){s=i;dr=d;go();host.scrollTop=0},open(r){const a=TR.find(a=>a._r===r);if(!a.classList.contains('on'))flip(a);return a}}
}
/* the table behind a picture: a line over it says when some of its columns are out of sight */
addEventListener('click',e=>{const b=e.target.closest('.figs');if(b)requestAnimationFrame(()=>{const t=document.getElementById(b.getAttribute('aria-controls'));b.classList.toggle('more',!t.hidden&&t.scrollWidth>t.clientWidth+1)})});
/* a link to a part, a fold or a row opens it on the way; not on Back, which theme.js puts right (y: how far the reader was) */
const lands=()=>{const go=()=>{const e=location.hash.length>1&&document.getElementById(location.hash.slice(1));if(!e)return;for(let d=e.closest('details');d;d=d.parentElement.closest('details'))d.open=true;requestAnimationFrame(()=>e.scrollIntoView({behavior:'instant'}))};addEventListener('hashchange',()=>{if(history.state?.y==null)go()});go()};
const wake=more=>{const fold=folds();fold();header();slimBar();tabs(more);phone.addEventListener('change',fold);lands()};
