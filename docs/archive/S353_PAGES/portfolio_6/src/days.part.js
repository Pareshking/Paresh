/*DAYS*/
/* ================= THE DAY, by address: for looking at days that are not today. Made-up figures carry "Example" ================= */
let dayHold=null;
function theDay(){
  if(DAY==='today')return;const set=(id,h)=>{const e=$('#'+id);if(e)e.innerHTML=h};
  /* how old each figure is: the line and the first row, by list (t: this one, k: the list of a thousand, s: the smaller companies; left out: as it is) */
  const ages=(o,l,r)=>[['#ages summary span',l],['#ages .ages td',r]].forEach(([q,x])=>{const e=$(q),was=e.innerHTML;e.innerHTML=[['tm','t'],['n1000','k'],['small','s']].map(([c,k])=>`<span class="only-${c}">${o.includes(k)?x:was}</span>`).join('')});
  if(DAY!=='late')$$('.ex.day').forEach(e=>e.hidden=false);
  if(DAY==='late'){const a=$('#asof');a.classList.add('old');a.innerHTML=ico('care')+'<span class="wide">Prices are one trading day late: </span><span class="slim">One day late: </span><b>Thu 24 Dec<span class="wide"> 2026</span></b>'}
  if(DAY==='past'){ /* one share past a selling line: first row, words in a label, a link from the first screen. Made up: only its one-year high (1,200 instead of 1,130.60), so every price and every sum stays the real one. Past the line it no longer passes the filters: no place, and those behind it move up by one */
    past={s:'SIGMAADV',t:'past the 20% line since 24 Dec'};const A=COLS.find(r=>r[1]===past.s),n=A[20];A[17]=(A[7]/1200-1)*100;A[20]=null;COLS.forEach(r=>{if(r[20]>n)r[20]--});
    set('t-line','<b>One share is past a selling line:</b> Sigma. <a href="#hold">See it</a>');set('t-near','<b>Sigma is past the 20% line since 24 December.</b> Only the close of Wed 30 December decides: a share that is back by then stays.')}
  if(DAY==='missing'){ /* one share has no price of this day: it shows none anywhere, and every sum counts its last one. Made up: that Ather's is missing. Its last one is 0.70 rupees lower (2,159.90), so of all sums only the two in rupees move */
    dayHold='ATHERENERG';set('t-line','For Ather no price of 24 December has come. Of the other 19 none is past a selling line. <a href="#hold">See the 20</a>');
    set('t-near','Ather has no price of 24 December: its last one, of 23 December, counts until it comes. Of the other 19 shares none is past a line.');
    ages('tk','24 December; Ather’s price is of 23 December.','Close of Thu 24 Dec 2026; Ather of 23 Dec');
    const A=COLS.find(r=>r[1]===dayHold),less=A[13]*(A[7]-2159.9);BOOK.value_of_the_shares=Math.round(BOOK.value_of_the_shares-less);BOOK.gain_since_1_december=Math.round(BOOK.gain_since_1_december-less);
    [7,8,11,14,15,16,17,20].forEach(k=>A[k]=null);S('P28','every_trade').forEach(r=>{if(r[1]===dayHold&&!r[3])r[5]=r[6]=null});
    /* the list of a thousand holds it too */
    const o=$$('.only-n1000 .twenty tbody tr').find(r=>r.cells[0].textContent==='Ather Energy');o.cells[3].textContent='no price';o.cells[4].textContent=NA;$('#h20-n1000').insertAdjacentHTML('beforeend',' <span class="ex">Example</span>');$('#h20-n1000+p').append(' Ather counts at its price of 23 December.')}
  if(DAY==='january'){ /* the first days of January 2027: December finished, three finished months, the first list under the new rule. Made up: December and January; since 30 September and the distance from the high of 18 December follow from them */
    /* only this list is shown on that day: the two young ones keep their own date */
    const a=$('#asof'),was=a.innerHTML;a.innerHTML='<span class="only-tm" id="asof-tm"><span class="wide">Prices to the close of </span><span class="slim">Close of </span><b>Mon 4 Jan<span class="wide"> 2027</span></b></span><span class="only-small">'+was+'</span><span class="only-n1000">'+was+'</span>';
    ages('t','First view 4 January, made up; the rest 24 December.','Close of Thu 24 Dec 2026; the first view of 4 Jan 2027, made up');
    /* below the line "From here on the figures are the real ones" the date is theirs */
    const at=$('#asof-tm'),own=at.innerHTML,real=$('#newreal');let low=false;const which=()=>{const l=real.getBoundingClientRect().top<innerHeight*.45;if(l!==low){low=l;at.innerHTML=l?was:own}};addEventListener('scroll',which,{passive:true});addEventListener('resize',which);
    const dd=$$('.card.live .two dd');dd[0].textContent='+7.8%';dd[1].textContent='+7.2%';set('t-live','<b>Ahead in one of three finished months,</b> December. Too short to judge.');
    set('n-day-t','4 January');set('n-day','<b>+0.4%</b><span>+0.1%</span>');set('n-mon-t','January so far');set('n-mon','<b>+0.4%</b><span>+0.1%</span>');set('n-high','<b>0.4%</b>');
    set('t-line','The first list under the new selling rule was bought on 31 December. <a href="#new">What is new</a>');set('t-old','To December: <b>earned under the old selling rule.</b>');
    MY[11]={m:'2026-12',a:3.4,b:-2.5,x:5.9,k:'L'};MY.push({m:'2027-01',a:.4,b:.1,x:.3,k:'L',run:1,to:'to the 4th'});$('#new').hidden=false;$('#newreal').hidden=false;$$('.q .ex.day').forEach(e=>e.textContent='24 Dec')}
}
/*END*/