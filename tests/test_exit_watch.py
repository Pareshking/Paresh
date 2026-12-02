"""Exit watch: the room left on each rule that sells a holding."""
import pandas as pd
import pytest

from src.engine.exit_watch import (
    CLEAR, SELL, UNKNOWN, WATCH, Rules, assess, holdings_from_kite_csv,
    parse_holdings, qualified_ranks,
)
from src.ui.views.actions_view import next_rebalance


def _table():
    # Rank is the Screener's overall rank; D fails the EMA filter, so it is
    # left out of the qualified count and E moves up a place.
    return pd.DataFrame({
        "Symbol": ["A", "B", "C", "D", "E"],
        "Industry": ["X"] * 5,
        "Rank": [1, 2, 3, 4, 5],
        "Above 50 EMA": [True, True, True, False, True],
        "Near 52W High": [True, True, True, True, True],
        "% 50 EMA": [20.0, 2.0, 10.0, -3.0, 10.0],
        "% High": [0.0, -5.0, -18.0, -5.0, -5.0],
    })


def test_the_buffer_counts_only_stocks_that_pass_both_filters():
    q = qualified_ranks(_table())
    assert list(q.index) == ["A", "B", "C", "E"]
    assert q["E"] == 4          # overall #5, qualified #4


def test_statuses_follow_the_three_rules():
    a = assess(_table(), ["A", "B", "C", "D", "E", "ZZZ"], Rules(buffer_n=3)).set_index("Symbol")
    assert a.loc["D", "status"] == SELL and "below its 50D EMA" in a.loc["D", "why"]
    assert a.loc["E", "status"] == SELL and "past the top 3" in a.loc["E", "why"]
    # B: 2% above its EMA is inside the 3% watch margin.
    assert a.loc["B", "status"] == WATCH
    # C: 18% below its high leaves ~2.4% before the -20% line.
    assert a.loc["C", "status"] == WATCH
    assert a.loc["C", "High cushion"] == pytest.approx(1 - 0.8 / 0.82)
    # A has 2 places of room under a buffer of 3: close, so watched.
    assert a.loc["A", "status"] == WATCH
    assert a.loc["ZZZ", "status"] == UNKNOWN
    # Under the real buffer of 40 it is clear of all three.
    assert assess(_table(), ["A"]).iloc[0]["status"] == CLEAR


def test_cushions_are_the_fall_that_reaches_each_line():
    a = assess(_table(), ["B"]).iloc[0]
    assert a["EMA cushion"] == pytest.approx(1 - 1 / 1.02)
    assert a["High cushion"] == pytest.approx(1 - 0.8 / 0.95)


def test_order_is_closest_to_a_sale_first():
    a = assess(_table(), ["A", "B", "D", "ZZZ"], Rules(buffer_n=40))
    assert list(a["status"]) == [SELL, WATCH, CLEAR, UNKNOWN]


def test_parse_holdings_reads_optional_prices_and_drops_repeats():
    got = parse_holdings("hfcl 126.5, QUESS@340; TCS\nhfcl, J&K-X ₹12, bad entry here")
    assert got == [("HFCL", 126.5), ("QUESS", 340.0), ("TCS", None), ("J&K-X", 12.0)]


def test_kite_holdings_csv():
    frame = pd.DataFrame({"Instrument": ["HFCL", "QUESS-BE"], "Qty.": [10, 5],
                          "Avg. cost": [126.5, "n/a"]})
    assert holdings_from_kite_csv(frame) == [("HFCL", 126.5), ("QUESS", None)]
    with pytest.raises(ValueError):
        holdings_from_kite_csv(pd.DataFrame({"Name": ["x"]}))


def test_kite_holdings_keep_a_symbol_with_its_own_hyphen():
    # S264 C04-041: the old split on the first hyphen read BAJAJ-AUTO as BAJAJ and NAM-INDIA as NAM.
    frame = pd.DataFrame({"Instrument": ["BAJAJ-AUTO", "NAM-INDIA", "BONLON-RE", "IDEA-BZ", "M&M-EQ"],
                          "Avg. cost": [9000, 700, 40, 8, 3000]})
    assert [s for s, _ in holdings_from_kite_csv(frame)] == ["BAJAJ-AUTO", "NAM-INDIA", "BONLON-RE", "IDEA", "M&M"]


