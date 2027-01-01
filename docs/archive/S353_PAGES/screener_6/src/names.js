/* ---------- the search for a name: the rules of Watchlist, Data and Guide (small_pages/src/family.js), so that both can be one file later. Knows no page.
   Ltd, Limited, The and India may stand or not; & is "and"; first the exact code or name, then a name that begins with the word, then old codes and old names, then a later word of a name.
   A word is never found across two words ("rcom" is not in "Motor Company") ---------- */
const plainN=t=>t.toLowerCase().replace(/&/g,'and').replace(/[^a-z0-9]/g,''),wordsN=t=>t.toLowerCase().replace(/&/g,' and ').replace(/[.'\u2019]/g,'').replace(/[^a-z0-9]+/g,' ').trim();
const bareN=t=>{let w=wordsN(t).replace(/^the /,'');for(let q;(q=w.replace(/ (private limited|pvt ltd|limited|ltd|lim|limi|limit|limite)$/,''))!==w;)w=q;return w};
/* rows: [code, name] of every share, the larger company first, those without a place last. X: {nick, full, on, oc} from names.py */
function hunter(rows,X){
  const all=rows.map(([k,n])=>({k,c:plainN(k),n:bareN(n),p:plainN(bareN(n))})),at=new Map(all.map((a,i)=>[a.k,i])),also=[...X.nick,...X.full].filter(a=>at.has(a[1])).map(([n,k])=>({k,n:bareN(n),p:plainN(bareN(n))})),
    past=[...X.on.map(([n,k,d])=>({k,o:n,d,n:bareN(n),p:plainN(bareN(n)),t:'name'})),...X.oc.map(([c,k,d])=>({k,o:c,d,n:'',p:plainN(c),t:'code'}))].filter(a=>at.has(a.k)),noIndia=w=>w.replace(/ (india|of india)$/,'');
  return raw=>{
    const w=bareN(raw),q=plainN(w),O=[],S=new Set(),add=(k,was)=>{if(!S.has(k)){S.add(k);O.push({k,was})}},big=(a,b)=>at.get(a.k)-at.get(b.k);if(!q)return O;
    const pass=(w,q)=>{
      all.forEach(a=>a.c===q&&add(a.k));[...all,...also].filter(a=>a.p===q).sort(big).forEach(a=>add(a.k));past.filter(a=>a.p===q).forEach(a=>add(a.k,a));
      const st=[...all.filter(a=>a.c.startsWith(q)||a.n.startsWith(w)||q.length>2&&a.p.startsWith(q)),...also.filter(a=>a.n.startsWith(w)||q.length>2&&a.p.startsWith(q))].sort(big);
      /* a whole word before a part of one: "Vedanta" before "Vedantaland", "ITC" before "ITCONS" */
      st.filter(a=>(a.n+' ').startsWith(w+' ')).forEach(a=>add(a.k));st.forEach(a=>add(a.k));
      if(q.length>1)past.filter(a=>a.n?a.n.startsWith(w):q.length>3&&a.p.startsWith(q)).forEach(a=>add(a.k,a));
      if(q.length>1){const l=[...all,...also].filter(a=>a.n.includes(' '+w)).sort(big);l.forEach(a=>add(a.k));
        const ws=w.split(' ');if(ws.length>1)[...all,...also].filter(a=>ws.every(x=>(' '+a.n).includes(' '+x))).sort(big).forEach(a=>add(a.k))}
    };
    pass(w,q);const v=noIndia(w);if(!O.length&&v!==w)pass(v,plainN(v));return O}
}
