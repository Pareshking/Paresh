"""The Backtest page's sections on the rule itself, and its plain words (S329; docs/BACKTEST_REQUIREMENTS.md
rows 34 to 39). User, 24 Dec 2026: "You are free to upgrade our backtest page, add small explanations also so reader can
understand output". The reader is a private investor.

  the sales     every sell rule a sold stock had broken, and what it did next beside its replacements (in 6)
  rolling       every 12-month, 3-year and 5-year period of the run (in 3, beside the years)
  review days   the same rule on another day of the month, beside the rule to December 2026 (in 4; stored weekly, the default run only)
  7             another rule on the same list, days and costs: nothing runs until the reader picks one

Figures: src/engine/backtest_rules.py. One function a section, its data in, its parts out (PAGE_DESIGN 2b); the page
(backtest_view) places them. `READ` holds the one or two sentences under every section's heading, old and new.
"""
from __future__ import annotations

import html

import numpy as np
import pandas as pd
import streamlit as st

from src.core.config import RISK_FREE_RATE
from src.engine import backtest_page as bp
from src.engine import backtest_rules as br
from src.engine import rebalance_calendar
from src.engine.backtester import IndexListMissing
from src.ui import formats as _fmt
from src.ui import page_kit as kit
from src.ui import record_line
from src.ui.views import backtest_view as bv
from src.ui.views.dashboard_home_view import Chart, Cols, emit

e = html.escape
# Combinations of rules with fewer sales than this share one row: "right 100% of the time" of one sale says nothing.
FEW_SALES = 5

# Under each section's heading: what the figures tell, and how to read them.
READ = {
    "lead": "What ₹100 would have become under this rule and in the index, over the same days. The lead is the gap between "
            "the two yearly returns.",
    "falls": "How deep the bad stretches went and how long they lasted. A max drawdown of 30% means ₹100 at the peak had "
             "become ₹70 at the lowest point.",
    "years": "One row for each calendar year. Count the years ahead as well as the size of the lead: one very good year can "
             "carry an average.",
    "depends": "The same rule run again with one thing changed each time. If a small change moves the result a lot, the "
               "result rests on that choice.",
    "trust": "What could make this history look better than real trading would have been. “Checked” means the test deals "
             "with it; a soft spot, or a check not made, is a reason to trust the figures less.",
    "trades": "A trade is one stock from the day it was bought to the day it was sold. A rule can lose on half its trades and "
              "still gain, if the winners are much larger than the losers.",
    "sales": "A sale was right when the stocks bought in its place did better over the next month. At 50% the rule did no "
             "better than a coin toss.",
    "rolling": "Not one start and one end, but every period of 12 months, 3 years and 5 years in the run. The worst one is what "
               "a holder who began in the wrong month got.",
    "days": "The rule reads its stocks once a month, on its review day. A result worth trusting should be about the same "
            "whichever day of the month that is.",
    "compare": "Pick a rule: it runs on the same list, days, cost and caps as the run above, and the two are set side by side.",
}

RULES_CSS = """
.bt-read{margin:0;font-size:var(--fs-15);color:var(--c-text_2);max-width:80ch}
.bt-words{margin:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:12px 32px;padding:8px 0}
.bt-words dt{font-weight:600;font-size:var(--fs-13)}.bt-words dd{margin:2px 0 0;font-size:var(--fs-13);color:var(--c-text_2)}
.bt-t th.bt-over{text-align:center;border-bottom:1px solid var(--c-rule_soft)}
.bt-t tr.bt-all th,.bt-t tr.bt-all td{border-top:1px solid var(--c-ink);font-weight:600}
.bt-t tbody th.bt-wrap{white-space:normal;min-width:140px}.bt-t .bt-gap{padding-left:26px}.bt-t td.bt-names{white-space:normal;min-width:170px}
.bt-wide thead th{vertical-align:bottom}.bt-days thead th.dh-num{white-space:normal;min-width:76px;max-width:96px}
@media (max-width:640px){.bt-wide tbody tr:not(.dh-grp-row) th,.bt-wide thead tr:first-child th:first-child{position:sticky;left:0;z-index:1;background:var(--c-white)}
.bt-wide tbody th.bt-wrap{min-width:110px;max-width:130px}}
"""


def read(key: str) -> str:
    return f'<p class="bt-read">{e(READ[key])}</p>'


