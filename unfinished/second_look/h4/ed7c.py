def edit(p,pairs):
    s=open(p).read()
    for a,b in pairs:
        assert s.count(a)==1,(p,s.count(a),a[:90]); s=s.replace(a,b)
    open(p,'w').write(s)
edit('src/newlook/figures/stock.py',[
 ('''        def without(x, comparable: bool, share,''','''        def without(x, mark, share,'''),
 ('''            mark = False if comparable else "tax" if x == x and r.other_income == r.other_income else True
''',''),
 ('''        ours = _comparable(r.tax_pct) and r.other_income == r.other_income
''','''        ours = profits.as_filed(r.tax_pct, r.other_income, r.pbt)
'''),
 ('''**without(r.core, profits.SOUND[0] <= r.w_rate <= profits.SOUND[1], a_share[i][1])''','''**without(r.core, False if profits.SOUND[0] <= r.w_rate <= profits.SOUND[1] else "tax", a_share[i][1])'''),
 ('''def _comparable(tax) -> bool:
    return tax is not None and tax == tax and 0 <= tax <= 60


''',''),
])
edit('src/newlook/lib/company.py',[
 ('''        comparable = _ok(r.tax_pct) and 0 <= r.tax_pct <= 60 and _ok(r.other_income)
''',''),
 ('''        mark = False if comparable else "tax" if _ok(r.tax_pct) and _ok(r.other_income) and _ok(x) else True          # as figures/stock.py marks a quarter
''',''),
 ('''"asfiled": True if lender else mark, "m"''','''"asfiled": True if lender else profits.as_filed(r.tax_pct, r.other_income, r.pbt), "m"'''),
])
edit('src/newlook/lib/profits.py',[
 ('''def odd_tax(q: pd.DataFrame,''','''def as_filed(tax, other, before) -> bool | str:
    """Whether a quarter or a year (its tax in 100, other income, profit before tax) has no profit of its business to be compared: "tax" where the tax was under
    0 or over 60 of 100 and the rule counted the usual 25, True where a line it needs is missing and only the filed profit is known."""
    if not all(v is not None and v == v for v in (tax, other)):
        return True
    return False if SOUND[0] <= tax / 100 <= SOUND[1] else "tax" if before is not None and before == before else True


def odd_tax(q: pd.DataFrame,'''),
])
