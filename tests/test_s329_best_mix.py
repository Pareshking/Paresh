"""S329: the practice book "Best mix" and the Screener's pill that lists what it would buy.

The rules are the ones written down on 24 Dec 2026, before the book's first signal
(docs/archive/S327_STRATEGIES_2026-12-24.md, section 10). Nothing else may move because of them: the live records'
and every other shadow's fingerprints, and what the engine returns when the new argument is not given, are pinned to
values taken from the code as it stood before.
"""
from __future__ import annotations

import copy
import html
import inspect
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.engine import best_mix, liquidity, pipeline
from src.engine import freeze_bundle as fb
from src.engine.backtester import run_backtest
from src.engine.track_record import (
    SHADOWS,
    TRACK_RECORD_CONFIG,
    calendar_month_returns,
    config_fingerprint_for_month,
    run_backtest_kwargs,
)
from src.ui import screener_table as sct
from src.ui.views import ranking_view
from tests import _s329_golden as golden

ROOT = Path(__file__).resolve().parents[1]
BOOK = SHADOWS["best_mix"]

# ── The book's own setup ─────────────────────────────────────────────────────


def test_the_book_is_the_rule_written_down_and_nothing_else():
    live = TRACK_RECORD_CONFIG
    changed = {k: v for k, v in BOOK.config.items() if k not in live or v != live[k]}
    assert changed == {"config_weights": [0.0, 0.25, 0.50, 0.25, 0.0], "exit_ema_period": 200, "buffer_n": 90,
                       "max_traded_pct": 0.80}
    assert set(live) < set(BOOK.config), "a setting of the live record is missing"
    assert BOOK.name == "Best mix (shadow)" and BOOK.inception == pd.Period("2027-01", freq="M")
    assert BOOK.ledger_path.name == "track_record_shadow_best_mix.json" and BOOK.breadth_rule is None


# ── Nothing else moves ───────────────────────────────────────────────────────

# Read from the code before S329 (commit cut from the January batch), not from this one.
LIVE_PRINTS = {"2026-01": "4cc739e503d7", "2026-11": "4cc739e503d7", "2026-12": "5970eb248f0e",
               "2027-01": "d83c63400288", "2027-02": "d83c63400288"}
SHADOW_PRINTS = {      # 2026-11, 2026-12, 2027-01
    "recommendation": ("6a22f61c426a", "8a61378bd2ed", "ad5364a7f3fd"),
    "high90": ("dc0bd3e5fd05", "86c11296fbe4", "a0a40d935dba"),
    "breadth_long": ("1dded069aad5", "67a80d354eb6", "d5126f717da9"),
    "skip5": ("bacae500ee00", "379cc99f0d10", "f4a238ba2ad4"),
    "loose_exit": ("fbd833fc073e", "2cb07423ffc5", "1babe94a8e5a"),
    "loose_exit_skip5": ("7beb0907e48b", "0a0c81ddb5c4", "bd8399bba599"),
    "mid25": ("f0ba9e76fe4e", "49d0e323a4f7", "1e9d9fac522a"),
    "long20": ("858436944ab6", "54c73a504f28", "0ca14af4d1d0"),
}


def test_no_other_record_changes_its_fingerprint():
    assert {m: config_fingerprint_for_month(dict(TRACK_RECORD_CONFIG), m) for m in LIVE_PRINTS} == LIVE_PRINTS
    assert {k: tuple(config_fingerprint_for_month(SHADOWS[k].config, m) for m in ("2026-11", "2026-12", "2027-01"))
            for k in SHADOW_PRINTS} == SHADOW_PRINTS
    own = config_fingerprint_for_month(BOOK.config, "2027-01")
    assert own not in set(LIVE_PRINTS.values()) | {p for t in SHADOW_PRINTS.values() for p in t}


# The digest of tests/_s329_golden.py run on the code before S329 (python tests/_s329_golden.py <that checkout>). An
# engine change that is meant to move a book moves it too: re-read it then on the two versions, and say so in the PR.
BEFORE_S329 = "bb3de7a7972c48a5"