def words_fold() -> str:
    """"How to read this page": the six words a newcomer needs, in the wording of the Guide where it has them."""
    words = [
        ("Max drawdown", "The deepest fall from a peak to a later low. Tables and tiles write it “Max DD”."),
        ("Sharpe", f"The return above a fixed {RISK_FREE_RATE:.1%} a year, divided by the size of the ups and downs. Higher means "
                   "more return for the same bumps."),
        ("Turnover", "The share of the book replaced at a rebalance, counted one way: 25% means a quarter of the money moved to "
                     "other stocks."),
        ("Basis point (bps)", "A hundredth of a point, used for costs: 30 bps is 0.3%, or ₹30 on ₹10,000."),
        ("Rolling period", "Every stretch of one length in the history, one ending each month, not only the one from the "
                           "first day to the last."),
        ("Review day", f"The day of the month the rule reads its stocks: {rebalance_calendar.TIMING}."),
    ]
    return ('<div class="dh-how"><details class="bt-help"><summary>How to read this page</summary><dl class="bt-words">'
            + "".join(f"<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>" for a, b in words) + "</dl></details></div>")


# ── Was each sale right ───────────────────────────────────────────────────


def rule_names(s: dict, h: dict) -> dict[str, str]:
    """A sell rule in two or three words, with this run's own settings."""
    return {"no_close": "No close that day", "average": f"{s.get('exit_ema_period') or s['ema_period']}D EMA",
            "high": "52-week high", "ath": "All-time high", "index": f"Left the {h['name'].removeprefix('the ')}",
            "floor": "Traded value", "rank": f"Rank past {s['buffer_n']}", "share_line": "Other share line held",
            "sector": "Sector full", "full": "Book full", "other": "Another rule"}


def _rules_words(rules: tuple, names: dict[str, str]) -> str:
    words = [names.get(r, r) for r in rules] or ["Not recorded"]
    return bv._and([words[0]] + [w if w[:1].isdigit() else w[0].lower() + w[1:] for w in words[1:]])


def _rules_note(seen: set[str], s: dict, h: dict) -> str:
    """What each rule in the table means; only the ones that sold something in this run."""
    off = lambda v: f"{_fmt.fixed((1 - v) * 100, 1).removesuffix('.0')}%"  # noqa: E731
    says = {"average": f"<b>{s.get('exit_ema_period') or s['ema_period']}D EMA</b>, its close was below that average",
            "high": f"<b>52-week high</b>, its close was more than {off(s.get('exit_high_pct') or s['high_pct'])} below it",
            "ath": f"<b>all-time high</b>, its close was more than {off(s.get('exit_ath_pct') or s.get('ath_pct') or 1)} below it",
            "rank": f"<b>rank</b>, it passed the other rules but stood below {s['buffer_n']} among the stocks that did",
            "index": f"<b>left the {e(h['name'])}</b>, it was no longer on the list",
            "no_close": "<b>no close</b>, it did not trade that day (taken over, delisted or suspended)",
            "floor": f"<b>traded value</b>, it traded under ₹{h.get('floor') or 0:g} Cr a day",
            "sector": "<b>sector full</b>, better-ranked stocks filled its sector’s share",
            "full": "<b>book full</b>, better-ranked holdings took the places"}
    said = [v for k, v in says.items() if k in seen]
    return ("The rule a stock had broken on the review day: " + "; ".join(said) + ".") if said else ""


