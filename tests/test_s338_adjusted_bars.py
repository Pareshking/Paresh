"""S338: open, high, low and volume on the basis of the published closes, a job of its own after the price job (nse_long_ohlcv.yml).

Owner, 27 Dec 2026: "Is NSE long file have Open, Close, Low, High etc saved? If not we should have it". The closes of each case here are made by
the price job's own build(), and the bars must come to them.
"""
import json
import re
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import numpy as np
import pandas as pd
import pytest
import yaml

import src.engine.pipeline  # noqa: F401  (import order: avoids a circular import)
from scripts import build_nse_long_ohlcv as b
from scripts import build_nse_long_prices as job
from scripts import check_long_ohlcv as guard
from scripts import ohlcv_same
from src.loaders import nse_history as nh
from src.loaders import nse_ohlcv as no

ROOT = Path(__file__).resolve().parents[1]
DAYS = pd.bdate_range("2016-01-04", periods=8)
NONE = pd.DataFrame(columns=["date", "series", "symbol", "ex_date", "purpose", "kind", "price_factor"])


def _bars(symbol, closes, series="EQ", days=DAYS, volume=1000.0):
    return pd.DataFrame({"date": days[:len(closes)], "mkt": "N", "series": series, "symbol": symbol, "close": [float(c) for c in closes],
                         "prev_close": np.nan, "open": [c * 0.99 for c in closes], "high": [c * 1.03 for c in closes],
                         "low": [c * 0.97 for c in closes], "volume": volume, "value": [c * volume for c in closes]})


def _action(symbol, day, kind, purpose, factor=np.nan):
    return {"date": day, "series": "EQ", "symbol": symbol, "ex_date": day, "purpose": purpose, "kind": kind, "price_factor": factor}


def _make(rows, actions=(), notes=None, keep=None, cells=None, bse=None, closes=None):
    """(the bars, the closes of the price job's own build, the old tickers). `cells` are the days bse_fill would have added; `closes` in place of the job's."""
    prices = pd.concat(rows, ignore_index=True)
    actions, notes = pd.DataFrame(list(actions), columns=NONE.columns), notes or {}
    keep = keep or sorted(prices["symbol"].unique())

    def fill(close, *_a, **_k):
        if cells is None:
            return close, pd.DataFrame(columns=b.bse_fill.CELL_COLUMNS), pd.DataFrame(columns=b.bse_fill.GAP_COLUMNS)
        more = cells.assign(date=pd.to_datetime(cells["date"])).pivot(index="date", columns="symbol", values="bse_close")
        return close.combine_first(more), cells, pd.DataFrame(columns=b.bse_fill.GAP_COLUMNS)

    with mock.patch.object(b.bse_fill, "fill", side_effect=fill), \
            mock.patch.object(b.pd, "read_parquet", side_effect=lambda path, **_k: bse):
        made, _v, _r = job.build(prices.drop(columns="open"), actions, notes, notes.get("renames") or {}, keep, bse=pd.DataFrame())
        bars, repeats = b.make(made if closes is None else closes, prices, actions, notes, Path("bse"))
    assert (bars["high"] >= bars["low"]).all()
    return bars, made, repeats


def _by_day(bars):
    return bars.set_index(["ticker", "date"])


SPLIT = _action("SPLT", DAYS[3], "split", "Fv Split Rs.10 To Rs.2", 0.2)


# ── what the columns hold ────────────────────────────────────────────────────

def test_a_split_multiplies_volume_and_a_demerger_does_not():
    bars, _, _ = _make([_bars("SPLT", [500, 505, 510, 102, 103]), _bars("DMRG", [200, 202, 204, 120, 121])],
                       [SPLIT, _action("DMRG", DAYS[3], "demerger", "Demerger")])
    s, d = _by_day(bars).loc["SPLT"], _by_day(bars).loc["DMRG"]
    assert s["volume"].tolist() == [5000, 5000, 5000, 1000, 1000] and s["high"].iloc[0] == pytest.approx(500 * 1.03 * 0.2)
    assert d["volume"].tolist() == [1000] * 5 and d["price_factor"].iloc[0] == pytest.approx(120 / 204)
    assert d["share_factor"].eq(1).all() and d["raw_close"].iloc[0] == 200 and d["open"].iloc[0] == pytest.approx(200 * .99 * 120 / 204)
    assert list(bars.columns) == no.COLUMNS


