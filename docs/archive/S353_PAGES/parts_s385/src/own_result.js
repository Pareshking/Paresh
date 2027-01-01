/* ============ 5. THE RESULT ============ */
const ABS='<span class="oabs">on the site</span>',per=v=>v==null?ABS:f1(v)+'%',fal=v=>v==null?ABS:'−'+f1(Math.abs(v))+'%';
/* beside one another, over the same months: the reader's own in ink, our list's rule in orange, the market in blue */
function rowsOf(R,you){const L=R.live,X=R.ix,y5=you?.some(u=>u?.y5!=null),me=!R.full,A=[['A year, before tax',you?.map(u=>per(u?.y)),per(L.y),per(X.y)]];
  if(y5)A.push(['The same, on average over five buying days',you.map(u=>per(u?.y5)),per(OW.base5),NA]);
  A.push(['A year, after tax',you?.map(u=>per(u?.t)),per(L.t),per(X.t)]);
  if(you?.some(u=>u?.fall5!=null))A.push(['Deepest fall, average of five buying days',you.map(u=>fal(u?.fall5)),fal(OW.fall5),fal(X.fall)]);if(!you||you.some(u=>u?.fall!=null)||!y5)A.push([me?'Deepest fall, counted at month ends':'Deepest fall',you?.map(u=>fal(u?.fall)),fal(L.fall),fal(X.fall)]);
  A.push(['₹1 lakh became, before tax',you?.map(u=>u?.l!=null?money(u.l):ABS),money(L.l),money(X.l)],['Whole years ahead of the Nifty 500',you?.map(u=>u?.ah?`${u.ah[0]} of ${u.ah[1]}`:ABS),`${L.ah[0]} of ${L.ah[1]}`,NA],['Shares sold a year',you?.map(u=>u?.tr!=null?Math.round(u.tr):ABS),L.tr!=null?Math.round(L.tr):ABS,NA]);return A}
function table(R,you,heads=['Yours']){const n=(you?.length||0)+2,A=rowsOf(R,you);
  return`<table class="otab num" role="table" style="--k:${n}"><caption class="vh">Side by side, ${monOf(R.a+1)} to ${monOf(R.b)}</caption><thead role="rowgroup"><tr role="row"><td role="cell"></td>${you?heads.map(h=>`<th scope="col" role="columnheader"><i class="key inkk"></i>${esc(h)}</th>`).join(''):''}<th scope="col" role="columnheader"><i class="key yours"></i>Live rules</th><th scope="col" role="columnheader"><i class="key mkt"></i>Nifty 500</th></tr></thead><tbody role="rowgroup">${A.map(([h,u,l,x])=>`<tr role="row"><th scope="row" role="rowheader">${h}</th>${u?u.map(v=>`<td role="cell" class="you">${v}</td>`).join(''):''}<td role="cell">${l}</td><td role="cell">${x}</td></tr>`).join('')}</tbody></table>`}
