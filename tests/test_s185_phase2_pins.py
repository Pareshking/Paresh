"""S185 phase 2 (owner, 10 Dec 2026: "B"): each month with a stored book is held as stored.

The engine holds a stored book (names and weights) at its fill, so the next month forms from the book the
record held; a book that agrees with the rule changes nothing; a name or a day the run cannot meet is
reported, and the freeze refuses on it. docs/TRACK_RECORD.md, "Stored books".
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd
import pytest

from src.engine import backtester as bt
from src.engine import freeze_bundle as fb
from src.engine.parity_audit import pins_refusal
from src.engine.track_record import TRACK_RECORD_CONFIG, run_backtest_kwargs
from tests._synthetic import mixed_walk
from tests.test_s92_guards import LEDGER, _curve, _updater

KW = run_backtest_kwargs(TRACK_RECORD_CONFIG)


@pytest.fixture(scope="module")
def frame():
    return mixed_walk()


@pytest.fixture(scope="module")
def bench(frame):
    return pd.Series(100 * np.exp(np.linspace(0, 0.2, len(frame))), index=frame.index)


def _run(key, frame, bench, pins=None):
    return bt.run_backtest(key, frame, **KW, sector_map={}, _benchmark_close=bench, backtest_months=12,
                           _membership=None, _actions=[], pinned_books=pins)


def _held(result, start) -> dict[str, float]:
    tb = result["tradebook"].copy()
    tb["Period Start"] = pd.to_datetime(tb["Period Start"])
    rows = tb[(tb["Period Start"] == start) & tb["Action"].str.contains("BUY|HOLD")]
    return {r.Symbol: r["Weight %"] / 100 for _, r in rows.iterrows()}


@pytest.fixture(scope="module")
def plain(frame, bench):
    return _run("s185p2_plain", frame, bench)


@pytest.fixture(scope="module")
def starts(plain):
    return sorted(pd.to_datetime(plain["tradebook"]["Period Start"]).unique())


def test_books_that_agree_with_the_rule_change_nothing(frame, bench, plain, starts):
    pins = {f"{s:%Y-%m-%d}": _held(plain, s) for s in starts[3:6]}
    got = _run("s185p2_agree", frame, bench, pins)
    assert float((got["equity_curve"] - plain["equity_curve"]).abs().max()) == 0.0
    assert got["tradebook"].equals(plain["tradebook"])
    st = got["stats"]
    assert st["pins_applied"] == sorted(pins)
    assert st["pins_changed"] == st["pins_unmet"] == st["pins_unused"] == []


def test_a_stored_book_is_held_and_the_next_month_forms_from_it(frame, bench, plain, starts):
    day = starts[4]
    book = _held(plain, day)
    out = sorted(book)[0]
    into = next(c for c in frame.columns if c not in book)
    book[into] = book.pop(out)
    got = _run("s185p2_swap", frame, bench, {f"{day:%Y-%m-%d}": book})
    assert set(_held(got, day)) == set(book)
    assert got["stats"]["pins_changed"] == [f"{day:%Y-%m-%d}"]
    # The next fill starts from the stored book: the name put in is held or sold there, never bought,
    # and the name taken out can only be bought.
    tb = got["tradebook"].copy()
    tb["Period Start"] = pd.to_datetime(tb["Period Start"])
    nxt = tb[tb["Period Start"] == starts[5]]
    assert set(nxt.loc[nxt["Symbol"] == into, "Action"].str[2:6]) <= {"HOLD", "SELL"}
    assert set(nxt.loc[nxt["Symbol"] == out, "Action"].str[2:5]) <= {"BUY"}
    assert float((got["equity_curve"] - plain["equity_curve"]).abs().max()) > 0


def test_stored_weights_are_held_when_they_differ(frame, bench, plain, starts):
    day = starts[3]
    book = _held(plain, day)
    names = sorted(book)
    book = {s: (0.08 if i == 0 else book[s]) for i, s in enumerate(names)}
    got = _run("s185p2_weight", frame, bench, {f"{day:%Y-%m-%d}": book})
    assert _held(got, day) == pytest.approx(book)
    assert got["stats"]["pins_changed"] == [f"{day:%Y-%m-%d}"]


def test_a_name_or_a_day_the_run_cannot_meet_is_reported(frame, bench, plain, starts):
    day = f"{starts[3]:%Y-%m-%d}"
    book = dict(_held(plain, starts[3]), NOPE=0.05)
    got = _run("s185p2_unmet", frame, bench, {day: book, "2031-01-02": {"AAA": 1.0}})
    assert got["stats"]["pins_unmet"] == [f"{day} NOPE", "2031-01-02 AAA"]
    assert got["stats"]["pins_unused"] == ["2031-01-02"]
    refusal = pins_refusal(got["stats"])
    assert "NOPE" in refusal and "2031-01-02" in refusal
    assert pins_refusal({"pins_changed": [day]}) is None
    assert pins_refusal({}) is None


def test_the_month_in_progress_is_pinned_too(frame, bench, plain):
    fill = pd.Timestamp(plain["live_meta"]["fill_date"])
    live = plain["live_book"]
    names = list(live["Symbol"])
    into = next(c for c in frame.columns if c not in names)
    book = {s: 1 / len(names) for s in names[1:] + [into]}
    got = _run("s185p2_live", frame, bench, {f"{fill:%Y-%m-%d}": book})
    assert set(got["live_book"]["Symbol"]) == set(book)
    assert f"{fill:%Y-%m-%d}" in got["stats"]["pins_applied"]
    assert f"{fill:%Y-%m-%d}" in got["stats"]["pins_changed"]


def test_a_stored_name_follows_its_ticker_change():
    cols = pd.Index(["NEWX", "BBB"])
    membership = {"aliases": {"OLDX": {"new_symbol": "NEWX"}, "LOOP": {"new_symbol": "LOOP"}}}
    pins, unmet = bt._resolve_pins({"2026-11-02": {"OLDX": 0.5, "BBB": 0.5}}, cols, membership)
    assert pins == {pd.Timestamp("2026-11-02"): {"NEWX": 0.5, "BBB": 0.5}} and unmet == []
    _, unmet = bt._resolve_pins({"2026-11-02": {"LOOP": 1.0}}, cols, membership)
    assert unmet == ["2026-11-02 LOOP"]
    assert bt._resolve_pins(None, cols, membership) == ({}, [])


def test_combined_keeps_both_timelines_ticker_changes():
    from src.engine import systems as sy
    from src.engine.membership import record_snapshot

    h750, _ = record_snapshot({"schema_version": 1, "baseline": None, "changes": []}, "2026-09-01", ["AAA"])
    h750["aliases"] = {"OLD7": {"new_symbol": "NEW7"}}
    nano, _ = record_snapshot({"schema_version": 1, "baseline": None, "changes": []}, "2026-09-01", ["NEWN"])
    nano["aliases"] = {"OLDN": {"new_symbol": "NEWN"}}
    h = sy.combined_history(h750, nano)
    assert h["aliases"] == {"OLD7": {"new_symbol": "NEW7"}, "OLDN": {"new_symbol": "NEWN"}}


# ── freeze_bundle.pins: the stored books as run_backtest takes them ─────────────────────────────────

def _row(start, action, symbol, weight):
    return {"Period Start": start, "Action": action, "Symbol": symbol, "Weight %": weight}


def test_pins_read_buys_and_holds_and_a_period_stored_twice_must_agree():
    books = {
        "2026-10": {"book": [_row("2026-10-01", "🟢 BUY (Entry)", "AAA", 50.0),
                             _row("2026-10-01", "🟢 BUY (Entry)", "BBB", 50.0)]},
        "2026-11": {"book": [_row("2026-10-01", "🟢 BUY (Entry)", "AAA", 50.0),
                             _row("2026-10-01", "🟢 BUY (Entry)", "BBB", 50.0),
                             _row("2026-11-02", "⚪ HOLD (Retained)", "AAA", 50.0),
                             _row("2026-11-02", "🔴 SELL (Exit)", "BBB", 0.0),
                             _row("2026-11-02", "🟢 BUY (Entry)", "CCC", 50.0)]},
    }
    assert fb.pins(books) == {"2026-10-01": {"AAA": 0.5, "BBB": 0.5}, "2026-11-02": {"AAA": 0.5, "CCC": 0.5}}
    assert fb.pins(None) == {} and fb.pins({}) == {}
    books["2026-11"]["book"][1] = _row("2026-10-01", "🟢 BUY (Entry)", "DDD", 50.0)
    with pytest.raises(ValueError, match="2026-10 and 2026-11 disagree on the period from 2026-10-01"):
        fb.pins(books)
    assert fb.pins_digest({"a": {"X": 1.0}}) != fb.pins_digest({}) == fb.pins_digest(None)


def test_a_period_stored_under_an_old_and_a_new_ticker_is_one_book():
    """Rehearsal 1 (15 Dec 2026): November's Nano book holds SHUKRAPHAR; the 1 Jan freeze wrote the same period
    under SHUKRAMED (renamed 20 Nov, S227). Compared as raw tickers the two books "disagreed", so the pages stopped
    holding the stored books from 1 Jan and the February freeze refused. The membership's ticker changes are
    followed when the copies are compared; the first copy is returned as stored (run_backtest resolves it)."""
    aliases = {"OLDX": {"new_symbol": "NEWX"}}
    books = {"2026-11": {"book": [_row("2026-11-02", "🟢 BUY (Entry)", "OLDX", 50.0),
                                  _row("2026-11-02", "🟢 BUY (Entry)", "BBB", 50.0)]},
             "2026-12": {"book": [_row("2026-11-02", "🟢 BUY (Entry)", "NEWX", 50.0),
                                  _row("2026-11-02", "🟢 BUY (Entry)", "BBB", 50.0),
                                  _row("2026-12-01", "⚪ HOLD (Retained)", "NEWX", 50.0),
                                  _row("2026-12-01", "🟢 BUY (Entry)", "CCC", 50.0)]}}
    assert fb.pins(books, aliases) == {"2026-11-02": {"OLDX": 0.5, "BBB": 0.5}, "2026-12-01": {"NEWX": 0.5, "CCC": 0.5}}
    with pytest.raises(ValueError, match="2026-11 and 2026-12 disagree on the period from 2026-11-02"):
        fb.pins(books)
    # A real difference still refuses: another name, or the renamed name at another weight.
    books["2026-12"]["book"][1] = _row("2026-11-02", "🟢 BUY (Entry)", "DDD", 50.0)
    with pytest.raises(ValueError, match="disagree on the period from 2026-11-02"):
        fb.pins(books, aliases)
    books["2026-12"]["book"][1] = _row("2026-11-02", "🟢 BUY (Entry)", "BBB", 50.0)
    books["2026-12"]["book"][0] = _row("2026-11-02", "🟢 BUY (Entry)", "NEWX", 40.0)
    with pytest.raises(ValueError, match="disagree on the period from 2026-11-02"):
        fb.pins(books, aliases)


def test_the_committed_november_books_agree_with_a_freeze_under_todays_tickers():
    """The case itself, on the committed books: November's Nano and Combined books under today's tickers, as the
    1 Jan freeze writes their November period, are one book once each system's ticker changes are followed."""
    from src.engine.systems import membership_for

    books = fb.load_books()
    for system in ("nano", "combined"):
        aliases = (membership_for(system) or {}).get("aliases") or {}
        assert aliases.get("SHUKRAPHAR", {}).get("new_symbol") == "SHUKRAMED", system
        november = books[system]["2026-11"]
        renamed = [dict(r, Symbol=aliases[r["Symbol"]]["new_symbol"] if r["Symbol"] in aliases else r["Symbol"])
                   for r in november["book"]]
        assert renamed != november["book"], system
        both = {"2026-11": november, "2026-12": dict(november, book=renamed)}
        assert fb.pins(both, aliases) == fb.pins({"2026-11": november}), system


