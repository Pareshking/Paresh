/* ---------- what Watchlist, Data and Guide share: words, rows, small pieces of picture. Nothing here knows which page it is on ---------- */
const QS=new URLSearchParams(location.search),STATE=QS.get('state')||'',R='\u20B9',NB='\u00a0',INK='var(--ink)',I2='var(--ink2)',MK='var(--mkt)',OR='var(--yours)';
const inr=(v,d=0)=>v.toLocaleString('en-IN',{minimumFractionDigits:d,maximumFractionDigits:d}),rs=v=>R+inr(v,v>=10000||v%1===0?0:2),rs2=v=>R+inr(v,2);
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
const lands=(find=()=>null)=>{const go=()=>{const h=decodeURIComponent(location.hash.slice(1));if(!h)return;const e=find(h)||document.getElementById(h);if(!e)return;for(let d=e.closest('details');d;d=d.parentElement.closest('details'))d.open=true;requestAnimationFrame(()=>e.scrollIntoView({behavior:'instant',block:'start'}))};addEventListener('hashchange',go);document.addEventListener('click',e=>{const a=e.target.closest('a[href^="#"]');if(a&&a.hash===location.hash)go()});go();if(location.hash){const again=()=>requestAnimationFrame(()=>requestAnimationFrame(go));again();document.fonts.ready.then(again);addEventListener('load',again,{once:true})}};
/* a list of names that answers while one types: from the 1,155 the site ranks. pick(code) */
const plain=t=>t.toLowerCase().replace(/&/g,'and').replace(/[^a-z0-9]/g,'');
function seek(host,o){
  const inp=$('input',host),hits=$('.hits',host);let on=-1,rows=[];
  const show=()=>{const q=plain(inp.value);const all=q?o.find(q,inp.value.trim()):[];rows=all.slice(0,6);on=-1;hits.hidden=!q;inp.setAttribute('aria-expanded',!!q);hits.innerHTML=rows.length?(all.lead?`<p class="no">${all.lead}</p>`:'')+rows.map((r,i)=>`<button type="button" role="option" id="${hits.id}${i}" data-i="${i}">${r.html}</button>`).join(''):q?`<p>${o.none(inp.value.trim())}</p>`:''};
  const go=i=>{const r=rows[i];if(!r)return;hits.hidden=true;inp.setAttribute('aria-expanded',false);o.pick(r,inp)};
  const mark=()=>{$$('button',hits).forEach((b,i)=>b.setAttribute('aria-selected',i===on));on<0?inp.removeAttribute('aria-activedescendant'):inp.setAttribute('aria-activedescendant',hits.id+on)};
  inp.addEventListener('input',show);inp.addEventListener('focus',()=>inp.value&&show());
  inp.addEventListener('keydown',e=>{if(e.key==='ArrowDown'||e.key==='ArrowUp'){if(!rows.length)return;e.preventDefault();on=(on+(e.key==='ArrowDown'?1:-1)+rows.length)%rows.length;mark()}else if(e.key==='Enter'){e.preventDefault();go(on<0?0:on)}else if(e.key==='Escape'){hits.hidden=true;inp.setAttribute('aria-expanded',false)}});
  hits.addEventListener('pointerdown',e=>e.preventDefault());hits.addEventListener('click',e=>{const b=e.target.closest('button');if(b)go(+b.dataset.i)});
  inp.addEventListener('blur',()=>setTimeout(()=>{if(!host.contains(document.activeElement))hits.hidden=true},120));
}
const start=find=>{put('asof',`${day(D.to,{wd:1})}<span class="wide"> ${D.to.slice(0,4)}</span>`);put('agesline',`Prices of ${full(D.to)}.`);const f=folds();f();header();slimBar();tabs();phone.addEventListener('change',f);if(find!==false)lands(find)};
