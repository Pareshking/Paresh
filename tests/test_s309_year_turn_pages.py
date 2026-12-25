"""S309 PR 4: the pages at the year turn (audit of 23 Dec 2026, L6 and the items with it)."""
from __future__ import annotations

import pathlib

import pandas as pd
import pytest

from src.engine import backtester as bt
from src.engine import model_record as mr
from src.engine import rebalance_calendar as rc
from tests._synthetic import index_walk, walk

# 29 Jan 2027 is the month's last session: 31 Dec's fill (January's book) and today's (February's) are both pending.
LAST_SESSION = "2027-01-29"
LATER = "2027-03-15"


@pytest.fixture
def frames(monkeypatch):
    monkeypatch.setattr(rc.nse_calendar, "covers", lambda year: True)
    days = pd.bdate_range("2025-06-02", LATER)
    days = days[days != pd.Timestamp("2026-12-25")]
    px = walk(len(days), 30, 42, index=days, drift=0.0005)
    bench = index_walk(days, 1042, drift=0.0002, vol=0.01, level=1000)
    return px, bench


def _run(px, bench, end, tag):
    return bt.run_backtest(
        f"s309_l6_{tag}_{end}", px.loc[:end], _benchmark_close=bench.loc[:end], top_n=8, rebal_freq=21,
        ema_period=20, high_pct=0.0, cost_bps=30.0, buffer_n=12, stateful_history=True,
        history_start=pd.Timestamp("2026-01-01"), backtest_months=24,
        hold_cap=0.15, hold_cap_from="2026-01-01", buy_size=0.05, weight_reset_months=(3, 9))


def _trades(tb, start):
    rows = tb[pd.to_datetime(tb["Period Start"]) == pd.Timestamp(start)]
    return sorted(zip(rows["Action"], rows["Symbol"]))


def test_l6_both_pending_fills_reach_the_trade_history_on_a_month_s_last_session(frames):
    px, bench = frames
    now = _run(px, bench, LAST_SESSION, "now")
    assert [f["fill_date"] for f in now["pending_changes"]] == [pd.Timestamp("2026-12-31"),
                                                                pd.Timestamp(LAST_SESSION)]
    shown = mr.with_live_month(dict(now))["tradebook"]
    struck = _run(px, bench, LATER, "later")["tradebook"]
    # January's book, filled at the 31 Dec close: it was missing from the history on 29 Jan (U02-02).
    assert _trades(shown, "2026-12-31") and _trades(shown, "2026-12-31") == _trades(struck, "2026-12-31")
    assert _trades(shown, LAST_SESSION) == _trades(struck, LAST_SESSION)
    periods = set(shown.loc[pd.to_datetime(shown["Period Start"]) == pd.Timestamp("2026-12-31"), "Period"])
    assert periods == {"31 Dec 2026 → 29 Jan 2027"}
    closed = mr.with_live_month(dict(now))["closed_trades"]
    sold_31 = {s for a, s in _trades(struck, "2026-12-31") if "SELL" in a.upper() or "SOLD" in a.upper()}
    assert sold_31 <= set(closed.loc[closed["Exit Date"] == "31 Dec 2026", "Symbol"])


def test_l6_a_single_pending_fill_reads_as_before(frames):
    px, bench = frames
    mid = _run(px, bench, "2027-01-15", "mid")
    assert len(mid["pending_changes"]) == 1
    without = dict(mid)
    without.pop("pending_changes")
    a = mr.with_live_month(dict(mid))["tradebook"].reset_index(drop=True)
    b = mr.with_live_month(without)["tradebook"].reset_index(drop=True)
    pd.testing.assert_frame_equal(a, b)


def _exposure(*dates):
    return pd.DataFrame([(pd.Timestamp(d), "size", n, w) for d in dates
                         for n, w in (("Large", 50.0), ("Mid", 30.0), ("Small", 20.0), ("Micro", 0.0))],
                        columns=["date", "kind", "name", "weight"])


def test_l6_the_year_s_size_split_counts_january_s_book_bought_at_31_dec():
    from src.engine import portfolio_report as pr
    ex = _exposure("2026-12-01", "2026-12-31", "2027-01-28")
    year = pd.Timestamp("2026-12-31")
    assert sorted(set(pr.books_since(ex, year)["date"])) == [pd.Timestamp("2026-12-31"), pd.Timestamp("2027-01-28")]
    # The old rule's first-session fill is still this year's book, the December one is not.
    old = _exposure("2025-12-01", "2026-01-01", "2026-02-02")
    assert sorted(set(pr.books_since(old, pd.Timestamp("2025-12-31"))["date"])) == [
        pd.Timestamp("2026-01-01"), pd.Timestamp("2026-02-02")]


