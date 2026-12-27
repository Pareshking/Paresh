/* Dashboard chart kit (S151, v8). Loaded once by every Dashboard chart frame
   from app/static/dash_charts.js; each frame calls DashCharts.render(kind, spec).
   Values under the pointer, a finger dragged across, or the arrow keys; at rest
   the latest values. Colours come from the frame's CSS variables, which
   src/ui/dash_charts.py writes from src/ui/tokens.py. */
(function(){
const REDRAW = [];
const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
const MON = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
const dlong = s => { const [y,m,d] = s.split('-'); return `${+d} ${MON[+m-1]} ${y}`; };
/* Rounding of every displayed figure (glossary 12, owner 23 Nov 2026): half away from zero on the number's
   decimal value, as formats.half_up does in Python (tests/test_rounding_parity.py holds the two together).
   Math.round(-24.5) is -24 and (1.005).toFixed(2) is "1.00", so neither is used alone: the number's shortest
   decimal form is shifted, rounded as a positive number and shifted back. */
const rnd = (v, dp=0) => { const a = Math.abs(v), t = String(a);
  const r = /e/.test(t) ? +a.toFixed(dp) : +(Math.round(+(t + 'e' + dp)) + 'e-' + dp); return v < 0 && r ? -r : r; };
/* A figure that is not there: null, undefined, NaN or infinite. Every formatter below prints "–" for one, and a
   unit ("%", "₹") is added only to a figure that is there (S264 C07-019: fx(null) read "0.0", sg(null) + '%' "–%"). */
const na = v => v == null || !Number.isFinite(+v);
const fx = (v, dp=1) => { if (na(v)) return '–'; const r = rnd(v, dp); return (r < 0 ? '−' : '') + Math.abs(r).toFixed(dp); };   // plain, true minus
const grp = (v, dp=0) => { if (na(v)) return '–'; const r = rnd(v, dp); return (r < 0 ? '−' : '') + Math.abs(r).toLocaleString('en-IN', {minimumFractionDigits: dp, maximumFractionDigits: dp}); };
/* A price for display (S173, owner 22 Nov 2026): whole rupees at any level, Indian grouping. */
const pxf = v => na(v) ? '–' : grp(v, 0);
const sg = (v,dp=1) => { if (na(v)) return '–'; const r = rnd(v, dp); return (r>0?'+':r<0?'−':'') + Math.abs(r).toFixed(dp); };
const pc = (v, dp=1) => na(v) ? '–' : fx(v, dp) + '%';        // "12.3%"
const spc = (v, dp=1) => na(v) ? '–' : sg(v, dp) + '%';       // "+12.3%"
const rs = v => na(v) ? '–' : '₹' + pxf(v);                   // "₹2,906"
const dif = (a, b) => na(a) || na(b) ? null : a - b;          // a gap only between two figures that are there
// ₹ crore in Indian words, as formats.crore writes them (glossary 5; S193 E): ₹1.34 lakh Cr, ₹38,000 Cr,
// ₹954 Cr. The band is chosen on the rounded figure (99,600 reads ₹1.00 lakh Cr, not ₹1,00,000 Cr) and the
// sign after rounding (0.3 reads ₹0 Cr, not +₹0 Cr); a missing value reads –.
const inr = v => { if (v==null || !isFinite(v)) return '–'; const a = Math.abs(v); let r, body;
  if (rnd(a) < 1000) { r = rnd(a); body = r.toLocaleString('en-IN') + ' Cr'; }
  else { const k = rnd(a/1000)*1000;
    if (k >= 100000) { r = rnd(a/100000, 2); body = r.toFixed(2) + ' lakh Cr'; }
    else { r = k; body = k.toLocaleString('en-IN') + ' Cr'; } }
  return (r === 0 ? '' : v < 0 ? '−' : '+') + '₹' + body; };
const NS = 'http://www.w3.org/2000/svg';
const mk = (tag, attrs={}, parent) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; };

function niceTicks(lo, hi, n=4){
  const span = hi-lo || 1, step0 = span/n, p = Math.pow(10, Math.floor(Math.log10(step0)));
  const step = [1,2,2.5,5,10].map(f=>f*p).find(s=>s>=step0);
  const out=[]; for (let v=Math.ceil(lo/step)*step; v<=hi+1e-9; v+=step) out.push(+v.toFixed(6)); return out;
}
// Monotone cubic path (Fritsch–Carlson), so smoothing never overshoots a real value.
function smooth(pts){
  const n=pts.length; if(n<3) return 'M'+pts.map(p=>p.join(',')).join('L');
  const dx=[],dy=[],m=[],t=[];
  for(let i=0;i<n-1;i++){dx[i]=pts[i+1][0]-pts[i][0];dy[i]=pts[i+1][1]-pts[i][1];m[i]=dy[i]/dx[i];}
  t[0]=m[0];t[n-1]=m[n-2];
  for(let i=1;i<n-1;i++) t[i]=m[i-1]*m[i]<=0?0:3*(dx[i-1]+dx[i])/((2*dx[i]+dx[i-1])/m[i-1]+(dx[i]+2*dx[i-1])/m[i]);
  let d=`M${pts[0][0]},${pts[0][1]}`;
  for(let i=0;i<n-1;i++){const h=dx[i]/3;d+=`C${pts[i][0]+h},${pts[i][1]+t[i]*h} ${pts[i+1][0]-h},${pts[i+1][1]-t[i+1]*h} ${pts[i+1][0]},${pts[i+1][1]}`;}
  return d;
}
let uid=0;

/* A line/area pane. opts: dates, series[{name,color,values,area,fmt}], height, yfmt, bands, levels, xlabels.
   No end labels: the values sit in the readout above the plot (PAGE_DESIGN 4.1; S193 H3). */
function linePane(el, o){
  const W = Math.max(280, el.clientWidth), H = o.height, padL = o.padL ?? 46, padR = o.padR ?? 12, padT = 10, padB = o.noX ? 6 : 24;
  el.querySelector('svg')?.remove(); const svg = mk('svg',{viewBox:`0 0 ${W} ${H}`,height:H,'aria-hidden':'true'}); el.prepend(svg);
  const n=o.dates.length, all=o.series.flatMap(s=>s.values.filter(v=>!na(v)));
  let lo=Math.min(...all,...(o.levels||[]).map(l=>l.v)), hi=Math.max(...all,...(o.levels||[]).map(l=>l.v));
  if(!Number.isFinite(lo)||!Number.isFinite(hi)){lo=0;hi=1;}   // no figure at all: an empty scale, not NaN
  if(o.range){lo=o.range[0];hi=o.range[1];} else {const pad=(hi-lo)*0.08;lo-=pad;hi+=pad;}
  if(hi===lo){lo-=0.5;hi+=0.5;}   // one value throughout: a span, as niceTicks gives itself
  const X=i=>padL+(W-padL-padR)*(n<2?0:i/(n-1)), Y=v=>padT+(H-padT-padB)*(1-(v-lo)/(hi-lo));
  for(const b of o.bands||[]){ const bx=b.i>0?X(Math.min(b.i,n-1)):padL; mk('rect',{x:bx,width:Math.max(0,W-padR-bx),y:Y(b.to),height:Y(b.from)-Y(b.to),fill:b.fill},svg);
    // Its label just above the band, at whichever end the lines leave clear (the end whose highest point is lower).
    if(b.label){ const k=Math.max(1,Math.round(n*.3)), top=a=>Math.max(...o.series.flatMap(x=>a(x.values).filter(v=>!na(v))));
      const right=top(v=>v.slice(-k))<top(v=>v.slice(0,k));
      const t=mk('text',{x:right?W-padR-6:padL+6,y:Y(b.to)-6,'text-anchor':right?'end':'start',class:'lbl-band'},svg); t.textContent=b.label; } }
  for(const t of (o.tickVals||niceTicks(lo,hi,o.ticks||4))){ if(t<lo||t>hi) continue;
    mk('line',{x1:padL,x2:W-padR,y1:Y(t),y2:Y(t),stroke:css('--rule-soft'),'stroke-width':1},svg);
    mk('text',{x:padL-6,y:Y(t)+4,'text-anchor':'end'},svg).textContent=String(o.yfmt(t)).replace('-','−'); }
  for(const l of o.levels||[]){ mk('line',{x1:padL,x2:W-padR,y1:Y(l.v),y2:Y(l.v),stroke:l.color,'stroke-width':1,'stroke-dasharray':'3 4'},svg);
    const t=mk('text',{x:padL+4,y:Y(l.v)-5},svg); t.textContent=l.label; t.setAttribute('style',`fill:${l.color}`); }
  /* Years at even steps (S342): every 1, 2, 5 or 10 years, each named where it begins; the labels of a fixed count of points
     fell on 2009, 2013, 2016, 2020. */
  if(!o.noX&&o.years){ const y0=+o.dates[0].slice(0,4), y1=+o.dates[n-1].slice(0,4), room=Math.max(2,Math.floor((W-padL-padR)/62));
    const st=[1,2,5,10,20].find(k=>(y1-y0)/k<=room)||50; let seen=y0;
    for(let i=1;i<n;i++){ const y=+o.dates[i].slice(0,4); if(y===seen) continue; seen=y; if(y%st) continue; const x=X(i); if(x>W-padR-16) continue;
      mk('line',{x1:x,x2:x,y1:H-padB,y2:H-padB+4,stroke:css('--rule'),'stroke-width':1},svg);
      mk('text',{x,y:H-6,'text-anchor':'middle'},svg).textContent=y; } }
  else if(!o.noX){ const yrs=new Set(); const step=Math.max(1,Math.ceil(n/Math.max(2,Math.floor((W-padL-padR)/84))));
    let prevY=null, prevL=null;
    for(let i=0;i<n;i+=step){ const [y,m]=o.dates[i].split('-'); const lab=o.xfmt?o.xfmt(o.dates[i]):(y!==prevY?`${MON[+m-1]} ’${y.slice(2)}`:MON[+m-1]);
      if(lab===prevL||(!o.xfmt&&y===prevY&&MON[+m-1]===prevL)) continue; prevY=y; prevL=o.xfmt?lab:MON[+m-1];  // a month is named once
      const t=mk('text',{x:X(i),y:H-6,'text-anchor':i===0?'start':'middle'},svg); t.textContent=lab; } }
  for(const s of o.series){
    const pts=s.values.map((v,i)=>na(v)?null:[X(i),Y(v)]).filter(Boolean);
    if(!pts.length) continue;   // a series with no figure draws nothing (pts.at(-1) threw)
    if(s.area){ const id='g'+(++uid); const g=mk('linearGradient',{id,x1:0,x2:0,y1:0,y2:1},mk('defs',{},svg));
      mk('stop',{offset:'0%','stop-color':s.color,'stop-opacity':.28},g); mk('stop',{offset:'100%','stop-color':s.color,'stop-opacity':0},g);
      const base=Y(o.areaBase??lo); mk('path',{d:smooth(pts)+`L${pts.at(-1)[0]},${base}L${pts[0][0]},${base}Z`,fill:`url(#${id})`},svg); }
    mk('path',{d:smooth(pts),fill:'none',stroke:s.color,'stroke-width':s.width||2,'stroke-linejoin':'round','stroke-linecap':'round','stroke-dasharray':s.dash||''},svg);
    const last=pts.at(-1); mk('circle',{cx:last[0],cy:last[1],r:4,fill:s.color,stroke:css('--bg'),'stroke-width':2},svg);
  }
  // Labelled points, the record high and low (S237 G3, tipsheet's valuation chart): an open ring and its value and date.
  for(const m of o.marks||[]){ if(m.i<0||m.i>=n) continue; const x=X(m.i), y=Y(m.v), up=m.below?1:-1;
    mk('circle',{cx:x,cy:y,r:3.5,fill:css('--bg'),stroke:css('--ink'),'stroke-width':1.2},svg);
    const t=mk('text',{x:Math.min(W-padR-4,Math.max(padL+4,x)),y:y+up*9+(up>0?6:0),'text-anchor':x>W-padR-60?'end':x<padL+60?'start':'middle',class:'lbl-mark'},svg); t.textContent=m.label; }
  const cross=mk('line',{y1:padT,y2:H-padB,stroke:css('--muted'),'stroke-width':1,opacity:0},svg);
  const dots=o.series.map(s=>mk('circle',{r:5,fill:s.color,stroke:css('--bg'),'stroke-width':2,opacity:0},svg));
  return { n, X, padL, padR, W,
    show(i){ if(i==null){cross.setAttribute('opacity',0);dots.forEach(d=>d.setAttribute('opacity',0));return;}
      cross.setAttribute('x1',X(i));cross.setAttribute('x2',X(i));cross.setAttribute('opacity',.55);
      o.series.forEach((s,k)=>{const v=s.values[i]; if(na(v)){dots[k].setAttribute('opacity',0);return;} dots[k].setAttribute('cx',X(i));dots[k].setAttribute('cy',Y(v));dots[k].setAttribute('opacity',1);}); },
    index(px){ return Math.max(0,Math.min(n-1,Math.round((px-padL)/(W-padL-padR)*(n-1)))); } };
}

/* A bar pane: labels, values; colours by sign; rounded ends; others dim under the pointer. */
function barPane(el,o){
  const vals=o.values.filter(v=>!na(v));   // the bars that are there; a missing one leaves its slot empty
  const W=Math.max(280,el.clientWidth),H=o.height,padL=6,padR=o.padR??52,padT=14,padB=o.valueLabels&&Math.min(0,...vals)<0?36:24;
  el.querySelector('svg')?.remove(); const svg=mk('svg',{viewBox:`0 0 ${W} ${H}`,height:H,'aria-hidden':'true'}); el.prepend(svg);
  const v2=(o.values2||[]).filter(v=>v!=null);   // a second series beside the first, where it exists (domestic flows)
  // Stacked on one column: a second value of the same sign sits beyond the first; of the other sign it runs from zero.
  const ends=o.values.map((v,i)=>{ if(na(v)) return []; const u=o.values2?o.values2[i]:null; if(u==null) return [v]; return (u>=0)===(v>=0)?[v+u]:[v,u]; }).flat();
  const bnd=o.band||[];   // the usual range [low, high, label], shaded behind the bars (tipsheet benchmark, 21 Nov 2026)
  const dv=(o.dots||[]).filter(v=>v!=null), n=o.values.length, room=o.valueLabels?1.22:1.08;   // headroom; not the module's fx formatter
  let lo=Math.min(0,...vals,...ends,...dv,...bnd.slice(0,2))*room, hi=Math.max(0,...vals,...ends,...dv,...bnd.slice(0,2))*room;
  if(o.range){lo=o.range[0];hi=o.range[1];}
  if(hi===lo) hi=lo+1;   // every bar 0: a span, as niceTicks gives itself (Y divided by zero)
  const Y=v=>padT+(H-padT-padB)*(1-(v-lo)/(hi-lo)), bw=(W-padL-padR)/n, gap=Math.min(6,bw*.28);
  if(bnd.length){ mk('rect',{x:padL,width:W-padL-padR,y:Y(bnd[1]),height:Math.max(1,Y(bnd[0])-Y(bnd[1])),fill:css('--fill')},svg);
    if(bnd[2]){ const t=mk('text',{x:padL+4,y:Y(bnd[1])+12,class:'lbl-band'},svg); t.textContent=bnd[2]; } }
  for(const t of niceTicks(lo,hi,4)){ mk('line',{x1:padL,x2:W-padR,y1:Y(t),y2:Y(t),stroke:t===0?css('--ink'):css('--rule-soft'),'stroke-width':1,opacity:t===0?.5:1},svg);
    mk('text',{x:W-padR+8,y:Y(t)+4},svg).textContent=String(o.yfmt(t)).replace('-','−'); }
  for(const l of o.levels||[]){ mk('line',{x1:padL,x2:W-padR,y1:Y(l.v),y2:Y(l.v),stroke:l.color,'stroke-dasharray':'3 4'},svg);
    if(l.label){ const t=mk('text',{x:padL+2,y:Y(l.v)+(l.below?13:-5)},svg); t.textContent=l.label; t.setAttribute('style',`fill:${l.color}`); } }
  const r=Math.min(3,bw/4), bars=[];
  const bar=(x,w,v,fill,base=0)=>{ const y0=Y(base), y1=Y(base+v), h=Math.abs(y1-y0), up=v>=0, top=up?y1:y0, rr=Math.min(r,h/2);
    const d=up?`M${x},${y0}V${top+rr}Q${x},${top} ${x+rr},${top}H${x+w-rr}Q${x+w},${top} ${x+w},${top+rr}V${y0}Z`
              :`M${x},${y0}V${y1-rr}Q${x},${y1} ${x+rr},${y1}H${x+w-rr}Q${x+w},${y1} ${x+w},${y1-rr}V${y0}Z`;
    return mk('path',{d,fill},svg); };
  o.values.forEach((v,i)=>{ if(na(v)){ bars.push({style:{}}); return; }   // a slot kept, so show(i) stays on its bar
    const x=padL+i*bw+gap/2, w=Math.max(1,bw-gap), y0=Y(0), y1=Y(v), h=Math.abs(y1-y0);
    const up=v>=0, top=up?y1:y0, rr=Math.min(r,h/2);
    const d=up?`M${x},${y0}V${top+rr}Q${x},${top} ${x+rr},${top}H${x+w-rr}Q${x+w},${top} ${x+w},${top+rr}V${y0}Z`
              :`M${x},${y0}V${y1-rr}Q${x},${y1} ${x+rr},${y1}H${x+w-rr}Q${x+w},${y1} ${x+w},${y1-rr}V${y0}Z`;
    const last=i===n-1 && o.markLast;
    bars.push(mk('path',{d,fill:up?css('--up'):css('--down'),opacity:last||!o.markLast?1:.72},svg));
    const u=o.values2&&o.values2[i]; if(u!=null){ const same=(u>=0)===(v>=0), base=same?v:0, end=base+u; bar(x,w,u,css(o.color2||'--s-dii'),base);
      if(o.valueLabels){ const t=mk('text',{x:x+w/2,y:end>=0?Y(end)-5:Y(end)+13,'text-anchor':'middle',class:'lbl-v'},svg); t.textContent=o.valueLabels(u); t.setAttribute('style',`fill:${css(o.color2||'--s-dii')}`); } } });
  (o.dots||[]).forEach((v,i)=>{ if(v!=null) mk('circle',{cx:padL+i*bw+bw/2,cy:Y(v),r:Math.max(2.5,Math.min(4,bw/5)),fill:css('--ink')},svg); });
  const step=Math.max(1,Math.ceil(n/Math.min(o.xn||6,Math.max(2,Math.floor((W-padL-padR)/78)))));
  for(let i=0;i<n;i+=step){ const first=i===0&&bw<40; const t=mk('text',{x:first?padL:padL+i*bw+bw/2,y:H-6,'text-anchor':first?'start':'middle'},svg); t.textContent=o.xlab(i); }
  if(o.valueLabels){ o.values.forEach((v,i)=>{ if(na(v)) return; const u=o.values2?o.values2[i]:null, inside=u!=null&&(u>=0)===(v>=0);
    const t=mk('text',{x:padL+i*bw+bw/2,y:inside?(v>=0?Y(v)+13:Y(v)-5):(v>=0?Y(v)-5:Y(v)+13),'text-anchor':'middle',class:'lbl-v'},svg); t.textContent=o.valueLabels(v);
    t.setAttribute('style',inside?`fill:${css('--bg')};stroke:none`:`fill:${v>=0?css('--up'):css('--down')}`); }); }
  if(o.markLast&&!na(o.values[n-1])){ const i=n-1,v=o.values[i]; const t=mk('text',{x:padL+i*bw+bw/2,y:v>=0?Y(v)-5:Y(v)+13,'text-anchor':'end',class:'lbl-end'},svg); t.textContent=o.lastLabel; t.setAttribute('style',`fill:${v>=0?css('--up'):css('--down')}`); }
  return { n, W, X:i=>padL+i*bw+bw/2, show(i){ bars.forEach((b,k)=>b.style.opacity = i==null ? '' : (k===i?1:.3)); },
    index(px){ return Math.max(0,Math.min(n-1,Math.floor((px-padL)/bw))); } };
}

/* Pointer, touch and keyboard: one handler for every chart. The reading sits in the readout above the plot,
   for a mouse, a finger and the arrow keys alike; the floating box that repeated it on a mouse is gone (S193 H3). */
function interact(card, panes, readout, rows, restIndex){
  const charts=[...card.querySelectorAll('.chart')];
  let cur=null;
  const render=(i)=>{ cur=i; panes().forEach(p=>p.show(i)); const k=i??restIndex(); const r=rows(k);
    if(typeof readout==='function') readout(r,i); else readout.innerHTML=roHtml(r,i); };
  for(const c of charts){
    const at=(e)=>{ const box=c.getBoundingClientRect(); const p=panes()[charts.indexOf(c)]||panes()[0]; const W=p.W||box.width; return p.index((e.clientX-box.left)/box.width*W); };
    c.addEventListener('pointermove',e=>render(at(e)));
    c.addEventListener('pointerdown',e=>render(at(e)));
    c.addEventListener('pointerleave',e=>{ if(e.pointerType!=='touch') render(null); });  // a lifted finger keeps its reading
  }
  charts[0].addEventListener('keydown',e=>{ const n=panes()[0].n; if(e.key==='ArrowLeft'||e.key==='ArrowRight'){ e.preventDefault(); render(Math.max(0,Math.min(n-1,(cur??n-1)+(e.key==='ArrowLeft'?-1:1)))); } if(e.key==='Escape') render(null); });
  charts[0].addEventListener('blur',()=>render(null));
  /* The readout keeps the height of its tallest reading, so a reading that wraps to a second line
     (a month in progress names its dates) never pushes the chart down as the pointer moves (owner, 21 Nov). */
  if(typeof readout!=='function'){ let w=0;
    const fit=()=>{ const n=panes()[0].n, step=Math.max(1,Math.floor(n/80)); readout.style.minHeight=''; let h=0;
      const ks=[]; for(let k=0;k<n;k+=step) ks.push(k); ks.push(n-1);
      for(const k of ks){ readout.innerHTML=roHtml(rows(k),k); h=Math.max(h,readout.offsetHeight); }
      readout.innerHTML=roHtml(rows(restIndex()),null); h=Math.max(h,readout.offsetHeight);
      readout.style.minHeight=h+'px'; render(cur); };
    if(window.ResizeObserver) new ResizeObserver(()=>{ const nw=readout.clientWidth; if(nw&&nw!==w){ w=nw; fit(); } }).observe(readout);
    /* Measured again once the web fonts load: a first fit in the fallback font holds its height (S222:
       DejaVu Sans on CI's runner wrapped a line IBM Plex keeps on one, 91 of 347 px). */
    if(document.fonts){ document.fonts.addEventListener('loadingdone',()=>{ if(w) fit(); }); }
  }
  render(null);
}
const roHtml=(r,i)=>`<span class="d">${i==null?'Latest · ':''}${r.date}</span>`+r.items.map(x=>`<span class="ro"><i style="background:${x.color}"></i><b style="color:${x.vcolor||'inherit'}">${x.v}</b><span>${x.name}</span></span>`).join('');

function chips(card, onPick){ card.querySelectorAll('.chip').forEach(b=>b.addEventListener('click',()=>{ card.querySelectorAll('.chip').forEach(x=>x.setAttribute('aria-pressed',x===b)); onPick(+b.dataset.range); })); }
/* The range a chart opens on (S193 H): spec.range {default, why, chips}, written by dash_charts.with_range.
   A label is "3M", "12M", "3Y" or "all"; its first session is the last on or before the date that many months
   before the last (pandas' DateOffset: 31 Aug less 6 months is 28 Feb), as stock_chart.window and every return
   window (S211, GLOSSARY 15). A series shorter than the range draws from its first session. The frame is
   marked with what it drew, which scripts/layout_audit.mjs checks against the stated default. */
const monthsOf = l => { const m = /^(\d+)([MY])$/i.exec(String(l)); return m ? (+m[1]) * (m[2].toUpperCase() === 'Y' ? 12 : 1) : 0; };
const monthsBack = (iso, n) => { const [y, m, d] = iso.split('-').map(Number); let k = (m - 1) - n, yy = y + Math.floor(k / 12); k = ((k % 12) + 12) % 12;
  const dim = new Date(Date.UTC(yy, k + 1, 0)).getUTCDate(); return `${yy}-${String(k + 1).padStart(2, '0')}-${String(Math.min(d, dim)).padStart(2, '0')}`; };
const startAt = (dates, label) => { const n = monthsOf(label); if (!n || !dates.length) return 0; const from = monthsBack(dates[dates.length - 1], n);
  let i = 0; while (i + 1 < dates.length && dates[i + 1] <= from) i++; return i; };
function markRange(card, s, dates, from, shown){
  const r = s.range; if (!r || Array.isArray(r) || !dates || !dates.length) return;
  Object.assign(card.dataset, {rangeDefault: r.default, rangeWhy: r.why, rangeFirst: dates[0], rangeTo: dates[dates.length - 1],
    rangeFrom: dates[from] || dates[0], rangeShown: shown ?? r.default}); }
/* Range chips in the frame: they redraw in place (no page rerun). onPick(first index, label). Returns the default's first index. */
function rangeChips(card, s, dates, onPick){
  const r = s.range, box = $('.chips', card);
  if (box && r.chips && r.chips.length) {
    box.innerHTML = r.chips.map(c => `<button class="chip" type="button" data-label="${esc(c)}" aria-pressed="${String(c).toLowerCase() === String(r.default).toLowerCase()}">${esc(c === 'all' ? 'All' : c)}</button>`).join('');
    box.addEventListener('click', e => { const b = e.target.closest('.chip'); if (!b) return;
      box.querySelectorAll('.chip').forEach(x => x.setAttribute('aria-pressed', x === b));
      const i = startAt(dates(), b.dataset.label); onPick(i, b.dataset.label); markRange(card, s, dates(), i, b.dataset.label); }); }
  const i = startAt(dates(), r.default); markRange(card, s, dates(), i, r.default); return i;
}
const mlabel = s => { const [y,m]=s.split('-'); return `${MON[+m-1]} ${y}`; };

function track(v, o){
  // Straight lines in two colours: ink where filled, light grey where empty. A negative value
  // fills leftward from the zero line. The last line fills part of its height, so 5.4 and 5.6 differ.
  const N = Math.round((o.hi - o.lo) / o.step), z = Math.round((0 - o.lo) / o.step);
  const pos = v != null && v >= 0, reach = v == null ? 0 : Math.abs(v) / o.step;
  let out = '';
  for (let k = 0; k < N; k++){
    const d = pos ? k - z : z - 1 - k;
    let f = 0;
    if (v != null && ((pos && k >= z) || (!pos && k < z))) f = Math.max(0, Math.min(1, reach - d));
    if (f <= 0) { out += '<i></i>'; continue; }
    const p = Math.round(f * 100);
    out += f >= 1 ? '<i class="f"></i>' : `<i style="background:linear-gradient(to top, var(--ink) ${p}%, var(--rule) ${p}%)"></i>`;
  }
  const at = x => (x - o.lo) / (o.hi - o.lo) * 100;
  const extra = (o.lo < 0 ? `<span class="zero" style="left:${at(0)}%"></span>` : '')
    + (o.lines || []).map(x => `<span class="line" style="left:${at(x)}%"></span>`).join('')
    + (o.ago != null ? `<span class="ago" style="left:${at(o.ago)}%" title="A month ago"></span>` : '');
  return `<div class="tt" style="--n:${N}">${out}${extra}</div>`;
}

function rowsInteract(card, sel, read){
  const rows = [...card.querySelectorAll(sel)];
  rows.forEach((r, j) => { r.tabIndex = 0;
    const on = () => { rows.forEach(x => x.classList.toggle('on', x === r)); read(j); };
    r.addEventListener('pointerenter', on); r.addEventListener('pointerdown', on); r.addEventListener('focus', on);
    r.addEventListener('pointerleave', e => { if (e.pointerType !== 'touch') { r.classList.remove('on'); read(null); } });
    r.addEventListener('blur', () => { r.classList.remove('on'); read(null); }); });
  /* As in interact(): the readout holds its tallest reading, so moving down the rows never moves them
     (412 px, 21 Nov: the book's month went from two lines to four). A period switch redraws and can only
     raise the hold; a new width starts it again. */
  const box = $('.readout', card);
  if (box) { const fit = () => { const w = box.clientWidth; if (!w) return;
      if (box._w !== w) { box._w = w; box._h = 0; box.style.minHeight = ''; }
      let h = box._h; for (let j = 0; j < rows.length; j++) { read(j); h = Math.max(h, box.offsetHeight); }
      read(null); box._h = h = Math.max(h, box.offsetHeight); box.style.minHeight = h + 'px'; };
    fit(); if (window.ResizeObserver && !box._ro) { box._ro = new ResizeObserver(() => { if (box.clientWidth !== box._w) box._fit(); }); box._ro.observe(box); }
    box._fit = fit;
    if (document.fonts) document.fonts.addEventListener('loadingdone', () => { box._w = 0; fit(); });   // as in interact()
    return; }
  read(null);
}
const ro = (card, date, items) => { $('.readout', card).innerHTML = `<span class="d">${date}</span>` + items.map(x =>
  `<span class="ro">${x.color ? `<i style="background:${x.color}"></i>` : ''}<b class="${x.cls || ''}">${x.v}</b><span>${x.name}</span></span>`).join(''); };


const $ = (s, r = document) => r.querySelector(s);
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
const tone = v => v == null ? '' : v >= 0 ? 'up' : 'down';

const R = {};

/* The month: one row per series, straight-line bars, a period switch (a month that fell shows leftward). */
R.month = (card, s) => {
  const o = {lo: s.lo, hi: s.hi, step: s.step};
  let m = s.periods[0].key;
  const sw = $('.chips', card);
  sw.innerHTML = s.periods.map((p, i) => `<button class="chip" type="button" data-m="${p.key}" aria-pressed="${i === 0}">${esc(p.label)}</button>`).join('');
  const draw = () => { const v = s.values[m], label = s.periods.find(p => p.key === m).label;
    $('.seg-rows', card).innerHTML = s.rows.map((r, j) => `<div class="trow" role="listitem"><div class="nm"${r.bold ? ' style="font-weight:700"' : ''}>${esc(r.name)}<small>${esc(r.sub)}</small></div>${track(v[j], o)}<div class="vl ${tone(v[j])}">${v[j] == null ? '–' : sg(v[j]) + '%'}</div></div>`).join('');
    $('.seg-axis div', card).innerHTML = s.axis.map(t => `<span style="left:${(t - o.lo) / (o.hi - o.lo) * 100}%">${t > 0 ? '+' : t < 0 ? '−' : ''}${Math.abs(t)}%</span>`).join('');
    /* A gap with a missing side reads "–", not a figure: in JavaScript null - 5.2 is -5.2 (S264 C07-017, the fill night). */
    const gap = (a, b) => a == null || b == null ? null : a - b;
    const pts = d => d == null ? '–' : sg(d) + ' pts';
    rowsInteract(card, '.trow', j => { const k = j ?? s.book, mk = v[s.market], bk = v[s.book];
      ro(card, (j == null ? 'Latest · ' : '') + label, [{v: v[k] == null ? '–' : sg(v[k]) + '%', cls: tone(v[k]), name: s.rows[k].name},
        {v: pts(gap(v[k], mk)), cls: tone(gap(v[k], mk)), name: 'against ' + s.rows[s.market].name},
        ...(k !== s.market && k !== s.book ? [{v: pts(gap(bk, v[k])), cls: tone(gap(bk, v[k])), name: 'the book against it'}] : [])]); }); };
  sw.querySelectorAll('.chip').forEach(b => b.addEventListener('click', () => { sw.querySelectorAll('.chip').forEach(x => x.setAttribute('aria-pressed', x === b)); m = b.dataset.m; draw(); }));
  draw();
};

/* Monthly bars from a zero line: momentum's lead, foreign flows. */
R.bars = (card, s) => {
  const el = $('.chart', card); let pane;
  /* A dated bar chart (spec `dates` and `range`) opens on its stated range and may carry chips; the band, the
     usual range, is worked out on every bar the spec sends, whatever is shown. */
  const timed = Array.isArray(s.dates) && s.range && !Array.isArray(s.range);
  let from = 0;
  const cut = a => a == null ? a : a.slice(from);
  if (timed) from = rangeChips(card, s, () => s.dates, i => { from = i; draw(); el.dispatchEvent(new Event('blur')); });
  if (!$('.chips', card)?.children.length) $('.cap', card)?.remove();
  const draw = () => { const V = cut(s.values), A = cut(s.also), L = cut(s.labels);
    pane = barPane(el, {values: V, values2: A ? A.map(a => a && a[1]) : null, color2: s.color2, height: s.height || 220, yfmt: v => sg(v / (s.axisDiv || 1), 0).replace('+', ''), xlab: i => L[i], xn: s.xn || 6,
    markLast: !!s.lastLabel, lastLabel: s.lastLabel, padR: 38, valueLabels: s.valueLabels ? v => sg(v / (s.axisDiv || 1), s.vdp ?? 0) : null,
    levels: (s.levels || []).map(l => ({v: l, color: css('--up')})), band: s.band, dots: cut(s.dots), range: Array.isArray(s.range) ? s.range : s.yrange}); };
  REDRAW.push(draw); draw(); new ResizeObserver(draw).observe(el);
  interact(card, () => [pane], $('.readout', card), j => { const k = from + j, v = s.values[k], c = na(v) ? css('--muted') : v >= 0 ? css('--up') : css('--down');
    const lvl = s.levels && s.levels.length ? ' · ' + (v >= s.levels[0] ? s.above : v < 0 ? s.belowZero : s.between) : '';
    const items = [{name: s.unit + lvl, color: c, v: s.money ? inr(v) : sg(v, s.dp ?? 1), vcolor: c}];
    if (s.dots && s.dots[k] != null) items.push({name: s.dotName || '', color: css('--ink'), v: sg(s.dots[k], s.dp ?? 1), vcolor: css('--down')});
    const a = s.also && s.also[k]; if (a) items.push({name: a[0], color: css(s.color2 || '--s-dii'), v: s.money ? inr(a[1]) : sg(a[1], s.dp ?? 1), vcolor: a[1] >= 0 ? css('--up') : css('--down')});
    return {date: s.full[k] + (k === s.values.length - 1 && s.lastNote ? s.lastNote : ''), items}; }, () => s.values.length - 1 - from);
};

/* Breadth by size list: bars plus the three readings. */
R.shared = (card, s) => {
  const nows = s.rows.map(r => r[3]), lo = Math.min(...nows), hi = Math.max(...nows);
  $('#rows', card).innerHTML = s.rows.map(([n, a3, a1, now]) => `<div class="shrow" role="listitem"><div class="nm"><b>${esc(n)}</b></div>${track(now, {lo: 0, hi: 100, step: s.step, ago: a1, lines: [40, 60]})}<span class="num muted">${a3 == null ? '–' : a3 + '%'}</span><span class="num muted">${a1 == null ? '–' : a1 + '%'}</span><span class="num b ${now === hi ? 'up' : now === lo ? 'down' : ''}">${now}%</span></div>`).join('');
  const best = nows.indexOf(hi);
  rowsInteract(card, '.shrow', j => { const [n, a3, a1, now] = s.rows[j ?? best];
    // No earlier share reads '–', as the row does: 55 - null is 55 in JavaScript (S264 C07-018).
    const pts = (a, name) => a == null ? {v: '–', name} : {v: sg(now - a, 0) + ' pts', cls: tone(now - a), name};
    ro(card, j == null ? 'Latest · the broadest' : n, [{v: now + '%', name: 'now'}, pts(a1, 'in a month'), pts(a3, 'in 3 months')]); });
};

/* The book by industry: one segment per industry, labelled where it fits. */
R.segbar = (card, s) => {
  const bar = $('.segbar', card), G = {strong: 'Strong', turning: 'Turning', weak: 'Weak'};
  bar.innerHTML = s.segs.map(([n, h, w, , , , g], i) => `<i role="listitem" class="seg-${g}${i % 2 ? ' alt' : ''}" style="flex:${w} 1 0" data-i="${i}" tabindex="0" aria-label="${esc(n)} ${w}%"><span>${esc(n)} ${rnd(w)}%</span></i>`).join('');
  // The segments run Strong, Turning, Weak, so the first is the largest Strong sector only; "the largest" is the
  // heaviest of all (S282: on Nano the readout named Textiles 15.0% while Capital Goods held 33%).
  const big = s.segs.reduce((b, x, j) => x[2] > s.segs[b][2] ? j : b, 0);
  const show = i => { bar.querySelectorAll('i').forEach(t => t.classList.toggle('dim', i != null && +t.dataset.i !== i));
    const [n, h, w, r6, r1, , g] = s.segs[i ?? big];
    ro(card, i == null ? 'Latest · the largest' : G[g], [{v: pc(w, 1), name: `${n}, ${h} holding${h > 1 ? 's' : ''}`}, {v: sg(r6) + ' · ' + sg(r1), cls: tone(r1), name: '6M · 1M'}]); };
  bar.querySelectorAll('i').forEach(t => { const i = +t.dataset.i; t.addEventListener('pointerenter', () => show(i)); t.addEventListener('pointerdown', () => show(i)); t.addEventListener('focus', () => show(i)); });
  bar.addEventListener('pointerleave', e => { if (e.pointerType !== 'touch') show(null); });
  const fit = () => bar.querySelectorAll('i').forEach(t => { const sp = t.querySelector('span'); sp.style.visibility = ''; if (sp.offsetWidth > t.clientWidth - 10) sp.style.visibility = 'hidden'; });
  if (s.totals) $('.seg-key', card).innerHTML = [['strong', 'Strong', 'ahead of all ranked stocks on both windows'], ['turning', 'Turning', 'ahead on one'], ['weak', 'Weak', 'behind on both']]
    .filter(([k]) => s.totals[k] != null).map(([k, t, d]) => `<span><i class="seg-${k}"></i><b>${fx(s.totals[k], 1)}%</b> ${t}, ${d}</span>`).join('');
  show(null); fit(); new ResizeObserver(fit).observe(bar);
};

/* The index and how many stocks carry it: two panes, one crosshair; 6M · 12M · 3Y, opening on 12M (S193 H).
   s.idx names the index and s.idxc its colour variable (Market: Nifty Total Market, S165); without them the Nifty 500. */
R.breadth = (card, s) => {
  const top = $('[data-pane="top"]', card), bot = $('[data-pane="bottom"]', card);
  const ixName = s.idx || 'Nifty 500', ixVar = s.idxc || '--s-n500';
  let from = 0, panes = [];
  const draw = () => { const dates = s.dates.slice(from), n5 = s.n500.slice(from), a = s.a200.slice(from);
    panes = [linePane(top, {dates, series: [{name: ixName, color: css(ixVar), values: n5, area: true, width: 1.8, dash: '5 4'}], height: 180, noX: true, yfmt: v => v.toLocaleString('en-IN')}),
             linePane(bot, {dates, series: [{name: 'Above their 200D EMA', color: css('--up'), values: a, area: true, width: 1.8}], height: 130, range: [0, 100], ticks: 4, yfmt: v => v + '%', areaBase: 0,
               bands: [{from: 60, to: 100, fill: css('--up-soft')}, {from: 0, to: 40, fill: css('--down-soft')}],
               levels: [{v: 60, label: 'Broad', color: css('--up')}, {v: 40, label: 'Narrow', color: css('--down')}]})]; };
  from = rangeChips(card, s, () => s.dates, i => { from = i; draw(); });
  REDRAW.push(draw); draw(); new ResizeObserver(draw).observe(top);
  interact(card, () => panes, $('.readout', card), k => { const i = from + k; return {date: dlong(s.dates[i]), items: [
    {name: esc(ixName), color: css(ixVar), v: grp(s.n500[i], 1)},
    {name: `of the ${esc(s.uni || '750')} above their 200D EMA`, color: css('--up'), v: s.a200[i] == null ? '–' : fx(s.a200[i], 0) + '%', vcolor: s.a200[i] >= 60 ? css('--up') : s.a200[i] <= 40 ? css('--down') : ''}]}; }, () => s.dates.length - 1 - from);
};

/* ₹100 since the start and how far below its peak, the book and the market: two panes, one crosshair (Portfolio).
   The values sit in each pane's heading and follow the pointer, so the lines use the frame's whole width (owner, 20 Nov). */
R.growth = (card, s) => {
  const top = $('[data-pane="top"]', card), bot = $('[data-pane="bottom"]', card);
  let panes = [];
  const draw = () => { const W = top.clientWidth, h = Math.round(Math.max(200, Math.min(340, W * 0.32)));
    panes = [linePane(top, {dates: s.dates, series: [
        {name: 'The book', color: css('--s-book'), values: s.book, area: true, width: 2.4},
        {name: 'Nifty500 Momentum 50', color: css('--s-mom50'), values: s.mom},
        {name: 'Nifty Total Market', color: css('--s-market'), values: s.market, dash: '5 4'}],
        height: h, padL: 34, padR: 8, noX: true, yfmt: v => fx(v, 0), areaBase: Math.min(...s.book) * 0.95}),
      linePane(bot, {dates: s.dates, series: [{name: 'The book', color: css('--down'), values: s.dd, area: true, width: 1.6},
        {name: 'Nifty Total Market', color: css('--s-market'), values: s.ddm, dash: '4 3', width: 1.4}],
        height: Math.round(h * 0.5), padL: 34, padR: 8, yfmt: v => fx(v, 0) + '%', areaBase: 0, ticks: 3})]; };
  markRange(card, s, s.dates, 0);
  REDRAW.push(draw); draw(); new ResizeObserver(draw).observe(top);
  const put = (k, v, c) => { const b = $(`[data-v="${k}"]`, card); b.textContent = v; b.className = c || ''; };
  interact(card, () => panes, (r, i) => { const k = i ?? s.dates.length - 1;
    $('.ph .d', card).textContent = (i == null ? 'Latest · ' : '') + r.date;
    put('book', rs(s.book[k])); put('mom', s.mom[k] == null ? '–' : '₹' + pxf(s.mom[k])); put('market', s.market[k] == null ? '–' : '₹' + pxf(s.market[k]));
    put('dd', spc(s.dd[k]), s.dd[k] < 0 ? 'down' : ''); put('ddm', s.ddm[k] == null ? '–' : sg(s.ddm[k]) + '%'); },
    k => ({date: dlong(s.dates[k]), items: []}), () => s.dates.length - 1);
};

/* The holdings, sortable by any column (Portfolio). */
R.holdings = (card, s) => {
  const el = $('.hold', card), inrf = v => na(v) ? '–' : (rnd(v) < 0 ? '−' : '') + '₹' + grp(Math.abs(v), 0);
  const rk = r => r == null ? 'Out' : '#' + r;
  const MONS = MON;
  const ds = d => { const [y, m, dd] = d.split('-'); return `${+dd} ${MONS[+m - 1]} ’${y.slice(2)}`; };
  const cols = s.cols;
  let key = 'val', dir = -1;
  const draw = () => {
    const rows = s.rows.slice().sort((a, b) => { const va = a[key] ?? 999, vb = b[key] ?? 999; return (typeof va === 'string' ? va.localeCompare(vb) : va - vb) * dir; });
    const lab = (k, t) => { if (k !== 'rn') return esc(t); const [w, ...rest] = t.split(' '); return `${esc(w)}<span class="vh"> ${esc(rest.join(' '))}</span><span class="rk3" aria-hidden="true">${rest.join(' ').split(' · ').map(x => `<i>${esc(x)}</i>`).join('')}</span>`; };
    const head = cols.map(([k, t, n]) => `<th scope="col" data-k="${k}" tabindex="0" class="${n ? 'num' : ''}${k === 'rn' ? ' rk' : ''}" aria-sort="${k === key ? (dir < 0 ? 'descending' : 'ascending') : 'none'}">${lab(k, t)}</th>`).join('');
    const body = rows.map(h => {
      // Red: past the sell rule's line, the engine's own flag on the unrounded figure (S264 C09-003); the amber band is
      // read on the figure shown, as before.
      const emaC = h.ema_out ? 'down b' : '', hiC = h.hi_out ? 'down b' : h.hi != null && rnd(h.hi, 1) <= -s.watch_cut ? 'watch' : 'muted';
      // Off the list: no rank to show, "Left" where today's rank goes, in red as the record sells it (S198 (e) D6).
      const rC = h.off || h.rn == null || h.rn > s.rank_cut ? 'down' : '';
      const rkh = r => h.off ? '' : rk(r);
      // ⏸ beside a holding priced at an earlier close, its date on hover and for a screen reader (S272).
      const old = h.old ? `<span class="old-close watch" role="img" aria-label="${esc(h.old)}" title="${esc(h.old)}">⏸</span>` : '';
      return `<tr><th scope="row" title="${esc(h.co)}"><span class="sym">${esc(h.s)}</span>${old}<span class="ss co">${esc(h.co_short)}</span></th>`
        + `<td>${esc(h.ind)}<span class="ss"><span class="${h.tone}">${esc(h.status)}</span>${h.status && h.size ? ' · ' : ''}${h.size ? esc(h.size) : ''}</span></td>`
        + `<td class="nw">${ds(h.since)}<span class="ss">${h.days} days</span></td>`
        + `<td class="num">${h.q.toLocaleString('en-IN')}</td><td class="num">${pxf(h.ep)}</td><td class="num">${pxf(h.px)}</td>`
        + `<td class="num">${inrf(h.val)}</td><td class="num">${pc(h.w, 1)}</td><td class="num ${tone(h.dayp)}">${h.dayp == null ? '–' : sg(h.dayp) + '%'}</td>`
        + `<td class="num ${tone(h.pnl)}">${h.pnl > 0 ? '+' : ''}${inrf(h.pnl)}</td><td class="num b ${tone(h.ret)}">${spc(h.ret)}</td>`
        + `<td class="num ${emaC}">${h.ema == null ? '–' : sg(h.ema) + '%'}</td><td class="num ${hiC}">${h.hi == null ? '–' : sg(h.hi) + '%'}</td>`
        + `<td class="rk"><span class="rk3"><i>${rkh(h.r3)}</i><i>${rkh(h.r1)}</i><b class="${rC}">${h.off ? esc(s.text.left) : rk(h.rn)}</b></span></td></tr>`; }).join('');
    const F = s.foot;
    const L = s.text;
    const foot = `<tr class="tot"><th scope="row">${esc(L.holdings)}${F.left ? `<span class="ss">${F.left} ${esc(L.left_n)}</span>` : ''}</th><td></td><td></td><td></td><td></td><td></td><td class="num">${inrf(F.val)}</td><td class="num">${pc(F.w, 1)}</td>`
      + `<td class="num ${tone(F.day)}">${F.day == null ? '–' : sg(F.day) + '%'}<span class="ss">${F.dayr > 0 ? '+' : ''}${inrf(F.dayr)}</span></td><td class="num ${tone(F.pnl)}">${F.pnl > 0 ? '+' : ''}${inrf(F.pnl)}<span class="ss">${F.since_fill == null ? '–' : sg(F.since_fill) + '%'} ${esc(L.before)}</span></td>`
      + `<td></td><td class="num ${F.below_ema ? 'down' : ''}">${F.below_ema} ${esc(L.below)}</td><td class="num ${F.past_high ? 'down' : ''}">${F.past_high} ${esc(L.past_high)}</td><td class="${F.past_rank ? 'down' : ''}">${F.past_rank} ${esc(L.past_rank)}</td></tr>`;
    el.innerHTML = `<table class="ht"><thead><tr>${head}</tr></thead><tbody>${body}</tbody><tfoot>${foot}</tfoot></table>`;
    el.querySelectorAll('thead th').forEach(th => { const go = () => { const k = th.dataset.k; dir = k === key ? -dir : (['s', 'ind', 'rn', 'since'].includes(k) ? 1 : -1); key = k; draw(); };
      th.addEventListener('click', go); th.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } }); });
  };
  draw();
};

