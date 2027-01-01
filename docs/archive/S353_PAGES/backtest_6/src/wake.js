/* ---------- the parts wake ---------- */
const fold=folds();fold();gain();whose();
/* the run is monthly: when the last price is older than two months and a half, the date in the bar says so */
{const old=Math.floor((Date.now()-T1)/864e5);if(old>75){const a=$('.asof a');a.classList.add('old');a.insertAdjacentHTML('beforeend',`<span class="late">${old} days old: a run is missing</span>`);$('#ages summary span [data-t="last-long"]').classList.add('late')}}
/* an address leads to its part: a fold opens by itself; when the page has just been laid out, with the room it keeps for the longest answer, it goes there once more */
function lead(again){const e=location.hash.length>1&&document.getElementById(decodeURIComponent(location.hash.slice(1))),d=e&&e.closest('details');if(!e||e.id==='top')return;const shut=d&&!d.open;if(shut)d.open=true;if(again||shut)requestAnimationFrame(()=>e.scrollIntoView({behavior:'instant',block:'start'}))}
addEventListener('hashchange',()=>lead());
theBuys();draw();QUEUE.wait(document.fonts.ready.then(()=>new Promise(ok=>requestAnimationFrame(()=>setTimeout(ok)))).then(roomSoon).then(()=>{if(!openW)draw();lead(true)}));new ResizeObserver(()=>{if(roomW&&innerWidth!==roomW){room();draw()}}).observe(document.documentElement);header();holds('.rulegrid','.gr');slimBar();
/* "Change a rule" is a button that leads there, not a part of its own: it never lights. The sentence of the rule belongs to the result; from the purchases to the end one tab stays lit */
tabs([['top','#rule'],['top','#falls'],['still','#luck'],['self','#buys'],['self','#before'],['self','#trust']]);
phone.addEventListener('change',()=>{fold();room();draw();whose();$$('figure').forEach(f=>f._paint?.())});
