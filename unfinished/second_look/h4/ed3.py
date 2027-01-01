def edit(p,pairs):
    s=open(p).read()
    for a,b in pairs:
        assert s.count(a)==1,(p,s.count(a),a[:90]); s=s.replace(a,b)
    open(p,'w').write(s)
edit('src/newlook/lib/paid.py',[
 ('''def year(code: str, paid: pd.DataFrame,''','''def against_today(paid: pd.DataFrame, changes: pd.DataFrame, day: pd.Timestamp) -> tuple[float, float] | None:
    """(the rupees of a year as they stand against today's price, those of them paid before a part of the company left it, as they were paid). A payment of
    the larger company counts by the part of its price that was left, as its older prices do (Vedanta: 11 rupees of March 2026, when a share cost 649; 271 after
    the split-off of April). None where no part left it after a payment, or how much of the price was left is not known."""
    c = changes[(changes["date"] > day - pd.DateOffset(years=1)) & (changes["date"] <= day) & (changes["status"] == "ok")]
    left = c[c["kind"] == "demerger"]
    before = paid[[any(t > d for t in left["date"]) for d in paid["date"]]] if len(left) else paid[:0]
    if before.empty or left["factor"].isna().any():
        return None
    then = lambda d, kinds: float(np.prod([f for t, k, f in zip(c["date"], c["kind"], c["factor"]) if t > d and k in kinds and f == f]))  # noqa: E731
    return float(sum(r * then(d, (*COUNT, "demerger")) for d, r in zip(paid["date"], paid["rupees"]))), float(sum(r * then(d, COUNT) for d, r in zip(before["date"], before["rupees"])))


def year(code: str, paid: pd.DataFrame,'''),
])
edit('src/newlook/figures/data.py',[
 ('''    part = [v[0] / cmp_[s] * 100 for s, v in paid_of.items() if group[s] == 0 and v[0] is not None and s in here]      # of today's price
''','''    lowered = {s: x[0] for s, g in pays.groupby("code") if s in paid_of and (x := paid.against_today(g, by.get(s, none), day))}
    part = [lowered.get(s, v[0]) / cmp_[s] * 100 for s, v in paid_of.items() if group[s] == 0 and v[0] is not None and s in here]      # of today's price
'''),
])
edit('src/newlook/figures/stock.py',[
 ('''def dividends(g: Ground, s: str, p: pd.Series) -> dict:
''','''def own_factor(g: Ground, s: str, p: pd.Series, day, factor: float | None) -> float | None:
    """What a close from before a part was split off (or new shares were offered) counts in the line of this page: the step between our closes and the exchange's
    printed ones over that day. Where the two ways of measuring it differ, the page tells the one it draws (Vedanta: 0.362, by the exchange's two closes 0.351)."""
    x = g.all.printed[s].dropna() if s in g.all.printed.columns else None
    k = None if x is None else (p / x).dropna()
    a, b = (None, None) if k is None else (k[:pd.Timestamp(day) - pd.Timedelta(days=1)], k[pd.Timestamp(day):])
    if k is None or not len(a) or not len(b) or (b.index[0] - a.index[-1]).days > 10:
        return factor
    own = float(a.iloc[-1] / b.iloc[0])
    return own if own < 1.02 and (not factor or factor != factor or abs(own / factor - 1) < .15) else factor


MEASURED = ("demerger", "scheme", "rights")     # what of the price was left is measured; of a split and of free shares it is announced


def dividends(g: Ground, s: str, p: pd.Series) -> dict:
'''),
 ('''    return {"year": [shown(v, 2) if isinstance(v, float) else v for v in y],''','''    measured = c.assign(factor=[own_factor(g, s, p, r.date, r.factor) if r.kind in MEASURED else r.factor for r in c.itertuples()]) if len(c) else c
    return {"today": paid.against_today(d, measured, g.all.day), "year": [shown(v, 2) if isinstance(v, float) else v for v in y],'''),
 ('''        if kind in OLD_CHANGES and status == "ok" and pd.Timestamp(d) >= p.index[0]:
''','''        if kind in OLD_CHANGES and status == "ok" and pd.Timestamp(d) >= p.index[0]:
            factor = own_factor(g, s, p, d, factor) if kind in MEASURED else factor
'''),
])
edit('src/newlook/lib/stock_words.py',[
 ('''        paid, part = float(f.pay["year"][0]), float(f.pay["year"][0]) / f.price["close"] * 100
        if part >= 2:
            w["divi"] = f"<b>It paid {rup(paid, 0 if paid.is_integer() else 2)} a share in twelve months,</b> {part:.1f}% of today\\u2019s price."
''','''        paid, left = float(f.pay["year"][0]), f.pay.get("today")
        part, some = (left[0] if left else paid) / f.price["close"] * 100, lambda v: rup(v, 0 if round(v, 2).is_integer() else 2)
        if part >= 2:
            w["divi"] = f"<b>It paid {some(paid)} a share in twelve months,</b> " + (f"{part:.1f}% of today\\u2019s price." if not left else
                f"{'all' if abs(left[1] - paid) < .005 else some(left[1])} of it before a part of the company left. Lowered for that as the older prices are, it is {some(left[0])}, {part:.1f}% of today\\u2019s price.")
'''),
])
