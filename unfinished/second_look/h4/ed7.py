p='src/newlook/lib/price_to_profit.py'; s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
rep('''                    if abs(other - usual) >= 2 * abs(core - usual) and (y is None or abs(core - y) <= abs(other - y)):
                        other = core
            rows.append((core, min(core, other), max(core, other), b if even and not always else core))
''','''                    if abs(other - usual) >= 2 * abs(core - usual) and (y is None or abs(core - y) <= abs(other - y)):
                        other = core
            if (rule := getattr(r, "rule", None)) is not None and _good(rule):      # a tax under 0 or over 60 in 100: the one rule's count, as in the pictures of the stock page (Madhya Bharat, March 2026)
                other = rule if core == other == b != a else a
                rows.append((rule, rule, rule, a) if even else (rule, min(rule, other), max(rule, other), rule))
                continue
            rows.append((core, min(core, other), max(core, other), b if even and not always else core))
''')
rep('''        """Each quarter's profit without other income, its second way when that one is as near, and the usual-tax way."""
''','''        """Each quarter's profit without other income, its second way when that one is as near, and the usual-tax way. Of a quarter with an odd tax (`rule`,
        from `table`) the profit is the one rule's (profits.odd_rows), and the count with the tax as it was is the second way."""
''')
rep('''    rows = x.quarters[x.quarters["symbol"].isin(want)]
    if "f_net" in rows:
''','''    rows = x.quarters[x.quarters["symbol"].isin(want)]
    if (odd := profits.odd_rows(rows)).any():
        each = profits.counted(rows, odd)
        rows = rows.assign(rule=each["core"].where(each["told"], each["ours"]).where(odd))
    if "f_net" in rows:
''')
rep('''sold businesses go too, companies held''','''sold businesses go too, companies held''') if '''sold businesses go too, companies held''' in s else None
open(p,'w').write(s)
p='src/newlook/lib/profits.py'; s=open(p).read()
rep('''def odd_tax(q: pd.DataFrame, end: pd.Timestamp | None) -> pd.DataFrame:
''','''def odd_rows(q: pd.DataFrame) -> pd.Series:
    """Which rows of `q` (read) had a tax under 0 or over 60 of 100, finance left out: for those the one profit rule counts the usual 25."""
    rate = q["tax_pct"] / 100
    if "f_net" in q:
        rate = filing_lines(q)["rate"].fillna(rate)
    return ~q["sales_label"].astype(str).str.lower().str.startswith("revenue") & rate.notna() & ~rate.between(*SOUND)


def odd_tax(q: pd.DataFrame, end: pd.Timestamp | None) -> pd.DataFrame:
''')
rep('''    two = q[q["quarter_end"].isin([end, year_before(end)]) & ~q["sales_label"].astype(str).str.lower().str.startswith("revenue")]
    rate = two["tax_pct"] / 100
    if "f_net" in two:
        rate = filing_lines(two)["rate"].fillna(rate)
    return two[rate.notna() & ~rate.between(*SOUND)]
''','''    two = q[q["quarter_end"].isin([end, year_before(end)])]
    return two[odd_rows(two)]
''')
open(p,'w').write(s)
