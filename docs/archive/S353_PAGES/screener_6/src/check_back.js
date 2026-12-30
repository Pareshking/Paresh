// node check_back.js : Back undoes the last choice, one step for one choice, never a loop. From three starts: from another page of the site; from a choice in the address; from the page of a share and back. At 1440 and 390 px.
// Before each choice the whole state is written down; every step back must bring exactly that state again, and one step more must leave the page.
const {chromium}=require('playwright'),path=require('path');const page='file://'+path.join(__dirname,'../screener.html'),other='file://'+path.join(__dirname,'../../stock_page/stock.html');let ok=0,bad=0;const T=(n,c,x='')=>{c?ok++:(bad++,console.log('NOT SO: '+n,x))};
(async()=>{const b=await chromium.launch();
 for(const w of [1440,390]){const ph=w<700;
  for(const start of ['another page','a choice in the address','a share and back']){
   const c=await b.newContext({viewport:{width:w,height:ph?844:900},isMobile:ph,hasTouch:ph,reducedMotion:'reduce'}),p=await c.newPage();p.on('pageerror',e=>{bad++;console.log('ERR',e.message)});
   const wait=t=>p.waitForTimeout(t),ev=(f,a)=>p.evaluate(f,a),click=s=>ev(s=>document.querySelector(s).click(),s);
   const look=()=>ev(()=>JSON.stringify({h:document.querySelector('#h1').textContent,open:document.querySelector('tr.op')?.dataset.s||null,cols:document.querySelector('#sets input:checked').value,list:document.querySelector('#lists input:checked').value,view:document.querySelector('#rows').getBoundingClientRect().top<document.querySelector('#map').getBoundingClientRect().top?'table':'map',first:document.querySelector('#bd tr.r')?.dataset.s||null,n:document.querySelector('#th .cnt').textContent,sheet:document.querySelector('#sheet').open,url:location.search}));
   let before=other;await p.goto(other);await wait(500);
   if(start==='another page'){await ev(u=>{location.href=u},page);await wait(900)}
   else if(start==='a choice in the address'){await ev(u=>{location.href=u},page+'?sector=Healthcare&high=20');await wait(900)}
   else{await ev(u=>{location.href=u},page+'?sector=Healthcare');await wait(900);await click('#bd tr.r a');await wait(900);T(w+' '+start+': on the share\u2019s page',/stock\.html/.test(p.url()),p.url());await p.goBack();await wait(900)}
   const seen=[];const go=async(name,fn)=>{const s=[name,await look(),await ev(()=>scrollY)];await fn();await wait(260);if(await look()===s[1]&&await ev(()=>scrollY)===s[2])T(w+' '+start+': '+name+' did something',false);seen.push(s)};
   const chip=s=>`#fb ${s}`;
   if(ph){
    await go('New high',()=>click('#chosen [data-r="1"]').catch(()=>click('#chosen [data-drop]')));
    await go('three choices in the sheet, then Show',async()=>{await click('#openf');await wait(150);await click('#sheet [data-k="high"][data-v="10"]');await click('#sheet [data-k="traded"][data-v="5"]');await click('#sheet [data-sort="c6"]');await wait(80);await click('#shgo');await wait(120)});
    await go('a head',()=>click('#th [data-sort="below"]'));
   }else{
    await click('#fa-size');await go('a filter',()=>click(chip('[data-k="size"][data-v="Smallcap 250"]')));await go('a second of the same',()=>click(chip('[data-k="size"][data-v="Microcap 250"]')));
    await go('a head',()=>click('#th [data-sort="c6"]'));await go('the head again',()=>click('#th [data-sort="c6"]'));
    await go('the map first',()=>click('#mapfirst'));await go('the table first',()=>click('#mapfirst'));
   }
   await go('columns',()=>click('#sets input[value=ret]'));
   await go('a row',()=>click('#bd tr.r td'));
   await go('a chip dropped with the row open',()=>click('[data-drop]'));
   await go('another list',()=>click('#lists input[value=small]'));
   await go('the date',()=>click('.asof a'));
   await go('his own order',async()=>{await click('[data-pre="1"]');await wait(60);await click('[data-do=use]')});
   await go('the test’s filters',async()=>{if(!ph){await click('#fa-ready');await click('#fb [data-r="0"]')}else{await click('#openf');await wait(150);await click('#sheet [data-r="0"]');await wait(60);await click('#shgo')}});
   await go('a share outside the choice, by its name',async()=>{await p.fill('#find','raymond');await wait(60);await p.press('#find','Enter')});
   /* what is no step: a card opened and shut, the sheet looked at and left, more rows, a tick, typing */
   const n0=await ev(()=>history.state.kind+' '+history.length),s0=await look();await click('.card [data-do=shut]');await wait(200);await click('#bd tr.r td');await wait(150);await click('.card [data-do=shut]');await wait(250);if(ph){await click('#openf');await wait(150);await click('#sheet .xb');await wait(250);await click('#openf');await wait(150);await click('#sheet [data-k="high"][data-v="5"]');await wait(60);await p.goBack();await wait(250);T(w+' '+start+': Back from the sheet leaves the list as it was before',!(await ev(()=>document.querySelector('#sheet').open))&&!/high=/.test(p.url()),p.url())}
   await ev(()=>document.querySelector('[data-more="50"]')?.click());await p.fill('#find','itc');await wait(60);await p.fill('#find','');await wait(60);
   /* all the way back */
   for(const [name,s,y] of seen.reverse()){await p.goBack();await wait(330);const now=await look();T(w+' '+start+': back over \u201c'+name+'\u201d',now===s,'\n   now    '+now+'\n   before '+s);const y1=await ev(()=>scrollY);T(w+' '+start+': and to the same height, '+name,Math.abs(y1-y)<=2,y1+' '+y)}
   await p.goBack();await wait(700);T(w+' '+start+': one step more leaves the page',/stock\.html/.test(p.url()),p.url());
   /* and forward again, to the end, without a fault */
   for(let i=0;i<seen.length+1;i++){await p.goForward();await wait(120)}T(w+' '+start+': forward to the last choice again',/list=small/.test(p.url()),p.url());
   await c.close()}}
 await b.close();console.log('back: tried',ok+bad,'not so',bad)})();