def test_the_rupees_traded_are_never_adjusted_and_the_mirrors_days_are_put_right():
    """R2's mirror rows of 2010-2018 carry the value x 1e5, whole days at a time (src/loaders/nse_value.py)."""
    rows = [_bars("SPLT", [500, 505, 510, 102, 103]), _bars("OTHR", [50, 51, 52, 53, 54])]
    want = {r["symbol"].iloc[0]: r["value"].tolist() for r in rows}
    for r in rows:
        r.loc[1:2, "value"] *= 1e5
    bars, _, _ = _make(rows, [SPLIT])
    assert {t: _by_day(bars).loc[t]["value"].tolist() for t in want} == want


def test_a_bonus_and_a_large_dividend_of_one_day_are_told_apart():
    bars, _, _ = _make([_bars("BOTH", [400, 400, 400, 150, 151])],
                       [_action("BOTH", DAYS[3], "bonus", "Bonus 1:1", 0.5), _action("BOTH", DAYS[3], "dividend", "Dividend Rs 100 Per Share")])
    first = bars.iloc[0]
    assert first["share_factor"] == 0.5 and first["volume"] == 2000
    assert first["price_factor"] < 0.45                    # the dividend is in the price alone


def test_rights_and_dividends_leave_volume_alone():
    bars, _, _ = _make([_bars("RGHT", [100, 100, 100, 76, 76]), _bars("DVDD", [100, 100, 100, 80, 80])],
                       [_action("RGHT", DAYS[3], "rights", "Rights 1:1 @ Premium Rs 40"), _action("DVDD", DAYS[3], "dividend", "Dividend Rs 20 Per Share")])
    assert bars["volume"].eq(1000).all() and _by_day(bars).loc["DVDD"]["price_factor"].iloc[0] == pytest.approx(0.8)


def test_a_renamed_company_has_its_whole_past_once_and_a_correction_says_what_it_did_to_the_shares():
    """A 1:10 consolidation at a rename (PAISALO 2011) divides volume by ten; a priced demerger (PAISALO 2012) leaves it."""
    old, new = _bars("OLDN", [10, 11, 10], volume=5000.0), _bars("PAISALO", [101, 100, 98, 99], days=DAYS[3:])
    notes = {"renames": {"OLDN": {"new_symbol": "PAISALO"}}, "corrections": [
        {"symbol": "PAISALO", "before": "2011-10-17", "factor": 10.0}, {"symbol": "PAISALO", "before": str(DAYS[5].date()), "factor": 0.95}]}
    with mock.patch.dict(no.SHARE_CORRECTIONS, {("PAISALO", str(DAYS[3].date())): None}):
        notes["corrections"][0]["before"] = str(DAYS[3].date())
        bars, made, repeats = _make([old, new], [], notes, keep=["PAISALO", "OLDN"])
    s = _by_day(bars).loc["PAISALO"]
    assert s["volume"].tolist() == [500, 500, 500, 1000, 1000, 1000, 1000] and s["price_factor"].iloc[0] == pytest.approx(9.5)
    assert set(made) == {"PAISALO", "OLDN"} and repeats == {"OLDN": "PAISALO"} and set(bars["ticker"]) == {"PAISALO"}


def test_a_correction_that_replaces_an_action_takes_its_shares_too():
    notes = {"corrections": [{"symbol": "WRNG", "before": str(DAYS[3].date()), "factor": 0.25, "share_factor": 0.25}]}
    bars, _, _ = _make([_bars("WRNG", [100, 100, 100, 26, 26])], [_action("WRNG", DAYS[3], "split", "Fv Split Rs.10 To Rs.3", 0.3)], notes)
    assert bars["share_factor"].iloc[0] == 0.25 and bars["price_factor"].iloc[0] == 0.25


def test_of_two_series_the_row_the_close_came_from_is_used_and_a_zero_is_blank():
    """EQ before T0 (a T0 row carries EQ's close with a two-share range) and before BE; NSE's 0 is no price."""
    t0 = _bars("AAAA", [100, 101]).assign(series="T0", open=100.4, high=100.5, low=100.4, volume=2.0)
    bars, _, _ = _make([t0, _bars("AAAA", [100, 101])])
    assert bars["volume"].eq(1000).all() and set(bars["series"]) == {"EQ"}
    rows = _bars("AAAA", [100, 101])
    rows.loc[1, ["open", "high", "low"]] = 0.0
    day = no.day_rows(rows)
    assert day.loc[1, ["open", "high", "low"]].isna().all() and day.loc[0, "open"] > 0