def test_the_freeze_compares_the_books_under_the_membership_tickers(monkeypatch, tmp_path):
    aliases = {"OLDA": {"new_symbol": "AAA"}}
    books = {"750": {"2026-01": {"book": [_row("2026-01-02", "🟢 BUY (Entry)", "OLDA", 100.0)]}}}
    seen_aliases = []
    real = fb.pins
    monkeypatch.setattr(fb, "pins", lambda b, a=None: seen_aliases.append(a) or real(b, a))
    _freeze(monkeypatch, tmp_path, {}, books, "--dry-run", membership={"aliases": aliases})
    assert seen_aliases and seen_aliases[0] == aliases


def test_the_committed_books_give_pins_for_every_system():
    """As the pages and the freeze read them, under each system's ticker changes: from the December freeze Nano's and
    Combined's November period is stored under two tickers (SHUKRAPHAR, SHUKRAMED). And at most the whole book, not
    exactly it: from the 30 Nov signal a buy takes 5% of the account at the last reset and what is over stays cash (the
    Nifty 1000's 1 Dec book holds 0.09%). Both would have turned this red from the 1-5 Jan freeze (S311, found by
    running the suite on a rehearsed freeze)."""
    from src.engine.extra_universe import SYSTEM_750, SYSTEMS
    from src.engine.systems import membership_for

    for system, months in fb.load_books().items():
        membership = membership_for(system if system in SYSTEMS else SYSTEM_750)      # a shadow follows the 750
        pinned = fb.pins(months, (membership or {}).get("aliases"))
        assert pinned, system
        for day, book in pinned.items():
            assert 0 < sum(book.values()) <= 1.0 + 1e-6, (system, day)


