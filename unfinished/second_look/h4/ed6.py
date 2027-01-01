def edit(p,pairs):
    s=open(p).read()
    for a,b in pairs:
        assert s.count(a)==1,(p,s.count(a),a[:90]); s=s.replace(a,b)
    open(p,'w').write(s)
edit('src/newlook/figures/stock.py',[
 ('''or ("" if g.inputs.unknown is None and not g.unsplit else None),
        notes=''','''or ("" if g.inputs.unknown is None and not g.unsplit else None), unlisted=s not in g.all.printed.columns,
        notes='''),
])
edit('src/newlook/lib/stock_words.py',[
 ('''"; the list of splits is not here" if f.taken is None else "; no split''','''"; the list of splits is not here" if f.taken is None else "; our list of splits and new shares leaves it out" if getattr(f, "unlisted", False) else "; no split'''),
])