def test_without_the_new_argument_the_engine_returns_what_it_did():
    """The live rules and the eight older shadows', curve and trades, against the old code's own output."""
    got, trades = golden.digest()
    assert min(trades.values()) > 100, trades
    assert got == BEFORE_S329
    sig = inspect.signature(run_backtest).parameters
    assert sig["max_traded_pct"].default is None and sig["_daily_value"].default is None
    for cfg in (TRACK_RECORD_CONFIG, *(SHADOWS[k].config for k in SHADOW_PRINTS)):
        assert run_backtest_kwargs(cfg)["max_traded_pct"] is None


# ── The rule itself (liquidity) ──────────────────────────────────────────────

DAYS = pd.bdate_range("2026-01-01", periods=90)


def _value(levels: dict[str, float]) -> pd.DataFrame:
    return pd.DataFrame({k: np.full(len(DAYS), v, dtype=float) for k, v in levels.items()}, index=DAYS)


def test_the_most_traded_fifth_of_the_members_does_not_pass():
    names = [f"S{i}" for i in range(10)]
    value = _value({n: 10.0 * (i + 1) for i, n in enumerate(names)} | {"OUT1": 5000.0, "OUT2": 6000.0})
    member = pd.Series({**dict.fromkeys(names, True), "OUT1": False, "OUT2": False})
    ok = liquidity.below_most_traded(value, value.columns, DAYS[-1], 0.80, member)
    # Ten members: the 80th percentile keeps eight. The two huge outsiders are not counted and not bought.
    assert list(ok.index[ok]) == names[:8]
    # With them counted (no list) the line moves up, so the list matters.
    assert list(ok.index[liquidity.below_most_traded(value, value.columns, DAYS[-1], 0.80)]) == names[:9]
    assert liquidity.below_most_traded(None, value.columns, DAYS[-1], None) is None   # off reads nothing


def test_the_value_is_a_60_session_median_up_to_the_signal_day():
    value = _value({"A": 10.0, "B": 20.0})
    value.loc[DAYS[-5]:, "A"] = 1e6               # five busy days do not make a busy stock
    value.loc[:DAYS[-61], "B"] = 1e6              # nor what came before the 60 sessions
    assert liquidity.median_traded_value(value, DAYS[-1]).to_dict() == {"A": 10.0, "B": 20.0}
    value.iloc[-1] = 5e6                          # after the signal day: not read
    assert liquidity.median_traded_value(value, DAYS[-6]).to_dict() == {"A": 10.0, "B": 20.0}
    assert (liquidity.TRADED_WINDOW, liquidity.TRADED_MIN_SESSIONS) == (60, 30)


def test_a_stock_with_no_known_traded_value_is_not_bought():
    names = [f"S{i}" for i in range(40)]
    value = _value({n: float(i + 1) for i, n in enumerate(names)})
    value.loc[:DAYS[-30], "S0"] = np.nan          # 29 sessions: one short
    value.loc[:DAYS[-31], "S1"] = np.nan          # 30: enough
    ok = liquidity.below_most_traded(value, value.columns, DAYS[-1], 0.80, pd.Series(True, index=names))
    assert not ok["S0"] and ok["S1"]


def test_a_missing_or_stale_value_file_raises_and_never_passes_everyone():
    value = _value({f"S{i}": float(i + 1) for i in range(20)})
    member = pd.Series(True, index=value.columns)
    with pytest.raises(liquidity.TradedValueMissing, match="no daily traded value"):
        liquidity.below_most_traded(None, value.columns, DAYS[-1], 0.80, member)
    with pytest.raises(liquidity.TradedValueMissing, match="no traded value on the signal day"):
        liquidity.below_most_traded(value.iloc[:-1], value.columns, DAYS[-1], 0.80, member)
    half = value.copy()
    half[list(half.columns[:10])] = np.nan
    with pytest.raises(liquidity.TradedValueMissing, match="only 10 of the 20"):
        liquidity.below_most_traded(half, value.columns, DAYS[-1], 0.80, member)