const pend=(R,you,line)=>JSON.stringify(rowsOf(R,you)).includes('oabs')||line?`<p class="fine oabsn"><span class="oabs">on the site</span> Worked out on the site${line?', your line below too':''}; not in this drawing.</p>`:'';
/* the growth of one lakh, all lines from the same month */
function grow(host,R,you){const L=[[R.ix.me,BL,'Nifty 500','blue','thin'],[R.live.me,OR,'live rules','orange',''],...(you?[[you.me,INK,'yours','oink','']]:[])],n=R.live.me.length,hi=Math.max(...L.flatMap(l=>l[0]))*1.25,lo=Math.min(...L.flatMap(l=>l[0]))*.9;
  frame(host,{n,read:'Read the growth month by month',label:`What ₹1 lakh became, ${monOf(R.a+1)} to ${monOf(R.b)}, before tax`,tip:i=>({h:i?'End of '+monOf(R.a+i):'The start',r:[...L].reverse().map(l=>[l[1],money(l[0][i]),l[2],l[4]])}),
   how:'each line across is ten times as much as the one below it. On paper, before tax.',
   draw(w){const h=w<440?200:250,x0=62,x1=w-4,X=i=>x0+(x1-x0)*i/(n-1),A=Math.log10(lo),B=Math.log10(hi),Y=v=>h-22-(Math.log10(v)-A)/(B-A)*(h-34);let q='';
     [[1,'₹1 lakh'],[10,'₹10 lakh'],[100,'₹1 Cr'],[1000,'₹10 Cr']].forEach(([v,t])=>{if(v>=lo&&v<=hi)q+=H(0,x1,Y(v))+T(0,Y(v)-4,t)});
     const y0=1999+Math.ceil((R.a-5)/12),step=n>200?10:n>90?5:2;for(let y=Math.ceil(y0/step)*step;y<=2026;y+=step){const i=6+12*(y-2000)-R.a;if(X(i)>x0+16&&X(i)<x1-16)q+=T(X(i),h-4,y,'','middle')}
     return{h,svg:q+L.map(l=>`<path class="${l[3]}" d="${pathOf(l[0].map((v,i)=>[X(i),Y(v)]))}"/>`).join('')+'<g class="cur"></g>',x:X,top:6,bot:h-22,cur:i=>VL(X(i),6,h-22)+L.map(l=>tip(X(i),Y(l[0][i]),l[1])).join('')}}})}
const counts=R=>!['live','cost','hide'].includes(R.kind);
function luck(R,nth){if(R.kind==='live'||R.kind==='hide')return'';if(R.kind==='cost')return'<h3 class="h4 gap">Is it luck?</h3><p>No. The shares and the days are the same, only the cost is another. That is arithmetic, so it is not counted as a try.</p>';
  const Y=OW.days.map(d=>d[1]);return`<h3 class="h4 gap">What luck could do</h3><p class="sure"><b>This is change number ${nth} you have tried.</b> ${nth>1?'The more one tries, the better the best one looks, by luck alone':'Whoever tries enough finds one that shines, by luck alone'}: of our own ${OW.n} changes ${OW.passes?num(OW.passes):'none'} was better by more than luck. Another day for the review alone moved the live rules between ${f1(Math.min(...Y))}% and ${f1(Math.max(...Y))}% a year.</p>`+(R.odds?`<p class="oh">The same months, put together again by chance many times. It was ahead of the live rules in</p><div class="odds2">${odd('Before 2010',R.odds.ob,R.odds.lb)}${odd('Since 2010',R.odds.os,R.odds.ls)}</div>${CLEAR}`:'')}
function headline(R){if(R.kind==='live')return['The live rules',R.full?'The rules from January 2027, as they stand.':'The rules from January 2027, over the months you chose.'];
  if(R.kind==='hide')return['No result here.','“Best mix” is practice, on paper. It was picked from many mixes of these same years, so its past result would mislead. Its live months stand on <a href="../fin_portfolio/portfolio.html">Portfolio</a>.'];
  if(R.odds)return verdict(R.odds);
  if(R.kind==='cost'){const a=R.you.y,b=R.live.y;return[a<b?'Less is left.':'More is left.',`${f1(a)}% a year instead of ${f1(b)}%, the same shares on the same days.`]}
  if(R.kind==='day')return['Only another day.',`${f1(R.you.y)}% a year instead of ${f1(R.live.y)}%, with the same rules. That gap is the luck of the day.`];
  if(R.kind==='locked')return[R.you.y>R.live.y?'Higher, on paper.':'Lower, on paper.',`${f1(R.you.y)}% a year instead of ${f1(R.live.y)}%. ${R.key.endsWith('any')?'But nobody could have made those trades: on such a day there is no one to sell to, or to buy from.':'A share at its limit only at the close could perhaps have been traded that day; daily prices do not show it.'}`];
  const n=chipsOf(ST.done?.d||ST.d).length;return[n>1?'We have not tested this mix.':R.full?'Not one of our 165 changes.':'No result held.',n>1?'What we found for each change alone does not add up, so no figure is guessed.':'We hold no result for it here, so no figure is guessed.']}
