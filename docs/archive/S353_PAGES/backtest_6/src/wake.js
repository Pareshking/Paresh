/* ---------- the parts wake ---------- */
const fold=folds();fold();gain();whose();
/* the run is monthly: when the last price is older than two months and a half, the date in the bar says so */
{const old=Math.floor((Date.now()-T1)/864e5);if(old>75){const a=$('.asof a');a.classList.add('old');a.insertAdjacentHTML('beforeend',`<span class="late">${old} days old: a run is missing</span>`);$('#ages summary span [data-t="last-long"]').classList.add('late')}}
theBuys();draw();document.fonts.ready.then(()=>requestAnimationFrame(()=>setTimeout(()=>{room(1);draw()})));new ResizeObserver(()=>{if(roomW&&innerWidth!==roomW){room();draw()}}).observe(document.documentElement);header();holds('.rulegrid','.gr');slimBar();
tabs([['top','#falls'],['still','#luck'],['self','#buys'],['rule','#before'],['self','#trust']]);
phone.addEventListener('change',()=>{fold();room();draw();whose();$$('figure').forEach(f=>f._paint?.())});
