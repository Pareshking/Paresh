"""S368: one all-time high and one day of it for every page, from one count; no rank, list or record rests on it."""
from __future__ import annotations

import inspect
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from scripts import build_closes_beside as job
from src.engine import highest_close as hc
from src.loaders import closes_beside as cb
from src.newlook.figures import screener
from src.newlook.lib import data_checks, systems, version
from src.ui import stock_lines

T = pd.Timestamp
DAYS = pd.bdate_range("2024-06-03", "2026-12-31")
TO = T("2026-12-24")


def line(high: float, at: str, last: float = 300.0) -> pd.Series:
    """Closes that climb to `high` on the day `at` and stand at `last` after it."""
    s = pd.Series(np.linspace(100, last, len(DAYS)), index=DAYS)
    s[T(at)] = high
    return s


def row(high, day, *, last, since="1997-08-01", whole=True, sure=True, to=None):
    return {"high": float(high), "day": T(day), "since": T(since), "whole": whole, "sure": sure, "last": float(last), "to": T(to) if to else pd.NaT}


@pytest.fixture
def week(tmp_path, monkeypatch):
    """Writes a week's file from rows and lets every reader read it."""
    def put(rows: dict, to=TO) -> None:
        path = tmp_path / "highest_close.json"
        job.write_highest(pd.DataFrame.from_dict(rows, orient="index"), to, path)
        monkeypatch.setattr(cb, "HIGHEST", path)
    return put


# ── the count that is made once, joined to the week's ─────────────────────────

def test_the_once_counted_high_stands_where_it_is_higher_and_follows_a_split():
    close = pd.DataFrame({s: pd.Series([50.0, 60.0], index=[T("2026-12-31"), T("2027-03-01")]) for s in ("OLD", "SPLIT", "SAME", "LOWER")})
    found = pd.DataFrame.from_dict({s: row(80, "2026-06-01", last=60, since="2008-01-01", whole=False, sure=False) for s in close}, orient="index").drop(columns="to")
    known = pd.DataFrame.from_dict({
        "OLD": row(200, "2007-12-05", last=50, to="2026-12-31"), "SPLIT": row(2000, "2007-12-05", last=500, to="2026-12-31"),
        "SAME": row(80, "2026-06-01", last=50, to="2026-12-31"), "LOWER": row(70, "2007-12-05", last=50, since="2004-01-01", to="2026-12-31"),
        "ALONE": row(90, "2012-01-02", last=45, whole=False, since="2011-05-02", to="2026-12-31")}, orient="index")
    got = hc.with_known(found, known, close)
    assert got.loc["OLD", ["high", "day", "whole", "sure"]].tolist() == [200, T("2007-12-05"), True, True] and pd.isna(got.at["OLD", "to"])
    assert got.at["SPLIT", "high"] == 200 and got.at["SPLIT", "sure"]                       # one share became ten since it was counted
    assert got.loc["SAME", ["high", "whole", "sure"]].tolist() == [80, True, True]          # its closes reach back further: certain
    assert got.loc["LOWER", ["high", "whole", "sure"]].tolist() == [80, True, False]        # a higher one since: what was certain of the lower says nothing of it
    assert got.at["ALONE", "to"] == T("2026-12-31") and got.at["ALONE", "high"] == 90


def test_the_table_counted_once():
    t = pd.read_csv(job.KNOWN, parse_dates=["day", "since", "to"])
    assert t["symbol"].is_unique and len(t) > 450 and t.notna().all(axis=None)
    assert (t["since"] <= t["day"]).all() and (t["day"] <= t["to"]).all() and (t["high"] >= t["last"] * .999).all() and set(t["exchange"]) == {"NSE", "BSE"}
    at = t.set_index("symbol")
    assert at.at["WAAREERTL", "high"] == 2990.4 and at.at["ITDC", "exchange"] == "BSE" and not at.at["AURUM", "sure"]


# ── carried on with the closes since ──────────────────────────────────────────

