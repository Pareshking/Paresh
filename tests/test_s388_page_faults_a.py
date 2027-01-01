"""S388, faults found by fresh eyes on Market, Indices, Sectors and the Guide before they went live: days and files other than the ones they were
built on. One test per fault, each on figures made for it."""
from __future__ import annotations

import inspect
from types import SimpleNamespace as NS

import numpy as np
import pandas as pd
import pytest

from tests.test_s388_second_reader import cut, said

T = pd.Timestamp


# ── the first results of the next quarter ─────────────────────────────────────

def _ahead(monkeypatch, *rows):
    from src.engine import results_calendar as rc
    from src.newlook.figures import market
    cal = pd.DataFrame([(f"S{i}", T(d), 1, told) for i, (d, told) in enumerate(rows)], columns=["symbol", "date", "results", "detail"])
    monkeypatch.setattr(rc, "load", lambda: cal)
    return market.results_ahead(T("2026-12-31"), T("2026-09-30"))


def test_the_first_results_are_of_the_quarter_their_notice_names(monkeypatch):
    """The calendar of 31 December 2026, notices as they stand there, cut at 140 letters."""
    late = [("2027-01-01", "To consider and approve the financial results for the period ended September 30, 2026"),
            ("2027-01-07", "To consider and approve the Unaudited Financial Results of the Company for the quarter and half year ended Septe")]
    first = ("2027-01-06", "To consider and approve the unaudited financial results for the quarter ended December 31, 2026")
    other = [("2027-01-07", "results of the Company for the Third quart"), ("2027-01-11", "Limited has informed the Exchange about Board Meeting to be held on January 11, 2027")]
    assert _ahead(monkeypatch, *late, first, *other) == "2027-01-06"
    assert _ahead(monkeypatch, *late, ("2027-01-08", "for the quarter and nine months ended 31st Decem"), *other) == "2027-01-08"
    # one that names no quarter counts from the tenth day on, and one that names an earlier one never
    assert _ahead(monkeypatch, *late, *other) == "2027-01-11"
    assert _ahead(monkeypatch, *late, ("2027-01-20", "for the year ended December 31, 2025"), ("2027-01-25", None)) == "2027-01-25"
    assert _ahead(monkeypatch, *late) is None


# ── new highs and new lows of a week ──────────────────────────────────────────

def test_the_week_of_new_highs_is_called_what_is_counted():
    """Seven days by the calendar: four trading days at the end of December 2026. A high five trading days back is not among them."""
    from src.engine import market_questions as mq
    days = pd.bdate_range("2025-01-01", "2026-12-31").drop(T("2026-12-25"))
    px = pd.DataFrame({f"S{i}": np.linspace(100, 200, len(days)) for i in range(10)}, index=days)
    px.iloc[-4:] = 180.0
    assert days[-5] == T("2026-12-24") and mq._net_new_highs(px).iloc[-1] == 0 and mq._net_new_highs(px[:-1]).iloc[-1] == 100
    assert inspect.signature(mq._net_new_highs_from).parameters["window"].default == "7D"
    piece = cut("market", "if(HL){const v=HL.week", "\n  else put('highsAnswer'")
    hl = dict(week=-10.4, to="2026-12-31", week_usual=4, most_highs=["2023-12-04", 150], most_lows=["2025-02-28", 400])
    got = said(piece + "\nconst out=[P.highsAnswer,P.highsWeek];", [dict(HL=h, hLate=late, day0="31 December", since="since October 2021") for h, late in
                                                                   ((hl, False), (hl | dict(week=0), False), (hl | dict(to="2026-12-30"), True))], "const P={},full=s=>s,put=(k,t)=>{P[k]=t};")
    got = [[q.replace("\u00a0", " ") for q in g] for g in got]
    assert got[0][0] == "New lows: 10.4 more of 100 shares in the last seven days."
    assert got[0][1].startswith("In the last seven days, to 31 December, more of the 750 made a one-year low than a high: 10.4 in 100, net.")
    assert got[1][0] == "As many highs as lows in the last seven days." and got[2][0] == "The count of the seven days to 31 December has not arrived."
    assert got[2][1].startswith("The count of the seven days to 31 December has not arrived. In the seven to 30 December more of")
    assert "ive trading days" not in cut("market", "safe('c-net'", "safe('c-hilo'")


# ── who has reported ──────────────────────────────────────────────────────────

