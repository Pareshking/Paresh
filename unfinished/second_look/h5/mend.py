import re
P='static/newlook/pages/backtest/page.js'; s=open(P,encoding='utf-8').read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
# 8: what an average line is
sub("w:'The average line is the mean of its last closes.'","w:'The average line is its average price of the last days, in which recent days count more.'")
# 11: one is no plural
sub("const PCT='%',","/* the words of one and of many */\nconst PL1=(v,w)=>`${v} ${w}${+v===1?'':'s'}`;\nconst PCT='%',")
sub("c:v=>v[0]==='p'?`${v.slice(1)}% of the list`:v+' shares',","c:v=>v[0]==='p'?`${v.slice(1)}% of the list`:PL1(v,'share'),")
sub("`looked at every ${v.slice(1)} trading days`","`looked at every ${v==='d1'?'trading day':v.slice(1)+' trading days'}`")
sub("`at most ${v.slice(1)} shares a sector`","`at most ${PL1(v.slice(1),'share')} a sector`")
sub("in ${num(+(v.split('-')[1]||6))} months`","in ${PL1(num(+(v.split('-')[1]||6)),'month').replace(/^one months/,'one month')}`")
sub("c:v=>`only the ${v} strongest sectors`","c:v=>v==='1'?'only the strongest sector':`only the ${v} strongest sectors`")
sub("c:v=>v==='21'?'the last month left out':`the last ${v} days left out`","c:v=>v==='21'?'the last month left out':v==='1'?'the last day left out':`the last ${v} days left out`")
sub("c:v=>`bought back at most ${v} times`","c:v=>v==='0'?'never bought back after a stop':v==='1'?'bought back at most once':`bought back at most ${v} times`")
sub("c:v=>`sold if no gain after ${v} months`","c:v=>`sold if no gain after ${PL1(v,'month')}`")
sub("c:v=>`held at most ${v} months`","c:v=>`held at most ${PL1(v,'month')}`")
sub("c:v=>`${v} days before buying back`","c:v=>`${PL1(v,'day')} before buying back`")
sub("`Four and a half times ${heldN(d)} shares${","`Four and a half times ${PL1(heldN(d),'share')}${")
# 10: another list brings its own number of shares
sub("const SX=[\n","/* how many shares a list of `n` holds when the reader names no number: 4% of it, at least five (settings.py, _numbers) */\nconst AUTO=n=>n===500?20:Math.max(5,Math.round(n*.04));\nconst SX=[\n")
sub("k==='n500'?'':'From '+v[3]+'. Not one of our 165 changes'","k==='n500'?'':`From ${v[3]}, with ${AUTO(v[1])} shares. Not one of our 165 changes`")
sub("(L[1]===500?20:Math.max(5,Math.round(L[1]*.04)))","AUTO(L[1])")
sub("/* the chips: a set is one, each setting changed is one */\n","""/* another list holds another number of shares unless the reader names one: a change of its own, told and counted as one. `was`: the number without the other list */
const other=d=>(d.ch.list||'n500')!=='n500',was0=d=>heldN({set:d.set,ch:{}}),brings=d=>other(d)&&(d.ch.shares==null||d.ch.shares==='auto')&&heldN(d)!==was0(d);
const moved=(d,s)=>{const v=d.ch[s.id];return s.id==='shares'&&other(d)?brings(d)||v!=null&&v!=='auto'&&v!==String(was0(d)):v!=null&&v!==(over(d)[s.id]??s.d)};
/* the chips: a set is one, each setting changed is one */
""")
sub("...SX.filter(s=>d.ch[s.id]!=null&&d.ch[s.id]!==(over(d)[s.id]??s.d)).map(s=>[s.id,(v=>v===s.d","...SX.filter(s=>moved(d,s)).map(s=>[s.id,s.id==='shares'&&brings(d)?`${heldN(d)} held, not ${was0(d)}`:(v=>v===s.d")
sub("const v=val(d,s.id),ch=d.ch[s.id]!=null&&d.ch[s.id]!==(over(d)[s.id]??s.d),","const v=val(d,s.id),ch=moved(d,s),")
sub("c=n.filter(s=>d.ch[s.id]!=null&&d.ch[s.id]!==(over(d)[s.id]??s.d)).length","c=n.filter(s=>moved(d,s)).length")
sub("All three columns count from there.`);\n","All three columns count from there.`);\n  if(brings(d))N.push(`<b>${heldN(d)} shares are held, not ${was0(d)}:</b> another list brings its own number. To set only the lists side by side, choose ${was0(d)} at “How many shares”.`);\n")
sub("if(b.dataset.off==='set')ST.d.set=null;else delete ST.d.ch[b.dataset.off]}","const k=b.dataset.off,d=ST.d;if(k==='set')d.set=null;else setV(k,k==='shares'&&brings(d)?String(was0(d)):over(d)[k]??SB[k].d)}")
# 9: parts by calmness were tested with up to 10% in a share
sub("['calm','More in the calm ones','size: by inverse volatility']","['calm','More in the calm ones',null,'With up to 10% in one share','size: by inverse volatility']")
sub("const PAIRS={","const PAIRS={'maxshare=10;parts=calm':'size: by inverse volatility',")
sub("function found(s,o){const[v,,t,f]=o;","function found(s,o){const[v,,t,f,pair]=o;")
sub("return[words1(q),p0(q[2])]}return[f||","return[words1(q),p0(q[2])]}if(pair){const q=OW.tries[pair];return[f+': '+words1(q).replace(/^./,c=>c.toLowerCase()),p0(q[2])]}return[f||")
sub("replace('inverse volatility','calmness')","replace('inverse volatility','calmness, up to 10% in a share')")
sub("{chg:'more money in the calm ones, not equal parts',s:['equal parts','more for the calm ones']}","{chg:'more money in the calm ones, up to 10% in a share, not equal parts of 5%',s:['equal parts of 5%','more for the calm ones, up to 10%']}")
# 13: a verdict that says which way both parts point
sub("return['Cannot tell.',why+","return[both&&!edge&&!a!==!b?`Cannot tell for sure, but ${A<0?'behind':'ahead'} both times.`:'Cannot tell.',why+")
# 15: a search without a hit says so
sub("const tab=q=>{$('#t-tries').innerHTML=","const tab=q=>{const H=K.map(c=>[PL[c[0]],cap(VW(c[3])),c[7],c[8]]).filter(x=>!q||x[0].toLowerCase().includes(q));$('#t-tries').innerHTML=")
sub("'</tr></thead><tbody>'+K.map(c=>[PL[c[0]],cap(VW(c[3])),c[7],c[8]]).filter(x=>!q||x[0].toLowerCase().includes(q)).map(x=>'<tr>'+x.map((v,i)=>i?`<td>${v}</td>`:`<th scope=\"row\">${v}</th>`).join('')+'</tr>').join('')+'</tbody>'","'</tr></thead><tbody>'+(H.map(x=>'<tr>'+x.map((v,i)=>i?`<td>${v}</td>`:`<th scope=\"row\">${v}</th>`).join('')+'</tr>').join('')||'<tr><td colspan=\"4\" style=\"text-align:start\">No change by that word. Try another, such as “stop” or “sector”.</td></tr>')+'</tbody>'")
# 16: two side by side
sub("/* ============ 3. KEPT IN THIS BROWSER","""/* the server's results since the page was opened, by the mix and the months that were run: two saved tests are set side by side from them, or from our own runs of a ready set over the whole time */
const GOT={},over2=(d,a,b)=>{const c=cl(d);if(a)c.ch.from=String(a);else delete c.ch.from;if(b!==LAST)c.ch.to=String(b);else delete c.ch.to;return c},
  hold=(d,got)=>{GOT[keyOf(over2(d,...range(d)))]=got},known=c=>{const g=GOT[keyOf(c)];if(g)return solve(c,g);const R=solve(c);return R.full&&['live','set'].includes(R.kind)?R:null};

/* ============ 3. KEPT IN THIS BROWSER""")
sub("run:!!ST.run,done:","run:!!ST.run&&!ST.run.cmp,done:")
sub("if(q.done){const d=unpack(q.done.d).d;ST.done=","if(q.done){const d=unpack(q.done.d).d;hold(d,q.done.got);ST.done=")
sub("function sorry(h,t,b=AGAIN){clearTimeout(clock);ST.run=null;ST.note={c:'warn1',h,t,b};stat();foot();say2(h+' '+t)}","function sorry(h,t,b=AGAIN){clearTimeout(clock);if(ST.run?.cmp)ST.bad=h+' '+t;else ST.note={c:'warn1',h,t,b};ST.run=null;stat();foot();pair();say2(h+' '+t)}")
sub("stat();if(!!was!==!!R.ahead)foot();","stat();if(!!was!==!!R.ahead){foot();pair()}")
sub("if(m.state==='done'){ST.run=null;return finish(R.d,m.result)}","if(m.state==='done'){ST.run=null;hold(R.d,m.result);return R.cmp?both(true):finish(R.d,m.result)}")
sub("  $('#o-res').scrollTop=0;const R=ST.run={d,id:","  $('#o-res').scrollTop=0;start(d)}\nfunction start(d,cmp){const R=ST.run={d,cmp,id:")
sub("addr(pack(d));ownResult();paint();$('#o-res').scrollTop=0;say2(headline(R).join(' '))}","addr(pack(d));ownResult();paint();pair();$('#o-res').scrollTop=0;say2(headline(R).join(' '))}")
i=s.index("/* two saved tests, over the months both cover; a test we hold no figures for says so */"); j=s.index("/* a link that brings tests back */")
s=s[:i]+"""/* two saved tests, over the months both cover, each begun in the first of them, as in a result of its own. One without figures says so, and is run from here: the reader's own press, one after the other */
const mates=()=>{const q=ST.cmp.map(i=>({n:BOX.t[i].n,d:unpack(BOX.t[i].r).d})),r=q.map(x=>range(x.d)),a=Math.max(...r.map(x=>x[0])),b=Math.min(...r.map(x=>x[1]));return{a,b,q:q.map(x=>({...x,c:over2(x.d,a,b)}))}};
const pair=()=>{if(ST.cmp.length===2&&!ST.ask)mineList()};
function cmpTable(){const{a,b,q}=mates();if(b-a<12)return'<p class="fine">These two share less than a year, so they cannot stand side by side.</p>';
  const S=q.map(x=>known(x.c)),no=q.filter((x,i)=>!S[i]).map(x=>`“${esc(x.n)}”`);
  if(no.length)return ST.run?.cmp?`<p class="fine">${ST.run.ahead||ST.run.busy?'Waiting':'Running'}: the figures come here.</p>`:`<p class="fine">${ST.bad?`<b>${ST.bad}</b> `:''}${and(no)} ${no.length>1?'have':'has'} no figures here yet for ${monOf(a+1)} to ${monOf(b)}.</p><p class="oacts">${lk('pair',no.length>1?'Run both':'Run it')}</p>`;
  let us=S.map(R=>R.you||R.live);if(!us.every(u=>u.y5!=null))us=us.map(({y5,fall5,...u})=>u);
  return`<p class="fine">${monOf(a+1)} to ${monOf(b)}, the same months for all.</p>${table({...(S.find(R=>R.got)||S[0]),a,b},us,q.map(x=>x.n))}<p class="fine">Which of two looks better can be luck too. What it could do stands under each result.</p>`}
/* the next of the two that has no figures. A test that came with a link and is run here first is one more that the reader has tried */
function both(ran){const{q}=mates(),x=q.find(x=>!known(x.c));if(ran){q.filter(x=>x!==q.find(y=>!known(y.c))&&known(x.c)).forEach(x=>{const R=solve(x.d);if(counts(R)&&!BOX.c.includes(R.all))BOX.c.push(R.all)});keep()}
  ST.bad='';const B=x?bads(x.c):[];if(B.length)ST.bad='This cannot run. '+B[0][1];else if(x)return start(x.c,true),pair();stat();foot();pair();if(ran&&!x)say2('The two stand side by side.')}
"""+s[j:]
sub("clearTimeout(clock);if(ST.run)send(ST.run,'stop');ST.run=null;ST.note={h:'Stopped.',","clearTimeout(clock);const two=ST.run?.cmp;if(ST.run)send(ST.run,'stop');ST.run=null;if(two){ST.bad='Stopped.';stat();foot();pair();return say2('Stopped.')}ST.note={h:'Stopped.',")
sub("  else if(a==='repl'){","  else if(a==='pair')both();\n  else if(a==='repl'){")
open(P,'w',encoding='utf-8').write(s)