def test_a_bundle_stores_the_pins_and_replays_with_them():
    from tests.test_s264_batch_b_code import _bundle

    pinned = {"2026-10-01": {"AAA": 1.0}}
    kwargs = dict(KW, pinned_books=pinned)
    data = fb.build(system="750", month="2026-10", as_of=pd.Timestamp("2026-10-07"),
                    frame=pd.DataFrame({"AAA": [1.0, 2.0]}, index=pd.bdate_range("2026-10-06", periods=2)),
                    benchmark=pd.Series([1.0, 2.0], index=pd.bdate_range("2026-10-06", periods=2)),
                    membership=None, screener_store=b"", screener_source="test", kwargs=kwargs,
                    sector_map={}, actions=[], backtest_months=1, cfg={}, fingerprint="f", results={},
                    book=[], code_sha="c")
    meta = fb.read(data)["meta"]
    assert meta["bundle_version"] == fb.BUNDLE_VERSION == 4
    assert fb.run_kwargs(meta)["pinned_books"] == pinned
    assert "pinned_books" not in meta["run_backtest"]["defaults"]
    # A version 2 bundle has no pins: it replays unpinned, and the replay says the argument is new.
    old = fb.read(_bundle())["meta"]
    old["run_backtest"]["kwargs"].pop("pinned_books", None)
    old["run_backtest"]["defaults"].pop("pinned_books", None)
    assert "pinned_books" not in fb.run_kwargs(old)
    assert any(line.startswith("pinned_books: new since the freeze") for line in fb.default_changes(old))


# ── the freeze job: pins from the books beside the ledger, refused when not met ─────────────────────

def _freeze(monkeypatch, tmp_path, stats, books=None, *extra, report=None, membership=None, store_to=None, files=None):
    """`store_to`: the share file ends that day while the frame goes on (NSE's file reaches it); `files`: more of basis_frame's report."""
    mod = _updater()
    if report is not None:
        monkeypatch.setattr(mod, "compare_monthly_ledger", lambda *a, **k: report)
    days = pd.bdate_range("2025-01-01", "2026-03-03")
    closes = pd.DataFrame({"AAA": np.linspace(100, 120, len(days))}, index=days)
    store = pd.concat({"AAA": closes.loc[:store_to, ["AAA"]].rename(columns={"AAA": "Close"})}, axis=1)
    info = {"basis": mod.nse_prices.BASIS_SCREENER, "screener": False, "symbols_priced": 1,
            "symbols_wanted": 1, "last_session_on_file": str(days[-1].date()),
            "frame_last_session": str(days[-1].date()), "other_source_names": [], "other_source_history": [], **(files or {})}
    import io
    buf = io.BytesIO()
    store.to_parquet(buf)
    seen = {}

    def run(*_a, **k):
        seen.update(k)
        return {"stats": stats, "equity_curve": _curve(0.02, 0.03), "benchmark": _curve(0.01, 0.0)}

    monkeypatch.setattr(mod, "fetch_indices_data", lambda _i: pd.DataFrame({"Symbol": ["AAA"]}))
    monkeypatch.setattr(mod.price_source, "fetch_screener_store_bytes", lambda: (buf.getvalue(), "test"))
    monkeypatch.setattr(mod, "fetch_benchmark_history", lambda period: closes["AAA"])
    monkeypatch.setattr(mod.systems, "membership_for", lambda _s: membership)
    monkeypatch.setattr(mod.nse_prices, "basis_frame", lambda frame, *a, **k: (closes if store_to else frame, info))
    monkeypatch.setattr(mod.former_members, "with_former_members", lambda frame, _m: frame)
    monkeypatch.setattr(mod.former_members, "unavailable", lambda: [])
    monkeypatch.setattr(mod, "load_accepted_drift", lambda **_kw: {})
    monkeypatch.setattr(mod, "run_backtest", run)
    ledger = tmp_path / "track_record.json"
    ledger.write_text(json.dumps(LEDGER), encoding="utf-8")
    if books is not None:
        (tmp_path / "record_books.json").write_text(json.dumps(books), encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["update_track_record.py", "--ledger", str(ledger), "--no-archive", *extra])
    return mod.main(), seen, json.loads(ledger.read_text(encoding="utf-8"))