def section_sales(f: dict) -> list:
    x: pd.DataFrame = f["sales"]
    kick = bv.sub_kick("Was each sale right")
    if x is None or x.empty:
        return ['<div class="dh-sec">', kick, '<h2 id="s-sales" class="dh-h2 bt-h2s">This run sold nothing, so there is no sale to judge.</h2>',
                "</div>"]
    s, h, bm = f["s"], f["h"], bv._bm(f)
    names = rule_names(s, h)
    counts = x["rules"].value_counts()
    few = {k for k, n in counts.items() if n < FEW_SALES} if (counts < FEW_SALES).sum() > 1 else set()
    rows = br.verdicts(x.assign(rules=[("few",) if r in few else r for r in x["rules"]]) if few else x)
    rows = sorted(rows[:-1], key=lambda v: v.rules == ("few",)) + rows[-1:]
    total = rows[-1]
    m = total.after["1M"]
    if m["n"]:
        h2 = (f"A sale was right {bv._pc(m['right'], 0)} of the time: over the next month the stocks sold "
              f"{'made' if m['sold'] >= 0 else 'lost'} {bv._pc(abs(m['sold']))} and the ones bought in their place "
              f"{'made' if m['new'] >= 0 else 'lost'} {bv._pc(abs(m['new']))}.")
    else:
        h2 = "Every sale of this run is too close to its end to judge."

    def cells(v: br.Verdict) -> str:
        out = [f"{v.n:,}", bv._pc(v.share, 0) if v.share >= 0.005 else "under 1%", bv._pcs(v.ret)]
        for p in br.AFTER:
            a = v.after[p]
            out += [bv._pc(a["right"], 0), bv._pcs(a["sold"]), bv._pcs(a["new"]), bv._pcs(a["index"])]
        return "".join(f'<td class="dh-num{" bt-gap" if i in gap else ""}">{e(c)}</td>' for i, c in enumerate(out))
    gap = {3, 7}                                          # the first column of each period
    body = ""
    for v in rows:
        label = ("All sales" if v is total else f"Other combinations, under {FEW_SALES} sales each" if v.rules == ("few",)
                 else _rules_words(v.rules, names))
        body += f'<tr{" class=bt-all" if v is total else ""}><th scope="row" class="bt-wrap">{e(label)}</th>{cells(v)}</tr>'
    sub = "".join(f'<th scope="col" class="dh-num{" bt-gap" if i in (0, 4) else ""}">{e(c)}</th>'
                  for i, c in enumerate(("Right", "Stock sold", "Bought instead", bm) * 2))
    table = ('<div class="dh-scroll"><table class="dh-tab bt-t bt-wide"><thead><tr><th scope="col" rowspan="2">Sell rules broken</th>'
             '<th scope="col" rowspan="2" class="dh-num">Sales</th><th scope="col" rowspan="2" class="dh-num">Share</th>'
             '<th scope="col" rowspan="2" class="dh-num">Its own trade</th><th scope="colgroup" colspan="4" class="bt-over">Next month</th>'
             f'<th scope="colgroup" colspan="4" class="bt-over">Next 3 months</th></tr><tr>{sub}</tr></thead><tbody>{body}</tbody></table></div>')
    notes = [_rules_note({r for k in counts.index for r in k}, s, h)
             + " A stock that had broken two rules is in the row that names both. Only a stock that passes the other rules has a "
               "rank, so “rank” never stands beside another rule."]
    after = (f"<b>Next month</b> is the {br.AFTER['1M']} sessions after the sale, <b>next 3 months</b> the {br.AFTER['3M']}, close to "
             f"close. “Bought instead” is the average of the stocks bought the same day. “Its own trade” is what the sold stock "
             "had made since it was bought. A stock that stopped trading is counted at its last price. A sale and the purchase "
             f"that replaces it cost about {s['cost_bps']:g} bps together"
             + (" from 2010, and more before," if (h.get("early") or {}).get("costs") else ",") + " which no column counts.")
    chance = br.by_chance(x)
    if chance is not None:
        after += (" Month by month, the gap between the stocks sold and their replacements is small enough to be chance." if chance
                  else " Month by month, the gap between the stocks sold and their replacements is wider than chance usually gives.")
    notes.append(after)
    late = {p: int(x[f"sold_{p}"].isna().sum()) for p in br.AFTER}
    if any(late.values()):
        said = [f"{bv._count(n, 'sale')} {'is' if n == 1 else 'are'} too close to the end of the run to have {w} after "
                f"{'it' if n == 1 else 'them'}" for n, w in ((late["1M"], "a month"), (late["3M"], "3 months")) if n]
        notes.append(" and ".join(said)[:1].upper() + " and ".join(said)[1:] + ": counted under Sales, left out of those columns.")
    return ['<div class="dh-sec">', kick, f'<h2 id="s-sales" class="dh-h2 bt-h2s">{e(h2)}</h2>', read("sales"), table, bv.about(notes[0], notes[1]),
            *(f'<p class="dh-note">{n}</p>' for n in notes[2:]), _extremes(x, names), "</div>"]


