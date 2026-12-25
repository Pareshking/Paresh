"""S329: the practice book "Best mix" and the Screener's pill that lists what it would buy.

The rules are the ones fixed on 25 Dec 2026, before the book's first signal
(docs/BACKTEST_RECORD.md, section 4). Nothing else may move because of them: the live records'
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

import pandas as pd
import pytest

from src.engine import best_mix, pipeline
from src.engine import freeze_bundle as fb
from src.engine.backtester import IndexListMissing, _off_index, run_backtest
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
    assert changed == {"exit_ema_period": 200, "buffer_n": 90, "score_skip": 5, "no_buy_index": "nifty_100"}
    twin = SHADOWS["loose_exit_skip5"].config
    assert {k for k in BOOK.config if BOOK.config[k] != twin.get(k)} == {"no_buy_index"}, "one rule apart, so the two records measure it"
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
    assert sig["no_buy_index"].default is None and sig["_no_buy_list"].default is None
    for cfg in (TRACK_RECORD_CONFIG, *(SHADOWS[k].config for k in SHADOW_PRINTS)):
        assert run_backtest_kwargs(cfg)["no_buy_index"] is None


# ── The rule in the engine ───────────────────────────────────────────────────

# The index not bought from: S20 to S29 until 24 Oct 2024, then S30 to S39. A change in the middle of a month, so a
# signal day is never at the turn.
BARRED = {"schema_version": 2, "index": "nifty_100", "aliases": {},
          "baseline": {"date": golden.FROM, "symbols": [f"S{i}" for i in range(20, 30)]},
          "changes": [{"date": "2024-10-24", "added": [f"S{i}" for i in range(30, 40)],
                       "removed": [f"S{i}" for i in range(20, 30)]}]}


def _on_it(day) -> set[str]:
    first = 20 if pd.Timestamp(day) < pd.Timestamp("2024-10-24") else 30
    return {f"S{i}" for i in range(first, first + 10)}


def test_the_list_is_the_one_of_the_day_and_a_day_it_does_not_reach_raises():
    names = pd.Index([f"S{i}" for i in range(10, 45)])
    for day in ("2024-10-23", "2024-10-24"):
        ok = _off_index("nifty_100", BARRED, names, pd.Timestamp(day))
        assert set(ok.index[~ok]) == _on_it(day)
    for history, day in ((None, "2024-10-24"), (BARRED, "2022-12-30")):
        with pytest.raises(IndexListMissing, match="no nifty_100 list for"):
            _off_index("nifty_100", history, names, pd.Timestamp(day))


@pytest.fixture(scope="module")
def market():
    close, _bench = golden.market()
    return close


@pytest.fixture(scope="module")
def runs():
    on = golden.run(BOOK.config, "s329_on", _no_buy_list=BARRED)
    off = golden.run({**BOOK.config, "no_buy_index": None}, "s329_off")
    return on, off


def _trades(result: dict) -> pd.DataFrame:
    rows = result["tradebook"].copy()
    rows["Period Start"] = pd.to_datetime(rows["Period Start"])
    return rows


def test_a_stock_of_that_index_is_not_bought_and_one_held_may_stay(runs, market):
    on, off = (_trades(r) for r in runs)
    signal = {d: market.index[market.index < d][-1] for d in on["Period Start"].unique()}
    bought = on[on["Action"].str.contains("BUY")]
    kept = on[on["Action"].str.contains("HOLD")]
    assert len(bought) > 30 and len(kept) > 100
    assert not [r["Symbol"] for _, r in bought.iterrows() if r["Symbol"] in _on_it(signal[r["Period Start"]])]
    stayed = [r["Symbol"] for _, r in kept.iterrows() if r["Symbol"] in _on_it(signal[r["Period Start"]])]
    assert stayed, "the case is not in this market: a held stock that joined the index"
    # The rule binds here: without it, the same book buys from the index.
    free = off[off["Action"].str.contains("BUY")]
    assert any(r["Symbol"] in _on_it(signal[r["Period Start"]]) for _, r in free.iterrows())


def test_the_engine_refuses_without_the_list():
    with pytest.raises(IndexListMissing):
        golden.run(BOOK.config, "s329_no_list")
    late = {**BARRED, "baseline": {**BARRED["baseline"], "date": "2024-10-24"}, "changes": []}
    with pytest.raises(IndexListMissing):
        golden.run(BOOK.config, "s329_late_list", _no_buy_list=late)


def test_the_january_book_reads_the_list_of_its_own_first_day():
    """From the January 2027 book every list is the one its month starts under (rebalance_calendar.member_day), so a
    change on 31 Dec counts at the 30 Dec signal. Read off the site's own membership file, which has the Nifty 100."""
    from src.engine import rebalance_calendar
    from src.engine.index_universe import index_history
    from src.engine.membership import members_on
    assert rebalance_calendar.member_day("2026-12-30") == pd.Timestamp("2027-01-01")
    history = index_history(BOOK.config["no_buy_index"])
    listed = members_on(history, pd.Timestamp("2026-12-24").date(), canonical=True)
    assert 98 <= len(listed) <= 102 and {"RELIANCE", "HDFCBANK", "INFY"} <= set(listed)


