def edit(p,pairs):
    s=open(p).read()
    for a,b in pairs:
        assert s.count(a)==1,(p,s.count(a),a[:90]); s=s.replace(a,b)
    open(p,'w').write(s)
edit('src/newlook/lib/price_to_profit.py',[
 ('''        o["business_a_share"] = c
        ways''','''        o["business_a_share"] = c
        o["each"] = {f"{r.quarter_end:%Y-%m-%d}": k - v / q for r, k, v, q in zip(z, e, gone(core), n)}          # what `c` adds up: the stock page tells by it why its charts come to another figure
        ways'''),
])
edit('src/newlook/figures/stock.py',[
 ('''earn=e, paid=paid_, check''','''earn=e, paid=paid_, each=exact["each"] if exact is not None and isinstance(exact.get("each"), dict) else {}, check'''),
])
s=open('src/newlook/lib/stock_words.py').read()
i=s.index('def two_counts('); j=s.index('def _paid(',i)
s=s[:i]+'''def two_counts(f: SimpleNamespace, t: float | None) -> str:
    """The one sentence of a share whose times of today's price (`t`, by price_to_profit: each quarter's part in `f.each`) and whose profit a share in the charts of this page
    come to two figures. A tax under 0 or over 60 of 100 is the one cause (Madhya Bharat: 50 and 62; gone by itself once both count it alike), a tax of 35 to 60 or the part of
    outside owners the other (Raymond Lifestyle: 470 and 239). "" where both read the same."""
    q, each = f.d["q"][-4:], getattr(f, "each", None) or {}
    if t is None or len(q) < 4 or any(r["ex"] is None or r["e"] not in each for r in q):
        return ""
    close, year = f.price["close"], sum(r["ex"] for r in q)
    told = lambda profit: times(close / profit) if profit > 0 else "a loss"  # noqa: E731
    by_chart = told(year)
    if by_chart == times(t):
        return ""
    it = f"it would be {by_chart}" if year > 0 else "these four quarters made a loss"
    odd = [r for r in q if r["asfiled"] == "tax" and not r.get("odd")]
    if odd and told(sum(each.values()) + sum(r["ex"] - each[r["e"]] for r in odd)) != times(t):
        ends = [r["e"] for r in odd]
        said = [quarter(e) + ("" if e[:4] == after[:4] else " " + e[:4]) for e, after in zip(ends, [*ends[1:], "    "])]
        return f" The {times(t)} above count the tax of {and_(said) if len(ends) < 3 else number(len(ends)) + ' of these quarters'} as it was; by the charts of its profit, which count 25 of 100 there, {it}."
    return f" By the charts of its profit {it}: the two take other income out in slightly different ways, in its tax and in what of it belongs to outside owners." \\
        if year <= 0 or abs(close / year / t - 1) > .01 else ""


'''+s[j:]
open('src/newlook/lib/stock_words.py','w').write(s)
