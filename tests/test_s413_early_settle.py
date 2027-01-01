"""S413: today's session may settle before 22:30 IST, on a proof. One test a risk, with faked clocks, files and sites.

The rule is src/core/early_settle.py; the risks are the table of docs/archive/S413_EARLY_PRICES_2027-01-01.md."""
from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import zipfile
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from email.utils import format_datetime
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
for p in (str(ROOT), str(ROOT / "scripts"), str(ROOT / "tests")):
    if p not in sys.path:
        sys.path.insert(0, p)

import _gha_expr as gha  # noqa: E402
import fetch_done as fd  # noqa: E402

from scripts import build_extra_universe, build_nse_long_prices, early_look, screener_catchup as sc  # noqa: E402
from scripts import sync_screener as sync  # noqa: E402
from src.core import early_settle as es  # noqa: E402
from src.core import market_time as mt  # noqa: E402
from src.loaders import screener_walk as walk  # noqa: E402

DAY = date(2027, 1, 12)                       # a Tuesday in mid-month
BEFORE = date(2027, 1, 11)
SHARES = [f"S{i:03d}" for i in range(300)]
FUT = set(SHARES[:60])


def ist(hour: int, minute: int = 0, day: date = DAY) -> datetime:
    return datetime(day.year, day.month, day.day, hour, minute, tzinfo=mt.INDIA_TZ)


PROOF = ist(16, 47)


@pytest.fixture
def on(monkeypatch):
    monkeypatch.setattr(mt, "EARLY_SETTLE_FROM", date(2027, 1, 4))


def _rows(symbols=SHARES, series="EQ") -> pd.DataFrame:
    return pd.DataFrame({"symbol": list(symbols), "series": series, "close": [100.0 + i for i in range(len(symbols))],
                         "prev_close": [99.0 + i for i in range(len(symbols))],
                         "volume": [1000.0 + i for i in range(len(symbols))]})


def _nse(**change) -> es.NseDay:
    return replace(es.NseDay(DAY, PROOF, _rows(), _rows(), es.MEMBERS), **change)


def _shown(nse: es.NseDay, n: int = es.DRAW) -> dict[str, es.Shown]:
    rows = nse.full.set_index("symbol")
    return {s: es.Shown(DAY, rows.at[s, "close"], rows.at[s, "volume"] * 1.06) for s in SHARES[:n]}


def _with(frame: pd.DataFrame, symbol: str, **values) -> pd.DataFrame:
    out = frame.copy()
    for column, value in values.items():
        out.loc[out["symbol"] == symbol, column] = value
    return out


# ── The one answer, and its switch ────────────────────────────────────────────

def test_switched_off_no_proof_counts_anywhere(monkeypatch, tmp_path):
    """EARLY_SETTLE_FROM = None is 22:30 IST for every session, a proof already in the published store included."""
    monkeypatch.setattr(mt, "EARLY_SETTLE_FROM", None)
    assert not mt.session_is_downloadable(DAY, now=ist(19), early=PROOF)
    assert sc.target_session(ist(19), early=PROOF) == BEFORE and sc.settled_at(DAY, PROOF) == ist(22, 30)
    assert build_nse_long_prices.default_until(ist(19), early=PROOF) == BEFORE
    monkeypatch.setenv("SCREENER_EARLY", PROOF.isoformat())
    assert sync.early_proof(ist(18, 38)) is None


def test_it_is_committed_switched_off():
    """Watching first. Whoever sets the date changes this line with it."""
    assert mt.EARLY_SETTLE_FROM is None


@pytest.mark.parametrize("now, early, settled", [
    (ist(18, 38), PROOF, True),
    (ist(18, 38), None, False),                                  # no proof: 22:30
    (ist(22, 30), None, True),
    (ist(16, 46), PROOF, False),                                 # a proof from the future
    (ist(18, 38), PROOF - timedelta(days=1), False),             # yesterday's proof says nothing of today
    (ist(18, 38), datetime(2027, 1, 12, 11, 17, tzinfo=UTC), True),     # the same instant, in UTC
])
def test_a_session_settles_on_its_own_proof_or_at_2230(on, now, early, settled):
    assert mt.session_is_downloadable(DAY, now=now, early=early) is settled


def test_a_session_before_the_first_early_one_waits(monkeypatch):
    monkeypatch.setattr(mt, "EARLY_SETTLE_FROM", date(2027, 1, 13))
    assert not mt.session_is_downloadable(DAY, now=ist(18, 38), early=PROOF)


# ── The verdict ───────────────────────────────────────────────────────────────

def _verdict(nse, shown=None, now=None, day=DAY):
    return es.verdict(day, now or ist(18, 37), nse, set(SHARES), _shown(_nse()) if shown is None else shown)