/* Every trade and every rebalance line: two views, filters, the rebalance bars (Portfolio, hidden until opened). */
R.history = (card, s) => {
  const vsw = $('.views', card), fsw = $('.filters', card), body = $('.hbody', card), bars = $('.hbars', card);
  let view = 'trades', filt = 'all', pane = null;
  const ds = v => v ? dlong(v) : '–';
  const sets = s.filters;
  vsw.innerHTML = s.views.map(([k, t, a], i) => `<button class="chip" type="button" data-v="${k}" aria-pressed="${i === 0}" aria-label="${esc(a)}">${esc(t)}</button>`).join('');
  const chipsFor = () => { fsw.innerHTML = sets[view].map(([k, t], i) => `<button class="chip" type="button" data-f="${k}" aria-pressed="${k === filt}">${t}</button>`).join(''); };
  const draw = () => {
    bars.hidden = view !== 'lines';
    if (view === 'lines' && !pane) { const el = $('.chart', bars);
      const go = () => { pane = barPane(el, {values: s.rebal.map(r => r[1]), height: 150, yfmt: v => fx(v, 0), xlab: i => s.rebal[i][0], xn: 12, valueLabels: v => String(v), padR: 30}); };
      REDRAW.push(go); go(); new ResizeObserver(go).observe(el);
      interact(bars, () => [pane], $('.readout', bars), k => ({date: 'Rebalance of ' + s.rebal[k][4], items: [
        {name: 'bought', v: String(s.rebal[k][1]), color: css('--up')}, {name: 'sold', v: String(s.rebal[k][2]), color: css('--down')}, {name: 'kept', v: String(s.rebal[k][3]), color: css('--muted')}]}), () => s.rebal.length - 1); }
    if (view === 'trades') {
      const r = s.trades.filter(x => filt === 'all' || (filt === 'open' ? x[14] === 'Open' : x[14] !== 'Open' && (filt === 'win' ? x[11] > 0 : !na(x[11]) && x[11] <= 0)));
      body.innerHTML = `<table class="lt"><thead><tr><th>Stock</th><th>Signal</th><th>Bought</th><th class="num">Price</th><th class="num" title="Its place among the qualified that day, as the book was struck (C-F5)">Rank when bought</th><th>Signal</th><th>Sold</th><th class="num">Price</th><th class="num">Return</th><th class="num">Days</th><th>Why it closed</th></tr></thead><tbody>`
        + r.map(x => `<tr><td><b>${esc(x[0])}</b></td><td>${ds(x[2])}</td><td>${ds(x[3])}</td><td class="num">${pxf(x[4])}</td><td class="num">${x[5] == null ? '–' : '#' + x[5]}</td><td>${x[14] === 'Open' ? '–' : ds(x[7])}</td><td>${x[14] === 'Open' ? 'Held' : ds(x[8])}</td><td class="num">${pxf(x[9])}</td><td class="num ${tone(x[11])}">${sg(x[11])}%</td><td class="num">${na(x[12]) ? '–' : x[12]}</td><td>${esc(x[13])}</td></tr>`).join('') + '</tbody></table>';
    } else {
      const r = s.lines.filter(x => filt === 'all' || x[1] === filt);
      const A = {BUY: ['Buy', 'up'], SELL: ['Sell', 'down'], HOLD: ['Hold', 'muted']};
      body.innerHTML = `<table class="lt"><thead><tr><th>Month</th><th>Action</th><th>Stock</th><th class="num">Price</th><th class="num">Weight</th><th>Why</th></tr></thead><tbody>`
        + r.map(x => `<tr><td>${esc(x[0])}</td><td class="${A[x[1]][1]}">${A[x[1]][0]}</td><td><b>${esc(x[2])}</b></td><td class="num">${pxf(x[3])}</td><td class="num">${x[4] == null ? '–' : fx(x[4], 1) + '%'}</td><td>${esc(x[5])}</td></tr>`).join('') + '</tbody></table>';
    }
  };
  vsw.addEventListener('click', e => { const b = e.target.closest('.chip'); if (!b) return; vsw.querySelectorAll('.chip').forEach(c => c.setAttribute('aria-pressed', c === b)); view = b.dataset.v; filt = 'all'; chipsFor(); draw(); });
  fsw.addEventListener('click', e => { const b = e.target.closest('.chip'); if (!b) return; fsw.querySelectorAll('.chip').forEach(c => c.setAttribute('aria-pressed', c === b)); filt = b.dataset.f; draw(); });
  chipsFor(); draw();
};