def _extremes(x: pd.DataFrame, names: dict[str, str]) -> str:
    """The five sales that were most wrong and the five most right over the next month, with dates and prices."""
    wrong, right = br.extremes(x)
    body = ""
    for title, sub, g in (("The most wrong", "the stock sold went on to do far better than the ones bought in its place", wrong),
                          ("The most right", "the stock sold went on to do far worse", right)):
        if g.empty:
            continue
        body += f'<tr class="dh-grp-row"><th scope="rowgroup" colspan="10">{e(title)}<span class="dh-sub">{e(sub)}</span></th></tr>'
        for r in g.to_dict("records"):
            new = r["instead"]
            who = ", ".join(new[:3]) + (f" and {len(new) - 3} more" if len(new) > 3 else "")
            cells = [_fmt.date(r["bought"]), _fmt.price(r["buy_price"]), _fmt.date(r["sold"]), _fmt.price(r["sell_price"]), bv._pcs(r["ret"]),
                     _fmt.price(r["later_price"]), bv._pcs(r["sold_1M"]), bv._pcs(r["new_1M"])]
            body += (f'<tr><th scope="row">{e(r["symbol"])}<span class="dh-sub">{e(_rules_words(r["rules"], names))}</span></th>'
                     + "".join(f'<td class="dh-num">{e(c)}</td>' for c in cells)
                     + f'<td class="bt-names">{e(who)}</td></tr>')
    if not body:
        return ""
    head = ("Bought", "Price", "Sold", "Price", "Its own trade", "Price a month later", "It then made", "Bought instead made")
    return ('<div class="dh-scroll"><table class="dh-tab bt-t bt-wide"><thead><tr><th scope="col">Five each way, over the next month</th>'
            + "".join(f'<th scope="col" class="dh-num">{e(c)}</th>' for c in head)
            + f'<th scope="col">Bought instead</th></tr></thead><tbody>{body}</tbody></table></div>'
            '<p class="dh-note">Prices are NSE’s closes adjusted for the splits, bonuses and rights issues since, so an old one can '
            'differ from the price of the day. Single cases show how far a sale can go wrong or right, not how often.</p>')


# ── Rolling returns ───────────────────────────────────────────────────────


def _length(years: int) -> str:
    return "12 months" if years == 1 else f"{years} years"


def _months_word(x: dict) -> str:
    return f"the middle half of {len(x['series'])} readings"


def lead_line(line: pd.DataFrame, bm: str) -> list:
    """The lead over the 12 months to each month's end: its usual range shaded, the highest and the lowest named (S342;
    PAGE_DESIGN 2b.3). The lead is the difference of the two returns the chart above it draws."""
    lead = ((line["rule"] - line["index"]) * 100).dropna()
    x = record_line.facts(lead, min_days=2)
    if x is None:
        return []
    pts = lambda v: _fmt.pts(v, fraction=False)  # noqa: E731
    spec = record_line.chart_spec(x, "Lead, pts", pts, yfmt="lead")
    spec |= {"levels": [{"v": 0, "label": "", "color": "muted"}], "height": 210, "years": True}
    # Named in the heading over the chart: on a column's width the band's own label ran into the line.
    spec["bandKey"], spec["bands"][0]["label"] = f"usual range, {pts(x['q25'])} to {pts(x['q75'])}", ""
    now, lo, hi = (record_line.shown_value(pts, x[k]) for k in ("now", "q25", "q75"))
    where = "inside" if lo <= now <= hi else "below" if now < lo else "above"
    return [f'<div class="dh-cap"><b>Its lead over the {e(bm)} in those 12 months</b></div>',
            Chart("lines", {**spec, "range": {"default": "all", "why": "record"}}, {"label": f"This rule’s lead over the {bm} in the 12 months to each month’s end, its usual range shaded, the highest and lowest named"}),
            f'<p class="dh-note">Now {pts(x["now"])}, {where} its usual range of {pts(x["q25"])} to {pts(x["q75"])}, {_months_word(x)}.</p>']