BOOKS = {"750": {"2026-01": {"book": [_row("2026-01-02", "🟢 BUY (Entry)", "AAA", 100.0)]}}}


def test_the_freeze_holds_the_books_beside_its_ledger(monkeypatch, tmp_path):
    code, seen, after = _freeze(monkeypatch, tmp_path, {}, BOOKS)
    assert code == 0 and "2026-02" in after["months"]
    assert seen["pinned_books"] == {"2026-01-02": {"AAA": 1.0}}


def test_the_freeze_refuses_a_stored_book_it_could_not_hold(monkeypatch, tmp_path, capsys):
    stats = {"pins_unmet": ["2026-01-02 AAA"], "pins_unused": []}
    code, _seen, after = _freeze(monkeypatch, tmp_path, stats, BOOKS)
    assert code == 1 and "2026-02" not in after["months"]
    out = capsys.readouterr().out
    assert "✗ refusing to freeze 2026-02: stored names without prices: 2026-01-02 AAA" in out


def test_a_changed_book_is_listed_and_does_not_refuse(monkeypatch, tmp_path, capsys):
    code, _seen, after = _freeze(monkeypatch, tmp_path, {"pins_changed": ["2026-01-02"]}, BOOKS)
    assert code == 0 and "2026-02" in after["months"]
    assert "2026-01-02: today's prices would pick another book" in capsys.readouterr().out


def test_a_rebuild_takes_no_pin_and_books_that_disagree_refuse(monkeypatch, tmp_path, capsys):
    _code, seen, _after = _freeze(monkeypatch, tmp_path, {}, BOOKS, "--force", "--dry-run")
    assert seen["pinned_books"] is None
    bad = {"750": {"2026-01": {"book": [_row("2026-01-02", "🟢 BUY (Entry)", "AAA", 100.0)]},
                   "2026-02": {"book": [_row("2026-01-02", "🟢 BUY (Entry)", "BBB", 100.0)]}}}
    code, seen, _after = _freeze(monkeypatch, tmp_path, {}, bad)
    assert code == 1 and not seen
    assert "✗ refusing to freeze: the stored books of 2026-01 and 2026-02 disagree" in capsys.readouterr().out


def test_the_pages_hold_the_stored_books_and_fall_back_when_they_disagree(monkeypatch):
    """The live run takes the same pins as the freeze; two stored books that disagree are no pin at all
    (the pages show the replay, as before phase 2), not a crash on every page that reads the record."""
    from src.engine import model_record as mr
    from src.engine.extra_universe import SYSTEM_NANO

    idx = pd.bdate_range("2026-09-01", "2026-11-20")
    prices = pd.DataFrame({"A": range(1, len(idx) + 1), "B": range(2, len(idx) + 2)}, index=idx, dtype=float)
    seen = []
    monkeypatch.setattr(mr, "run_backtest", lambda key, *a, **k: seen.append(k.get("pinned_books")) or {})
    monkeypatch.setattr(mr, "load_events", lambda: [])
    monkeypatch.setattr(mr, "record_sector_map", lambda cols, system: {})
    monkeypatch.setattr(mr.former_members, "with_former_members", lambda frame, membership: frame)
    aliases = {"OLDA": {"new_symbol": "A"}}
    monkeypatch.setattr(mr, "membership_for",
                        lambda system: {"schema_version": 2, "index": {"2026-10": ["A"]}, "aliases": aliases})
    monkeypatch.setattr(mr.freeze_bundle, "load_books", lambda *a: {SYSTEM_NANO: {}})
    asked = []
    monkeypatch.setattr(mr.freeze_bundle, "pins",
                        lambda books, aliases=None: asked.append(aliases) or {"2026-10-01": {"A": 1.0}})
    mr.record_run_uncached(prices, None, SYSTEM_NANO)
    assert asked == [aliases]  # the books are compared under the membership's tickers, as the freeze compares them

    def disagree(books, aliases=None):
        raise ValueError("the stored books of 2026-10 and 2026-11 disagree")

    monkeypatch.setattr(mr.freeze_bundle, "pins", disagree)
    mr.record_run_uncached(prices, None, SYSTEM_NANO)
    assert seen == [{"2026-10-01": {"A": 1.0}}, None]


