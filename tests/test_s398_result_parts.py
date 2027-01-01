"""S398: the parts of a quarter's profit as filed (src/loaders/result_parts.py)."""
import pandas as pd

from src.loaders import result_parts as rp

Q2, Q1 = "2026-09-30", "2026-06-30"


def _lines(file, quarter, start, symbol="AAA", group=True, **value):
    names = {ours: names[0] for ours, names in rp.LINES.items()}
    return [dict(symbol=symbol, quarter=quarter, group=group, sent="2026-10-30 19:00:00", file=f"INTEGRATED_FILING_INDAS_{file}_WEB.xml", line=names[k], start=start, end=quarter, part="", value=str(v * 1e7))
            for k, v in value.items()]


def _ours(**r):
    return pd.DataFrame([{"symbol": "AAA", "quarter_end": pd.Timestamp(Q2), "basis": "consolidated", "sales_label": "Sales", "sales": 850., "pbt": 100., "net_profit": 75., **r}])


WHOLE = dict(sales=900, other=12, once=-8, assoc=0, regul=0, gone=0, pbt=100, tax=25, net=75, owners=70)


def test_the_quarter_is_taken_and_not_the_half_year_beside_it():
    rows = _lines(1, Q2, "2026-04-01", **{k: 2 * v for k, v in WHOLE.items()}) + _lines(1, Q2, "2026-07-01", **WHOLE)
    p = rp.parts(pd.DataFrame(rows)).iloc[0]
    assert (p["sales"], p["once"], p["net"], p["owners"], p["kind"], p["filed"]) == (900, -8, 75, 70, "INDAS", "2026-10-30")


def test_a_breakdown_is_no_total():
    rows = pd.DataFrame(_lines(1, Q2, "2026-07-01", **WHOLE))
    odd = rows.iloc[[0]].assign(part="SomeSegmentMember", value=str(5e7))
    assert rp.parts(pd.concat([odd, rows], ignore_index=True)).at[0, "sales"] == 900


def test_a_wrong_first_day_leaves_the_first_column():
    rows = _lines(1, Q2, "2026-04-01", **WHOLE) + _lines(1, Q2, "2026-04-01", **{k: 3 * v for k, v in WHOLE.items()})
    assert rp.parts(pd.DataFrame(rows)).at[0, "net"] == 75


def test_a_filing_is_used_only_for_the_same_quarter():
    filed = rp.parts(pd.DataFrame(_lines(1, Q2, "2026-07-01", **WHOLE)))
    assert len(rp.agree(_ours(), filed)) == 1
    assert len(rp.agree(_ours(net_profit=90.), filed)) == 0                     # another profit: restated, or another company's
    assert len(rp.agree(_ours(pbt=140.), filed)) == 0
    assert len(rp.agree(_ours(basis="standalone"), filed)) == 0                 # ours of the company alone, the filing of its group
    assert len(rp.agree(_ours(basis="standalone", sales=900.), filed)) == 1     # its subsidiaries are at rest: the same figures
    assert len(rp.agree(_ours(pbt=None), filed)) == 1


def test_what_ours_adds_to_the_profit_before_tax_is_known():
    """A business sold for 4,485 stands below the profit before tax in the filing and in it in our file (Hindustan Unilever, December 2025)."""
    v = {**WHOLE, "pbt": 2926, "gone": 4485, "assoc": -7, "net": 6603}
    filed = rp.parts(pd.DataFrame(_lines(1, Q2, "2026-07-01", **v)))
    assert rp.agree(_ours(pbt=7404., net_profit=6603.), filed)["gone"].tolist() == [4485]


def test_a_half_year_filed_as_the_quarter_is_read_less_the_quarter_before():
    first = _lines(1, Q1, "2026-04-01", **{**WHOLE, "net": 60, "pbt": 80, "once": 0})
    half = _lines(2, Q2, "2026-07-01", **{**WHOLE, "sales": 1800, "net": 135, "pbt": 180, "tax": 45, "once": -8, "other": 20})
    got = rp.agree(_ours(), rp.parts(pd.DataFrame(first + half)))
    assert got[["net", "pbt", "once", "other"]].iloc[0].tolist() == [75, 100, -8, 8]
    alone = rp.agree(_ours(), rp.parts(pd.DataFrame(half)))
    assert not len(alone)                                                         # without the first quarter nothing is said


def test_a_lender_is_asked_for_its_profit_alone():
    filed = rp.parts(pd.DataFrame(_lines(1, Q2, "2026-07-01", **{**WHOLE, "pbt": 500})))
    assert len(rp.agree(_ours(sales_label="Revenue"), filed)) == 1 and not len(rp.agree(_ours(), filed))


# ---- the rule on those lines (src/newlook/lib/profits.py) ----
def _core(**v):
    from src.newlook.lib import profits
    row = {**{k: 0. for k in rp.PARTS}, "sales": 1000., **v}
    q = _ours(other_income=99., tax_pct=25.).join(pd.DataFrame([{f"f_{k}": x for k, x in row.items()}]))
    return round(float(profits.without_other_income(q).iloc[0]), 1)


def test_other_income_goes_and_the_business_held_in_part_stays():
    assert _core(other=20, assoc=30, pbt=100, tax=25, net=105) == 90                   # 105 less 20 after its tax of a quarter
    assert _core(other=0, regul=200, pbt=800, tax=250, net=750) == 750                 # the regulator's entry is the business


def test_a_one_off_takes_its_tax_only_where_it_came_back():
    assert _core(once=-80, pbt=20, tax=5, net=15) == 75                                # a quarter of 20: the loss of 80 saved 20 of tax
    assert _core(once=-80, pbt=20, tax=25, net=-5) == 75                               # a quarter of 100: nothing came back


def test_a_business_split_off_is_not_this_quarters_profit():
    assert _core(gone=4485, once=-576, other=139, assoc=-7, pbt=2926, tax=801, net=6603) == 2586.8       # Hindustan Unilever, December 2025


def test_a_loss_without_tax_bears_none():
    assert _core(other=12, pbt=-43, tax=2, net=-45) == -57


def test_a_credit_handed_on_to_the_customers_is_one_thing():
    got = _core(other=723, assoc=1194, regul=-6813, pbt=7173, tax=-9062, net=10616)                      # NTPC, March 2026
    assert got == 6031.5


def test_a_lender_stays_as_filed_and_without_a_filing_nothing_changes():
    from src.newlook.lib import profits
    lines = pd.DataFrame([{f"f_{k}": 10. for k in rp.PARTS}])
    q = _ours(other_income=40., tax_pct=25.)
    assert profits.without_other_income(q.assign(sales_label="Revenue").join(lines)).tolist() == [75]
    assert profits.without_other_income(q).tolist() == [45] == profits.without_other_income(q.join(lines * float("nan"))).tolist()
