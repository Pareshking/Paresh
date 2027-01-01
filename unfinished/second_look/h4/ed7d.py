def edit(p,pairs):
    s=open(p).read()
    for a,b in pairs:
        assert s.count(a)==1,(p,s.count(a),a[:90]); s=s.replace(a,b)
    open(p,'w').write(s)
edit('src/newlook/lib/stock_words.py',[
 ('''def _paid(w: dict, f: SimpleNamespace, n: str) -> None:
''','''def two_counts(f: SimpleNamespace, t: float | None) -> str:
    """" The 50 times above count the tax of January to March 2026 as it was; ...": of a share with a tax under 0 or over 60 of 100 in its last four quarters, where the
    times of today's price (`t`, price_to_profit) and the profit a share its charts draw (25 of 100 counted there) come to two figures. "" where both read the same."""
    q = f.d["q"][-4:]
    odd = [r["e"] for r in q if r["asfiled"] == "tax" and not r.get("odd")]
    if t is None or not odd or len(q) < 4 or any(r["ex"] is None for r in q):
        return ""
    year = sum(r["ex"] for r in q)
    by_chart = f.price["close"] / year if year > 0 else None
    if by_chart is not None and times(by_chart) == times(t):
        return ""
    said = [quarter(e) + ("" if e[:4] == after[:4] else " " + e[:4]) for e, after in zip(odd, [*odd[1:], "    "])]
    return f" The {times(t)} above count the tax of {join(said) if len(odd) < 3 else number(len(odd)) + ' of these quarters'} as it was; with 25 of 100, as in the charts of its profit, " + \\
        (f"it would be {times(by_chart)}." if by_chart is not None else "these four quarters made a loss.")


def _paid(w: dict, f: SimpleNamespace, n: str) -> None:
'''),
 ('''        w["h8b"] = f"{cap(middle_of(f.sector, 'company'))} costs {times(mid)}." if mid else f"Now {times(t)}."
''','''        w["s8"] += "" if lender else two_counts(f, t)
        w["h8b"] = f"{cap(middle_of(f.sector, 'company'))} costs {times(mid)}." if mid else f"Now {times(t)}."
'''),
])
edit('static/newlook/pages/stock/page.js',[
 ('''   One whose tax was under 0 or over 60 of 100 ('tax') is counted with 25, here as in the years and in the times on top; it is compared with nothing */''',
  '''   One whose tax was under 0 or over 60 of 100 ('tax') is counted with 25, here as in the years, and compared with nothing. The times of a year's profit on top do not do
   so yet: price_to_profit counts such a tax as it was, and the words under "What is paid for it?" name both figures where they part (stock_words.two_counts) */'''),
])