# ── the gate: a drift in a month with no stored book stops the freeze only if the new book moved ────────
# Owner, 10 Dec 2026: "Stop if new book moves". The record's dated rules (hold cap, buy size, the last-session
# fill) are moved into the synthetic years, so the books compared are formed under them, as December's is.
KW_DATED = dict(KW, hold_cap_from="2023-11-29", ema_warmup_from="2023-11-29", high_rule_from="2023-11-29",
                window_rule_from="2023-12-28", fill_rule_from="2024-03")


def _dated(key, frame, bench, months):
    return bt.run_backtest(key, frame, **KW_DATED, sector_map={}, _benchmark_close=bench.loc[:frame.index[-1]],
                           backtest_months=months, _membership=None, _actions=[])


@pytest.fixture(scope="module")
def formed(frame, bench):
    """Today's run to 6 Sep 2024, and the July 2024 bundle as a freeze on 6 Aug would have struck it."""
    from src.engine.track_record import calendar_month_returns

    today = _dated("s185g_today", frame, bench, 12)
    cut = frame.loc[:"2024-08-06"]
    then = _dated("s185g_then", cut, bench, 11)
    july = pd.Period("2024-07", freq="M")
    data = fb.build(system="750", month="2024-07", as_of=cut.index[-1], frame=cut, benchmark=bench.loc[:cut.index[-1]],
                    membership=None, screener_store=b"", screener_source="test", kwargs=dict(KW_DATED),
                    sector_map={}, actions=[], backtest_months=11, cfg={}, fingerprint="f",
                    results={"strategy": float(calendar_month_returns(then["equity_curve"]).loc[july]),
                             "benchmark": float(calendar_month_returns(then["benchmark"]).loc[july])},
                    book=[], code_sha="c")
    return today, then, data


def test_a_freeze_at_a_month_start_formed_the_book_the_next_freeze_strikes(formed):
    """The book formed at the signal before a freeze (its live book) is the book a later run holds for that
    month, names and weights, under the hold cap and buy size: else the gate would stop every freeze."""
    today, then, _data = formed
    now, before = fb.held_books(today), fb.held_books(then)
    assert then["live_meta"]["fill_date"] == pd.Timestamp("2024-07-31")
    for month in ("2024-06", "2024-07", "2024-08"):
        assert now[month] and fb.book_moves(now[month], before[month]) == []
    assert fb.book_moves({"A": 0.05, "B": 0.05}, {"A": 0.05, "C": 0.04}) == ["B in", "C out"]
    assert fb.book_moves({"A": 0.05}, {"A": 0.0499}) == ["A 4.9900% -> 5.0000%"]


def _report(month, status="drift"):
    return {"rows": [{"month": month, "status": status, "drifted_series": ["strategy"], "strategy_drift": 0.002}]}


def test_only_a_drift_in_a_month_without_its_own_stored_book_can_be_cleared():
    from src.engine.parity_audit import drift_a_new_book_can_clear

    assert drift_a_new_book_can_clear(_report("2026-01"), {"2026-10", "2026-11"}) == ["2026-01"]
    assert drift_a_new_book_can_clear(_report("2026-10"), {"2026-10", "2026-11"}) is None
    assert drift_a_new_book_can_clear(_report("2026-01", "missing_recomputed_period"), set()) is None
    assert drift_a_new_book_can_clear({"rows": []}, set()) == []


def _gate(today, data, report, *, pinned=None, fetch=None):
    from src.engine.parity_audit import freeze_refusal

    mod = _updater()
    return mod._new_book_gate(freeze_refusal(report), report, today, pinned or {}, ["2024-08"], system="750",
                              archive_dir=None, fetch=fetch or (lambda system, month, _dir: data))


def test_an_old_drift_is_listed_when_the_new_book_has_not_moved(formed, capsys):
    today, _then, data = formed
    assert _gate(today, data, _report("2023-10")) is None
    out = capsys.readouterr().out
    assert "→ 2024-08: the 2024-08 book is the one 2024-07's freeze formed" in out
    assert "drift listed, not refused" in out and "2023-10" in out


def test_the_freeze_stops_when_the_new_book_moved_or_cannot_be_compared(formed):
    today, _then, data = formed
    tb = today["tradebook"].copy()
    row = tb.index[(pd.to_datetime(tb["Period Start"]) == "2024-07-31") & tb["Action"].str.contains("BUY|HOLD")][0]
    tb.loc[row, "Weight %"] += 0.5
    why = _gate(dict(today, tradebook=tb), data, _report("2023-10"))
    assert why.startswith("ledger parity is red for 2023-10") and "the 2024-08 book moved since 2024-07's freeze" in why

    def missing(system, month, _dir):
        raise FileNotFoundError(f"no {system} {month} bundle")

    assert "the 2024-07 bundle was not replayed (FileNotFoundError: no 750 2024-07 bundle)" in _gate(
        today, data, _report("2023-10"), fetch=missing)
    bad = fb.read(data)
    bad["meta"]["results"]["strategy"] += 1e-6
    tampered = fb.build(system="750", month="2024-07", as_of=bad["frame"].index[-1], frame=bad["frame"],
                        benchmark=bad["benchmark"], membership=None, screener_store=b"", screener_source="test",
                        kwargs=dict(KW_DATED), sector_map={}, actions=[], backtest_months=11, cfg={},
                        fingerprint="f", results=bad["meta"]["results"], book=[], code_sha="c")
    assert "does not replay its own month" in _gate(today, tampered, _report("2023-10"))
    # A drift in a month with its own book stored: no book is compared, the refusal stands as it was.
    from src.engine.parity_audit import freeze_refusal

    stored = {"2023-10-02": fb.held_books(today)["2023-10"]}
    assert _gate(today, data, _report("2023-10"), pinned=stored) == freeze_refusal(_report("2023-10"))


