/* ---------- the parts wake ---------- */
const fold=folds();fold();gain();whose();
/* the run is monthly: when the last price is older than two months and a half, the date in the bar says so */
{const old=Math.floor((Date.now()-T1)/864e5);if(old>75){const a=$('.asof a');a.classList.add('old');a.insertAdjacentHTML('beforeend',`<span class="late">${old} days old: a run is missing</span>`)}}
theBuys();draw();header();holds('.rulegrid','.gr');slimBar();
tabs([['top','#falls'],['still','#luck'],['self','#buys'],['rule','#before'],['self','#trust']]);
phone.addEventListener('change',()=>{fold();tall=0;draw();whose();$$('figure').forEach(f=>f._paint?.())});
