/* ============ 2. THE DRAFT, THE RESULT ============
   d: {set, ch:{id:value}}. Nothing here runs until Apply. A result is one of our own runs (OWN, from the step 2 files) or it is absent: no figure is worked out for a mix we did not run */
const OW=OWN,OS=Object.fromEntries(RS.map(r=>[r.id,OW.sets.find(s=>s.n===r.n)])),LV=OS.live,LAST=LV.me.length-1,IXM=D.ixme;
const monOf=i=>{const m=5+i;return MON[m%12]+' '+(1999+Math.floor(m/12))},listOf=d=>LIST[d.ch.list||'n500'];
const cl=d=>({set:d.set,ch:{...d.ch}});
/* a value of the reader's own: which of the setting's own fields it fills, and with what */
function ownOf(s,v){if(v==null)return null;v=String(v);if(s.month)return/^\d+$/.test(v)&&+v<=LAST?{i:0,x:[+v]}:null;const O=s.own||[];
  for(let i=0;i<O.length;i++){const o=O[i];if(o.w5){if(/^w[\d]+(\.[\d]+){4}$/.test(v))return{i,x:v.slice(1).split('.').map(Number)};continue}
    if(o.two){const m=/^(-?[\d.]*)-(-?[\d.]*)$/.exec(v);if(m)return{i,x:[m[1],m[2]].map(q=>q===''?NaN:+q)};continue}
    const m=new RegExp('^'+o.p+'(\\d+(?:\\.\\d+)?)$').exec(v);if(m)return{i,x:[+m[1]]}}return null}
