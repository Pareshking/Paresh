"""Each month's book with the rank and gates it was struck on, at its start and its end."""
from __future__ import annotations

import numpy as np
import pandas as pd

import src.engine.pipeline  # noqa: F401  (pipeline first: it and momentum import each other)
from src.engine.rank_history import month_books, snapshots

IDX = pd.bdate_range("2024-10-01", "2026-03-31")


def _prices():
    """The same prices on every call: a module-level generator gave each test a different draw
    depending on which tests ran first (-k, xdist, order; S264 T03-012)."""
    rng = np.random.default_rng(3)
    n, cols = len(IDX), [f"S{c}" for c in "ABCDEFGH"]
    drift = np.linspace(0.0012, 0.0002, len(cols))          # SA strongest, SH weakest
    r = rng.normal(0, 0.004, (n, len(cols))) + drift
    return pd.DataFrame(100 * np.exp(np.cumsum(r, axis=0)), index=IDX, columns=cols)


def test_ranks_run_one_to_n_among_qualifiers_and_nan_for_the_rest():
    p = _prices()
    s = snapshots(p, [IDX[-1]])
    q = s[s["qualifies"]]
    assert sorted(q["rank"]) == list(range(1, len(q) + 1))
    assert s.loc[~s["qualifies"], "rank"].isna().all()
    assert (q.sort_values("rank")["score"].diff().dropna() <= 1e-12).all()


def test_a_snapshot_reads_nothing_after_its_date():
    p = _prices()
    d = IDX[330]
    a = snapshots(p, [d])
    b = snapshots(p.iloc[:331], [d])
    pd.testing.assert_frame_equal(a.reset_index(drop=True), b.reset_index(drop=True))


def test_a_month_book_carries_start_and_end_ranks_and_the_next_decision():
    p = _prices()
    fills = [IDX[IDX.get_loc(pd.Timestamp("2026-01-30")) + 1], IDX[IDX.get_loc(pd.Timestamp("2026-02-27")) + 1]]
    tb = pd.DataFrame([
        {"Period Start": fills[0], "Action": "🟢 BUY (Entry)", "Symbol": "SA", "Weight %": 50.0,
         "Reason / Signal": "New Momentum Leader (Rank #1)"},
        {"Period Start": fills[0], "Action": "🟢 BUY (Entry)", "Symbol": "SB", "Weight %": 50.0,
         "Reason / Signal": "New Momentum Leader (Rank #2)"},
        {"Period Start": fills[1], "Action": "⚪ HOLD (Retained)", "Symbol": "SA", "Weight %": 50.0,
         "Reason / Signal": "Buffer Zone Retention (Rank #1)"},
        {"Period Start": fills[1], "Action": "🔴 SELL (Exit)", "Symbol": "SB", "Weight %": 0.0,
         "Reason / Signal": "Trend Breakdown (< 50 EMA)"},
    ])
    books = month_books(p, tb)
    jan = books["2026-02"]
    assert jan.attrs["start"] == "2026-01-30" and jan.attrs["end"] == "2026-02-27"
    row = jan.set_index("Symbol")
    assert row.loc["SA", "Next rebalance"] == "Held on" and row.loc["SB", "Next rebalance"] == "Sold"
    assert row.loc["SB", "Why"].startswith("Trend Breakdown")
    s = snapshots(p, [pd.Timestamp("2026-01-30")]).set_index("symbol")
    assert row.loc["SA", "Rank at start"] == s.loc["SA", "rank"]
    # the month in progress ends at the latest session
    assert books["2026-03"].attrs["in_progress"] and books["2026-03"].attrs["end"] == str(IDX[-1].date())


def test_the_month_in_progress_is_added_before_the_books_are_built():
    """Else the last completed month reads 'held to date' with no new book beside it."""
    from pathlib import Path
    src = (Path(__file__).resolve().parents[1] / "src" / "engine" / "model_record.py").read_text()
    live, books = src.index("result = with_live_month(result)"), src.index('result["month_books"]')
    assert live < books


def test_a_month_ends_on_the_signal_date_of_the_next_book():
    p = _prices()
    sigs = [pd.Timestamp(x) for x in ("2025-12-31", "2026-01-30", "2026-02-27")]
    fills = [IDX[IDX.get_loc(d) + 1] for d in sigs]                      # Jan 2, Feb 2, Mar 2
    p = p.loc[:fills[-1]]                                                # the last book is filled on the final session
    rows = [{"Period Start": f, "Action": "🟢 BUY (Entry)", "Symbol": "SA", "Weight %": 100.0,
             "Reason / Signal": "x"} for f in fills]
    books = month_books(p, pd.DataFrame(rows))
    assert books["2026-02"].attrs["end"] == "2026-02-27" and not books["2026-02"].attrs["in_progress"]
    assert books["2026-02"]["Next rebalance"].iloc[0] in {"Held on", "Sold"}
    assert books["2026-03"].attrs["start"] == "2026-02-27" and books["2026-03"].attrs["in_progress"]
    assert books["2026-03"].attrs["end"] == str(fills[-1].date())