function result(){const D0=ST.done,R=D0?.R||solve({set:null,ch:{}}),h=$('#o-body'),you=['live','hide'].includes(R.kind)?null:[R.you],[v,why]=headline(R),N=D0?[...(D0.old?[D0.old]:[]),...notes(D0.d,R)]:[],
  T0=you&&R.you?.t!=null&&R.live.t!=null&&(R.you.y-R.live.y)*(R.you.t-R.live.t)<0?'<p class="onote"><b>Before tax and after tax do not agree.</b> The one that trades more pays more tax.</p>':'';
  h.innerHTML=`<p class="kick2">${D0?esc(nameOf(D0.d)):'As it stands today'} · ${monOf(R.a+1)} to ${monOf(R.b)}</p><h3 class="verd">${v}</h3>${why?`<p class="why">${why}</p>`:''}${N.length||T0?`<div class="onotes">${N.map(t=>`<p class="onote">${t}</p>`).join('')}${T0}</div>`:''}
${table(R,you)}${pend(R,you,you&&!R.you?.me)}<h3 class="h4 gap">What ₹1 lakh became</h3><figure class="viz" id="o-line"></figure>
${D0?luck(R,D0.nth):''}${D0&&R.kind!=='live'?'<section class="osave" id="o-save" aria-label="Save this test"></section>':''}<p class="fine oend">On paper, no real money. The page behind this sheet does not change.</p>`;
  grow($('#o-line'),R,R.you?.me?R.you:null);save()}

/* ============ 6. APPLY, WAIT, STOP ============ */
SH.insertAdjacentHTML('beforeend','<p id="o-live" class="vh" role="status"></p>');
const say2=t=>{const e=$('#o-live');e.textContent='';requestAnimationFrame(()=>e.textContent=t)};
let clock=null;
function view(v){ST.view=v;SH.dataset.v=big1.matches&&v==='set'?'res':v;$$('input[name=oview]',SH).forEach(i=>i.checked=i.value===SH.dataset.v)}
const AGAIN='<button class="lk on-link" type="button" data-o="apply">Try again</button>';
function apply(){const d=cl(ST.d),B=bads(d);ST.note=null;view('res');if(B.length){stat();foot();say2('This cannot run. '+B[0][1]);return}
  $('#o-res').scrollTop=0;
  if(DEMO==='noprices'){DEMO=null;ST.note={c:'warn1',h:'The prices are not loaded yet.',t:'Nothing ran, and your changes are kept.',b:AGAIN};stat();foot();say2('The prices are not loaded yet.');return}
  const broke=DEMO==='broke';ST.run={d,ahead:DEMO==='ahead'};DEMO=null;stat();foot();say2(ST.run.ahead?'One test runs at a time. Yours is next.':'Running. Usually about 20 seconds.');
  const end=()=>{ST.run=null;if(broke){ST.note={c:'warn1',h:'The test broke off.',t:'It gave no result. Your changes are kept.',b:AGAIN};stat();foot();say2('The test broke off. Your changes are kept.');return}finish(d)},
   go=()=>{clock=setTimeout(end,broke?DRAWN*600:DRAWN*1000)};clearTimeout(clock);if(ST.run.ahead)clock=setTimeout(()=>{ST.run.ahead=false;stat();go()},DRAWN*1000);else go()}
function finish(d){const R=solve(d);seen();if(counts(R)&&!BOX.c.includes(R.all))BOX.c.push(R.all);keep();ST.done={d,R,nth:BOX.c.indexOf(R.all)+1||BOX.c.length,old:''};const sv=BOX.t.find(x=>x.r===pack(d));if(sv)ST.done.old=`<b>You saved it on ${day(sv.on,{y:1})} as “${esc(sv.n)}”,</b> with prices to ${monOf(+sv.to)}${sv.f&&R.you?.y!=null?(sv.f[0]===R.you.y?': the figures are the same':`: ${f1(sv.f[0])}% a year then, ${f1(R.you.y)}% now`):''}.`;
  addr(pack(d));result();paint();$('#o-res').scrollTop=0;say2(headline(R).join(' '))}