/* Lines on one axis, values in the heading over the pane (Breadth, 21 Nov 2026). spec: dates, series[{name, values,
   color: token name, dash}], yfmt "num" | "pct" | "pct1" (one decimal, a yield) | "pts" | "lead" (pts, whole on the axis), levels [{v, label, color}], range [lo, hi], years (the axis names years at even steps), height, chips [[label, sessions]]. */
R.lines = (card, s) => {
  const el = $('.chart', card), head = $('.ph', card);
  const fmt = {num: v => grp(v, 0), pct: v => pc(v, 0), pct1: v => pc(v, 1), pts: v => sg(v, 1), lead: v => sg(v, 0), growth: v => spc(v, 0)}[s.yfmt || 'num'];
  const show = {num: v => grp(v, 1), pct: v => pc(v, 0), pct1: v => pc(v, 1), pts: v => sg(v, 1), lead: v => sg(v, 1), growth: v => spc(v, 1)}[s.yfmt || 'num'];
  head.innerHTML = '<span class="d"></span>' + s.series.map((x, i) => `<span><i class="${x.dash ? 'dash' : ''}" style="color:${css('--' + x.color)}"></i>${esc(x.name)} <b data-v="${i}"></b></span>`).join('')
    + (s.bandKey ? `<span><i style="width:12px;height:10px;border:0;transform:none;align-self:center;background:${css('--rule')}"></i>${esc(s.bandKey)}</span>` : '');
  let from = 0, pane;
  const yr = Array.isArray(s.range) ? s.range : s.yrange;
  const draw = () => { const W = el.clientWidth, h = s.height || Math.round(Math.max(200, Math.min(320, W * 0.3)));
    pane = linePane(el, {dates: s.dates.slice(from), series: s.series.map(x => ({name: x.name, color: css('--' + x.color), values: x.values.slice(from), dash: x.dash ? '5 4' : '', width: x.width || 2})),
      height: h, padL: 44, padR: 8, yfmt: fmt, range: yr, ticks: 4, years: s.years,
      levels: (s.levels || []).map(l => ({v: l.v, label: l.label, color: css('--' + (l.color || 'muted'))})),
      bands: (s.bands || []).map(b => ({from: b.from, to: b.to, label: b.label, i: b.start ? s.dates.indexOf(b.start) - from : 0, fill: css('--' + (b.color || 'up-soft'))})),
      marks: (s.marks || []).map(m => ({i: s.dates.indexOf(m.date) - from, v: m.v, label: m.label, below: m.below}))}); };
  // A stated range (S193 H) sets the chips and the default; the older chips [[label, sessions]] open on the last.
  if (s.range && !Array.isArray(s.range)) from = rangeChips(card, s, () => s.dates, i => { from = i; draw(); el.dispatchEvent(new Event('blur')); });
  REDRAW.push(draw); draw(); new ResizeObserver(draw).observe(el);
  if (s.chips && !(s.range && !Array.isArray(s.range))) { const sw = $('.chips', card);
    sw.innerHTML = s.chips.map(([t, n], i) => `<button class="chip" type="button" data-range="${n}" aria-pressed="${i === s.chips.length - 1}">${esc(t)}</button>`).join('');
    chips(card, r => { from = r ? Math.max(0, s.dates.length - r) : 0; draw(); }); }
  interact(card, () => [pane], (r, i) => { const k = from + (i ?? (s.dates.length - 1 - from));
    $('.d', head).textContent = (i == null ? 'Latest · ' : '') + dlong(s.dates[k]);
    s.series.forEach((x, j) => { const v = x.values[k]; $(`[data-v="${j}"]`, head).textContent = v == null ? '–' : show(v); }); },
    k => ({date: dlong(s.dates[from + k]), items: []}), () => s.dates.length - 1 - from);
};