def test_next_rebalance_is_the_last_weekday_then_the_next_first_weekday():
    check, fill = next_rebalance(pd.Timestamp("2026-09-25"))
    assert (check, fill) == (pd.Timestamp("2026-09-30"), pd.Timestamp("2026-10-01"))
    # May 2026 ends on a Sunday: checked Friday 29th, filled Monday 1 June.
    check, fill = next_rebalance(pd.Timestamp("2026-05-20"))
    assert (check, fill) == (pd.Timestamp("2026-05-29"), pd.Timestamp("2026-06-01"))


def test_next_rebalance_and_session_count_skip_nse_holidays():
    # NSE's holiday master: Dussehra Tue 20 Oct 2026, Mahavir Jayanti Tue 31 Mar
    # 2026. The weekday count said 14 sessions from 12 Oct to 30 Oct (13 Oct).
    from src.ui.views.actions_view import _sessions_between
    check, fill = next_rebalance(pd.Timestamp("2026-10-12"))
    assert (check, fill) == (pd.Timestamp("2026-10-30"), pd.Timestamp("2026-11-02"))
    assert _sessions_between(pd.Timestamp("2026-10-12"), check) == 13
    check, fill = next_rebalance(pd.Timestamp("2026-03-20"))
    assert (check, fill) == (pd.Timestamp("2026-03-30"), pd.Timestamp("2026-04-01"))


# ── Actions: the rebalance preview ──────────────────────────────────────────

def _universe(n=12):
    return pd.DataFrame({
        "Symbol": [f"S{i}" for i in range(n)],
        "Industry": ["X" if i % 2 else "Y" for i in range(n)],
        "Rank": list(range(1, n + 1)),
        "CMP": [100.0] * n,
        "Above 50 EMA": [True] * n,
        "Near 52W High": [True] * n,
    })


def test_plan_keeps_holdings_inside_the_buffer_and_replaces_the_rest():
    from src.engine.actions import plan_rebalance

    df = _universe()
    df.loc[df.Symbol == "S1", "Above 50 EMA"] = False      # breaks a filter
    # Held: S1 (fails), S9 (qualified #9, past a buffer of 6), S3 (inside).
    p = plan_rebalance(df, ["S1", "S9", "S3", "NOPE"], top_n=3, buffer_n=6,
                       stock_cap=1.0, sector_cap=1.0)
    assert set(p.sells) == {"S1", "S9"}
    assert p.holds == ["S3"]
    # Fill from the top of the qualified list, skipping what is held.
    assert p.buys == ["S0", "S2"]
    assert p.next_in_line[:2] == ["S4", "S5"]
    assert "NOPE" not in p.sells + p.holds       # unranked: not judged
    assert p.weights.sum() == pytest.approx(1.0)


def test_buy_orders_size_each_buy_at_its_weight_and_skip_sells():
    from src.engine.actions import Plan, buy_orders

    df = _universe()
    plan = Plan(sells=["S5"], buys=["S0", "S1"], holds=["S2"], next_in_line=[],
                weights=pd.Series({"S0": 0.05, "S1": 0.045, "S2": 0.9}))
    orders = buy_orders(plan, df, capital=100_000)
    assert orders["Instrument"].tolist() == ["S0", "S1"]
    assert orders["Quantity"].tolist() == [50, 45]          # 5,000 and 4,500 at 100
    assert set(orders["Action"]) == {"BUY"}


def test_s264_c04_042_one_cushion_one_rounding_and_the_rules_session_count():
    """The room text rounds half away from zero, as the "why" text (1.25% read 1.2% in one, 1.3% in the
    other), and the 52W-high session count is the rule's constant, not a retyped 126."""
    from src.core.config import HIGH_52W_MIN_OBSERVATIONS
    from src.engine import exit_watch as ew
    from src.ui import stock_lines
    rooms = ew._rooms({"EMA cushion": 0.0125, "High cushion": 0.0125}, ew.Rules())
    assert [r[2] for r in rooms] == ["1.3%", "1.3%"]
    assert ew.HIGH_SESSIONS == stock_lines.HIGH_SESSIONS == HIGH_52W_MIN_OBSERVATIONS