def test_the_freeze_job_asks_the_gate_only_for_a_month_without_its_own_stored_book(monkeypatch, tmp_path, capsys):
    """Through the job: January drifts with no stored book and the run holds no February book, so it stops."""
    counts = {"match": 0, "accepted": 0, "drift": 1, "missing_recomputed_period": 0, "not_comparable": 0}
    row = dict(_report("2026-01")["rows"][0], strategy_stored=0.02, strategy_recomputed=0.022)
    report = {"rows": [row], "counts": counts, "tolerance": 5e-4}
    code, _seen, after = _freeze(monkeypatch, tmp_path, {}, None, report=report)
    assert code == 1 and "2026-02" not in after["months"]
    out = capsys.readouterr().out
    assert "✗ refusing to freeze 2026-02: ledger parity is red for 2026-01" in out
    assert "2026-02: today's run holds no book of it to compare with the one formed then" in out
    # January's own book stored: the drift stops the freeze as before, and no book is looked for.
    code, _seen, _after = _freeze(monkeypatch, tmp_path, {}, BOOKS, report=report)
    out = capsys.readouterr().out
    assert code == 1 and "ledger parity is red for 2026-01" in out and "holds no book" not in out


def test_latest_names_each_records_newest_month_frozen_with_a_bundle(tmp_path, monkeypatch, capsys):
    """`replay_frozen_month.py --latest`: one month per ledger, the newest with a bundle; a failed read fails."""
    from tests.test_freeze_bundle import _load_script

    mod = _load_script("replay_frozen_month")
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "track_record.json").write_text(json.dumps({"months": {
        "2026-10": {"freeze_revision": "a"}, "2026-11": {"freeze_revision": "b"}, "2026-12": {}}}))
    (tmp_path / "data" / "track_record_nano.json").write_text(json.dumps({"months": {"2026-11": {}}}))
    (tmp_path / "data" / "track_record_1000.json").write_text(json.dumps({"months": {
        "2026-11": {"freeze_revision": "c"}}}))
    assert mod.latest_frozen(tmp_path) == [("750", "2026-11"), ("1000", "2026-11")]

    def unreadable(system, month):
        raise RuntimeError(f"no {system} {month}")

    monkeypatch.setattr(mod.freeze_bundle, "fetch", unreadable)
    assert mod._replay_all([("750", "2026-11")], "with a bundle") == 1
    assert "FAIL  750 2026-11: bundle not read from R2 (no 750 2026-11)" in capsys.readouterr().out
    assert mod._replay_all([], "with a bundle") == 0


def test_a_pull_request_that_changes_the_engine_replays_the_latest_frozen_months():
    """The gate reads the month before's bundle replayed under the freeze's code: a PR that breaks it shows red."""
    import re

    import yaml  # pinned in requirements.txt

    from tests.test_freeze_bundle import ROOT

    wf = yaml.safe_load((ROOT / ".github" / "workflows" / "v1-full-validation.yml").read_text())
    steps = [s for job in wf["jobs"].values() for s in job.get("steps", [])]
    step = next(s for s in steps if "replay_frozen_month.py --latest" in str(s.get("run", "")))
    assert "pull_request" in step["if"] and "light != 'true'" in step["if"]
    assert {"R2_ACCOUNT_ID", "R2_ACCESS_KEY_ID", "R2_SECRET_ACCESS_KEY", "R2_ENDPOINT", "R2_BUCKET"} <= set(step["env"])
    pattern = next(ln for ln in step["run"].splitlines() if "grep" in ln)
    rx = re.search(r"grep -qE '([^']+)'", pattern).group(1)
    for path in ("src/engine/backtester.py", "src/engine/freeze_bundle.py", "scripts/update_track_record.py",
                 "scripts/replay_frozen_month.py"):
        assert re.search(rx, path), path
    for path in ("src/ui/views/portfolio_view.py", "docs/TRACK_RECORD.md", "scripts/sync_screener.py"):
        assert not re.search(rx, path), path
    replay_line = next(ln for ln in step["run"].splitlines() if "replay_frozen_month.py" in ln)
    assert "||" not in replay_line  # a failed replay fails the run


# ── a bundle built before a forward-dated rule replays as the code ran before it ─────────────────────────────────

def test_a_bundle_without_a_rule_added_since_replays_it_as_the_code_ran_before_it():
    """The 750's and Nano's November bundles (built 1-2 Dec 2026) hold no window_rule_from: today's default None
    applied S211's window to their 30 Sep signal and replayed another 1 Oct book (CI run 48458088537)."""
    kwargs = {k: v for k, v in KW.items() if k not in fb.AS_BEFORE_ADDED}
    v1 = {"as_of": "2026-12-01", "run_backtest": {"kwargs": kwargs}}
    kw = fb.run_kwargs(v1)
    assert kw["window_rule_from"] == kw["gap_returns_from"] == "2026-12-02"
    lines = fb.default_changes(v1)
    assert lines[0].startswith("the bundle records no defaults")
    assert "window_rule_from: new since the freeze, replayed as the code ran before it ('2026-12-02')" in lines
    # A bundle that records the rule keeps it: passed (the record's, from 5 Dec) or stored among its defaults.
    assert fb.run_kwargs({"as_of": "2026-12-01", "run_backtest": {"kwargs": KW}})["window_rule_from"] \
        == KW["window_rule_from"]
    v2 = {"as_of": "2026-12-01", "run_backtest": {
        "kwargs": kwargs, "defaults": {"window_rule_from": None, "gap_returns_from": "2026-12-01"}}}
    assert fb.run_kwargs(v2)["window_rule_from"] is None
    assert not any("ran before it" in line for line in fb.default_changes(v2))