def test_l6_a_book_filled_on_the_year_s_first_day_is_held_from_that_close():
    from src.engine import portfolio_report as pr
    days = pd.bdate_range("2026-12-28", "2027-01-15")
    up = pd.Series(range(100, 100 + len(days)), index=days, dtype=float)
    up.loc["2026-12-31"] = 200.0          # 30 Dec to 31 Dec: +96%, not this year's
    idx = {n: up for n in ("Large", "Mid", "Small", "Micro")}
    ex = _exposure("2026-12-31")
    with_start = pr.size_mix(ex, idx, pd.Timestamp("2027-01-15"), start=pd.Timestamp("2026-12-31"))
    assert with_start == pytest.approx(pr.ret(up, pd.Timestamp("2026-12-31"), pd.Timestamp("2027-01-15")))
    assert pr.size_mix(ex, idx, pd.Timestamp("2027-01-15")) != pytest.approx(with_start)


def test_l9_a_record_that_ends_with_december_buys_no_january_book_at_the_31_dec_close(frames):
    px, bench = frames
    kw = dict(_benchmark_close=bench.loc[:"2026-12-31"], top_n=8, rebal_freq=21, ema_period=20, high_pct=0.0,
              cost_bps=30.0, buffer_n=12, stateful_history=True, history_start=pd.Timestamp("2026-01-01"),
              backtest_months=24, hold_cap=0.15, hold_cap_from="2026-01-01", buy_size=0.05,
              weight_reset_months=(3, 9))
    runs = bt.run_backtest("s309_l9_runs", px.loc[:"2026-12-31"], **kw)
    ends = bt.run_backtest("s309_l9_ends", px.loc[:"2026-12-31"], last_book="2026-12", **kw)
    assert [f["fill_date"] for f in runs["pending_changes"]][-1] == pd.Timestamp("2026-12-31")
    assert [f["fill_date"] for f in ends["pending_changes"]] == [pd.Timestamp("2026-12-01")]
    assert ends["live_meta"]["fill_date"] == pd.Timestamp("2026-12-01")
    held = set(ends["live_book"]["Symbol"])
    dec = set(runs["pending_changes"][0]["changes"].query("Action != '🔴 SOLD'")["Symbol"])
    assert held == dec, "Combined holds December's book to the 31 Dec close"


def test_l9_actions_says_the_record_ends_on_its_own_last_day():
    from src.ui.views import actions_page as ap
    p = ap.Plan.__new__(ap.Plan)
    p.check, p.record_last = pd.Timestamp("2027-01-28"), pd.Timestamp("2026-12-31")
    assert ap.record_end(p) == pd.Timestamp("2026-12-31")
    p.check = pd.Timestamp("2026-12-30")
    assert ap.record_end(p) == pd.Timestamp("2026-12-31")
    p.record_last = None
    assert ap.record_end(p) == pd.Timestamp("2026-12-31")
    assert ap._record_last("combined") == pd.Timestamp("2026-12-31") and ap._record_last("750") is None


def test_l6_each_book_is_kept_and_labelled_by_its_own_month(frames):
    px, bench = frames
    from src.engine import rank_history
    run = mr.with_live_month(dict(_run(px, bench, LAST_SESSION, "books")))
    books = rank_history.month_books(px.loc[:LAST_SESSION], run["tradebook"])
    assert {"2026-12", "2027-01", "2027-02"} <= set(books), "January's book overwrote December's under 2026-12"
    assert books["2027-01"].attrs["start"] == "2026-12-30"           # signalled on 30 Dec, bought on 31 Dec
    src = (pathlib.Path(__file__).resolve().parents[1] / "src" / "ui" / "views" / "portfolio_page.py").read_text()
    assert src.count("MON[rc.fill_book(") == 2 and "MON[d.month - 1]" not in src and "MON[c.month - 1]" not in src


# ── S309 PR 4, second part: L4, L13, L14, F17, F23, F26, F27 (audit of 23 Dec 2026) ──────────────────────────────────

import html as _html  # noqa: E402
import re  # noqa: E402

from src.engine.actions import plan_rebalance  # noqa: E402
from src.engine.exit_watch import SELL, Rules, assess, qualified_ranks  # noqa: E402
from src.engine.momentum import CARRIED_MARK  # noqa: E402
from src.ui import formats  # noqa: E402
from src.ui import stock_lines as sl  # noqa: E402
from src.ui import watchlist_lines as wl  # noqa: E402