def test_ranks_are_scored_among_that_days_index_members_only():
    """Owner, 7 Nov 2026: every rank comes from the Screener, which scores its
    750 members. A stock outside the index must not move the members' scores."""
    import numpy as np
    import pandas as pd
    from src.engine import rank_history as rh

    idx = pd.bdate_range("2025-01-01", periods=320)
    rng = np.random.default_rng(1)
    cols = [f"M{i}" for i in range(12)] + ["GONE"]
    px = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0.001, 0.02, (len(idx), len(cols))), axis=0)),
                      index=idx, columns=cols)
    px["GONE"] = 100 * np.exp(np.linspace(0, 3, len(idx)))   # a runaway former member
    day = idx[-1]

    members = {"baseline": {"date": "2024-01-01", "symbols": cols[:-1]}, "changes": []}
    with_gone = rh.snapshots(px, [day])
    only = rh.snapshots(px, [day], membership=members)
    alone = rh.snapshots(px[cols[:-1]], [day])
    a = only.set_index("symbol")["score"].dropna()
    b = alone.set_index("symbol")["score"]
    assert np.allclose(a.reindex(b.index), b)
    assert pd.isna(only.set_index("symbol").at["GONE", "score"])
    assert not np.allclose(with_gone.set_index("symbol")["score"].reindex(b.index), b)


def _late_listing_frame():
    """One long history and one name with 12 prints, as BAGMANE had on 5 Nov."""
    import numpy as np
    import pandas as pd

    days = pd.bdate_range("2026-06-01", periods=160)
    old = pd.Series(np.linspace(100, 160, len(days)), index=days)
    new = pd.Series(np.nan, index=days)
    new.iloc[-12:] = np.linspace(50, 60, 12)          # rising, so it beats its own EMA
    return pd.DataFrame({"OLD": old, "NEW": new})


def test_the_ema_warm_up_is_the_screener_s_and_only_from_its_date():
    """One gate, from one date (owner, 10 Nov 2026: 30 prints, forward-dated).

    The screener will not quote a 50-day EMA until a name has 30 prints; the
    backtester and rank_history required none, so a 10-print name passed
    "above its 50-day EMA" in the replay and failed it on the Screener
    (BAGMANE, BIRET, ICICILIFE on 5 Nov 2026). The record to date must not
    move, so the warm-up applies only to signals on or after its date.
    """
    import pandas as pd

    from src.engine import backtester as bt

    px = _late_listing_frame()
    rows = bt._warmup_cutoff_rows(px, bt.EMA_MIN_PRINTS)
    assert rows[0] == bt.EMA_MIN_PRINTS - 1, "a full history is warm at its 30th print"
    assert rows[1] == len(px), "12 prints is never warm, so the gate cannot pass"

    ema = px.ewm(span=50).mean()
    last = len(px) - 1
    warmed = ema.iloc[last].where(rows <= last)
    assert pd.notna(warmed["OLD"]) and pd.isna(warmed["NEW"])

    # And the date gate: before it, nothing is masked at all.
    before = ema.iloc[last]
    assert pd.notna(before["NEW"]), "the old rule still quotes an EMA from 12 prints"


def _signal_of(book_month: str) -> pd.Timestamp | None:
    """The session whose close signalled `book_month`'s book, by the engine's own rule
    (rebalance_calendar.signal_day: the last NSE session of the month before up to the
    December 2026 book, the second-last from January 2027). None where NSE's holiday
    list does not cover that year."""
    from src.engine import rebalance_calendar as rc

    return rc.signal_day(pd.Period(book_month, freq="M") - 1, pd.DatetimeIndex([]))


def _warm_up_reaches_back(ledger: dict, cfg: dict, warm_from: str) -> list[str]:
    """Frozen months where the EMA warm-up and the record disagree; [] when none do.

    The engine applies the warm-up at signals on or after `warm_from`. A month is
    struck with it exactly when its own signal is on or after that date, and the
    ledger stores, per month, the fingerprint of the configuration it was frozen
    under (config_fingerprint_for_month), which leaves out a rule whose date is
    after the month's start. So for every frozen month: the engine's gate at its
    signal and its configuration must agree on the rule, and its stored fingerprint
    must be that configuration's. The ledger holds no signal date; the signal is
    placed by the same calendar rule the engine uses, and only a month whose signal
    could fall either side of `warm_from` needs the exact session.
    """
    from src.engine.track_record import config_fingerprint_for_month, config_for_month

    cutoff = pd.Timestamp(warm_from).normalize()
    out = []
    for key, entry in sorted(ledger.get("months", {}).items()):
        before = pd.Period(key, freq="M") - 1            # the month whose close signals this book
        signal = _signal_of(key)
        if signal is not None:
            governed, when = pd.Timestamp(signal).normalize() >= cutoff, f"signalled {signal.date()}"
        elif cutoff > before.end_time:
            governed, when = False, f"signalled in {before}"
        elif cutoff <= before.start_time:
            governed, when = True, f"signalled in {before}"
        else:
            out.append(f"{key}: NSE's calendar does not place its signal, and {cutoff.date()} falls in {before}")
            continue
        listed = "ema_warmup_from" in config_for_month(cfg, key)
        if governed != listed:
            out.append(f"{key} ({when}): the engine {'applies' if governed else 'leaves out'} the "
                       f"warm-up, the month's configuration {'includes' if listed else 'leaves it out'}")
        expected = config_fingerprint_for_month(cfg, key)
        if entry.get("config") != expected:
            out.append(f"{key} ({when}): frozen under {entry.get('config')}, today's code says {expected}")
    return out


