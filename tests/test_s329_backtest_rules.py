"""The Backtest page's questions about the rule itself (S329, user 24 Dec 2026; docs/BACKTEST_REQUIREMENTS.md rows 34-39):
every rule a sold stock had broken, what it did next beside its replacements, rolling periods, other review days, and
another rule on the same days."""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.engine import backtest_page as bp
from src.engine import backtest_rules as br
from src.engine import rebalance_calendar as rc
from src.engine.backtester import SELL_RULES, _exit_reason, _rules_broken, run_backtest
from src.engine.track_record import SHADOWS, TRACK_RECORD_CONFIG as CFG, Shadow
from src.ui.views import backtest_rules_view as rv
from src.ui.views import backtest_view as bv
from src.ui.views.dashboard_home_view import html_of
from tests._synthetic import walk
from tests.test_backtest_page import _fake_run

ROOT = Path(__file__).resolve().parents[1]
# The run the page opens on: the live rules, which sell below the 200D EMA or past rank 90 from the January 2027 book.
SETTINGS = {"top_n": 20, "rebal_freq": 21, "weight_method": "Equal Weight", "buffer_n": 90, "cost_bps": 30.0, "ema_period": 50,
            "high_pct": 0.8, "ath_pct": None, "exit_ema_period": 200, "exit_high_pct": None, "exit_ath_pct": None,
            "ath_min_years": 3.0, "score_method": "sharpe", "weights": tuple(CFG["config_weights"]), "rule": "live",
            "hold_cap": 0.15, "score_skip": 0, "stock_cap": 0.05, "sector_cap": 0.40}
OLD_RULE = {**SETTINGS, "exit_ema_period": None, "buffer_n": 40}       # the rule to December 2026


def _h(**kw):
    return {"key": "nifty_500", "name": "Nifty 500", "start": pd.Period("2010-01", "M"), "end": pd.Period("2013-04", "M"),
            "first": pd.Period("2010-01", "M"), "latest": pd.Period("2013-04", "M"), "floor": 0.0, "unlabelled": 0, "priced": 9,
            "to_latest": True, "moved": None, **kw}


def _text(parts) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"</?span[^>]*>", " ", html_of(parts))))


# ── Every rule broken, beside the first one ───────────────────────────────────


def _asked(**over):
    names = ["A", "B", "C"]
    yes = pd.Series(True, index=names)
    args = {"full_ranked": pd.Series([3.0, 2.0], index=["B", "C"]), "price": pd.Series(100.0, index=names), "keep_ema": yes,
            "keep_high": yes, "effective_buffer": 2, "keep_ath": None, "index_mask": yes, "liq_mask": None}
    args.update(over)
    ranked, price, ema, high, buffer = (args.pop(k) for k in ("full_ranked", "price", "keep_ema", "keep_high", "effective_buffer"))
    return _rules_broken("A", ranked, price, ema, high, buffer, **args)


def test_a_sale_carries_every_rule_it_had_broken_and_the_reason_text_still_names_the_first():
    no = pd.Series([False, True, True], index=["A", "B", "C"])
    assert _asked(keep_ema=no, keep_high=no) == ("average", "high")
    assert _asked(keep_ema=no, keep_high=no, index_mask=no) == ("average", "high", "index")
    assert _asked(keep_high=no) == ("high",) and _asked(keep_ath=no) == ("ath",) and _asked(liq_mask=no) == ("floor",)
    # No close that day fails every price test at once: one rule, not three.
    gone = pd.Series([np.nan, 1.0, 1.0], index=["A", "B", "C"])
    assert _asked(price=gone, keep_ema=no, keep_high=no) == ("no_close",)
    assert _asked() == ("other",)
    why = _exit_reason("A", pd.Series([3.0, 2.0], index=["B", "C"]), no, no, 50, 0.8, 2)
    assert why == "Trend Breakdown (< 50 EMA)"           # what Portfolio and the export read, unchanged


