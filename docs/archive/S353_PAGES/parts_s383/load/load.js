/* S383: Load.start(page, what) / Load.ready() / Load.failed(date or null). ?load=1..4 shows one moment; &last=none; ?load=play runs through. */
(()=>{const H=document.documentElement,q=new URLSearchParams(location.search),mode=q.get('load');if(!mode)return;
const PAGE=window.LD_PAGE||{name:'Page',what:'Reading the prices.'},mk=(t,id)=>{const e=document.createElement(t);e.id=id;return e};
const say=mk('p','ld-say'),line=mk('div','ld-line'),ghost=mk('div','ld-ghost');say.setAttribute('role','status');ghost.setAttribute('aria-hidden','true');line.hidden=true;document.body.append(ghost,line,say);
const main=document.querySelector('main');let on=false,timers=[];
const seen=e=>e.checkVisibility?e.checkVisibility({opacityProperty:true,visibilityProperty:true}):e.offsetParent!==null;
function shape(){const held=H.classList.contains('ld');H.classList.remove('ld');const out=[],W=H.clientWidth,limit=innerHeight*2.5;
 const add=(r,c,box)=>{const x=Math.max(0,r.left),w=Math.min(W,r.right)-x,y=r.top+scrollY;if(w<3||r.height<3||y>limit)return;out.push([x,y,w,r.height,c,box])};
 for(const e of main.querySelectorAll('*')){if(e.closest('.kick,.vh,[popover]')||!seen(e))continue;const s=getComputedStyle(e),r=e.getBoundingClientRect();
  if(e.ownerSVGElement)continue;
  if(/^(svg|img|canvas)$/i.test(e.tagName)){if(r.width>24&&r.height>24)add(r,s.color,1);else add(r,s.color,0);continue}
  if(/^(BUTTON|INPUT|SELECT)$/.test(e.tagName)||(r.height<innerHeight*.3&&(parseFloat(s.borderTopWidth)>0&&parseFloat(s.borderLeftWidth)>0||s.backgroundColor!=='rgba(0, 0, 0, 0)')))add(r,s.color,1);
  for(const n of e.childNodes){if(n.nodeType!==3||!n.textContent.trim())continue;const g=document.createRange();g.selectNodeContents(n);for(const t of g.getClientRects()){const h=t.height*.6;add({left:t.left,right:t.right,top:t.top+(t.height-h)/2,height:h},s.color,0)}}}
 if(held)H.classList.add('ld');return out}
function draw(){if(!on)return;ghost.innerHTML=shape().map(([x,y,w,h,c,b])=>`<i${b?' class="box"':''} style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;color:${c}"></i>`).join('')}
function start(){on=true;H.classList.add('ld');main.setAttribute('aria-busy','true');draw();setTimeout(()=>say.textContent=`Loading ${PAGE.name}`,50)}
function ready(){timers.forEach(clearTimeout);on=false;H.classList.remove('ld','ld-none');main.removeAttribute('aria-busy');ghost.innerHTML='';line.hidden=true;setTimeout(()=>say.textContent='Ready',50)}
function tell(text,again,bad){line.className=bad?'bad':'';line.innerHTML=`<p>${text}</p>${again?'<button type="button">Load again</button>':''}`;line.hidden=false;const b=line.querySelector('button');if(b)b.onclick=()=>{location.search='?load=play'}}
const reading=()=>tell(PAGE.what),long=()=>tell('This is taking longer than usual. The first visit after a quiet spell can take about 30 seconds.',true);
/* date: the last good figures stay, under their date; null: there are none */
function failed(date){timers.forEach(clearTimeout);say.textContent='';if(date){ready();timers=[];tell(`<b>Prices could not be read just now.</b> These are the last good figures, of ${date}.`,true,true)}
 else{on=false;ghost.innerHTML='';H.classList.add('ld','ld-none');main.removeAttribute('aria-busy');tell('<b>Prices could not be loaded just now</b>, so no figures can be shown. Nothing saved is lost; load again in a minute.',true,true)}
 line.setAttribute('role','alert')}
window.Load={start,ready,failed,shape};
const last=document.querySelector('.asof b'),date=last&&last.textContent.trim();
start();document.fonts.ready.then(draw);addEventListener('resize',draw);addEventListener('load',()=>setTimeout(draw,200));
if(mode==='2')reading();else if(mode==='3')long();else if(mode==='4')setTimeout(()=>failed(q.get('last')==='none'?null:date),0);
else if(mode==='play')timers=[setTimeout(reading,900),setTimeout(ready,1900)];
else if(mode==='live')timers=[setTimeout(reading,4000),setTimeout(long,15000)]})();