SIGNAL, FILL = pd.Timestamp("2026-12-30"), pd.Timestamp("2026-12-31")
OFF_WHY = "in the Nifty 1000, so off the Ultra Nano Cap from 1 Jan 2027"


def _text(s: str) -> str:
    return re.sub(r"\s+", " ", _html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def _row(sym, rank, gap="🟢", ema=True, near=True):
    return {"Symbol": sym, "Rank": rank, "Company Name": f"{sym} Limited", "% 50 EMA": 5.0, "% High": -2.0,
            "Above 50 EMA": ema, "Above 200 EMA": ema, "% 200 EMA": 5.0 if ema else -5.0, "Near 52W High": near, "CMP": 100.0, "Industry": f"I{rank}", "Short History": "No",
            "Data Gap": gap, "1M Return": 0.12, "12M Return": 0.8, "Rank (-3M)": 9}


def _carried_ranking() -> pd.DataFrame:
    """Six stocks passing both filters; the best ranked has no close on the signal session (⏸)."""
    return pd.DataFrame([_row("ABDL", 1, gap="🟢" + CARRIED_MARK)] + [_row(f"S{i}", i) for i in range(2, 7)])


class _Ctx:
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class _FakeSt:
    """Streamlit as no-ops: the pages' own words are what these tests read."""

    def __init__(self):
        self.session_state = {}

    def __getattr__(self, name):
        return lambda *a, **k: _Ctx()


def _held_back_frame(n_cols: int = 20, thin: int = 10) -> pd.DataFrame:
    """Closes to 30 Dec 2026 whose last row the ranking holds back: `thin` of `n_cols` stocks have no close in it
    (more than pipeline.MAX_CARRIED_SYMBOLS), so the ranked session is 29 Dec."""
    days = pd.bdate_range("2026-06-01", "2026-12-30")
    days = days[days != pd.Timestamp("2026-12-25")]
    px = walk(len(days), n_cols, 7, index=days)
    px.columns = [f"S{i}" for i in range(1, n_cols + 1)]
    px.iloc[-1, :thin] = float("nan")
    return px


# L4: a stock with no close on the signal session is neither bought nor kept, as in the record.

def test_l4_a_stock_with_no_close_has_no_qualified_place_and_the_plan_never_buys_it():
    rank_df = _carried_ranking()
    q = qualified_ranks(rank_df)
    assert "ABDL" not in q.index and q["S2"] == 1, "the ⏸ stock took the first qualified place"
    plan = plan_rebalance(rank_df, [], top_n=2, buffer_n=3, stock_cap=1.0, sector_cap=1.0)
    assert plan.buys == ["S2", "S3"] and "ABDL" not in plan.next_in_line


def test_l4_a_held_stock_with_no_close_is_sold_with_its_reason():
    rank_df = _carried_ranking()
    plan = plan_rebalance(rank_df, ["ABDL", "S4"], top_n=2, buffer_n=3, stock_cap=1.0, sector_cap=1.0)
    assert plan.sells == ["ABDL"] and plan.holds == ["S4"]
    a = assess(rank_df, ["ABDL", "S4"], Rules(buffer_n=3), day=SIGNAL).set_index("Symbol")
    assert a.loc["ABDL", "status"] == SELL
    assert a.loc["ABDL", "why"] == "without a close on 30 Dec, so the record cannot hold it"
    assert a.loc["S4", "status"] != SELL


def test_l4_the_plan_strikes_the_record_s_book_when_the_best_stock_has_no_signal_close():
    """The record (backtester) and the live ranking (pipeline) on one frame: S0, the strongest and held, has no close
    on the 30 Dec signal session. The record sells it at the 31 Dec fill; the plan from the live ranking, where S0 is
    ranked 1st on its last print (⏸), must strike the same book (U01-02, E7)."""
    import numpy as np
    from src.engine.pipeline import build_engine, rank_with_weights
    days = pd.bdate_range("2025-06-02", "2026-12-31")
    days = days[days != pd.Timestamp("2026-12-25")]
    syms = [f"S{i}" for i in range(12)]
    drift = np.full(12, 0.0002)
    drift[0] = 0.004
    rng = np.random.default_rng(3)
    px = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(drift, 0.01, (len(days), 12)), axis=0)), index=days,
                      columns=syms)
    px.loc[SIGNAL, "S0"] = float("nan")
    bench = index_walk(days, 1042, drift=0.0002, vol=0.01, level=1000)
    rec = bt.run_backtest("s309_l4_record", px, _benchmark_close=bench, top_n=3, rebal_freq=21, ema_period=50,
                          high_pct=0.8, cost_bps=30.0, buffer_n=5, stateful_history=True,
                          history_start=pd.Timestamp("2026-01-01"), backtest_months=24)
    pend = rec["pending_changes"][-1]
    assert pend["fill_date"] == FILL
    prior = sorted(pend["changes"].loc[pend["changes"]["Action"] != "🟢 BOUGHT", "Symbol"])
    assert "S0" in prior and "S0" not in set(rec["live_book"]["Symbol"]), "the record kept a stock with no close"
    live = px.loc[:SIGNAL]
    info = pd.DataFrame({"Symbol": syms, "Company Name": syms, "Industry": [f"I{i}" for i in range(12)],
                         "Indices": ["N50"] * 12})
    caps = pd.Series({s: 1e11 for s in syms})
    vol = pd.DataFrame(1e6, index=live.index, columns=syms)
    _, rank_df = rank_with_weights(build_engine(live, live, live, live, vol, info, caps), [0.2] * 5, info, caps, live)
    assert CARRIED_MARK in rank_df.set_index("Symbol").loc["S0", "Data Gap"]
    plan = plan_rebalance(rank_df, prior, top_n=3, buffer_n=5, stock_cap=1.0, sector_cap=1.0)
    assert sorted(plan.holds + plan.buys) == sorted(rec["live_book"]["Symbol"]) and "S0" in plan.sells


