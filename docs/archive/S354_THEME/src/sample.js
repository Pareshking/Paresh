/* ================= sample.js: a page's own script. Everything it calls and does not define is in theme.js. Every figure is made up here ================= */
let pick=0,asked=0;
/* made-up figures: smooth, the same at every opening, and plainly no price of anything */
const wave=(i,k)=>Math.sin(i/9+k)*3+Math.sin(i/4+k*2)*1.2+i*.12;
const DATES=(()=>{const a=[];for(let d=dt('2026-10-01');a.length<60;d.setUTCDate(d.getUTCDate()+1))if(d.getUTCDay()%6)a.push(iso(d));return a})();
const LINES=[0,1,2].map(k=>DATES.map((d,i)=>[d,wave(i,k)-wave(0,k),(wave(i,k+4)-wave(0,k+4))*.6]));
const MONTHS=[['May',2.1,1.2],['June',-1.4,-.6],['July',3.2,2.2],['August',.4,-1.1],['September',-2.3,-1.8],['October',1.7,2.4],['November',2.9,.8],['December',.9,-.7]];

/* ---------- a chart with two lines: read along x ---------- */
function lines(){
  const R=LINES[pick],n=R.length,all=R.flatMap(r=>[r[1],r[2]]),lo=Math.min(...all)-.8,hi=Math.max(...all)+.8,z=R[n-1];
  put('lineOne',`In this sample the list is <b>${sg(z[1])}</b> and the market ${sg(z[2])}; neither is a real figure.`);
  frame($('#c-lines'),{n,read:'Read the sample chart day by day',
    label:`Sample figures. The list ${sg(z[1])}, the market ${sg(z[2])}, over ${n} made-up days.`,
    tip:i=>({h:day(R[i][0],{wd:1}),r:[['var(--yours)',sg(R[i][1]),'The list'],['var(--mkt)',sg(R[i][2]),'Nifty 500','thin']]}),
    how:'the thicker line is the list. Sample figures.',
    table:{head:['Close of','The list','Nifty 500'],rows:R.map(r=>[day(r[0],{y:1}),sg(r[1]),sg(r[2])]).reverse()},
    /* w: the width in px; g: 16 on the phone, where the picture runs from edge to edge and its words keep the margin */
    draw(w,g){const sm=w<560,h=sm?260:320,l=sm?g+40:44,r=sm?g+66:92,t=10,b=28,x=i=>l+(w-l-r)*i/(n-1),y=q=>t+(h-t-b)*(hi-q)/(hi-lo);let s='';
      for(let q=Math.ceil(lo/5)*5;q<=hi;q+=5)s+=sm?H(0,w,y(q),q?'grid':'base')+T(g,y(q)-4,q?sg(q,0):'0%','num'):H(l,w-r,y(q),q?'grid':'base')+T(l-8,y(q)+5,q?sg(q,0):'0%','num','end');
      s+=T(l,h-6,day(R[0][0]))+T(x(n-1),h-6,day(R[n-1][0]),'n','middle');
      const A=R.map((q,i)=>[x(i),y(q[1])]),M=R.map((q,i)=>[x(i),y(q[2])]);
      s+=trace(M,'mkt')+trace(A,'yours')+tip(...M.at(-1),'var(--mkt)')+tip(...A.at(-1),'var(--yours)');
      /* the two names stand apart even where the lines end together */
      let a=A.at(-1)[1],m=M.at(-1)[1];if(Math.abs(a-m)<18){const c=(a+m)/2,u=a<=m?-1:1;a=c+u*9;m=c-u*9}
      s+=T(x(n-1)+10,a+5,'The list','v','start','style="fill:var(--yours-t)"')+T(x(n-1)+10,m+5,'Nifty 500','n','start','style="font-size:15px;fill:var(--mkt-t);font-weight:600"');
      return{h,svg:s+'<g class="cur"></g>',x,top:t,bot:h-b,cur:i=>VL(x(i),t,h-b)+tip(x(i),y(R[i][2]),'var(--mkt)')+tip(x(i),y(R[i][1]),'var(--yours)')}}});
}
/* ---------- bars that answer to touch: near:true picks the nearest of pts, and rest is what the line says when nobody touches ---------- */
function bars(){
  const R=MONTHS.map(m=>[m[0],m[1]+pick*.6,m[2]-pick*.4]),n=R.length,hi=Math.max(...R.flatMap(r=>[r[1],r[2]]))+.6,lo=Math.min(...R.flatMap(r=>[r[1],r[2]]))-.6;
  frame($('#c-bars'),{n,near:true,read:'Read the sample bars month by month',rest:{h:'Eight made-up months',r:[]},
    label:'Sample figures. '+R.map(r=>`${r[0]}: the list ${sg(r[1])}, the market ${sg(r[2])}`).join('; ')+'.',
    tip:i=>({h:R[i][0],r:[['var(--yours)',sg(R[i][1]),'The list','sq'],['var(--mkt)',sg(R[i][2]),'Nifty 500','sq']]}),
    cap:'orange: the list. Blue: the market. Sample figures.',
    table:{head:['Month','The list','Nifty 500'],rows:R.map(r=>[r[0],sg(r[1]),sg(r[2])])},
    draw(w,g){const sm=w<560,h=sm?250:280,l=sm?g+34:44,r=sm?g:8,t=10,b=26,cw=(w-l-r)/n,bw=Math.min(22,cw/2-(sm?2:5)),y=q=>t+(h-t-b)*(hi-q)/(hi-lo),x=i=>l+cw*(i+.5);let s='';
      for(let q=Math.ceil(lo/2)*2;q<=hi;q+=2)s+=sm?H(0,w,y(q),q?'grid':'base')+T(g,y(q)-4,q?sg(q,0):'0%','num'):H(l,w-r,y(q),q?'grid':'base')+T(l-8,y(q)+5,q?sg(q,0):'0%','num','end');
      R.forEach((q,i)=>{[[q[1],'yours',x(i)-bw-1],[q[2],'mkt',x(i)+1]].forEach(([v,k,X])=>{s+=bar(X,Math.min(y(0),y(v)),bw,Math.max(2,Math.abs(y(v)-y(0))).toFixed(1),k)});s+=T(x(i),h-6,sm?q[0].slice(0,3):q[0],'','middle')});
      return{h,svg:s+'<g class="cur"></g>',pts:R.map((q,i)=>[x(i),h/2]),top:0,bot:h,cur:i=>`<rect x="${(x(i)-cw/2+1).toFixed(1)}" y="${t-4}" width="${(cw-2).toFixed(1)}" height="${h-t-b+8}" rx="2" style="fill:none;stroke:var(--ink);stroke-width:1.5"/>`}}});
  $('#table').innerHTML=R.slice(-3).map(r=>`<tr><th scope="row">${r[0]}</th><td>${sg(r[1])}</td><td>${sg(r[2])}</td></tr>`).join('');
}
/* ---------- dots: one dot is one share; two questions, one height ---------- */
function dots(){
  const V=[...Array(12).keys()].map(i=>[wave(i*5,pick)*2,wave(i*7,pick+2)*2]),v=V.map(q=>q[asked]),lo=Math.min(...V.flat())-1,hi=Math.max(...V.flat())+1,up=v.filter(q=>q>0).length;
  turns($('#answer'),[0,1].map(k=>`<b>${cap(num(V.filter(q=>q[k]>0).length))} of the 12</b> sample shares are above zero, by the ${k?'second':'first'} question.`),asked);
  const ord2=v.map((q,i)=>i).sort((a,b)=>v[a]-v[b]);
  frame($('#c-dots'),{n:12,near:true,read:'Read the sample shares one by one',rest:{h:'Twelve sample shares',r:[]},
    label:`Sample figures. ${up} of 12 sample shares are above zero.`,tip:i=>({h:`Sample share ${ord2[i]+1}`,r:[['var(--yours)',sg(v[ord2[i]]),'made up','sq']]}),
    how:'filled: above zero. Open: below. Sample figures.',
    draw(w,g){const sm=w<560,r=sm?9:12,h=96,x=q=>g+r+4+(q-lo)/(hi-lo)*(w-2*(g+r+4)),y=44;let s=H(0,w,y+r+6,'base')+VL(x(0),8,y+r+6,'stroke:var(--ink);stroke-width:1.5')+T(x(0)+6,16,'zero','n');
      ord2.forEach(i=>{const X=x(v[i]);s+=ring('SAMPLE'+(i+1),X,y,r+3)+`<circle cx="${X.toFixed(1)}" cy="${y}" r="${v[i]>0?r:r-1.25}" style="${v[i]>0?'fill:var(--yours)':'fill:var(--bg);stroke:var(--yours);stroke-width:2.5'}"/>`});
      return{h,svg:s+'<g class="cur"></g>',pts:ord2.map(i=>[x(v[i]),y]),top:0,bot:h,cur:i=>`<circle cx="${x(v[ord2[i]]).toFixed(1)}" cy="${y}" r="${r+3.5}" style="fill:none;stroke:var(--ink);stroke-width:2.5"/>`}}});
}
/* ---------- a replay: dashed, in the dark part ---------- */
function replay(){
  const R=LINES[(pick+1)%3],n=R.length,hi=Math.max(...R.map(r=>r[1])),Z=R.map((r,i)=>[r[0],r[1]-Math.max(...R.slice(0,i+1).map(q=>q[1]))]),lo=Math.min(...Z.map(r=>r[1]))-.5;
  frame($('#c-replay'),{n,read:'Read the sample replay day by day',label:`Sample figures. How far a made-up line was below its own high, at worst ${un(-lo-.5)}.`,
    tip:i=>({h:day(Z[i][0],{wd:1}),r:[['var(--yours)',sg(Z[i][1]),'The rule, replayed','dash']]}),how:'0% is the best so far. Sample figures.',
    draw(w,g){const sm=w<560,h=200,l=sm?g+40:44,r=sm?g:8,t=20,b=24,x=i=>l+(w-l-r)*i/(n-1),y=q=>t+(h-t-b)*q/lo;let s='';
      for(let q=0;q>lo;q-=2)s+=sm?H(0,w,y(q),q?'grid':'base')+T(g,y(q)-4,q?sg(q,0):'0%','num'):H(l,w-r,y(q),q?'grid':'base')+T(l-8,y(q)+5,q?sg(q,0):'0%','num','end');
      s+=trace(Z.map((q,i)=>[x(i),y(q[1])]),'yours replay'+(sm?' sm':''))+T(l,h-6,day(Z[0][0]))+T(w-r,h-6,day(Z[n-1][0]),'','end');
      return{h,svg:s+'<g class="cur"></g>',x,top:t,bot:h-b,cur:i=>VL(x(i),t,h-b)+tip(x(i),y(Z[i][1]),'var(--yours)')}}});
}
const render=()=>{$('#band').classList.toggle('lit',pick===2);lines();bars();dots();replay()};

/* ---------- wake the shared parts, in this order ---------- */
const fold=folds();fold();render();header();
$$('input[name=pick]').forEach(i=>i.addEventListener('change',()=>{pick=+i.value;change(render,`Now showing sample ${pick+1}`)}));
$$('input[name=ask]').forEach(i=>i.addEventListener('change',()=>{asked=+i.value;dots()}));
$('#hold').addEventListener('change',e=>{e.target.checked?mine.add('SAMPLE5'):mine.delete('SAMPLE5');$$('[data-mine="SAMPLE5"]').forEach(c=>c.classList.toggle('on',e.target.checked))});
$('#more').addEventListener('click',()=>{$('#say').textContent='The sample button was pressed'});
phone.addEventListener('change',()=>{fold();render()});
slimBar();tabs();
