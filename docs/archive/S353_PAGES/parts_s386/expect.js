/* ---- "What to expect" (S386). Figures: docs/archive/S386_ODDS/page_text.md, written on 31 December 2026; they stay as written. check.py compares them. ---- */
const EXY=['1 year','3 years','5 years','10 years'],
  EXJ=[[60],[61,65],[65,69],[68,75]],EXD=[[57,59],[58,62],[59,64],[60,68]],EXNONE=[50,46,44,40],EXALL=[72,86,92,98],EXBEAT=[55,63,67,72];
const exsp=a=>a.length>1?a[0]+' to '+a[1]:'about '+a[0];
function theExpect(){
  const A=OLD?EXD:EXJ,who=OLD?'until December 2026':'from January 2027';
  $('#exkeys').innerHTML=`<span><i class="exk span"></i>The rules ${who}</span>`+(OLD?'':'<span><i class="exk mark l"></i>left end: none of the lead left</span><span><i class="exk mark r"></i>right end: all of it stays</span>');
  $('#exdec').innerHTML=OLD?`January’s rules are ahead of these in ${EXBEAT.slice(0,3).join(', ')} and ${EXBEAT[3]} of 100. “None left” and “all stays”: January’s only.`:'';
  $('#exdec').hidden=!OLD;
  frame($('#c-expect'),{n:4,near:true,label:`Chances in 100 of the rules ${who} being ahead of the Nifty 500 after tax. `+A.map((a,i)=>EXY[i]+': '+exsp(a)).join('. '),read:'Read the chances year by year',
    rest:{h:POINT+' a bar to read it',r:[]},
    tip:i=>({h:EXY[i],r:OLD?[['var(--yours)',exsp(A[i]),'in 100','bx'],['',String(EXBEAT[i]),'January’s ahead']]
      :[['var(--yours)',exsp(A[i]),'in 100','bx'],['',String(EXNONE[i]),'none left'],['',String(EXALL[i]),'all stays']]}),
    how:'further right is better odds.'+(OLD?'':' The longer the thin line, the more hangs on how much of the lead stays.'),
    table:{head:OLD?['Held for','Until December 2026','January’s ahead of these']:['Held for','None of the lead left','From January 2027','All of it stays'],
      rows:EXY.map((y,i)=>OLD?[y,exsp(A[i]),String(EXBEAT[i])]:[y,String(EXNONE[i]),exsp(A[i]),String(EXALL[i])])},
    draw(w,g){const x0=g+30,x1=w-g-30,X=v=>x0+(v-40)/60*(x1-x0),TOP=24,ROW=56,bot=TOP+4*ROW,pts=[];
      let s='<defs><pattern id="exstripe" patternUnits="userSpaceOnUse" width="8" height="8" patternTransform="rotate(25)"><rect width="5" height="8" style="fill:var(--yours)"/><rect x="5" width="3" height="8" style="fill:color-mix(in srgb,var(--yours) 45%,var(--bg))"/></pattern></defs>';
      s+=VL(X(50),TOP-6,bot,'stroke:var(--ink);stroke-width:1.5')+T(X(50),13,'even chance, 50','n','middle');
      const yr=r=>TOP+r*ROW+38;
      A.forEach((a,r)=>{const y=yr(r),lo=a[0],hi=a[a.length-1],mid=(lo+hi)/2;let l=X(a.length>1?lo:lo-.8),rr=X(a.length>1?hi:hi+.8);if(rr-l<9){const c=(l+rr)/2;l=c-4.5;rr=c+4.5}
        if(r)s+=H(g,w-g,TOP+r*ROW+3);
        s+=T(g,y-18,EXY[r],'n','start','style="font-weight:var(--w-strong)"');
        if(!OLD)s+=`<line x1="${X(EXNONE[r]).toFixed(1)}" x2="${X(EXALL[r]).toFixed(1)}" y1="${y}" y2="${y}" style="stroke:var(--ink2);stroke-width:1.5;opacity:.75"/>`;
        s+=`<rect class="exbar" x="${l.toFixed(1)}" y="${y-9}" width="${(rr-l).toFixed(1)}" height="18" rx="2" fill="url(#exstripe)"/>`;
        s+=T(Math.max(g+100,Math.min(w-g-44,X(mid))),y-18,exsp(a),'v','middle',`style="${HALO(5)}"`);
        if(!OLD)[[EXNONE[r],-1],[EXALL[r],1]].forEach(([v,d])=>{s+=`<rect x="${(X(v)-2).toFixed(1)}" y="${y-8}" width="4" height="16" rx="1" style="fill:var(--ink2)"/>`+T(X(v)+d*7,y+5,String(v),'',d<0?'end':'start',`style="${HALO(4)}"`)});
        });
      for(let k=0;k<=24;k++)for(let r=0;r<4;r++)pts.push([x0+(x1-x0)*k/24,yr(r)-8]);
      s+=H(x0,x1,bot);[40,60,70,80,90,100].forEach(v=>s+=VL(X(v),bot,bot+4,'stroke:var(--ink2);stroke-width:1')+T(X(v),bot+19,String(v),'','middle'));s+=T(X(50),bot+19,'50','','middle');
      s+=T(w/2,bot+38,'chances in 100','','middle');
      return{h:bot+46,svg:s+'<g class="cur"></g>',pts,top:TOP,bot,cur:i=>`<rect x="${g/2}" y="${TOP+i*ROW+6}" width="${w-g}" height="${ROW-6}" rx="4" style="fill:none;stroke:var(--ink);stroke-width:1.5"/>`}}});
}
{const w0=whose;whose=()=>{w0();theExpect()}}