def test_l4_the_stock_page_and_the_watchlist_say_why_a_stock_with_no_close_is_out():
    rank_df = _carried_ranking()
    row = rank_df.iloc[0]
    uni = sl.universe("750", len(rank_df))
    a, b, c = sl.rank_heading(row, uni, None, 5, wl.lines(), as_of=SIGNAL)
    assert a + b + c == "1st of 750, but it has no close on 30 Dec, so it is not among the 5 the book picks from."
    tiles = sl.tiles(row, uni, None, 5, SIGNAL, wl.lines(), None, old=pd.Timestamp("2026-12-24"))
    assert tiles[0].label == "Last close, 24 Dec" and (tiles[2].value, tiles[2].sub) == ("Out", "no close on 30 Dec")
    # F27 (U10-03): the head named the ranking's day as the date of a close it does not have.
    lede = sl.lede(row, SIGNAL, None, old=pd.Timestamp("2026-12-24"))
    assert lede.startswith("₹100 at its 24 Dec 2026 close; it has no close on 30 Dec 2026.")
    assert "at the 30 Dec 2026 close" not in lede
    assert wl.place_note(None, False, True, True, wl.lines(), no_close=True) == "has no close on the day ranked"
    view = rank_df.assign(**{"Qualified Rank": rank_df["Symbol"].map(qualified_ranks(rank_df)), "Held": False})
    table, _ = wl.grouped(view, None, wl.lines())
    assert table.set_index("Symbol").loc["ABDL", "Place Note"] == "has no close on the day ranked"


# L13: the pages date their figures by the ranking's session, not the frame's last row.

def test_l13_the_cut_keeps_the_frame_itself_when_nothing_is_held_back():
    px = _held_back_frame()
    assert formats.session_of(px) == pd.Timestamp("2026-12-29")
    cut = formats.to_session(px, formats.session_of(px))
    assert cut.index[-1] == pd.Timestamp("2026-12-29")
    assert formats.to_session(cut, formats.session_of(cut)) is cut, "a frame with nothing held back was copied"
    assert formats.to_session(None, SIGNAL) is None


def test_l13_the_screener_lede_names_the_ranked_session():
    from src.ui.views import ranking_view as rv
    px = _held_back_frame()
    lede = rv.screener_lede(pd.DataFrame({"Symbol": px.columns, "Rank": range(1, 21)}), px, "20")
    assert "ranked by momentum at the 29 Dec close." in lede, lede


def test_l13_the_watchlist_plan_is_dated_as_actions_dates_it(monkeypatch):
    import src.ui.canonical_book as cb
    import src.ui.model_plan as mp
    from src.engine.actions import Plan
    px = _held_back_frame()
    seen = []
    monkeypatch.setattr(cb, "current_book", lambda *a, **k: (pd.DataFrame({"Symbol": ["S1"]}), {}))

    def plan(book, record, rank_df, prices, bench, system, check):
        seen.append(check)
        return Plan(sells=[], buys=["S2"], holds=["S1"], next_in_line=[])
    monkeypatch.setattr(mp, "model_plan", plan)
    got = wl.book_plan(pd.DataFrame({"Symbol": ["S1", "S2"]}), px, None, "750")
    assert got.as_of == pd.Timestamp("2026-12-29") and seen == [SIGNAL]
    assert not wl.is_checked(got)
    sentence = wl.plan_sentence(pd.DataFrame({"Symbol": ["S2"]}), got)
    assert sentence == "If today's prices hold, the model book would buy S2 at the 30 Dec check.", sentence