def test_a_ranked_stock_has_one_reason_rank_or_a_full_place():
    ranked = pd.Series([3.0, 2.0, 1.0], index=["B", "C", "A"])
    assert _asked(full_ranked=ranked) == ("rank",)
    assert _asked(full_ranked=ranked, effective_buffer=5) == ("full",)
    banks = {"A": "Banks", "B": "Banks", "C": "Oil"}
    assert _asked(full_ranked=ranked, effective_buffer=5, new_book=["B"], sector_map=banks, max_per_sector=1) == ("sector",)


@pytest.fixture(scope="module")
def run():
    px = walk(1100, 40, 7, start="2016-01-01", drift=0.0004, vol=0.02)
    bench = px.mean(axis=1)
    res = run_backtest("s329_rules", px, top_n=8, buffer_n=12, _benchmark_close=bench, backtest_months=30, stateful_history=True)
    return res, px, bench


def test_every_sale_of_a_run_has_its_rules_and_the_first_agrees_with_the_reason(run):
    res, _px, _bench = run
    done = res["closed_trades"].query("Status == 'Closed'")
    first = {"average": "Trend Breakdown", "high": "Failed 52W High", "rank": "Rank Dropped", "full": "Rank Dropped"}
    assert len(done) > 40
    seen = set()
    for r in done.to_dict("records"):
        rules = res["sale_rules"][r["Symbol"], r["Exit Date"]]
        assert rules and set(rules) <= set(SELL_RULES)
        assert r["Reason for Exit"].startswith(first[rules[0]]), (rules, r["Reason for Exit"])
        seen.add(rules)
    assert ("average", "high") in seen                    # the combination the text alone could not show
    assert "Rules" not in " ".join(res["closed_trades"].columns)     # the table other pages read has no new column


# ── Was the sale right? ───────────────────────────────────────────────────────


def _trades(days, rows):
    d = lambda i: f"{days[i]:%d %b %Y}"  # noqa: E731
    return pd.DataFrame([{"Symbol": s, "Entry Date": d(a), "Entry Price": p, "Exit Date": d(b) if b else "Not exited",
                          "Exit Price": q, "Return %": q / p - 1, "Status": "Closed" if b else "Open"} for s, a, b, p, q in rows])


def _sale_case():
    days = pd.bdate_range("2020-01-01", periods=120)
    close = pd.DataFrame({"OLD": 100.0, "NEW": 50.0, "ALSO": 20.0, "LATE": 10.0}, index=days)
    close.loc[days[31]:, "OLD"] = 110.0                   # +10% after the sale at row 30
    close.loc[days[31]:, "NEW"] = 60.0                    # +20%
    close.loc[days[31]:, "ALSO"] = 21.0                   # +5%: the replacements made 12.5%
    close.loc[days[60]:, "OLD"] = np.nan                  # it stopped trading: its last price stands
    bench = pd.Series(np.linspace(1000, 1119, 120), index=days)
    trades = _trades(days, [("OLD", 5, 30, 80.0, 100.0), ("NEW", 30, None, 50.0, 60.0), ("ALSO", 30, 110, 20.0, 21.0),
                            ("LATE", 110, None, 10.0, 10.0)])
    rules = {("OLD", f"{days[30]:%d %b %Y}"): ("average", "high"), ("ALSO", f"{days[110]:%d %b %Y}"): ("rank",)}
    return trades, rules, close, bench, days


def test_a_sale_is_set_against_the_stocks_bought_at_the_same_fill_and_the_index():
    trades, rules, close, bench, days = _sale_case()
    x = br.sales(trades, rules, close, bench).set_index("symbol")
    old = x.loc["OLD"]
    assert old["rules"] == ("average", "high") and old["instead"] == ("NEW", "ALSO")
    assert old["ret"] == pytest.approx(0.25) and old["sold"] == days[30] and old["sell_price"] == 100.0
    assert old["sold_1M"] == pytest.approx(0.10) and old["new_1M"] == pytest.approx((0.20 + 0.05) / 2)
    assert old["index_1M"] == pytest.approx(bench.iloc[51] / bench.iloc[30] - 1)      # 21 sessions, and 63 for three months
    assert old["sold_3M"] == pytest.approx(0.10)          # its last price, 110, though it no longer trades
    assert old["index_3M"] == pytest.approx(bench.iloc[93] / bench.iloc[30] - 1)
    late = x.loc["ALSO"]                                  # sold nine sessions before the file ends
    assert np.isnan(late["sold_1M"]) and np.isnan(late["new_1M"]) and np.isnan(late["index_3M"])


