def edit(p,pairs):
    s=open(p).read()
    for a,b in pairs:
        assert s.count(a)==1,(p,s.count(a),a[:90]); s=s.replace(a,b)
    open(p,'w').write(s)
edit('src/newlook/figures/stock.py',[
 ('''    for d, day_kind, day_factor, status in changed(g, s):
        if day_kind not in OLD_CHANGES or status != "ok" or pd.Timestamp(d) < p.index[0]:
            continue
        two = getattr(g, "same_day", {}).get((s, d), [])             # a split and free shares on one day are two lines, each with its own terms (Bosch)
        for kind, factor in two if day_factor and two and abs(two[0][1] * two[1][1] / day_factor - 1) < .01 else [(day_kind, day_factor)]:
            factor = own_factor(g, s, p, d, factor) if kind in MEASURED else factor
            what, many = text.get(kind, kind), changes.shares(factor) if kind in ("split", "bonus") else None
            if many:
                one_, n_ = many.denominator, stock_words.number(many.numerator)
                what += f": {'one share' if one_ == 1 else stock_words.number(one_) + ' shares'} became {n_}"
            out.append([d, what + (f". Older prices count \\u00d7 {factor:.3f}." if factor and factor == factor else ".")])
''','''    def told(kind: str, factor: float | None) -> str:
        many = changes.shares(factor) if kind in ("split", "bonus") else None
        return text.get(kind, kind) + (f": {stock_words.number(many.denominator)} share{'s' if many.denominator > 1 else ''} became {stock_words.number(many.numerator)}" if many else "")
    for d, kind, factor, status in changed(g, s):
        if kind in OLD_CHANGES and status == "ok" and pd.Timestamp(d) >= p.index[0]:
            factor = own_factor(g, s, p, d, factor) if kind in MEASURED else factor
            two = getattr(g, "same_day", {}).get((s, d), [])             # a split and free shares on one day are two lines, each with its own terms (Bosch)
            two = two if two and factor and abs(two[0][1] * two[1][1] / factor - 1) < .01 else []
            out.append([d, ".<br>".join(told(*k) for k in two or [(kind, factor)]) + (f". {'Together older' if two else 'Older'} prices count \\u00d7 {factor:.3f}." if factor and factor == factor else ".")])
'''),
])