/* what the reader has tried in the sentence of the page counts too */
function seen(){tried.forEach(id=>{let k=null;if(C[id])k=Object.keys(TESTED).find(q=>TESTED[q]===id);else if(SETS[id])k=Object.keys(SETKEY).find(q=>RB[SETKEY[q]].n===id);else try{k=keyOf(ofPage(JSON.parse(id),null,null))}catch{}if(k&&!BOX.c.includes(k))BOX.c.push(k)})}
/* the sentence of the page, as a draft */
function ofPage(z,set,other){const d={set:set?RS.find(r=>r.n===set)?.id||null:null,ch:{}};if(set)return d;
  if(other){const k=Object.keys(TESTED).find(q=>TESTED[q]===other);if(k)k.split(';').forEach(q=>{const[i,v]=q.split('=');d.ch[i]=v})}
  if(z.shares!==BASE.shares)d.ch.shares=z.shares;if(z.months!==BASE.months){if(z.months==='live, last 5 days left out')d.ch.skip='5';else if(z.months==='12, last month left out')Object.assign(d.ch,{months:'12',skip:'21'});else d.ch.months=z.months.replace(' ','')}
  if(z.cost!==BASE.cost)d.ch.cost=z.cost;if(z.review!==BASE.review)d.ch.review=z.review;if(z.place!==LINK[z.shares])d.ch.place=z.place;return d}

/* ============ 7. SAVE; MY TESTS ============ */
const APPLE='An iPhone can empty this browser after a week without a visit, and then the copy brings it back.';
const low=t=>t.trim().toLowerCase(),free=n=>{let i=2;while(BOX.t.some(x=>low(x.n)===low(`${n} ${i}`)))i++;return`${n} ${i}`};
const lk=(a,t,x='')=>`<button class="lk on-link" type="button" data-o="${a}"${x}>${t}</button>`;
function save(m={}){const h=$('#o-save');if(!h)return;const d=ST.done.d,r=pack(d),at=BOX.t.find(x=>x.r===r);
  if(at&&!m.dup)h.innerHTML=`<h3 class="h4">Saved as “${esc(at.n)}”</h3><p>${KEPT?`<b>Kept in this browser; nothing was sent.</b> ${APPLE}`:'<b>This browser does not let a page keep anything.</b> Copy the link instead: it holds the rules.'}</p><p class="oacts">${lk('copy1','Copy its link',` data-r="${r}"`)}${lk('my','My tests')}</p><p class="osay fine" id="o-savesay">${m.t||''}</p>`;
  else h.innerHTML=`<h3 class="h4">Save it under a name</h3><form class="oform" id="o-form"><label class="vh" for="o-name">A name for this test</label><span class="field"><input id="o-name" maxlength="48" autocomplete="off" value="${esc(m.n??nameOf(d))}"></span><button class="btn" type="submit">Save</button></form><p class="osay fine" id="o-savesay">${m.dup?`<b>You have a test called “${esc(m.dup)}”.</b> ${lk('repl','Put this one in its place')}${lk('both',`Keep both, as “${esc(free(m.dup))}”`)}`:m.t||'The name stays in this browser. The rules can be sent as a link.'}</p>`}