def test_a_company_without_a_year_before_has_reported_too():
    from src.newlook.figures.indices import spoken_quarter
    who = {f"S{i:02d}" for i in range(50)}
    core = pd.DataFrame(100.0, index=pd.to_datetime(["2025-12-31", "2026-09-30", "2026-12-31"]), columns=sorted(who))
    core.loc["2026-12-31"] = 120.0
    core.loc["2026-12-31", ["S00", "S01", "S02", "S03"]] = np.nan          # 46 have reported
    core.loc["2025-12-31", ["S10", "S11", "S12"]] = np.nan                 # three of them are younger than a year
    sales = core * 10
    got = spoken_quarter(core, sales, who, T("2026-09-30"))
    assert got == {"quarter": "2026-12-31", "n": 46, "of": 50, "middle": 20}
    assert spoken_quarter(core.drop(columns="S49"), sales, who, T("2026-09-30"))["n"] == 45
    only = core.copy()
    only.loc["2026-12-31", [c for c in only if c != "S10"]] = np.nan        # the first to report has no quarter of the year before
    assert spoken_quarter(only, sales, who, T("2026-09-30")) == {"quarter": "2026-12-31", "n": 1, "of": 50, "middle": None}
    assert spoken_quarter(core[:"2026-09-30"], sales, who, T("2026-09-30")) is None


# ── a year of one month ───────────────────────────────────────────────────────

@pytest.mark.parametrize("months, running, years, to", [(61, 90, [40, 90], 2026), (62, 90, [40, 90], 2026), (63, 10, [40, 58], 2026), (65, 99, [40, 58], 2026), (73, 99, [40, 99], 2027)])
def test_a_month_is_not_a_year_in_the_guide(months, running, years, to):
    """From November 2021 on: 61 months end in November 2026, 62 in December, 63 in January 2027."""
    from src.newlook.figures import guide
    last = (pd.Period("2021-11", "M") + months - 1).year
    of = {2021: 5.0, 2022: 50.0, 2023: 40.0, 2024: 55.0, 2025: 52.0, 2026: 58.0} | {last: float(running)}
    got = guide.by_year([{"months": months, "years": of}] * 3)
    assert got == {"years": years, "from": 2022, "to": to}


# ── gold on the first evening of a year ───────────────────────────────────────

def test_gold_a_day_late_is_not_a_payment_short():
    from src.newlook.lib.beside_shares import by_first_year
    days = pd.bdate_range("2024-01-01", "2027-01-01")
    index, gold = (pd.Series(np.linspace(100, z, len(days)), index=days) for z in (130, 160))
    here, late = (by_first_year({"index": index, "gold": g}, days[-1]) for g in (gold, gold[:-1]))
    assert [r[:2] for r in late] == [r[:2] for r in here] == [[2024, 4], [2025, 3], [2026, 2], [2027, 1]]
    # four payments at the closes of 1 January 2024, 2025 and 2026 and, for 2027, at the last close there is
    paid = [gold[d] for d in ("2024-01-01", "2025-01-01", "2026-01-01", "2026-12-31")]
    assert late[0][3] == pytest.approx(sum(gold["2026-12-31"] / p for p in paid), abs=.051) and late[-1][2:] == [1, 1]
    assert all(abs(a[3] - b[3]) <= .1 for a, b in zip(here, late))
    assert by_first_year({"index": index, "gold": gold}, T("2026-12-31"))[0][1] == 3


# ── a sector index without a close a year before ──────────────────────────────

def test_a_sector_index_without_a_close_a_year_before_is_set_beside_its_last_one():
    """Sunday 8 November 2026 was a special session, and the exchange published 125 of its 145 indices. 13 sector indices are among the rest."""
    from src.newlook.figures import sectors
    from src.newlook.lib import index_counts as ic
    days = pd.DatetimeIndex(sorted([*pd.bdate_range("2026-01-01", "2027-11-08"), T("2026-11-08")]))
    close = pd.DataFrame({k: np.linspace(100, 200, len(days)) for k in ("nifty_it", "nifty_auto")}, index=days)
    close.loc["2026-11-08", "nifty_it"] = np.nan
    day, base = days[-1], {m: days[days <= days[-1] - pd.DateOffset(months=m)][-1] for m in (1, 3, 6, 12)}
    assert base[12] == T("2026-11-08")
    out = sectors.sector_indices(NS(close=close, names={}), days[days >= base[12]], base, day)
    friday = close.at[T("2026-11-06"), "nifty_it"]
    assert out["nifty_it"][5] == pytest.approx((200 / friday - 1) * 100, abs=.002) and out["nifty_auto"][5] == pytest.approx((200 / close.at[base[12], "nifty_auto"] - 1) * 100, abs=.002)
    lo, hi, signs = out["nifty_it"][11]
    assert " " not in signs and lo == 0 and hi == pytest.approx(out["nifty_it"][5], abs=.002)
    # an index younger than the day, or whose last close lies far before it, has no change
    s = close["nifty_it"].dropna()
    assert ic.change(s["2026-11-09":], base[12], day) is None and ic.change(s.drop(s["2026-10-15":"2026-11-08"].index), base[12], day) is None and ic.change(s[:-1], base[12], day) is None