/* Rows of readings with a line bar (Indices, S170): a name and its note, the bar on one scale for
   every row, then the readings as numbers. spec: head [label...], rows [{name, sub, bar, ago, vals:[...], cls:[...]}],
   lo, hi, step, lines, unit (the bar's), dp. */
R.trows = (card, s) => {
  const nv = s.head.length;
  card.style.setProperty('--nv', nv);
  /* Six readings (Sectors' 1M, 3M and 12M leads, S219-4) fit a 412 px phone only in narrower columns. */
  card.style.setProperty('--vw', nv >= 6 ? '44px' : '52px'); card.style.setProperty('--vg', nv >= 6 ? '6px' : '12px');
  card.style.setProperty('--tn', Math.round((s.hi - s.lo) / s.step));
  if (s.beside) { card.classList.add('beside'); card.style.setProperty('--nw', s.beside + 'px'); }   // a column's width: a narrower name, closer lines and rows (S342)
  $('.tr-head', card).innerHTML = '<span>' + esc(s.label || '') + '</span><span>' + esc(s.barHead || '') + '</span>' + s.head.map(h => `<span class="num">${esc(h)}</span>`).join('');
  /* A row with `heading` is a group heading (Sectors, 21 Nov 2026: groups as heading rows, not colour alone);
     a row with `ref` is a reference row, ruled off from the rest. */
  const data = s.rows.filter(r => !r.heading);
  $('#rows', card).innerHTML = s.rows.map(r => r.heading ? `<div class="trgrp" role="presentation"><b>${esc(r.heading)}</b>${r.sub ? ` <span>${esc(r.sub)}</span>` : ''}</div>`
    : `<div class="trrow${r.ref ? ' ref' : ''}" role="listitem"><div class="nm"><b>${esc(r.name)}</b>${r.sub ? `<small>${esc(r.sub)}</small>` : ''}</div>`
    + track(r.bar, {lo: s.lo, hi: s.hi, step: s.step, ago: r.ago, lines: s.lines || []})
    + r.vals.map((v, j) => `<span class="num ${(r.cls || [])[j] || ''}">${esc(v)}</span>`).join('') + '</div>').join('');
  rowsInteract(card, '.trrow', j => { const r = data[j ?? 0];
    ro(card, j == null ? s.rest || 'Latest' : r.name, (r.read || []).map(x => ({v: x[0], name: x[1], cls: x[2] || ''}))); });
};