def test_l13_market_reads_no_session_the_ranking_holds_back(monkeypatch):
    from src.loaders import price_loader
    from src.ui.views import market_view as mv
    px = _held_back_frame()
    got = {}

    class Stop(Exception):
        pass

    def questions(rank_df, prices, *a, **k):
        got["prices"] = prices
        raise Stop
    monkeypatch.setattr(mv, "render_market_page_questions", questions)
    monkeypatch.setattr(price_loader, "fetch_benchmark_history", lambda **k: pd.Series(dtype=float))
    monkeypatch.setattr(mv, "market_close", lambda earlier: (None, "Nifty Total Market"))
    monkeypatch.setattr(mv, "size_closes", lambda: {})
    with pytest.raises(Stop):
        mv.render_market_view(pd.DataFrame({"Symbol": px.columns}), px, history_prices=px.copy(), system="750")
    assert got["prices"].index[-1] == pd.Timestamp("2026-12-29")


def _render_stock(monkeypatch, symbol, rank_df, px, book=(), system="750", market=None):
    """The stock page drawn with Streamlit and the slow reads stubbed; returns the page's HTML."""
    from src.ui.views import stock_view as sv
    from src.ui import daily_history
    out = []
    monkeypatch.setattr(sv, "st", _FakeSt())
    monkeypatch.setattr(sv, "emit", lambda parts: out.extend(p for p in parts if isinstance(p, str)))
    monkeypatch.setattr(sv, "_render_actions", lambda *a, **k: None)
    monkeypatch.setattr(sv, "_market", lambda: market)
    monkeypatch.setattr(sv, "_calendar", lambda *a, **k: ([], None))
    monkeypatch.setattr(sv, "_holding", lambda *a, **k: None)
    import src.ui.stock_chart as sc
    monkeypatch.setattr(sc, "render_price_chart", lambda *a, **k: None)
    monkeypatch.setattr(sv, "render_data_quality_footer", lambda **k: None)
    monkeypatch.setattr(sv, "_nse_action_list", lambda: (None, None))
    monkeypatch.setattr(daily_history, "stock_close", lambda sym, frame: frame[sym].dropna())
    import src.engine.earnings_review as er
    monkeypatch.setattr(er, "company", lambda sym: None)
    monkeypatch.setattr(sv, "results_html", lambda *a, **k: [])
    sv.render_stock_view(symbol, rank_df, px, book_symbols=book, history_prices=px, system=system)
    return "".join(out)


def test_l13_the_stock_page_s_returns_end_on_the_ranked_session(monkeypatch):
    px = _held_back_frame()
    rank_df = pd.DataFrame([_row(s, i + 1) for i, s in enumerate(px.columns)])
    seen = {}
    real = sl.windows

    def windows(row, rank_df, index, market):
        seen["end"] = index[-1]
        return real(row, rank_df, index, market)
    monkeypatch.setattr(sl, "windows", windows)
    doc = _render_stock(monkeypatch, "S15", rank_df, px)
    assert seen["end"] == pd.Timestamp("2026-12-29")
    assert "Data to 29 Dec 2026" in _text(doc)


# L14: a holding off the list its next book is ranked on is sold at the fill, on the Watchlist and the stock page.

def _off_plan(checked=True, **kw):
    as_of = SIGNAL if checked else pd.Timestamp("2026-12-23")
    base = dict(sells=["OFF"], buys=[], holds=["S2"], next_in_line=[], book=["OFF", "S2"], off_list={"OFF": OFF_WHY})
    base.update(kw)
    return wl.BookPlan(as_of, SIGNAL, FILL, **base)


def test_l14_the_watchlist_says_a_holding_off_the_list_is_sold_at_the_fill():
    ranked = pd.DataFrame({"Symbol": ["S2"], "Qualified Rank": [3]})       # OFF is not in the January list's ranking
    plan, ln = _off_plan(), wl.lines()
    title = _text(wl.title(ranked, 2, plan, ln, listed=["OFF", "S2"]))
    assert title.endswith("The book holds 2 of them; 1 is sold at the 31 Dec fill."), title
    assert wl.plan_sentence(ranked, plan, listed=["OFF", "S2"]) == (
        f"The model book sells OFF at the 31 Dec fill, ranked at the 30 Dec close. OFF is {OFF_WHY}.")
    assert wl.held_words("OFF", plan) == f"The model book holds it and sells it at the 31 Dec fill: it is {OFF_WHY}."
    before = _off_plan(checked=False)
    assert wl.held_words("OFF", before) == (
        f"The model book holds it and would sell it at the 30 Dec check: it is {OFF_WHY}.")
    assert "would sell OFF at the 30 Dec check" in wl.plan_sentence(ranked, before, listed=["OFF", "S2"])
    assert wl.held_words("S9", plan) == ""