# ── The rule in the engine ───────────────────────────────────────────────────


@pytest.fixture(scope="module")
def market():
    close, _bench = golden.market()
    return close


@pytest.fixture(scope="module")
def value(market):
    """Traded value a day: S10 to S59 in order until 22 Oct 2024, then in the opposite order. The median turns over
    30 sessions later (4 Dec), in the middle of a month, so a signal day is never at the turn."""
    order = np.array([(i - 10) % market.shape[1] + 1 for i in range(market.shape[1])], dtype=float)
    out = pd.DataFrame(np.tile(order, (len(market), 1)), index=market.index, columns=market.columns)
    out.loc["2024-10-22":] = (market.shape[1] + 1 - order)
    return out


@pytest.fixture(scope="module")
def runs(value):
    on = golden.run(BOOK.config, "s329_on", _daily_value=value)
    off = golden.run({**BOOK.config, "max_traded_pct": None}, "s329_off")
    return on, off


def _place(value: pd.DataFrame, market: pd.DataFrame, day: pd.Timestamp) -> pd.Series:
    """The place by hand: the rank of the plain 60-row median among that day's members."""
    names = list(market.columns)
    listed = names[:50] if day < pd.Timestamp("2024-09-30") else names[10:]
    return value.loc[:day].tail(60).median()[listed].rank(pct=True)


def _trades(result: dict) -> pd.DataFrame:
    rows = result["tradebook"].copy()
    rows["Period Start"] = pd.to_datetime(rows["Period Start"])
    return rows


def test_a_most_traded_stock_is_not_bought_and_one_held_may_stay(runs, value, market):
    on, off = (_trades(r) for r in runs)
    bought = on[on["Action"].str.contains("BUY")]
    kept = on[on["Action"].str.contains("HOLD")]
    assert len(bought) > 30 and len(kept) > 100
    place = {d: _place(value, market, d) for d in on["Period Start"].unique()}
    assert all(place[r["Period Start"]][r["Symbol"]] <= 0.80 for _, r in bought.iterrows())
    stayed = [r["Symbol"] for _, r in kept.iterrows() if place[r["Period Start"]].get(r["Symbol"], 0) > 0.80]
    assert stayed, "the case is not in this market: a held stock that became one of the most traded"
    # The rule binds here: without it, the same book buys from the most traded fifth.
    free = off[off["Action"].str.contains("BUY")]
    assert any(place[r["Period Start"]].get(r["Symbol"], 0) > 0.80 for _, r in free.iterrows())


def test_the_engine_refuses_a_signal_whose_day_the_value_lacks(value):
    with pytest.raises(liquidity.TradedValueMissing):
        golden.run(BOOK.config, "s329_no_value")
    # The file ends the day before the last signal, 30 May, whose book is the pending one: refused as well.
    with pytest.raises(liquidity.TradedValueMissing, match="signal day, 30 May 2025"):
        golden.run(BOOK.config, "s329_stale", _daily_value=value.loc[:"2025-05-29"])
    with pytest.raises(ValueError, match="max_traded_pct"):
        golden.run({**BOOK.config, "max_traded_pct": 80}, "s329_bad", _daily_value=value)


# ── The Screener's list is the engine's first book ───────────────────────────


def _ranking(close: pd.DataFrame, weights) -> pd.DataFrame:
    info = pd.DataFrame({"Symbol": close.columns, "Company Name": close.columns, "Industry": "IT", "Indices": ""})
    caps = pd.Series(1e4, index=close.columns)
    engine = pipeline.build_engine(close, None, None, close, close * 0 + 1e5, info, caps)
    return pipeline.rank_with_weights(engine, tuple(weights), info, caps, close)[1]


# The rules the record took on from a date, all in force from the start, as they are for the book's first month.
IN_FORCE = {k: "2023-01-02" for k in ("members_only_scoring_from", "window_rule_from", "high_rule_from",
                                      "ema_warmup_from", "gap_returns_from")}


