"""S329 (owner, 25 Dec 2026): every page states the selling rule the next check applies, and the buying rule stays."""
import pandas as pd
import pytest

from src.engine.exit_watch import assess, qualified_ranks, rules_at
from src.engine.track_record import live_config
from src.ui import sell_rules as sr
from src.ui import stock_lines as sl
from src.ui import watchlist_lines as wl
from src.ui.views import actions_page as ap
from src.ui.views import guide_view, portfolio_page as pp, ranking_view as rv


@pytest.mark.parametrize("day, ema, keep", [("2026-11-20", 50, 40), ("2026-11-30", 50, 40), ("2026-12-01", 200, 90),
                                            ("2026-12-30", 200, 90), ("2026-12-31", 200, 90), ("2027-03-10", 200, 90)])
def test_the_rule_is_the_next_checks(day, ema, keep):
    cfg = sr.config_at_next_check(day)
    assert (sr.exit_ema(cfg), cfg["buffer_n"], cfg["ema_period"], cfg["high_pct"]) == (ema, keep, 50, 0.80)
    ln = wl.lines(as_of=day)
    assert (ln.buy, ln.keep, ln.exit_ema) == (20, keep, ema)


@pytest.mark.parametrize("sold, ema, cut", [("2026-12-01", "50D EMA", "40"), ("2026-12-31", "200D EMA", "90"), ("2027-01-29", "200D EMA", "90")])
def test_a_past_sale_keeps_its_own_reason(sold, ema, cut):
    assert pp.exit_words(pd.Series([sold])) == {"ema": ema, "cut": cut}


def test_sales_of_both_rules_name_both():
    assert pp.exit_words(pd.Series(["2026-12-01", "2027-01-29"])) == {"ema": "50D or 200D EMA", "cut": "40 or 90"}


def _rank(between: bool) -> pd.DataFrame:
    rows = [{"Symbol": s, "Rank": i, "Industry": "X", "CMP": 100.0, "Above 50 EMA": True, "% 50 EMA": 4.0, "Above 200 EMA": True,
             "% 200 EMA": 20.0, "Near 52W High": True, "% High": -3.0, "52W High": 103.0} for i, s in enumerate(("A", "H", "C"), 1)]
    if between:
        rows[1] |= {"Above 50 EMA": False, "% 50 EMA": -2.0}
    return pd.DataFrame(rows)


def test_a_holding_between_its_two_averages_is_kept_and_counted_only_when_held():
    df, rules = _rank(True), rules_at("2026-12-30")
    assert qualified_ranks(df, held=("H",), rules=rules).to_dict() == {"A": 1, "H": 2, "C": 3}
    assert "H" not in qualified_ranks(df).index
    assert assess(df, ["H"], rules).iloc[0]["status"] != "sell"
    full = rv.with_book_columns(df, ("H",))
    assert full.set_index("Symbol")["Qualified Rank"].to_dict() == {"A": 1, "H": 2, "C": 3}


def test_the_stock_page_does_not_say_a_kept_holding_passes_both_filters():
    row = _rank(True).iloc[1]
    ln = wl.lines(as_of="2026-12-30")
    assert "".join(sl.rank_heading(row, None, 2, 3, ln, kept=True)).startswith("2nd of the 3 the book ranks, ")
    assert "".join(sl.rank_heading(row, None, 2, 3, ln)).startswith("2nd of the 3 that pass both filters, ")


def test_the_stock_page_names_the_buying_line_and_the_selling_line():
    df, rules, ln = _rank(True), rules_at("2026-12-30"), wl.lines(as_of="2026-12-30")
    row = df.iloc[1]
    a = assess(df, ["H"], rules).iloc[0].to_dict()
    named = {r.name: (r.kind, r.ok) for r in sl.rules(row, a, 2, ln, 0.80)}
    assert named["Above its 50D EMA"] == ("filter to buy", False)
    assert named["Above its 200D EMA"] == ("sell rule", True)
    assert "In the top 90 of the qualified" in named
    old = {r.name: r.kind for r in sl.rules(row, a, 2, wl.lines(as_of="2026-11-20"), 0.80)}
    assert old["Above its 50D EMA"] == "filter and sell rule" and "Above its 200D EMA" not in old


def test_the_hold_table_and_the_guide_say_it():
    assert "“To 200D EMA”" in ap.hold_note(rules_at("2026-12-30")) and "“To 50D EMA”" in ap.hold_note(rules_at("2026-11-30"))
    g = " ".join(guide_view._body().split())
    assert "Above its 50D EMA and within 20% of its 52-week high" in g            # buying did not change
    assert "closes below its 200D EMA, is more than 20% below its 52-week high, or falls out of the top 90" in g
    assert "changed with the January 2027 book: from 50D EMA and the top 40 to 200D EMA and the top 90" in g


def test_the_change_sentence_reads_the_rules():
    old, new = live_config("2026-12"), live_config("2027-01")
    assert (old["buffer_n"], new["buffer_n"], new["exit_ema_period"]) == (40, 90, 200)
    assert f"the top {new['buffer_n']}" in sr.change_sentence()


def test_the_screener_and_the_watchlist_show_the_distance_from_the_200d_ema():
    """The average a holding is kept above (user, 25 Dec 2026: "all affected codes, website pages, sections ... including
    additional options"): a column in Full Quant and the Watchlist, and both ranking columns in the file."""
    from src.ui import screener_table as stt
    from src.ui.export import csv_bytes
    from src.ui.theme import SCALED_PERCENT_COLUMNS
    from src.ui.views.ranking_view import export_columns
    row = {"Symbol": "HELD", "Rank": 1, "CMP": 100.0, "Held": True, "Above 50 EMA": False, "% 50 EMA": -2.1,
           "Above 200 EMA": True, "% 200 EMA": 20.98765, "Near 52W High": True, "% High": -3.0}
    frame = pd.DataFrame([row])
    for density in ("Full Quant (35)", "Watchlist"):
        keys = [c[0] for c in stt.columns_for(density, frame.columns)]
        assert keys[keys.index("ema") + 1] == "ema200", density
        assert "ema200" not in [c[0] for c in stt.columns_for(density, frame.columns.drop("% 200 EMA"))], density
    html = stt.table_html(frame, None, "Full Quant (35)")
    assert "vs 200D EMA" in html and "+21.0%" in html
    assert "vs 200D EMA" not in stt.table_html(frame, None, "Core (17)")
    cols = export_columns(frame)
    assert cols.index("% 200 EMA") == cols.index("% 50 EMA") + 1 and "Above 200 EMA" in cols
    assert "20.99" in csv_bytes(frame[cols]).decode() and "% 200 EMA" in SCALED_PERCENT_COLUMNS