def test_l14_a_list_with_no_ranked_stock_still_asks_for_the_plan(monkeypatch):
    from src.ui.views import watchlist_view as wv
    out, calls = [], []
    plan = _off_plan(book=["OFF"], holds=[])
    monkeypatch.setattr(wv, "st", _FakeSt())
    monkeypatch.setattr(wv.watchlist_store, "symbols", lambda: ["OFF"])
    monkeypatch.setattr(wv, "emit", lambda parts: out.extend(p for p in parts if p))
    monkeypatch.setattr(wv, "render_data_quality_footer", lambda **k: None)
    monkeypatch.setattr(wv, "nse_lists", lambda: (pd.DataFrame({"old": [], "new": [], "date": []}), set()))
    monkeypatch.setattr(wv, "_fill_section", lambda *a, **k: None)
    monkeypatch.setattr(wl, "book_plan", lambda *a, **k: calls.append(1) or plan)
    px = pd.DataFrame({"S1": [1.0, 1.0]}, index=pd.to_datetime(["2026-12-29", "2026-12-30"]))
    wv.render_watchlist_view(pd.DataFrame([_row("S1", 1)]), px, system_name="Ultra Nano Cap")
    doc = _text("".join(out))
    assert calls, "the plan was never asked for"
    assert "not available just now" not in doc
    assert "The model book sells OFF at the 31 Dec fill" in doc
    assert f"The model book holds it and sells it at the 31 Dec fill: it is {OFF_WHY}." in doc


def test_l14_the_stock_page_of_a_holding_off_the_list_says_it_is_sold(monkeypatch):
    from src.ui.views import stock_view as sv
    from src.ui.views import watchlist_view as wv
    px = _held_back_frame(thin=0)
    rank_df = pd.DataFrame([_row(s, i + 1) for i, s in enumerate(px.columns)])
    monkeypatch.setattr(wv, "nse_lists", lambda: (pd.DataFrame({"old": [], "new": [], "date": []}), set()))
    monkeypatch.setattr(sv, "_off_list", lambda sym, system, check, ended="": OFF_WHY if sym == "OFF" else "")
    doc = _text(_render_stock(monkeypatch, "OFF", rank_df, px, book=["OFF"], system="nano"))
    assert "OFF is not in the current ranking" in doc
    assert f"The model book holds it and sells it at the 31 Dec fill: it is {OFF_WHY}." in doc
    # A ranked holding the list leaves out (the 750 or 1000, or Nano before the 30 Dec ranking) is not "Clear".
    ca, cb = sl.rules_heading({"status": "clear"}, SIGNAL, 0.8, True, checked_fill=None, off_list=OFF_WHY)
    assert ca + cb == f"It would be sold at the 30 Dec check: it is {OFF_WHY}."
    assert sl.unranked_book_line(False, "", SIGNAL, FILL, True) == ""
    assert sl.unranked_book_line(None, "", SIGNAL, FILL, True) == ""


def test_l14_combined_in_december_keeps_its_holdings_to_the_end_of_its_record():
    from src.engine.systems import no_rebalance_line
    ended = no_rebalance_line("combined", SIGNAL)
    plan = wl.BookPlan(pd.Timestamp("2026-12-23"), SIGNAL, FILL, sells=[], buys=[], holds=["S2"], next_in_line=[],
                       book=["S2"], ended=ended, record_end=pd.Timestamp("2026-12-31"))
    table = pd.DataFrame({"Symbol": ["S2"], "Qualified Rank": [45]})
    title = _text(wl.title(table, 1, plan, wl.lines()))
    assert title.endswith("The book holds it until its record ends on 31 Dec.") and "30 Dec check" not in title
    assert wl.plan_sentence(table, plan) == ended
    ca, cb = sl.rules_heading({"status": SELL, "why": "below its 50D EMA"}, SIGNAL, 0.8, True, ended=ended)
    assert ca + cb == ("It is past a sell rule: it is below its 50D EMA. Combined ends with December 2026, so there is "
                       "no rebalance on 30 Dec.")
    cal = sl.calendar_sentence(SIGNAL, [], None, FILL, ended=ended)
    assert cal == ("Combined ends with December 2026, so there is no rebalance on 30 Dec. No board meeting or ex-date "
                   "is announced for it before 31 Dec.")