const TODAYS=()=>new Date().toISOString().slice(0,10);
function put2(n,o){const R=ST.done.R,x={n,r:pack(ST.done.d),on:TODAYS(),to:String(LAST),f:R.you?.y!=null?[R.you.y,R.you.t??null]:null};if(o!=null)BOX.t[o]=x;else BOX.t.push(x);keep();save();paint();mineList();say2(`Saved as ${n}.`)}
function mineList(){const h=$('#o-my'),T1=BOX.t;ST.cmp=ST.cmp.filter(i=>i<T1.length);const two=ST.cmp.length===2,a=ST.ask;
  h.innerHTML=`${T1.length?`<ul class="omine">${T1.map((x,i)=>{const u=unpack(x.r),me=a?.i===i;return`<li data-i="${i}"><div class="om1"><label class="tick"><input type="checkbox" data-cmp="${i}"${ST.cmp.includes(i)?' checked':two?' disabled':''} aria-label="Put ${esc(x.n)} side by side"><span></span></label>${me&&a.k==='name'?`<form class="oform" data-ren="${i}"><label class="vh" for="o-ren">A new name</label><span class="field"><input id="o-ren" maxlength="48" autocomplete="off" value="${esc(a.v??x.n)}"></span><button class="btn" type="submit">Keep</button></form>`:`<div class="onm"><b>${esc(x.n)}</b><small>${esc(chipsOf(u.d).map(c=>c[1]).join(', ')||'the live rules')} · saved ${day(x.on,{y:1})}</small></div>`}</div><p class="oacts">${me&&a.k==='del'?'<span class="oask">Delete it for good?</span>'+lk('del2','Delete')+lk('no','Keep it'):me?`<span class="oask">${a.t||'A new name, the same rules.'}</span>`+lk('no','Leave it'):lk('open','Open')+lk('copy1','Copy link',` data-r="${x.r}"`)+lk('name','Rename')+lk('del','Delete')}</p></li>`}).join('')}</ul><div class="oall"><button class="btn" type="button" data-o="copyall">Copy all my tests</button><p class="osay fine" id="o-mysay">One link with every name and its rules. ${APPLE} Whoever gets the link can read them.</p></div>
<section class="ocmp"><h3 class="h4">Two side by side</h3>${two?cmpTable():`<p class="fine">Tick two tests above.${T1.length<2?' You have one so far.':''}</p>`}</section>`:`<div class="onone"><h3 class="h4">No test saved yet</h3><p>Choose a setting, press Apply, and give the result a name. It then stands here.</p><p class="fine">Tests are kept in this browser only. ${KEPT?'If you had some and they are gone: an iPhone empties what a page has kept after a week without a visit. Open the link you copied.':'This browser does not let a page keep anything; copy the link of a result instead.'}</p></div>`}
<details class="odraw"><summary>Only in this drawing: show a state</summary><div>${[['ahead','Somebody is ahead of you'],['broke','The test breaks off'],['noprices','Prices not loaded'],['limits','Two limits that shut each other out'],['late','A list that starts later'],['few','Too few shares pass'],['old','An old link with a rule that is gone'],['mix','A mix nobody has tested']].map(([k,t])=>`<button class="opt" type="button" data-demo="${k}">${t}</button>`).join('')}</div></details>`}
/* two saved tests, over the months both cover; a test we hold no figures for says so */
function cmpTable(){const q=ST.cmp.map(i=>unpack(BOX.t[i].r).d),r=q.map(range),a=Math.max(...r.map(x=>x[0])),b=Math.min(...r.map(x=>x[1]));if(b-a<12)return'<p class="fine">These two share less than a year, so they cannot stand side by side.</p>';
  const S=q.map(d=>{const c=cl(d);if(a)c.ch.from=String(a);else delete c.ch.from;if(b!==LAST)c.ch.to=String(b);else delete c.ch.to;return solve(c)}),us=S.map(R=>R.you||(R.kind==='live'?R.live:null)),R={...S[0],a,b};
  return`<p class="fine">${monOf(a+1)} to ${monOf(b)}, the same months for all.</p>${table(R,us,ST.cmp.map(i=>BOX.t[i].n))}${pend(R,us)}<p class="fine">Which of two looks better can be luck too. What it could do stands under each result.</p>`}
/* a link that brings tests back */
function bring(t){let L;try{L=JSON.parse(b64.d(t))}catch{L=null}if(!Array.isArray(L))return ST.note={c:'warn1',h:'This link could not be read.',t:'It may have been cut when it was sent. Copy it again.'};let n=0,g=0;
  L.slice(0,200).forEach(([nm,r])=>{if(typeof nm!=='string'||typeof r!=='string')return;if(unpack(r).gone.length)g++;if(BOX.t.some(x=>x.r===r&&low(x.n)===low(nm)))return;BOX.t.push({n:BOX.t.some(x=>low(x.n)===low(nm))?free(nm.slice(0,44)):nm.slice(0,48),r,on:TODAYS(),to:String(LAST),f:null});n++});keep();
  ST.from=`${n?`<b>${cap(num(n))} test${n===1?'':'s'} came with the link</b> and ${n===1?'is':'are'} kept in this browser.`:'<b>You have all the tests of this link already.</b>'}${g?` ${cap(num(g))} ${g===1?'holds':'hold'} a rule we no longer have.`:''}`;addr('')}