# ── The Screener's list is the engine's first book ───────────────────────────


def _ranking(close: pd.DataFrame, weights) -> pd.DataFrame:
    info = pd.DataFrame({"Symbol": close.columns, "Company Name": close.columns, "Industry": "IT", "Indices": ""})
    caps = pd.Series(1e4, index=close.columns)
    engine = pipeline.build_engine(close, None, None, close, close * 0 + 1e5, info, caps)
    return pipeline.rank_with_weights(engine, tuple(weights), info, caps, close)[1]


# The rules the record took on from a date, all in force from the start, as they are for the book's first month.
IN_FORCE = {k: "2023-01-02" for k in ("members_only_scoring_from", "window_rule_from", "high_rule_from",
                                      "ema_warmup_from", "gap_returns_from")}


def _first_book(months: int, market: pd.DataFrame) -> tuple[pd.DataFrame, set[str]]:
    """The members' closes to the signal of a run's first book (it holds nothing before), and that book."""
    rows = _trades(golden.run({**BOOK.config, **IN_FORCE}, f"s329_first_{months}", months=months, _no_buy_list=BARRED))
    first = rows["Period Start"].min()
    book = set(rows[(rows["Period Start"] == first) & rows["Action"].str.contains("BUY")]["Symbol"])
    names = list(market.columns)[:50] if first < pd.Timestamp("2024-09-30") else list(market.columns)[10:]
    day = market.index[market.index < first][-1]          # filled the session after the signal
    return market.loc[:day, names], book


@pytest.fixture(scope="module")
def listed_now(market):
    return _first_book(10, market)


@pytest.mark.parametrize("months", [9, 10, 11, 12])
def test_the_pick_is_the_engines_book_from_an_empty_start(months, market):
    """More stocks than places pass in each of these months, so the score decides."""
    close, book = _first_book(months, market)
    got = best_mix.pick(close, _ranking(close, TRACK_RECORD_CONFIG["config_weights"]), BARRED)
    assert len(book) == 20 < len(got.rank)
    assert set(got.bought) == book
    assert list(got.rank[got.bought]) == list(range(1, 21)), "in best-mix order"
    assert not set(got.rank.index) & _on_it(close.index[-1])


def test_no_more_than_eight_from_one_industry(listed_now):
    """The record's 40% industry cap at 20 stocks of 5%: the ninth of an industry gives its place to the next stock."""
    close, _book = listed_now
    table = _ranking(close, (0.2,) * 5)
    free = best_mix.pick(close, table, BARRED)
    industry = {s: ("Same" if i < 9 else f"Own {i}") for i, s in enumerate(free.rank.index)}
    capped = best_mix.pick(close, table, BARRED, industry)
    ninth, next_in = free.rank.index[8], free.rank.index[20]
    assert set(free.bought) - set(capped.bought) == {ninth} and set(capped.bought) - set(free.bought) == {next_in}


