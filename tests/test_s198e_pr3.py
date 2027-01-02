"""S198 (e) PR 3: the pages at the January 2027 switch (plan: docs/archive/S198E_PLAN_2026-12-05.md).

- Nano's words follow its newest list's rule (extra_universe.nano_terms): "> ₹2,000 Cr" until the first Ultra Nano Cap
  list is written on 30 Dec, "Ultra Nano Cap" after, with no code change after the 24 Dec freeze.
- D6: a model-book holding off the list its next book is ranked on is a Sell with its reason, on Actions and the
  Dashboard, as the record sells it (backtester._index_mask on rebalance_calendar.member_day).
- D4: Combined ends with December 2026. At the 30 Dec check it has no January book; from January a ?sys=combined
  address opens the 750, the selector no longer offers it, and Portfolio keeps its record, marked ended.
"""
from __future__ import annotations

import html
import inspect
import json
import re
from datetime import date
from types import SimpleNamespace

import pandas as pd
import pytest

from src.engine import extra_universe as xu
from src.engine import rebalance_calendar as rcal
from src.engine import systems
from src.engine import ultra_nano as un
from src.engine.actions import Plan, off_list_reasons
from src.engine.exit_watch import Rules, assess, qualified_ranks
from src.engine.extra_universe import SYSTEM_750, SYSTEM_1000, SYSTEM_COMBINED, SYSTEM_NANO
from src.loaders import extra_universe_loader as xl

CHECK_DEC = pd.Timestamp("2026-12-30")      # signals the January 2027 book (S245)
CHECK_NOV = pd.Timestamp("2026-11-30")