def test_the_restored_rule_date_puts_every_signal_on_the_legacy_branch(frame, bench):
    """A date after the bundle's last session is the code before the rule: the run equals one whose rule starts
    decades later."""
    after = fb.run_kwargs({"as_of": f"{frame.index[-1]:%Y-%m-%d}", "run_backtest": {
        "kwargs": {k: v for k, v in KW.items() if k not in fb.AS_BEFORE_ADDED}}})
    common = dict(sector_map={}, _benchmark_close=bench, backtest_months=12, _membership=None, _actions=[])
    restored = bt.run_backtest("s185_rule_restored", frame, **after, **common)
    never = bt.run_backtest("s185_rule_never", frame, **dict(after, window_rule_from="2099-01-01",
                                                               gap_returns_from="2099-01-01"), **common)
    pd.testing.assert_series_equal(restored["equity_curve"], never["equity_curve"])
    pd.testing.assert_frame_equal(restored["tradebook"], never["tradebook"])


def test_a_pass_names_each_rule_replayed_as_before(monkeypatch, capsys):
    from tests.test_freeze_bundle import _load_script

    mod = _load_script("replay_frozen_month")
    meta = {"system": "nano", "month": "2026-11", "as_of": "2026-12-01", "results": {"strategy": -0.018551},
            "book": [], "run_backtest": {"kwargs": {k: v for k, v in KW.items() if k not in fb.AS_BEFORE_ADDED}}}
    monkeypatch.setattr(mod.freeze_bundle, "read", lambda data: {"meta": meta})
    monkeypatch.setattr(mod, "check", lambda data, **k: [])
    assert mod._report(b"bundle") == 0
    out = capsys.readouterr().out
    assert "PASS  nano 2026-11" in out
    assert "window_rule_from: new since the freeze, replayed as the code ran before it ('2026-12-02')" in out


# ── the gate with no drift (rehearsal 1, 15 Dec 2026; owner to confirm) ─────────────────────────────────
# A restated close inside a new book's lookback moves the book without moving any stored month: no drift, so
# the drift gate never ran and the moved book was struck. The same comparison now runs with no drift; it says,
# and does not refuse, when there is nothing to compare with.
def _clean(today, data, *, prior=None, pinned=None, fetch=None, added=("2024-08",), aliases=None, archive_dir=None):
    return _updater()._books_formed_then(
        today, pinned or {}, list(added), system="750", archive_dir=archive_dir, aliases=aliases, strict=False,
        prior={"2024-07": {"freeze_revision": "abc"}} if prior is None else prior,
        fetch=fetch or (lambda system, month, _dir: data))


def test_with_no_drift_a_moved_new_book_stops_the_freeze(formed, capsys):
    today, _then, data = formed
    assert _clean(today, data) is None
    assert "→ 2024-08: the 2024-08 book is the one 2024-07's freeze formed" in capsys.readouterr().out
    tb = today["tradebook"].copy()
    row = tb.index[(pd.to_datetime(tb["Period Start"]) == "2024-07-31") & tb["Action"].str.contains("BUY|HOLD")][0]
    tb.loc[row, "Weight %"] += 0.5
    assert "2024-08: the 2024-08 book moved since 2024-07's freeze formed it (" in _clean(dict(today, tradebook=tb), data)

    def missing(system, month, _dir):
        raise FileNotFoundError(f"no {system} {month} bundle")

    # The month before names a bundle: one that cannot be read stops the freeze, as with a drift.
    assert "the 2024-07 bundle was not replayed (FileNotFoundError" in _clean(today, data, fetch=missing)
    capsys.readouterr()
    # A rehearsal (--archive-dir, no R2) cannot hold the real bundles: an unread one is said, not refused ...
    assert _clean(today, data, fetch=missing, archive_dir="bundles") is None
    assert "→ 2024-08: this rehearsal holds no 2024-07 bundle (FileNotFoundError); not compared" in \
        capsys.readouterr().out
    # ... but a bundle it holds that does not replay still stops it, and so does a moved book.
    assert "the 2024-07 bundle was not replayed" in _clean(today, b"not a zip", archive_dir="bundles")
    assert "book moved since 2024-07's freeze formed it" in _clean(dict(today, tradebook=tb), data, archive_dir="bundles")


def test_with_no_drift_a_month_with_nothing_to_compare_is_said_not_refused(formed, capsys):
    today, _then, data = formed

    def unasked(*_a):
        raise AssertionError("no bundle should be read")

    # The month before was frozen with no bundle (before S185, or a --no-archive run).
    assert _clean(today, data, prior={"2024-07": {"strategy": 0.01}}, fetch=unasked) is None
    assert "2024-08: 2024-07 was frozen with no bundle, so the book formed then is not known; not compared" in \
        capsys.readouterr().out
    # A record that starts with the month (a shadow book from December 2026): no freeze formed its first book.
    assert _clean(today, data, prior={}, fetch=unasked) is None
    assert "2024-08: 2024-07 is not in this record, so no freeze formed the book; not compared" in \
        capsys.readouterr().out
    # Two months caught up in one run: the later one's book was formed by a freeze that never ran.
    assert _clean(today, data, added=("2024-07", "2024-08"), prior={}, fetch=unasked) is None
    assert "2024-08: 2024-07 is struck in the same run" in capsys.readouterr().out
    # Every book of the month stored (keyed by day, as `freeze_bundle.pins` keys them): nothing left to compare.
    pinned = {f"{s:%Y-%m-%d}": {} for s in pd.to_datetime(today["tradebook"]["Period Start"]).unique()}
    assert _clean(today, data, pinned=pinned, fetch=unasked) is None
    assert "2024-08: today's run holds no book of it to compare with the one formed then; not compared" in \
        capsys.readouterr().out