def _first_book(months: int, market: pd.DataFrame, value: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, set[str]]:
    """The members' closes and values to the signal of a run's first book (it holds nothing before), and that book."""
    rows = _trades(golden.run({**BOOK.config, **IN_FORCE}, f"s329_first_{months}", months=months, _daily_value=value))
    first = rows["Period Start"].min()
    book = set(rows[(rows["Period Start"] == first) & rows["Action"].str.contains("BUY")]["Symbol"])
    names = list(market.columns)[:50] if first < pd.Timestamp("2024-09-30") else list(market.columns)[10:]
    day = market.index[market.index < first][-1]          # filled the session after the signal
    return market.loc[:day, names], value.loc[:day, names], book


@pytest.fixture(scope="module")
def listed_now(market, value):
    return _first_book(10, market, value)


@pytest.mark.parametrize("months", [3, 4, 10, 12])
def test_the_pick_is_the_engines_book_from_an_empty_start(months, market, value):
    """More stocks than places pass in each of these months, so the score decides; in three of the four the live
    weights would choose another twenty."""
    close, value, book = _first_book(months, market, value)
    got = best_mix.pick(close, _ranking(close, TRACK_RECORD_CONFIG["config_weights"]), value)
    assert len(book) == 20 < len(got.rank)
    assert set(got.bought) == book
    assert list(got.rank[got.bought]) == list(range(1, 21)), "in best-mix order"
    # The line: every stock at or above it is out, and it is the least of them.
    assert max(got.value_cr[s] for s in got.bought) < got.cut_cr
    assert int((got.value_cr >= got.cut_cr).sum()) == 10


def test_no_more_than_eight_from_one_industry(listed_now):
    """The record's 40% industry cap at 20 stocks of 5%: the ninth of an industry gives its place to the next stock."""
    close, value, _book = listed_now
    table = _ranking(close, (0.2,) * 5)
    free = best_mix.pick(close, table, value)
    industry = {s: ("Same" if i < 9 else f"Own {i}") for i, s in enumerate(free.rank.index)}
    capped = best_mix.pick(close, table, value, industry)
    ninth, next_in = free.rank.index[8], free.rank.index[20]
    assert set(free.bought) - set(capped.bought) == {ninth} and set(capped.bought) - set(free.bought) == {next_in}


def test_a_readers_weights_do_not_move_the_list(listed_now):
    close, value, _book = listed_now
    mine, theirs = _ranking(close, (0.2,) * 5), _ranking(close, (1, 0, 0, 0, 0))
    assert list(mine.sort_values("Rank")["Symbol"]) != list(theirs.sort_values("Rank")["Symbol"])
    a, b = best_mix.pick(close, mine, value), best_mix.pick(close, theirs, value)
    assert a.bought and a.bought == b.bought and a.cut_cr == b.cut_cr
    pd.testing.assert_series_equal(a.rank, b.rank)


def test_no_traded_value_is_no_list_and_not_an_ungated_one(listed_now):
    close, value, _book = listed_now
    table = _ranking(close, (0.2,) * 5)
    for lacking in (None, value.iloc[:-1]):
        got = best_mix.pick(close, table, lacking)
        assert got.bought == [] and got.why == "no traded value"


# ── The page's volume: a week's total is put back to the day's ───────────────


def test_a_weeks_total_on_its_last_session_is_read_as_that_days_volume():
    days = pd.bdate_range("2026-11-30", "2026-12-24")
    rng = np.random.default_rng(3)
    good = pd.DataFrame(rng.integers(900, 1100, (len(days), 12)).astype(float), index=days,
                        columns=[f"S{i}" for i in range(12)])
    stored = good.copy()
    for _, week in good.groupby(good.index.to_period("W")):
        stored.loc[week.index[-1], list(good.columns[:9])] = week.iloc[:, :9].sum()
    pd.testing.assert_frame_equal(best_mix.day_volumes(stored), good)      # nine weekly rows undone, three left
    pd.testing.assert_frame_equal(best_mix.day_volumes(good), good)        # a sound store is not touched
    one = good.copy()
    one.loc[days[-1], "S0"] = 1e6                                           # one stock's own busy day stays
    pd.testing.assert_frame_equal(best_mix.day_volumes(one), one)