/* A style against its parent: the relative line (100 at launch) and how far it sits below its best,
   two panes, one crosshair, one chip per style (Indices, S170). */
R.rel = (card, s) => {
  const top = $('[data-pane="top"]', card), bot = $('[data-pane="bottom"]', card), sw = $('.chips', card);
  let k = 0, panes = [];
  sw.innerHTML = s.styles.map((x, i) => `<button class="chip" type="button" data-range="${i}" aria-pressed="${i === 0}">${esc(x.style)}</button>`).join('');
  const draw = () => { const x = s.styles[k], W = top.clientWidth, h = Math.round(Math.max(190, Math.min(300, W * 0.3)));
    panes = [linePane(top, {dates: x.dates, series: [{name: x.label, color: css('--ink'), values: x.rel, area: true, width: 1.8}],
               height: h, padL: 44, padR: 8, noX: true, yfmt: v => fx(v, 0), levels: [{v: 100, label: '', color: css('--muted')}]}),
             linePane(bot, {dates: x.dates, series: [{name: 'Below its best', color: css('--down'), values: x.dd, area: true, width: 1.4}],
               height: Math.round(h * 0.5), padL: 44, padR: 8, yfmt: v => fx(v, 0) + '%', areaBase: 0, ticks: 3})];
    markRange(card, s, x.dates, 0); };
  REDRAW.push(draw); draw(); new ResizeObserver(draw).observe(top);
  chips(card, i => { k = i; draw(); });
  interact(card, () => panes, $('.readout', card), i => { const x = s.styles[k]; return {date: dlong(x.dates[i]), items: [
    {name: x.label, color: css('--ink'), v: fx(x.rel[i], 1)},
    {name: 'below its best', color: css('--down'), v: spc(x.dd[i]), vcolor: x.dd[i] < 0 ? css('--down') : ''}]}; },
    () => s.styles[k].dates.length - 1);
};