def test_a_day_filled_from_bse_carries_bses_own_bar_and_its_flag():
    nse = _bars("SPLT", [100, 101, 102, 21, 22]).drop(index=[1])
    cells = pd.DataFrame({"symbol": ["SPLT"], "date": [DAYS[1].date()], "bse_code": [500001], "bse_close": [101.5]})
    bse = pd.DataFrame({"date": [DAYS[1], DAYS[1]], "code": [500001, 500002], "open": [100.5, 1], "high": [103.0, 1], "low": [99.0, 1], "shares": [50, 1],
                        "value": [5060.0, 1]})
    bars, _, _ = _make([nse, _bars("OTHR", [1, 2, 3, 4, 5])], [SPLIT], cells=cells, bse=bse)
    d = _by_day(bars).loc[("SPLT", DAYS[1])]
    assert d["exchange"] == "BSE" and d["high"] == pytest.approx(103 * .2) and d["volume"] == 250 and d["raw_close"] == 101.5 and d["value"] == 5060
    assert (bars["exchange"] == "NSE").sum() == 9


def test_every_correction_that_multiplied_shares_is_named():
    """A new correction in notes.json whose words read like a split stops here until SHARE_CORRECTIONS says what it did to the shares."""
    kept_apart = {("FEL", "2008-11-05"), ("GUJNRECOKE", "2010-05-06"), ("JISLJALEQS", "2011-11-08"),    # a bonus in another kind of share
                  ("SUNCLAYLTD", "2023-03-24")}
    listed = json.loads((ROOT / "data/nse_prices/notes.json").read_text(encoding="utf-8"))["corrections"]
    for c in no.with_shares(listed):
        ratio = re.search(r"split of|\bsplit\b|bonus|consolidation|new shares \(Rs 2\) for every 20|for every 2 shares held, 1", c["evidence"], re.I)
        if ratio and "share_factor" not in c:
            assert (c["symbol"], c["before"]) in kept_apart, c["symbol"]
        if "share_factor" in c and c["symbol"] not in ("KIRLOSBROS", "ASIANHOTNR"):      # these two also handed out a new company
            assert c["share_factor"] == c["factor"], c["symbol"]
    assert set(no.SHARE_CORRECTIONS) <= {(c["symbol"], c["before"]) for c in listed}


# ── one night and the next ───────────────────────────────────────────────────

A, B = [500, 505, 510, 515, 520], [50, 51, 52, 53, 54]


def test_a_night_that_only_adds_a_day_leaves_every_old_row_as_it_was():
    before, _, _ = _make([_bars("SPLT", A[:4]), _bars("OTHR", B[:4])])
    after, _, _ = _make([_bars("SPLT", A), _bars("OTHR", B)])
    old = after[after["date"] < DAYS[4]].reset_index(drop=True)
    pd.testing.assert_frame_equal(old, before, check_exact=True)
    assert len(after) == len(before) + 2 and after["date"].max() == DAYS[4]


def test_a_new_split_moves_the_whole_past_and_last_nights_closes_are_refused():
    before, closes, _ = _make([_bars("SPLT", A[:3]), _bars("OTHR", B[:3])])
    rows = [_bars("SPLT", [500, 505, 510, 102]), _bars("OTHR", B[:4])]
    after, new, _ = _make(rows, [SPLIT])
    old, now = _by_day(before).loc["SPLT"], _by_day(after).loc["SPLT"].iloc[:3]
    for c in ("open", "high", "low", "close"):
        np.testing.assert_allclose(now[c], old[c] * 0.2, rtol=2e-7)
    assert now["volume"].tolist() == [5000] * 3 and now["value"].tolist() == old["value"].tolist() and now["raw_close"].tolist() == old["raw_close"].tolist()
    pd.testing.assert_frame_equal(_by_day(after).loc["OTHR"].iloc[:3], _by_day(before).loc["OTHR"], check_exact=True)      # the other stock as it was
    with pytest.raises(ValueError, match="3 adjusted closes are not the published ones, the first SPLT 2016-01-04"):
        _make(rows, [], closes=new)                                            # the split is in the published closes and not in our list
    with pytest.raises(ValueError, match="the rows hold 4 sessions to 2016-01-07, the published closes 3 to 2016-01-06"):
        _make(rows, [SPLIT], closes=closes)                                    # the closes of the night before


def test_one_changed_close_stops_the_build():
    rows = [_bars("SPLT", A), _bars("OTHR", B)]
    _, closes, _ = _make(rows)
    for change, why in ((lambda x: np.nextafter(x, np.float32(1e9)), "1 adjusted closes are not the published ones, the first OTHR 2016-01-06"),
                        (lambda x: np.float32(np.nan), "1 closes of the rows are not in the published file, the first OTHR 2016-01-06")):
        other = closes.copy()
        other.loc[DAYS[2], "OTHR"] = change(closes.loc[DAYS[2], "OTHR"])
        with pytest.raises(ValueError, match=why):
            _make(rows, closes=other)
    short = [rows[0], rows[1].drop(index=2)]
    with pytest.raises(ValueError, match="1 adjusted closes have no row of the day behind them"):
        _make(short, closes=closes)