def rolling_parts(f: dict) -> tuple[list, list]:
    """(the column beside the years: the heading and the two charts; what stands under both: the table and its notes)."""
    rows: list[br.Rolling] = f["rolling"]
    kick, bm = bv.sub_kick("Rolling returns"), bv._bm(f)
    if not rows:
        return (['<div class="bt-sub">', kick, '<h2 id="s-rolling" class="dh-h2 bt-h2s">This run is too short to hold a period of 12 months.</h2>',
                 "</div>"], [])
    one = rows[0]
    long = rows[1] if len(rows) > 1 else None
    w = one.rule["worst"]
    h2 = (f"The worst 12 months {'made' if w >= 0 else 'lost'} {bv._pc(abs(w))}"
          + ("." if long is None else
             "; every 3-year period made money." if long.rule["up"] == 1 else
             f"; {bv._pc(long.rule['up'], 0)} of 3-year periods made money."))
    body = ""
    for r in rows:
        body += (f'<tr class="dh-grp-row"><th scope="rowgroup" colspan="6">{e(_length(r.years))}<span class="dh-sub">'
                 f'{r.n:,} periods, {r.separate} that do not overlap</span></th></tr>')
        for name, z in (("This rule", r.rule), (bm, r.index)):
            if z is None:
                continue
            mine = z is r.rule
            cells = [bv._pcs(z["median"]), bv._pcs(z["worst"]), bv._pcs(z["best"]), bv._pc(z["up"], 0), bv._pc(r.ahead, 0) if mine else ""]
            body += (f'<tr><th scope="row"{"" if mine else " class=dh-muted"}>{e(name)}</th>'
                     + "".join(f'<td class="dh-num{" dh-down" if mine and i == 1 and z["worst"] < 0 else ""}">{e(c)}</td>'
                               for i, c in enumerate(cells)) + "</tr>")
    head = ("Median, a year", "Worst, a year", "Best, a year", "Made money", f"Ahead of the {bm}")
    table = ('<div class="dh-scroll"><table class="dh-tab bt-t"><thead><tr><th scope="col">Period</th>'
             + "".join(f'<th scope="col" class="dh-num">{e(c)}</th>' for c in head) + f"</tr></thead><tbody>{body}</tbody></table></div>")
    ends = bv._and([f"the worst {_length(r.years)} ended in {r.rule['worst_end']:%B %Y}" for r in rows])
    last = rows[-1]
    held = bv._and([f"{r.separate} separate period{'' if r.separate == 1 else 's'} of {_length(r.years)}" for r in rows])
    note = (f"<b>The periods overlap.</b> One ends at every month’s last close, so two neighbours of {_length(last.years)} share "
            f"{12 * last.years - 1} of their {12 * last.years} months. This run holds only {held}: read the shares as a picture of this "
            "history, not as odds.")
    line = f["rolling_line"]
    series = [{"name": "This rule", "color": "s-book", "values": [float(v) * 100 for v in line["rule"]], "width": 2},
              {"name": bm, "color": "s-n500" if bm == "Nifty 500" else "s-market", "dash": True, "width": 1.4,
               "values": [None if pd.isna(v) else float(v) * 100 for v in line["index"]]}]
    trows = [[f"{d:%Y-%m-%d}", bv._pcs(r["rule"]), bv._pcs(r["index"]), bv._pts(r["rule"] - r["index"]).replace(" pts", "")]
             for d, r in line.iloc[::-1].iterrows()]
    right = ['<div class="bt-sub">', kick, f'<h2 id="s-rolling" class="dh-h2 bt-h2s">{e(h2)}</h2>', read("rolling"),
             '<div class="dh-cap"><b>Return over the 12 months to each month’s end</b></div></div>',
             Chart("lines", {"dates": [f"{d:%Y-%m-%d}" for d in line.index], "yfmt": "growth", "series": series, "height": 210, "years": True,
                             "range": {"default": "all", "why": "record"}, "levels": [{"v": 0, "label": "", "color": "muted"}]},
                   {"label": f"Return over the 12 months to each month’s end, this rule and the {bm}"}),
             *lead_line(line, bm)]
    said = bv.about("The return over the last 12 months, read again at the end of every month, for this rule and the index; under it, the gap "
                    "between the two.", "Above the dashed line a holder of 12 months had gained, below it lost. Where the rule’s line is under the "
                    "index’s, the last 12 months were behind it.", " bt-one")
    below = ['<div class="dh-sec dh-sec-cont"></div>',
             Cols([table], [f'<div class="bt-notes"><p class="dh-note">{ends[:1].upper() + ends[1:]}. {note}</p>{said}</div>'], (1.12, 1)),
             bv.fold_table("Show the table · 12 months to each month’s end", ["12 months to", "This rule", bm, "Lead, pts"], trows)]
    return right, below


# ── On another day of the month ──────────────────────────────────────────


def _and_days() -> str:
    return bv._and([str(n) for n in br.REVIEW_DAYS if n])