def test_the_pages_value_is_price_times_volume_in_crore():
    close = pd.DataFrame({"A": 200.0, "B": 100.0}, index=DAYS)
    got = best_mix.daily_value(close, pd.DataFrame({"A": 5e5, "B": 1e6}, index=DAYS))
    assert len(got) == liquidity.TRADED_WINDOW and got.index[-1] == DAYS[-1]
    assert np.allclose(got, 10.0)
    assert best_mix.daily_value(close, None) is None
    assert best_mix.daily_value(close, pd.DataFrame({"A": np.nan, "B": np.nan}, index=DAYS)) is None


# ── The month's evidence and the freeze job ──────────────────────────────────


def _bundle(cfg: dict, value: pd.DataFrame | None, month: str = "2025-05") -> tuple[bytes, float]:
    close, bench = golden.market()
    result = golden.run(cfg, f"s329_bundle_{value is None}", _daily_value=value)
    s = float(calendar_month_returns(result["equity_curve"]).loc[pd.Period(month)])
    b = float(calendar_month_returns(result["benchmark"]).loc[pd.Period(month)])
    return fb.build(system="750_shadow_best_mix", month=month, as_of=close.index[-1], frame=close, benchmark=bench,
                    membership=golden.members(close), screener_store=b"", screener_source="test",
                    kwargs=run_backtest_kwargs(cfg), sector_map={}, actions=[], backtest_months=15, cfg=cfg,
                    fingerprint="f", results={"strategy": s, "benchmark": b, "ledger_strategy": round(s, 6),
                                              "ledger_benchmark": round(b, 6), "ledger_alpha": round(s - b, 6)},
                    book=fb.month_book(result["tradebook"], month), code_sha="test", traded_value=value), s


def test_the_bundle_keeps_the_traded_value_and_replays_the_month_with_it(value):
    data, strategy = _bundle(BOOK.config, value)
    bundle = fb.read(data)
    pd.testing.assert_frame_equal(bundle["traded_value"], value, check_freq=False)
    got = fb.replay(bundle)
    assert got["strategy"] == strategy
    assert fb.book_differences(bundle["meta"]["book"], got["book"]) == {}
    # Another day's values are another book: the member is what the replay reads, and it is in the replay's key.
    other = fb.replay({**bundle, "traded_value": value.iloc[:, ::-1].set_axis(value.columns, axis=1),
                       "meta": json.loads(json.dumps(bundle["meta"]).replace(
                           bundle["meta"]["members"][fb.TRADED_VALUE], "0" * 64))})
    assert fb.book_differences(bundle["meta"]["book"], other["book"]) != {}


def test_every_other_books_bundle_has_the_members_it_had():
    data, _ = _bundle(TRACK_RECORD_CONFIG, None)
    bundle = fb.read(data)
    assert fb.TRADED_VALUE not in bundle["meta"]["members"] and bundle["traded_value"] is None


@pytest.fixture
def freeze(monkeypatch, tmp_path):
    """The real freeze job on a one-stock store to 3 March 2026, the books' first month moved back to January 2026."""
    from src.loaders import nse_long
    from tests import test_s185_phase2_pins as p2
    for key in ("best_mix", "recommendation"):
        book = copy.copy(SHADOWS[key])
        book.inception = pd.Period("2026-01", freq="M")
        monkeypatch.setitem(SHADOWS, key, book)
    mod = p2._updater()
    monkeypatch.setattr(p2, "_updater", lambda: mod)

    def run(value, *extra, shadow="best_mix"):
        monkeypatch.setattr(nse_long, "load_value", lambda *a, **k: value)
        return p2._freeze(monkeypatch, tmp_path, {}, None, "--shadow", shadow, *extra)
    return run, mod


