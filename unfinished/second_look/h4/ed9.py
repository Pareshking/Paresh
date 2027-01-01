def edit(p,pairs):
    s=open(p).read()
    for a,b in pairs:
        assert s.count(a)==1,(p,s.count(a),a[:90]); s=s.replace(a,b)
    open(p,'w').write(s)
edit('src/newlook/lib/changes.py',[
 ('''def words(kind: str, factor: float | None, code: str = "", day=None) -> str:
''','''def shares(factor: float | None) -> Fraction | None:
    """How many shares one became, as the exact part it was announced with (4/3: three became four); None for what is no plain division of shares."""
    if factor is None or factor != factor or factor <= 0:
        return None
    off = lambda q: abs(float(q) * factor - 1)  # noqa: E731
    k = Fraction(1 / factor).limit_denominator(12)
    if off(k) > .002 and off(whole := Fraction(1 / factor).limit_denominator(100)) < 2e-6:
        k = whole           # 17 free shares for 25: 25 became 42, not the near 3 became 5 (S415)
    return None if off(k) > .01 else k


def of_one_day(rows: list[dict]) -> dict[tuple[str, str], list[tuple[str, float]]]:
    """{(code, day): [(kind, factor), ...]} of the days on which a share was split and gave free shares too (Bosch, 23 December 2026: 10 rupees to 2, and three for
    one): from NSE's list the site holds, and from `rows`, the nightly check's, for the days after it."""
    from src.loaders import nse_prices
    from src.loaders.nse_bundle import classify_purpose
    each: dict[tuple[str, str], dict[str, float]] = {}
    try:
        a = pd.read_parquet(nse_prices.DIR / "actions.parquet", columns=["symbol", "kind", "ex_date", "price_factor"])
        for r in a[a["kind"].isin(["split", "bonus"])].itertuples():
            each.setdefault((r.symbol, str(r.ex_date)[:10]), {})[r.kind] = float(r.price_factor)
    except (OSError, ValueError):
        pass
    for r in rows:
        for what in map(classify_purpose, r.get("terms") or []):
            if what["kind"] in ("split", "bonus"):
                each.setdefault((r["symbol"], str(r.get("session") or r["ex_date"])[:10]), {})[what["kind"]] = float(what["price_factor"])
    return {k: [(kind, v[kind]) for kind in ("split", "bonus")] for k, v in each.items() if len(v) == 2 and all(f == f for f in v.values())}


def words(kind: str, factor: float | None, code: str = "", day=None) -> str:
'''),
 ('''    if kind not in ("split", "bonus", "consolidation") or factor is None or factor != factor or factor <= 0:
        return ""
    off = lambda q: abs(float(q) * factor - 1)  # noqa: E731
    k = Fraction(1 / factor).limit_denominator(12)
    if off(k) > .002 and off(whole := Fraction(1 / factor).limit_denominator(100)) < 2e-6:
        k = whole           # 17 free shares for 25: 25 became 42, not the near 3 became 5 (S415)
    if off(k) > .01:
        return ""
''','''    k = shares(factor) if kind in ("split", "bonus", "consolidation") else None
    if k is None:
        return ""
'''),
])
edit('src/newlook/figures/stock.py',[
 ('''num(r.factor, 4), r.status] for r in c''','''num(r.factor, 6), r.status] for r in c'''),
 ('''    for d, kind, factor, status in changed(g, s):
        if kind in OLD_CHANGES and status == "ok" and pd.Timestamp(d) >= p.index[0]:
            factor = own_factor(g, s, p, d, factor) if kind in MEASURED else factor
            what = text.get(kind, kind)
            if kind in ("split", "bonus") and factor:
                many = 1 / factor
                what = f"{'A split' if kind == 'split' else 'Free shares'}: one share became {stock_words.number(round(many)) if abs(many - round(many)) < .02 else f'{many:.2f}'}"
            out.append([d, what + (f". Older''','''    for d, day_kind, day_factor, status in changed(g, s):
        if day_kind not in OLD_CHANGES or status != "ok" or pd.Timestamp(d) < p.index[0]:
            continue
        two = getattr(g, "same_day", {}).get((s, d), [])             # a split and free shares on one day are two lines, each with its own terms (Bosch)
        for kind, factor in two if day_factor and two and abs(two[0][1] * two[1][1] / day_factor - 1) < .01 else [(day_kind, day_factor)]:
            factor = own_factor(g, s, p, d, factor) if kind in MEASURED else factor
            what, many = text.get(kind, kind), changes.shares(factor) if kind in ("split", "bonus") else None
            if many:
                one_, n_ = many.denominator, stock_words.number(many.numerator)
                what += f": {'one share' if one_ == 1 else stock_words.number(one_) + ' shares'} became {n_}"
            out.append([d, what + (f". Older'''),
 ('''    unsplit: bool = False               # nobody knows of a split
''','''    unsplit: bool = False               # nobody knows of a split
    same_day: dict = field(default_factory=dict)        # a split and free shares of one day (changes.of_one_day)
'''),
 ('''unsplit=to_ is None, worth=''','''unsplit=to_ is None, same_day=changes.of_one_day(changes.rows_of(day)), worth='''),
])