function byLink(t){const{d,gone}=unpack(t);ST.d=d;const n=chipsOf(d).length;if(gone.length)ST.note={c:'warn1',h:`This link holds ${gone.length===1?'a rule':'rules'} we no longer have: ${esc(and(gone))}.`,t:n?`The other ${n===1?'change is':num(n)+' changes are'} here, but the result will differ. Press Apply.`:'Nothing else is in it, so these are the live rules.'};
  else if(n)ST.note={h:'A test from a link, not run yet.',t:`${cap(esc(chipsOf(d).map(c=>c[1]).join(', ')))}. Press Apply to run it.`}}

/* ============ 8. HANDS ============ */
const edit=fn=>{fn();ST.note=null;paint()};
const setV=(id,v)=>{const d=ST.d,b=over(d)[id]??SB[id].d;if(v===b)delete d.ch[id];else d.ch[id]=v;if(id==='list'&&v==='n500'&&d.ch.shares==='20')delete d.ch.shares};
SH.addEventListener('change',e=>{const i=e.target,m=/^o-(.+)$/.exec(i.name||'');
  if(i.name==='oview'){view(i.value);if(i.value==='my')mineList();return}
  if(i.name==='o-ready')return edit(()=>ST.d={set:i.value==='live'?null:i.value,ch:{}});
  if(i.dataset.cmp){const k=+i.dataset.cmp,y=$('#o-my').scrollTop;ST.cmp=i.checked?[...ST.cmp,k].slice(-2):ST.cmp.filter(q=>q!==k);mineList();$('#o-my').scrollTop=y;$(`[data-cmp="${k}"]`,SH)?.focus({preventScroll:true});return}
  if(i.dataset.mon){const s=i.dataset.mon.split(':')[0],k=(+$(`[data-mon="${s}:y"]`,SH).value-1999)*12+ +$(`[data-mon="${s}:m"]`,SH).value-5-(s==='from'?1:0);return edit(()=>setV(s,String(Math.max(s==='from'?0:1,Math.min(LAST,k)))))}
  if(m&&SB[m[1]]){const s=SB[m[1]];if(i.value[0]!=='*')edit(()=>setV(s.id,i.value));else if(s.month)i.closest('.oo').querySelector('select').dispatchEvent(new Event('change',{bubbles:true}));else{own1(s,+i.value.slice(1));$(`[data-own^="${s.id}:${i.value.slice(1)}:"]`,SH)?.focus({preventScroll:true})}}});
/* numbers typed by the reader are taken as they are typed */
function own1(s,i){const o=s.own[i],x=$$(`[data-own^="${s.id}:${i}:"]`,SH).map((e,j)=>{const t=e.value.replace(/[,\s]/g,'');return t===''?(o.w5||o.pair&&j&&$(`[data-own="${s.id}:${i}:0"]`,SH).value?String(o.ph[j]):''):/^\d*\.?\d*$/.test(t)?String(+t):'x'});
  if(!o.w5&&x.every(q=>q==='')){$$(`[data-id="${s.id}"] input[type=radio]`,SH).forEach(r=>r.checked=r.value==='*'+i);return}
  edit(()=>setV(s.id,o.w5?'w'+x.join('.'):o.two?(o.pair?same(s,x.join('-')):x.join('-')):same(s,o.p+x[0])))}