def test_a_readers_weights_do_not_move_the_list(listed_now):
    close, _book = listed_now
    mine, theirs = _ranking(close, (0.2,) * 5), _ranking(close, (1, 0, 0, 0, 0))
    assert list(mine.sort_values("Rank")["Symbol"]) != list(theirs.sort_values("Rank")["Symbol"])
    a, b = best_mix.pick(close, mine, BARRED), best_mix.pick(close, theirs, BARRED)
    assert a.bought and a.bought == b.bought
    pd.testing.assert_series_equal(a.rank, b.rank)


def test_no_index_list_is_no_list_and_not_an_ungated_one(listed_now):
    close, _book = listed_now
    got = best_mix.pick(close, _ranking(close, (0.2,) * 5), None)
    assert got.bought == [] and got.why == "no index list"


# ── The month's evidence and the freeze job ──────────────────────────────────


def _bundle(cfg: dict, listed: dict | None, month: str = "2025-05") -> tuple[bytes, float]:
    close, bench = golden.market()
    result = golden.run(cfg, f"s329_bundle_{listed is None}", _no_buy_list=listed)
    s = float(calendar_month_returns(result["equity_curve"]).loc[pd.Period(month)])
    b = float(calendar_month_returns(result["benchmark"]).loc[pd.Period(month)])
    return fb.build(system="750_shadow_best_mix", month=month, as_of=close.index[-1], frame=close, benchmark=bench,
                    membership=golden.members(close), screener_store=b"", screener_source="test",
                    kwargs=run_backtest_kwargs(cfg), sector_map={}, actions=[], backtest_months=15, cfg=cfg,
                    fingerprint="f", results={"strategy": s, "benchmark": b, "ledger_strategy": round(s, 6),
                                              "ledger_benchmark": round(b, 6), "ledger_alpha": round(s - b, 6)},
                    book=fb.month_book(result["tradebook"], month), code_sha="test", no_buy_list=listed), s


def test_the_bundle_keeps_the_list_and_replays_the_month_with_it():
    data, strategy = _bundle(BOOK.config, BARRED)
    bundle = fb.read(data)
    assert bundle["no_buy_list"] == BARRED
    got = fb.replay(bundle)
    assert got["strategy"] == strategy
    assert fb.book_differences(bundle["meta"]["book"], got["book"]) == {}
    # Another list is another book: the member is what the replay reads, and it is in the replay's key.
    held = sorted(r["Symbol"] for r in bundle["meta"]["book"])[:10]
    other = fb.replay({**bundle, "no_buy_list": {**BARRED, "baseline": {"date": golden.FROM, "symbols": held}, "changes": []},
                       "meta": json.loads(json.dumps(bundle["meta"]).replace(
                           bundle["meta"]["members"][fb.NO_BUY_LIST], "0" * 64))})
    assert fb.book_differences(bundle["meta"]["book"], other["book"]) != {}


def test_every_other_books_bundle_has_the_members_it_had():
    data, _ = _bundle(TRACK_RECORD_CONFIG, None)
    bundle = fb.read(data)
    assert fb.NO_BUY_LIST not in bundle["meta"]["members"] and bundle["no_buy_list"] is None


@pytest.fixture
def freeze(monkeypatch, tmp_path):
    """The real freeze job on a one-stock store to 3 March 2026, the books' first month moved back to January 2026."""
    from tests import test_s185_phase2_pins as p2
    for key in ("best_mix", "recommendation"):
        book = copy.copy(SHADOWS[key])
        book.inception = pd.Period("2026-01", freq="M")
        monkeypatch.setitem(SHADOWS, key, book)
    mod = p2._updater()
    monkeypatch.setattr(p2, "_updater", lambda: mod)

    def run(listed, *extra, shadow="best_mix"):
        monkeypatch.setattr(mod, "index_history", lambda key: listed if key == "nifty_100" else None)
        return p2._freeze(monkeypatch, tmp_path, {}, None, "--shadow", shadow, *extra)
    return run, mod


def test_the_freeze_passes_the_list_and_freezes_the_month(freeze):
    run, _mod = freeze
    code, seen, after = run(BARRED)
    assert code == 0 and "2026-02" in after["months"]
    assert seen["no_buy_index"] == "nifty_100" and seen["_no_buy_list"] == BARRED


