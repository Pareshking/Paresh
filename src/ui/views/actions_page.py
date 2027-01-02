"""Actions, rebuilt from docs/ACTIONS_REQUIREMENTS.md (S151, owner 20 Nov 2026).

What the record would do at the next rebalance on today's closes: what to sell and
why, what to buy and how much, which holds are close to a line, and what could still
change before the close that counts. The plan is the Dashboard's (`src/ui/model_plan`),
the ranks are the one rank among the qualified on every page, and the model book's
amounts are its value today (`src/ui/book_series`), the figure Portfolio shows.
"""
from __future__ import annotations

import html
from dataclasses import dataclass, field

import numpy as np
import pandas as pd
import streamlit as st

from src.engine import book_exposure as bx
from src.engine.exit_watch import RANK_SCALE, CLEAR, SELL, STATUS_LABEL, UNKNOWN, WATCH, Rules, assess, nearest_rule, qualified_ranks, rules_at
from src.engine.track_record import live_config_at
from src.engine.extra_universe import SYSTEM_750, SYSTEM_NAMES
from src.ui.system_param import stock_href
from src.ui import formats as _fmt
from src.ui import missing_words as mw
from src.ui import page_kit as kit
from src.ui.formats import price as _fmt_price
from src.ui.formats import tone
from src.ui.views.dashboard_home_view import HOME_CSS, emit, html_of
from src.ui.views.portfolio_page import PF_CSS, pf_head, pf_kpis, pf_sec, dshort, short
from src.engine.exit_watch import WATCH_EMA_CUSHION, WATCH_HIGH_CUSHION   # the Watch margins, not retyped (S264 C08-001)
from src.loaders.app_pack import resolve as _pack
from src.core.logger import logger

e = html.escape


@dataclass
class Plan:
    """Everything the page draws, gathered once (for tests and the requirements check)."""
    source: str                       # "Model book" or "My holdings"
    as_of: pd.Timestamp
    check: pd.Timestamp
    fill: pd.Timestamp
    sessions: int
    holiday_note: str
    sells: list
    buys: list
    holds: list
    next_in_line: list
    weights: pd.Series
    assess: pd.DataFrame
    trails: dict
    qrank: pd.Series
    rank_df: pd.DataFrame
    value: float | None               # the book's value today (model book) or the capital box (yours)
    shares: dict = field(default_factory=dict)      # model book: shares held now
    since: dict = field(default_factory=dict)       # return since entry, fraction
    held_since: dict = field(default_factory=dict)
    buy_limit: str = ""               # which of the record's two limits set a buy's size
    rules: Rules = field(default_factory=Rules)
    now_weights: pd.Series = field(default_factory=lambda: pd.Series(dtype=float))   # the book as it stands
    sizes: dict = field(default_factory=dict)        # symbol -> one of book_exposure.SIZES, from NSE lists today
    events: list = field(default_factory=list)       # (date, symbol, role, what) before the fill
    events_note: str = ""                            # how far ahead each source reaches
    board_missing: bool = False                      # the board-meeting file could not be read (S351 row 7)
    swaps: object = None                             # engine.swap_evidence.SwapEvidence
    uninvested: float | None = None                  # model book: rupees not invested today (Portfolio's figure)
    old: dict = field(default_factory=dict)          # symbol -> the date of its close, when the day has none (⏸, S272)
    off_list: dict = field(default_factory=dict)     # model book: holdings off the next book's list -> why (S198 (e) D6)
    values: dict = field(default_factory=dict)       # model book: each holding's value today, ₹ (Portfolio's figure)
    ended: str = ""                                  # model book: the system ends before this book (S198 (e) D4)
    successor: str = ""                              # with ended: the 750 trades at this check, from its own book
    record_last: pd.Timestamp | None = None          # model book: the record's last day when it ends (Combined)


def _price(rank_df: pd.DataFrame) -> pd.Series:
    return pd.to_numeric(rank_df.drop_duplicates("Symbol").set_index("Symbol").get("CMP"), errors="coerce")