# ── the guard, on the written file ───────────────────────────────────────────

def _written(folder, bars, repeats=None):
    folder.mkdir(exist_ok=True)
    path = folder / no.OHLCV_FILE
    no.write(bars, path)
    (folder / no.REPORT_FILE).write_text(json.dumps({"file": path.name, **no.summary(bars), "repeats": repeats or {}, "sha256": b.sha256(path)}), encoding="utf-8")
    return folder


@pytest.fixture
def night(tmp_path):
    """A file and the closes it was made from, one of them under two names."""
    old, new = _bars("OLDN", [10, 11, 10]), _bars("NEWN", [9, 10, 11, 12], days=DAYS[3:])
    bars, closes, repeats = _make([old, new, _bars("SPLT", [500, 505, 510, 102, 103, 104, 105])], [SPLIT],
                                  {"renames": {"OLDN": {"new_symbol": "NEWN"}}}, keep=["NEWN", "OLDN", "SPLT"])
    site = tmp_path / "site"
    site.mkdir()
    closes.to_parquet(site / guard.CLOSE_FILE)
    return SimpleNamespace(new=_written(tmp_path / "new", bars, repeats), site=site, bars=bars, closes=closes, repeats=repeats, tmp=tmp_path)


def test_the_guard_lets_the_right_file_through(night, capsys):
    assert night.repeats == {"OLDN": "NEWN"} and guard.problems(night.new, night.site) == []
    assert guard.main(["--new", str(night.new), "--site", str(night.site), "--last", str(night.new)]) == 0
    assert "Every published close stands in the file" in capsys.readouterr().out


@pytest.mark.parametrize("name", ["SPLT", "OLDN"])
@pytest.mark.parametrize("value", ["next", "gone", "more"])
def test_the_guard_refuses_on_a_single_close(night, name, value, capsys):
    """One unit of the last place, one close missing, one too many: under a stock's own name or its old ticker."""
    c = night.closes.copy()
    if value == "more":
        c.loc[pd.Timestamp("2016-01-14"), name] = np.float32(1)
    else:
        c.loc[DAYS[1], name] = np.nextafter(c.loc[DAYS[1], name], np.float32(0)) if value == "next" else np.nan
    c.to_parquet(night.site / guard.CLOSE_FILE)
    found = guard.problems(night.new, night.site)
    assert len(found) == 1 and "not the published ones" in found[0] and f"{name}: 1 closes" in found[0]
    assert guard.main(["--new", str(night.new), "--site", str(night.site)]) == 1 and "not published, the file before stays" in capsys.readouterr().out


def test_the_guard_refuses_closes_that_moved_on_while_the_file_was_made(night):
    c = pd.concat([night.closes, night.closes.iloc[-1:].set_axis(pd.DatetimeIndex(["2016-01-14"]))])
    c.to_parquet(night.site / guard.CLOSE_FILE)
    assert "3 names" in guard.problems(night.new, night.site)[0]


def test_the_guard_refuses_a_stock_nobody_published(night):
    night.closes.drop(columns="SPLT").to_parquet(night.site / guard.CLOSE_FILE)
    assert "stocks the published closes do not have: SPLT" in guard.problems(night.new, night.site)[0]


def test_a_few_misprinted_bars_go_out_named_and_many_or_one_of_tonight_do_not(night, monkeypatch):
    def found(rows):
        bars = night.bars.assign(low=night.bars["low"].mask(rows, night.bars["high"] * 2))
        return bars, " / ".join(guard.problems(_written(night.tmp / "few", bars, night.repeats), night.site, night.new))
    last = night.bars["date"].eq(night.bars["date"].max())
    one = pd.Series(False, index=night.bars.index)
    one[night.bars.index[~last][0]] = True
    bars, said = found(one)
    row = bars[one].iloc[0]
    assert said == ""
    assert no.summary(bars)["high_under_the_low"] == [f"{row['ticker']} {row['date'].date()}"]
    assert "1 rows have a high under the low, the newest" in found(last & ~last.duplicated())[1]
    monkeypatch.setattr(guard, "MISPRINTS", 0)
    assert "1 rows have a high under the low" in found(one)[1]


