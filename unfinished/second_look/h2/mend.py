import re
R='/tmp/claude-0/s/023438141657/scratchpad/wm1/'
def ed(f,*ab):
    t=open(R+f,encoding='utf-8').read()
    for a,b in ab:
        assert t.count(a)==1,(f,t.count(a),a[:70]); t=t.replace(a,b)
    open(R+f,'w',encoding='utf-8').write(t)
S='static/newlook/pages/sectors/page.js'
ed(S,
 # row 2
 ("lt:`The sector in ${HELD.told}, and without its largest`","lt:()=>`The ${lv==='sector'?'sector':'industry'} in ${HELD.told}, and without its largest`"),
 ("sy:o=>`${amp(co(o.big[0]))}<span>: ${o.n===1?'the only company in it now':o.big[2]==null?NA:pcs(o.big[2])+'; without it '+(o.big[3]==null?'nothing is left':pcs(o.big[3]))}</span>`",
  "sy:o=>{const c=amp(co(o.big[0]));return o.n===1?`${c}<span>: the only company in it now</span>`:o.big[2]==null?`${c}<span>: ${NA}</span>`:`The ${lv==='sector'?'sector':'industry'} ${pcs(o.big[2])}<span>; without ${c} ${o.big[3]==null?'nothing is left':pcs(o.big[3])}</span>`}"),
 ("$('#lh .lt').textContent=o.lt;","$('#lh .lt').textContent=typeof o.lt==='function'?o.lt():o.lt;"),
 # row 3
 ("PAR={};Object.keys(G.sector).forEach(s=>{const own=new Set(G.sector[s].sy);Object.entries(G.industry).forEach(([i,o])=>{if(own.has(o.sy[0]))(PAR[i]=s)})});",
  "PAR={},ELSE={};/* the sector most companies of an industry are in, and how many of them are in another: the exchange's two lists do not always agree */\n{const at={};Object.keys(G.sector).forEach(s=>G.sector[s].sy.forEach(x=>at[x]=s));Object.entries(G.industry).forEach(([i,o])=>{const n={};o.sy.forEach(x=>{if(at[x])n[at[x]]=(n[at[x]]||0)+1});const by=Object.keys(n).sort((a,b)=>n[b]-n[a]);if(by.length){PAR[i]=by[0];ELSE[i]=by.slice(1).map(s=>[s,n[s]])}})}"),
 ("?', part of '+low(SEC[PAR[k]]):'';","?', part of '+low(SEC[PAR[k]]):'',apart=(k,l)=>l==='sector'||!ELSE[k]?'':ELSE[k].map(([s,n])=>`, ${num(n)} of them in the sector ${low(SEC[s])}`).join('');"),
 ("<span class=\"wh\">${of(k,l)}</span>","<span class=\"wh\">${of(k,l)}${apart(k,l)}</span>"),
 # row 7
 ("'middle company'+(alone(k)?'; through one company':bigger(k)?'; ahead by value':smaller(k)?'; behind by value':'')","'middle company; the sector '+(alone(k)?'did better, through one company':bigger(k)?'did better':smaller(k)?'did worse':'did about the same')"),
)
# row 4
ed(S,("/* under the list by strength: how much of the order is luck. The same companies dealt out blind into as many groups of the same sizes (HELD.deal) */\n","/* under the list by strength: how much of the order is luck. The same companies dealt out blind into as many groups of the same sizes (HELD.deal): each end beside the\n   lead it was tested against. Two figures that read the same in whole points get a decimal, so that the words and the figures agree */\n"))
t=open(R+S,encoding='utf-8').read();i=t.index("const orderSay=");j=t.index("\n",i)
t=t[:i]+"""const orderSay=l=>{const d=HELD.deal?.[l];if(!d||d.best==null||d.first==null)return'';const a=d.first_holds,b=d.last_holds,n=Math.round(d.best),two=p=>{const q=p.map(Math.abs),k=[0,1,2].find(k=>q[0].toFixed(k)!==q[1].toFixed(k))??2;return q.map(v=>v.toFixed(k))},[f,fx]=two(d.first),[z,zx]=two(d.last);
 return`<b>How sure?</b> ${a&&b?'The two ends hold.':a?'The first place holds, the last does not.':b?'The last place holds, the first does not.':'Not even the two ends are sure.'} If the companies were dealt out blind, the best of ${d.groups} would still lead by about ${n} point${n===1?'':'s'}, and once in twenty times by more than ${fx}; the first here leads by ${f}. The last would trail by more than ${zx} once in twenty times; here it trails by ${z}. Do not read an order into the ${a&&b?'middle':a||b?'rest':'list'}.`};"""+t[j:]
open(R+S,'w',encoding='utf-8').write(t)
ed('src/newlook/lib/sector_counts.py',
 ("""how far the best group then leads, and whether the first and the last
    place of the real groups reach further than all but one deal in twenty.\"\"\"""","""how far the best group then leads, and whether the first and the last
    place of the real groups reach further than all but one deal in twenty: `first` and `last` are [the real lead, the lead it was tested against].\"\"\""""),
 ("""    return {"groups": len(sizes), "best": to_show(np.median(best)), "last": to_show(np.median(last)), "first_holds": bool(max(leads) > np.quantile(best, .95)),
            "last_holds": bool(min(leads) < np.quantile(last, .05))}""","""    first, end = [max(leads), float(np.quantile(best, .95))], [min(leads), float(np.quantile(last, .05))]
    return {"groups": len(sizes), "best": to_show(np.median(best)), "first": [to_show(v, 4) for v in first], "last": [to_show(v, 4) for v in end], "first_holds": bool(first[0] > first[1]),
            "last_holds": bool(end[0] < end[1])}"""))
# row 8
I='static/newlook/pages/indices/page.js'
ed(I,("YR=Array.from({length:10},(_,i)=>YEAR-9+i),P=ST.flatMap","Y0=Math.min(...ST.flatMap(s=>Object.keys(HELD.cal[s]))),YR=Array.from({length:YEAR-Y0+1},(_,i)=>Y0+i),P=ST.flatMap"),
 ("c=(w-g-nw)/10,R=big?84:66","c=(w-g-nw)/YR.length,R=big?84:66"))
ed('static/newlook/theme.css',
 (".scroll thead th{position:sticky;inset-block-start:0;background:var(--bg);font-weight:var(--w-name)}",
  """.scroll thead :is(th,td){position:sticky;inset-block-start:0;background:var(--bg);font-weight:var(--w-name);z-index:2}
/* pushed sideways, the names stay: a figure without its name says nothing. On a phone a long name takes two lines, so that it leaves room for the figures */
.scroll tr>:first-child:not([colspan]){position:sticky;inset-inline-start:0;background:var(--bg);z-index:1}.scroll thead tr>:first-child:not([colspan]){z-index:3}
@media (max-width:47.99em){.scroll tr>:first-child:not([colspan]){white-space:normal;max-inline-size:9.5rem;line-height:1.2}}"""))