def test_l14_combined_s_watchlist_column_is_its_plan_not_the_30_dec_check(monkeypatch):
    from src.engine.systems import no_rebalance_line
    from src.ui.views import ranking_view
    from src.ui.views import watchlist_view as wv
    ended = no_rebalance_line("combined", SIGNAL)
    plan = wl.BookPlan(pd.Timestamp("2026-12-23"), SIGNAL, FILL, sells=[], buys=[], holds=["S2"], next_in_line=[],
                       book=["S2"], ended=ended, record_end=FILL)
    out, labels = [], []
    monkeypatch.setattr(wv, "emit", lambda parts: out.extend(p for p in parts if p))
    monkeypatch.setattr(wv, "render_screener_table", lambda *a, **k: labels.append(k.get("plan_label")))
    monkeypatch.setattr(ranking_view, "month_ago", lambda prices, m: None)
    wv._lines_section(pd.DataFrame({"Symbol": ["S2"], "Qualified Rank": [45], "Rank": [50]}), None, plan,
                      wl.lines(), 750)
    doc = _text("".join(out))
    assert labels == ["Plan"]
    assert ("Plan: Combined ends with December 2026, so there is no rebalance on 30 Dec. “Hold” where the model book "
            "holds the stock until its record ends; “–” where it does not.") in doc
    assert "at the next rebalance if today's prices hold" not in doc


# F17: Combined's Dashboard marks a holding past a rule as Actions does, not "Clear".

def test_f17_the_dashboard_badge_of_a_holding_past_a_rule_when_no_rebalance_follows():
    from src.engine.actions import Plan
    from src.engine.systems import no_rebalance_line
    from src.ui.views import dashboard_home_view as dh
    rank_df = pd.DataFrame([_row("H1", 1, ema=False), _row("H2", 2)])
    rank_df.loc[0, "% 50 EMA"] = -3.0
    a = assess(rank_df, ["H1", "H2"], Rules())
    plan = Plan(sells=[], buys=[], holds=["H1", "H2"], next_in_line=[], ended=no_rebalance_line("combined", SIGNAL))
    out = "".join(dh.section_rebalance(a, plan, {}, {}, SIGNAL, FILL, 1, Rules(), 2, "", ""))
    badges = re.findall(r'<span class="dh-badge ([^"]+)">([^<]+)</span>', out)
    assert ("dh-down", "Past a sell rule") in badges and ("dh-up", "Clear") in badges
    assert len(badges) == 2 and ">Status<" in out and "If unchanged" not in out
    live = Plan(sells=["H1"], buys=[], holds=["H2"], next_in_line=[])
    assert ("dh-down", "Sell") in re.findall(r'<span class="dh-badge ([^"]+)">([^<]+)</span>',
                                             "".join(dh.section_rebalance(a, live, {}, {}, SIGNAL, FILL, 1, Rules(),
                                                                          2, "", "")))


# F23: a member with years of prices and no recent close is not called too new.

def _stale_frame():
    days = pd.bdate_range("2025-06-02", "2026-12-22")
    px = walk(len(days), 40, 11, index=days)
    px.columns = [f"S{i:02d}" for i in range(40)]
    px.iloc[-40:, 0] = float("nan")          # S00: 367+ closes, none for 40 sessions
    px.iloc[-8:, 1] = float("nan")           # S01: none for 8 sessions
    px.iloc[:-30, 2] = float("nan")          # S02: 30 closes only, too new
    return px


def test_f23_the_header_names_a_missing_close_not_a_short_history():
    from src.ui import site_notice as sn
    px = _stale_frame()
    members = list(px.columns)
    rank_df = pd.DataFrame({"Symbol": members[3:]})
    doc = _text(sn.notice_html(members, rank_df, px))
    last0 = formats.date(px["S00"].last_valid_index())
    last1 = formats.date(px["S01"].last_valid_index())
    assert doc == (f"3 of 40 stocks are not ranked: S00 (last close {last0}) and S01 (last close {last1}) have no "
                   "recent close, and S02 has under 3 months of prices."), doc
    only = _text(sn.notice_html(members, pd.DataFrame({"Symbol": members[1:]}), px))
    assert only == f"1 of 40 stocks has no recent close, so it is not ranked: S00 (last close {last0}).", only
    # Without the frame the approved sentence stands (tests/test_s296_site_notice.py).
    assert "under 3 months of prices" in sn.notice_html(members, rank_df)


