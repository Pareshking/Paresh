def edit(p,pairs):
    s=open(p).read()
    for a,b in pairs:
        assert s.count(a)==1,(p,s.count(a),a[:90]); s=s.replace(a,b)
    open(p,'w').write(s)
edit('src/newlook/figures/stock.py',[
 ('''(`asfiled`: its tax says nothing; `odd`:''','''(`asfiled`: "tax" where its tax was under 0 or over 60 of 100 and the one profit rule counted 25, True where its business cannot be told at all; `odd`:'''),
 ('''        def without(x, comparable: bool, share, net=net, eps=eps, sales=sales) -> dict:
            if share and share * x < 0 < eps * net and abs(net) < 5 and not net % 1:
                comparable = False          # of''','''        def without(x, comparable: bool, share, net=net, eps=eps, sales=sales) -> dict:
            mark = False if comparable else "tax" if x == x and r.other_income == r.other_income else True
            if share and share * x < 0 < eps * net and abs(net) < 5 and not net % 1:
                mark = True                 # of'''),
 ('''"asfiled": bool(lender or not comparable)}
        ours''','''"asfiled": True if lender else mark}
        ours'''),
])
edit('src/newlook/lib/company.py',[
 ('''        one = {"e": name''','''        mark = False if comparable else "tax" if _ok(r.tax_pct) and _ok(r.other_income) and _ok(x) else True          # as figures/stock.py marks a quarter
        one = {"e": name'''),
 ('''"asfiled": bool(lender or not comparable), "m"''','''"asfiled": True if lender else mark, "m"'''),
])
edit('static/newlook/pages/stock/page.js',[
 ('''/* what is drawn and said of a quarter or a year: [the business's figure, the filed one]. What stands as filed (`asfiled`, figures/stock.py) has one figure, the filed one: what its business made of it cannot be told */
const drawn=(r,k)=>{const v=val(r,k);return r.asfiled?[v[1],v[1]]:v};''','''/* what is drawn and said of a quarter or a year: [the business's figure, the filed one]. What stands as filed (`asfiled`, figures/stock.py) has one figure, the filed one: what its business made of it cannot be told.
   One whose tax was under 0 or over 60 of 100 ('tax') is counted with 25, here as in the years and in the times on top; it is compared with nothing */
const asf=r=>!!r.asfiled&&(r.asfiled!=='tax'||!!r.odd),drawn=(r,k)=>{const v=val(r,k);return asf(r)?[v[1],v[1]]:v};'''),
 ('''nc(r)?'as filed; not compared':r.asfiled?'as filed':'from the business',''','''asf(r)?nc(r)?'as filed; not compared':'as filed':nc(r)?'from the business, with 25% for tax; not compared':'from the business','''),
 ('''if(k!=='sales'&&!r.asfiled)x.push([HAT,fm(b-a),OI,'hx']''','''if(k!=='sales'&&!asf(r))x.push([HAT,fm(b-a),nc(r)?'other income, one-off costs and the odd tax':OI,'hx']'''),
 ('''...(bank?[]:[r.asfiled?NA:n0''','''...(bank?[]:[asf(r)?NA:n0'''),
 ('''q=k==='sales'||r.asfiled?[fm(a),NA''','''q=k==='sales'||asf(r)?[fm(a),NA'''),
 ('''rows[i].asfiled?Math.max(0,b):''','''asf(rows[i])?Math.max(0,b):'''),
 (''',f=r.asfiled?b:a,A=y''',''',f=a,A=y'''),
 ('''if(!r.asfiled&&k!=='sales'&&b-a>0)''','''if(!asf(r)&&k!=='sales'&&b-a>0)'''),
 ('''  if(strip)out.push(`full is the business, dotted is ${OI}, together the profit as filed.`+(rows.some(r=>!r.asfiled&&val(r,k)[1]-val(r,k)[0]<-.004)?' Where the costs were larger there are no dots, and the profit as filed is lower.':''));''',
  '''  const less=strip?rows.filter(r=>!asf(r)&&val(r,k)[1]-val(r,k)[0]<-.004):[];
  if(strip)out.push(`full is the business, dotted is ${OI}, together the profit as filed.`+(less.length?` Where the costs${less.some(nc)?' or the tax':''} were larger there are no dots, and the profit as filed is lower.`:''));'''),
 ('''o2=of_.filter(r=>!r.odd),said=''','''o2=of_.filter(r=>!r.odd&&!asf(r)),o3=of_.filter(r=>!r.odd&&asf(r)),these=o=>o.length>2?cap(num(o.length))+' of these '+(isQ?'quarters':'years'):cap(and(o.map(said))),said='''),
 ('''    if(o2.length)out.push((o2.length>2?cap(num(o2.length))+' of these '+(isQ?'quarters':'years'):cap(and(o2.map(said))))+(o2.length>1?' stand':' stands')+' as filed, the tax being under 0 or over 60 of 100, so nothing is compared with '+(o2.length>1?'them.':'it.'))}''',
  '''    if(o2.length)out.push(these(o2)+` had a tax under 0 or over 60 of 100: ${strip?'the full part counts':'we count'} 25 of 100 there, and nothing is compared with ${o2.length>1?'them':'it'}.`);
    if(o3.length)out.push(these(o3)+(o3.length>1?' stand':' stands')+' as filed: what the business alone made cannot be told, so nothing is compared with '+(o3.length>1?'them.':'it.'))}'''),
])