def _text(s: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


@pytest.fixture
def rule(monkeypatch):
    """Set the newest list's rule the pages read (extra_universe_loader.list_rule)."""
    def set_rule(value: str):
        monkeypatch.setattr(xl, "list_rule", lambda path=None: value)
    return set_rule


# ── Names by the list's rule ──────────────────────────────────────────────────


def test_the_floors_in_words_are_the_rules_constants():
    today, ultra = f"₹{int(xu.FLOOR_RUPEES // 1e7):,} Cr", f"₹{int(un.BUY_FLOOR_CR):,} Cr"
    assert (today, ultra) == (xu._TODAY_FLOOR, xu._ULTRA_FLOOR)


def test_nano_is_named_by_its_newest_list(rule):
    from src.ui import screener_table
    from src.ui import watchlist_lines as wl
    from src.ui.views import stock_view

    rule("")
    assert xu.SYSTEM_NAMES[SYSTEM_NANO] == "> ₹2,000 Cr"
    assert xu.UNIVERSE_SHORT[SYSTEM_NANO] == "> ₹2,000 Cr list"
    assert dict(xu.SYSTEM_NAMES) == {SYSTEM_750: "Nifty 750", SYSTEM_1000: "Nifty 1000", SYSTEM_NANO: "> ₹2,000 Cr",
                                     SYSTEM_COMBINED: "Combined", xu.SYSTEM_500: "Nifty 500"}
    rule(xl.ULTRA_NANO)
    assert xu.SYSTEM_NAMES[SYSTEM_NANO] == xu.SYSTEM_NAMES.get(SYSTEM_NANO) == "Ultra Nano Cap"
    assert xu.UNIVERSE_SHORT[SYSTEM_NANO] == "Ultra Nano Cap list"
    assert list(xu.SYSTEM_NAMES) == [SYSTEM_750, SYSTEM_1000, SYSTEM_NANO, SYSTEM_COMBINED, xu.SYSTEM_500]   # the table's order
    assert stock_view.INDEX_NAMES["NANO"] == screener_table.INDEX_NAMES["NANO"] == wl.SYSTEM_TAGS["NANO"] == "Ultra Nano Cap"
    assert stock_view.INDEX_NAMES["NANO250"] == "Nano Cap"                 # the Nifty 1000's other 250 keep theirs
    assert xu.nano_terms()["outside"] == "Nifty 1000"
    assert xu.nano_terms("no such rule") == xu.NANO_TERMS[""]              # an unknown rule keeps today's words
    with pytest.raises(KeyError):
        xu.SYSTEM_NAMES["nope"]


def test_the_rule_and_states_are_read_from_the_newest_list(tmp_path):
    path = tmp_path / "nanocap_membership.json"
    path.write_text(json.dumps({"months": {
        "2026-11-27": {"symbols": ["OLD"], "effective_from": "2026-12-01"},
        "2026-12-30": {"symbols": ["A", "B"], "tracked": ["T"], "rule": "ultra_nano", "effective_from": "2027-01-01"},
    }}), encoding="utf-8")
    assert xl.list_rule(str(path)) == xl.ULTRA_NANO
    assert xl.list_states(str(path)) == {"A": un.ELIGIBLE, "B": un.ELIGIBLE, "T": un.TRACKED}
    assert xl.list_rule(str(tmp_path / "missing.json")) == ""


def test_the_ranking_note_names_both_lists_around_the_switch():
    from src.ui.views import ranking_view
    src = inspect.getsource(ranking_view)
    assert 'NANO_TERMS[""], NANO_TERMS["ultra_nano"]' in src and "SWITCH_BOOK:%B" in src


# ── The member day: Actions reads the record's ───────────────────────────────


def test_the_member_day_is_the_book_months_first_day_from_january_2027():
    assert rcal.member_day(CHECK_NOV) == CHECK_NOV                        # December's book: the signal day
    assert rcal.member_day(CHECK_DEC) == pd.Timestamp("2027-01-01")      # January's (S245)
    assert rcal.member_day(pd.Timestamp("2027-01-28")) == pd.Timestamp("2027-02-01")


def test_the_backtester_and_actions_read_one_member_day():
    from src.engine import backtester
    from src.ui import model_plan
    assert "rebalance_calendar.member_day(" in inspect.getsource(backtester)
    assert "rebalance_calendar.member_day(check)" in inspect.getsource(model_plan.off_list_sells)


# ── D6: the reasons, by system ────────────────────────────────────────────────


def test_each_system_gives_its_own_reason_for_a_holding_off_the_list():
    day = pd.Timestamp("2027-01-01")
    assert off_list_reasons(["X"], SYSTEM_750, day, list_name="750") == {
        "X": "not in Nifty Total Market from 1 Jan 2027"}
    assert off_list_reasons(["X"], SYSTEM_1000, day, list_name="1000") == {"X": "not in the Nifty 1000 from 1 Jan 2027"}
    old = off_list_reasons(["UP", "DOWN"], SYSTEM_NANO, pd.Timestamp("2026-11-30"), list_name="> ₹2,000 Cr list",
                           larger={"UP"})
    assert old == {"UP": "in the 750, so off the > ₹2,000 Cr list from 30 Nov 2026",
                   "DOWN": "off the > ₹2,000 Cr list from 30 Nov 2026"}
    new = off_list_reasons(["UP", "SMALL", "GONE"], SYSTEM_NANO, day, list_name="Ultra Nano Cap list",
                           rule="ultra_nano", larger={"UP"}, states={"SMALL": un.TRACKED})
    assert new == {"UP": "in the Nifty 1000, so off the Ultra Nano Cap list from 1 Jan 2027",
                   "SMALL": f"{un.SOLD_BELOW_FLOOR}, so off the Ultra Nano Cap list from 1 Jan 2027",
                   "GONE": f"{un.SOLD_BELOW_FLOOR}, so off the Ultra Nano Cap list from 1 Jan 2027"}


def _membership(monkeypatch, members_by_day):
    import src.engine.membership as mem
    monkeypatch.setattr(systems, "membership_for", lambda system: {"stub": True})
    monkeypatch.setattr(mem, "members_on", lambda history, day, canonical=False: members_by_day.get(day))


def test_off_list_sells_read_the_list_on_the_member_day(monkeypatch):
    from src.ui import model_plan as mp
    _membership(monkeypatch, {date(2027, 1, 1): {"A"}, date(2026, 11, 30): {"A", "B"}})
    assert mp.off_list_sells(["A", "B"], SYSTEM_1000, CHECK_DEC) == {"B": "not in the Nifty 1000 from 1 Jan 2027"}
    assert mp.off_list_sells(["A", "B"], SYSTEM_1000, CHECK_NOV) == {}
    _membership(monkeypatch, {})
    assert mp.off_list_sells(["A", "B"], SYSTEM_1000, CHECK_DEC) == {}    # an unknown list: never a sale on a guess


def _row(sym, rank, ind="Banks"):
    return {"Symbol": sym, "Rank": rank, "% 50 EMA": 5.0, "% High": -2.0, "Above 50 EMA": True, "% 200 EMA": 9.0, "Above 200 EMA": True, "Near 52W High": True,
            "CMP": 100.0, "Industry": ind, "Short History": "No", "Data Gap": ""}


def test_the_plan_sells_a_holding_off_the_list_and_gives_it_no_place(monkeypatch):
    from src.ui import model_plan as mp
    import src.engine.backtester as bt
    monkeypatch.setattr(bt, "hold_cap_on", lambda *a: False)
    monkeypatch.setattr(mp, "off_list_sells", lambda symbols, system, check: {"OFF": "not in the Nifty 1000 from 1 Jan 2027"})
    rank_df = pd.DataFrame([_row("OFF", 1), _row("H1", 2), _row("B1", 3)])
    book = pd.DataFrame({"Symbol": ["OFF", "H1"], "Weight %": [50.0, 50.0]})
    plan = mp.model_plan(book, {}, rank_df, pd.DataFrame(), None, SYSTEM_1000, CHECK_DEC)
    assert plan.sells[0] == "OFF" and "OFF" not in plan.holds and "OFF" not in plan.buys
    assert plan.off_list == {"OFF": "not in the Nifty 1000 from 1 Jan 2027"}
    assert "H1" in plan.holds


# ── D6 on Actions and the Dashboard ──────────────────────────────────────────


def _actions_plan(**kw):
    from src.ui.views import actions_page as ap
    rank_df = pd.DataFrame([_row("H1", 1), _row("B1", 2)])
    symbols = ["H1", "OFF"]
    base = dict(source="Model book", as_of=pd.Timestamp("2026-12-29"), check=CHECK_DEC, fill=pd.Timestamp("2026-12-31"),
                sessions=1, holiday_note="", sells=["OFF"], buys=["B1"], holds=["H1"], next_in_line=[],
                weights=pd.Series({"H1": 0.5, "B1": 0.5}), assess=assess(rank_df, symbols, Rules()), trails={},
                qrank=qualified_ranks(rank_df), rank_df=rank_df, value=1e6, shares={"OFF": 100}, rules=Rules(),
                off_list={"OFF": "below ₹1,000 Cr, so off the Ultra Nano Cap list from 1 Jan 2027"},
                values={"OFF": 12_345.0})
    base.update(kw)
    return ap.Plan(**base)


def test_actions_sells_a_holding_off_the_list_with_its_reason_and_value():
    from src.ui.views import actions_page as ap
    p = _actions_plan()
    assert ap.sell_rows(p) == [{"s": "OFF", "qty": 100, "amount": 12_345.0}]     # not in the ranking: the book's value
    sell = _text("".join(ap.section_sell(p)))
    assert "below ₹1,000 Cr, so off the Ultra Nano Cap list from 1 Jan 2027" in sell
    hold = _text("".join(ap.section_hold(p)))
    assert "OFF" not in hold and ap.NOT_RANKED_LINE not in hold                  # a sale, not "not ranked"


def test_the_dashboard_lists_a_holding_off_the_list_first_as_a_sell():
    from src.ui.views import dashboard_home_view as dh
    rank_df = pd.DataFrame([_row("H1", 1), _row("H2", 2)])
    a = assess(rank_df, ["H1", "H2", "OFF"], Rules())
    plan = Plan(sells=["OFF"], buys=[], holds=["H1", "H2"], next_in_line=[],
                off_list={"OFF": "in the Nifty 1000, so off the Ultra Nano Cap list from 1 Jan 2027"})
    out = "".join(dh.section_rebalance(a, plan, {}, {}, CHECK_DEC, pd.Timestamp("2026-12-31"), 1, Rules(), 3, "", ""))
    text = _text(out)
    assert "in the Nifty 1000, so off the Ultra Nano Cap list from 1 Jan 2027" in text
    assert text.index("OFF") < text.index("H1")                                  # least room: first
    assert "nan" not in text.split("What happens")[1]
    assert re.search(r'dh-sym"[^>]*>OFF</a>.*?dh-badge dh-down">Sell<', out, flags=re.S)
    # Off the list it is ranked on, the rank does not apply: blank cells (missing_words.NOT_APPLICABLE), not "Out",
    # which says it failed the filters then.
    off_row = re.search(r'>OFF</a>(.*?)dh-badge', out, flags=re.S).group(1)
    assert ">Out<" not in off_row and off_row.count('dh-rk dh-muted"></span>') == 3 and "<img" not in off_row
    assert "Checked at the Wed 30 Dec close, filled Thu 31 Dec." in text


def test_the_sell_tile_says_how_many_leave_the_list():
    from src.ui.views import actions_page as ap
    tile = lambda p: _text("".join(ap.header(p)))  # noqa: E731
    assert "1 leaves the list" in tile(_actions_plan())
    reason = {"OFF": "below ₹1,000 Cr, so off the Ultra Nano Cap list from 1 Jan 2027"}
    both = _actions_plan(sells=["OFF", "H1"], holds=[], off_list=reason)
    assert "1 breaks a sell rule, 1 leaves the list" in tile(both)
    assert "breaks a sell rule at today's close" in tile(_actions_plan(sells=["H1"], holds=[], off_list={}))


# ── D4: Combined ends with December 2026 ─────────────────────────────────────


def test_combined_ends_after_december_2026():
    assert not systems.retired(SYSTEM_COMBINED, date(2026, 12, 31))
    assert systems.retired(SYSTEM_COMBINED, date(2027, 1, 1))
    assert not any(systems.retired(s, date(2027, 6, 1)) for s in (SYSTEM_750, SYSTEM_1000, SYSTEM_NANO))
    assert systems.retired_line(SYSTEM_COMBINED) == ("Combined ended with December 2026; its record stays on Portfolio. "
                                                    "The pages show the Nifty 750.")


def test_combined_has_no_rebalance_at_the_30_dec_check(monkeypatch):
    from src.ui import model_plan as mp
    from src.ui.views import actions_page as ap
    line = systems.no_rebalance_line(SYSTEM_COMBINED, CHECK_DEC)
    assert line == ("Combined ends with December 2026, so there is no rebalance on 30 Dec. From 1 Jan the pages show "
                    "the Nifty 750; its record stays on Portfolio.")
    assert systems.no_rebalance_line(SYSTEM_COMBINED, CHECK_NOV) == ""
    assert systems.no_rebalance_line(SYSTEM_NANO, CHECK_DEC) == ""
    book = pd.DataFrame({"Symbol": ["A", "B"], "Weight %": [50.0, 50.0]})
    plan = mp.model_plan(book, {}, pd.DataFrame([_row("C", 1)]), pd.DataFrame(), None, SYSTEM_COMBINED, CHECK_DEC)
    assert (plan.sells, plan.buys, plan.holds, plan.ended) == ([], [], ["A", "B"], line)
    p = _actions_plan(sells=[], buys=[], holds=["H1"], off_list={}, ended=line)
    assert _text(ap.title(p)) == "Nothing to sell or buy: the record ends 31 Dec."          # S305
    assert ap.subtitle(p) == line
    head = _text("".join(ap.header(p)))
    assert "Next rebalance the record ends with Dec 2026" in head and "sessions away" not in head


def test_combined_in_december_keeps_a_holding_past_a_sell_rule_in_hold():
    # S305, owner approved 16 Dec 2026 ("Approved everything"): Combined makes no 30 Dec rebalance, so a holding past
    # a sell rule is not sold. Before, the Sell tile said "none breaks a sell rule" while Hold rows said "Sold if
    # unchanged" (live 16 Dec: ABDL, SPECTRUM, RAYMOND, SSWL). The page now says the record ends 31 Dec.
    from src.engine.exit_watch import SELL
    from src.ui.views import actions_page as ap
    rank_df = pd.DataFrame([_row("H1", 1), {**_row("PAST", 2), "% 50 EMA": -3.0, "Above 50 EMA": False, "% 200 EMA": -3.0, "Above 200 EMA": False}])
    p = _actions_plan(sells=[], buys=[], holds=["H1", "PAST"], off_list={}, rank_df=rank_df,
                      ended=systems.no_rebalance_line(SYSTEM_COMBINED, CHECK_DEC), qrank=qualified_ranks(rank_df),
                      assess=assess(rank_df, ["H1", "PAST"], Rules()), weights=pd.Series({"H1": 0.5, "PAST": 0.5}))
    assert ap.record_end(p) == pd.Timestamp("2026-12-31")
    head = _text("".join(ap.header(p)))
    assert "Sell 0 the record ends 31 Dec; no sale" in head and "breaks a sell rule" not in head
    assert "Buy 0 no January book" in head and "best qualified" not in head
    assert "Hold 2 1 past a sell rule" in head
    assert '<span class="dh-k-s dh-watch">1 past a sell rule</span>' in "".join(ap.header(p))      # flagged, not grey
    hold = _text("".join(ap.section_hold(p)))
    assert "Past a sell rule · record ends 31 Dec" in hold and "Sold if unchanged" not in hold
    assert "closest to a sell rule first" in hold and "closest to a sale first" not in hold
    # a system that trades at the check keeps its words
    live = _actions_plan()
    assert ap.status_label(live, SELL) == "Sold if unchanged" and "closest to a sale first" in _text("".join(ap.section_hold(live)))
    assert "best qualified, not held" in _text("".join(ap.header(live)))


def test_actions_draws_only_the_holdings_when_there_is_no_rebalance():
    import inspect
    from src.ui.views import actions_page as ap
    src = inspect.getsource(ap.render)
    assert "if p.ended:" in src and "emit(section_hold(p))" in src


def test_combined_at_the_30_dec_check_links_to_the_750s_trades():
    # Owner, 5 Dec 2026, on Combined's Actions page at the 30 Dec check: "Leave out + 750 link". The trade sections
    # stay out; one line under the subtitle says the 750 trades there from its own book and links to its plan.
    from src.ui.views import actions_page as ap
    line = systems.successor_line(SYSTEM_COMBINED, CHECK_DEC)
    assert line == ("The Nifty 750 does trade at the 30 Dec check. Its sells and buys are worked from the Nifty 750's "
                    "own book, not Combined's.")
    assert systems.successor_line(SYSTEM_COMBINED, CHECK_NOV) == ""
    assert systems.successor_line(SYSTEM_750, CHECK_DEC) == "" and systems.successor_line(SYSTEM_NANO, CHECK_DEC) == ""
    p = _actions_plan(sells=[], buys=[], holds=["H1"], off_list={},
                      ended=systems.no_rebalance_line(SYSTEM_COMBINED, CHECK_DEC), successor=line)
    head = "".join(ap.header(p))
    # the 750 is the default system: the bare address opens it, where page_href would keep ?sys=combined
    assert '<a class="dh-link" href="actions" target="_self">' in head
    assert f"{line} The Nifty 750's trades at this check, on Actions →" in _text(head)
    assert ap.successor(_actions_plan()) == "" and "dh-link" not in "".join(ap.header(_actions_plan()))
    assert "successor=successor_line(system, check) if getattr(plan, \"ended\", \"\") else \"\"" in inspect.getsource(ap.gather)


def test_the_dashboard_drops_the_check_and_fill_when_there_is_no_rebalance():
    from src.ui.views import dashboard_home_view as dh
    rank_df = pd.DataFrame([_row("H1", 1)])
    plan = Plan(sells=[], buys=[], holds=["H1"], next_in_line=[],
                ended=systems.no_rebalance_line(SYSTEM_COMBINED, CHECK_DEC))
    out = "".join(dh.section_rebalance(assess(rank_df, ["H1"], Rules()), plan, {}, {}, CHECK_DEC,
                                       pd.Timestamp("2026-12-31"), 1, Rules(), 1, "", ""))
    assert "Checked at" not in _text(out) and "Rank: how today’s rule ranks" in _text(out)


def test_the_dashboard_says_combined_has_no_rebalance():
    from src.ui.views import dashboard_home_view as dh
    rank_df = pd.DataFrame([_row("H1", 1)])
    line = systems.no_rebalance_line(SYSTEM_COMBINED, CHECK_DEC)
    plan = Plan(sells=[], buys=[], holds=["H1"], next_in_line=[], ended=line)
    out = "".join(dh.section_rebalance(assess(rank_df, ["H1"], Rules()), plan, {}, {}, CHECK_DEC,
                                       pd.Timestamp("2026-12-31"), 1, Rules(), 1, "", ""))
    assert line in _text(re.search(r'<h2 id="s-next"[^>]*>(.*?)</h2>', out, flags=re.S).group(1))


def test_the_selector_stops_offering_combined_in_january():
    from src.ui.views.config_view import system_options
    assert system_options(True, True, date(2026, 12, 31)) == [SYSTEM_750, SYSTEM_1000, SYSTEM_NANO, SYSTEM_COMBINED]
    assert system_options(True, True, date(2027, 1, 1)) == [SYSTEM_750, SYSTEM_1000, SYSTEM_NANO]
    assert system_options(False, False, date(2027, 1, 1)) == [SYSTEM_750]


def test_a_combined_address_opens_the_750_once_with_its_line(monkeypatch):
    import streamlit as st
    from src.ui import system_param as sp
    state = {}
    monkeypatch.setattr(st, "session_state", state)
    monkeypatch.setattr(st, "query_params", {"sys": SYSTEM_COMBINED})
    monkeypatch.setattr(systems, "retired", lambda system, today=None: system == SYSTEM_COMBINED)
    assert sp.current() == SYSTEM_750
    assert sp.retired_choice() == SYSTEM_COMBINED and sp.retired_choice() == ""    # the line shows once
    assert sp.current() == SYSTEM_750 and sp.retired_choice() == ""
    src = open("app.py", encoding="utf-8").read()
    assert "system_param.retired_choice()" in src and "st.info(retired_line(_ended))" in src


def _portfolio_systems(monkeypatch, as_of):
    import src.engine.track_record as tr
    import src.ui.views.track_record_view as trv
    from src.ui.views import portfolio_page as pp
    frozen_to = pd.Period(as_of, "M") - 1          # every live system's ledger frozen to last month
    span = lambda lo, hi: [str(m) for m in pd.period_range(lo, hi, freq="M")]   # noqa: E731
    months = {SYSTEM_750: span(systems.inception(SYSTEM_750), frozen_to), SYSTEM_1000: span("2026-11", frozen_to),
              SYSTEM_NANO: span("2026-10", frozen_to), SYSTEM_COMBINED: span("2026-10", "2026-12")}
    monkeypatch.setattr(systems, "ledger_path", lambda sid: sid)
    monkeypatch.setattr(tr, "load_ledger", lambda path, inception: {"months": {m: {"strategy": 0.01} for m in months.get(path, ())}})
    monkeypatch.setattr(trv, "record_mtd", lambda *a, **k: {})
    monkeypatch.setattr(trv, "comparison_price_frame", lambda *a, **k: None)
    market = pd.Series(100.0, index=pd.bdate_range("2026-09-01", as_of))
    return pp, pp._systems(None, None, SYSTEM_750, market, pd.Timestamp(as_of))


def test_portfolio_keeps_combineds_row_marked_ended_outside_the_window(monkeypatch):
    pp, rows = _portfolio_systems(monkeypatch, "2027-02-10")
    by = {r[0]: r for r in rows[1:]}
    n, sub, mtd, common, own, started = by["Combined"]
    assert sub == "ended Dec 2026" and mtd is None and own is not None and started == "Oct 2026"
    assert common is not None                       # Nov-Dec, the window's months it traded
    assert "joins" not in started
    page = SimpleNamespace(systems=rows, as_of=pd.Timestamp("2027-02-10"))
    text = _text("".join(pp.section_systems(page)))
    assert "Combined ended Dec 2026: its figures run to then" in text
    assert "too young" not in text


def test_portfolio_does_not_mark_combined_ended_in_december(monkeypatch):
    _, rows = _portfolio_systems(monkeypatch, "2026-12-10")
    assert {r[0]: r[1] for r in rows[1:]}["Combined"] == ""


# ── Portfolio: a holding off the list (S198 (e) D6) ─────────────────────────


def _off_list_book():
    book = pd.DataFrame({
        "Symbol": ["KEEP", "LEFT"], "Industry": ["Chemicals", "Textiles"],
        "Entry Date": [pd.Timestamp("2026-12-01")] * 2, "Entry Price": [100.0, 50.0],
        "Entry Weight %": [50.0, 50.0], "Weight %": [50.0, 50.0], "Price Now": [110.0, 40.0],
    })
    book.attrs["fill_date"] = "2026-12-01"
    book.attrs["as_of"] = "2026-12-03"
    return book


def _days():
    return pd.to_datetime(["2026-11-30", "2026-12-01", "2026-12-02", "2026-12-03"])


def test_held_prices_add_only_the_books_names_the_frame_lacks():
    from src.ui.book_series import held_prices

    page = pd.DataFrame({"KEEP": [99.0, 101.0, 105.0, 110.0]}, index=_days())
    stored = pd.DataFrame({"LEFT": [49.0, 52.0, 45.0, 40.0], "OTHER": [1.0] * 4}, index=_days())
    got = held_prices(page, _off_list_book(), stored=stored)
    assert list(got.columns) == ["KEEP", "LEFT"]          # OTHER is not held: never added
    assert got.loc["2026-12-01", "LEFT"] == 52.0
    full = pd.DataFrame({"KEEP": [1.0] * 4, "LEFT": [2.0] * 4}, index=_days())
    assert held_prices(full, _off_list_book(), stored=stored) is full   # nothing lacking: the frame as given


def test_portfolio_sizes_and_labels_a_holding_off_the_list_as_the_record_does(monkeypatch):
    from src.loaders import nse_classification
    from src.ui.book_series import held_prices
    from src.ui.views.portfolio_view import build_portfolio_tracker

    monkeypatch.setattr(nse_classification, "fetch_sector_map", lambda: {})
    monkeypatch.setattr(xl, "fetch_company_names", lambda: {})

    rank = pd.DataFrame({"Symbol": ["KEEP"], "Industry": ["Specialty Chemicals"], "Company Name": ["Keep Ltd"],
                         "Rank": [3]})
    page = pd.DataFrame({"KEEP": [99.0, 101.0, 105.0, 110.0]}, index=_days())
    both = page.assign(LEFT=[49.0, 52.0, 45.0, 40.0])
    stored = both[["LEFT"]]
    whole = build_portfolio_tracker(_off_list_book(), rank, 1_000_000, both).set_index("Symbol")
    got = build_portfolio_tracker(_off_list_book(), rank, 1_000_000,
                                  held_prices(page, _off_list_book(), stored=stored)).set_index("Symbol")
    # Sized at its 1 Dec fill (52), not its entry price (50), as when the frame carries it.
    assert got.loc["LEFT", "Shares"] == whole.loc["LEFT", "Shares"]
    assert got.loc["LEFT", "Shares"] != build_portfolio_tracker(
        _off_list_book(), rank, 1_000_000, page).set_index("Symbol").loc["LEFT", "Shares"]
    # The ranking's label for a ranked name, the record's own group for the one it no longer lists; never "–".
    assert got.loc["KEEP", "Sector / Industry"] == "Specialty Chemicals"
    assert got.loc["LEFT", "Sector / Industry"] == "Textiles"
    assert got.loc["LEFT", "Company"] == "LEFT"           # in no list either: the symbol


def test_a_holding_off_the_list_reads_nses_sector_before_the_records_group(monkeypatch):
    from src.loaders import nse_classification
    from src.ui.views.portfolio_view import build_portfolio_tracker

    monkeypatch.setattr(nse_classification, "fetch_sector_map", lambda: {"LEFT": "Healthcare"})
    monkeypatch.setattr(xl, "fetch_company_names", lambda: {"LEFT": "Left Mills Ltd", "KEEP": "Wrong Name"})
    book = _off_list_book().assign(Industry=["Chemicals", "Pharmaceuticals"])
    rank = pd.DataFrame({"Symbol": ["KEEP"], "Company Name": ["Keep Ltd"], "Industry": ["Chemicals"], "Rank": [3]})
    got = build_portfolio_tracker(book, rank, 1_000_000).set_index("Symbol")
    assert got.loc["LEFT", "Sector / Industry"] == "Healthcare"   # NSE's sector, as the ranked names read
    assert got.loc["LEFT", "Company"] == "Left Mills Ltd"            # its name from NSE's lists
    assert got.loc["KEEP", "Company"] == "Keep Ltd"                  # a ranked name keeps the ranking's, not the lists'


def test_company_names_come_from_the_nifty_1000_and_the_system_list(tmp_path):
    n1000 = tmp_path / "n1000.csv"
    n1000.write_text("Company Name,Industry,Symbol,Series,ISIN Code\nRaymond Ltd.,Capital Goods,RAYMOND,EQ,X\n"
                     "Same Ltd.,Textiles,BOTH,EQ,Y\n")
    lst = tmp_path / "list.csv"
    lst.write_text("Symbol,Company Name,Industry\nSBC,SBC Exports Limited,Textiles\nBOTH,Both From List,Textiles\n"
                   "BARE,BARE,Textiles\n")
    got = xl.company_names(str(lst), str(n1000))
    assert got == {"RAYMOND": "Raymond Ltd.", "SBC": "SBC Exports Limited", "BOTH": "Both From List"}


def test_portfolio_gives_a_holding_off_the_list_no_rank_and_does_not_count_it_past_the_line():
    from src.ui.views import portfolio_page

    def row(sym):
        return {"Symbol": sym, "Sector / Industry": "Textiles", "Company": sym, "Entry Date": "2026-12-01",
                "Holding Days": 3, "Shares": 10, "Entry Price": 100.0, "Current Price": 100.0,
                "Current Value (₹)": 1000.0, "Weight %": 50.0, "Day P&L %": 0.0, "P&L since Rebalance (₹)": 0.0,
                "Return since Entry %": 0.0, "Previous Value (₹)": 1000.0, "Value at Rebalance (₹)": 1000.0,
                "Day P&L (₹)": 0.0}
    rank = pd.DataFrame([{"Symbol": "KEEP", "Rank": 3, "% 50 EMA": 5.0, "% High": -3.0}])
    p = SimpleNamespace(table=pd.DataFrame([row("KEEP"), row("LEFT")]), rank_df=rank,
                        cfg={"high_pct": 0.80, "buffer_n": 40}, industry_state={}, sizes={}, meta={},
                        trails={"KEEP": [5, 4, 3], "LEFT": [None, None, None]}, prices=pd.DataFrame(),
                        as_of=pd.Timestamp("2026-12-03"))
    spec = portfolio_page.holdings_spec(p)
    off = {r["s"]: r["off"] for r in spec["rows"]}
    assert off == {"KEEP": False, "LEFT": True}
    assert spec["foot"]["past_rank"] == 0            # LEFT is sold for the list, not counted past #40
    js = (portfolio_page.ROOT / "static/dash_charts.js").read_text(encoding="utf-8")
    assert spec["foot"]["left"] == 1 and spec["text"]["left"] == "Left"
    assert "const rkh = r => h.off ? '' : rk(r);" in js and "${h.off ? esc(s.text.left) : rk(h.rn)}" in js
    assert "${F.left ? `<span class=\"ss\">${F.left} ${esc(L.left_n)}</span>` : ''}" in js
    page = (portfolio_page.ROOT / "src/ui/views/portfolio_page.py").read_text(encoding="utf-8")
    assert "“Left”: the stock has left the system’s list, so the ranking no longer measures it" in page  # the note


def test_the_size_line_has_no_leading_dot_when_the_sector_has_no_strength_reading():
    """SHUKRAPHAR on the switched copy: "Health Technology" has no NSE-sector strength, so the line under the sector
    read "· Ultra Nano Cap". The dot now goes only between a strength word and a size."""
    from src.ui.views import portfolio_page

    t = pd.DataFrame([{"Symbol": "LONE", "Sector / Industry": "Health Technology", "Company": "LONE",
                       "Entry Date": "2026-12-01", "Holding Days": 3, "Shares": 10, "Entry Price": 100.0,
                       "Current Price": 100.0, "Current Value (₹)": 1000.0, "Weight %": 100.0, "Day P&L %": 0.0,
                       "P&L since Rebalance (₹)": 0.0, "Return since Entry %": 0.0, "Previous Value (₹)": 1000.0,
                       "Value at Rebalance (₹)": 1000.0, "Day P&L (₹)": 0.0}])
    p = SimpleNamespace(table=t, rank_df=pd.DataFrame([{"Symbol": "LONE", "Rank": 7, "% 50 EMA": 1.0, "% High": -2.0}]),
                        cfg={"high_pct": 0.80, "buffer_n": 40}, industry_state={}, sizes={"LONE": "ultra_nano"},
                        meta={}, trails={"LONE": [9, 8, 7]}, prices=pd.DataFrame(), as_of=pd.Timestamp("2026-12-03"))
    (r,) = portfolio_page.holdings_spec(p)["rows"]
    assert r["status"] == "" and r["size"]
    js = (portfolio_page.ROOT / "static/dash_charts.js").read_text(encoding="utf-8")
    assert "${h.status && h.size ? ' · ' : ''}${h.size ? esc(h.size) : ''}" in js
    assert "${h.size ? ' · ' + esc(h.size) : ''}" not in js


def test_a_holding_off_the_list_keeps_its_sector_on_actions_and_the_dashboard(monkeypatch):
    """The switched preview: Actions' "The book after the trades" read 11 holdings (53.4%) as "Other", and the
    Dashboard's section 6 left them out. Both now read NSE's sector, as Portfolio does."""
    from src.loaders import nse_classification
    from src.ui.views import actions_page, dashboard_home_view

    monkeypatch.setattr(nse_classification, "fetch_sector_map", lambda: {"LEFT": "Capital Goods"})
    p = SimpleNamespace(rank_df=pd.DataFrame([{"Symbol": "KEEP", "Industry": "Textiles"}]))
    assert actions_page._ind(p, "KEEP") == actions_page.short("Textiles")
    assert actions_page._ind(p, "LEFT") == actions_page.short("Capital Goods")
    assert actions_page._ind(p, "NONE") == ""                       # still "Other" in the after table

    industry = pd.Series({"KEEP": "Textiles"})
    tracker = pd.DataFrame({"Symbol": ["KEEP", "LEFT", "NONE"], "Sector / Industry": ["Textiles", "Capital Goods", "–"]})
    got = dashboard_home_view.book_industry(pd.Series(["KEEP", "LEFT", "NONE"]), industry, tracker)
    assert list(got) == ["Textiles", "Capital Goods", "–"]
    assert list(dashboard_home_view.book_industry(pd.Series(["KEEP", "LEFT"]), industry, None)) == ["Textiles", "–"]


def test_other_systems_rankings_leave_out_combined_from_january():
    """Rehearsal 1, 2 Jan: a stock page offered "See it in Combined →", which opens the 750 once Combined has ended,
    and an unranked stock read "Ranks 12 in Combined", a ranking no page shows."""
    order = (SYSTEM_750, SYSTEM_NANO, SYSTEM_1000, SYSTEM_COMBINED)
    assert systems.others_running(SYSTEM_750, order, date(2026, 12, 31)) == [SYSTEM_NANO, SYSTEM_1000, SYSTEM_COMBINED]
    assert systems.others_running(SYSTEM_750, order, date(2027, 1, 1)) == [SYSTEM_NANO, SYSTEM_1000]
    assert systems.others_running(SYSTEM_NANO, order, date(2027, 1, 2)) == [SYSTEM_750, SYSTEM_1000]
    src = open("app.py", encoding="utf-8").read()
    body = src[src.index("def _other_rankings"):src.index("def _page_watchlist")]
    assert "others_running(system, (SYSTEM_750, SYSTEM_NANO, SYSTEM_1000, SYSTEM_COMBINED))" in body