def buy_rows(p: Plan) -> list[dict]:
    px = _price(p.rank_df)
    out = []
    for s in p.buys:
        w = float(p.weights.get(s, 0.0))
        price = px.get(s)
        target = None if p.value is None else p.value * w
        qty = None if target is None or price is None or pd.isna(price) or price <= 0 else int(target // price)
        # Amount is what the order costs, whole shares at today's price, so the tile, the h1 and the cash after the
        # trades add one figure (S264 C08-003; owner, 11 Dec 2026: "Shares × Price"). Nano Cap's showed the target,
        # ₹4,43,745, beside 830 shares at ₹534, ₹4,43,220.
        amount = None if qty is None else qty * float(price)
        out.append({"s": s, "w": w, "price": price, "target": target, "amount": amount, "qty": qty})
    return out


def sell_rows(p: Plan) -> list[dict]:
    px = _price(p.rank_df)
    out = []
    for s in p.sells:
        qty = p.shares.get(s)
        price = px.get(s)
        amount = None if qty is None or price is None or pd.isna(price) else qty * float(price)
        # A holding off the list is not in today's ranking, so it has no price there: its value is the book's own
        # (S198 (e) D6), the figure Portfolio shows.
        out.append({"s": s, "qty": qty, "amount": p.values.get(s) if amount is None else amount})
    return out


def basket(p: Plan) -> pd.DataFrame:
    """Kite basket rows: the model book's sells with its share counts, then the buys."""
    rows = []
    for r in sell_rows(p):
        if r["qty"]:
            rows.append({"Instrument": r["s"], "Exchange": "NSE", "Order Type": "MARKET", "Action": "SELL",
                         "Quantity": int(r["qty"]), "Price": 0, "ProductType": "CNC", "TriggerPrice": 0})
    for r in buy_rows(p):
        if r["qty"]:
            rows.append({"Instrument": r["s"], "Exchange": "NSE", "Order Type": "MARKET", "Action": "BUY",
                         "Quantity": int(r["qty"]), "Price": 0, "ProductType": "CNC", "TriggerPrice": 0})
    return pd.DataFrame(rows)


def _lakh(v: float) -> str:
    # In lakh and crore, as written before 22 Nov (owner, 22 Nov 2026: "₹34,05,000" was "completely opposite").
    # "Cr", never "crore" spelled out (glossary 5, owner 23 Nov 2026); half away from zero (glossary 12). The
    # band is chosen on the rounded figure and the sign goes before the ₹ (formats.lakh, S264 C08-004).
    return _fmt.lakh(v)


def _qplace(p, s: str) -> str:
    """The qualified place, "#3"; "–" for a name with none, where "#0" was printed (S264 C08-011)."""
    q = p.qrank.get(s)
    return "–" if q is None or pd.isna(q) else f"#{int(q)}"


def _rk(v) -> str:
    return "Out" if v is None else f"#{v}"


def _ind(p: Plan, s: str) -> str:
    r = p.rank_df.drop_duplicates("Symbol").set_index("Symbol")
    ind = str(r["Industry"].get(s) or "") if "Industry" in r and s in r.index else ""
    if not ind:
        # A holding the ranking no longer lists (it left the list, S198 (e) D6) reads NSE's sector, as on Portfolio:
        # the Sell table names it, and "The book after the trades" does not count it as "Other" (on the switched
        # preview 11 holdings, 53.4% of the book, read "Other", and Capital Goods read +4.9 pts for a fall).
        from src.loaders.nse_classification import fetch_sector_map

        ind = fetch_sector_map().get(s.upper(), "")
    return short(ind)


def _name(p: Plan, s: str) -> str:
    # ⏸ beside a stock priced at an earlier close, the Screener's mark; its date on hover (S272, owner 4 Dec 2026).
    mark = _fmt.old_close_mark(p.as_of, p.old[s]) if s in p.old else ""
    return (f'<th scope="row"><a class="ac-sym" href="{stock_href(s)}" target="_self">{e(s)}</a>{mark}'
            f'<span class="dh-side ac-ind">{e(_ind(p, s))}</span></th>')


# ── Sections ────────────────────────────────────────────────────────────────


def header(p: Plan) -> list:
    a = p.assess.set_index("Symbol") if len(p.assess) else pd.DataFrame()
    n_watch = sum(1 for s in p.holds if s in a.index and a.loc[s, "status"] == WATCH)
    sell_amt = sum(r["amount"] or 0 for r in sell_rows(p))
    buy_amt = sum(r["amount"] or 0 for r in buy_rows(p))
    breaks = "breaks" if len(p.sells) == 1 else "break"
    sold = f"{breaks} a sell rule at {close_words(p)}" if p.sells else "none breaks a sell rule"
    n_off = sum(1 for s in p.sells if s in p.off_list)  # a holding off the next book's list (S198 (e) D6)
    if n_off:
        n_rule = len(p.sells) - n_off
        left = f"{n_off} leave{'s' if n_off == 1 else ''} the list"
        sold = left if not n_rule else f"{n_rule} break{'s' if n_rule == 1 else ''} a sell rule, {left}"
    bought, held = "best qualified, not held", f"{n_watch} close to a rule" if n_watch else "all clear of the rules"
    # Combined in December: no 30 Dec rebalance, so a holding past a sell rule stays in Hold, not sold (S305).
    n_past = sum(1 for s in p.holds if s in a.index and a.loc[s, "status"] == SELL) if p.ended else 0
    if p.ended:
        sold, bought = f"the record ends {dshort(record_end(p))}; no sale", "no January book"
        held = (f"{n_past} past a sell rule" + (f", {n_watch} close to one" if n_watch else "")) if n_past else held
    cells = [("Sell", str(len(p.sells)), "dh-down" if p.sells else "", sold, "dh-muted",
              f"{_lakh(sell_amt)} to sell" if sell_amt else ""),
             ("Buy", str(len(p.buys)), "dh-up" if p.buys else "", bought, "dh-muted",
              f"{_lakh(buy_amt)} to buy" if buy_amt else ""),
             ("Hold", str(len(p.holds)), "", held, "dh-watch" if n_watch or n_past else "dh-muted", ""),
             ("Next rebalance", f"{p.check:%a} {dshort(p.check)}", "",
              (f"checked at the {dshort(p.check)} close" if checked(p) else f"{p.sessions} session{'s' if p.sessions != 1 else ''} away")
              + f" · fills {p.fill:%a} {dshort(p.fill)}", "dh-muted", p.holiday_note)]
    if p.ended:                                       # Combined at the 30 Dec 2026 check: no January book (S198 (e) D4)
        cells[-1] = ("Next rebalance", mw.NOT_APPLICABLE, "", f"the record ends with {p.check:%b %Y}", "dh-muted", "")
    return [f'<div class="pf-head"><p class="pf-kick">Actions</p><h1 class="pf-title">{title(p, sell_amt, buy_amt)}</h1>'
            f'<p class="pf-sub">{e(subtitle(p))}</p>{successor(p)}',
            pf_kpis(cells, "pf-four"), "</div>"]


def successor(p: Plan) -> str:
    """Combined at the 30 Dec 2026 check (S198 (e) D4) draws no trade; the line under the subtitle says the Nifty 750
    does trade there, from its own book, and links to its plan (owner, 5 Dec 2026: "Leave out + 750 link"). The 750
    is the default system, so the bare address opens it: page_href would keep Combined."""
    if not p.successor:
        return ""
    link = f"The {SYSTEM_NAMES[SYSTEM_750]}'s trades at this check, on Actions"
    return f'<p class="pf-sub">{e(p.successor)}</p><a class="dh-link" href="actions" target="_self">{e(link)} →</a>'


def _count(n: int, word: str, first: bool = False) -> str:
    """"2 sells", "1 sell", "No sells" / "no buys" (S203 ac.head.1; rule 11: a count is a figure)."""
    return f"{'No' if first else 'no'} {word}s" if n == 0 else f"{n} {word}{'' if n == 1 else 's'}"


def title(p: Plan, sell_amt: float = 0.0, buy_amt: float = 0.0) -> str:
    """The h1 (S203 ac.head.1): the trades at the check, named "check" as on the Dashboard and Portfolio, then
    the money in a sentence of its own. The two counts are the verdict phrases, sells in rust and buys in
    blue (S219 2); a zero side stays in ink."""
    check = dshort(p.check)
    if p.ended:     # Combined in December (S198 (e) D4): no check at all, so not "No trade at the 30 Dec check" (S305)
        return e(f"Nothing to sell or buy: the record ends {dshort(record_end(p))}.")
    if not p.sells and not p.buys:
        return (e(f"No trade at the {check} check: ") + kit.verdict("every holding is clear of the sell rules", True)
                + ".")
    sells = kit.verdict(_count(len(p.sells), "sell", first=True), False if p.sells else None)
    buys = kit.verdict(_count(len(p.buys), "buy"), True if p.buys else None)
    money = [f"{_lakh(v)} {side}" for v, side in ((sell_amt, "out"), (buy_amt, "in")) if v]
    # Not "filled" before the close that fills them: on the evening of the check that read as done (S384). The
    # Dashboard's words since S284.
    done = pd.Timestamp(p.as_of).normalize() >= pd.Timestamp(p.fill).normalize()
    when = f", filled at the {dshort(p.fill)} close." if done else f"; they fill at the {dshort(p.fill)} close."
    return (f"{sells} and {buys}" + e(f" at the {check} check{when}")
            + (e(f" {' and '.join(money)}.") if money else ""))


def checked(p: Plan) -> bool:
    """The check evening (S284): the data's last close is the check's, so the list is final and only the fill
    prices are still to come. "If today's prices hold" and "what could still change" read wrong until the fill."""
    return p.sessions == 0


def _record_last(system: str) -> pd.Timestamp | None:
    """The last day of a system's record (31 Dec 2026 for Combined), or None while it runs."""
    from src.engine.systems import last_month
    last = last_month(system)
    return None if last is None else last.end_time.normalize()


def record_end(p: Plan) -> pd.Timestamp:
    """The last day of a record that ends before this check's book: 31 Dec for Combined (S305). The record holds its
    last month to that day's close; the book the check would strike is never bought. On the 31 Dec night the next
    check is 28 Jan's, whose month end read "the record ends 31 Jan" (S309 L9): the record's own last month wins."""
    end = pd.Timestamp(p.check) + pd.offsets.MonthEnd(0)
    return min(end, p.record_last) if p.record_last is not None else end


def close_words(p: Plan) -> str:
    """The close the sells are read at: "today's close", or once checked the check's by its date. On the fill day,
    before its close, the data still ends at the check and readers are placing orders (S245), so "today's" is wrong."""
    return f"the {dshort(p.check)} close" if checked(p) else "today's close"


def subtitle(p: Plan) -> str:
    """What the plan is and the condition it rests on, as one sentence (S203 ac.head.2; the check evening, S284).
    A record that ends at this check says so first (S198 (e) D4): Combined has no book to trade."""
    if p.ended:
        return p.ended
    if checked(p):
        return (f"What the model book trades at the {dshort(p.fill)} close, ranked at the {dshort(p.check)} close."
                if p.source == "Model book" else
                f"Your holdings under the record's rules, ranked at the {dshort(p.check)} close.")
    return ("What the model book would trade at the next rebalance, if today's prices hold." if p.source == "Model book"
            else "Your holdings under the record's rules, if today's prices hold.")


def section_change(p: Plan) -> list:
    """Row 25: what could still change before the close that counts. On the check evening (S284) that close is
    in: the list is final, so the near-rule holdings and the next in line give way to one sentence, and the
    corporate actions before the fill stay."""
    events = [f'<div class="dh-cap ac-cap"><b>Results and corporate actions before the fill</b><span>to {dshort(p.fill)}</span></div>',
              _events_html(p), f'<p class="dh-note">{e(p.events_note)}</p>']
    if checked(p):
        return pf_sec([pf_head("ac-change", "What could still change", f"before the {dshort(p.fill)} fill"),
                       f'<p class="ac-none">{e(checked_line(p))}</p>', *events])
    a = p.assess.set_index("Symbol") if len(p.assess) else pd.DataFrame()
    close = [(s, a.loc[s, "why"]) for s in p.holds if s in a.index and a.loc[s, "status"] == WATCH]
    # cm.rule.4-6 are sentences now: each item ends with a full stop (S203 ac.chg.1).
    items = "".join(f'<li><b>{e(s)}</b> {e(str(w))}.</li>' for s, w in close) or "<li>No holding is close to a sell rule.</li>"
    nxt = " · ".join(e(s) for s in p.next_in_line[:4]) or "–"
    return pf_sec([pf_head("ac-change", "What could still change", f"before the {dshort(p.check)} close"),
                 f'<div class="dh-pair"><div><div class="dh-cap ac-cap"><b>Holdings close to a sell rule</b><span>could still change to a sale</span></div>'
                 f'<ul class="ac-list">{items}</ul></div>'
                 f'<div><div class="dh-cap ac-cap"><b>Next in line</b><span>would come in if a buy drops out or another holding breaks a rule</span></div>'
                 f'<p class="ac-next">{nxt}</p></div></div>', *events])


def checked_line(p: Plan) -> str:
    """The check evening's sentences (S284): the list is set; only the fill's prices are still to come."""
    return (f"The list is set: it was ranked at the {dshort(p.check)} close. Only the prices change before the trades "
            f"fill at the {dshort(p.fill)} close. Results and corporate actions before then are below.")


def _events_html(p: Plan) -> str:
    if p.events:
        rows = "".join(f'<li><b>{e(sym)}</b> ({e(role)}) {e(what)}, {dshort(d)}</li>' for d, sym, role, what in p.events)
        return f'<ul class="ac-list">{rows}</ul>'
    said = mw.no_events("any holding, sell or buy", p.fill, board_missing=p.board_missing)
    return f'<p class="ac-none">{e(said)}</p>'


def section_after(p: Plan) -> list:
    """Row 27: the book's sector and size after the trades, against now."""
    if not len(p.weights):
        return []
    ind = lambda s: _ind(p, s) or "Other"   # noqa: E731
    now = p.now_weights.groupby(p.now_weights.index.map(ind)).sum() * 100
    aft = p.weights.groupby(p.weights.index.map(ind)).sum() * 100
    names = sorted(set(now.index) | set(aft.index), key=lambda k: (-max(now.get(k, 0), aft.get(k, 0)), k))
    rows = "".join(f'<tr><th scope="row">{e(k)}</th><td class="dh-num">{_fmt.fixed(now.get(k, 0), 1)}%</td><td class="dh-num dh-b">{_fmt.fixed(aft.get(k, 0), 1)}%</td>'
                   f'<td class="dh-num {tone(aft.get(k, 0) - now.get(k, 0))}">{_fmt.signed(aft.get(k, 0) - now.get(k, 0))}</td></tr>' for k in names)
    sz = lambda w: w.groupby(w.index.map(lambda s: p.sizes.get(s, "Other"))).sum() * 100   # noqa: E731
    sn, sa = sz(p.now_weights), sz(p.weights)
    srows = "".join(f'<tr><th scope="row">{e(_fmt.size(k))}</th><td class="dh-num">{_fmt.fixed(sn.get(k, 0), 1)}%</td><td class="dh-num dh-b">{_fmt.fixed(sa.get(k, 0), 1)}%</td>'
                    f'<td class="dh-num {tone(sa.get(k, 0) - sn.get(k, 0))}">{_fmt.signed(sa.get(k, 0) - sn.get(k, 0))}</td></tr>'
                    for k in bx.SIZES if sn.get(k, 0) or sa.get(k, 0))
    # Cash in rupees, the figure Portfolio shows: uninvested now; after, plus the sells and less the buys' amounts
    # (whole shares, the total the header shows).
    if p.value and p.uninvested is not None:
        after_cash = p.uninvested + sum(r["amount"] or 0 for r in sell_rows(p)) - sum(r["amount"] or 0 for r in buy_rows(p))
        cash_now, cash_after = p.uninvested / p.value * 100, max(0.0, after_cash) / p.value * 100
    else:
        cash_now, cash_after = max(0.0, 100 - float(p.now_weights.sum()) * 100), max(0.0, 100 - float(p.weights.sum()) * 100)
    head = ('<thead><tr><th scope="col">{0}</th><th scope="col" class="dh-num">Now</th><th scope="col" class="dh-num">After</th>'
            '<th scope="col" class="dh-num">Change, pts</th></tr></thead>')
    return pf_sec([pf_head("ac-after", "The book after the trades", "sector and size, now and after the trades"),
                 f'<div class="dh-pair"><div class="dh-scroll"><table class="dh-tab dh-tab-s ac-tab">{head.format("Sector")}<tbody>{rows}</tbody></table></div>'
                 f'<div class="dh-scroll"><table class="dh-tab dh-tab-s ac-tab">{head.format("Size")}<tbody>{srows}'
                 f'<tr><th scope="row">Cash</th><td class="dh-num">{_fmt.fixed(cash_now, 1)}%</td><td class="dh-num dh-b">{_fmt.fixed(cash_after, 1)}%</td>'
                 f'<td class="dh-num">{_fmt.signed(cash_after - cash_now)}</td></tr></tbody></table></div></div>',
                 f'<p class="dh-note">{now_after_note(p.source)} Size by NSE’s index lists today: Large Cap is the Nifty 100, Mid Cap the Nifty Midcap 150, '
                 'Small Cap the Nifty Smallcap 250, Micro Cap the Nifty Microcap 250; Nano Cap the Nifty 1000’s other 250 and Ultra Nano Cap '
                 f'anything outside the Nifty 1000 (our own groups, not NSE indices). {_fmt.PTS_NOTE}</p>'])


def now_after_note(source: str) -> str:
    """What the Now and After columns hold. For My holdings the page knows the names, not the share counts, so Now is
    an equal weight, and says so (S264 C08-005: it read "each stock at its weight today")."""
    if source == "My holdings":
        return ("Now: your holdings at equal weight (your share counts are not known). After: the weights the rules "
                "set at the rebalance.")
    return ("Now: each stock at its weight today, after it has moved since the last fill. After: the weights the "
            "record strikes at the rebalance.")


def section_sell(p: Plan) -> list:
    if not p.sells:
        # The head says it; the note repeated the tile's "none breaks a sell rule" (S203 ac.sell.1, §2).
        return pf_sec([pf_head("ac-sell", "Sell", f"none at {close_words(p)}")])
    a = p.assess.set_index("Symbol")
    rows = ""
    for r in sell_rows(p):
        s = r["s"]
        ret = p.since.get(s)
        why = p.off_list.get(s) or (a.loc[s, "why"] if s in a.index else "")
        rows += (f'<tr>{_name(p, s)}<td>{e(str(why))}</td>'
                 f'<td class="dh-num ac-wide">{e(p.held_since.get(s, "–"))}</td>'
                 f'<td class="dh-num {tone(None if ret is None else ret)}">{_fmt.pct(ret)}</td>'
                 f'<td class="dh-num">{"–" if r["qty"] is None else f"{r['qty']:,}"}</td>'
                 f'<td class="dh-num">{"–" if r["amount"] is None else _fmt.inr(r["amount"])}</td></tr>')
    note = ("Sell in full. The basket carries these sells with the model book's share counts."
            if p.source == "Model book" else "Sell in full. Your share counts are not known, so the basket has no sells.")
    return pf_sec([pf_head("ac-sell", "Sell", f"{len(p.sells)} at {close_words(p)}"),
                 '<div class="dh-scroll"><table class="dh-tab dh-tab-s ac-tab"><thead><tr><th scope="col">Holding</th>'
                 '<th scope="col">The rule it broke</th><th scope="col" class="dh-num ac-wide">Held since</th>'
                 '<th scope="col" class="dh-num">Since entry</th><th scope="col" class="dh-num">Shares</th>'
                 f'<th scope="col" class="dh-num">Amount</th></tr></thead><tbody>{rows}</tbody></table></div>',
                 f'<p class="dh-note">{e(note)} <span class="ac-phone">On a wider screen each row also shows when it was bought.</span></p>'])


def no_buy_line(p: Plan) -> str:
    """Why there is no buy, one cause each (S203 ac.buy.1): every place taken, or no stock that passes both
    filters outside the book."""
    outside = set(p.qrank.index) - set(p.holds) - set(p.sells)
    if outside:
        return "No stock that passes both filters is free to buy: every place is taken."
    return "No stock that passes both filters is outside the book."


def amounts_line(p: Plan) -> str:
    """What a buy's amount is (S203 ac.buy.2): whole shares at today's price, within its target weight (S264 C08-003).
    The book's value in whole rupees, the form Portfolio shows for the same figure (S154, one form per figure; number
    audit rule 1), not the draft's "₹1.02 Cr"."""
    if p.source == "Model book":
        return ("Amounts are the whole shares that fit in the record's target weight of the model book's value today"
                + ("" if p.value is None else f", {_fmt.inr(p.value)},") + " at today's price.")
    return ("Amounts are the whole shares that fit in each buy's target weight"
            + ("" if p.value is None else f" of {_fmt.inr(p.value)}, the capital in the Kite basket box,")
            + " at today's price.")


def kite_caption(p: Plan) -> str:
    """The Kite basket's caption (S203 ac.kite.1)."""
    if p.source == "My holdings":
        return "Buy orders only, each at its target weight of the capital above; your share counts are not known."
    return ("The model book's sell orders, with its share counts, and its buy orders, each at the record's "
            "target weight of the book's value today" + ("." if p.value is None else f", {_fmt.inr(p.value)}."))


def _gap_phrase(v: float, what: str) -> str:
    """"ahead by 3.1 points" / "behind by 0.5 points" / "level with Nifty Total Market" (0.0, S203 rule 4).
    The words carry the sign: "beat … by −0.5 points" had no branch for a loss (dash.flow.8's fault)."""
    if _fmt.reads_zero(v):
        return f"level with {what}"
    return f"{'ahead' if v > 0 else 'behind'} by {_fmt.fixed(abs(v))} points"


def swaps_sentences(ev) -> list[str]:
    """What swaps have added so far, a sentence per idea, numbers in figures (S203 ac.buy.4)."""
    tm = "Nifty Total Market"
    first = _gap_phrase(ev.buy_1m, tm)
    buys = f"{ev.buys} buy{'' if ev.buys == 1 else 's'} {'was' if ev.buys == 1 else 'were'}"
    out = [f"In their first month, the record's {buys} {first}{'' if first.startswith('level') else ' on ' + tm} on average."]
    sold = f"{ev.sold} stock{'' if ev.sold == 1 else 's'} it sold {'was' if ev.sold == 1 else 'were'}"
    out.append(f"The {sold} {_gap_phrase(ev.sold_1m, tm)} in the month after the sale.")
    if ev.buy_3m is not None and ev.sold_3m is not None:
        out.append(f"Over 3 months: {_fmt.signed(ev.buy_3m)} against {_fmt.signed(ev.sold_3m)} points.")
        # Measured over the month but not over 3 months: in the month's figures, not in these (S264 C05-045).
        if um3 := tuple(getattr(ev, "unmeasured_3m", ()) or ()):
            out.append(f"{', '.join(um3)} could not be measured over the 3 months after the trade and "
                       f"{'is' if len(um3) == 1 else 'are'} left out of the figures over 3 months.")
    k = int(ev.rebought)
    out.append(f"None of the {ev.sold} sold was bought back within 2 months." if k == 0 else
               f"{k} of the {ev.sold} sold {'was' if k == 1 else 'were'} bought back within 2 months.")
    un = tuple(getattr(ev, "unpriced", ()) or ())
    if un:
        out.append(f"{', '.join(un)} {'has' if len(un) == 1 else 'have'} no price here and "
                   f"{'is' if len(un) == 1 else 'are'} left out.")
    # A trade whose month has passed but could not be measured left the averages unnamed (S264 C05-045).
    if um := tuple(x for x in (getattr(ev, "unmeasured", ()) or ()) if x not in un):
        out.append(f"{', '.join(um)} could not be measured over the month after the trade and "
                   f"{'is' if len(um) == 1 else 'are'} left out.")
    return out


def swaps_html(parts) -> str:
    """`parts`: `swap_evidence.by_part`'s (name, evidence): the worked-out months and the live ones apart, never
    one figure (S351 row 8)."""
    if not parts:
        return ""
    body = "".join(
        f'<p><b>{e(name)}, '
        + (f"{ev.first:%b %Y}" if ev.first.to_period("M") == ev.last.to_period("M") else
           f"{ev.first:%b %Y} to {ev.last:%b %Y}")
        + f'.</b> {e(" ".join(swaps_sentences(ev)))}</p>' for name, ev in parts)
    return (f'<div class="ac-ev"><b>What swaps have added so far.</b> The first list’s purchases are left out: '
            f'they replaced nothing.{body}<span class="dh-muted">A short record, measured on the record itself, before '
            'costs, with overlapping windows; evidence, not proof.</span></div>')


def section_buy(p: Plan) -> list:
    if not p.buys:
        # The evidence is the record's, not tonight's buys: it stays when there is nothing to buy (1 Dec 2026,
        # a book with no trade dropped it and ACTIONS_REQUIREMENTS row 29 failed).
        # On the check evening the names ranked next are here too: "What could still change" no longer lists them (row 9).
        return pf_sec([pf_head("ac-buy", "Buy", "none"), f'<p class="dh-note">{e(no_buy_line(p))}</p>',
                       next_row(p) if checked(p) else "", swaps_html(p.swaps)])
    r = p.rank_df.drop_duplicates("Symbol").set_index("Symbol")
    rows = ""
    for b in buy_rows(p):
        s = b["s"]
        hi = pd.to_numeric(r["% High"].get(s), errors="coerce") if "% High" in r else np.nan
        m3 = pd.to_numeric(r["3M Return"].get(s), errors="coerce") * 100 if "3M Return" in r else np.nan
        m6 = pd.to_numeric(r["6M Return"].get(s), errors="coerce") * 100 if "6M Return" in r else np.nan
        rows += (f'<tr>{_name(p, s)}<td class="dh-num">{_qplace(p, s)}</td>'
                 f'<td class="dh-num">{"–" if b["price"] is None or pd.isna(b["price"]) else _fmt_price(b['price'])}</td>'
                 f'<td class="dh-num ac-wide {tone(m3)}">{_fmt.pct(None if pd.isna(m3) else m3, fraction=False)}</td>'
                 f'<td class="dh-num ac-wide {tone(m6)}">{_fmt.pct(None if pd.isna(m6) else m6, fraction=False)}</td>'
                 f'<td class="dh-num ac-wide">{_fmt.from_high(hi)}</td>'
                 f'<td class="dh-num ac-wide">{_fmt.fixed(b["w"], 1, fraction=True)}%</td>'
                 f'<td class="dh-num dh-b">{"–" if b["amount"] is None else _fmt.inr(b["amount"])}</td>'
                 f'<td class="dh-num">{"–" if b["qty"] is None else f"{b['qty']:,}"}</td></tr>')
    base = amounts_line(p)
    evid = swaps_html(p.swaps)
    return pf_sec([pf_head("ac-buy", "Buy", "best qualified, not held"), evid,
                 '<div class="dh-scroll"><table class="dh-tab dh-tab-s ac-tab"><thead><tr><th scope="col">Stock</th>'
                 '<th scope="col" class="dh-num">Qualified</th><th scope="col" class="dh-num">Price</th>'
                 '<th scope="col" class="dh-num ac-wide">3M</th><th scope="col" class="dh-num ac-wide">6M</th>'
                 '<th scope="col" class="dh-num ac-wide">From 52W high</th><th scope="col" class="dh-num ac-wide">Weight</th>'
                 '<th scope="col" class="dh-num">Amount</th><th scope="col" class="dh-num">Shares</th>'
                 f'</tr></thead><tbody>{rows}</tbody></table></div>',
                 f'<p class="dh-note">{e(base)} {e(p.buy_limit)} '
                 '<span class="ac-phone">On a wider screen each row also shows the weight, the 3- and 6-month returns and the distance from the 52-week high.</span></p>',
                 next_row(p)])


def next_row(p: Plan) -> str:
    """The first four stocks ranked below the buys, each with its place."""
    nxt = "".join(f'<a class="dh-pill" href="{stock_href(s)}" target="_self">{_qplace(p, s)} {e(s)}{_fmt.old_close_mark(p.as_of, p.old[s]) if s in p.old else ""}</a>'
                  for s in p.next_in_line[:4])
    return f'<div class="ac-nextrow"><span class="dh-muted">{next_label(p)}</span>{nxt}</div>' if nxt else ""


def next_label(p: Plan) -> str:
    """The names ranked below the buys: a queue while the list can still change, set once checked (S284)."""
    return "Ranked next, not bought" if checked(p) else "Next in line"


NOT_RANKED_LINE = "No sell rule can be checked: the stock is not ranked today."   # the cause (S203 ac.hold.2, R1)
MY_EMPTY = ("Add your holdings above,", "or upload the holdings CSV from Kite, to see what to do with them.")   # ac.empty.1


def hold_note(rules: Rules) -> str:
    """How the Hold table is ordered and what its two cushion columns are (S203 ac.hold.3); the scale and the
    line's percent are read from exit_watch and the record's rules, not typed."""
    gap = f"{(1 - rules.high_pct):.0%}"
    return ("Ordered by the least room on any sell rule; a full rank buffer counts as a "
            f"{RANK_SCALE:.0%} fall. “To {rules.exit_ema}D EMA” and “To −{gap} from 52W high” are how far the price can fall from "
            "today before it crosses that line. Rank 3M · 1M · now: the place among the stocks that pass both filters, "
            "3 months ago, a month ago and now"
            + ("" if rules.exit_ema == 50 else "; now, a holding the sell rules keep is counted too")
            + "; \"Out\" means it does not pass them.")


def status_label(p: Plan, status: str) -> str:
    """The Hold table's status word. "Sold if unchanged" is untrue where the record ends before the check's trades:
    Combined in December makes no 30 Dec rebalance (S305, owner approved 16 Dec 2026)."""
    if p.ended and status == SELL:
        return f"Past a sell rule · record ends {dshort(record_end(p))}"
    return STATUS_LABEL[status]


def section_hold(p: Plan) -> list:
    a = p.assess.set_index("Symbol") if len(p.assess) else pd.DataFrame()
    order = [s for s in p.assess["Symbol"] if s in set(p.holds)] if len(p.assess) else list(p.holds)
    order += [s for s in p.assess["Symbol"] if len(p.assess) and a.loc[s, "status"] == UNKNOWN and s not in order
              and s not in p.off_list]          # a holding off the list is a sale (S198 (e) D6), not a hold
    rows = ""
    for s in order:
        r = a.loc[s]
        tr = p.trails.get(s, [None, None, None])
        status = r["status"]
        word = {SELL: "dh-down", WATCH: "dh-watch", CLEAR: "dh-up", UNKNOWN: "dh-muted"}.get(status, "")
        if status == UNKNOWN:
            rows += (f'<tr>{_name(p, s)}<td class="{word}">{STATUS_LABEL[UNKNOWN]}</td>'
                     f'<td colspan="8" class="dh-muted">{NOT_RANKED_LINE}</td></tr>')
            continue
        q, room = r["Qualified rank"], r["Rank room"]
        buf = "off the list" if pd.isna(q) else (f"{int(room)} to go" if room >= 0 else f"past {p.rules.buffer_n}")
        ema = r["EMA cushion"]
        # Below the average it is sold on but above its 50D EMA, a holding is kept, and its line is the 50D (exit_watch.assess).
        other = "" if r["EMA line"] == f"{p.rules.exit_ema}D EMA" else f" ({r['EMA line']})"
        hi = r["High cushion"]
        ret = p.since.get(s)
        rows += (f'<tr>{_name(p, s)}<td class="{word}">{e(status_label(p, status))}</td>'
                 f'<td class="dh-num ac-trail">{_rk(tr[0])}</td><td class="dh-num ac-trail">{_rk(tr[1])}</td>'
                 f'<td class="dh-num"><b>{_rk(tr[2])}</b></td>'
                 f'<td class="dh-num">{e(buf)}</td>'
                 f'<td class="dh-num {"dh-watch" if pd.notna(ema) and ema < WATCH_EMA_CUSHION else ""}">{"–" if pd.isna(ema) else f"{_fmt.fixed(ema, 1, fraction=True)}%{other}"}</td>'
                 f'<td class="dh-num {"dh-watch" if pd.notna(hi) and hi < WATCH_HIGH_CUSHION else ""}">{"–" if pd.isna(hi) else f"{_fmt.fixed(hi, 1, fraction=True)}%"}</td>'
                 f'<td class="ac-wide">{e(r["why"] or nearest_rule(r, p.rules))}</td>'
                 f'<td class="dh-num {tone(None if ret is None else ret)}">{_fmt.pct(ret)}</td></tr>')
    return pf_sec([pf_head("ac-hold", "Hold", "closest to a sell rule first" if p.ended else "closest to a sale first"),
                 '<div class="dh-scroll"><table class="dh-tab dh-tab-s ac-tab"><thead><tr><th scope="col">Holding</th>'
                 '<th scope="col">Status</th><th scope="col" class="dh-num">Rank 3M</th><th scope="col" class="dh-num">1M</th><th scope="col" class="dh-num">Now</th>'
                 f'<th scope="col" class="dh-num">Rank buffer (top {p.rules.buffer_n})</th>'
                 f'<th scope="col" class="dh-num">To {p.rules.exit_ema}D EMA</th>'
                 f'<th scope="col" class="dh-num">To −{(1 - p.rules.high_pct):.0%} from 52W high</th>'
                 '<th scope="col" class="ac-wide">Closest to</th><th scope="col" class="dh-num">Since entry</th>'
                 f'</tr></thead><tbody>{rows}</tbody></table></div>',
                 f'<p class="dh-note">{e(hold_note(p.rules))}</p>'])


def footer(p: Plan) -> list:
    return [f'<p class="dh-foot">{e(_fmt.foot_line(p.rank_df, p.as_of))}</p>']   # one function (S203 cm.foot.1)


AC_CSS = """
.ac-sym{font-family:var(--font-mono);font-weight:600;color:var(--c-ink);text-decoration:none}
.ac-ind{font-weight:400;color:var(--c-muted)}
.old-close{margin-left:4px;font-weight:400;cursor:help}
.ac-tab th[scope=row]{white-space:nowrap}.ac-tab thead th{vertical-align:bottom}
.ac-trail{color:var(--c-muted)}.ac-trail b{color:var(--c-ink)}
.ac-list{margin:0;padding-left:18px;font-size:var(--fs-13)}.ac-list li{margin:2px 0}
.ac-next{margin:0;font-family:var(--font-mono);font-size:var(--fs-13)}
.ac-nextrow{display:flex;flex-wrap:wrap;gap:6px;align-items:center;font-size:var(--fs-13)}
.ac-phone{display:none}
.ac-ev{border-left:3px solid var(--c-up);padding:6px 0 6px 12px;font-size:var(--fs-13);max-width:80ch}
.ac-none{margin:0;font-size:var(--fs-13);color:var(--c-text_2)}
.dh-cap.ac-cap{justify-content:flex-start;column-gap:var(--sp-2)}
@media (max-width:640px){.ac-wide{display:none}.ac-phone{display:inline}}
"""


# ── Gather and render ───────────────────────────────────────────────────────


def gather(source: str, rank_df: pd.DataFrame, adj_close: pd.DataFrame, benchmark_close, system: str,
           my_symbols: list | None = None, my_since: dict | None = None, capital: float | None = None,
           ledger: dict | None = None) -> Plan | None:
    from src.core.market_time import ist_now
    from src.engine import dashboard_insights as di
    from src.engine.systems import successor_line
    from src.engine.actions import plan_rebalance
    from src.loaders.nse_calendar import holiday_caveat
    from src.core.datasets import sessions_between
    from src.ui.views.actions_view import next_rebalance

    # The ranking's session, the header's date: the frame's last row can be a session the vendor is still
    # publishing, which dated the plan a day ahead of the page (S264 C08-006).
    as_of = _fmt.session_of(adj_close) if adj_close is not None and len(adj_close) else pd.Timestamp(ist_now().date())
    check, fill = next_rebalance(as_of)
    cfg, rules = live_config_at(check), rules_at(check)     # the rules that check applies (S329)
    shares, since, held, value, limit, values = {}, {}, {}, capital, "", {}
    if source == "Model book":
        from src.core.config import MODEL_BOOK_CAPITAL
        from src.engine.systems import inception, ledger_path
        from src.engine.track_record import load_ledger
        from src.ui.book_series import book_series
        from src.ui.canonical_book import current_book
        from src.ui.model_plan import model_plan
        book, record = current_book(adj_close, benchmark_close, system)
        if book is None or book.empty:
            return None
        symbols = book["Symbol"].tolist()
        # `ledger`: the finished months of a list whose record has no file yet, as the page counted them (S446)
        counted = {} if ledger is None else {"ledger": ledger}
        plan = model_plan(book, record, rank_df, adj_close, benchmark_close, system, check, **counted)
        ledger = load_ledger(ledger_path(system), inception(system)) if ledger is None else ledger
        series = book_series(book, record, ledger, rank_df, adj_close, benchmark_close, MODEL_BOOK_CAPITAL)
        uninv = None
        if series is not None:
            value = float(series.value)
            uninv = float(series.uninvested)
            # A row with no share count is left out, so its sell shows "–", not a page error (S264 C08-007: a NaN
            # raised IntCastingNaNError here, outside any guard).
            counts = pd.to_numeric(series.table["Shares"], errors="coerce")
            shares = {str(sy): int(n) for sy, n in zip(series.table["Symbol"], counts) if pd.notna(n)}
        since = dict(zip(book["Symbol"], pd.to_numeric(book["Return %"], errors="coerce")))
        held = {s: dshort(d) + f" ’{pd.Timestamp(d):%y}" for s, d in zip(book["Symbol"], pd.to_datetime(book["Entry Date"], errors="coerce"))
                if pd.notna(d)}
        # The book now: each holding's value over the book's value today, Portfolio's Weight column (S154; it read
        # Healthcare 29.5% from the drifted struck weights against Portfolio's 29.4%, found 21 Nov 2026).
        if series is not None and "Current Value (₹)" in series.table:
            cur = pd.to_numeric(series.table["Current Value (₹)"], errors="coerce")
            values = {str(sy): float(v) for sy, v in zip(series.table["Symbol"], cur) if pd.notna(v)}
        if series is not None and "Weight %" in series.table:
            now_w = pd.to_numeric(series.table.set_index("Symbol")["Weight %"], errors="coerce").fillna(0) / 100
        else:
            now_w = pd.to_numeric(book.set_index("Symbol")["Weight %"], errors="coerce").fillna(0) / 100
        try:
            from src.engine import swap_evidence as sw
            from src.loaders import benchmark_indices as bi
            from src.ui.views.portfolio_view import build_portfolio_history
            hist = build_portfolio_history(record, MODEL_BOOK_CAPITAL, ledger, (record or {}).get("live_meta") or {})
            from src.loaders import former_members
            # A name that has since left the list is valued by the record from the former members' file:
            # measured from it too, not dropped (JBCHEPHARM, S193 B).
            swaps = sw.by_part(hist, ledger.get("months", {}), adj_close, bi.series(bi.TOTAL_MARKET),
                               former_members.load())
        except (KeyError, ValueError, OSError) as exc:
            # The paragraph then leaves the Buy section; the log says why (S264 C08-008).
            logger.warning("Actions: swap evidence not built (%s: %s)", type(exc).__name__, exc)
            swaps = None
        if plan.buys:
            limit = buy_limit_line(float(plan.weights.get(plan.buys[0], 0.0)), len(plan.buys), cfg,
                                   freed=float(now_w.reindex(list(plan.sells)).fillna(0).sum()))
    else:
        symbols = list(my_symbols or [])
        if not symbols:
            return None
        plan = plan_rebalance(rank_df, symbols, top_n=len(symbols), buffer_n=rules.buffer_n, exit_ema=rules.exit_ema,
                              stock_cap=float(cfg["stock_cap"]), sector_cap=float(cfg["sector_cap"]))
        since = dict(my_since or {})
        now_w = pd.Series(1.0 / len(symbols), index=symbols)     # your own weights are not known
        uninv = None
        swaps = None
    q = qualified_ranks(rank_df, held=symbols, rules=rules)
    every = sorted(set(symbols) | set(plan.buys))
    sizes, events, events_note = _sizes(every, as_of), *events_before_fill(every, set(plan.sells), set(plan.buys), as_of, fill)
    px = adj_close if adj_close is not None else pd.DataFrame()
    _, trails = di.rank_trails(px, [s for s in symbols if s in px.columns], now=q) if len(px) else ({}, {})
    caveat = " · NSE holidays not yet published" if holiday_caveat(check, fill) else ""
    return Plan(source=source, as_of=as_of, check=check, fill=fill, sessions=sessions_between(as_of, check),
                holiday_note=caveat.strip(" ·"), sells=list(plan.sells), buys=list(plan.buys), holds=list(plan.holds),
                next_in_line=list(plan.next_in_line), weights=plan.weights, assess=assess(rank_df, symbols, rules, day=as_of, no_close_of=getattr(plan, "no_close", ())),
                trails=trails, qrank=q, rank_df=rank_df, value=value, shares=shares, since=since, held_since=held,
                buy_limit=limit, rules=rules, now_weights=now_w, sizes=sizes, events=events, events_note=events_note, board_missing=board_file_missing(), swaps=swaps, uninvested=uninv,
                old=_fmt.old_closes(px, every + list(plan.next_in_line), as_of),
                off_list=dict(getattr(plan, "off_list", {}) or {}), values=values, ended=str(getattr(plan, "ended", "") or ""),
                successor=successor_line(system, check) if getattr(plan, "ended", "") else "",
                record_last=_record_last(system))


def _freed_line(freed: float, bought: float) -> str:
    """What the sells free against what the buys take, in per cent of the book (S351 row 13: it said the buys
    share what the sells free, 4.7%, when 4.9% was freed and the rest stayed as cash)."""
    head = "The record does not trim a kept stock to make room: the sells free "
    f, b = _fmt.fixed(freed), _fmt.fixed(bought)
    tail = ("." if f == b else ", and the rest stays as cash." if freed > bought else
            ", the difference from the cash in the book.")
    return f"{head}{f}% of the book and the buys take {b}%{tail}"


def buy_limit_line(w: float, n_buys: int, cfg: dict, freed: float | None = None) -> str:
    """Why a buy is under the buy size, in three sentences (S203 ac.buy.3). The comparison is each buy against
    the buy size, not the total (S193 B: "13.3% ... less than the 5%"). The buy size and the rule's start are
    read from the record's config (rule 9); without a start date the third sentence is left out. At the buy
    size: no sentence."""
    size = cfg.get("buy_size")
    if size is None or w >= float(size) - 1e-9:
        return ""
    out = [f"Each buy gets {_fmt.fixed(w * 100)}%, less than the {_fmt.fixed(float(size) * 100, 0)}% buy size."]
    out.append("The record does not trim a kept stock to make room." if freed is None else
               _freed_line(freed * 100, w * n_buys * 100))
    if cfg.get("hold_cap_from"):
        out.append(f"This is the six-monthly rule, in force from the {_fmt.date(pd.Timestamp(cfg['hold_cap_from']))} "
                   "rebalance.")
    return " ".join(out)


def record_start_line(system_name: str, inception_month: str) -> str:
    """Before a system's first book (S203 ac.empty.2): the close it is ranked at, read from NSE's calendar
    (the last session of the month before its record starts; from the January 2027 book the second-last,
    S245), and the month its record starts in."""
    from src.engine import rebalance_calendar as rc
    start = pd.Period(inception_month, freq="M")
    signal, _fill = rc.next_rebalance((start - 1).start_time)
    return (f"The {system_name} model book forms at the {_fmt.date(signal)} close; its record starts in "
            f"{start.strftime('%B %Y')}.")


def _sizes(symbols: list, on: pd.Timestamp) -> dict:
    import json
    from pathlib import Path
    from src.engine import book_exposure as bx
    path = Path(__file__).resolve().parents[3] / "data" / "membership_history.json"
    try:
        return bx.size_of(symbols, on, json.loads(Path(_pack(path)).read_text()))
    except (OSError, ValueError):
        return {}


def board_file_missing() -> bool:
    """NSE's board-meeting file is not there or cannot be used, so "none announced" would not be known (S351 row 7)."""
    from src.engine import results_calendar as rc
    cal = rc.load()
    return cal is None or not len(cal)


def _asked_to(root) -> pd.Timestamp | None:
    """The last day NSE's list of coming actions was asked for; None where the note beside it does not say (S415)."""
    import json
    from pathlib import Path
    try:
        note = json.loads(Path(_pack(root / "data" / "reference" / "nse" / "MANIFEST.json")).read_text())
        on = pd.Timestamp(note["fetched_at_utc"]).tz_localize(None).normalize()
        return on + pd.Timedelta(days=int(note["files"]["corporate_actions_recent.json"]["days_ahead"]))
    except (OSError, ValueError, KeyError, TypeError):
        return None


def events_before_fill(symbols: list, sells: set, buys: set, as_of: pd.Timestamp, fill: pd.Timestamp) -> tuple[list, str]:
    """Board meetings (NSE's calendar) and ex-dates (NSE's corporate actions) from tomorrow to the fill."""
    import json
    from pathlib import Path
    from src.engine import results_calendar as rc
    root = Path(__file__).resolve().parents[3]
    role = lambda s: "to sell" if s in sells else "to buy" if s in buys else "held"   # noqa: E731
    lo, hi = pd.Timestamp(as_of).normalize() + pd.Timedelta(days=1), pd.Timestamp(fill).normalize()
    out = []
    cal = rc.load()
    if cal is not None and len(cal):
        hit = cal[cal["symbol"].isin(symbols) & (cal["date"] >= lo) & (cal["date"] <= hi)]
        out += [(d, sym, role(sym), rc.short_purpose(str(pur))) for sym, d, pur in zip(hit["symbol"], hit["date"], hit["purpose"])]
        cal_last = cal["date"].max()
    else:
        cal_last = None
    try:
        # Through the pack resolver like every other file here (S264 C08-009). The pack does not hold this file
        # today, so resolve() gives back the committed path; it follows the pack if the file joins it.
        ca = pd.DataFrame(json.loads(Path(_pack(root / "data" / "reference" / "nse" / "corporate_actions_recent.json")).read_text()))
        ca["ex"] = pd.to_datetime(ca["exDate"], format="%d-%b-%Y", errors="coerce")
        hit = ca[ca["symbol"].isin(symbols) & (ca["ex"] >= lo) & (ca["ex"] <= hi)]
        out += [(d, sym, role(sym), str(sub)) for sym, d, sub in zip(hit["symbol"], hit["ex"], hit["subject"])]
        # the day it was asked for, not the last ex-date in it: past that nothing was announced, which is no gap (S415)
        ca_last, ca_read = max((d for d in (ca["ex"].max(), _asked_to(root)) if pd.notna(d)), default=None), True
    except (OSError, ValueError, KeyError):
        ca_last, ca_read = None, False
    return sorted(out), events_note(cal_last, ca_last, hi, ca_read)


def events_note(cal_last, ca_last, fill, ca_read: bool = True) -> str:
    """Where the dates before the fill come from and how far each reaches, a sentence per idea (S203 ac.chg.5).
    A missing calendar drops its sentence; an unread corporate-action file says why."""
    out = []
    if cal_last is not None and pd.notna(cal_last):
        out.append(f"Board meetings are from NSE's calendar, announced to {dshort(cal_last)}.")
    else:
        out.append(mw.BOARD_FILE_MISSING)
    if not ca_read:
        out.append("NSE's corporate-action file could not be read just now.")
    elif ca_last is not None and pd.notna(ca_last):
        later = "; later ones are not in yet" if pd.Timestamp(ca_last) < pd.Timestamp(fill).normalize() else ""
        out.append(f"Ex-dates are from NSE's corporate actions, collected to {dshort(ca_last)}{later}.")
    out.append("Dates are as companies announced them and can move.")
    return " ".join(out)


def render(rank_df: pd.DataFrame, adj_close: pd.DataFrame, benchmark_close, system: str = "750",
           model_book_note: str | None = None) -> None:
    from src.core.market_time import ist_now
    from src.ui import holdings_store
    from src.ui import page_kit as kit
    from src.ui.views import actions_view as av
    from src.ui.views.qualified_view import render_qualified_view
    from src.ui.widget_state import remember

    holdings_store.sync()
    st.html(f"<style>{HOME_CSS}{PF_CSS}{AC_CSS}</style>")
    sources = av.SOURCES if model_book_note is None else ["My holdings"]
    top = st.container()        # the title and counts, filled once the plan is known, drawn above the switch
    bar = st.container(horizontal=True, vertical_alignment="center", key="ac_bar")
    with bar:
        source = st.segmented_control("Holdings", sources, default=sources[0], key="xw_source",
                                      label_visibility="collapsed") or sources[0]
    if model_book_note is not None:
        kit.note(mw.NO_MODEL_BOOK, model_book_note, kind="info")   # when the record starts: explains, not a fault
    my_syms, my_since, capital = None, None, None
    if source == "My holdings":
        av._edit_holdings()
        my_syms, my_since = av._my_holdings(rank_df)
        capital = float(av.kite_capital())
    with st.spinner("Loading the plan…"):
        p = gather(source, rank_df, adj_close, benchmark_close, system, my_syms, my_since, capital)
    if p is None:
        if source == "My holdings":
            kit.empty(*MY_EMPTY)
        else:
            kit.empty(mw.NO_MODEL_BOOK, mw.NO_MODEL_BOOK_WHY)   # the sentence Dashboard and Portfolio use (S193 E, R5)
        return
    if source != "My holdings":
        from src.ui.canonical_book import current_book, unpriced_note
        if (note := unpriced_note(current_book(adj_close, benchmark_close, system)[1])) is not None:
            kit.note(*note, kind="warning")
    with bar, st.popover("Kite basket", icon=":material/download:", type="primary"):
        if source == "My holdings":
            cap = float(st.number_input("Capital (₹)", min_value=av.KITE_MIN_CAPITAL, max_value=av.KITE_MAX_CAPITAL,
                                        step=100_000, value=av.kite_capital(), key=av.KITE_CAPITAL_KEY,
                                        help="Your account's size; each buy is its target weight of it."))
            remember(av.KITE_CAPITAL_KEY, int(cap))
            if cap != p.value:
                p.value = cap
        kit.caption(kite_caption(p))
        orders = basket(p)
        st.download_button("Download basket CSV", orders.to_csv(index=False).encode(), f"kite_actions_{ist_now():%Y%m%d}.csv",
                           "text/csv", type="primary", key="dl_actions_basket", icon=":material/download:", disabled=orders.empty)
    with top:
        emit(header(p))
    if p.ended:     # no rebalance: what could change, the trades and the book after them are not drawn (S198 (e) D4)
        emit(section_hold(p))
    else:
        emit(section_change(p) + section_sell(p) + section_buy(p) + section_after(p) + section_hold(p))
    with st.expander("Buy candidates · the qualified list", expanded=False):
        render_qualified_view(rank_df, adj_close, p.qrank)
    emit(footer(p))


__all__ = ["render", "gather", "basket", "Plan", "html_of"]