const opt=(s,v)=>s.o.find(o=>o[0]===v),valid=(s,v)=>!!opt(s,v)||!!ownOf(s,v);
/* the number typed is one of the ready choices: then it is that choice */
const same=(s,v)=>{const w=ownOf(s,v);if(w&&s.own[w.i]?.pair)return s.id==='rise'&&w.x[1]===6&&opt(s,String(w.x[0]))?String(w.x[0]):s.id==='cross'&&v==='50-200'?'on':v;return w&&!s.month&&s.own[w.i].p===''&&!s.own[w.i].two?(s.o.find(o=>/^\d+(\.\d+)?$/.test(o[0])&&+o[0]===w.x[0])||[v])[0]:v};
/* how many shares are held, and where they are sold, when the reader did not set it: 4% of a smaller or larger list, at least 5; four and a half times as many places */
const heldN=(d,v=val(d,'shares'))=>{const L=listOf(d);return v==='auto'?(L[1]===500?20:Math.max(5,Math.round(L[1]*.04))):v[0]==='p'?Math.max(1,Math.round(L[1]*v.slice(1)/100)):+v},soldAt=d=>{const n=heldN(d);return LINK[n]?+LINK[n]:Math.round(4.5*n)};
const over=d=>d.set?RB[d.set].o:{},val=(d,id)=>d.ch[id]??over(d)[id]??SB[id].d;
/* what really differs from today's rule, as one key: the same mix has the same key, however it was put together */
function eff(d){const o=d.set&&!RB[d.set].own?{...RB[d.set].o}:{};Object.assign(o,d.ch);const e={};Object.keys(o).sort().forEach(k=>{if(o[k]!==SB[k].d)e[k]=o[k]});if((!e.list)&&e.shares==='20')delete e.shares;if(e.place&&+e.place===soldAt({set:null,ch:e}))delete e.place;return e}
const keyOf=(d,all=true)=>[...(d.set&&RB[d.set].own?['set='+d.set]:[]),...Object.entries(eff(d)).filter(([k])=>all||k!=='from'&&k!=='to').map(([k,v])=>k+'='+v)].join(';');
const SETKEY={};RS.forEach(r=>SETKEY[r.own?'set='+r.id:Object.entries(r.o).sort().map(([k,v])=>k+'='+v).join(';')]=r.id);
/* the chips: a set is one, each setting changed is one */
const chipsOf=d=>[...(d.set&&d.set!=='live'?[['set',setName(RB[d.set].n)]]:[]),...SX.filter(s=>d.ch[s.id]!=null&&d.ch[s.id]!==(over(d)[s.id]??s.d)).map(s=>[s.id,(v=>v===s.d||v==='auto'?s.n.toLowerCase()+' as today':s.c(v))(d.ch[s.id])])];
const nameOf=d=>{const c=chipsOf(d).map(x=>x[1]);return cap(c.length>2?c.slice(0,2).join(', ')+` and ${num(c.length-2)} more`:c.join(', ')||'The live rules')};
const many=d=>{const n=chipsOf(d).length,s=d.set&&d.set!=='live';return s?(n>1?`${setName(RB[d.set].n)} and ${n-1} change${n>2?'s':''}`:setName(RB[d.set].n)):`${n} change${n===1?'':'s'}`};
/* the same for the foot, where the chips say which: short, so that “not run yet” is never cut */
const few=d=>{const n=chipsOf(d).length,s=d.set&&d.set!=='live',k=n-(s?1:0);return[...(s?['1 set']:[]),...(k?[`${k} change${k===1?'':'s'}`]:[])].join(', ')};
const range=d=>{const L=listOf(d);return[Math.max(+val(d,'from'),L[2]),+val(d,'to')]};
/* what cannot run, and why, in one sentence each */
function bads(d){const B=[],q=(id,t)=>B.push([id,t]),x=id=>ownOf(SB[id],val(d,id))?.x;
  SX.forEach(s=>{const v=d.ch[s.id];if(v==null||opt(s,v)||s.month)return;const w=ownOf(s,v);if(!w)return q(s.id,`“${s.n}” needs a number.`);const o=s.own[w.i];
    if(o.w5){const t=w.x.reduce((a,b)=>a+b,0);if(t!==100)q(s.id,`The five weights must add up to 100; they add up to ${t}.`);return}
    if(w.x.some(n=>Number.isNaN(n)))return q(s.id,`“${s.n}” needs both numbers.`);if(o.pair){const k=w.x.findIndex((n,j)=>n<o.lo[j]||n>o.hi[j]);if(k>-1)return q(s.id,`The ${k?'second':'first'} number can go from ${o.lo[k]} to ${o.hi[k]}.`);if(o.less&&w.x[0]>=w.x[1])q(s.id,o.less+'.');return}
    if(w.x.some(n=>n<o.lo||n>o.hi))return q(s.id,`“${s.n}” can go from ${o.lo.toLocaleString('en-IN')} to ${o.hi.toLocaleString('en-IN')}.`);
    if(o.two&&w.x[0]>=w.x[1])q(s.id,`No share can pass. ${{rsi:'The lowest RSI',buyhigh:'The nearest distance',value:'The smallest value'}[s.id]}, ${w.x[0]}, is not below the highest, ${w.x[1]}.`)});
  const [i0,i1]=range(d),L=listOf(d),n=heldN(d),pl=val(d,'place'),r=x('rsi'),rk=x('rsikeep');
  if(L[2]>=i1)q('to',`${L[0]} starts in ${L[3]}, after your last month, ${monOf(i1)}.`);else if(i0>=i1)q('from',`The first month, ${monOf(i0+1)}, comes after the last, ${monOf(i1)}.`);else if(i1-i0<12)q('from','The test needs at least twelve months.');
  if(pl!=='='&&pl!=='auto'&&+pl<n)q('place',`It would sell what it has just bought: ${n} shares are bought, and all below ${ord(+pl)} place are sold.`);
  if(r&&rk&&!B.length&&val(d,'rsi')!=='L55'&&r[1]<=rk[0])q('rsi',`It would sell what it has just bought: bought at an RSI of at most ${r[1]}, sold below ${rk[0]}.`);
  const g=val(d,'large'),k=val(d,'list');if(g==='n50'&&k==='n50'||g==='n100'&&['n50','n100','next50'].includes(k))q('large',`No share is left: the list is the ${LIST[k][0]}, and “The largest companies” takes the Nifty ${g.slice(1)} out.`);
  return B}