def test_the_guard_refuses_a_file_that_is_not_whole(night):
    def found(bars, repeats=night.repeats):
        return " / ".join(guard.problems(_written(night.tmp / "x", bars, repeats), night.site, night.new))
    bars = night.bars
    assert found(bars) == ""
    assert "too few opens, the first 2016" in found(bars.assign(open=np.nan))
    assert "high under the low" in found(bars.assign(low=bars["high"] * 2))
    assert "not above zero" in found(bars.assign(share_factor=0.0))
    assert "by ticker and then by date" in found(bars.iloc[::-1])
    assert "by ticker and then by date" in found(pd.concat([bars, bars.iloc[-1:]]))
    assert "1 names: OLDN: 7 closes" in found(bars, {})                            # an old ticker the report does not tell of
    assert "the last file 7 to 2016-01-12" in found(bars[bars["date"] < DAYS[5]])
    assert "the columns are" in found(bars.assign(more=1.0))
    last = json.loads((night.new / no.REPORT_FILE).read_text())
    for what in ("rows", "tickers"):                                               # a hundredth fewer may be a rename that was joined
        for more, word in ((1.005, ""), (1.02, "the last file")):
            (night.tmp / no.REPORT_FILE).write_text(json.dumps({**last, what: last[what] * more}))
            assert word in " / ".join(got := guard.problems(night.new, night.site, night.tmp)) and bool(got) == bool(word), (what, more)


def test_the_guard_refuses_what_is_not_there(night):
    (night.new / no.REPORT_FILE).write_text((night.new / no.REPORT_FILE).read_text().replace("2016-01-12", "2016-01-13"))
    assert guard.problems(night.new, night.site) == ["the report is not this file's"]
    assert "could not be downloaded again" in guard.problems(night.new, night.tmp)[0]
    assert "was made" in guard.problems(night.tmp, night.site)[0]


# ── the day's open, kept in a pack of its own ────────────────────────────────

class _R2:
    """R2 with a table a session; `refuse` names the days it does not give."""

    def __init__(self, rows, refuse=()):
        self.rows, self.refuse, self.asked = rows, set(refuse), []

    def resolve_current(self, dataset, as_of):
        return as_of

    def read_parquet(self, day):
        if day in self.refuse:
            raise RuntimeError("ClientError")
        self.asked.append(day)
        return self.rows[self.rows["date"] == pd.Timestamp(day)].reset_index(drop=True)


@pytest.fixture
def packs(tmp_path, monkeypatch):
    monkeypatch.setattr("scripts.nse_history_audit.RETRY_PAUSE_S", 0)
    rows = pd.concat([_bars("SPLT", A), _bars("OTHR", B), _bars("NEXT", B)], ignore_index=True)
    raw = tmp_path / "raw.parquet"

    def have(n, rows=rows):                    # the raw pack with the first n sessions, as the price job writes it: no opens
        rows[rows["date"] < DAYS[n]].drop(columns="open").to_parquet(raw, index=False)
        return b.pack_marks(raw)

    def ask(r2, marks, old="none.parquet", new="new.parquet", n=5):
        return b.open_pack(r2, tmp_path / old, [d.date() for d in DAYS[:n]], marks, tmp_path / new, 2)
    return SimpleNamespace(rows=rows, have=have, ask=ask, tmp=tmp_path)


def test_the_first_run_reads_every_session_and_the_nights_after_only_what_is_new(packs):
    r2 = _R2(packs.rows)
    use, fresh, read = packs.ask(r2, packs.have(3))
    assert sorted(r2.asked) == [str(d.date()) for d in DAYS[:5]] and read == {"newer_than_the_raw_pack": 2, "for_the_open_alone": 3}
    kept = pd.read_parquet(use)
    assert list(kept.columns) == no.OPEN_COLUMNS and len(kept) == 9 and set(fresh["date"]) == set(DAYS[3:5]) and fresh["open"].notna().all()
    # the next night, a session more on R2: the raw pack is Saturday's, so its newer sessions are read for their rows and nothing else is
    r2 = _R2(packs.rows)
    use, fresh, _ = packs.ask(r2, packs.have(3), old="new.parquet", new="n2.parquet")
    assert sorted(r2.asked) == [str(d.date()) for d in DAYS[3:5]] and use.name == "new.parquet" and not (packs.tmp / "n2.parquet").exists()
    # Saturday: the raw pack has them now
    r2 = _R2(packs.rows)
    use, fresh, _ = packs.ask(r2, packs.have(5), old="new.parquet", new="n3.parquet")
    assert sorted(r2.asked) == [str(d.date()) for d in DAYS[3:5]] and len(pd.read_parquet(use)) == 15 and fresh.empty
    r2 = _R2(packs.rows)
    packs.ask(r2, packs.have(5), old="n3.parquet", new="n4.parquet")
    assert r2.asked == []