def test_the_table_has_a_row_a_combination_and_all_sales_last():
    x = pd.DataFrame({"rules": [("rank",), ("rank",), ("average", "high"), ("high",)], "ret": [0.1, 0.3, -0.2, np.nan],
                      "sold": pd.to_datetime(["2020-01-31"] * 4), "sold_1M": [0.05, 0.01, 0.0, np.nan], "new_1M": [0.02, 0.04, 0.03, 0.02],
                      "index_1M": 0.01, "sold_3M": np.nan, "new_3M": np.nan, "index_3M": np.nan})
    v = br.verdicts(x)
    assert [r.rules for r in v] == [("rank",), ("average", "high"), ("high",), ()]
    assert [r.n for r in v] == [2, 1, 1, 4] and sum(r.share for r in v[:-1]) == pytest.approx(1.0)
    assert v[0].ret == pytest.approx(0.2) and v[0].after["1M"]["right"] == 0.5
    # The sale with no month after it is counted and left out of every average of the row, its replacements' too.
    assert v[-1].after["1M"]["n"] == 3 and v[-1].after["1M"]["new"] == pytest.approx(0.03) and v[-1].after["1M"]["right"] == pytest.approx(2 / 3)
    assert v[-1].after["3M"] == {"n": 0, "sold": None, "new": None, "index": None, "right": None}


def test_the_most_wrong_and_the_most_right_are_the_widest_gaps_each_way():
    n = 12
    x = pd.DataFrame({"symbol": [f"S{i}" for i in range(n)], "sell_price": 100.0, "sold_1M": np.linspace(-0.6, 0.6, n), "new_1M": 0.0})
    wrong, right = br.extremes(x)
    assert list(wrong["symbol"]) == ["S11", "S10", "S9", "S8", "S7"] and list(right["symbol"]) == ["S0", "S1", "S2", "S3", "S4"]
    assert wrong.iloc[0]["later_price"] == pytest.approx(160.0) and (right["gap"] > 0).all() and (wrong["gap"] < 0).all()
    few = x.iloc[6:8]                                     # both went up: no sale was right, and none is shown as if it were
    assert br.extremes(few)[1].empty and len(br.extremes(few)[0]) == 2


def test_chance_is_read_month_by_month():
    sold = pd.to_datetime([f"{2018 + i // 12}-{i % 12 + 1:02d}-28" for i in range(48)])
    x = pd.DataFrame({"sold": sold, "sold_1M": 0.0, "new_1M": np.where(np.arange(48) % 2, 0.05, -0.05)})
    assert br.by_chance(x) is True
    assert br.by_chance(x.assign(new_1M=0.05 + 0.01 * (np.arange(48) % 2))) is False
    assert br.by_chance(x.iloc[:20]) is None


# ── Rolling returns ───────────────────────────────────────────────────────────


def _monthly(rates, start="2009-12-31"):
    days = pd.date_range(start, periods=len(rates) + 1, freq="ME")
    return pd.Series(np.cumprod([1.0, *(1 + np.asarray(rates))]), index=days)


def test_rolling_periods_end_every_month_and_only_some_do_not_overlap():
    curve = _monthly([0.01] * 24 + [-0.02] * 12 + [0.03] * 12)
    flat = _monthly([0.005] * 48)
    one, three = br.rolling(curve, flat)                  # 48 months hold no five-year period: no row for it
    assert (one.years, one.n, one.separate) == (1, 37, 4) and (three.years, three.n, three.separate) == (3, 13, 1)
    assert one.rule["worst"] == pytest.approx(0.98 ** 12 - 1) and one.rule["worst_end"] == pd.Timestamp("2012-12-31")
    assert one.rule["best"] == pytest.approx(1.03 ** 12 - 1)
    assert three.rule["worst"] == pytest.approx((1.01 ** 24 * 0.98 ** 12) ** (1 / 3) - 1)      # a year, not over three
    w = br.periods_of(curve, 1)
    assert one.rule["up"] == pytest.approx((w > 0).mean()) and one.ahead == pytest.approx((w > 1.005 ** 12 - 1).mean())
    line = br.rolling_line(curve, flat)
    assert len(line) == 37 and line["index"].iloc[-1] == pytest.approx(1.005 ** 12 - 1)
    assert br.rolling(curve.iloc[:12], flat) == []


