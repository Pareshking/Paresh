/* ================= today: where the list stands, must anything be done, when ================= */
let first=true;
/* the same list by the name the other pages give it in their address; '' for the Total Market, which they open by themselves */
const LQ={total_market:'',nifty_1000:'n1000',smaller_companies:'small'};
const soonDay=(s,v)=>{const n=(dt(s)-dt(v.now))/864e5;return n<7&&n>0?wday(s):day(s)};
function hero(v,k,L){
  const tm=k==='total_market',ex=v.ex?EX:'',exq=ex?' '+ex:'',fw=fallWords(v),date=day(v.asOf),W=v.next[0],B=v.next[1];
  $$('[data-if="ex"]').forEach(e=>{e.hidden=e.classList.contains('ex')?!v.tag:!v.ex});
  /* no portfolio yet: one sentence and two ways on, nothing else (inventory D51) */
  $$('[data-if="list"]').forEach(e=>e.hidden=!!v.none);$$('[data-if="nolist"]').forEach(e=>e.hidden=!v.none);$('#stops').hidden=!!v.none;$('.pick').hidden=!!v.none;$('#asof').hidden=!!v.none;
  if(v.none){put('kick','Dashboard');$('#h1').textContent='There is no paper list yet.';put('intro','It forms once the system has about 18 months of prices. Until then there is no result, no share and no date to show.');$('#warn').innerHTML='';$('#band').classList.remove('lit');document.title='No paper list yet';return}
  put('kick','Paper list: '+L.name);
  $('#asof').innerHTML=`<a href="#ages"${v.late?' class="old"':''}>${v.late?ico('care'):''}<span class="wide">Prices to the close of </span><span class="slim">Close of </span><b><time datetime="${v.asOf}">${day(v.asOf,{wd:1})}<span class="wide">\u00a0${v.asOf.slice(0,4)}</span></time></b></a>`;
  document.title=`${L.name} paper list and the market: ${v.ex?'example, ':''}close of ${day(v.asOf,{y:1})}`;
  /* the headline carries the chart's two colours; the band is lit on list evening and buying day only */
  $('#band').classList.toggle('lit',v.phase==='evening'||v.phase==='buying');
  $('#h1').innerHTML=v.phase==='late'?`These prices are <em class="date">${num(v.late)} trading day${v.late>1?'s':''} late.</em>`
    :v.phase==='evening'?`Tonight\u2019s list: ${num(OUT.length)} leave, ${num(IN.length)} join.`
    :v.phase==='buying'?'The new list is bought at today\u2019s close.'
    :`<span>The <em class="li">list</em> is ${v.idx==null?`${v.now_<0?'down':'up'} ${un(v.now_)} since ${longDay(L.start)}`:`${versus(v.now_,v.idx)} ${L.ix.own?'its <em class="mk">index</em>':'the <em class="mk">market</em>'}`}.</span> <span>No trades before ${soonDay(B,v)}.</span>`;
  put('intro',v.phase==='evening'?`The list changes at the close of <b>${day(B,{wd:1})}</b>. It is the first one made by the rules from January 2027.`
    :v.phase==='buying'?`${cap(num(OUT.length))} shares leave and ${num(IN.length)} join. ${EX} The names are on <a href="../fin_actions/actions.html${LQ[k]?'?list='+LQ[k]+'#tonight':'?day=after'}">Actions</a>.`
    :`<span class="wide">Once a month a fixed rule ranks shares by how strongly and steadily they have risen, and picks 20. <a class="how" href="../small_pages/guide/guide.html#made">How the rule works, in the <span class="nb">Guide${ico('right')}</span></a> This page follows them on paper: no real money is in them.</span><span class="slim">Once a month a fixed rule ranks shares by how strongly and steadily they have risen, and picks 20: on paper, with no real money. <a class="how" href="../small_pages/guide/guide.html#made">How the rule works, in the <span class="nb">Guide${ico('right')}</span></a></span>`);
  /* one box, most urgent line first */
  const box=[];
  if(v.phase==='late')box.push(`<b>Everything below is from ${day(v.asOf,{wd:1})}.</b> ${gone(B,v.now)?`A new list was due to be bought on ${day(B,{wd:1})}; this is still the old one.`:v.now.slice(0,10)===B?'A new list is due to be bought at today\u2019s close. We cannot show it until the prices arrive.':newest(v.now)>=W?`The next check was due at the close of ${day(W,{wd:1})}. We cannot show it until the prices arrive.`:'We cannot say what has happened since.'}`);
  if(v.gap)box.push(L.ix.own?`<b>One file has not arrived:</b> the index closes of ${date}. Wherever one is needed you will see \u201c${NA}\u201d, and we compare nothing with it.`:`<b>One figure has not arrived:</b> the ${L.ix.n}\u2019s close of ${date}. Wherever it is needed you will see \u201c${NA}\u201d, and we compare nothing with it.`);
  if(v.noMonth)box.push(`<b>One figure has not arrived:</b> what the list made in December. Wherever it is needed you will see \u201c${NA}\u201d. The other figures stand.`);
  if(fw&&fw.rank>=2)box.push(`<b>${fw.say.split('. ')[0]}.</b> ${fw.say.split('. ').slice(1).join('. ')} ${ex}`);
  const bad=L.h.filter(h=>h.st==='sell');
  if(bad.length){
    /* beside made-up days a real share carries its real date */
    const made=v.phase==='evening'||v.phase==='buying',jam=bad.find(h=>h.s==='RATNAVEER'),real=`On ${day(D.as_of)}\u2019s real prices`,rest=and(bad.filter(h=>h!==jam).map(h=>h.z)),dec=v.phase==='between'?`${soonDay(W,v)===day(W)?'The close of '+day(W):soonDay(W,v)+'\u2019s close'} decides.`:'';
    if(jam)box.push(`<b>Ratnaveer may be impossible to sell.</b> It was stuck at its lowest allowed price on 23 and 24\u00a0Dec and has lost ${-D.stuckv.fall_from_21_dec_pct}% in three days. ${made?`${real} it met a selling rule. The four names in the example are made up.`:v.ex?`${real} it met a selling rule, as did ${rest}.`:`With ${rest} it meets a selling rule.`}`);
    else if(!made)box.push(v.ex?`<b>${real} ${num(bad.length)} shares met a selling rule:</b> ${and(bad.map(h=>h.z))}. ${dec}`:`<b>${cap(num(bad.length))} shares meet a selling rule:</b> ${and(bad.map(h=>h.z))}. ${dec}`);
  }
  $('#warn').innerHTML=box.length?`<div class="box">${ico('care')}<div>${box.map(t=>`<p>${t}</p>`).join('')}</div></div>`:'';
  /* two warnings on the first screen: on the phone the explanations give way, so that the four days stay in sight */
  const tight=box.length>1,short=$('[data-t=intro] .slim');$('.score').classList.toggle('tight',tight);if(tight&&short)short.firstChild.textContent='A fixed rule picks 20 shares a month, on paper, with no real money. ';
  $('#swap').innerHTML=v.phase!=='evening'?'':`<div class="swap"><div><h2>Leaving ${EX}</h2><ul>${OUT.map(r=>`<li><b>${r[0]}</b><span>${r[1]}</span></li>`).join('')}</ul></div><div><h2>Joining ${EX}</h2><ul>${IN.map(r=>`<li><b>${r[0]}</b><span>${r[1]}</span></li>`).join('')}</ul></div></div><p class="out"><a href="../fin_actions/actions.html${LQ[k]?'?list='+LQ[k]+'#tonight':'?day=check'}">The plan, share by share, on Actions ${ico('right')}</a></p><p class="fine">Place: a share\u2019s rank for how strongly and steadily it has risen. 200-day average: its average price over 200 trading days.</p>`;
  /* two by two: the list and the index always over the same days */
  const r=v.ex?'x':'',cell=(key,x)=>`<td>${f1(r+key,sg(x))}</td>`;
  const small=(l,a,b)=>`<tr class="lite"><th scope="row">${l}</th>${a}${b}</tr>`;
  /* the index beside the list is explained once, here */
  const what=L.ix.own?[`The ${L.ix.n} is the nearest index there is: these companies are smaller still.`,`${L.ix.n}, the nearest there is: these companies are smaller still.`]
    :k==='nifty_1000'?[`The market is the ${L.ix.n}, 750 companies: the Nifty 1000\u2019s own index has a history only from January 2027.`,`The market: ${L.ix.n}, until the Nifty 1000 has a history of its own (January 2027).`]
    :[`The market is the ${L.ix.n}, 750 Indian companies: the larger one is, the more it counts.`,`The market: ${L.ix.n}, 750 companies.`];
  /* two figures of ten or more need more room: they stand a little smaller where there is little */
  $('#score').classList.toggle('two-digit',[v.now_,v.idx].some(x=>Math.abs(x)>=9.95));
  $('#score').innerHTML=`<table class="num"><caption class="vh">The list beside the ${L.ix.n}, over the same days</caption><thead><tr><td>${exq}</td><th scope="col"><i class="key yours"></i>The list</th><th scope="col"><i class="key mkt"></i>${L.ix.s.replace(/ (?=\d)/,'<span class="b3"> </span>')}</th></tr></thead><tbody>
    <tr><th scope="row">Since ${day(L.start)}<small>live record</small></th>${cell('list_since',v.now_)}${cell('idx_since',v.idx)}</tr>
    ${small('December so far',cell('list_month',v.mon),cell('idx_month',v.monIdx))}${small(`On ${day(v.asOf,{wd:1})} alone`,cell('list_day',v.dayList),cell('idx_day',v.dayIdx))}</tbody></table>
    <p class="fine"><span class="wide">After trading costs, before tax. ${what[0]}</span><span class="slim">${what[1]}</span></p>`;
  ruler(v,k,fw,exq);
  sure('sure1',`${k==='nifty_1000'?'Under two months is':'Three months is'} too short to judge. On past prices ${tm?'this rule':'the Total Market list\u2019s rule'} <a href="#long-run"><span class="wide">fell ${D.falls.since_october_2021_pct}% at worst since October 2021, ${D.falls.since_july_1999_pct}% since July 1999</span><span class="slim">once fell ${D.falls.since_october_2021_pct}%, on older ones ${D.falls.since_july_1999_pct}%</span></a>.`);
  put('next',v.phase==='late'?`<span class="wideonly">We do not know until the prices arrive. The check, when the rule ranks again, ${newest(v.now)>=W?'was':'is'} due at the close of <b class="nb">${day(W,{wd:1})}</b>; it ${gone(B,v.now)?'was to buy and sell':'buys and sells'} at the close of <b class="nb">${day(B,{wd:1})}</b>.</span>`
    :v.phase==='between'?`<span class="wideonly">The next check, when the rule ranks again, is at the close of <b class="nb">${day(W,{wd:1})}</b>; it buys and sells at the close of <b class="nb">${day(B,{wd:1})}</b>.</span> ${v.ex||bad.length?'':`<span class="wide">On ${date}\u2019s prices <b>no share would leave</b>.</span><span class="slim">On ${date}\u2019s prices no share would leave.</span>`}`
    :`<span class="wideonly">The new list is bought at the close of <b>${day(B,{wd:1})}</b>. The next check is on <b>${day(SCHED[SCHED.indexOf(v.next)+1][0],{wd:1})}</b>.</span>`);
  $('#days').innerHTML=v.days.map(d=>{const s=SCHED.find(x=>x.includes(d)),t=!s?'Nothing':v.phase==='late'?(s[0]===d?(gone(d,v.now)?'The check was due':'The check is due'):gone(d,v.now)?'The trades were due':'Trades due at the close'):s[0]===d?'<span class="wide">Next check at the close</span><span class="slim">Next check: the rule ranks again</span>':v.phase==='between'?'<span class="wide">Trades at the close</span><span class="slim">It buys and sells at the close</span>':'New list bought at the close';
    return `<div${s?' class="on"':''}><span class="d">${WD[dt(d).getUTCDay()].slice(0,3)} <b>${dt(d).getUTCDate()}</b></span><span class="w">${t}</span></div>`}).join('');
  put('stop1',v.late?'<b>That is all we know</b> until new prices arrive.':'<b>That is today.</b> You can stop here.');
  put('done',`<b>That is everything.</b> The next reason to open this page is ${v.phase==='between'?(soonDay(W,v)===day(W)?'the close of '+day(W):wday(W)+'\u2019s close'):v.phase==='late'?'the arrival of new prices':'the close of '+day(B,{wd:1})}.`);
  liveChart(v,L);
}
/* how rare is this fall: four-day falls only, one count everywhere */
function ruler(v,k,fw,exq){
  const lf=r1(v.listFour),i4=v.four_==null?null:r1(v.four_),worse=i4!=null&&lf<i4-.05,tm=k==='total_market';
  const list=lf>=0?`The list rose ${f1('list_four',un(lf))}`:`The list fell ${f1('list_four',un(lf))}`,W4=D.fix.list_fall,T4=D.bad.for_the_list_itself.four_days;
  /* for the Total Market list five past years were worked out; for the other two nothing was */
  const count=-lf>=10?`. Worked out over ${W4.years} past years, falls of 10% or more over four days came ${W4.ten}.`:-lf>=8?`. On past prices, falls of 8% or more over four days came ${W4.eight}.`:-lf>=5?`. On past prices, falls of 5% or more over four days came ${often(T4[1].times_a_year)}.`:', more than the market.';
  const tail=lf>=0||!worse?'.':tm?count:`, ${-lf>=2*-i4?'more than twice as much':'more than the market'}; we have not counted how often it does.`;
  const word=i4==null?'':fw.rank<0?`The market ${i4>0?'rose':'did not fall'}.`:fw.rank>=2?`${fw.say.split('.')[0]}. ${v.one<=-1.5?`On the last day alone: ${sg(v.one)}.`:''}`:worse&&fw.rank===0?fw.say.replace(/^[^.]*\./,'Ordinary for the market.'):fw.say;
  const zones=[['ordinary',0,3,'under 3%'],['bad',3,5,'3 to 5%'],['rare',5,7,'5 to 7%'],['extreme',7,9,'7% or more']],on=i4==null||i4>=0?-1:Math.min(-i4,8.9);
  $('#four').innerHTML=`<h2 class="q">${v.late?`Four trading days to ${day(v.asOf)}`:'The last four trading days'}${exq}</h2>
    <p class="fourfig num"><span><i class="key mkt"></i>${MKT} <b>${f1('idx_four',sg(i4))}</b></span></p>
    <div class="rule4" role="img" aria-label="${i4==null?`The ${MKT}\u2019s fall cannot be placed: its close is missing.`:`Falls over four trading days: under 3% ordinary, 3 to 5% bad, 5 to 7% rare, 7% or more extreme. ${i4<0?`This one, ${un(i4)}, is ${zones.find(z=>-i4>=z[1]&&-i4<z[2]||z[1]===7)[0]}.`:'The market did not fall.'}`}">
      ${on<0?'':`<i class="at" style="left:${(on/9*100).toFixed(1)}%"></i>`}${zones.map(z=>`<span class="${on>=z[1]&&on<z[2]?'in':''}" style="flex:${z[2]-z[1]}"><b>${z[0]}</b><small>${z[3]}</small></span>`).join('')}</div>
    <p class="say">${i4==null?'The index\u2019s close is missing.':word} ${list}${tail}</p>`;
}
function liveChart(v,L){
  const rows=v.line.map(r=>[r[0],r[1]-100,r[2]==null?null:r[2]-100]),n=rows.length,q0=v.real;
  const all=rows.flatMap(r=>[r[1],r[2]]).filter(x=>x!=null),lo=Math.min(...all)-.8,hi=Math.max(...all)+.8;
  const intro=first?' class="draw"':'';first=false;const isEx=i=>i>=q0;
  /* the widest gap is found by the data; check.js compares it with the facts */
  let wi=0;rows.forEach((r,i)=>{if(r[2]!=null&&Math.abs(r[1]-r[2])>Math.abs(rows[wi][1]-rows[wi][2]))wi=i});
  const wg=r1(rows[wi][1]-rows[wi][2]),side=wg<0?'behind':'ahead',now=v.idx==null?null:gapOf(v.now_,v.idx);
  const head=now==null?`${pt(wg)} points ${side} at the widest`:`${pt(wg)} points ${side} on ${longDay(rows[wi][0])}, ${Math.abs(now)<=1?'level '+v.now1:wi===n-1?'the widest so far':`${pt(now)}\u00a0${now<0?'behind':'ahead'} ${v.now1}`}`;
  const host=$('#c-live');
  frame(host,{n,read:'Read the chart day by day',
    label:`The list and the ${L.ix.n} each day since ${day(L.start)}. On ${day(v.asOf)}: the list ${sg(v.now_)}, ${L.ix.n} ${v.idx==null?'missing':sg(v.idx)}. The widest gap was ${pt(wg)} points, the list ${side}, on ${day(rows[wi][0])}.${v.ex?' The last days are an example.':''}`,
    tip:i=>({h:day(rows[i][0],{wd:1})+(isEx(i)?' (example)':''),r:[['var(--yours)',sg(rows[i][1]),'The list'],['var(--mkt)',rows[i][2]==null?NA:sg(rows[i][2]),L.ix.s,'thin']]}),
    cap:`orange between the lines: the list leads. Blue: ${L.ix.w} does.`,
    table:{head:['Close of','The list',L.ix.n],rows:rows.map((r,i)=>[day(r[0],{y:1})+(isEx(i)?' (example)':''),sg(r[1]),r[2]==null?NA:sg(r[2])]).reverse()},
    draw(w,g){
      const sm=w<560,h=sm?272:Math.min(360,Math.max(280,innerHeight*.36)),l=sm?g+40:44,r=sm?g+66:L.ix.own?98:92,t=10,b=sm?44:46;
      const x=i=>l+(w-l-r)*i/(n-1),y=q=>t+(h-t-b)*(hi-q)/(hi-lo);
      let s='';for(let q=Math.ceil(lo/5)*5;q<=hi;q+=5)s+=sm?H(0,w,y(q),q===0?'base':'grid')+T(g,y(q)-4,q===0?'0%':sg(q,0),'num'):H(l,w-r,y(q),q===0?'base':'grid')+T(l-8,y(q)+5,q===0?'0%':sg(q,0),'num','end');
      rows.forEach(([d],i)=>{if(i>5&&i<n-(sm?11:7)&&d.slice(0,7)!==rows[i-1][0].slice(0,7))s+=T(x(i),h-b+20,day(d),'','middle')});
      s+=T(l,h-b+20,day(rows[0][0]))+T(x(n-1),h-b+20,day(rows[n-1][0]),'n','middle');
      /* the last four days: a bracket under the chart, no band */
      s+=`<path d="M${x(n-5).toFixed(1)} ${h-b+27}v5H${x(n-1).toFixed(1)}v-5" style="fill:none;stroke:var(--ink2);stroke-width:1.5"/>`+T(x(n-1),h-b+46,v.late?'four days to '+day(v.asOf):'last four days','','end');
      const A=rows.map((q,i)=>[x(i),y(q[1])]),M=rows.map((q,i)=>q[2]==null?null:[x(i),y(q[2])]);
      /* the gap, filled by who leads; crossings worked out, made-up days left unfilled */
      const runs=[];let run=null;
      for(let i=0;i<Math.min(q0,n)-1;i++){if(!M[i]||!M[i+1])break;const d0=rows[i][1]-rows[i][2],d1=rows[i+1][1]-rows[i+1][2],s0=Math.sign(d0)||Math.sign(d1),s1=Math.sign(d1)||s0;
        const open=g=>{run={g,a:[],m:[]};runs.push(run)};if(!run||run.g!==s0){open(s0);run.a.push(A[i]);run.m.push(M[i])}
        if(s1!==s0){const f=d0/(d0-d1),c=[A[i][0]+(A[i+1][0]-A[i][0])*f,A[i][1]+(A[i+1][1]-A[i][1])*f];run.a.push(c);run.m.push(c);open(s1);run.a.push(c);run.m.push(c)}
        run.a.push(A[i+1]);run.m.push(M[i+1])}
      s+=`<g${intro}>`+runs.map(q=>`<path d="${pathOf([...q.a,...q.m.reverse()])}Z" style="fill:${q.g>0?'var(--yours)':'var(--mkt)'};opacity:${q.g>0?'var(--tint1)':'var(--tint2)'}"/>`).join('');
      /* real days solid, made-up days dotted: never one line */
      const line=(P,c,wd)=>`<path d="${pathOf(P.slice(0,q0))}" style="fill:none;stroke:${c};stroke-width:${wd};stroke-linejoin:round;stroke-linecap:round"/>`+(P.length>q0?`<path class="made" d="${pathOf(P.slice(q0-1))}" style="fill:none;stroke:${c};stroke-width:${wd+.5};stroke-linecap:round;stroke-dasharray:.1 ${wd+3}"/>`:'');
      s+=line(M.filter(Boolean),'var(--mkt)',2.25)+line(A,'var(--yours)',3.5)+'</g>';
      /* the widest gap, named and dated */
      const gx=x(wi),ya=A[wi][1],ym=M[wi][1],low=Math.max(ya,ym),up=Math.min(ya,ym),mid=(ya+ym)/2,F=sm?15:17;
      /* its words go to the first place where they cross neither line: under it, inside the gap, over it */
      const two=[`${pt(wg)} points ${side}`,`widest, ${day(rows[wi][0])}`],tri=[`${pt(wg)} points`,`${side} on`,day(rows[wi][0])],wide=L=>Math.max(L[0].length*F*.455,...L.slice(1).map(q=>q.length*6.6))+3;
      const hits=([x0,x1,y0,y1])=>x0<(sm?0:l)||x1>w-r+4||y1>h-b-1||y0<t-6?99:[A,M].reduce((c,P)=>{for(let i=0;i<n-1;i++){if(!P[i]||!P[i+1])continue;for(let f=0;f<1;f+=.1){const X=P[i][0]+(P[i+1][0]-P[i][0])*f,Y=P[i][1]+(P[i+1][1]-P[i][1])*f;if(X>x0&&X<x1&&Y>y0&&Y<y1)c++}}return c},0);
      const spots=[[two,'middle',gx,low+6],...[mid-20,y(0)+7,y(0)-44].flatMap(Y=>[[two,'start',gx+9,Y],[two,'end',gx-9,Y]]),...[mid-29,y(0)+7,y(0)-62].flatMap(Y=>[[tri,'start',gx+9,Y],[tri,'end',gx-9,Y]]),[two,'middle',gx,up-46]].map(([L,an,X,Y],i)=>{const W=wide(L),x0=an==='middle'?X-W/2:an==='end'?X-W:X;return{L,an,X,Y,c:hits([x0,x0+W,Y,Y+6+L.length*17])+(y(0)>Y&&y(0)<Y+6+L.length*17?.5:0)+i*.01}}).sort((p,q)=>p.c-q.c)[0];
      const cap2=()=>`style="stroke:var(--ink);stroke-width:1.75"`;
      s+=`<g class="note">${VL(gx,up,low,'stroke:var(--ink);stroke-width:1.75')}${[ya,ym].map(q=>H(gx-5,gx+5,q).replace('class="grid"',cap2())).join('')}${spots.c>=1?'':spots.L.map((q,i)=>T(spots.X,spots.Y+F-1+i*17,q,i?'n':'v',spots.an,i?'':`style="font-size:${F}px"`)).join('')}</g>`;
      const a=A.at(-1),m=M.filter(Boolean).at(-1);s+=tip(...m,'var(--mkt)')+tip(...a,'var(--yours)');
      const gap=18;let la=a[1],lb=m[1];if(Math.abs(la-lb)<gap){const c=(la+lb)/2,u=la<=lb?-1:1;la=c+u*gap/2;lb=c-u*gap/2}
      s+=T(x(n-1)+10,la+5,'The list','v','start','style="fill:var(--yours-t)"')+T(x(n-1)+10,lb+5,sm?L.ix.p:L.ix.s,'n','start','style="font-size:15px;fill:var(--mkt-t);font-weight:600"')+'<g class="cur"></g>';
      return{h,svg:s,x,top:t-6,bot:h-b,cur:i=>VL(x(i),t-6,h-b)+(rows[i][2]==null?'':tip(x(i),y(rows[i][2]),'var(--mkt)'))+tip(x(i),y(rows[i][1]),'var(--yours)')};
    }});
  const hd=el('h2','live-head',head+'.');host.prepend(hd);
  const tg=el('p','fine live-tag');tg.innerHTML=`<span class="tag"><svg class="ln"><use href="#k-live"/></svg>Live</span> Earned by the old rules for selling, in force until December 2026.${v.ex?` Live to ${day(D.as_of)}; the dotted end is an example.`:''}`;host.append(tg);
}