def test_a_session_revised_since_is_read_again(packs):
    packs.ask(_R2(packs.rows), packs.have(5))
    later = packs.rows.copy()
    later.loc[(later["date"] == DAYS[1]) & (later["symbol"] == "OTHR"), ["open", "high"]] = [99.0, 101.0]
    r2 = _R2(later)
    use, _, _ = packs.ask(r2, packs.have(5, later), old="new.parquet", new="n2.parquet")
    assert r2.asked == [str(DAYS[1].date())]
    kept = pd.read_parquet(use).set_index(["symbol", "date"])["open"]
    assert kept["OTHR", DAYS[1]] == 99.0 and kept["OTHR", DAYS[2]] == B[2] * 0.99 and len(kept) == 15


def test_a_session_r2_does_not_give_stops_the_run_and_what_was_read_is_kept(packs):
    with pytest.raises(b.Stop, match=r"1 sessions on R2 could not be read \(2016-01-06\); what was read of the opens is kept"):
        packs.ask(_R2(packs.rows, refuse=["2016-01-06"]), packs.have(5))
    assert pd.read_parquet(packs.tmp / "new.parquet")["date"].nunique() == 4
    r2 = _R2(packs.rows)
    packs.ask(r2, packs.have(5), old="new.parquet", new="n2.parquet")
    assert r2.asked == ["2016-01-06"]


def test_a_sessions_mark_is_of_its_rows_and_not_of_their_order_or_how_they_are_cut(packs):
    rows = packs.rows
    want = no.day_marks(rows)
    assert no.day_marks(rows.iloc[::-1]) == want and len(set(want.values())) == 5
    a, c = no.day_marks(rows.iloc[:7]), no.day_marks(rows.iloc[7:])
    assert {d: (a.get(d, 0) + c.get(d, 0)) % 2**64 for d in want} == want == packs.have(5)
    for col in ("close", "high", "low", "volume", "series", "symbol"):
        other = rows.copy()
        other.loc[0, col] = "BE" if col in ("series", "symbol") else other.loc[0, col] + 0.01
        assert no.day_marks(other)[DAYS[0]] != want[DAYS[0]], col


# ── the whole run ────────────────────────────────────────────────────────────

@pytest.fixture
def house(tmp_path, monkeypatch):
    """The release's files and R2, small: TCS and ITC, and a run of scripts/build_nse_long_ohlcv.py on them."""
    monkeypatch.setattr("scripts.nse_history_audit.RETRY_PAUSE_S", 0)
    rows = pd.concat([_bars("TCS", [2400, 2410, 2420, 2430, 2440, 2450]), _bars("ITC", [320, 321, 322, 323, 324, 325])], ignore_index=True)
    bse = pd.DataFrame({"date": [DAYS[0]], "code": [1], "name": ["X"], "close": [1.0], "shares": [1], "isin": ["INE000A01010"], "open": [1.0], "high": [1.0],
                        "low": [1.0], "value": [1.0]})
    acts = pd.DataFrame([{**_action("TCS", DAYS[0], "dividend", "Dividend Rs 5 Per Share"), "r2_day": DAYS[0]}])
    for d in ("site", "pack", "bse"):
        (tmp_path / d).mkdir()
    bse.to_parquet(tmp_path / "bse/bse_daily.parquet")
    acts.to_parquet(tmp_path / "pack/nse_actions_pack.parquet")
    h = SimpleNamespace(tmp=tmp_path, rows=rows, sessions=6, refuse=())

    def publish(n, packed):
        have = rows[rows["date"] < DAYS[n]].drop(columns="open")
        rows[rows["date"] < DAYS[packed]].drop(columns="open").to_parquet(tmp_path / "pack/nse_raw_pack.parquet", index=False)
        close, _v, rep = job.build(have, NONE, {}, {}, ["TCS", "ITC"])
        close.to_parquet(tmp_path / "site/nse_long_close.parquet")
        (tmp_path / "site/nse_long_report.json").write_text(json.dumps({**rep, "since": "2008-01-01", "until": str(DAYS[n - 1].date())}))

    def run(out="out", opens="opens.parquet"):
        h.r2 = _R2(rows, h.refuse)
        real = h.r2.read_parquet
        h.r2.read_parquet = lambda ref: acts.drop(columns="r2_day") if ref == "actions" else real(ref)
        h.r2.resolve_current = lambda ds, as_of: as_of if ds == nh.R2_PRICES else "actions"
        days = {nh.R2_PRICES: {d.date() for d in DAYS[:h.sessions]}, nh.R2_ACTIONS: {DAYS[0].date()}, nh.R2_ACTIONS_HISTORY: {DAYS[0].date()}}
        monkeypatch.setattr(nh, "r2_days", lambda _a, ds=nh.R2_PRICES: days[ds])
        monkeypatch.setattr("src.storage.r2.R2Config.from_env", staticmethod(lambda: None))
        monkeypatch.setattr("src.storage.r2.R2Archive", lambda _c: None)
        monkeypatch.setattr("src.storage.reader.R2DatasetReader", lambda _a: h.r2)
        return b.main(["--site", str(tmp_path / "site"), "--pack", str(tmp_path / "pack"), "--bse", str(tmp_path / "bse/bse_daily.parquet"),
                       "--opens", str(tmp_path / opens), "--out", str(tmp_path / out), "--workers", "2"])
    h.publish, h.run = publish, run
    return h