/* what the reader should know before the figures */
function notes(d,r){const N=[],[i0,i1]=range(d),L=listOf(d),v=k=>val(d,k);
  if(L[2]>+v('from'))N.push(`<b>${L[0]} starts in ${L[3]}, so the test does too.</b> All three columns count from there.`);
  if(i1-i0<60)N.push('<b>Under five years: too short to judge a rule.</b>');
  if(r?.cash>=10)N.push(`<b>${r.key==='monthjump=10;rsi=70-100'?'In 72 of 100 reviews fewer than 20 shares passed; on average':'On average'} ${p0(r.cash)} of the money stayed in cash.</b> ${r.cash>=20?'Much of this result is cash.':'Part of this result is cash.'}`);
  if(v('keephigh')==='off'&&v('keepavg')==='off')N.push(`<b>Both rules that sell for the price are off.</b> When we tried that alone, the deepest fall was ${p0(OW.tries['place only (no average, no high)'][2])}.`);
  if(r?.kind!=='hide'&&(['bestmix','middle'].includes(d.set)||['bestmix','middle'].includes(SETKEY[keyOf(d,false)])))N.push('<b>Chosen after seeing these same years,</b> so its past result flatters it.');
  const idle=[['buybacks',v('stop')==='off'&&v('trail')==='off','a stop'],['left',v('amount')==='off','a starting amount'],['fidx',v('filter')==='off','“While the index is below its average”'],['favg',v('filter')==='off','“While the index is below its average”'],['rsidays',v('rsi')==='off'&&v('rsikeep')==='off','an RSI setting'],['start',v('review')==='1'||v('review')[0]==='d','a review less often than every month'],['next',v('daily')==='off'&&v('stop')==='off'&&v('trail')==='off','a stop, or a sale the day after a rule breaks']].filter(([k,q])=>q&&v(k)!==SB[k].d);
  idle.forEach(([k,,t])=>N.push(`<b>“${SB[k].n}” does nothing here:</b> it needs ${t}.`));return N}
/* a set of month ends, between two of them */
function span(me,a,b){const x=me.slice(a,b+1).map(v=>v/me[a]);let top=0,f=0;x.forEach(v=>{top=Math.max(top,v);f=Math.min(f,v/top-1)});return{y:((x.at(-1))**(12/(b-a))-1)*100,l:x.at(-1),fall:f*100,x}}
const yearsIn=(a,b)=>{const o=[];for(let y=2000;6+12*(y-1999)<=b;y++)if(6+12*(y-2000)>=a)o.push(y);return o},yr=(me,y)=>me[6+12*(y-1999)]/me[6+12*(y-2000)]-1,aheadOf=(m,q,a,b)=>{const Y=yearsIn(a,b);return[Y.filter(y=>yr(m,y)>yr(q,y)).length,Y.length]};
function solve(d){const [a,b]=range(d),full=!a&&b===LAST,k=keyOf(d,false),c10=a===126&&b===LAST,sid=SETKEY[k];
  const col=(s,o={})=>{const q=span(s.me,a,b);return{y:full?s.y:q.y,t:full?s.t:c10?s.ts:null,fall:full?s.fall:q.fall,l:q.l,ah:aheadOf(s.me,IXM,a,b),tr:full?s.tr:null,me:q.x,...o}},ix=span(IXM,a,b);
  const R={key:k,all:keyOf(d),a,b,full,live:col(LV),ix:{y:full?OW.ix.y:ix.y,t:full?OW.ix.t:c10?OW.ix.ts:null,fall:full?OW.ix.fall:ix.fall,l:ix.l,me:ix.x},you:null,kind:'none'};
  if(!k)return{...R,kind:'live'};
  if(sid==='bestmix'&&MIXHIDE)return{...R,kind:'hide'};
  if(sid&&sid!=='live'){const s=OS[sid];return{...R,kind:'set',you:col(s),odds:s,n:s.n}}
  const t=TESTED[k]&&OW.tries[TESTED[k]];
  if(t&&full)return{...R,kind:'try',try:TESTED[k],cash:t[3],odds:{lb:t[5],ob:t[6],ls:t[7],os:t[8],v:t[9]},you:{y:t[1],y5:t[0],fall5:t[2],tr:t[4]},live:{...R.live,y5:OW.base5,fall5:OW.fall5}};
  const one=/^(cost|locked|day)=([^;]+)$/.exec(k);
  if(one&&full){const[,w,v]=one,q=w==='cost'?OW.costs.find(q=>q.cost_from_2010_pct===+v):w==='locked'?OW.locked.find(q=>q.setting===(v==='day'?'wait, locked all day':'trade anyway')):OW.days.find(q=>String(q[0])===v);
    if(q)return{...R,kind:w,you:w==='day'?{y:q[1],t:q[2],fall:q[3]}:{y:q.a_year,t:q.after_tax,fall:q.worst_fall??null}}}
  return R}