# ── Another review day ────────────────────────────────────────────────────────


def test_a_review_day_moves_every_signal_back_and_is_put_back_after():
    days = pd.bdate_range("2025-01-01", "2025-12-31")
    site = rc.signal_positions(days, 0, rc.THROUGHOUT)
    was = rc.signal_of
    with br.review_day(4):
        assert rc.signal_positions(days, 0, rc.THROUGHOUT) == [i - 4 for i in site]
    assert rc.signal_of is was
    with pytest.raises(RuntimeError), br.review_day(16):
        raise RuntimeError("a run that failed")
    assert rc.signal_of is was and rc.signal_positions(days, 0, rc.THROUGHOUT) == site


def test_the_weekly_job_sets_the_rule_to_december_beside_the_live_one():
    """The base run became the live rule, so the rule beside it on five review days is the one it replaced (S329)."""
    import scripts.build_backtest_reference as ref

    assert br.TO_DECEMBER_EXIT == {"exit_ema_period": None, "buffer_n": 40}
    assert {k: ref.CFG.get(k) for k in br.TO_DECEMBER_EXIT} == {"exit_ema_period": 200, "buffer_n": 90}
    assert {k for k in ref.CFG if ref.CFG[k] != CFG.get(k)} == set(br.TO_DECEMBER_EXIT)      # nothing else differs


def test_the_stored_review_days_hold_the_runs_own_day():
    d = json.loads((ROOT / "data" / "backtest_reference.json").read_text(encoding="utf-8"))
    r = d["review_days"]
    beside = r[br.TO_DECEMBER] if bp.is_default_reference(d) else r["sell_later"]     # a file from before S329's switch
    assert r["early"] == list(br.REVIEW_DAYS) and len(r["as_tested"]) == len(beside) == 5
    assert round(r["as_tested"][0], 4) == d["rows"]["as_tested"] and [r["from"], r["to"]] == d["window"]


# ── The rules it can be set beside ────────────────────────────────────────────


def test_the_list_is_the_register_with_the_two_live_rules_first():
    """"Sell later" became the live rule (S329): the live rule and the one it replaced lead the list, and the practice record
    that keeps the live rule is named beside it instead of standing as a second entry."""
    from src.engine.track_record import SHADOWS as now
    got = {b.key: b for b in br.books()}
    assert list(got)[:2] == [br.LIVE, br.TO_DECEMBER] and set(got) == {br.LIVE, br.TO_DECEMBER, *now} - {"loose_exit"}
    assert (got[br.LIVE].name, got[br.LIVE].record, got[br.TO_DECEMBER].name) == ("The live rule", "Loose exits", "The rule to December 2026")
    assert (got[br.LIVE].settings["exit_ema_period"], got[br.LIVE].settings["buffer_n"]) == (200, 90)
    assert (got[br.TO_DECEMBER].settings["exit_ema_period"], got[br.TO_DECEMBER].settings["buffer_n"]) == (None, 40)
    assert rv._option(got[br.LIVE]) == "The live rule (and the book “Loose exits”)"
    assert got["breadth_long"].why_not and not got[br.LIVE].why_not and not got[br.TO_DECEMBER].why_not
    assert got["mid25"].settings["rule"] == "monthly" and got["mid25"].settings["weights"] == (0.0, 0.25, 0.5, 0.25, 0.0)