def test_a_renamed_stock_is_one_name_when_the_books_are_compared():
    aliases = {"SHUKRAPHAR": {"new_symbol": "SHUKRAMED"}}
    today, then = {"SHUKRAMED": 0.05, "AAA": 0.05}, {"SHUKRAPHAR": 0.05, "AAA": 0.05}
    assert fb.book_moves(today, then) == ["SHUKRAMED in", "SHUKRAPHAR out"]
    assert fb.book_moves(today, then, aliases=aliases) == []
    assert fb.book_moves({"SHUKRAMED": 0.06}, then, aliases=aliases) == \
        ["AAA out", "SHUKRAMED 5.0000% -> 6.0000%"]


def test_the_freeze_job_compares_the_new_book_when_nothing_drifts(monkeypatch, tmp_path, capsys):
    mod = _updater()
    asked = []

    def gate(result, pinned, added, **kw):
        asked.append((added, kw))
        return "2026-02: the 2026-02 book moved since 2026-01's freeze formed it (BBB in, AAA out)"

    monkeypatch.setattr(mod, "_books_formed_then", gate)
    monkeypatch.setattr(sys.modules[__name__], "_updater", lambda: mod)
    code, _seen, after = _freeze(monkeypatch, tmp_path, {}, BOOKS, membership={"aliases": {"OLD": {"new_symbol": "NEW"}}})
    assert code == 1 and "2026-02" not in after["months"]
    added, kw = asked[0]
    assert added == ["2026-02"] and kw["strict"] is False and "2026-01" in kw["prior"]
    assert kw["aliases"] == {"OLD": {"new_symbol": "NEW"}} and kw["system"] == "750"
    assert ("✗ refusing to freeze 2026-02: the new book is not the one formed at the time (2026-02: the 2026-02 "
            "book moved since 2026-01's freeze formed it (BBB in, AAA out))") in capsys.readouterr().out
    # A rebuild compares nothing.
    asked.clear()
    _freeze(monkeypatch, tmp_path, {}, BOOKS, "--force", "--dry-run")
    assert asked == []


def test_a_stored_period_is_not_compared_again(formed, capsys):
    """Only the books not stored are compared: a stored one is held as stored, so it is the record's already."""
    today, _then, data = formed
    august = {"2024-07-31": {}}  # the fill of the August book, stored: August holds no other book
    assert _clean(today, data, pinned=august) is None
    assert capsys.readouterr().out == ("→ 2024-08: today's run holds no book of it to compare with the one formed "
                                       "then; not compared\n")


# ── the gate's weight tolerance (owner, 18 Dec 2026: "0.01 pp") ─────────────────────────────────────────
# Screener restates a split or bonus as its own two-decimal prices, and a held name keeps its drifted weight, so a
# restatement moves every weight of a book by rounding alone (a 1:1 bonus restated on CUPID: 1.27e-6, launch check
# of 18 Dec 2026). Within 0.01 pp the book is the one formed then, and the log says by how much; beyond it, or a
# name in or out, the freeze stops.
def test_a_rounding_move_passes_the_gate_and_a_real_move_stops_it(formed, capsys):
    assert fb.GATE_WEIGHT_TOL == 1e-4
    rounded = {"ATHERENERG": 0.050343, "B": 0.05}, {"ATHERENERG": 0.0503443, "B": 0.05}
    assert fb.book_moves(*rounded, tol=fb.GATE_WEIGHT_TOL) == []
    assert fb.book_moves(*rounded) == ["ATHERENERG 5.0344% -> 5.0343%"]  # the old tolerance refused it
    assert fb.largest_weight_gap(*rounded) == pytest.approx(1.3e-6)
    assert fb.book_moves({"A": 0.0502, "B": 0.05}, {"A": 0.05, "B": 0.05}, tol=fb.GATE_WEIGHT_TOL) == \
        ["A 5.0000% -> 5.0200%"]
    assert fb.book_moves({"A": 0.05, "C": 0.05}, {"A": 0.05, "B": 0.05}, tol=fb.GATE_WEIGHT_TOL) == ["C in", "B out"]
    assert fb.largest_weight_gap({"A": 0.05}, {"B": 0.05}) == 0.0

    today, _then, data = formed
    tb = today["tradebook"].copy()
    row = tb.index[(pd.to_datetime(tb["Period Start"]) == "2024-07-31") & tb["Action"].str.contains("BUY|HOLD")][0]
    capsys.readouterr()
    nudged = tb.copy()
    nudged.loc[row, "Weight %"] += 0.0001  # a ten-thousandth of a percentage point: a restatement's rounding
    assert _clean(dict(today, tradebook=nudged), data) is None
    out = capsys.readouterr().out
    assert "→ 2024-08: the 2024-08 book is the one 2024-07's freeze formed (" in out
    assert "names; weights within 0.01 pp, the largest difference 0.000100 pp)" in out
    moved = tb.copy()
    moved.loc[row, "Weight %"] += 0.02  # two hundredths of a percentage point: past the tolerance
    assert "2024-08: the 2024-08 book moved since 2024-07's freeze formed it (" in _clean(dict(today, tradebook=moved), data)
    # The book unmoved reads as before, with no difference to report.
    assert _clean(today, data) is None
    assert "weights within" not in capsys.readouterr().out
