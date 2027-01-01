/* ================= wire up ================= */
let cur='total_market',V=null,dayId='today';
function render(){
  const L=LISTS[cur];V=look(dayId,cur);
  put('real',`<b>Example day.</b> From here down, every figure is the real one of ${day(D.as_of,{y:1})}.`);put('real2',`<b>Example day.</b> The market below is the real one of ${day(D.as_of,{y:1})}, not the example.`);
  hero(V,cur,L);if(V.none)return;results(V,cur,L);know(cur);steps(V,cur,L);next(V,cur,L);beads(V,cur,L);rows(cur,L);dates(V,cur);back(cur,L);leaders(cur,L);market(V,cur,L);fall(V,cur,L);longRun(V,cur,L);ages(V);
}
const P0=new URLSearchParams(location.search);
let saved=store.get('list');if(LISTS[P0.get('list')])saved=P0.get('list');
if(LISTS[saved]){cur=saved;$(`input[name=list][value=${saved}]`).checked=true}
if(VIEWS[P0.get('day')])dayId=P0.get('day');
if(P0.get('strip')==='0'){$('#pv').remove();if(!P0.get('day'))dayId='clock'}else $('#pv-day').value=dayId;
/* the site's own pages: links that lead nowhere in this preview, and say so */
$('#menu').innerHTML=['Dashboard','Actions','Screener','Portfolio','Market','Indices','Sectors','Watchlist','Backtest','Configuration','Data','Guide'].map((p,i)=>`<li><a href="#${p.toLowerCase()}-page" ${i?`data-page="${p}"`:'aria-current="page"'}>${p}</a></li>`).join('');
let soonT;document.addEventListener('click',e=>{const a=e.target.closest('a[data-page],.menu a');if(!a)return;e.preventDefault();const m=$('#menu');if(m.hasAttribute('popover')&&m.matches(':popover-open'))m.hidePopover();
  if(!a.dataset.page){$('#today').scrollIntoView();return}const s=$('#soon');s.textContent=`${a.dataset.page} opens on the finished site.`;s.classList.add('on');clearTimeout(soonT);soonT=setTimeout(()=>s.classList.remove('on'),3200)});
/* one heading, two places: above the fall on the phone, under it on the computer */
const fold=folds(wide=>$(wide?'#slot-wide':'#slot-phone').append($('#fall-words')));
fold();render();header();
holds('.fall,#res,#know,#rows,#c-usual,#c-ways,.hero>div');
$$('input[name=list]').forEach(i=>i.addEventListener('change',()=>{cur=i.value;store.set('list',cur);beadAt=null;change(render,`Now showing the ${LISTS[cur].mid||LISTS[cur].name} list`)}));
$('#pv-day')?.addEventListener('change',e=>{dayId=e.target.value;change(render,'Preview changed')});
$$('input[name=ask]').forEach(i=>i.addEventListener('change',()=>{ask=i.value;beads(V,cur,LISTS[cur],true)}));
$$('input[name=order]').forEach(i=>i.addEventListener('change',()=>{order=i.value;rows(cur,LISTS[cur],true);$('#say').textContent=order==='room'?'Rows in order of least room':'Rows in order of the change this month'}));
$('#all20').addEventListener('click',e=>{all20=!all20;const b=e.currentTarget,t=b.getBoundingClientRect().top;if(!all20&&order!=='room'){order='room';$('input[name=order][value=room]').checked=true}rows(cur,LISTS[cur]);if(!all20)scrollBy({top:b.getBoundingClientRect().top-t,behavior:'instant'})});
phone.addEventListener('change',()=>{fold();render()});
document.addEventListener('click',e=>{const a=e.target.closest('a[href="#ages"]');if(a)$('#ages').open=true});
slimBar();
tabs([['market','.deep']]);