def test_both_proofs_settle_it_at_the_time_nse_wrote_its_file():
    at, why = _verdict(_nse())
    assert at == PROOF and "20 of 20" in why
    assert _verdict(_nse(), now=ist(20, 37))[0] == PROOF            # the same answer whoever asks later


@pytest.mark.parametrize("change, said", [
    ({"written": None}, "does not say"),
    ({"written": ist(16, 47, BEFORE)}, "not after the close"),                         # yesterday's file under today's name
    ({"written": ist(15, 12)}, "not after the close"),                                 # provisional, before the bell
    ({"written": ist(18, 30)}, "under 15 minutes ago"),                                # may still be being written
    ({"members": ("pd", "bc")}, "lacks mcap"),
    ({"full": _rows().iloc[:0]}, "holds no shares"),
    ({"full": _rows().iloc[:200], "bundle": _rows().iloc[:200]}, "lacks 100 of our 300"),     # half a file, twice
    ({"bundle": _rows().iloc[:200]}, "two files differ"),                              # half a file, once
    ({"bundle": _with(_rows(), "S007", close=1.0)}, "two files differ: 1"),
    ({"bundle": _with(_rows(), "S007", volume=1.0)}, "two files differ: 1"),
])
def test_a_half_finished_or_provisional_file_of_nse_is_no_proof(change, said):
    at, why = _verdict(_nse(**change))
    assert at is None and said in why


def test_no_file_no_proof():
    """A holiday the list does not know: NSE writes no file."""
    assert _verdict(None) == (None, "NSE's file of the day is not out")


def test_three_suspended_shares_do_not_make_the_file_incomplete():
    short = _rows().iloc[3:]
    assert _verdict(_nse(full=short, bundle=short), shown={s: v for s, v in _shown(_nse(), 23).items() if s in set(SHARES[3:])})[0] == PROOF


@pytest.mark.parametrize("change, said", [
    ({"close": 101.05}, "NSE's close is 100"),                       # the last trade, where NSE's close is the auction's
    ({"day": BEFORE}, "is of 2027-01-11"),                           # Screener has not written today yet
    ({"volume": 999.0}, "still being added up"),                     # volumes still growing after the close
    ({"volume": float("nan")}, "still being added up"),
])
def test_one_share_of_twenty_is_enough_to_wait(change, said):
    shown = _shown(_nse())
    shown["S000"] = replace(shown["S000"], **change)
    at, why = _verdict(_nse(), shown)
    assert at is None and said in why


def test_nineteen_answers_are_not_twenty():
    assert "19 of 20" in _verdict(_nse(), _shown(_nse(), 19))[1]


@pytest.mark.parametrize("day, said", [
    (date(2027, 1, 26), "Republic Day"),
    (date(2027, 1, 16), "no session"),                 # a Saturday
    (date(2026, 11, 8), "special"),                    # Muhurat, a Sunday: an hour in the evening
    (date(2027, 10, 29), "special"),                   # Muhurat, a Friday
    (date(2026, 2, 1), "special"),                     # a Budget Sunday
    (date(2028, 3, 7), "does not cover 2028"),
    (date(2027, 1, 27), "last 3 sessions"),
    (date(2027, 1, 28), "last 3 sessions"),            # the January signal
    (date(2027, 1, 29), "last 3 sessions"),            # and its fill
])
def test_days_that_always_wait_for_2230(on, monkeypatch, day, said):
    assert said in es.day_problem(day)
    # A sync handed a proof for such a day does not take it either.
    monkeypatch.setattr(mt, "EARLY_SETTLE_FROM", date(2026, 1, 1))
    monkeypatch.setenv("SCREENER_EARLY", ist(16, 47, day).isoformat())
    assert sync.early_proof(ist(18, 38, day)) is None


def test_the_session_before_the_last_three_may_settle_early():
    assert es.day_problem(date(2027, 1, 25)) == "" and es.day_problem(DAY) == ""


@pytest.mark.parametrize("now, problem", [(ist(17, 59), True), (ist(18), False), (ist(21), False), (ist(21, 1), True),
                                          (ist(0, 7, date(2027, 1, 13)), True)])
def test_looked_at_only_between_18_and_21(now, problem):
    """GitHub starts a run hours late or early: the code decides, not the cron. A walk begun after 21:00 would still run
    at the 22:37 call, which would then find it busy and wait for 00:07."""
    assert bool(es.hour_problem(DAY, now)) is problem


# ── The twenty ────────────────────────────────────────────────────────────────

def test_the_draw_is_the_same_all_evening_and_half_of_it_has_futures():
    fut, other = es.draw(DAY, _nse(), set(SHARES), FUT)
    assert (fut, other) == es.draw(DAY, _nse(), set(SHARES), FUT) and len(fut) == len(other) == 15
    assert set(fut) <= FUT and not set(other) & FUT
    assert es.draw(BEFORE, _nse(), set(SHARES), FUT) != (fut, other)