SH.addEventListener('input',e=>{const i=e.target;if(i.dataset.own){const[s,k]=i.dataset.own.split(':');own1(SB[s],+k)}else if(i.id==='find')find(i.value)});
/* a search opens every group and shows what fits; an empty one puts the groups back as they were */
let was=null;function find(t){const q=t.trim().toLowerCase().split(/\s+/).filter(Boolean),G2=$$('.ogrp',SH);if(q.length&&!was)was=G2.map(g=>g.open);let n=0;$$('.oset1',SH).forEach(r=>{r.hidden=q.length>0&&!q.every(w=>r.dataset.find.includes(w)||w.length>3&&r.dataset.find.includes(w.replace(/s$/,'')));if(!r.hidden)n++});
  G2.forEach((g,i)=>{if(q.length){const k=$$('.oset1',g).some(r=>!r.hidden);g.hidden=!k;g.open=k}else{g.hidden=false;if(was)g.open=was[i]}});if(!q.length)was=null;$('#o-found').textContent=!q.length?'Touch a setting to change it. Nothing runs until you press Apply.':n?`${n} of ${SX.length} settings.`:'No setting by that word. Try another, such as “average” or “cash”.'}
function goto1(id){view('set');const r=$(`[data-id="${id}"]`,SH),p=$('#o-set');if($('#find').value){$('#find').value='';find('')}r.closest('.ogrp').open=true;r.open=true;p.scrollTop+=r.getBoundingClientRect().top-p.getBoundingClientRect().top-12;($('input:checked',r)||$('summary',r)).focus({preventScroll:true})}
SH.addEventListener('submit',e=>{e.preventDefault();const f=e.target;if(f.id==='o-form'){const n=$('#o-name').value.trim();if(!n)return save({n:'',t:'<b>A name is needed.</b>'});const k=BOX.t.findIndex(x=>low(x.n)===low(n));if(k>-1)return save({n,dup:BOX.t[k].n});put2(n)}
  else if(f.dataset.ren){const i=+f.dataset.ren,n=$('#o-ren').value.trim(),k=BOX.t.findIndex((x,j)=>j!==i&&low(x.n)===low(n));if(!n||k>-1){ST.ask={i,k:'name',v:n,t:n?`<b>You have a test called “${esc(BOX.t[k].n)}”.</b> Choose another.`:'<b>A name is needed.</b>'};mineList();$('#o-ren').focus()}else{BOX.t[i].n=n;ST.ask=null;keep();mineList();save();$(`[data-i="${i}"] [data-o=name]`,SH).focus();say2('Renamed.')}}});
SH.addEventListener('click',async e=>{const b=e.target.closest('button');if(!b)return;const a=b.dataset.o,li=b.closest('[data-i]'),i=li?+li.dataset.i:-1;
  if(b.dataset.off){const n=$$('.ochip',SH).indexOf(b);edit(()=>{if(b.dataset.off==='set')ST.d.set=null;else delete ST.d.ch[b.dataset.off]});($$('.ochip',SH)[Math.max(0,n-1)]||$('#o-set')).focus({preventScroll:true});say2(chipsOf(ST.d).length?many(ST.d)+' left.':'The live rules, nothing changed.')}
  else if(b.dataset.goto)goto1(b.dataset.goto);else if(b.dataset.demo)demo(b.dataset.demo);
  else if(a==='apply')apply();else if(a==='stop'){clearTimeout(clock);ST.run=null;ST.note={h:'Stopped.',t:`It gave no result. Your changes are kept; below are still ${ST.done?'your last results':'the results of the live rules'}.`};stat();foot();say2('Stopped.')}
  else if(a==='live'){clearTimeout(clock);Object.assign(ST,{run:null,d:{set:null,ch:{}},done:null,note:null});addr('');result();paint();$('#o-res').scrollTop=0;say2('The live rules.')}
  else if(a==='my'){view('my');mineList();$('#o-my').focus({preventScroll:true})}
  else if(a==='tosave'){view('res');const n=$('#o-name'),p=$('#o-res');if(n){p.scrollTop+=n.getBoundingClientRect().top-p.getBoundingClientRect().top-Math.min(180,p.clientHeight/2);n.focus({preventScroll:true});n.select()}}
  else if(a==='repl'){const n=$('#o-name').value.trim();put2(n,BOX.t.findIndex(x=>low(x.n)===low(n)))}else if(a==='both')put2(free($('#o-name').value.trim()));
  else if(a==='open'){const u=unpack(BOX.t[i].r);if(u.gone.length){byLink(BOX.t[i].r);view('res');paint()}else{ST.d=u.d;paint();apply()}}
  else if(a==='copy1'||a==='copyall'){const all=a==='copyall',l=all?linkAll():linkOf(b.dataset.r),ok=await copy(l),s=li||all?$('#o-mysay'):$('#o-savesay');s.innerHTML=!ok?`Copy it from here: <span class="ourl">${esc(l)}</span>`:all?`<b>Copied: one link with ${num(BOX.t.length)} test${BOX.t.length===1?'':'s'}.</b> Keep it in a note or a mail to yourself; opened anywhere, it brings them all back.`:'<b>Its link is copied.</b> It opens the same rules on another device.';b.focus({preventScroll:true});say2(s.textContent)}
  else if(a==='name'||a==='del'||a==='no'){const hi=li.getBoundingClientRect().height;ST.ask=a==='no'?null:{i,k:a};mineList();if(a!=='no')$(`[data-i="${i}"]`,SH).style.minBlockSize=hi+'px';if(a==='name'){$('#o-ren').focus();$('#o-ren').select()}else $(`[data-i="${i}"] [data-o=${a==='del'?'no':'open'}]`,SH).focus({preventScroll:true})}
  else if(a==='del2'){const n=BOX.t[i].n;BOX.t.splice(i,1);ST.cmp=[];ST.ask=null;keep();mineList();save();foot();$('#o-my').focus({preventScroll:true});say2(`${n} is deleted.`)}});