def section_days(f: dict) -> list:
    kick = bv.sub_kick("On another day of the month")
    if not f["default"]:
        return ['<div class="dh-sec">', kick, '<h2 id="s-days" class="dh-h2 bt-h2s">Other review days are tested for the default run only.</h2>',
                read("days"), '<p class="dh-note">The test runs once a week on the settings the page opens on, so there is nothing to show '
                              'for these.</p></div>']
    d = (f.get("reference") or {}).get("review_days") or {}
    mine, before = d.get("as_tested") or [], d.get(br.TO_DECEMBER) or []
    if not mine or len(mine) != len(d.get("early") or []):
        return ['<div class="dh-sec">', kick, '<h2 id="s-days" class="dh-h2 bt-h2s">Other review days are not worked out yet for these rules.</h2>',
                read("days"), f'<p class="dh-note">{e(bv.WEEKLY_TEST)} It runs them on the site’s own day and {_and_days()} sessions '
                              f'earlier, beside the {br.TO_DECEMBER_NAME}.</p></div>']
    lo, hi = min(mine), max(mine)
    h2 = f"On five review days the rule made between {bv._pc(lo)} and {bv._pc(hi)} a year."
    both = len(before) == len(mine)

    pairs = list(zip(d["early"], mine, before if both else [None] * len(mine), strict=True))
    # The days across and the rules down (S342): the two rules of one day stand over each other, and a page's width holds all eight figures.
    heads = ["The site’s own day" if not n else f"{n} sessions earlier" for n, _a, _b in pairs] + ["Average", "Lowest", "Highest"]
    old_name = br.TO_DECEMBER_NAME[0].upper() + br.TO_DECEMBER_NAME[1:]

    def row(name, v):
        cells = [*v, float(np.mean(v)), min(v), max(v)]
        return (f'<tr><th scope="row">{e(name)}</th>'
                + "".join(f'<td class="dh-num{" bt-gap bt-b" if i == len(v) else ""}">{e(bv._pc(x))}</td>' for i, x in enumerate(cells)) + "</tr>")
    body = row("This rule", mine) + (row(old_name, before) if both else "")
    ahead = sum(a > b for _, a, b in pairs) if both else 0
    old = br.TO_DECEMBER_EXIT
    ref = f["reference"]
    note = (f"A year, compounded, from {_fmt.date(d['from'])} to {_fmt.date(d['to'])}. The site’s own day is the month’s "
            "second-last close; each purchase is at the next close. The gap between the lowest and the highest is luck of the "
            "calendar: a rule that leads by less than that on one day has shown little."
            + (f" This rule was ahead of the {br.TO_DECEMBER_NAME} (sell below the {old['exit_ema_period'] or bp.DEFAULT_CONFIG['ema_period']}D EMA, "
               f"keep to rank {old['buffer_n']}) on {ahead} of the {len(mine)} days." if both else "")
            + f" Worked out once a week (run of {_fmt.date(ref['built'])}"
            + (")." if ref.get("long_last_session") == f"{f['long_last']:%Y-%m-%d}" else
               f", on prices to {_fmt.date(ref['long_last_session'])}), so the site’s own day can differ slightly from the figure at the top."
               if ref.get("long_last_session") else ")."))
    return ['<div class="dh-sec">', kick, f'<h2 id="s-days" class="dh-h2 bt-h2s">{e(h2)}</h2>', read("days"),
            '<div class="dh-scroll"><table class="dh-tab bt-t bt-wide bt-days"><thead><tr><th scope="col">Review day</th>'
            + "".join(f'<th scope="col" class="dh-num{" bt-gap" if i == len(mine) else ""}">{e(h)}</th>' for i, h in enumerate(heads))
            + f'</tr></thead><tbody>{body}</tbody></table></div><p class="dh-note">{e(note)}</p></div>']


# ── 7 · Compare with another rule ───────────────────────────────────────────

CAUTION = ("A rule found on this same history looks better here than it will be: it was picked because these years suited it. Only the "
           "months after a rule was fixed test it, and those are on Portfolio.")


def _same_rule(a: dict, b: dict) -> bool:
    flat = lambda s: repr([round(v, 9) if isinstance(v, float) else v for v in _values(bv.engine_kwargs(s))])  # noqa: E731
    return flat(a) == flat(b)


def _values(kw: dict) -> list:
    return [x for k in sorted(kw) for x in (kw[k] if isinstance(kw[k], (tuple, list)) else (kw[k],))]


def with_book(s: dict, book: br.Book) -> dict:
    """The page's settings with the book's in their place: its list, window, cost and caps stay the run's."""
    return {**s, **book.settings}


def choices(s: dict, all_books: list[br.Book] | None = None) -> tuple[list[br.Book], list[br.Book]]:
    """(the books that can run beside this one, the ones that cannot). The rule already on the page is in neither."""
    can, cannot = [], []
    for b in br.books() if all_books is None else all_books:
        if b.why_not:
            cannot.append(b)
        elif b.extra or not _same_rule(with_book(s, b), s):
            can.append(b)
    return can, cannot