def _nse_value(to: str = "2026-03-03") -> pd.DataFrame:
    days = pd.bdate_range("2015-01-01", to)
    return pd.DataFrame({"AAA": 1.0, "ELSEWHERE": 2.0}, index=days)


def test_the_freeze_passes_the_value_file_and_freezes_the_month(freeze):
    run, _mod = freeze
    code, seen, after = run(_nse_value())
    assert code == 0 and "2026-02" in after["months"]
    assert seen["max_traded_pct"] == 0.80 and list(seen["_daily_value"].columns) == ["AAA"]
    # Months before the first signal's 60 sessions stay out of the evidence.
    assert seen["_daily_value"].index[0] >= pd.Timestamp("2025-08-01")


def test_without_the_value_file_the_freeze_refuses_and_writes_nothing(freeze, capsys):
    run, _mod = freeze
    code, seen, after = run(None)
    assert code == 1 and not seen and "2026-02" not in after["months"]
    assert "✗ NSE's traded-value file (nse_long_value.parquet) could not be read; refusing to freeze" \
        in capsys.readouterr().out
    code, seen, after = run(None, shadow="recommendation")       # no other book reads it
    assert code == 0 and seen["_daily_value"] is None and seen["max_traded_pct"] is None


def test_a_stale_value_file_refuses_with_the_day_it_lacks(freeze, monkeypatch, capsys):
    run, mod = freeze
    assert run(_nse_value(), "--dry-run")[0] == 0
    seen = {}

    def stale(*_a, **k):
        seen.update(k)
        return liquidity.median_traded_value(k["_daily_value"], "2026-02-27")

    monkeypatch.setattr(mod, "run_backtest", stale)
    monkeypatch.setattr(mod.nse_long, "load_value", lambda *a, **k: _nse_value("2026-02-20"))
    monkeypatch.setattr(sys, "argv", [a for a in sys.argv if a != "--dry-run"])
    capsys.readouterr()
    assert mod.main() == 1 and seen
    out = capsys.readouterr().out
    assert "✗ refusing to freeze Best mix (shadow): no traded value on the signal day, 27 Feb 2026" in out
    assert "20 Feb 2026" in out


# ── The Screener's pill ──────────────────────────────────────────────────────


def _screener(view: str | None):
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(ROOT / "tests" / "_screener_probe_app.py"), default_timeout=120)
    if view:
        at.query_params["view"] = view
    return at.run()


def _words(at) -> str:
    return html.unescape(" ".join(h.proto.body for h in at.get("html")) + " ".join(m.value for m in at.markdown))


def test_the_pill_lists_the_picks_in_order_with_its_note():
    at = _screener("bestmix")
    assert not at.exception, [e.value[:300] for e in at.exception]
    assert at.session_state["rank_quick_pills"] == "Best Mix"
    symbols, columns = at.session_state["probe_export_symbols"], at.session_state["probe_export_columns"]
    assert {sct.BEST_MIX_RANK, sct.TRADED_VALUE, "Rank"} <= set(columns)
    assert 0 < len(symbols) < 8 and len(symbols) == len(set(symbols))
    words = _words(at)
    assert "Best mix is a practice rule, not the site's ranking." in words
    assert "with nothing held" in words and "Recorded from January 2027" in words
    assert "without the most traded 20% of the list (₹" in words and "Cr a day or more" in words


def test_the_rows_follow_the_best_mix_and_not_the_sites_ranking(monkeypatch):
    mix = best_mix.BestMix(bought=["S6", "S1", "S5", "S3"], rank=pd.Series({"S6": 1, "S1": 2, "S5": 3, "S3": 4}),
                           value_cr=pd.Series(1.5, index=[f"S{i}" for i in range(8)]), cut_cr=2.0)
    monkeypatch.setattr(ranking_view, "best_mix_now", lambda *a, **k: mix)
    at = _screener("bestmix")
    assert not at.exception, [e.value[:300] for e in at.exception]
    assert at.session_state["probe_export_symbols"] == mix.bought


