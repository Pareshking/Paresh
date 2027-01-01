// node full.js <width>: every list, every day, light and dark, at one width: errors, sideways scroll, clipped or overlapping words, accessibility, and that the days agree below the first part.
const {chromium}=require('playwright');const fs=require('fs'),path=require('path');const w=+process.argv[2];
const axe=fs.readFileSync('/tmp/claude-0/s/737984279691/scratchpad/da_fonts/node_modules/axe-core/axe.min.js','utf8');
(async()=>{const b=await chromium.launch();let bad=0,n=0;const same={};const f='file://'+(process.env.FILE||path.join(__dirname,'..','dashboard.html'));
for(const s of ['light','dark'])for(const l of ['total_market','nifty_1000','smaller_companies'])for(const d of (process.env.DAYS||'today,evening,buying,badweek,fall6,late,missing,nomonth,nolist').split(',')){
 const c=await b.newContext({viewport:{width:w,height:w<800?844:900},colorScheme:s,reducedMotion:'reduce',bypassCSP:true,isMobile:w<800,hasTouch:w<800});const p=await c.newPage();const at=`${w} ${s} ${l} ${d}`;n++;
 const no=(...a)=>{bad++;console.log(at,...a)};p.on('pageerror',e=>no('ERR',e.message));p.on('console',m=>['error','warning'].includes(m.type())&&no('CON',m.text()));p.on('request',r=>{if(!/^(file|data|about|blob):/.test(r.url()))no('NET',r.url())});
 await p.goto(`${f}?day=${d}&list=${l}`);await p.waitForTimeout(120);
 for(const openAll of [0,1]){
  if(openAll){await p.evaluate(()=>{document.querySelectorAll('details').forEach(x=>x.open=true);const b=document.querySelector('#all20');if(b&&b.checkVisibility())b.click();document.querySelectorAll('.opn').forEach(x=>x.checkVisibility()&&x.click());document.querySelectorAll('.figs').forEach(x=>x.checkVisibility()&&x.click())});await p.waitForTimeout(150);await p.evaluate(()=>scrollTo({top:0,behavior:'instant'}));await p.waitForTimeout(150)}
  const r=await p.evaluate(()=>{const W=document.documentElement.clientWidth,o={};if(document.documentElement.scrollWidth>W)o.scroll=document.documentElement.scrollWidth;
   const seen=[];const tw=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let t;while(t=tw.nextNode()){if(!t.data.trim())continue;const e=t.parentElement;if(e.closest('.vh,script,style,noscript,[popover],.scroll,.soon,.stops,.ex,.skip,option,.row.hd,.off')&&!e.closest('.row.hd .c-places'))continue;const cs=getComputedStyle(e);if(cs.visibility==='hidden'||!e.checkVisibility())continue;
     const g=document.createRange();g.selectNodeContents(t);for(const q of g.getClientRects())if(q.width>1&&q.height>1)seen.push({x:q.left,r:q.right,y:q.top+q.height*.22,b:q.bottom-q.height*.22,s:t.data.trim().slice(0,28),e})}
   o.clip=seen.filter(q=>q.r>W+1||q.x<-1).slice(0,3).map(q=>q.s);seen.sort((a,b)=>a.y-b.y);o.over=[];
   for(let i=0;i<seen.length;i++)for(let j=i+1;j<seen.length&&seen[j].y<seen[i].b;j++){const a=seen[i],c=seen[j];if(Math.min(a.r,c.r)-Math.max(a.x,c.x)>1.5&&Math.min(a.b,c.b)-Math.max(a.y,c.y)>1.5)o.over.push(a.s+' x '+c.s)}
   o.over=o.over.slice(0,4);
   /* no word under 14 px; nothing to tap under 44 px on a phone */
   if(W<600){o.small=[...new Set(seen.filter(q=>parseFloat(getComputedStyle(q.e).fontSize)<13.99).map(q=>q.s+' '+getComputedStyle(q.e).fontSize))].slice(0,4);
    o.tap=[...document.querySelectorAll('a,button,summary,input,select')].filter(e=>e.checkVisibility()&&!e.closest('.say,.sure,.vh,.skip,.pv,.intro')&&e.type!=='range').map(e=>[e,e.getBoundingClientRect()]).filter(([e,r])=>r.width&&(r.height<43.5||r.width<43.5)).map(([e,r])=>(e.className||e.name||e.textContent.trim().slice(0,20))+' '+Math.round(r.width)+'x'+Math.round(r.height)).slice(0,4);
    const s=document.querySelector('.stops');if(s&&s.checkVisibility()){const r=s.getBoundingClientRect();if(r.right>W-139.5||r.height>64.5)o.bar=[Math.round(r.right),Math.round(r.height)]}}
   /* one sentence under a heading: 25 words at most */
   o.long=[...document.querySelectorAll('.part>.one')].filter(e=>e.checkVisibility()).map(e=>[e.textContent.trim().split(/\s+/).filter(w=>/[\w\u20B9]/.test(w)).length,e.dataset.t]).filter(q=>q[0]>25);
   return o});
  if(r.scroll||r.clip.length||r.over.length||r.small?.length||r.tap?.length||r.bar||r.long.length)no(openAll?'opened':'as it opens',JSON.stringify(r))}
 const tx=await p.evaluate(()=>['#res','#know','#c-steps','#c-beads','#rows','#c-back','#c-lead','#c-lift','#c-ways','#c-pe','.deep','#depth','#p-usual'].map(q=>{const e=document.querySelector(q);if(!e)return'NONE '+q;const c=e.cloneNode(true);c.querySelectorAll('.done,[data-t=done]').forEach(x=>x.remove());return c.textContent.replace(/\s+/g,' ')}));tx.forEach(t=>t.startsWith('NONE')&&no(t));if(d==='today')same[l]=tx;else if(!['missing','nomonth','late','nolist'].includes(d))tx.forEach((t,i)=>{if(t!==same[l][i]){let j=0;while(t[j]===same[l][i][j])j++;no('differs from today, block',i,same[l][i].slice(j-30,j+40),'=>',t.slice(j-30,j+40))}});
 await p.addScriptTag({content:axe});const v=await p.evaluate(()=>axe.run(document,{resultTypes:['violations'],runOnly:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice']}).then(r=>r.violations.map(v=>v.id+' '+v.nodes.length+' '+v.nodes[0].target)));if(v.length)no('AXE',v.join('; '));
 await c.close()}
console.log(w,'pages',n,'problems',bad);await b.close()})();