def test_a_share_back_after_its_resolution_is_counted_from_its_return(week):
    """S331: MBECL and DOLPHIN stood over a year without a trade and came back with far fewer shares. NSE printed 379.75 for MBECL on 27 April 2010, one
    share then being 0.01172 today: over 32,000. Its high since September 2026 is no highest ever, and the page names the month it came back."""
    t = pd.read_csv(job.KNOWN, parse_dates=["day", "since", "to"], index_col="symbol")
    back = {"MBECL": "2026-09", "DOLPHIN": "2023-08"}
    assert {s: f"{t.at[s, 'since']:%Y-%m}" for s in back} == back and not t.loc[list(back), "whole"].any()
    week({s: {**t.loc[s], "whole": bool(t.at[s, "whole"]), "sure": bool(t.at[s, "sure"]), "to": pd.NaT} for s in back}, to=T("2026-12-31"))
    got = cb.carried(T("2026-12-31"), pd.DataFrame({s: float(t.at[s, "last"]) for s in back}, index=DAYS))
    assert got["why"].to_dict() == back and got.at["MBECL", "high"] == 503.85


def test_the_week_s_count_is_carried_on(week):
    px = pd.DataFrame({"KEPT": line(400, "2025-03-03"), "ROSE": line(450, "2026-12-30"), "SPLIT": line(400, "2025-03-03"), "PART": line(400, "2025-03-03"),
                       "YOUNG": line(400, "2025-03-03"), "STEP": line(400, "2025-03-03"), "FAR": line(400, "2025-03-03"), "NOTIN": line(400, "2025-03-03")})
    at = {s: float(px[s][TO]) for s in px}
    week({"KEPT": row(900, "2007-12-05", last=at["KEPT"]), "ROSE": row(400, "2025-03-03", last=at["ROSE"], sure=False), "SPLIT": row(800, "2025-03-03", last=at["SPLIT"] * 2),
          "PART": row(430, "2025-03-03", last=at["PART"] * 1.0838), "YOUNG": row(400, "2025-03-03", last=at["YOUNG"], since="2011-05-02", whole=False),
          "STEP": row(390, "2025-03-03", last=at["STEP"], sure=False), "FAR": row(410, "2012-01-02", last=float(px["FAR"][T("2026-12-01")]), to="2026-12-01")})
    got = cb.carried(DAYS[-1], px)
    assert got.loc["KEPT"].tolist() == [900, T("2007-12-05"), None]
    assert got.loc["ROSE"].tolist() == [450, T("2026-12-30"), None]                         # a new high since is no matter of our measure
    assert got.at["SPLIT", "high"] == pytest.approx(400, abs=.01) and got.at["SPLIT", "why"] is None
    assert got.at["PART", "why"] == "step"                                                  # no ratio of a split: a part split off, by our own measure
    assert got.at["YOUNG", "why"] == "2011-05" and got.at["STEP", "why"] == "step"
    assert got.loc["FAR"].tolist() == [410, T("2012-01-02"), None] and "NOTIN" not in got.index
    px.loc[T("2026-12-22"):, "KEPT"] = np.nan
    px.loc[:T("2026-12-21"), "KEPT"] *= 1.09
    assert cb.carried(DAYS[-1], px).at["KEPT", "high"] == 900                               # closes that stop earlier: a fall between two days is no split
    assert cb.carried(TO - pd.Timedelta(days=1), px) is None                                # a day before the count: another day's ranks do not see it


# ── every page, the same figure ───────────────────────────────────────────────

def ranked(px: pd.DataFrame) -> pd.DataFrame:
    from src.engine import momentum
    info = pd.DataFrame({"Symbol": list(px), "Industry": ["IT"] * px.shape[1]})
    calc = momentum.MomentumEngine(px, high_df=px, low_df=px, close_df=px, volume_df=pd.DataFrame(1e5, index=px.index, columns=px.columns))
    return cb.with_highs(calc.get_rankings(info, pd.Series(dtype=float), close_prices_df=px), px).set_index("Symbol", drop=False)


def many() -> pd.DataFrame:
    rng = np.random.default_rng(368)
    walk = np.exp(np.cumsum(rng.normal(.0006, .02, (len(DAYS), 12)), axis=0)) * 100
    return pd.DataFrame(walk, index=DAYS, columns=[f"S{i}" for i in range(12)])