def test_with_the_pill_off_nothing_is_worked_out_or_added(monkeypatch):
    def never(*_a, **_k):
        raise AssertionError("the best mix was worked out without being chosen")

    monkeypatch.setattr(ranking_view, "best_mix_now", never)
    for view in (None, "pass"):
        at = _screener(view)
        assert not at.exception, [e.value[:300] for e in at.exception]
        assert not {sct.BEST_MIX_RANK, sct.TRADED_VALUE} & set(at.session_state["probe_export_columns"])
        assert "practice rule" not in _words(at)


def test_a_failure_leaves_the_page_standing_and_says_so(monkeypatch):
    def broken(*_a, **_k):
        raise RuntimeError("no")

    monkeypatch.setattr(best_mix, "pick", broken)
    ranking_view._best_mix.clear()
    at = _screener("bestmix")
    assert not at.exception, [e.value[:300] for e in at.exception]
    assert "No best-mix list at this close." in _words(at) and "practice rule" not in _words(at)


def test_the_note_names_the_one_list_the_record_is_kept_on(market):
    from src.engine.extra_universe import SYSTEM_1000, SYSTEM_750, SYSTEM_NANO
    mix = best_mix.BestMix(bought=["S10"], rank=pd.Series({"S10": 1}), cut_cr=155.6)
    text = {s: " ".join(ranking_view.best_mix_note(mix, market, s)) for s in (SYSTEM_750, SYSTEM_1000, SYSTEM_NANO)}
    assert text[SYSTEM_750].endswith("Recorded from January 2027.") and "₹156 Cr a day or more" in text[SYSTEM_750]
    assert all(text[s].endswith("Recorded from January 2027, on the Nifty 750 only.") for s in (SYSTEM_1000, SYSTEM_NANO))
    assert "This 1 stock would be bought at the 30 Jun close" in text[SYSTEM_750]


def test_the_table_shows_the_two_columns_after_the_stock_only_with_the_pill():
    plain = ["Symbol", "Rank", "Rank (-3M)", "Rank (-1M)"]
    for density in ranking_view._DENSITY_OPTIONS:
        off = [k for k, *_ in sct.columns_for(density, plain)]
        on = [k for k, *_ in sct.columns_for(density, [*plain, sct.BEST_MIX_RANK, sct.TRADED_VALUE])]
        assert "bm" not in off and "tv" not in off
        assert on == [*off[:2], "bm", "tv", *off[2:]], density


def _table(density: str, with_mix: bool) -> str:
    view = pd.DataFrame({"Symbol": ["AA", "BB"], "Rank": [7, 3], "Price": [10.0, 20.0], "Indices": ["", ""]})
    if with_mix:
        view = ranking_view.with_best_mix(view, best_mix.BestMix(
            bought=["BB", "AA"], rank=pd.Series({"BB": 1, "AA": 2}),
            value_cr=pd.Series({"AA": 12.34, "BB": 1204.0}))).sort_values(sct.BEST_MIX_RANK)
    return sct.table_html(view, None, density, sort_key="bm" if with_mix else "rank")


def test_the_picks_figures_and_their_phone_headers():
    page = _table("Core (17)", True)
    assert page.index(">BB<") < page.index(">AA<")
    assert '<td class="n" data-v="1204.0">1,204.0</td>' in page and '<td class="n" data-v="12.34">12.3</td>' in page
    assert '<span class="lbl-d">Best mix #</span><span class="lbl-m">Mix #</span>' in page
    assert '<span class="lbl-d">Traded a day, Cr</span><span class="lbl-m">Cr a day</span>' in page
    # The two do not turn the Core set into a wide one, which a phone draws whole.
    assert "class='wrap'" in page and "class='wrap'" in _table("Core (17)", False)
    assert "Best mix" not in _table("Core (17)", False)