def test_f23_the_screener_footnote_gives_the_same_reason():
    from src.ui.views import ranking_view as rv
    px = _stale_frame()
    _, body = rv.system_note("Nifty 1000", list(px.columns[3:]), list(px.columns), nano=False,
                             reason=rv.not_ranked_reason("1000"), prices=px)
    assert body.startswith("1 is not ranked yet: under 3 months of prices with us; their history is being collected. "
                           "S02. 2 have no recent close, so they are not ranked: S00 (last close"), body
    assert "S00" not in body.split(". S02.")[0]


# F26: a model book or an action list that cannot be read is said, never read as a clean answer.

def test_f26_an_unread_book_is_not_read_as_not_held():
    from src.ui.views import ranking_view as rv
    rank_df = _carried_ranking().iloc[1:].reset_index(drop=True)
    row, uni = rank_df.iloc[0], sl.universe("750", len(rank_df))
    assert sl.title(row, uni, None) == "S2 is 2nd of 750 and passes both filters."
    assert sl.title(row, uni, False).endswith("and is not in the model book.")
    assert sl.holding_sentence(None, None) == ("The model book could not be read just now.", "")
    view = rv.with_book_columns(rank_df, None)
    assert view["Held"].isna().all()
    table, _ = wl.grouped(view, None, wl.lines())
    assert not any("not held" in n for n in table["Place Note"])
    assert "not held" in " ".join(wl.grouped(rv.with_book_columns(rank_df, []), None, wl.lines())[0]["Place Note"])
    assert rv.BOOK_UNREAD_NOTE in rv._KEY_HTML.format(when="x", **{**rv._key_numbers(), "held_note": rv.BOOK_UNREAD_NOTE})
    src = (pathlib.Path(__file__).resolve().parents[1] / "app.py").read_text(encoding="utf-8")
    i = src.index("def _screener_book()")
    assert "return None" in src[i:i + 1400] and "return []\n" not in src[i + 900:i + 1400]


def test_f26_an_unread_action_list_is_said(monkeypatch, caplog):
    from src.ui.views import stock_view as sv
    dc = sl.data_checks(_row("S2", 2), SIGNAL, None, None)
    assert (False, sl.ACTIONS_UNREAD) in dc.items
    assert not any("No split" in t for _, t in dc.items) and not sl.data_heading(dc).startswith("Nothing to correct")
    assert any("No split" in t for _, t in sl.data_checks(_row("S2", 2), SIGNAL, [], None).items)
    calls = []

    def boom():
        calls.append(1)
        raise OSError("gone")
    monkeypatch.setattr(sv, "_nse_action_list_read", boom)
    with caplog.at_level("WARNING"):
        assert sv._nse_action_list() == (None, None) and sv._nse_action_list() == (None, None)
    assert len(calls) == 2, "a failed read was kept"
    assert "NSE's action list not read" in caplog.text


# F27: the stock page's relative strength with the market's close late; the Backtest's stored Portfolio link.

def test_f27_no_relative_strength_words_when_the_market_s_close_is_late(monkeypatch):
    px = _held_back_frame(thin=0)
    rank_df = pd.DataFrame([_row(s, i + 1) for i, s in enumerate(px.columns)])
    market = index_walk(px.index[:-1], 5, drift=0.0003, vol=0.01)        # no close on 30 Dec
    def price_heading(doc):
        return _text(re.search(r'<h2 class="dh-h2 sp-price-h">(.*?)</h2>', doc, flags=re.S).group(1))
    doc = _render_stock(monkeypatch, "S3", rank_df, px, market=market)
    assert "close is not in yet" in _text(doc)
    head = price_heading(doc)
    assert head.startswith("Above its 50D EMA on ") and "Nifty Total Market" not in head, head
    on_time = _render_stock(monkeypatch, "S3", rank_df, px, market=index_walk(px.index, 5, drift=0.0003, vol=0.01))
    assert "against Nifty Total Market" in price_heading(on_time)


def test_f27_the_stored_backtest_page_holds_no_reader_s_system(monkeypatch):
    from src.ui.views import backtest_view as bv
    src = pathlib.Path(bv.__file__).read_text(encoding="utf-8")
    i = src.index("def section_trades_head")
    assert "page_href(" not in src[i:src.index("\ndef ", i + 10)], "the stored section writes the reader's link"
    monkeypatch.setattr(bv, "page_href", lambda path: f"{path}?sys=nano")
    parts = ["<a href=\"" + bv.PORTFOLIO_LINK + "\">Portfolio</a>", object()]
    out = bv.with_links(parts)
    assert out[0] == '<a href="portfolio?sys=nano">Portfolio</a>' and out[1] is parts[1]