def test_no_rank_moves_whatever_the_highs_are(week, tmp_path, monkeypatch):
    px = many()
    monkeypatch.setattr(cb, "HIGHEST", tmp_path / "none.json")
    before = ranked(px)
    for times in (1.0, 1.3, 10.0):
        week({s: row(float(px[s].max()) * times, "2007-12-05", last=float(px[s][TO]), sure=i % 2 == 0) for i, s in enumerate(px)})
        after = ranked(px)
        assert (after["ATH Source"].str.startswith("counted")).all() and (times == 1 or (after["% ATH"] < before["% ATH"] + 1e-9).all())
        assert list(after.columns) == list(before.columns)
        same = [c for c in before.columns if c not in ("ATH", "% ATH", "At ATH", "ATH Source", "ATH Date")]
        pd.testing.assert_frame_equal(after[same], before[same])


def test_today_s_table_and_the_screener_show_one_figure(week, monkeypatch):
    from src.loaders import nse_long
    px = many()
    week({s: row(float(px[s].max()) * (.97 if s == "S1" else 2), "2007-12-05", last=float(px[s][TO]), whole=s != "S2", since="2008-01-01", sure=s not in ("S1", "S3")) for s in px if s != "S4"})
    t = ranked(px)
    monkeypatch.setattr(nse_long, "load_columns", lambda codes, **k: px[list(codes)])

    class Y:
        ranking = t

    class Sh:
        nse = pd.DataFrame({"first": dict.fromkeys(px, DAYS[0])})
    got = screener.highest({"total_market": Y}, px, Sh, DAYS[-1])
    for s in px.columns.drop("S4"):
        assert got[s]["ev"] == pytest.approx(t.at[s, "ATH"], abs=.006) and got[s]["evd"] == t.at[s, "ATH Date"]
        assert got[s]["ath"] == pytest.approx(t.at[s, "% ATH"], abs=.06) and (got[s]["evw"] or "") == t.at[s, "ATH Source"].partition(":")[2]
    assert t.at["S1", "ATH"] < px["S1"][:TO].max() or t.at["S1", "ATH"] == round(px["S1"][px.index > TO].max(), 2)      # a lower count stands over a price from before a part was split off
    assert t.at["S4", "ATH Source"] != "counted" and t.at["S4", "ATH"] >= px["S4"].max() - 1e-9


def test_the_data_page_calls_no_high_of_the_count_wrong():
    file = pd.DataFrame({"A": [1134.5, 900.0], "B": [1134.5, 900.0]}, index=DAYS[:2])
    r = pd.DataFrame({"Symbol": ["A", "B"], "ATH": 1011.86, "ATH Date": f"{DAYS[0]:%Y-%m-%d}", "ATH Source": ["counted:step", "snapshot"]})
    found, low, high, can = data_checks.high_faults(r, file)
    assert (list(found), low, high, can) == (["B"], 1, 0, 2)


def test_every_page_takes_its_list_through_it():
    """Today's pages in app.py, the new ones in systems.prepared: after the published table is accepted, so that one made before the count is no matter."""
    app, new = (Path(job.ROOT) / "app.py").read_text(encoding="utf-8"), inspect.getsource(systems.prepared)
    assert app.index("rank_df = with_highs(rank_df, ") > app.index('rank_df = data["rank_df"]') and "with_highs(" in new
    assert "highest_close.json" in version.LISTS                                            # a page kept from before a new count is made again
    assert "closes_beside" not in (Path(job.ROOT) / "src" / "engine" / "momentum.py").read_text(encoding="utf-8")


@pytest.mark.parametrize(("source", "says"), [
    ("counted", "on 5 Dec 2007."), ("counted:2008-01", "; our closes begin in January 2008, and it may have stood higher before."),
    ("counted:step", ", by our own measure of a demerger, rights issue or large payout since."), ("snapshot", "on 5 Dec 2007."),
])
def test_today_s_stock_page_names_the_doubt(source, says):
    said = stock_lines.highs_note({"ATH": 900.0, "52W High": 400.0, "ATH Date": "2007-12-05", "ATH Source": source})
    assert "all-time closing high is" in said and said.endswith(says), said


def test_it_is_written_down_for_every_share_that_changes():
    told = pd.read_csv(Path(job.ROOT) / "docs" / "archive" / "S368_HIGHS_OLD_NEW_2027-01-01.csv")
    assert len(told) == 257 and told["symbol"].is_unique and ((told["new_high"] / told["old_high"] - 1).abs() > .01).all()