def test_a_share_in_two_series_or_without_a_trade_or_not_ours_is_not_drawn():
    two = pd.concat([_rows(), _rows(SHARES[:100], "BE")], ignore_index=True)
    untraded = _with(two, "S200", volume=0.0)
    full = pd.concat([untraded, _rows(["OTHER"])], ignore_index=True)
    drawn: set[str] = set()
    for n in range(40):
        for half in es.draw(DAY + timedelta(days=n), _nse(full=full), set(SHARES), set(SHARES[:200])):
            drawn |= set(half)
    assert drawn and not drawn & (set(SHARES[:100]) | {"S200", "OTHER"})


def test_a_t0_or_block_row_is_not_a_second_series():
    full = pd.concat([_rows(), _rows(SHARES, "T0"), _rows(SHARES, "BL")], ignore_index=True)
    assert len(es.draw(DAY, _nse(full=full), set(SHARES), FUT)[0]) == 15


# ── Every close of the walk, before one is kept ───────────────────────────────

def _walked(close=None, before=None, volume=None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """A walk's closes and volumes for the two sessions; `close`, `before`, `volume`: {symbol: another value}."""
    rows = _rows().set_index("symbol")
    idx = pd.DatetimeIndex([BEFORE, DAY])
    c = pd.DataFrame([rows["prev_close"], rows["close"]], index=idx)
    v = pd.DataFrame([rows["volume"] * 1.06] * 2, index=idx)
    for frame, at, values in ((c, 1, close), (c, 0, before), (v, 1, volume)):
        for sym, value in (values or {}).items():
            frame.iloc[at, frame.columns.get_loc(sym)] = value
    return c, v


def _problem(nse=None, **change) -> str:
    return es.walk_problem(_nse() if nse is None else nse, *_walked(**change), set(SHARES))


def test_a_clean_walk_is_kept():
    assert _problem() == ""


def test_one_close_that_is_not_final_stops_the_whole_session():
    """The draw says Screener has the official closes, not that it has all of them."""
    assert _problem(close={"S003": 103.4}) == "1 closes are not NSE's, though the session before was: S003"


def test_an_ex_date_today_is_kept_as_at_2230():
    """A split in the ratio 1:2 today: NSE's close is on the new basis, and its previous close on the old. Screener's
    history may be restated already or not; today's close is NSE's either way."""
    nse = _nse(full=_with(_rows(), "S003", close=51.5))
    assert _problem(nse, close={"S003": 51.5}) == ""
    assert _problem(nse, close={"S003": 51.5}, before={"S003": 51.0}) == ""


def test_an_ex_date_tomorrow_that_screener_restated_early_is_told_from_a_wrong_close():
    """Its whole series stands on the new basis, the session before too: written as it would be at 22:30, up to ten."""
    halves = lambda n: {"close": {s: (100.0 + i) / 2 for i, s in enumerate(SHARES[:n])},       # noqa: E731
                        "before": {s: (99.0 + i) / 2 for i, s in enumerate(SHARES[:n])}}
    assert _problem(**halves(1)) == "" and _problem(**halves(10)) == ""
    assert "11 shares stand on another price" in _problem(**halves(11))


def test_a_share_in_two_series_may_show_either_ones_close():
    two = pd.concat([_rows(), _rows(["S003"], "BE")], ignore_index=True)           # its BE close is 100
    assert _problem(_nse(full=two), close={"S003": 100.0}) == ""
    assert "S003" in _problem(_nse(full=two), close={"S003": 102.0})


def test_a_share_without_a_trade_is_not_judged():
    """NSE has no row for it; Screener carries the last close or nothing."""
    nse = _nse(full=_rows().query("symbol != 'S003'"))
    assert _problem(nse, close={"S003": 102.0}) == "" and _problem(nse, close={"S003": np.nan}) == ""


def test_a_new_share_must_be_right_on_its_first_day():
    assert "S003" in _problem(close={"S003": 999.0}, before={"S003": np.nan})
    assert _problem(before={"S003": np.nan}) == ""


def test_a_share_that_did_not_trade_the_session_before_is_judged_on_its_last_close():
    """NSE's previous close is that of the share's last trade too, and no day without one is given a price."""
    c, v = _walked(close={"S003": 999.0}, before={"S003": np.nan})
    older = c.iloc[[0]].set_axis(pd.DatetimeIndex([BEFORE - timedelta(days=3)]))
    for last, said in ((102.0, "1 closes are not NSE's"), (51.0, "")):          # NSE's previous close is 102
        older["S003"] = last
        why = es.walk_problem(_nse(), pd.concat([older, c]), v, set(SHARES))
        assert why.startswith(said) and bool(why) is bool(said)


def test_closes_missing_and_volumes_short_are_counted():
    assert _problem(close=dict.fromkeys(SHARES[:3], np.nan)) == ""
    assert "4 of 300 shares NSE traded have no close" in _problem(close=dict.fromkeys(SHARES[:4], np.nan))
    assert _problem(volume=dict.fromkeys(SHARES[:10], 1.0)) == ""
    assert "11 volumes are under NSE's own" in _problem(volume=dict.fromkeys(SHARES[:11], 1.0))


def test_a_walk_cut_short_or_unchecked_keeps_nothing():
    c, v = _walked()
    assert "partway" in es.walk_problem(_nse(), c, v, set(SHARES), cut_short=True)
    assert "could not be read again" in es.walk_problem(None, c, v, set(SHARES))
    assert "no row for 2027-01-12" in es.walk_problem(_nse(), c.iloc[:1], v.iloc[:1], set(SHARES))


# ── The look ──────────────────────────────────────────────────────────────────

@pytest.fixture
def sites(monkeypatch, tmp_path):
    """NSE and Screener faked; returns what was asked."""
    asked = SimpleNamespace(nse=0, screener=0, nse_day=_nse(), change={})

    def read(day):
        asked.nse += 1
        return asked.nse_day, "mark"

    def ask(halves, ids):
        asked.screener += 1
        names = halves[0][:10] + halves[1][:10]
        rows = _nse().full.set_index("symbol")
        return {s: replace(es.Shown(DAY, rows.at[s, "close"], rows.at[s, "volume"]), **asked.change) for s in names}
    monkeypatch.setattr(early_look, "read_nse", read)
    monkeypatch.setattr(early_look, "ask_screener", ask)
    monkeypatch.setattr(early_look, "listed", lambda root: set(SHARES))
    monkeypatch.setattr(early_look, "futures", lambda root: FUT)
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(tmp_path / "summary"))
    return asked