def test_without_the_list_the_freeze_refuses_and_writes_nothing(freeze, capsys):
    run, _mod = freeze
    code, seen, after = run(None)
    assert code == 1 and not seen and "2026-02" not in after["months"]
    assert "✗ no dated list of nifty_100 in membership_history.json; refusing to freeze" in capsys.readouterr().out
    code, seen, after = run(None, shadow="recommendation")       # no other book reads it
    assert code == 0 and seen["_no_buy_list"] is None and seen["no_buy_index"] is None


def test_a_list_that_does_not_reach_the_signal_refuses(freeze, monkeypatch, capsys):
    run, mod = freeze
    assert run(BARRED, "--dry-run")[0] == 0

    def short(*_a, **_k):
        raise IndexListMissing("no nifty_100 list for 27 Feb 2026")

    monkeypatch.setattr(mod, "run_backtest", short)
    monkeypatch.setattr(sys, "argv", [a for a in sys.argv if a != "--dry-run"])
    capsys.readouterr()
    assert mod.main() == 1
    assert "✗ refusing to freeze Best mix (shadow): no nifty_100 list for 27 Feb 2026" in capsys.readouterr().out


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
    assert {sct.BEST_MIX_RANK, "Rank"} <= set(columns)
    assert 0 < len(symbols) < 8 and len(symbols) == len(set(symbols))
    words = _words(at)
    assert "Best mix is a practice rule, not the site's ranking." in words
    assert "with nothing held" in words and "Recorded from January 2027" in words
    assert "with the Nifty 100's stocks left out" in words


def test_the_rows_follow_the_best_mix_and_not_the_sites_ranking(monkeypatch):
    mix = best_mix.BestMix(bought=["S6", "S1", "S5", "S3"], rank=pd.Series({"S6": 1, "S1": 2, "S5": 3, "S3": 4}))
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
        assert sct.BEST_MIX_RANK not in at.session_state["probe_export_columns"]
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
    mix = best_mix.BestMix(bought=["S10"], rank=pd.Series({"S10": 1}))
    text = {s: " ".join(ranking_view.best_mix_note(mix, market, s)) for s in (SYSTEM_750, SYSTEM_1000, SYSTEM_NANO)}
    assert text[SYSTEM_750].endswith("Recorded from January 2027.")
    assert all(text[s].endswith("Recorded from January 2027, on the Nifty 750 only.") for s in (SYSTEM_1000, SYSTEM_NANO))
    assert "This 1 stock would be bought at the 30 Jun close" in text[SYSTEM_750]


def test_the_table_shows_the_column_after_the_stock_only_with_the_pill():
    plain = ["Symbol", "Rank", "Rank (-3M)", "Rank (-1M)"]
    for density in ranking_view._DENSITY_OPTIONS:
        off = [k for k, *_ in sct.columns_for(density, plain)]
        on = [k for k, *_ in sct.columns_for(density, [*plain, sct.BEST_MIX_RANK])]
        assert "bm" not in off
        assert on == [*off[:2], "bm", *off[2:]], density


def _table(density: str, with_mix: bool) -> str:
    view = pd.DataFrame({"Symbol": ["AA", "BB"], "Rank": [7, 3], "Price": [10.0, 20.0], "Indices": ["", ""]})
    if with_mix:
        view = ranking_view.with_best_mix(view, best_mix.BestMix(
            bought=["BB", "AA"], rank=pd.Series({"BB": 1, "AA": 2}))).sort_values(sct.BEST_MIX_RANK)
    return sct.table_html(view, None, density, sort_key="bm" if with_mix else "rank")


def test_the_picks_place_and_its_phone_header():
    page = _table("Core (17)", True)
    assert page.index(">BB<") < page.index(">AA<")
    assert '<span class="lbl-d">Best mix #</span><span class="lbl-m">Mix #</span>' in page
    # It does not turn the Core set into a wide one, which a phone draws whole.
    assert "class='wrap'" in page and "class='wrap'" in _table("Core (17)", False)
    assert "Best mix" not in _table("Core (17)", False)