/* A sector and its NSE index over a year, both 100 on the first shared session; one chip per sector
   (Sectors, 21 Nov 2026). spec: pairs [{short, ours_name, index, dates, ours, nse}], start, text {gap, latest, month_end}. */
R.pairs = (card, s) => {
  const el = $('.chart', card), head = $('.ph', card), sw = $('.chips', card), tb = $('.ptab', card), T = s.text || {};
  let k = s.start || 0, pane;
  sw.innerHTML = s.pairs.map((x, i) => `<button class="chip" type="button" data-range="${i}" aria-pressed="${i === k}">${esc(x.short)}</button>`).join('');
  const table = x => { const ends = x.dates.map((d, i) => [d, i]).filter(([d, i]) => i === x.dates.length - 1 || d.slice(0, 7) !== x.dates[i + 1].slice(0, 7));
    tb.innerHTML = `<table class="lt"><thead><tr><th>${esc(T.month_end || 'Month end')}</th><th class="num">${esc(x.ours_name)}</th><th class="num">${esc(x.index)}</th></tr></thead><tbody>`
      + ends.map(([d, i]) => `<tr><td>${dlong(d)}</td><td class="num">${fx(x.ours[i], 1)}</td><td class="num">${fx(x.nse[i], 1)}</td></tr>`).join('') + '</tbody></table>'; };
  const draw = () => { const x = s.pairs[k], W = el.clientWidth, h = Math.round(Math.max(200, Math.min(320, W * 0.3)));
    pane = linePane(el, {dates: x.dates, series: [{name: x.ours_name, color: css('--ink'), values: x.ours, area: true, width: 1.8},
      {name: x.index, color: css('--up'), values: x.nse, width: 1.6}], height: h, padL: 44, padR: 8, yfmt: v => fx(v, 0),
      levels: [{v: 100, label: '', color: css('--muted')}]}); table(x); markRange(card, s, x.dates, startAt(x.dates, s.range && s.range.default)); };
  REDRAW.push(draw); draw(); new ResizeObserver(draw).observe(el);
  sw.addEventListener('click', e => { const b = e.target.closest('.chip'); if (!b) return;
    sw.querySelectorAll('.chip').forEach(c => c.setAttribute('aria-pressed', c === b)); k = +b.dataset.range; draw(); el.dispatchEvent(new Event('blur')); });
  interact(card, () => [pane], (r, i) => { const x = s.pairs[k], j = Math.min(i ?? x.dates.length - 1, x.dates.length - 1);
    head.innerHTML = `<span class="d">${i == null ? esc(T.latest || 'Latest') + ' · ' : ''}${dlong(x.dates[j])}</span>`
      + `<span><i style="color:${css('--ink')}"></i>${esc(x.ours_name)} <b>${fx(x.ours[j], 1)}</b></span>`
      + `<span><i style="color:${css('--up')}"></i>${esc(x.index)} <b>${fx(x.nse[j], 1)}</b></span>`
      + `<span>${esc(T.gap || 'gap')} <b class="${dif(x.ours[j], x.nse[j]) < 0 ? 'down' : ''}">${sg(dif(x.ours[j], x.nse[j]))}</b></span>`; },
    () => ({date: '', items: []}), () => s.pairs[k].dates.length - 1);
};

/* The sector leadership map (kept, owner 21 Nov 2026): across, the lead over the 750 over the period; up, the share
   above the EMA; a hollow dot then, a filled dot now. The EMA and period switch inside the frame (no page rerun),
   a picker, values under the pointer, and the worked example for the picked sector, or the first ahead on narrow
   breadth, or the leader. spec: views {"<span>-<months>": rows}, spans, need {span: sessions an EMA needs}, periods,
   start, short {name: short}, text {...}. */