def _line(err: str) -> dict:
    return json.loads(next(x for x in err.splitlines() if x.startswith("EARLY_LOOK ")).removeprefix("EARLY_LOOK "))


def test_the_look_prints_the_proof_and_only_the_proof(on, sites, capsys, tmp_path):
    assert early_look.main([], now=ist(18, 37)) == 0
    out, err = capsys.readouterr()
    assert out == PROOF.isoformat() + "\n" and "12 Jan is settled" in err and "::" not in err
    assert _line(err)["early"] == PROOF.isoformat() and len(_line(err)["shares"]) == 20
    assert "12 Jan is settled" in (tmp_path / "summary").read_text(encoding="utf-8")


def test_while_switched_off_it_watches_and_hands_over_nothing(monkeypatch, sites, capsys):
    monkeypatch.setattr(mt, "EARLY_SETTLE_FROM", None)
    early_look.main([], now=ist(18, 37))
    out, err = capsys.readouterr()
    assert out == "" and "watching only" in err and _line(err)["early"] == PROOF.isoformat()
    early_look.main([], now=ist(22, 38))                       # NSE's file again, to compare its mark; not Screener
    assert (sites.nse, sites.screener) == (2, 1) and _line(capsys.readouterr().err)["nse_mark"] == "mark"
    early_look.main([], now=ist(14, 7))
    assert sites.nse == 2


@pytest.mark.parametrize("change", [{"close": 1.0}, {"day": BEFORE}])
def test_a_wrong_share_prints_no_proof(on, sites, capsys, change):
    sites.change = change
    early_look.main([], now=ist(18, 37))
    out, err = capsys.readouterr()
    assert out == "" and "waits for 22:30" in err


def test_a_look_that_fails_costs_the_evening_nothing(on, monkeypatch, sites, capsys):
    def broken(day):
        raise OSError("NSE refused")
    monkeypatch.setattr(early_look, "read_nse", broken)
    assert early_look.main([], now=ist(18, 37)) == 0
    out, err = capsys.readouterr()
    assert out == "" and "could not look (OSError: NSE refused)" in err


def test_switched_on_it_asks_nobody_outside_its_hours_or_once_the_store_has_the_day(on, sites):
    for now, held in ((ist(17, 7), None), (ist(22, 37), None), (ist(20, 37), DAY), (ist(19, 7, date(2027, 1, 26)), None)):
        assert early_look.look(now, held)[0] is None
    assert sites.nse == sites.screener == 0


def _zip(name: str, text: str) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        for n, t in ({name: text} if isinstance(text, str) else text).items():
            zf.writestr(n, t)
    return buf.getvalue()