/* ============ 3. KEPT IN THIS BROWSER, AND IN THE ADDRESS ============
   one text under one name, as src/ui/browser_store.py keeps the watchlist and the holdings: {v, t: the tests [name, rules, saved on, prices to, figures], c: the mixes tried} */
const OKEY='mt_backtest_tests_v1';let KEPT=true;
const load=()=>{try{const q=JSON.parse(localStorage.getItem(OKEY)||'{}');return{v:1,t:(q.t||[]).filter(x=>x&&x.n&&x.r),c:q.c||[]}}catch{KEPT=false;return{v:1,t:[],c:[]}}},keep=()=>{try{localStorage.setItem(OKEY,JSON.stringify(BOX));KEPT=true}catch{KEPT=false}};
let BOX=load();
const pack=d=>['1',...(d.set&&d.set!=='live'?['set_'+d.set]:[]),...SX.filter(s=>d.ch[s.id]!=null).map(s=>s.id+'_'+d.ch[s.id])].join('~');
function unpack(t){const d={set:null,ch:{}},gone=[];String(t).split('~').slice(1).forEach(q=>{const i=q.indexOf('_'),k=q.slice(0,i),v=q.slice(i+1);if(k==='set'){RB[v]?d.set=v:gone.push('the set “'+v+'”')}else if(SB[k]&&valid(SB[k],v))d.ch[k]=v;else gone.push(SB[k]?`“${SB[k].n}” at ${v}`:`“${k.replace(/[^\w ]/g,'')} ${v.replace(/[^\w.% -]/g,'')}”`)});return{d,gone}}
const b64={e:t=>btoa(String.fromCharCode(...new TextEncoder().encode(t))).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,''),d:t=>new TextDecoder().decode(Uint8Array.from(atob(t.replace(/-/g,'+').replace(/_/g,'/')),c=>c.charCodeAt(0)))};
const here=()=>location.href.split(/[?#]/)[0],linkOf=r=>here()+'?test='+r,linkAll=()=>here()+'?tests='+b64.e(JSON.stringify(BOX.t.map(x=>[x.n,x.r])));
const addr=r=>{try{history.replaceState(history.state,'',(r?'?test='+r:location.pathname)+location.hash)}catch{}};
async function copy(t){try{await navigator.clipboard.writeText(t);return true}catch{const a=el('textarea');a.value=t;a.style.cssText='position:fixed;opacity:0';SH.append(a);a.select();let ok=false;try{ok=document.execCommand('copy')}catch{}a.remove();return ok}}

/* ============ 4. THE SHEET ============ */
const SH=$('#sheet'),ST={d:{set:null,ch:{}},done:null,run:null,note:null,view:'set',cmp:[],ask:null,from:'',taken:''},big1=matchMedia('(min-width:64em)');
/* Best mix: shown with its warning; ?mix=hide keeps its past result back, as the approved page does. The owner chooses */
const MIXHIDE=new URLSearchParams(location.search).get('mix')==='hide';
let DEMO=null; /* in this drawing only: ahead, broke, noprices */
const SECS=20,DRAWN=3;
const words1=t=>{const[,,,,,lb,ob,ls,os,v]=t,s=x=>x>=.5?1:x<=-.5?-1:0,a=s(lb),b=s(ls),clear=n=>side(n)!==0&&!near(n),hl=q=>q>0?'Higher':'Lower';if(v==='worse')return'Worse, before 2010 and since';if(!a&&!b)return'About no difference';
  if(a===b)return hl(a)+(clear(ob)&&side(ob)===a?', clearly only before 2010':clear(os)&&side(os)===b?', clearly only since 2010':', may be luck');
  return a&&b?`${hl(a)} before 2010, ${hl(b).toLowerCase()} since`:a?`${hl(a)} before 2010, ${clear(ob)?'level since':'may be luck'}`:`${hl(b)} since 2010, ${clear(os)?'level before':'may be luck'}`};
/* what was found for one choice, and how deep it fell */
function found(s,o){const[v,,t,f]=o;if(v===s.d)return[`<i class="key yours"></i>${cap(TODAY)}`,s.id==='list'||s.month?'':p0(OW.fall5)];if(s.id==='day'){const q=OW.days.find(q=>String(q[0])===v);return['Only another day, the same rules',p0(q[3])]}
  if(s.id==='locked'){const q=OW.locked[v==='day'?2:0];return[f,p0(q.worst_fall)]}if(t){const q=OW.tries[t];return[words1(q),p0(q[2])]}return[f||(s.month?'':'Not one of our 165 changes'),'']}
const esc=t=>String(t).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const inp=(s,i,j,o,ph)=>`<input inputmode="${o.dec?'decimal':'numeric'}" data-own="${s.id}:${i}:${j}" size="${Math.max(4,o.pair?0:String(o.hi).length)}" placeholder="${ph??''}" aria-label="${s.n}: ${o.lab}${o.two?(j?', highest':', lowest'):''}" autocomplete="off">`;
function ownRow(s,o,i){const f=o.w5?`<span class="o5">${['1','3','6','9','12'].map((t,j)=>`<label class="field"><small>${t}</small><input inputmode="numeric" size="3" data-own="${s.id}:${i}:${j}" placeholder="${o.ph[j]}" aria-label="Weight of ${t} month${t==='1'?'':'s'}" autocomplete="off"></label>`).join('')}</span>`:`<span class="ofield">${o.a?o.a+' ':''}<span class="field">${inp(s,i,0,o,o.two?o.ph[0]:o.ph)}</span>${o.two?` ${o.m} <span class="field">${inp(s,i,1,o,o.ph[1])}</span>`:''}${o.b==='%'?'%':o.b?' '+o.b:''}</span>`;
  return`<div class="oo own"><input type="radio" name="o-${s.id}" value="*${i}" aria-label="${s.n}: ${o.lab}" id="or-${s.id}-${i}"><span class="ol"><label for="or-${s.id}-${i}"><b>${o.lab}</b></label>${f}<small data-say="${s.id}:${i}">${o.sm||'Not one of our 165 changes'}</small></span><span class="of"></span></div>`}
const monthRow=s=>{const Y=[];for(let y=1999;y<=2026;y++)Y.push(y);return`<div class="oo own"><input type="radio" name="o-${s.id}" value="*0" aria-label="${s.n}: a month of your own" id="or-${s.id}-0"><span class="ol"><label for="or-${s.id}-0"><b>A month of your own</b></label><span class="ofield"><span class="field sel"><select data-mon="${s.id}:m" aria-label="${s.n}: month">${MON.map((m,i)=>`<option value="${i}">${m}</option>`).join('')}</select></span><span class="field sel"><select data-mon="${s.id}:y" aria-label="${s.n}: year">${Y.map(y=>`<option>${y}</option>`).join('')}</select></span></span><small data-say="${s.id}:0"></small></span><span class="of"></span></div>`};
const setRow=s=>`<details class="oset1" data-id="${s.id}" data-find="${esc((s.n+' '+s.k+' '+s.w+' '+s.o.map(o=>o[1]).join(' ')).toLowerCase())}"><summary><b>${s.n}</b><span data-val="${s.id}"></span></summary><div class="oin">${s.w?`<p class="fine">${s.w}</p>`:''}<p class="ohd"><span>${s.o.some(o=>o[2]||o[3])||s.id==='day'?'What our test found':'Your choice'}</span><span>${s.o.some(o=>found(s,o)[1])?'Deepest fall':''}</span></p><div role="radiogroup" aria-label="${s.n}">${s.o.map(o=>{const[w,f]=found(s,o);return`<label class="oo" data-o="${s.id}:${o[0]}"><input type="radio" name="o-${s.id}" value="${o[0]}"><span class="ol"><b>${o[1]}</b>${w?`<small>${w}</small>`:''}</span><span class="of num">${f}</span></label>`}).join('')}${s.month?monthRow(s):(s.own||[]).map((o,i)=>ownRow(s,o,i)).join('')}</div></div></details>`;
SH.classList.add('own');SH.setAttribute('aria-labelledby','sheet-h');
SH.innerHTML=`<div class="ohead"><h2 class="h3" id="sheet-h">Your own test</h2><button class="xb" type="button" data-shut aria-label="Close"><svg class="ic"><use href="#i-x"/></svg></button><div class="seg" role="group" aria-label="What this sheet shows"><label class="onlyph"><input type="radio" name="oview" value="set"><span>Settings</span></label><label><input type="radio" name="oview" value="res"><span>Result</span></label><label><input type="radio" name="oview" value="my"><span>My tests<span class="ocount" data-n="my"></span></span></label></div></div>
<section class="op oset" id="o-set" aria-label="Settings" tabindex="-1"><div class="find"><label for="find" class="vh">Find a setting</label><svg class="ic"><use href="#i-find"/></svg><input type="search" id="find" autocomplete="off" spellcheck="false" placeholder="Find a setting, such as stop"></div><p class="ofound fine" id="o-found" role="status">Touch a setting to change it. Nothing runs until you press Apply.</p>
<details class="ogrp" id="o-sets"><summary>Start from a ready set<small>8 sets</small></summary><p class="fine">In a fixed order and without results: the luckiest would stand first. You see the result after Apply.</p><div role="radiogroup" aria-label="Ready sets">${RS.map(r=>`<label class="oo"><input type="radio" name="o-ready" value="${r.id}"><span class="ol"><b>${setName(r.n)}</b><small>${r.id==='live'?'<i class="key yours"></i>Today’s rule, nothing changed':r.id==='bestmix'?'without the Nifty 100 and the last 5 days; followed on Portfolio':SW[r.n]}</small></span><span class="of"></span></label>`).join('')}</div></details>
${GR.map(([g,t],i)=>{const L=SX.filter(s=>s.g===g);return`<details class="ogrp" data-g="${g}"${i?'':' open'}><summary><span>${i?'':'<i class="key yours"></i>'}${t}</span><small data-c="${g}">${L.length} settings</small></summary>${L.map(setRow).join('')}</details>`}).join('')}</section>
<section class="op ores" id="o-res" aria-label="Result" tabindex="-1"><div class="ostat" id="o-stat" role="status"></div><div id="o-body"></div></section>
<section class="op omy" id="o-my" aria-label="My tests" tabindex="-1"></section>
<div class="ofoot"><p class="ostate" id="o-state"></p><button class="lk on-link oback" type="button" data-o="live"><span class="wide">Back to the live rules</span><span class="slim">Back to live</span></button><div class="ochips" id="o-chips"></div><button class="btn go" type="button" id="o-go"></button></div>`;

/* ---- the settings follow the draft ---- */
const shown=(s,d=ST.d)=>{const v=val(d,s.id);if(v==='=')return'as the set has it';if(s.id==='shares')return v==='auto'||v[0]==='p'?heldN(d,v)+(v==='auto'&&listOf(d)[1]!==500?', 4% of the list':v[0]==='p'?`, ${v.slice(1)}% of the list`:''):v;if(s.id==='place'&&v==='auto')return ord(soldAt(d))+' place';if(s.month)return monOf(s.id==='from'?Math.max(+v,listOf(d)[2])+1:+v);
  if(s.id==='favg'||s.id==='fidx')if(val(d,'filter')==='off')return v===s.d?'–':s.c(v).replace(/^market by (the|its) /,'');const o=opt(s,v);if(o)return o[1].replace(/^./,q=>/[A-Z]/.test(q)&&!/^(RSI|Nifty)/.test(o[1])?q.toLowerCase():q).replace(/^(january|july|november)/,cap);const w=s.c(v);return w};
function paint(){const d=ST.d,B=Object.fromEntries(bads(d));
  SX.forEach(s=>{const v=val(d,s.id),ch=d.ch[s.id]!=null&&d.ch[s.id]!==(over(d)[s.id]??s.d),r=$(`[data-id="${s.id}"]`,SH),b=$('[data-val]',r);b.textContent=shown(s);r.classList.toggle('chg1',ch||!!(d.set&&over(d)[s.id]!=null));r.classList.toggle('bad',!!B[s.id]);
    const o=opt(s,v),w=o?null:ownOf(s,v);$$('input[type=radio]',r).forEach(i=>i.checked=o?i.value===v:!!w&&i.value==='*'+w.i);
    if(w&&!s.month)w.x.forEach((n,j)=>{const i=$(`[data-own="${s.id}:${w.i}:${j}"]`,r);if(i!==document.activeElement)i.value=Number.isNaN(n)?'':n});
    if(s.month){const m=5+ +v+(s.id==='from'?1:0);const a=$(`[data-mon="${s.id}:m"]`,r),y=$(`[data-mon="${s.id}:y"]`,r);a.value=m%12;y.value=1999+Math.floor(m/12)}
    $$('[data-say]',r).forEach((e,i)=>{const on=w&&+e.dataset.say.split(':')[1]===w.i;e.classList.toggle('no',!!(on&&B[s.id]));e.textContent=on&&B[s.id]?B[s.id]:s.month?(s.id==='from'&&listOf(d)[2]>+v?`${listOf(d)[0]} starts in ${listOf(d)[3]}, so the test does too.`:''):s.own[i].sm||'Not one of our 165 changes'})});
  const L=listOf(d);{const a=$('[data-o="shares:auto"]',SH);$('b',a).textContent=L[1]===500?'20':`${heldN(d,'auto')}, which follows the list`;$('small',a).innerHTML=L[1]===500?`<i class="key yours"></i>${cap(TODAY)}`:'4% of the list, at least 5';$('[data-o="shares:20"]',SH).hidden=L[1]===500;const p=$('[data-o="place:auto"]',SH);$('b',p).textContent=ord(soldAt(d))+' place';$('small',p).innerHTML=heldN(d)===20?`<i class="key yours"></i>${cap(TODAY)}`:`Four and a half times ${heldN(d)} shares, as we tested it`;$$('[data-o^="place:"]',SH).forEach(e=>{if(!/auto/.test(e.dataset.o))e.hidden=false})}
  GR.forEach(([g])=>{const n=SX.filter(s=>s.g===g),c=n.filter(s=>d.ch[s.id]!=null&&d.ch[s.id]!==(over(d)[s.id]??s.d)).length;$(`[data-c="${g}"]`,SH).innerHTML=c?`<b>${c} changed</b>`:n.length+' settings'});
  $$('input[name="o-ready"]',SH).forEach(i=>i.checked=i.value===(d.set||'live')&&(d.set||!chipsOf(d).length));foot();stat()}
const isDone=()=>ST.done&&pack(ST.done.d)===pack(ST.d);
function foot(){const d=ST.d,c=chipsOf(d),B=bads(d),go=$('#o-go'),st=$('#o-state'),done=isDone();$('.oback',SH).disabled=!c.length&&!d.set;
  st.innerHTML=ST.run?'<b>Running</b>':!c.length?'<b>The live rules,</b> nothing changed':B.length?`<b>${few(d)}, cannot run</b>`:done?`<b>${few(d)},</b> shown in Result`:`<b>${few(d)}, not run yet</b>`;st.classList.toggle('wait1',!!c.length&&!done&&!ST.run);
  const h=c.map(([k,t])=>`<button type="button" class="ochip${B.some(b=>b[0]===k)?' bad':''}" data-off="${k}" aria-label="Take back: ${esc(t)}">${esc(t)}<svg class="ic"><use href="#i-x"/></svg></button>`).join('');const H=$('#o-chips');if(H._h!==h){H.innerHTML=h||'<span class="fine">Your changes will stand here.</span>';H._h=h;const z=H.lastElementChild;H.scrollLeft=c.length?Math.min(z.offsetLeft-H.offsetLeft-10,H.scrollWidth):0}
  go.textContent=ST.run?'Stop':done&&c.length?(BOX.t.some(x=>x.r===pack(d))?'My tests':'Save it'):'Apply';go.disabled=!ST.run&&!c.length;go.dataset.o=ST.run?'stop':done&&c.length?(BOX.t.some(x=>x.r===pack(d))?'my':'tosave'):'apply';$$('[data-n="my"]',SH).forEach(e=>e.textContent=BOX.t.length?' · '+BOX.t.length:'')}
/* ---- the line above the result: always the same room, so that the figures under it stay ---- */
function stat(){const h=$('#o-stat'),d=ST.d,c=chipsOf(d),B=bads(d),R=ST.run,N=ST.note,last=ST.done?'your last results':'the results of the live rules';let t;
  if(R)t=R.ahead?`<p><b>One test runs at a time. Yours is next.</b> These are still ${last}.</p><div class="orun"><i></i><span>One reader is ahead, about ${SECS} seconds <span class="ex">Example</span></span></div>`:`<p><b>These are still ${last}.</b> Running: ${esc(many(R.d))}.</p><div class="orun on"><i style="--t:${DRAWN}s"></i><span>About ${SECS} seconds <span class="ex">Example</span></span></div>`;
  else if(N)t=`<p class="${N.c||''}"><b>${N.h}</b> ${N.t||''}</p>${N.b||''}`;
  else if(B.length&&!isDone())t=`<p class="warn1"><b>This cannot run.</b> ${B[0][1]}</p><button class="lk on-link" type="button" data-goto="${B[0][0]}">Change it</button>`;
  else if(c.length&&!isDone())t=`<p><b>${cap(esc(many(d)))}, not run yet.</b> Below are still ${last}.</p>`;
  else if(ST.done)t=`<p><b>Your result:</b> ${esc(nameOf(ST.done.d).length<44?nameOf(ST.done.d):many(ST.done.d))}, beside the live rules.${counts(ST.done.R)?` This is change number ${ST.done.nth} you have tried.`:''}</p>`;
  else t='<p><b>You have not run a test yet.</b> These are the live rules. Choose a setting, then press Apply.</p>';
  if(h._t!==t){h.innerHTML=t;h._t=t}}
