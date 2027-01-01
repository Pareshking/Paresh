def edit(p,pairs):
    s=open(p).read()
    for a,b in pairs:
        assert s.count(a)==1,(p,s.count(a),a[:90]); s=s.replace(a,b)
    open(p,'w').write(s)
edit('src/newlook/lib/price_to_profit.py',[
 ('''f"{r.quarter_end:%Y-%m-%d}": k - v / q for r, k, v, q in zip(z, e, gone(core), n)}          # what `c` adds up: the stock page tells by it why its charts come to another figure''',
  '''f"{r.quarter_end:%Y-%m-%d}": (k - v / q, w) for r, k, v, q, w in zip(z, e, gone(core), n, core)}      # what `c` adds up, and the whole group's: the stock page tells by it why its charts come to another figure'''),
])
edit('src/newlook/lib/stock_words.py',[
 ('''    odd = [r for r in q if r["asfiled"] == "tax" and not r.get("odd")]
    if odd and told(sum(each.values()) + sum(r["ex"] - each[r["e"]] for r in odd)) != times(t):
''','''    # the tax is the cause where the whole group's profit of that quarter is another one too, by more than whole crores round it
    odd = [r for r in q if r["asfiled"] == "tax" and not r.get("odd") and abs(r["x"] - each[r["e"]][1]) > .51]
    if odd and told(sum(v for v, _ in each.values()) + sum(r["ex"] - each[r["e"]][0] for r in odd)) != times(t):
'''),
])