def differs(s: dict, book: br.Book, h: dict) -> str:
    """What the other rule does that this run does not, in the words of the "What was tested" line. Each side's selling
    average and distance from the high are written out where the "What was tested" line leaves them as the buying rule's:
    the page opens on a rule with a selling average of its own, and a book without one sells by the buying average (S329)."""
    def said(x: dict) -> list[str]:
        return bv.tested_items({**x, "exit_ema_period": x["exit_ema_period"] or x["ema_period"],
                                "exit_high_pct": x["exit_high_pct"] or x["high_pct"]}, h)
    mine = set(said(s))
    out = [t for t in said(with_book(s, book)) if t not in mine]
    out += [f"{k} {v}" for k, v in book.extra.items()]   # a rule the page has no setting for
    return " · ".join(out)


def compare_parts(pair: dict, book: br.Book, bm: str, what: str) -> list:
    """The two runs side by side, once both are in."""
    a, b, i, name = pair["mine"], pair["other"], pair["index"], book.name
    won, of = pair["years_ahead"], pair["whole_years"]
    if a["a_year"] is None or b["a_year"] is None:
        h2 = "Under 12 months on the same days, so no yearly figure."
    else:
        d = b["a_year"] - a["a_year"]
        gap = ("the same as this rule" if _fmt.reads_zero(d, 1, fraction=True) else
               f"{_fmt.fixed(abs(d), 1, fraction=True)} points {'more' if d > 0 else 'less'} than this rule")
        h2 = f"{name} made {bv._pc(b['a_year'])} a year, {gap}" + (f"; it was ahead in {won} of {of} whole years." if of else ".")

    def year(v):
        return ("–", "") if v is None else (bv._pcs(v[1]), str(v[0]))
    split = pair["split"]
    lines = [("A year, compounded", *(bv._pcs(z["a_year"]) for z in (a, b, i)))]
    if split is not None:
        lines += [(f"A year, to {split - pd.Timedelta(days=1):%b %Y}", *(bv._pcs(z["first"]) for z in (a, b, i))),
                  (f"A year, from {split:%b %Y}", *(bv._pcs(z["second"]) for z in (a, b, i)))]
    lines += [("Max DD", *(bv._pcs(z["max_dd"]) for z in (a, b, i))),
              ("Best year", *(year(z["best"]) for z in (a, b, i))), ("Worst year", *(year(z["worst"]) for z in (a, b, i))),
              (f"Rolling 12M ahead of the {bm}", *(bv._pc(z["ahead_1"], 0) for z in (a, b)), ""),
              (f"Rolling 3 years ahead of the {bm}", *(bv._pc(z["ahead_3"], 0) for z in (a, b)), ""),
              ("Turnover, one way, a month", *("–" if z["turnover"] is None else f"{_fmt.fixed(z['turnover'], 0)}%" for z in (a, b)), ""),
              ("Trades closed", *(f"{z['closed']:,}" if z.get("closed") is not None else "–" for z in (a, b)), ""),
              ("Won", *(bv._pc(z.get("won"), 0) for z in (a, b)), ""), ("Average loss", *(bv._pcs(z.get("avg_loss")) for z in (a, b)), "")]

    def cell(v):
        v, sub = v if isinstance(v, tuple) else (v, "")
        return f'<td class="dh-num">{e(v)}{f"<span class=dh-sub>{e(sub)}</span>" if sub else ""}</td>'
    head = "".join(f'<th scope="col" class="dh-num">{e(c)}</th>' for c in ("This rule", name, bm))
    figures = ('<div class="dh-scroll"><table class="dh-tab bt-t"><thead><tr><th scope="col">On the same days</th>' + head + "</tr></thead><tbody>"
               + "".join(f'<tr><th scope="row" class="bt-wrap">{e(x[0])}</th>' + "".join(cell(v) for v in x[1:]) + "</tr>" for x in lines) + "</tbody></table></div>")
    ybody = ""
    for y, v in a["years"].items():
        o = b["years"].get(y)
        lead = None if o is None else o - v
        ybody += (f'<tr><th scope="row">{y}</th>' + "".join(f'<td class="dh-num">{e(bv._pcs(z))}</td>' for z in (v, o, i["years"].get(y)))
                  + f'<td class="dh-num {bv._t(lead)}">{e(bv._pts(lead).replace(" pts", ""))}</td></tr>')
    years = ('<div class="dh-scroll"><table class="dh-tab bt-t"><thead><tr><th scope="col">Year</th>' + head
             + f'<th scope="col" class="dh-num">{e(name)}’s lead, pts</th></tr></thead><tbody>{ybody}</tbody></table></div>')
    c = pair["curves"]
    ch = bp.weekly_chart(c["mine"], {"other": c["other"], "index": c["index"].dropna()})
    series = [{"name": n, "short": n, "color": col, "values": ch["series"][k], "dd": ch["dd"][k], "width": w, **({"dash": True} if dash else {})}
              for k, n, col, w, dash in (("rule", "This rule", "s-book", 2.2, False), ("other", name, "s-mom50", 1.8, False),
                                         ("index", bm, "s-n500", 1.2, True))]
    top = max(v for x in series for v in x["values"] if v is not None)
    ticks = [t for t in (50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000, 50000) if t <= top * 1.2]
    told = [f"over 12 months it was ahead of this rule in {bv._pc(pair['other_ahead_1'], 0)} of the periods" if pair["other_ahead_1"] is not None else "",
            f"over 3 years in {bv._pc(pair['other_ahead_3'], 0)}" if pair["other_ahead_3"] is not None else ""]
    told = ", ".join(t for t in told if t)
    note = (f"<b>{e(name)}</b> differs from this run in: {e(what)}." + (f" Rolling, {e(told)}." if told else "")
            + f" Both from {_fmt.date(pair['from'])} to {_fmt.date(pair['to'])}, the same list, days, cost and caps. A year of a few months "
              "is in the yearly table and not counted as a year.")
    return ['<div class="dh-sec dh-sec-cont">', f'<h2 class="dh-h2">{e(h2)}</h2>',
            f'<p class="bt-warn">{e(CAUTION)}</p></div>',
            Chart("btgrowth", {"dates": ch["dates"], "series": series, "ticks": ticks, "ddHead": "Below its peak"},
                  {"label": f"Growth of ₹100 on a log scale: this rule, {name} and the {bm}, and how far each sits below its peak"}),
            Cols([figures], [years], (1, 1)), f'<div class="dh-sec dh-sec-cont"><p class="dh-note">{note}</p></div>']