def _live_ledger() -> dict:
    import json
    import pathlib

    return json.loads((pathlib.Path(__file__).resolve().parents[1]
                       / "data" / "track_record.json").read_text(encoding="utf-8"))


def test_no_frozen_month_is_replayed_under_a_warm_up_it_was_not_struck_with():
    """The guarantee that the record to date cannot change: the warm-up reaches only
    months signalled on or after its date, and those were frozen with it. Months
    signalled before it (2026-01 to 2026-11, the November book at the 30 Oct close)
    are replayed without it, as they were struck.

    It compared each month's FIRST DAY with the date (S264 T03-011), so the 2026-12
    book, signalled at the 30 Nov close and frozen with the rule on 1 Jan 2027,
    would have turned every PR red with nothing wrong."""
    from src.engine import backtester as bt
    from src.engine.track_record import TRACK_RECORD_CONFIG as cfg

    assert cfg["ema_warmup_from"] == bt.EMA_WARMUP_FROM     # the record's runs and the Screener's, one date
    ledger = _live_ledger()
    assert ledger["months"]
    assert _warm_up_reaches_back(ledger, cfg, bt.EMA_WARMUP_FROM) == []


def _with_month(tmp_path, ledger: dict, key: str, config: str) -> dict:
    """A tmp copy of the ledger with `key` frozen under `config` (data/ is not touched)."""
    import json

    out = json.loads(json.dumps(ledger))
    last = out["months"][max(out["months"])]
    out["months"][key] = {**last, "config": config, "origin": "recorded"}
    path = tmp_path / "track_record.json"
    path.write_text(json.dumps(out), encoding="utf-8")
    return json.loads(path.read_text(encoding="utf-8"))


def test_a_book_signalled_on_the_warm_up_date_and_frozen_with_it_passes(tmp_path):
    from src.engine import backtester as bt
    from src.engine.track_record import TRACK_RECORD_CONFIG as cfg
    from src.engine.track_record import config_fingerprint_for_month

    cutoff = pd.Timestamp(bt.EMA_WARMUP_FROM)
    assert _signal_of("2026-12") == cutoff                     # the 30 Nov close, on the date itself
    assert pd.Period("2026-12", freq="M").start_time > cutoff  # what the old check compared, and failed on
    ledger = _with_month(tmp_path, _live_ledger(), "2026-12", config_fingerprint_for_month(cfg, "2026-12"))
    ledger = _with_month(tmp_path, ledger, "2027-01", config_fingerprint_for_month(cfg, "2027-01"))
    assert _warm_up_reaches_back(ledger, cfg, bt.EMA_WARMUP_FROM) == []


def test_the_guard_still_catches_the_warm_up_reaching_a_frozen_month(tmp_path):
    from src.engine import backtester as bt
    from src.engine.track_record import TRACK_RECORD_CONFIG as cfg
    from src.engine.track_record import config_fingerprint_for_month

    live = _live_ledger()
    # The engine's date moved back onto the November book (signalled 30 Oct 2026).
    got = _warm_up_reaches_back(live, cfg, "2026-10-30")
    assert any(m.startswith("2026-11 (signalled 2026-10-30): the engine applies") for m in got), got
    # The record's date moved with it: November's fingerprint is no longer the one it was frozen under.
    moved = {**cfg, "ema_warmup_from": "2026-10-30"}
    got = _warm_up_reaches_back(live, moved, "2026-10-30")
    assert any(m.startswith("2026-11 (signalled 2026-10-30): frozen under") for m in got), got
    # A December book frozen without the rule, though its signal is on the date.
    old = config_fingerprint_for_month(cfg, "2026-11")
    got = _warm_up_reaches_back(_with_month(tmp_path, live, "2026-12", old), cfg, bt.EMA_WARMUP_FROM)
    assert got == [f"2026-12 (signalled 2026-11-30): frozen under {old}, today's code says "
                   f"{config_fingerprint_for_month(cfg, '2026-12')}"]
