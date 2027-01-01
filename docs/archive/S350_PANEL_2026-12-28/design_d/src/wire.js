/* ================= wire up ================= */
let cur='total_market',V=null,dayId='today';
function render(){
  const L=LISTS[cur];V=look(dayId,cur);
  put('real',`<b>Example day.</b> From here down, every figure is the real one of ${day(D.as_of,{y:1})}.`);put('real2',`<b>Example day.</b> The market below is the real one of ${day(D.as_of,{y:1})}, not the example.`);
  hero(V,cur,L);if(V.none)return;
  /* the two ways on open the list being read; the young lists have no picture of moves and no table of months there: they open at the top part */
  $('#to-actions').href='../fin_actions/actions.html'+(LQ[cur]?`?list=${LQ[cur]}#tonight`:'#moves');$('#to-portfolio').href='../fin_portfolio/portfolio.html'+(LQ[cur]?`?list=${LQ[cur]}#result`:'#months');results(V,cur,L);know(cur);steps(V,cur,L);next(V,cur,L);beads(V,cur,L);rows(cur,L);dates(V,cur);back(cur,L);leaders(cur,L);market(V,cur,L);fall(V,cur,L);longRun(V,cur,L);ages(V);
}
const P0=new URLSearchParams(location.search);
let saved=store.get('list');if(LISTS[P0.get('list')])saved=P0.get('list');
if(LISTS[saved]){cur=saved;$(`input[name=list][value=${saved}]`).checked=true}
if(VIEWS[P0.get('day')])dayId=P0.get('day');
if(P0.get('strip')==='0'){$('#pv').remove();if(!P0.get('day'))dayId='clock'}else $('#pv-day').value=dayId;
/* the site's own pages: links that lead nowhere in this preview, and say so */
$('#menu').innerHTML=['Dashboard','Actions','Screener','Portfolio','Market','Indices','Sectors','Watchlist','Backtest','Data','Guide'].map((p,i)=>`<li><a href="#${p.toLowerCase()}-page" ${i?`data-page="${p}"`:'aria-current="page"'}>${p}</a></li>`).join('');
let soonT;document.addEventListener('click',e=>{const a=e.target.closest('a[data-page],.menu a');if(!a)return;e.preventDefault();const m=$('#menu');if(m.hasAttribute('popover')&&m.matches(':popover-open'))m.hidePopover();
  if(!a.dataset.page){$('#today').scrollIntoView();return}const s=$('#soon');s.textContent=`${a.dataset.page} opens on the finished site.`;s.classList.add('on');clearTimeout(soonT);soonT=setTimeout(()=>s.classList.remove('on'),3200)});
/* one navigation list: in a row where it fits, behind a button where it does not */
const menu=$('#menu'),site=$('#site'),hdr=$('#bar');let hw=0;
function fit(){const W=hdr.clientWidth;if(W===hw)return;hw=W;menu.removeAttribute('popover');hdr.classList.add('is-wide');const ok=menu.scrollWidth<=menu.clientWidth+1;hdr.classList.toggle('is-wide',ok);if(!ok)menu.setAttribute('popover','auto');
  /* the part of the header that scrolls away; what is left is the choice of list */
  document.documentElement.style.setProperty('--navh',(ok||phone.matches?site.offsetHeight:0)+'px')}
/* what is folded on the phone stands open on a larger screen; there its heading replaces the line to tap */
const folds=$$('details.rest,details.look'),wideNow=()=>{const w=!phone.matches;folds.forEach(d=>{d.open=w;const s=$('summary',d);w?s.setAttribute('tabindex','-1'):s.removeAttribute('tabindex')});
  /* one heading, two places: above the fall on the phone, under it on the computer */
  $(w?'#slot-wide':'#slot-phone').append($('#fall-words'))};