def test_nses_two_files_are_read_with_the_later_of_their_times():
    full = _zip("full.csv", "TradDt,Sgmt,TckrSymb,SctySrs,ClsPric,PrvsClsgPric,TtlTradgVol\n"
                            "2027-01-12,CM,AAA,EQ,10.5,10,500\n2027-01-11,CM,OLD,EQ,1,1,1\n")
    bundle = _zip("", {"pd12012027.csv": "MKT,SERIES,SYMBOL,SECURITY,PREV_CL_PR,CLOSE_PRICE,NET_TRDQTY\nN,EQ,AAA,A,10,10.5,500\n",
                       "bc12012027.csv": "SERIES,SYMBOL\n", "mcap12012027.csv": "Symbol\n"})
    times = [PROOF - timedelta(minutes=2), PROOF]

    def get(url, **_):
        body, stamp = (full, times[0]) if "BhavCopy" in url else (bundle, times[1])
        return SimpleNamespace(status_code=200, content=body, headers={"Last-Modified": format_datetime(stamp.astimezone(UTC), usegmt=True)})
    nse, mark = early_look.read_nse(DAY, get)
    assert nse.written == PROOF and nse.members == es.MEMBERS and len(mark) == 12
    assert nse.full["symbol"].tolist() == ["AAA"] and es._shares(nse.bundle).at["AAA", "close"] == 10.5   # not the row of the 11th
    gone = early_look.read_nse(DAY, lambda url, **_: SimpleNamespace(status_code=404, content=b"", headers={}))
    assert gone[0] is None and "HTTP 404" in gone[1]


def test_screener_is_asked_until_twenty_answer_half_with_futures(monkeypatch):
    from src.loaders import screener_loader as sl
    idx = pd.DatetimeIndex([BEFORE, DAY])
    monkeypatch.setattr(sl, "fetch_series", lambda cid, session: None if cid == "gone" else (
        pd.Series([1.0, 2.0], idx), pd.Series([5.0, 6.0], idx)))
    fut, other = es.draw(DAY, _nse(), set(SHARES), FUT)
    ids = {s: s for s in SHARES} | {fut[0]: "gone", other[0]: "gone"}
    del ids[fut[1]]                                                    # a share whose id is not known
    shown = early_look.ask_screener((fut, other), ids, session=object(), pause=lambda: None)
    assert list(shown) == fut[2:12] + other[1:11] and shown[fut[2]] == es.Shown(DAY, 2.0, 6.0)


# ── The evening: catch-up, look before a fetch, long file ─────────────────────

def _decide(now, store, early=None, **kw):
    return sc.decide(sc.target_session(now, early=early), store, kw.pop("published", ist(23, 40, BEFORE)),
                     kw.pop("daily", ist(23, 45, BEFORE)), early=early, **kw)[0]


def test_an_evening_that_settles_early(on):
    assert _decide(ist(18, 37), BEFORE) == "none"                                     # no proof yet
    assert _decide(ist(18, 37), BEFORE, PROOF) == "screener"
    done = {"published": ist(19, 38), "early_walks": [ist(18, 39)]}
    assert _decide(ist(20, 7), DAY, PROOF, **done) == "daily"                         # the chain did not start it
    assert _decide(ist(20, 7), DAY, PROOF, daily=ist(19, 45), **done) == "none"
    assert _decide(ist(22, 37), DAY, PROOF, daily=ist(19, 45), **done) == "none"      # the 22:37 call finds it done


def test_one_early_walk_an_evening_then_2230(on):
    """Not confirmed, outvoted or cut short: the store still ends the session before."""
    made = {"early_walks": [ist(18, 39)], "refused": [ist(18, 39)], "walks": [ist(18, 39)]}
    assert _decide(ist(20, 7), BEFORE, PROOF, **made) == "none"
    assert _decide(ist(22, 37), BEFORE, **made) == "screener"                         # as every evening until now
    assert _decide(ist(18, 37, date(2027, 1, 13)), DAY, ist(16, 41, date(2027, 1, 13)), **made) == "screener"     # the next evening


def test_a_walk_refused_early_does_not_count_against_the_two_of_the_night(on):
    refused = {"early_walks": [ist(18, 39)], "refused": [ist(18, 39), ist(22, 38)]}
    assert _decide(ist(0, 7, date(2027, 1, 13)), BEFORE, **refused) == "screener"


def _store(path: Path, last: date = DAY, mark: datetime | None = None) -> Path:
    cols = pd.MultiIndex.from_product([["AAA"], ["Close", "Volume"]])
    pd.DataFrame(np.ones((2, 2)), index=pd.DatetimeIndex([last - timedelta(days=1), last]), columns=cols).to_parquet(path)
    if mark:
        walk.mark_early(str(path), mark)
    return path