def _report(h, out="out"):
    return json.loads((h.tmp / out / no.REPORT_FILE).read_text(encoding="utf-8"))


def test_two_nights_from_the_release_and_back(house):
    house.publish(5, packed=4)
    assert house.run() == 0
    r = _report(house)
    assert r["last_session"] == "2016-01-08" and r["rows"] == 10 and r["sessions_read_from_r2"] == {"newer_than_the_raw_pack": 1, "for_the_open_alone": 4}
    assert set(r["made_from"]) == {"nse_long_close.parquet", "nse_raw_pack.parquet"} and r["sha256"] == b.sha256(house.tmp / "out" / no.OHLCV_FILE)
    assert guard.problems(house.tmp / "out", house.tmp / "site") == []      # R2's sixth session, later than the closes, is not in it
    (house.tmp / "opens.parquet").write_bytes((house.tmp / "out" / no.OPEN_PACK_FILE).read_bytes())
    house.publish(6, packed=4)
    assert house.run("out2") == 0 and sorted(house.r2.asked) == ["2016-01-08", "2016-01-11"] and not (house.tmp / "out2" / no.OPEN_PACK_FILE).exists()
    assert _report(house, "out2")["rows"] == 12 and guard.problems(house.tmp / "out2", house.tmp / "site", house.tmp / "out") == []


def test_what_is_missing_stops_the_run_and_leaves_no_file(house, capsys):
    def stops(why, **change):
        for k, v in change.items():
            setattr(house, k, v)
        assert house.run() == 1
        said = capsys.readouterr().out
        assert why in said and "the one before stays" in said, said
        assert not (house.tmp / "out" / no.OHLCV_FILE).exists() and not (house.tmp / "out" / no.REPORT_FILE).exists()
    stops("could not be read")                                                          # the long file was not downloaded
    house.publish(6, packed=5)
    stops("R2 lists 5 sessions to 2016-01-08; the published closes end 2016-01-11", sessions=5)
    stops("1 sessions on R2 could not be read (2016-01-11)", sessions=6, refuse=["2016-01-11"])
    assert (house.tmp / "out" / no.OPEN_PACK_FILE).exists()                              # the other five are kept
    house.refuse = ()
    site = house.tmp / "site/nse_long_report.json"
    site.write_text(site.read_text().replace('"last_session": "2016-01-11"', '"last_session": "2016-01-08"'))
    stops("are not of one build")
    house.publish(6, packed=5)
    (house.tmp / "bse/bse_daily.parquet").unlink()
    stops("bse_daily.parquet could not be downloaded")


def test_half_a_day_on_r2_when_the_closes_were_made_is_not_passed_over(house, capsys):
    """The closes were made from a session's first part and R2 has all of it since: the bars would hold closes nobody published."""
    house.publish(6, packed=5)
    c = pd.read_parquet(house.tmp / "site/nse_long_close.parquet")
    c.loc[DAYS[5], "ITC"] = np.nan
    c.to_parquet(house.tmp / "site/nse_long_close.parquet")
    assert house.run() == 1 and "1 closes of the rows are not in the published file, the first ITC 2016-01-11" in capsys.readouterr().out


# ── the workflow ─────────────────────────────────────────────────────────────

WORKFLOWS = ROOT / ".github" / "workflows"


@pytest.fixture(scope="module")
def flow():
    return yaml.safe_load((WORKFLOWS / "nse_long_ohlcv.yml").read_text(encoding="utf-8"))