/* the page behind keeps its place: what does not scroll in the sheet does not scroll the page either */
['wheel','touchmove'].forEach(t=>SH.addEventListener(t,e=>{if(!e.target.closest('.op,.ochips'))e.preventDefault()},{passive:false}));
/* one of the states that a drawing cannot meet by itself */
function demo(k){const D1={limits:{rsi:'70-60'},late:{list:'small250'},few:{rsi:'70-100',monthjump:'10'},mix:{shares:'30',stop:'15'}}[k];ST.note=null;if(k==='old'){byLink('1~shares_30~gold_10~stop_15');view('res');paint();return}
  if(D1)ST.d={set:null,ch:D1};else{ST.d={set:ST.done?.d.set==='middle'?'calmhalf':'middle',ch:{}};DEMO=k}paint();apply()}
/* the page's own buttons lead here; a change standing in the sentence comes along */
let brought='';
sheet=function(kind){const p=OLD?{set:'december',ch:{}}:ofPage(Z,SET,OTHER),k=pack(p);if(chipsOf(p).length&&(!chipsOf(ST.d).length||pack(ST.d)===brought)&&k!==brought){ST.d=p;brought=k;ST.note=null}
  BOX=load();view(kind==='mine'?'my':['res','link'].includes(kind)||big1.matches?'res':'set');if(!SH.open){SH.showModal();if(kind==='link')$('#o-res').focus({preventScroll:true})}if(!$('#o-line svg'))result();paint();mineList();if(ST.from){$('#o-my').insertAdjacentHTML('afterbegin',`<p class="onote">${ST.from}</p>`);ST.from=''}
  if(kind==='sets'){$('#o-sets').open=true;$('#o-set').scrollTop=0}};
$('#acts').innerHTML='<button class="btn go" type="button" data-open="all">Your own test</button><button class="btn" type="button" data-open="sets">Eight ready sets</button><button class="btn" type="button" data-open="mine">My tests</button>';
big1.addEventListener('change',()=>view(ST.view));
/* opened by a link: the test stands there, not run. Only one test runs at a time on the site, and a link that is sent round is opened by many, by the preview of a chat too; so it waits for the reader's own press */
{const q=new URLSearchParams(location.search),t=q.get('test'),all=q.get('tests'),dm=q.get('state');if(t){byLink(t);sheet('link')}else if(all){bring(all);sheet(ST.note?'link':'mine')}else if(dm){sheet('all');demo(dm)}}

CH.review[3]='By trading days, or on a day of your own: in “Your own test”.';