R.lmap = (card, s) => {
  const el = $('.chart', card), T = s.text, sh = n => (s.short || {})[n] || n;
  const esw = $('.ema', card), psw = $('.per', card), pick = $('.pick', card);
  let span = s.start[0], per = s.start[1], focus = '', hover = null, geo = null;
  esw.innerHTML = s.spans.map(n => `<button class="chip" type="button" data-v="${n}" aria-pressed="${n === span}">${n}${esc(T.ema)}</button>`).join('');
  psw.innerHTML = s.periods.map(n => `<button class="chip" type="button" data-v="${n}" aria-pressed="${n === per}">${n}M</button>`).join('');
  const rows = () => s.views[`${span}-${per}`] || [];
  const pts1 = v => sg(v) + ' ' + T.pts;
  const fillPick = () => { const v = pick.value; pick.innerHTML = `<option value="">${esc(T.all)}</option>` + rows().slice().sort((a, b) => sh(a.name).localeCompare(sh(b.name)))
      .map(r => `<option value="${esc(r.name)}">${esc(sh(r.name))}</option>`).join(''); pick.value = rows().some(r => r.name === v) ? v : ''; focus = pick.value; };
  const ends = () => { const R = rows(); return R.length ? [R.reduce((a, r) => r.x1 > a.x1 ? r : a), R.reduce((a, r) => r.x1 < a.x1 ? r : a)] : [null, null]; };
  const col = r => { const [lead, lag] = ends(); return r === lead ? css('--up') : r === lag ? css('--down') : css('--muted'); };
  const read = () => { const R = rows(), [lead] = ends(); const r = hover || R.find(q => q.name === focus) || lead; if (!r) return;
    $('.readout', card).innerHTML = `<span class="d">${hover ? '' : esc(T.latest) + ' · '}${esc(sh(r.name))} · ${r.stocks} ${esc(T.stocks)}</span>`
      + `<span class="ro"><span>${esc(r.then)}</span><b>${pts1(r.x0)}</b><span>${rnd(r.y0)}% ${esc(T.above)}</span></span>`
      + `<span class="ro"><span>${esc(r.now)}</span><b class="${tone(r.x1)}">${pts1(r.x1)}</b><span>${rnd(r.y1)}% ${esc(T.above)}</span></span>`; };
  const example = () => { const R = rows(); if (!R.length) { $('.mex', card).innerHTML = ''; return; }
    const [lead] = ends(), narrow = R.filter(r => r.x1 > 0 && r.y1 < 50);
    const ex = R.find(r => r.name === focus) || narrow[0] || lead, n = ex.stocks, per1 = per === 1 ? T.month : `${per} ${T.months}`;
    const dx = ex.x1 - ex.x0, dy = ex.y1 - ex.y0, flat = Math.abs(dy) < 0.5, side = ex.x1 >= 0 ? T.right_of : T.left_of, half = ex.y1 >= 50 ? T.above_w : T.below_w;
    // "Same share" when breadth did not move (found for the Sectors build, 21 Nov 2026: it read "more of its stocks").
    const reading = flat ? (dx >= 0 ? T.r_flat_up : T.r_flat_down) : dx >= 0 && dy >= 0 ? T.r_ru : dx >= 0 ? T.r_rd : dy >= 0 ? T.r_lu : T.r_ld;
    const lifts = ex.leaders.map(([sym, v]) => `${esc(sym)} ${sg(v)}%, ${T.adds} ${sg(v / n, 2)} ${T.pts}`).join('; ');
    $('.mex', card).innerHTML = `<p class="mh">${esc(T.how)}: ${esc(sh(ex.name))}</p>`
      + `<p><b>${esc(T.q_across.replace('{p}', per1))}</b> ${esc(T.a_across.replace('{n}', n).replace('{name}', sh(ex.name)).replace('{then}', ex.then).replace('{now}', ex.now))} <b>${sg(ex.ret)}%</b>. ${esc(T.a_market)} <b>${sg(ex.bench)}%</b>. ${esc(T.a_diff)} <b>${pts1(ex.x1)}</b>, ${esc(side)}. ${esc(T.a_hollow)} ${pts1(ex.x0)}.</p>`
      + `<p><b>${esc(T.q_up)}</b> ${esc(T.a_up.replace('{span}', span))} ${ex.a1} / ${ex.o1} = <b>${rnd(ex.y1)}%</b>; ${esc(T.ago_word)} ${ex.a0} / ${ex.o0} = ${rnd(ex.y0)}%. ${esc(T.a_up2.replace('{need}', s.need[span]))}</p>`
      + `<p><b>${esc(T.q_lift)}</b> ${esc(T.a_lift.replace('{n}', n))} ${lifts}.</p>`
      + `<p><b>${esc(T.q_line)}</b> ${esc(T.a_line)} ${fx(Math.abs(dx), 1)} ${T.pts} ${dx >= 0 ? T.right : T.left}, ${flat ? T.no_move : fx(Math.abs(dy), 0) + ' ' + T.pts + ' ' + (dy >= 0 ? T.up : T.down)}: ${esc(reading)} ${esc(T.today.replace('{side}', side).replace('{half}', half))} ${esc(T.four)}</p>`;
    const fell = R.filter(r => rnd(r.y1) < rnd(r.y0)).length;
    $('.mcap', card).textContent = `${R[0].then} → ${R[0].now}: ${T.fell.replace('{n}', fell === 0 ? 'none' : fell).replace('{of}', R.length)}`
      + (narrow.length ? ` ${T.narrow.replace('{span}', span)} ${narrow.map(r => sh(r.name)).join(', ')}.` : '');
    $('.mtab', card).innerHTML = `<table class="lt"><thead><tr><th>${esc(T.sector)}</th><th class="num">${esc(T.lead)} ${esc(R[0].then)}</th><th class="num">${esc(T.lead)} ${esc(R[0].now)}</th><th class="num">${esc(T.share)} ${esc(R[0].then)}</th><th class="num">${esc(T.share)} ${esc(R[0].now)}</th></tr></thead><tbody>`
      + R.slice().sort((a, b) => b.x1 - a.x1).map(r => `<tr><td>${esc(sh(r.name))}</td><td class="num">${sg(r.x0)}</td><td class="num ${tone(r.x1)}">${sg(r.x1)}</td><td class="num">${rnd(r.y0)}%</td><td class="num">${rnd(r.y1)}%</td></tr>`).join('') + '</tbody></table>'; };
  const draw = () => { const R = rows(), W = Math.max(280, el.clientWidth), phone = W < 560, H = Math.min(520, Math.max(300, Math.round(W * (phone ? 0.95 : 0.5))));
    const L = 40, Rp = phone ? 8 : 16, Tp = 12, B = 30;
    el.querySelector('svg')?.remove(); const svg = mk('svg', {viewBox: `0 0 ${W} ${H}`, height: H, 'aria-hidden': 'true'}); el.prepend(svg);
    if (!R.length) return;
    const lim = Math.ceil(Math.max(2, ...R.flatMap(r => [Math.abs(r.x0), Math.abs(r.x1)])) / 2) * 2 + 1;
    const X = v => L + (W - L - Rp) * (v + lim) / (2 * lim), Y = v => Tp + (H - Tp - B) * (100 - v) / 100;
    for (let v = 0; v <= 100; v += 25) { mk('line', {x1: L, x2: W - Rp, y1: Y(v), y2: Y(v), stroke: css(v === 50 ? '--rule' : '--rule-soft'), 'stroke-width': v === 50 ? 1.2 : 1}, svg);
      mk('text', {x: L - 6, y: Y(v) + 4, 'text-anchor': 'end'}, svg).textContent = v + '%'; }
    const st = lim > 12 ? 5 : lim > 6 ? 4 : 2;
    for (let v = -Math.floor(lim / st) * st; v <= lim; v += st) { mk('line', {x1: X(v), x2: X(v), y1: Tp, y2: H - B, stroke: v === 0 ? css('--ink') : css('--rule-soft'), 'stroke-width': v === 0 ? 1.2 : 1, opacity: v === 0 ? .6 : 1}, svg);
      mk('text', {x: X(v), y: H - B + 14, 'text-anchor': 'middle'}, svg).textContent = v === 0 ? '0' : sg(v, 0); }
    mk('text', {x: W - Rp, y: H - 2, 'text-anchor': 'end'}, svg).textContent = T.x_axis;
    mk('text', {x: L + 4, y: Tp + 10}, svg).textContent = T.y_axis.replace('{span}', span);
    const [lead, lag] = ends(), on = r => !focus || r.name === focus;
    const order = R.slice().sort((a, b) => (a === lead || a === lag || a.name === focus) - (b === lead || b === lag || b.name === focus));
    for (const r of order) { const c = col(r), g = mk('g', {opacity: on(r) ? 1 : .22}, svg);
      mk('line', {x1: X(r.x0), y1: Y(r.y0), x2: X(r.x1), y2: Y(r.y1), stroke: c, 'stroke-width': 1.4}, g);
      mk('circle', {cx: X(r.x0), cy: Y(r.y0), r: 3.5, fill: css('--bg'), stroke: c, 'stroke-width': 1.4}, g);
      mk('circle', {cx: X(r.x1), cy: Y(r.y1), r: 4.5, fill: c}, g); }
    // Labels beside the filled dot, reading leftward near the right edge, nudged apart; on a phone only the leader,
    // the laggard, the picked and the touched sector are named (PAGE_DESIGN 8: labels that do not fit are named on tap).
    const placed = [];
    for (const r of R.filter(r => on(r) && (!phone || r === lead || r === lag || r.name === focus || (hover && hover.name === r.name))).sort((a, b) => Y(a.y1) - Y(b.y1))) {
      const left = X(r.x1) > W - 110, tx = X(r.x1) + (left ? -8 : 8); let ty = Y(r.y1) + 4;
      for (const q of placed) if (Math.abs(q.ty - ty) < 13 && Math.abs(q.tx - tx) < 110) ty = q.ty + 13;
      placed.push({tx, ty});
      const t = mk('text', {x: tx, y: ty, 'text-anchor': left ? 'end' : 'start', class: 'lbl-end'}, svg); t.textContent = sh(r.name);
      t.setAttribute('style', `fill:${r === lead || r === lag ? col(r) : css('--text2')}`); }
    if (hover) mk('circle', {cx: X(hover.x1), cy: Y(hover.y1), r: 8, fill: 'none', stroke: css('--ink'), 'stroke-width': 1.2}, svg);
    geo = {X, Y, W}; read(); };
  const near = e => { if (!geo) return; const b = el.getBoundingClientRect(), k = geo.W / b.width, px = (e.clientX - b.left) * k, py = (e.clientY - b.top) * k;
    let best = null, d = 1e12; for (const r of rows()) { const dd = (geo.X(r.x1) - px) ** 2 + (geo.Y(r.y1) - py) ** 2; if (dd < d) { d = dd; best = r; } }
    hover = best; draw(); };
  el.addEventListener('pointermove', near); el.addEventListener('pointerdown', near);
  el.addEventListener('pointerleave', e => { if (e.pointerType !== 'touch') { hover = null; draw(); } });
  // A click (or tap, or Enter) on a sector picks it out and fades the rest; a second click on it shows all again, as the
  // map did before the 22 Nov rebuild (S229; owner, 25 Nov 2026). The picker follows, so the two never disagree.
  const toggle = r => { if (!r) return; focus = focus === r.name ? '' : r.name; pick.value = focus; draw(); example(); };
  // pointerdown redraws the svg, so the pressed node is gone by the release: a mouse then sends pointerup but no click,
  // a touch sends click but no pointerup (checked live, 25 Nov 2026). Both are heard; the second within 500 ms is not.
  let downAt = null, done = 0;
  const pickAt = e => { if (Date.now() - done < 500) return; done = Date.now(); near(e); toggle(hover); };
  el.addEventListener('pointerdown', e => { downAt = [e.clientX, e.clientY]; });
  el.addEventListener('pointerup', e => { if (!downAt || Math.hypot(e.clientX - downAt[0], e.clientY - downAt[1]) > 10) return;
    downAt = null; pickAt(e); });
  el.addEventListener('click', pickAt);
  el.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); toggle(hover || ends()[0]); return; }
    if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight') return; e.preventDefault();
    const srt = rows().slice().sort((a, b) => a.x1 - b.x1), i = srt.indexOf(hover || ends()[0]);
    hover = srt[Math.max(0, Math.min(srt.length - 1, i + (e.key === 'ArrowLeft' ? -1 : 1)))]; draw(); });
  const sw = (box, set) => box.addEventListener('click', e => { const b = e.target.closest('.chip'); if (!b) return;
    box.querySelectorAll('.chip').forEach(c => c.setAttribute('aria-pressed', c === b)); set(+b.dataset.v); hover = null; fillPick(); draw(); example(); });
  sw(esw, v => { span = v; }); sw(psw, v => { per = v; });
  pick.addEventListener('change', () => { focus = pick.value; hover = null; draw(); example(); });
  fillPick(); REDRAW.push(draw); draw(); example(); new ResizeObserver(draw).observe(el);
};

/* A sortable table with a line-bar column (Sectors' "Inside each sector", 21 Nov 2026). spec: cols [{k, label, num,
   bar}], rows [{name, sub, ref, v: {k: value}, t: {k: text}, c: {k: class}}], sort, bar {lo, hi, step, lines, ago}.
   The reference row stays first; a heading sorts on a click, Enter or Space. */
