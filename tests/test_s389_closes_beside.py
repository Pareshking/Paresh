"""S389, rows 15 and 16: the highest close ever and when it is certain; the last closes of shares outside the long file; what the pages do without them."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_closes_beside as job  # noqa: E402
from src.engine import highest_close as hc  # noqa: E402
from src.loaders import closes_beside as cb  # noqa: E402
from src.newlook.figures import data, screener, watchlist  # noqa: E402
from src.newlook.lib import data_checks, everybody  # noqa: E402

T = pd.Timestamp
DAYS = pd.bdate_range("2016-10-03", "2026-12-31")
DAY = DAYS[-1]


@pytest.fixture(autouse=True)
def here(monkeypatch):
    from src.loaders import app_pack
    monkeypatch.setattr(app_pack, "resolve", lambda p: p)


def path_of(points: dict) -> pd.Series:
    return pd.Series({T(d): float(v) for d, v in points.items()}).reindex(DAYS).interpolate()


def test_a_split_is_a_ratio_of_small_whole_numbers_and_a_part_split_off_is_not():
    assert all(hc.simple(r) for r in (2, .5, 1 / 5, 10 / 11, 2 / 3, 20 / 21, 5 / 7)) and not any(hc.simple(r) for r in (.8421, 2.675422, .9382, 1.017))


def test_since_when_closes_are_whole():
    ok = hc.begins
    assert ok(T("1997-08-01"), T("1995-05-10"), T("2008-01-01")) and ok(T("2004-08-25"), T("2004-08-25"), T("2008-01-01"))
    assert ok(T("2017-03-21"), T("2017-03-21"), T("2017-03-21")) and ok(T("2017-03-21"), T("2017-03-21"), pd.NaT)
    assert not ok(T("2022-02-22"), T("2022-02-22"), T("2008-01-01"))                       # it traded on BSE long before
    assert not ok(T("2008-01-01"), T("2003-05-05"), T("2008-01-01")) and not ok(T("2008-01-01"), T("2014-03-14"), T("2008-01-01"))         # the file begins, not the share
    assert not ok(T("2010-01-08"), T("2005-01-01"), pd.NaT)


def test_an_action_the_file_misses_is_taken_out_once():
    printed = pd.Series([100., 110., 90., 95.], index=DAYS[:4])
    missed = pd.DataFrame({"ex_date": [DAYS[2]], "factor": [.8]})
    assert hc.with_corrections(printed, printed, missed).tolist() == [80, 88, 90, 95]
    known = printed * [.8, .8, 1, 1]
    assert hc.with_corrections(known, printed, missed).tolist() == known.tolist()           # the file has learnt of it


def test_when_a_high_is_certain():
    p = path_of({"2016-10-03": 100, "2024-06-03": 400, "2026-12-31": 300})
    high, day = p.max(), p.idxmax()
    assert hc.certain(p, p, high, day, None)                                                # printed so on that day
    half = p.where(p.index >= T("2025-03-03"), p * 2)
    assert hc.certain(p, half, high, day, None)                                             # a split after it: the exchange states its size
    part = p.where(p.index >= T("2025-03-03"), p * 1.1873)
    assert not hc.certain(p, part, high, day, None)                                         # a part split off after it: an estimate
    assert hc.certain(p, part, high, day, high * 1.005) and not hc.certain(p, part, high, day, high * 1.05)            # unless another record agrees
    rose = path_of({"2016-10-03": 100, "2020-06-01": 380, "2022-06-01": 200, "2026-12-31": 400})
    before = rose.where(rose.index >= T("2021-03-01"), rose * 1.1873)
    assert not hc.certain(rose, before, 400, DAY, None)                                     # printed so, yet a day before the estimate comes near it
    assert not hc.certain(p, p[:0], high, day, None)


def test_the_table_and_its_file(tmp_path):
    close = pd.DataFrame({"A": path_of({"2016-10-03": 100, "2024-06-03": 400, "2026-12-31": 300}), "B": 50.})
    listed = pd.Series({"A": T("2016-10-03"), "B": T("2010-01-01"), "C": T("2020-01-01")})
    t = hc.counted(close, close, pd.DataFrame(columns=["company", "ex_date", "factor"]), listed, pd.Series(dtype="datetime64[ns]"), pd.Series(dtype=float))
    assert list(t.index) == ["A", "B"] and t.loc["A", ["high", "whole", "sure", "last"]].tolist() == [400, True, True, 300] and not t.loc["B", "whole"]
    assert not hc.counted(close, close, pd.DataFrame(columns=["company", "ex_date", "factor"]), listed, pd.Series(dtype="datetime64[ns]"), pd.Series(dtype=float), before=("A",)).loc["A", "whole"]
    f = tmp_path / "h.json"
    assert cb.highest(DAY, f) is None                                                       # no file yet
    job.write_highest(t, DAY, f)
    to, back = cb.highest(DAY, f)
    assert to == DAY and back.loc["A", "day"] == T("2024-06-03") and back["whole"].tolist() == [True, False] and back.loc["A", "last"] == 300
    assert cb.highest(DAY + pd.Timedelta(days=46), f) is None and cb.highest(DAY - pd.Timedelta(days=1), f) is None       # too old; of a later day
    f.write_text("{}")
    assert cb.highest(DAY, f) is None


def test_the_closes_of_the_last_days(tmp_path):
    long = pd.DataFrame({"IN": 1., "LEFT": np.where(DAYS[-20] > DAYS, 1., np.nan)}, index=DAYS)
    rows = pd.DataFrame([[d, s, c] for d in DAYS[-12:] for s, c in (("IN", 9.), ("OUT", 12.5), ("LEFT", 3.), ("FUND", 7.))], columns=["date", "symbol", "close"])
    rows = rows[~((rows["symbol"] == "OUT") & (rows["date"] == DAY))]
    t = job.lately(rows, long, pd.Index(["IN", "OUT", "LEFT"]))
    assert list(t.index) == ["LEFT", "OUT"] and list(t.columns) == list(DAYS[-8:]) and np.isnan(t.loc["OUT", DAY])            # listed shares without a close in the long file
    f = tmp_path / "c.csv"
    t.set_axis([f"{d:%Y-%m-%d}" for d in t.columns], axis=1).to_csv(f)
    got = cb.lately(DAY, f)
    assert got["LEFT"].tolist() == [3.] * 8 and got["OUT"].last_valid_index() == DAYS[-2] and len(cb.lately(DAYS[-3], f)) == 6 and cb.lately(DAY, tmp_path / "none.csv").empty


def test_a_share_outside_every_list_has_its_close_and_no_week_across_a_split():
    printed = pd.DataFrame({"NEW": 20., "OLD": 31., "HALF": [40.] * 5 + [20.] * 3}, index=DAYS[-8:])
    beside = pd.DataFrame({"OLD": [30., 30.]}, index=DAYS[-10:-8])
    split = pd.DataFrame({"code": ["HALF", "NEW"], "kind": ["split", "dividend"], "date": [DAYS[-3], DAYS[-2]]})
    got = everybody.with_the_last(beside, printed, split)
    assert got["OLD"].tolist() == [30., 30.] + [31.] * 8 and got["NEW"].notna().sum() == 8 and got["HALF"].dropna().index[0] == DAYS[-3]
    assert everybody.with_the_last(beside, printed.iloc[:, :0].iloc[:0], split) is beside

    class Of:
        others, nse = ["NEW", "HALF", "NONE"], pd.DataFrame({"first": pd.Series(dtype="datetime64[ns]"), "series": pd.Series(dtype=str)})
    rows = everybody.beside_rows(Of, got, DAYS, {})
    assert rows["NEW"] == {"close": 20., "w": 0.0} and rows["HALF"] == {"close": 20.} and rows["NONE"] == {}


def test_a_high_older_than_the_long_file():
    ex = pd.DataFrame({"IFCI": [100., 90.]}, index=[T("2008-01-01"), T("2008-01-02")])
    r = pd.DataFrame({"Symbol": ["IFCI"], "ATH": [100.], "ATH Date": [T("2008-01-01")]})
    older = pd.DataFrame({"high": [113.75], "day": [T("2007-12-14")]}, index=["IFCI"])
    assert not data_checks.high_faults(r, ex)[0] and data_checks.high_faults(r, ex, older)[0] == {"IFCI": [100., 113.75, "2007-12-14"]}


def test_the_screener_carries_the_week_s_count_on(monkeypatch, tmp_path):
    from src.loaders import nse_long
    f, to = tmp_path / "h.json", DAYS[-4]
    old = path_of({"2016-10-03": 100, "2024-06-03": 400, "2026-12-31": 300})
    close = pd.DataFrame({"KEPT": old, "ROSE": old.where(DAYS[-2] > DAYS, 450.), "SPLIT": old, "YOUNG": old, "UNSURE": old, "NOTIN": old})
    rows = {s: {"high": 400., "day": T("2024-06-03"), "since": DAYS[0], "whole": s != "YOUNG", "sure": s != "UNSURE", "last": float(close[s][to]) * (2 if s == "SPLIT" else 1)} for s in close if s != "NOTIN"}
    rows["SPLIT"]["high"] = 800.
    job.write_highest(pd.DataFrame.from_dict(rows, orient="index"), to, f)
    monkeypatch.setattr(cb, "HIGHEST", f)
    monkeypatch.setattr(nse_long, "load_columns", lambda codes, **k: close[[c for c in codes if c != "NOTIN"]])

    class Y:
        ranking = pd.DataFrame({"Symbol": list(close), "ATH": 380., "ATH Date": T("2024-06-03"), "CMP": close.iloc[-1].to_numpy()})
    listed, Y.ranking = Y.ranking, cb.with_highs(Y.ranking, close)

    class Sh:
        nse = pd.DataFrame({"first": {s: DAYS[0] + pd.Timedelta(days=1) for s in close}})
    got = screener.highest({"total_market": Y}, close, Sh, DAY)
    assert (got["KEPT"]["ev"], got["KEPT"]["evw"], got["KEPT"]["ath"]) == (400, None, -25) and (got["ROSE"]["ev"], got["ROSE"]["evd"]) == (450, f"{DAYS[-2]:%Y-%m-%d}")
    assert got["SPLIT"]["ev"] == pytest.approx(400, abs=.01) and got["YOUNG"]["evw"] == "2016-10" and (got["UNSURE"]["ev"], got["UNSURE"]["evw"]) == (400, "step")
    assert got["NOTIN"]["ev"] is None                                                       # outside the file: the list of highs and our closes must agree, as before
    f.write_text("{}")
    Y.ranking = cb.with_highs(listed, close)
    assert screener.highest({"total_market": Y}, close, Sh, DAY)["KEPT"]["ev"] is None      # without the file nothing is said that the list does not bear out


def test_who_reads_them():
    assert "highest_close.json" in screener.FILES and {"closes_beside.csv", "highest_close.json"} <= set(data.FILES) and "closes_beside.csv" in watchlist.FILES
    assert not data.NOT_HELD and "beside" not in watchlist.NOT_HELD and "ever" not in screener.NOT_HELD
    js = (ROOT / "static" / "newlook" / "pages" / "screener" / "page.js").read_text(encoding="utf-8")
    assert "M.ever?" in js and "closes since January 2008" in js
    assert json.loads(json.dumps(sorted(job.LEAST))) == ["highest", "lately"]