def compare_head(cannot: list[br.Book]) -> list:
    out = ['<div class="dh-sec">', bv._kick("7", "Compare with another rule"),
           '<h2 id="s-compare" class="dh-h2">How would another rule have done on the same days?</h2>', read("compare")]
    if cannot:
        out.append('<p class="dh-note">' + " ".join(f"{e(b.name)} cannot be run here: {e(b.why_not)}." for b in cannot) + "</p>")
    return [*out, "</div>"]


def _option(b: br.Book) -> str:
    if b.key == br.LIVE and b.record:       # one entry for the live rule and the practice record that keeps it
        return f"{b.name} (and the book “{b.record}”)"
    return b.name if not b.record or b.record == b.name else f"{b.name} (the book “{b.record}”)"


@st.fragment
def compare(s: dict, stock_cap: float, sector_cap: float, mine: dict, bm: str) -> None:
    """Section 7. A fragment: picking a rule reruns this section and not the page. It is handed the page's own side of
    the comparison (`mine`, br.pack) and light settings only, and reads the prices again from the page's caches when a
    rule is picked: a fragment keeps its arguments for the session, and a run's price frame is about 40 MB."""
    can, cannot = choices(s)
    emit(compare_head(cannot))
    book = st.selectbox("Rule to set beside this run", can, index=None, format_func=_option, placeholder="Choose a rule",
                        key="bt_compare")
    if book is None:
        return
    with bv.early_turn(s["history"]):
        bounds = bv._history_bounds()
        h = bv._history_inputs(None, s["history"], bounds) if bounds else None
        if h is None:
            return
        bench = bv.fetch_benchmark_history(period="max", symbol=bv.BENCHMARK_SYMBOL)
        try:
            res = bv._run(with_book(s, book), h, bench, stock_cap, sector_cap, extra=dict(book.extra))
        except IndexListMissing as exc:         # the list its rule reads does not cover the window: said, not skipped
            from src.core.logger import logger
            logger.warning("Backtest: %s not compared (%s)", book.name, exc)
            kit.note(f"{book.name} cannot be run on this window.", "The data one of its rules reads does not cover it.", kind="warning")
            return
    # The benchmark's own column is the page's side's; the other run brings its curve and its trades.
    pair = br.side_by_side(mine, br.pack(res, bench)) if res is not None else None
    if pair is None:
        kit.note("Not enough price history for this rule in this window.", "Pick a later start above, or another rule.", kind="warning")
        return
    emit(compare_parts(pair, book, bm, differs(s, book, h)))


__all__ = ["READ", "RULES_CSS", "compare", "compare_parts", "choices", "read", "section_days", "rolling_parts", "section_sales",
           "words_fold"]
