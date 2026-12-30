/* ---------- what Watchlist, Data and Guide share: words, rows, small pieces of picture. Nothing here knows which page it is on ---------- */
const QS=new URLSearchParams(location.search),STATE=QS.get('state')||'',R='\u20B9',NB='\u00a0',INK='var(--ink)',I2='var(--ink2)',MK='var(--mkt)',OR='var(--yours)';
const inr=(v,d=0)=>v.toLocaleString('en-IN',{minimumFractionDigits:d,maximumFractionDigits:d}).replace('-','\u2212'),rs=v=>R+inr(v,v>=10000||v%1===0?0:2),rs2=v=>R+inr(v,2);
const p0=(v,u='%')=>{if(v==null)return NA;const r=Math.round(v);return(r>0?'+':r<0?'\u2212':'')+Math.abs(r)+u},p1=v=>sg(v,1),full=s=>longDay(s)+NB+s.slice(0,4),plural=(n,a,b=a+'s')=>num(n)+' '+(n===1?a:b);
const X=(a,b,x0,x1)=>v=>x0+(v-a)/(b-a)*(x1-x0);
const stroke=(d,c,w=2,x='')=>`<path d="${d}" style="fill:none;stroke:${c};stroke-width:${w};stroke-linejoin:round;stroke-linecap:round;${x}"/>`;
const box=(x,y,w,h,c,x2='')=>`<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${Math.max(1,w).toFixed(1)}" height="${Math.max(1,h).toFixed(1)}" rx="2" style="fill:${c};${x2}"/>`;
const area=(pts,y0,c,o)=>`<path d="${pathOf(pts)}L${pts.at(-1)[0].toFixed(1)} ${y0.toFixed(1)}L${pts[0][0].toFixed(1)} ${y0.toFixed(1)}Z" style="fill:${c};opacity:${o}"/>`;
const link=(h,t)=>`<a href="${h}">${t} ${ico('right')}</a>`,out=(...a)=>`<p class="out">${a.join('')}</p>`;
const stock=c=>'../../stock_page/stock.html?s='+c;
const facts=rows=>`<dl class="fx num">${rows.filter(Boolean).map(([a,b,c])=>`<div><dt>${a}</dt><dd><b>${b}</b>${c?` <span>${c}</span>`:''}</dd></div>`).join('')}</dl>`;
const table=(head,rows,c='')=>`<table class="tbl num ${c}"><thead><tr>${head.map((h,i)=>i?`<th scope="col">${h}</th>`:`<td>${h}</td>`).join('')}</tr></thead><tbody>${rows.map(r=>`<tr>${r.map((v,i)=>i?`<td>${v}</td>`:`<th scope="row">${v}</th>`).join('')}</tr>`).join('')}</tbody></table>`;
/* every reading of a picture stands in one place, one of them seen: the line never changes its height */
const readings=(host,all)=>{host.className='rds num';host.setAttribute('aria-hidden','true');host.innerHTML=all.map(([k,h])=>`<p class="rd" data-r="${k}">${h}</p>`).join('');const show=k=>{const on=host.querySelector(`[data-r="${k}"]`)||host.firstChild;$$('p',host).forEach(p=>p.classList.toggle('on',p===on))};show(all[0][0]);return show};
const bit=(c,v,n,k='')=>`<span>${c?`<i class="${k}" style="background:${c}"></i>`:''}<strong>${v}</strong> ${n}</span>`;
/* a picture inside a fold is drawn when the fold is first opened */
const late=(id,fn)=>{const f=$('#'+id),d=f.closest('details'),go=()=>{if(!f.dataset.done){f.dataset.done=1;fn(f)}};d.addEventListener('toggle',()=>d.open&&go());if(d.open)go()};
/* a link to a part, a fold or a row opens it on the way */
const lands=(find=()=>null)=>{const go=()=>{const h=decodeURIComponent(location.hash.slice(1));if(!h)return;const e=find(h)||document.getElementById(h);if(!e)return;for(let d=e.closest('details');d;d=d.parentElement.closest('details'))d.open=true;requestAnimationFrame(()=>e.scrollIntoView({behavior:'instant',block:'start'}))};addEventListener('hashchange',()=>{if(history.state?.y==null)go()});document.addEventListener('click',e=>{const a=e.target.closest('a[href^="#"]');if(a&&a.hash===location.hash)go()});go();if(location.hash){const again=()=>requestAnimationFrame(()=>requestAnimationFrame(go));again();document.fonts.ready.then(again);addEventListener('load',again,{once:true})}};
/* ---- one list of names and one search for the three pages (names.py): the exact code first, ranked or not; then the exact name; then a name or code that begins with the word, the larger company first; then old codes and names, then a later word of a name. A word is never found across two words ("rcom" is not in "Motor Company") ---- */
const plain=t=>t.toLowerCase().replace(/&/g,'and').replace(/[^a-z0-9]/g,''),wordsOf=t=>t.toLowerCase().replace(/&/g,' and ').replace(/[.'\u2019]/g,'').replace(/[^a-z0-9]+/g,' ').trim(),safe=t=>t.replace(/[&<>"]/g,m=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[m]));
const NM=Object.fromEntries(NAMES.n),T2=Object.fromEntries(NAMES.two.map(t=>[t.typed,t])),GONE=Object.fromEntries(NAMES.gone.map(g=>[g[0],{k:g[0],n:g[1],last:g[2],close:g[3],why:g[4]}])),OLDC=NAMES.oc,O1=D.others||{l:[],oc:{},on:[]};
/* the listed shares that are not ranked: close, change in the week (null: not known), the day of the last trade if that was not today, the place in the Nifty 1000, the first day if no close is held */
const OTH=Object.fromEntries(O1.l.map(([k,n,close,w,last,r1,first])=>[k,{k,n,close,w,last,r1,first}])),OTHERS=O1.l;
/* one share, one key: whatever code or name it had. A share renamed within a month keeps both names in sight */
const NOW=NAMES.now,NEWC=NAMES.nc,codeOf=k=>NEWC[k]||k,newName=k=>NOW[k]?.[1]||'',dayBefore=d=>iso(new Date(+dt(d)-864e5)),fullName=k=>newName(k)||NM[k]||OTH[k]?.n||GONE[k]?.n||T2[k]?.name||k,OWNK=Object.fromEntries(Object.entries(NEWC).map(([k,c])=>[c,k])),keyOf=c=>NM[c]||OTH[c]||GONE[c]||T2[c]?c:OWNK[c]||OLDC[c]||O1.oc[c]||c;
const IDX=NAMES.n.flatMap(([k,n])=>NAMES.two.filter(t=>t.into[0]===k).map(t=>[t.typed,plain(t.typed),plain(t.name),'']).concat([[k,plain(k),plain(n),wordsOf(n)]])),ALSO=[...NAMES.full,...NAMES.nick,...Object.entries(NEWC).flatMap(([k,c])=>[[newName(k)||c,k],[c,k]])].map(([n,k])=>[k,plain(n),wordsOf(n)]),PAST=[...[...NAMES.on,...O1.on].map(([n,k])=>[k,plain(n),n,wordsOf(n)]),...Object.entries({...O1.oc,...OLDC}).map(([o,k])=>[k,plain(o),o,plain(o)])].filter(p=>NM[p[0]]||OTH[p[0]]),BESIDE=[...Object.values(GONE).map(g=>[g.k,g.n]),...OTHERS].map(([k,n])=>[k,plain(k),plain(n),wordsOf(n)]);
/* what is said of a share that is not ranked, the same words on Watchlist and Data: [first sentence, second, the short form] */
const besideOf=k=>{const o=OTH[k],w=o.r1?`${ord(o.r1)} of the Nifty 1000`:'not ranked here',n=safe(o.n);return!o.close?[`${n} is listed; we hold no close for it.`,o.first?`Its first day on the exchange was ${longDay(o.first)}.`:'','no close held']:o.last?[`${n}: no trade on ${longDay(D.to)}.`,`Last close ${rs2(o.close)}, ${longDay(o.last)}. ${cap(w)}.`,`no trade on ${longDay(D.to)}`]:[`${n}: ${rs2(o.close)} on ${longDay(D.to)}, the exchange’s own close.`,`${cap(w)}.`,w]};
const hunt=raw=>{const q=plain(raw),w=wordsOf(raw),O=[],S=new Set(),add=(k,why)=>{if(!S.has(k)){S.add(k);O.push({k,why})}},now=(o,k)=>`${safe(o)} is now ${safe(fullName(k))}`;if(!q)return O;
  [...IDX,...BESIDE].forEach(([k,c])=>c===q&&add(k));[...IDX,...BESIDE].forEach(([k,,n])=>n===q&&add(k));ALSO.forEach(([k,n])=>n===q&&add(k));PAST.forEach(([k,o,t])=>o===q&&add(k,now(t,k)));
  const A=new Set(ALSO.filter(a=>a[2].startsWith(w)).map(a=>a[0]));[...IDX,...BESIDE].forEach(([k,c,,n])=>(c.startsWith(q)||n.startsWith(w)||T2[k]&&wordsOf(T2[k].name).startsWith(w)||A.has(k))&&add(k));
  PAST.forEach(([k,,t,o])=>o.startsWith(w)&&add(k,now(t,k)));[...IDX,...BESIDE].forEach(([k,,,n])=>n.includes(' '+w)&&add(k));return O};
/* the line under a name that was found */
const hitNote=h=>h.why||(T2[h.k]?`${h.k}: two shares now`:newName(h.k)?`${codeOf(h.k)}, until ${longDay(dayBefore(NOW[h.k][2]))} ${NM[h.k]}`:GONE[h.k]?`${h.k}, no price after ${longDay(GONE[h.k].last)}`:OTH[h.k]?`${safe(h.k)}, ${besideOf(h.k)[2]}`:safe(codeOf(h.k)));
/* a list of names that answers while one types. pick(code) */
function seek(host,o){
  const inp=$('input',host),hits=$('.hits',host);let on=-1,rows=[];
  const show=()=>{const q=plain(inp.value);const all=q?o.find(q,inp.value.trim()):[];rows=all.slice(0,6);on=-1;hits.hidden=!q;inp.setAttribute('aria-expanded',!!q);hits.innerHTML=rows.length?(all.lead?`<p class="no">${all.lead}</p>`:'')+rows.map((r,i)=>`<button type="button" role="option" id="${hits.id}${i}" data-i="${i}">${r.html}</button>`).join(''):q?`<p>${o.none(inp.value.trim())}</p>`:''};
  const go=i=>{const r=rows[i];if(!r)return;hits.hidden=true;inp.setAttribute('aria-expanded',false);o.pick(r,inp)};
  const mark=()=>{$$('button',hits).forEach((b,i)=>b.setAttribute('aria-selected',i===on));on<0?inp.removeAttribute('aria-activedescendant'):inp.setAttribute('aria-activedescendant',hits.id+on)};
  inp.addEventListener('input',show);inp.addEventListener('focus',()=>inp.value&&show());
  inp.addEventListener('keydown',e=>{if(e.key==='ArrowDown'||e.key==='ArrowUp'){if(!rows.length)return;e.preventDefault();on=(on+(e.key==='ArrowDown'?1:-1)+rows.length)%rows.length;mark()}else if(e.key==='Enter'){e.preventDefault();rows.length?go(on<0?0:on):o.miss&&plain(inp.value)&&(hits.hidden=true,inp.setAttribute('aria-expanded',false),o.miss(inp.value.trim()))}else if(e.key==='Escape'){hits.hidden=true;inp.setAttribute('aria-expanded',false)}});
  hits.addEventListener('pointerdown',e=>e.preventDefault());hits.addEventListener('click',e=>{const b=e.target.closest('button');if(b)go(+b.dataset.i)});
  inp.addEventListener('blur',()=>setTimeout(()=>{if(host.contains(document.activeElement))return;const said=!hits.hidden&&!rows.length&&plain(inp.value);hits.hidden=true;if(said&&o.miss)o.miss(inp.value.trim())},120));
}
const start=find=>{put('asof',`${day(D.to,{wd:1})}<span class="wide"> ${D.to.slice(0,4)}</span>`);put('agesline',`Prices of ${full(D.to)}.`);const f=folds();f();header();slimBar();tabs();phone.addEventListener('change',f);if(find!==false)lands(find)};
/* how wide a word stands in a picture, in the page's own letters: measured on a word nobody sees */
const wordW=w=>{const e=el('span','hush');e.setAttribute('aria-hidden','true');e.style.fontWeight=w;document.body.append(e);setTimeout(()=>e.remove());const seen=new Map();return t=>{if(!seen.has(t)){if(!e.isConnected)document.body.append(e);e.textContent=t;seen.set(t,e.getBoundingClientRect().width);setTimeout(()=>e.remove())}return seen.get(t)}};