def test_it_follows_the_price_job_and_touches_nothing_of_it(flow):
    on, prices = flow[True], yaml.safe_load((WORKFLOWS / "nse_long_prices.yml").read_text(encoding="utf-8"))
    assert on["workflow_run"] == {"workflows": [prices["name"]], "types": ["completed"], "branches": ["main"]} and "workflow_dispatch" in on
    job_ = flow["jobs"]["build"]
    assert "github.event.workflow_run.conclusion == 'success'" in job_["if"]
    assert job_["steps"][0]["with"]["ref"] == "${{ github.event.workflow_run.head_sha || github.sha }}"       # the commit the closes were made on
    # a run waiting in the price job's own group could push a waiting price job out of the queue
    assert flow["concurrency"] == {"group": "nse-long-ohlcv", "cancel-in-progress": False} and prices["concurrency"]["group"] != "nse-long-ohlcv"
    assert "ohlcv" not in (WORKFLOWS / "nse_long_prices.yml").read_text(encoding="utf-8")
    watched = yaml.safe_load((WORKFLOWS / "scheduled_failure_alert.yml").read_text(encoding="utf-8"))[True]["workflow_run"]["workflows"]
    assert flow["name"] in watched


def test_nothing_goes_out_before_the_guard_and_the_report_goes_last(flow):
    steps = flow["jobs"]["build"]["steps"]
    runs = [s.get("run", "") for s in steps]
    at = lambda word: next(i for i, r in enumerate(runs) if word in r)  # noqa: E731
    build, keep, check, out = at("build_nse_long_ohlcv.py"), at("release upload data-latest data_cache/nse_ohlcv/nse_open_pack"), at("check_long_ohlcv.py"), \
        at("nse_ohlcv/nse_long_ohlcv.parquet")
    assert build < keep < check < out == len(steps) - 1
    assert runs[check].index("gh release download") < runs[check].index("check_long_ohlcv.py") and "set -euo pipefail" in runs[check]
    assert "--dir fresh --pattern nse_long_close.parquet" in runs[check] and "--site fresh --last last" in runs[check]
    assert runs[out].index("nse_long_ohlcv.parquet") < runs[out].index("nse_long_ohlcv_report.json") and "!cancelled()" in steps[keep]["if"]
    assert all("continue-on-error" not in s for s in steps) and "if" not in steps[0]
    assert {s["if"] for s in steps[2:] if s is not steps[keep]} == {"steps.look.outputs.new == 'yes'"}
    names = re.findall(r"upload data-latest (\S+)", "\n".join(runs))
    assert [n.rsplit("/", 1)[1] for n in names] == [no.OPEN_PACK_FILE, no.OHLCV_FILE, no.REPORT_FILE]          # and nothing of the price job's
    assert "r2_publish" not in "\n".join(runs)
    fetch = steps[at("get opens")]                                                       # opens=yes by hand: the kept opens are left, so all are read
    assert fetch["env"] == {"AGAIN": "${{ inputs.opens }}"} and '"$AGAIN" != "yes" ]; then' in fetch["run"]


def test_a_run_with_nothing_new_ends_at_once(tmp_path, capsys):
    made = {"file": no.OHLCV_FILE, "sha256": "f", "made_from": {"nse_long_close.parquet": "c", "nse_raw_pack.parquet": "p"}}
    listed = {"nse_long_close.parquet": "sha256:c", "nse_raw_pack.parquet": "sha256:p", no.OHLCV_FILE: "sha256:f", "x.json": "none"}
    tsv = lambda **k: "".join(f"{n}\t{d}\n" for n, d in {**listed, **k}.items())  # noqa: E731
    assert ohlcv_same.same(tsv(), json.dumps(made))
    for name in (n for n in listed if n != "x.json"):
        assert not ohlcv_same.same(tsv(**{name: "sha256:z"}), json.dumps(made)) and not ohlcv_same.same(tsv(**{name: "none"}), json.dumps(made))
    assert not ohlcv_same.same("", json.dumps(made)) and not ohlcv_same.same(tsv(), "{}") and not ohlcv_same.same(tsv(), "half a fil")
    a, r = tmp_path / "a.tsv", tmp_path / "r.json"
    a.write_text(tsv())
    assert ohlcv_same.main([str(a), str(r)]) == 1                                         # the first file
    r.write_text(json.dumps(made))
    assert ohlcv_same.main([str(a), str(r)]) == 0 and "nothing to do" in capsys.readouterr().out


def test_the_sessions_to_read():
    d, t = [date(2016, 1, 4), date(2016, 1, 5), date(2016, 1, 6)], [pd.Timestamp(2016, 1, k) for k in (4, 5, 6)]
    assert b.to_read(d, {t[0]: 1, t[1]: 2}, {t[0]: 1, t[1]: 9}) == ([d[2]], [d[1]])