def test_the_store_says_when_its_session_settled_until_the_next_write(tmp_path):
    p = _store(tmp_path / "s.parquet", mark=PROOF)
    assert walk.settled_early(str(p)) == PROOF and walk.cut_short_session(str(p)) is None
    walk.mark_cut_short(str(p), DAY)
    assert walk.settled_early(str(p)) == PROOF and walk.cut_short_session(str(p)) == DAY        # both records stand together
    pd.read_parquet(p).to_parquet(p)
    assert walk.settled_early(str(p)) is None and walk.settled_early(str(tmp_path / "none")) is None


def test_the_catch_up_takes_the_proof_from_the_look(on, monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(mt, "ist_now", lambda: ist(20, 37))
    args = ["screener_catchup.py", "--store-published", ist(19, 38).isoformat(), "--daily-success", ist(19, 45).isoformat()]

    def says(*more) -> str:
        monkeypatch.setattr(sys, "argv", [*args, *more])
        sc.main()
        return capsys.readouterr().out.strip()
    assert says("--store", str(_store(tmp_path / "old.parquet", BEFORE)), "--early", PROOF.isoformat()) == "screener"
    assert says("--store", str(_store(tmp_path / "old.parquet", BEFORE)), "--early", "") == "none"
    assert says("--store", str(_store(tmp_path / "new.parquet", mark=PROOF)), "--early", "") == "none"


@pytest.mark.parametrize("mark, runs", [(PROOF, False), (None, True)])
def test_githubs_late_slot_does_not_walk_again_after_an_early_walk(on, monkeypatch, tmp_path, mark, runs):
    """It starts hours late: at 03:08 IST the newest successful sync is the one of 18:38, before 22:30."""
    monkeypatch.setattr(fd, "last_success", lambda repo, wf: ist(18, 38))
    monkeypatch.setattr(fd, "ranked_missing", lambda store, lists: ([], 1511))
    run, why = fd.look("screener", "r", _store(tmp_path / "s.parquet", mark=mark), now=ist(3, 8, date(2027, 1, 13)))
    assert run is runs, why


def test_a_github_slot_that_starts_on_time_leaves_today_to_the_proof(on, monkeypatch, tmp_path):
    monkeypatch.setattr(fd, "last_success", lambda repo, wf: ist(22, 38, BEFORE))
    monkeypatch.setattr(fd, "ranked_missing", lambda store, lists: ([], 1511))
    assert fd.look("screener", "r", _store(tmp_path / "s.parquet", BEFORE), now=ist(18, 38))[0] is False


def test_the_long_files_nightly_build_reads_today_when_the_store_says_it_settled(on, tmp_path):
    assert build_nse_long_prices.default_until(ist(19, 50)) == BEFORE
    early = walk.settled_early(str(_store(tmp_path / "s.parquet", mark=PROOF)))
    assert build_nse_long_prices.default_until(ist(19, 50), early=early) == DAY
    assert build_nse_long_prices.default_until(ist(9, 0, date(2027, 1, 16)), early=early) == date(2027, 1, 15)     # Saturday's full build


# ── What keeps to 22:30 on purpose ────────────────────────────────────────────

def test_the_other_sources_and_the_month_end_list_keep_to_2230(on):
    """data_catchup, the benchmark's warning and the month-end list ask without a proof: index closes, FII/DII, NSDL and
    the results dates are posted on their own clocks, and a list is frozen on the signal session."""
    assert sc.target_session(ist(19, 50), weekdays_if_unknown=True) == BEFORE and sc.settled_at(DAY) == ist(22, 30)
    for name in ("data_catchup.py", "build_benchmarks.py", "build_extra_universe.py", "update_track_record.py", "sync_nse_prices.py"):
        text = (ROOT / "scripts" / name).read_text(encoding="utf-8")
        assert "early=" not in text and "settled_early" not in text and "proven_settled" not in text, name
    signal = date(2027, 1, 28)
    assert build_extra_universe.due_signal_day(ist(20, 0, signal)) != signal
    assert build_extra_universe.due_signal_day(ist(22, 30, signal)) == signal


# ── The sync's run, from Screener's answers to the store ──────────────────────

LISTED, EXTRA = SHARES[:200], SHARES[200:]


@pytest.fixture
def night(on, monkeypatch, tmp_path):
    """run() on a real store that ends the session before, with Screener, NSE and R2 faked. night(now=, proof=, close=, nse=)
    gives (exit code, the store's last day, its record)."""
    store = tmp_path / "screener_prices.parquet"
    lists = tmp_path / "ind_nanocap_list.csv"
    pd.DataFrame({"Symbol": EXTRA}).to_csv(lists, index=False)
    monkeypatch.setattr(sync.sl, "SCREENER_PRICES_FILE", str(store))
    monkeypatch.setattr(sync, "SCREENER_PRICES_FILE", str(store))
    monkeypatch.setattr(sync, "PENDING_FILE", tmp_path / "pending.json")
    monkeypatch.setattr(sync, "EXTRA_LIST", str(lists))
    for name in ("RECORDED_LIST", "BAND_LIST", "BAND_STORE"):
        monkeypatch.setattr(sync, name, str(tmp_path / "none"))
    monkeypatch.setattr(sync, "fetch_indices_data", lambda selected: pd.DataFrame({"Symbol": LISTED}))
    monkeypatch.setattr(sync, "gated_universe", lambda core: core)
    monkeypatch.setattr(sync.sl, "load_ids", lambda: {})
    monkeypatch.setattr(sync.sl, "save_ids", lambda ids: None)
    monkeypatch.setattr(sync, "_deep_check_due", lambda: False)
    monkeypatch.setattr(sync.metrics, "snapshot", lambda: {"facts": {}})
    monkeypatch.setattr(sync, "nse_for_checks", lambda: None)
    reads = []

    def go(now=None, proof=PROOF, close=None, nse=_nse, stopped=False):
        now = now or ist(18, 38)
        days = pd.bdate_range(end=now.date(), periods=6)
        base = _rows().set_index("symbol")["close"]
        frame = pd.DataFrame({(s, f): (base[s] if f == "Close" else 2000.0) for s in SHARES for f in ("Close", "Volume")}, index=days)
        frame.loc[days[:-1], [(s, "Close") for s in SHARES]] -= 1.0
        frame.iloc[:-1].to_parquet(store)
        for sym, value in (close or {}).items():
            frame.loc[days[-1], (sym, "Close")] = value
        monkeypatch.setattr(sync, "ist_now", lambda: now)
        monkeypatch.setattr(sync, "_site_stopped", lambda: stopped)
        monkeypatch.setattr(sync.sl, "fetch_universe", lambda symbols, **k: (
            frame[[c for c in frame.columns if c[0] in set(symbols)]], k["ids"], []))

        def read(day):
            reads.append(day)
            got = nse()
            return got, "" if got else "HTTP 503"
        monkeypatch.setattr(early_look, "read_nse", read)
        if proof:
            monkeypatch.setenv("SCREENER_EARLY", proof.isoformat())
        else:
            monkeypatch.delenv("SCREENER_EARLY", raising=False)
        code = sync.run()
        return code, sc.store_last_session(str(store)), walk.settled_early(str(store))
    go.reads = reads
    return go


def test_a_proven_walk_keeps_today_and_says_since_when(night, capsys):
    assert night() == (0, DAY, PROOF) and night.reads == [DAY]
    out = capsys.readouterr().out
    assert "kept before 22:30 IST for the ranked lists" in out and "not kept" not in out


@pytest.mark.parametrize("kw, said", [
    ({"close": {"S003": 103.4}}, "not NSE's, though the session before was: S003"),      # a price still moving
    ({"close": {"S250": 350.2}}, "S250"),                                                # one of the extras: all or nothing
    ({"nse": lambda: None}, "could not be read again"),
    ({"stopped": True}, "partway"),                                                      # no part of today is written
])
def test_a_walk_that_does_not_bear_the_proof_out_keeps_no_row_of_today(night, capsys, kw, said):
    """Exit 0: the evening's other work goes on, a warning says it, and 22:37 walks again."""
    assert night(**kw) == (0, BEFORE, None)
    out = capsys.readouterr().out
    assert said in out and "::warning::Today's closes are not kept before 22:30 IST" in out


def test_a_run_without_a_proof_is_judged_at_its_start_as_before(night):
    """Begun before the decision and ended after it: it was handed no proof, so today's row waits."""
    assert night(now=ist(18, 20), proof=None) == (0, BEFORE, None)
    assert night(now=ist(22, 38), proof=None) == (0, DAY, None) and night.reads == []


def test_a_proof_that_arrives_after_2230_or_for_another_day_changes_nothing(night):
    assert night(now=ist(22, 45)) == (0, DAY, None)                                      # queued for hours: 22:30 rules
    assert night(now=ist(18, 38, date(2027, 1, 13))) == (0, DAY, None) and night.reads == []


def test_the_band_must_bear_it_out_too(on, tmp_path, monkeypatch, capsys):
    c, v = _walked(close={"S003": 103.4})
    frame = pd.concat({"Close": c, "Volume": v}, axis=1).swaplevel(axis=1).sort_index(axis=1)
    asked = ["S003", "S004"]
    assert sync.confirmed_early(frame[["S004"]], PROOF, ["S004"], _nse(), what="the Ultra Nano band") == PROOF
    assert sync.confirmed_early(frame[asked], PROOF, asked, _nse(), what="the Ultra Nano band") is None
    assert "for the Ultra Nano band" in capsys.readouterr().out
    assert sync._drop_unsettled(frame, now=ist(18, 38), early=None)[1] == [str(DAY)]


# ── The workflows hand it on ──────────────────────────────────────────────────

def _yaml(name: str) -> dict:
    return yaml.safe_load((ROOT / ".github/workflows" / name).read_text(encoding="utf-8"))


def test_the_sync_names_an_early_run_and_passes_the_proof_on():
    doc = _yaml("screener_sync.yml")
    name = lambda early: gha.value(doc["run-name"], {"inputs.early": early, "github.workflow": doc["name"]})     # noqa: E731
    assert name(PROOF.isoformat()).endswith("(early)") and name("") == name(None) == doc["name"]
    step = next(s for s in doc["jobs"]["screener"]["steps"] if s.get("name") == "Run screener sync")
    assert step["env"]["SCREENER_EARLY"] == "${{ inputs.early }}" and "inputs.early" not in step["run"]


@pytest.mark.parametrize("early, listed, handed", [
    (PROOF.isoformat(), True, True),
    ("", True, False),                       # no proof
    (PROOF.isoformat(), False, False),       # the early walks could not be listed: no proof, so never two
])
def test_the_catch_up_hands_the_look_to_the_decision_and_the_sync(tmp_path, early, listed, handed):
    """The price step's own script, with gh and python faked."""
    run = next(s for s in _yaml("screener_catchup.yml")["jobs"]["check"]["steps"] if s.get("id") == "price")["run"]
    bin_ = tmp_path / "bin"
    bin_.mkdir()
    (bin_ / "gh").write_text(f"""#!/bin/bash
echo "gh $*" >> {tmp_path}/calls
case "$*" in
  *'length'*) echo 0 ;;
  *displayTitle*) {'echo 2027-01-11T13:09:00Z' if listed else 'exit 1'} ;;
esac
""")
    (bin_ / "python").write_text(f"""#!/bin/bash
echo "python $*" >> {tmp_path}/calls
case "$1" in *early_look.py) echo "{early}" ;; *) echo screener ;; esac
""")
    for f in bin_.iterdir():
        f.chmod(0o755)
    env = {"PATH": f"{bin_}:{os.environ['PATH']}", "REPO": "o/r", "GITHUB_OUTPUT": str(tmp_path / "out")}
    done = subprocess.run(["bash", "-c", run], env=env, cwd=tmp_path, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    calls = (tmp_path / "calls").read_text().splitlines()
    decided = next(c for c in calls if "screener_catchup.py" in c)
    started = next(c for c in calls if c.startswith("gh workflow run screener_sync.yml"))
    assert (f"--early {PROOF.isoformat()}" in decided) is handed
    assert started.endswith(f"-f early={PROOF.isoformat()}" if handed else "--ref main")
    if handed:
        assert "--early-walks 2027-01-11T13:09:00Z" in decided


def test_the_look_runs_with_what_the_catch_up_installs():
    """pandas, pyarrow and requests, not the whole requirements.txt."""
    step = next(s for s in _yaml("screener_catchup.yml")["jobs"]["check"]["steps"] if "pip install" in str(s.get("run")))
    installed = {p.split("==")[0] for p in step["run"].split("#")[0].split()[2:]}
    needs = set(installed) | {"numpy", "dateutil", "six", "pytz", "tzdata", "urllib3", "certifi", "idna", "charset_normalizer", "chardet"}
    code = f"""
import importlib.metadata as md, sys
allowed, ours = {needs!r}, {{"src", "scripts"}}
third = {{t for d in md.distributions() for t in (d.read_text("top_level.txt") or d.metadata["Name"].replace("-", "_")).split()}}
class Block:
    def find_spec(self, name, path=None, target=None):
        top = name.split(".")[0]
        if top in third and top not in allowed | ours and not top.startswith("_"):
            raise ModuleNotFoundError(name + " is not installed in the catch-up")
sys.meta_path.insert(0, Block())
sys.path.insert(0, {str(ROOT)!r})
from scripts import early_look, screener_catchup
from src.core import nse_web, config
from src.loaders import nse_bundle, screener_loader, nse_calendar
print(len(early_look.listed()), len(early_look.futures()))
"""
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=ROOT)
    assert done.returncode == 0, done.stderr
    listed, futures = map(int, done.stdout.split())
    assert listed > 1400 and futures > 150


def test_the_long_file_reads_the_published_stores_word():
    steps = _yaml("nse_long_prices.yml")["jobs"]["build"]["steps"]
    fetch = next(i for i, s in enumerate(steps) if "settled.parquet" in str(s.get("run")) and "download" in s["run"])
    build = next(i for i, s in enumerate(steps) if s.get("name") == "Build")
    assert fetch < build and "--settled-store settled.parquet" in steps[build]["run"] and steps[fetch]["if"] == "env.NIGHTLY == 'yes'"