wideNow();render();fit();new ResizeObserver(fit).observe(hdr);document.fonts.ready.then(()=>{hw=0;fit()});
/* nothing moves under a finger: what stands in the middle of the screen stays there when a list, a question or an order changes */
let quiet=0;
const still=fn=>{const mid=innerHeight*.45;let a=null,d0=1e9;if(scrollY>40)$$('figure.viz,.fall,#res,#know,#rows,#c-usual,#c-ways,.part>h2,.part>.one,.hero>div').forEach(e=>{const r=e.getBoundingClientRect();if(r.height<2)return;const d=r.top<=mid&&r.bottom>=mid?0:Math.min(Math.abs(r.top-mid),Math.abs(r.bottom-mid));if(d<d0){d0=d;a=e}});
  const t=a?.getBoundingClientRect().top;fn();if(!a)return;const n=a.getBoundingClientRect();if(n.height>1&&Math.abs(n.top-t)>.5){quiet=performance.now()+300;scrollBy({top:n.top-t,behavior:'instant'})}};
const change=(fn,say)=>{const run=()=>{still(fn);$('#say').textContent=say};if(document.startViewTransition&&!calm.matches){const t=document.startViewTransition(run);[t.ready,t.finished].forEach(q=>q.catch(()=>{}))}else run()};
$$('input[name=list]').forEach(i=>i.addEventListener('change',()=>{cur=i.value;store.set('list',cur);beadAt=null;change(render,`Now showing the ${LISTS[cur].mid||LISTS[cur].name} list`)}));
$('#pv-day')?.addEventListener('change',e=>{dayId=e.target.value;change(render,'Preview changed')});
$$('input[name=ask]').forEach(i=>i.addEventListener('change',()=>{ask=i.value;beads(V,cur,LISTS[cur],true)}));
$$('input[name=order]').forEach(i=>i.addEventListener('change',()=>{order=i.value;rows(cur,LISTS[cur],true);$('#say').textContent=order==='room'?'Rows in order of least room':'Rows in order of the change this month'}));
$('#all20').addEventListener('click',e=>{all20=!all20;const b=e.currentTarget,t=b.getBoundingClientRect().top,row1=()=>$('#rows .row[data-s]').getBoundingClientRect().top,r0=row1();if(!all20&&order!=='room'){order='room';$('input[name=order][value=room]').checked=true}rows(cur,LISTS[cur]);/* opened, the choice of order appears above the rows: the rows stay where they were. Shut, the button does */quiet=performance.now()+300;scrollBy({top:all20?row1()-r0:b.getBoundingClientRect().top-t,behavior:'instant'})});
phone.addEventListener('change',()=>{wideNow();render()});
document.addEventListener('click',e=>{const a=e.target.closest('a[href="#ages"]');if(a)$('#ages').open=true});
addEventListener('beforeprint',()=>folds.forEach(d=>d.open=true));
/* phone: the choice of list leaves with the page and comes back, as a slim bar, as soon as the reader scrolls up */
let lastY=scrollY,ran=0;addEventListener('scroll',()=>{const y=scrollY,d=y-lastY;if(performance.now()<quiet){lastY=y;return}ran=d*ran<0?d:ran+d;lastY=y;if(y<hdr.offsetHeight)hdr.classList.remove('away');else if(ran>6)hdr.classList.add('away');else if(ran<-6)hdr.classList.remove('away')},{passive:true});
const links=$$('.stops a'),spots=[['today','#today'],['list','#list'],['market','#market'],['market','.deep']];
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting)links.forEach(a=>{const on=a.hash==='#'+e.target.dataset.stop;on?a.setAttribute('aria-current','true'):a.removeAttribute('aria-current')})}),{rootMargin:'-45% 0px -54% 0px'});
spots.forEach(([id,s])=>{const e=$(s);e.dataset.stop=id;io.observe(e)});
/* the tabs and the slim bar take the colour of the part they lie on */
const parts=[...$$('.zone'),$('.foot')].filter(Boolean),tone=e=>e.matches('.deep')?'deep':['z1','z2','z3'].find(z=>e.classList.contains(z))||'z1';
[[$('.stops'),'-96% 0px -3% 0px'],[hdr,'-3% 0px -96% 0px']].forEach(([bar,m])=>{const o=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting)bar.dataset.on=tone(e.target)}),{rootMargin:m});parts.forEach(p=>o.observe(p))});
/* at the very top the bar lies on no part: it takes the first one's colour, after a jump too */
addEventListener('scroll',()=>{const h=$('#bar');if(scrollY<h.offsetHeight)h.dataset.on=tone(parts[0])},{passive:true});
