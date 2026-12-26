"""S331: actions the live long file missed (user, 26 Dec 2026: "yes, correct the 35 errors"; "i don't want any gaps")."""
import csv
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.loaders import nse_adjusted as na
from src.loaders.nse_bundle import classify_purpose

ROOT = Path(__file__).resolve().parents[1]


def frame(prices, name="AAA"):
    return pd.DataFrame({name: [float(p) for p in prices]}, index=pd.bdate_range("2026-01-05", periods=len(prices)))


def acts(close, *rows):
    return pd.DataFrame([{"symbol": "AAA", "ex_date": close.index[i], "purpose": p, **classify_purpose(p)} for i, p in rows])


@pytest.mark.parametrize("text,kind", [
    ("Sheme Of Arrangement", "scheme"), ("Scheme Of Arrangement", "scheme"), ("Rhgt 35:100@Prem Rs.34.50", "rights"),
    ("Rhts Eq 2:5", "rights"), ("Annual General Meeting", "other")])
def test_nses_misspellings_are_read(text, kind):
    assert classify_purpose(text)["kind"] == kind


def test_a_misspelt_rights_issue_keeps_its_terms():
    r = classify_purpose("Rhgt 35:100@Prem Rs.34.50")
    assert (r["ratio_new"], r["ratio_held"], r["amount"]) == (35, 100, 34.5)


def test_days_locked_at_the_limit_after_a_demerger_are_not_a_return():
    # GFLLIMITED 2019 in short: the fall, three days at the lower limit, then free trading
    close = frame([880, 880, 96, 91.2, 86.65, 82.3, 84])
    f, v = na.action_factors(close, acts(close, (2, "Demerger")))
    adj = na.adjust(close, f)["AAA"]
    assert v["verdict"].tolist() == ["demerger"]
    assert adj.iloc[:6].to_numpy() == pytest.approx(np.full(6, 82.3))
    assert adj.iloc[6] / adj.iloc[5] == pytest.approx(84 / 82.3)


def test_locked_upward_counts_too_and_one_limit_day_does_not():
    up = frame([300, 300, 16, 16.8, 17.65, 17.7])
    assert len(na.locked_moves(up["AAA"], up.index[2])) == 2
    once = frame([300, 300, 100, 95, 97])
    assert na.locked_moves(once["AAA"], once.index[2]) == []


def test_a_run_at_the_limit_with_no_demerger_stays_a_return():
    close = frame([100, 100, 95, 90.25, 85.75])
    f, _ = na.action_factors(close, acts(close, (2, "Interim Dividend - Rs 1 Per Share")))
    assert (f == 1).all().all()


def test_a_bonus_in_preference_shares_is_a_payout_from_a_tenth_of_the_price():
    # SIYSIL, 21 Aug 2026: 4 + 3 preference shares of Rs 10 on 647.55; each row twice, as the two lists give it
    close = frame([640, 647.55, 606.35, 588.45])
    rows = acts(close, (2, "Scheme Of Arrangement - Bonus Ncrps 4:1"), (2, "Scheme Of Arrangement - Bonus Ncrps 3:1"), (2, "SCH AGMT-BONUS NCRPS 4:1"))
    f, v = na.action_factors(close, rows)
    assert v["verdict"].tolist() == ["large dividend"]
    assert f["AAA"].iloc[2] == pytest.approx(606.35 / (606.35 + 70))
    small = frame([3290, 3294.6, 3284, 3280])
    assert (na.action_factors(small, acts(small, (2, "Scheme Of Arrangement - Bonus Ncrps 4:1")))[0] == 1).all().all()


def test_a_known_demerger_is_priced_whatever_its_fall():
    from scripts.build_nse_long_prices import with_known_demergers

    close = frame([440, 440, 386, 390], "WIPRO")
    close.index = pd.DatetimeIndex(["2013-04-05", "2013-04-08", "2013-04-09", "2013-04-10"])
    scheme = pd.DataFrame([{"symbol": "WIPRO", "ex_date": pd.Timestamp("2013-04-09"), "purpose": "Scheme Of Arrangement", **classify_purpose("Scheme Of Arrangement")}])
    assert (na.action_factors(close, scheme)[0] == 1).all().all()
    known, n = with_known_demergers(scheme)
    assert n == len(known) - 1
    f, _ = na.action_factors(close, known)
    assert f["WIPRO"].tolist() == pytest.approx([1, 1, 386 / 440, 1])


def test_every_listed_fault_has_its_fix():
    """Each row of live_price_corrections.csv is in known_demergers.csv, in notes.json, or read by a rule."""
    with open(ROOT / "nse_index_rebuild" / "live_price_corrections.csv", encoding="utf-8", newline="") as f:
        faults = {(r["company"], r["ex_date"]) for r in csv.DictReader(f)}
    with open(ROOT / "data" / "reference" / "known_demergers.csv", encoding="utf-8", newline="") as f:
        known = list(csv.DictReader(f))
    assert all(r["source"] for r in known)
    notes = json.loads((ROOT / "data" / "nse_prices" / "notes.json").read_text(encoding="utf-8"))["corrections"]
    fixed = {(r["symbol"], r["ex_date"]) for r in known} | {("TATAMOTORS" if c["symbol"] == "TMPV" else c["symbol"], c["before"]) for c in notes}
    by_rule = {("THOMASCOOK", "2008-12-19"), ("SIYSIL", "2026-08-21")}
    assert faults - fixed == by_rule