def test_a_new_book_joins_by_itself_once_the_engine_takes_its_rule():
    """"Best mix" (S329) reads a keyword another change adds to the engine: listed the day it is, and until then said."""
    shadow = Shadow("best_mix", "Best mix (shadow)", "", {**CFG, "exit_ema_period": 200, "buffer_n": 90, "no_buy_index": "nifty_100"},
                    pd.Period("2027-01", "M"), Path("x.json"))
    register = {**SHADOWS, "best_mix": shadow}
    args = ["top_n", "exit_ema_period"]
    before = {b.key: b for b in br.books(args, register)}["best_mix"]
    after = {b.key: b for b in br.books([*args, "no_buy_index"], register)}["best_mix"]
    assert "no_buy_index" in before.why_not and before.extra == {}
    assert not after.why_not and after.extra == {} and after.settings["no_buy_index"] == "nifty_100" and after.name == "Best mix"
    can, cannot = rv.choices(SETTINGS, [after])
    assert can == [after] and not cannot
    assert "nothing bought from the Nifty 100" in rv.differs(SETTINGS, after, _h())
    # A way of resizing holdings the page has no words for is refused, not run as the live one.
    odd = Shadow("odd", "Odd", "", {**CFG, "buy_size": 0.10}, pd.Period("2027-01", "M"), Path("x.json"))
    assert {b.key: b for b in br.books(args, {"odd": odd})}["odd"].why_not


def test_the_rule_on_the_page_is_not_offered_against_itself():
    can, cannot = rv.choices(SETTINGS)
    assert br.LIVE not in {b.key for b in can} and br.TO_DECEMBER in {b.key for b in can}
    assert {b.key for b in cannot} == {b.key for b in br.books() if b.why_not}
    old = {b.key for b in rv.choices(OLD_RULE)[0]}
    assert br.LIVE in old and br.TO_DECEMBER not in old


def test_a_book_keeps_the_runs_list_days_cost_and_caps():
    books = {b.key: b for b in br.books()}
    s = {**OLD_RULE, "cost_bps": 60.0, "stock_cap": 0.08, "history": {"index": "nifty_100"}}
    got = rv.with_book(s, books[br.LIVE])
    assert {k: got[k] for k in s if got[k] != s[k]} == {"exit_ema_period": 200, "buffer_n": 90}
    assert rv.differs(s, books[br.LIVE], _h()) == "keep to rank 90 · sell below its 200D EMA"
    # The other way round, from the run the page opens on: a book with no selling average of its own sells by the buying
    # one, and that is said (it was left out, as no row of "What was tested" names it).
    assert rv.differs(SETTINGS, books[br.TO_DECEMBER], _h()) == "keep to rank 40 · sell below its 50D EMA"
    assert rv.differs(SETTINGS, books["skip5"], _h()) == "keep to rank 40 · skip 5 days · sell below its 50D EMA"


# ── Side by side ──────────────────────────────────────────────────────────────


def _side(rates, index_rates):
    c, i = _monthly(rates), _monthly(index_rates)
    trades = pd.DataFrame({"Status": ["Closed", "Closed"], "Return %": [0.2, -0.1], "Holding (Days)": [30, 40]})
    return br.pack({"equity_curve": c, "closed_trades": trades, "stats": {"avg_turnover": 37.0}}, i)


def test_two_runs_side_by_side_on_the_same_days():
    idx = [0.005] * 48
    a, b = _side([0.01] * 48, idx), _side([0.02] * 24 + [0.0] * 24, idx)
    json.dumps(a, allow_nan=False)                        # it is kept in the stored page
    pair = br.side_by_side(a, b)
    mine, other = pair["mine"], pair["other"]
    assert mine["a_year"] == pytest.approx(bp.a_year(_monthly([0.01] * 48))) and mine["turnover"] == 37.0 and mine["won"] == 0.5
    assert other["first"] > mine["first"] and other["second"] == pytest.approx(0.0, abs=1e-12)
    assert pair["years_ahead"] == 2 and pair["whole_years"] == 4 and set(mine["years"]) == {2010, 2011, 2012, 2013}
    assert mine["ahead_1"] == 1.0 and pair["other_ahead_1"] == pytest.approx((br.periods_of(_monthly([0.02] * 24 + [0.0] * 24), 1)
                                                                             > br.periods_of(_monthly([0.01] * 48), 1)).mean())
    same = br.side_by_side(a, a)
    assert same["mine"]["a_year"] == same["other"]["a_year"] and same["years_ahead"] == 0


# ── The page ──────────────────────────────────────────────────────────────────


