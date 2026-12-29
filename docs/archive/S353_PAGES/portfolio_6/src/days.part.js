/*DAYS*/
/* ================= THE DAY, by address: for looking at days that are not today. Made-up figures carry "Example" ================= */
let dayHold=null;
function theDay(){
  if(DAY==='today')return;const set=(id,h)=>{const e=$('#'+id);if(e)e.innerHTML=h};
  if(DAY!=='late')$$('.ex.day').forEach(e=>e.hidden=false);
  if(DAY==='late'){const a=$('#asof');a.classList.add('old');a.innerHTML=ico('care')+'<span class="wide">Prices are one trading day late: </span><span class="slim">One day late: </span><b>Thu 24 Dec<span class="wide"> 2026</span></b>'}
  if(DAY==='past'){ /* one share past a selling line: first row, words in a label, a link from the first screen */
    past={s:'SIGMAADV',t:'past the 20% line since 23 Dec'};const f=895/947.2,H=S('P8','holdings').find(r=>r[1]===past.s),A=COLS.find(r=>r[1]===past.s);H[5]=A[7]=895;H[6]=A[8]=(895/A[6]-1)*100;A[11]=-0.6;A[14]=Math.round(A[13]*895);A[15]=Math.round(A[15]-(A[13]*(947.2-895)));A[16]=((1+A[16]/100)*f-1)*100;A[17]=((1+A[17]/100)*f-1)*100;
    set('t-line','<b>One share is past a selling line:</b> Sigma. <a href="#hold">See it</a>');set('t-near','<b>Sigma is past the 20% line since 23 December.</b> Only the close of Wed 30 December decides: a share that is back by then stays.')}
  if(DAY==='missing'){ /* one share has no price of this day: every sentence that uses it says so */
    dayHold='SIGMAADV';set('t-line','For Sigma no price of 24 December has come. Of the other 19 none is past a selling line. <a href="#hold">See the 20</a>');
    set('t-near','Sigma has no price of 24 December: its last one, of 23 December, counts until it comes. Of the other 19 shares none is past a line.');COLS.forEach(r=>{if(r[1]===dayHold)[7,8,11,14,15,16,17].forEach(k=>r[k]=null)})}
  if(DAY==='january'){ /* the first days of January 2027: December finished, three finished months, the first list under the new rule */
    $('#asof').innerHTML='<span class="wide">Prices to the close of </span><span class="slim">Close of </span><b>Mon 4 Jan<span class="wide"> 2027</span></b>';
    const dd=$$('.card.live .two dd');dd[0].textContent='+7.8%';dd[1].textContent='+7.8%';set('t-live','<b>Ahead in one of three finished months,</b> December. Too short to judge.');
    set('n-day-t','4 January');set('n-day','<b>+0.4%</b><span>+0.1%</span>');set('n-mon-t','January so far');set('n-mon','<b>+0.4%</b><span>+0.1%</span>');set('n-high-t','Below its high');set('n-high','<b>0%</b><span>a new high</span>');
    set('t-line','The first list under the new selling rule was bought on 31 December. <a href="#new">What is new</a>');
    MY[11]={m:'2026-12',a:3.4,b:-2.5,x:5.9,k:'L'};MY.push({m:'2027-01',a:.4,b:.1,x:.3,k:'L',run:1,to:'to the 4th'});$('#new').hidden=false;$('#newreal').hidden=false}
}
/*END*/