R.stable = (card, s) => {
  const el = $('.stab', card), B = s.bar || {};
  let key = s.sort, dir = -1;
  const draw = () => {
    const ref = s.rows.filter(r => r.ref), rest = s.rows.filter(r => !r.ref).sort((a, b) => {
      const va = key === 'name' ? a.name : a.v[key], vb = key === 'name' ? b.name : b.v[key];
      if (va == null) return 1; if (vb == null) return -1;
      return (typeof va === 'string' ? va.localeCompare(vb) : va - vb) * dir; });
    const head = s.cols.map(c => `<th scope="col" data-k="${c.k}" tabindex="0" class="${c.num ? 'num' : ''}" aria-sort="${c.k === key ? (dir < 0 ? 'descending' : 'ascending') : 'none'}">${esc(c.label)}</th>`).join('');
    const cell = (r, c) => { if (c.k === 'name') return `<th scope="row">${esc(r.name)}${r.sub ? `<span class="ss">${esc(r.sub)}</span>` : ''}</th>`;
      const t = (r.t || {})[c.k] ?? (r.v[c.k] == null ? '–' : String(r.v[c.k])), cls = (r.c || {})[c.k] || '';
      if (c.bar) return `<td class="bar"><div class="bw">${track(r.v[c.k], {lo: B.lo, hi: B.hi, step: B.step, lines: B.lines || [], ago: r.v[B.ago]})}<span class="num ${cls}">${esc(t)}</span></div></td>`;
      return `<td class="${c.num ? 'num ' : ''}${cls}">${esc(t)}</td>`; };
    const row = r => `<tr${r.ref ? ' class="ref"' : ''}>${s.cols.map(c => cell(r, c)).join('')}</tr>`;
    el.innerHTML = `<table class="ht st"><thead><tr>${head}</tr></thead><tbody>${ref.map(row).join('')}${rest.map(row).join('')}</tbody></table>`;
    el.querySelectorAll('thead th').forEach(th => { const go = () => { const k = th.dataset.k; dir = k === key ? -dir : (k === 'name' ? 1 : -1); key = k; draw(); };
      th.addEventListener('click', go); th.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } }); });
  };
  draw();
};

/* Backtest (S174): ₹100 on a log scale, the rule and the indices, and how far each sits below its own
   peak: two panes, one crosshair, the values in each pane's heading. spec: dates, series[{key, name, color
   (token), values, dd, dash, width}], ticks [100, 200, 500 ...]. A series with no value yet reads "–".
   `pane`: "growth" or "falls" draws that one alone (S342: the growth beside the headline, the falls beside their
   table), `height` its height, `marks` [{date, v, label}] the falls it names. */
R.btgrowth = (card, s) => {
  const one = s.pane, top = $('[data-pane="top"]', card), bot = $('[data-pane="bottom"]', card);
  const h1 = $('.ph.p1', card), h2 = $('.ph.p2', card), L = v => v == null ? null : Math.log10(v);
  const key = x => `<i class="${x.dash ? 'dash' : ''}" style="color:${css('--' + x.color)}"></i>`;
  h1.innerHTML = '<span class="d"></span>' + s.series.map((x, i) => `<span>${key(x)}${esc(x.name)} <b data-v="g${i}"></b></span>`).join('');
  h2.innerHTML = (one === 'falls' ? '<span class="d"></span>' : '<b>' + esc(s.ddHead || 'Below its peak') + '</b>')
    + s.series.map((x, i) => `<span>${one === 'falls' && i === 0 ? '<i style="color:' + css('--down') + '"></i>' : key(x)}${esc(x.short || x.name)} <b data-v="d${i}"></b></span>`).join('');
  if (one === 'growth') { h2.remove(); bot.remove(); }
  if (one === 'falls') { h1.remove(); top.remove(); bot.tabIndex = 0; bot.setAttribute('aria-label', top.getAttribute('aria-label')); h2.setAttribute('aria-live', 'polite'); }
  let panes = [];
  const draw = () => { const W = (one === 'falls' ? bot : top).clientWidth, h = s.height && W > 480 ? s.height : Math.round(Math.max(200, Math.min(360, W * 0.33)));
    const all = s.series.flatMap(x => x.values.filter(v => v != null)); panes = [];
    if (one !== 'falls') panes.push(linePane(top, {dates: s.dates, series: s.series.map((x, i) => ({name: x.name, color: css('--' + x.color), values: x.values.map(L),
        area: i === 0, width: x.width || (i === 0 ? 2.2 : 1.6), dash: x.dash ? '5 4' : ''})),
        height: h, padL: Math.max(...all) >= 9e4 ? 62 : 48, padR: 8, noX: one !== 'growth', years: true, yfmt: v => grp(Math.pow(10, v), 0),
        tickVals: (s.ticks || []).map(L), areaBase: L(Math.min(...all) * 0.95),
        range: one === 'growth' ? [L(Math.min(...all) * 0.95), L(Math.max(...all) * 1.1)] : null}));
    if (one !== 'growth') { const low = Math.min(0, ...s.series.flatMap(x => x.dd.filter(v => v != null)), ...(s.marks || []).map(m => m.v));
      panes.push(linePane(bot, {dates: s.dates, series: s.series.map((x, i) => ({name: x.name, color: css(i === 0 ? '--down' : '--' + x.color), values: x.dd,
        area: i === 0, width: i === 0 ? 1.6 : 1.3, dash: x.dash ? '4 3' : ''})),
        height: one === 'falls' ? h : Math.round(h * 0.45), padL: one ? 48 : Math.max(...all) >= 9e4 ? 62 : 48, padR: 8, yfmt: v => fx(v, 0) + '%', areaBase: 0, ticks: one === 'falls' ? 4 : 3, years: true,
        range: one === 'falls' ? [low * 1.2, 0] : null,
        marks: (s.marks || []).map(m => ({i: s.dates.indexOf(m.date), v: m.v, label: W < 480 ? m.label.split(',')[0] : m.label, below: true}))})); } };
  markRange(card, s, s.dates, 0);
  REDRAW.push(draw); draw(); new ResizeObserver(draw).observe(one === 'falls' ? bot : top);
  const put = (k, v, c) => { const b = $(`[data-v="${k}"]`, card); if (b) { b.textContent = v; b.className = c || ''; } };
  interact(card, () => panes, (r, i) => { const k = i ?? s.dates.length - 1;
    $('.ph .d', card).textContent = (i == null ? 'Latest · ' : '') + r.date;
    s.series.forEach((x, j) => { const v = x.values[k], d = x.dd[k];
      put('g' + j, v == null ? '–' : '₹' + pxf(v));
      put('d' + j, d == null ? '–' : sg(d) + '%', d != null && d < 0 && j === 0 ? 'down' : ''); }); },
    k => ({date: dlong(s.dates[k]), items: []}), () => s.dates.length - 1);
};

/* How many trades ended at each return (S342): one bar a step, close together, the losses and the gains in the two
   colours, the last step holding everything past it; named lines at the median and the mean. spec: lo, step, counts,
   more (the last bar's reading), marks [{v, label}], unit, total, rest. */
R.hist = (card, s) => {
  const el = $('.chart', card), n = s.counts.length, H = s.height || 240, padL = 34, padR = 8, padT = 44, padB = 24;
  const at = i => s.lo + i * s.step, name = i => i === n - 1 && s.more ? s.more : `${sg(at(i), 0)}% to ${sg(at(i + 1), 0)}%`;
  let geo = null;
  const draw = () => { const W = Math.max(280, el.clientWidth), hi = Math.max(1, ...s.counts), w = (W - padL - padR) / n;
    const X = v => padL + (v - s.lo) / s.step * w, Y = c => padT + (H - padT - padB) * (1 - c / hi);
    el.querySelector('svg')?.remove(); const svg = mk('svg', {viewBox: `0 0 ${W} ${H}`, height: H, 'aria-hidden': 'true'}); el.prepend(svg);
    for (const t of niceTicks(0, hi, 3)) { mk('line', {x1: padL, x2: W - padR, y1: Y(t), y2: Y(t), stroke: css('--rule-soft'), 'stroke-width': 1}, svg);
      mk('text', {x: padL - 6, y: Y(t) + 4, 'text-anchor': 'end'}, svg).textContent = grp(t); }
    const bars = s.counts.map((c, i) => mk('rect', {x: padL + i * w + Math.min(1, w * .12), width: Math.max(1, w - Math.min(2, w * .24)), y: Y(c), height: Math.max(0, H - padB - Y(c)),
      fill: css(at(i) < 0 ? '--down' : '--up')}, svg));
    mk('line', {x1: padL, x2: W - padR, y1: H - padB, y2: H - padB, stroke: css('--ink'), 'stroke-width': 1, opacity: .5}, svg);
    const every = W < 480 ? 100 : 50;
    for (let v = Math.ceil(s.lo / every) * every; v < at(n); v += every) mk('text', {x: X(v), y: H - 6, 'text-anchor': 'middle'}, svg).textContent = (v ? sg(v, 0) : '0') + '%';
    (s.marks || []).forEach((m, k) => { const y = padT - 30 + k * 16;
      mk('line', {x1: X(m.v), x2: X(m.v), y1: y + 4, y2: H - padB, stroke: css('--ink'), 'stroke-width': 1.2, 'stroke-dasharray': k ? '3 3' : ''}, svg);
      mk('text', {x: X(m.v) + 5, y: y + 8, class: 'lbl-mark'}, svg).textContent = m.label; });
    geo = {n, W, show(i) { bars.forEach((b, k) => b.setAttribute('opacity', i == null || k === i ? 1 : .3)); },
      index(px) { return Math.max(0, Math.min(n - 1, Math.floor((px - padL) / w))); }}; };
  REDRAW.push(draw); draw(); new ResizeObserver(draw).observe(el);
  interact(card, () => [geo], (r, i) => { $('.readout', card).innerHTML = `<span class="d">${esc(i == null ? s.rest : name(i))}</span>`
      + (i == null ? '' : `<span class="ro"><b>${grp(s.counts[i])}</b><span>${esc(s.unit)}</span></span><span class="ro"><b>${pc(s.counts[i] / s.total * 100)}</b><span>${esc(s.share)}</span></span>`); },
    i => ({date: '', items: []}), () => 0);
};

/* A link from another page to a section of this one (Sectors' "Size, and where momentum works →" to the
   Dashboard's #s-size; S193 K, F2). Streamlit draws a page after the browser has tried the #, so the page
   opened at the top. The first chart frame on the page scrolls the host to the section once it exists, and
   keeps it there while the blocks above it are still sizing, until the reader scrolls, taps or types. */
(function(){ try { const host = window.parent; if (host === window || host.__dcHash) return;
  const id = decodeURIComponent((host.location.hash || '').slice(1)); host.__dcHash = true; if (!id) return;
  let moved = false; ['wheel', 'touchstart', 'keydown', 'pointerdown'].forEach(t => host.addEventListener(t, () => { moved = true; }, {once: true, passive: true}));
  const t0 = Date.now(); let found = 0;
  const go = () => { if (moved) return; const el = host.document.getElementById(id);
    if (el) { if (!el.style.scrollMarginTop) el.style.scrollMarginTop = '88px';   // the kicker over the heading stays in view
      el.scrollIntoView({block: 'start'}); found = found || Date.now(); }
    if (Date.now() - t0 < 60000 && (!found || Date.now() - found < 4000)) setTimeout(go, 250); };
  go(); } catch (e) { /* a frame of another origin: nothing to do */ } })();

window.DashCharts = {render(kind, spec) { R[kind](document.getElementById('c'), spec); }};

})();