@pytest.fixture
def page(monkeypatch):
    monkeypatch.setattr(bv, "_store", lambda: None)
    res, bench = _fake_run()
    days = res["equity_curve"].index
    rows, rules = [], {}
    names = [f"S{i}" for i in range(24)]
    for i, s in enumerate(names):
        a, b = 20 + 20 * i, 420 + 20 * i
        rows.append((s, a, b, 100.0, 100.0 + i - 8))
        rules[s, f"{days[b]:%d %b %Y}"] = ("rank",) if i % 2 else ("average", "high") if i % 4 else ("average",) if i != 4 else ("high",)
    res["closed_trades"] = _trades(days, [*rows, ("M&M", 220, None, 10.0, 11.0)]).assign(**{"Holding (Days)": 180, "Entry Weight %": 5.0})
    res["sale_rules"] = rules
    close = walk(len(days), len(names) + 1, 11, index=days)
    close.columns = [*names, "M&M"]
    f = bv.gather(res, dict(SETTINGS), _h(close=close), bench, True)
    return f


def test_the_new_sections_stand_after_the_trades_in_order(page):
    text = _text(bv.page_parts(page))
    at = [text.index(x) for x in ("6 · Trades", "7 · Was each sale right", "8 · Rolling returns", "9 · On another day of the month",
                                  "10 · Compare with another rule", "Data to")]
    assert at == sorted(at)
    for old in ("1 · Ahead of the Nifty 500", "2 · Falls from a peak", "3 · Year by year", "4 · What the result depends on",
                "5 · Can it be trusted"):
        assert text.index(old) < at[0]                    # every earlier section where it was
    assert "nan" not in re.findall(r"\bnan\b", text) and "None" not in text
    chart = next(p for p in bv.rules_parts(page) if getattr(p, "kind", None) == "lines")
    assert chart.spec["range"] == {"default": "all", "why": "record"} and [x["name"] for x in chart.spec["series"]] == ["This rule", "Nifty 500"]


def test_every_section_says_in_plain_words_how_to_read_it(page):
    markup = html_of(bv.page_parts(page))
    heads = re.findall(r'<h2 id="s-(\w+)".*?</h2>(.*?)(?=<h2|$)', markup, re.S)
    assert [k for k, _ in heads] == ["lead", "falls", "years", "depends", "trust", "trades", "sales", "rolling", "days", "compare"]
    for key, after in heads:
        assert after.startswith(f'<p class="bt-read">{rv.e(rv.READ[key])}</p>'), key
        assert 1 <= len(re.findall(r"[.!?](?:\s|$)", rv.READ[key])) <= 2 and len(rv.READ[key]) < 240, key
    fold = markup[markup.index('<details class="bt-help">'):markup.index("</details>", markup.index('<details class="bt-help">'))]
    for word in ("Max drawdown", "Sharpe", "Turnover", "Basis point", "Rolling period", "Review day"):
        assert f"<dt>{word}" in fold, word


def test_the_sale_section_answers_in_its_heading_and_folds_rows_too_few_to_read(page):
    markup = html_of(rv.section_sales(page))
    text = _text([markup])
    x = page["sales"]
    judged = x.dropna(subset=["sold_1M", "new_1M"])
    want = f"A sale was right {bv._pc((judged['new_1M'] > judged['sold_1M']).mean(), 0)} of the time"
    assert re.search(r'<h2 id="s-sales"[^>]*>' + re.escape(want), markup)
    assert "Rank past 90" in text and "200D EMA and 52-week high" in text and "All sales" in text
    assert "Other combinations, under 5 sales each" not in text      # one combination under five keeps its own row
    page["sales"].at[1, "rules"] = ("index",)
    assert "Other combinations, under 5 sales each" in _text(rv.section_sales(page))
    assert [int(x[c].isna().sum()) for c in ("sold_1M", "sold_3M")] == [1, 3]
    assert ("1 sale is too close to the end of the run to have a month after it and 3 sales are too close to the end of the run to "
            "have 3 months after them") in text
    assert "M&M" not in markup.replace("M&amp;M", "")     # a ticker is escaped
    assert "The most wrong" in text and "The most right" in text


def test_a_run_that_is_not_the_default_says_the_review_days_are_not_tested(page):
    ref = {"built": "2026-12-24", "review_days": {"early": [0, 4], "from": "2009-12-31", "to": "2026-11-30", "as_tested": [0.24, 0.17],
                                                  "to_december": [0.2, 0.18]}}
    text = _text(rv.section_days({**page, "reference": ref}))
    assert "between 17.0% and 24.0% a year" in text and "4 sessions earlier" in text
    assert "This rule was ahead of the rule to December 2026 (sell below the 50D EMA, keep to rank 40) on 1 of the 2 days" in text
    assert "Review day This rule Rule to December 2026" in text
    assert re.search(r"Average 20\.5% 19\.0%", text) and re.search(r"Lowest 17\.0% 18\.0%", text)
    other = _text(rv.section_days({**page, "default": False, "reference": None}))
    assert "tested for the default run only" in other and "%" not in other
    assert "not worked out yet for these rules" in _text(rv.section_days({**page, "reference": {"built": "2026-12-20"}}))


def test_the_comparison_is_drawn_from_two_runs(page):
    book = {b.key: b for b in br.books()}[br.TO_DECEMBER]
    mine = page["mine"]
    other = {**mine, "rule": [v ** 1.1 for v in mine["rule"]]}
    parts = rv.compare_parts(br.side_by_side(mine, other), book, "Nifty 500", "keep to rank 40")
    text = _text(parts)
    for word in ("The rule to December 2026 made", "A year, compounded", "Max DD", "Best year", "Worst year", "Rolling 12M ahead of the Nifty 500",
                 "Rolling 3 years ahead of the Nifty 500", "Turnover, one way, a month", "Trades closed", "Average loss", "The rule to December 2026’s lead, pts",
                 "looks better here than it will be", "keep to rank 40"):
        assert word in text, word
    assert [p.kind for p in parts if hasattr(p, "kind")] == ["btgrowth"]
    cannot = [b for b in br.books() if b.why_not]
    assert "Breadth + long lookback cannot be run here: it keeps half its money in cash" in _text(rv.compare_head(cannot))


def test_the_first_line_names_the_caps_set_on_configuration():
    """Requirement row 3: every setting of the run. The two caps come from Configuration and were left out."""
    items = bv.tested_items(SETTINGS, _h())
    assert "at most 5% in a stock when bought" in items and "at most 40% in a sector" in items
    assert "at most 7.5% in a stock when bought" in bv.tested_items({**SETTINGS, "stock_cap": 0.075}, _h())


def test_nothing_runs_until_a_rule_is_picked_and_then_only_the_other_one(monkeypatch):
    """The page's canned run in AppTest. Picking a rule reruns section 10 alone (a fragment), after the probe has put the
    page's functions back: the ones it puts back are this test's."""
    from streamlit.testing.v1 import AppTest

    res, bench = _fake_run()
    asked = []
    monkeypatch.setattr(bv, "_history_bounds", lambda: {"months": []})
    monkeypatch.setattr(bv, "_history_inputs", lambda *_a: _h(close=pd.DataFrame({"A": 1.0}, index=res["equity_curve"].index)))
    monkeypatch.setattr(bv, "fetch_benchmark_history", lambda **_k: bench)
    monkeypatch.setattr(bv, "_run", lambda s, *_a, **_k: asked.append(s) or res)
    bv._derived.clear()
    at = AppTest.from_file(str(Path(__file__).with_name("_backtest_page_probe_app.py")), default_timeout=120).run()
    assert not at.exception, at.exception
    pick = at.selectbox(key="bt_compare")
    assert pick.value is None and not asked and "The rule to December 2026 made" not in _drawn(at)
    label = "The rule to December 2026"
    assert label in pick.options and not any("Breadth" in o for o in pick.options)
    pick.select_index(pick.options.index(label)).run()
    assert not at.exception, at.exception
    assert [(s["exit_ema_period"], s["buffer_n"], s["cost_bps"]) for s in asked] == [(None, 40, 30.0)]
    assert "The rule to December 2026 made" in _drawn(at) and "looks better here than it will be" in _drawn(at)


def _drawn(at) -> str:
    return " ".join(str(getattr(m.proto, "body", "")) for m in at.get("html"))
