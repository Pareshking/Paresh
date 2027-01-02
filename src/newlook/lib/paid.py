"""What a share paid its owners in twelve months, and its change over them with the payments and without.

Four traps, each avoided here: NSE's lists name nearly every payment twice, in two spellings (one a day is taken, and the two must agree); a
payment before a split or free shares is counted in shares of today (Bosch: 270 before 1 became 20 is 13.50); a very large dividend that
is already out of our prices is put back before it is counted; and a share whose year cannot be counted safely gets a reason in place of
a figure."""
from __future__ import annotations

import json
import re

import numpy as np
import pandas as pd

from src.core import once
from src.core.logger import logger
from src.newlook.lib.book_figures import number

COUNT = ("split", "bonus", "consolidation")
OFF, TWO, YOUNG, AMOUNT, PRICE = "off", "two", "young", "amount", "price"        # why a year is not counted; the page has the words


def rupees(text: str) -> float:
    """The rupees one line names. In the notices in capitals every number is an amount ("INTDIV-1.50/SPLDIV-1.50"), in the others what stands
    after Rs or a dash. A trust names the whole first and then its parts: only the whole counts."""
    from src.loaders.nse_bundle import _FACE_NOTE
    loud = text == text.upper()
    t = _FACE_NOTE.sub(" ", (text or "").upper().replace(",", ""))
    v = [float(x) for x in re.findall(r"\d*\.?\d+" if loud else r"(?:R[SE]\.?|-)\s*(\d*\.?\d+)", t)]
    return (v[0] if v else 0.0) if t.lstrip().startswith("DIST") else sum(v)


def payments(day: pd.Timestamp, code_of) -> tuple[pd.DataFrame, pd.Timestamp | None]:
    """(code, date, rupees, odd) of the twelve months to `day`, one row a payment, from both of NSE's lists the site holds; the last day the
    lists reach. `odd`: the spellings of one payment name different amounts, or none."""
    from src.loaders import nse_prices
    from src.newlook.lib.version import held
    since, found, reach = day - pd.DateOffset(years=1), [], []
    store = nse_prices.load()
    if store is not None:
        a = store["actions"]
        a = a[a["kind"] == "dividend"]
        found.append(pd.DataFrame({"code": a["symbol"].astype(str), "date": pd.to_datetime(a["ex_date"]), "text": a["purpose"].astype(str)}))
        reach.append(pd.to_datetime(store["actions"]["ex_date"]).max())
    try:
        rows = json.loads(held("reference/nse/corporate_actions_recent.json").read_text(encoding="utf-8"))
        if not rows:
            raise ValueError("no row in it")       # an empty list does not reach to today
        new = pd.DataFrame([(r["symbol"], r["exDate"], r["subject"]) for r in rows], columns=["code", "date", "text"])
        new["date"] = pd.to_datetime(new["date"], format="%d-%b-%Y", errors="coerce")
        reach.append(min(day, new["date"].max()))
        found.append(new[new["text"].str.contains("dividend|distribution", case=False)])
    except (OSError, ValueError, KeyError, TypeError) as exc:
        logger.warning("New look: NSE's list of recent actions not read (%s); dividends end with the monthly list.", type(exc).__name__)
    if not found:
        return pd.DataFrame(columns=["code", "date", "rupees", "odd"]), None
    e = pd.concat(found).dropna(subset=["date"])
    e = e[(e["date"] > since) & (e["date"] <= day)]
    e["code"] = [code_of(s) for s in e["code"]]
    e["r"] = [rupees(t) for t in e["text"]]
    out = []
    for (code, date), g in e.groupby(["code", "date"]):
        a = one_amount(g["text"].tolist(), g["r"].tolist())
        out.append([code, date, a or 0.0, a is None])
    return pd.DataFrame(out, columns=["code", "date", "rupees", "odd"]), max(reach)


def one_amount(texts: list[str], amounts: list[float]) -> float | None:
    """What was paid that day, when the day has several lines: the notice in ordinary letters and the one in capitals name the same
    payment; several lines of one spelling are several payments. None when the two disagree or no amount is named."""
    seen = dict(zip(texts, amounts))
    plain, loud = ([v for t, v in seen.items() if (t == t.upper()) is up] for up in (False, True))
    said = [sum(v) for v in (plain, loud) if v]
    if min(said) <= 0:
        return None
    if len(said) == 2 and abs(said[0] - said[1]) > .006 and any(abs(said[0] - v) > .006 for v in loud):
        return None
    return said[0]


def against_today(paid: pd.DataFrame, changes: pd.DataFrame, day: pd.Timestamp) -> tuple[float, float] | None:
    """(the rupees of a year as they stand against today's price, those of them paid before a part of the company left it, as they were paid). A payment of
    the larger company counts by the part of its price that was left, as its older prices do (Vedanta: 11 rupees of March 2026, when a share cost 649; 271 after
    the split-off of April). None where no part left it after a payment, or how much of the price was left is not known."""
    c = changes[(changes["date"] > day - pd.DateOffset(years=1)) & (changes["date"] <= day) & (changes["status"] == "ok")]
    left = c[c["kind"] == "demerger"]
    before = paid[[any(t > d for t in left["date"]) for d in paid["date"]]] if len(left) else paid[:0]
    if before.empty or left["factor"].isna().any():
        return None
    then = lambda d, kinds: float(np.prod([f for t, k, f in zip(c["date"], c["kind"], c["factor"]) if t > d and k in kinds and f == f]))  # noqa: E731
    return float(sum(r * then(d, (*COUNT, "demerger")) for d, r in zip(paid["date"], paid["rupees"]))), float(sum(r * then(d, COUNT) for d, r in zip(before["date"], before["rupees"])))


def year(code: str, paid: pd.DataFrame, closes: pd.Series, changes: pd.DataFrame, printed: pd.Series | None, day: pd.Timestamp, two: bool) -> list:
    """[rupees a share in shares of today, the year with them in %, without, the reason no figure is given, the rupees as they were paid where
    that is another sum]. `closes`: ours; `printed`: the exchange's; `changes`: this share's in that year (lib/changes.py)."""
    once.step()
    since = day - pd.DateOffset(years=1)
    c = changes[(changes["date"] > since) & (changes["date"] <= day)]
    due, c = c[(c["status"] == "waiting") & c["kind"].isin(COUNT)], c[c["status"] == "ok"]
    then = lambda d, kinds: float(np.prod([f for t, k, f in zip(c["date"], c["kind"], c["factor"]) if t > d and k in kinds and f == f]))  # noqa: E731
    lump = float(paid["rupees"].sum())
    # a split that is not checked yet counts for the rupees, which are of today's shares; not for the change of a price that may not have it
    late = lambda d: float(np.prod([f for t, f in zip(due["date"], pd.to_numeric(due["factor"])) if t > d]))  # noqa: E731
    mine = float(sum(r * then(d, COUNT) * late(d) for d, r in zip(paid["date"], paid["rupees"])))
    same_day = set(paid["date"]) & set(c["date"][c["kind"].isin(COUNT)]) or mine != mine
    p = closes[:day].dropna()
    before = p[:since]
    why, up, without = "", None, None
    if paid["odd"].any() or same_day:
        why = AMOUNT
    elif any(t > d for t in c["date"][c["kind"] == "demerger"] for d in paid["date"]):
        why = OFF
    elif two:
        why = TWO
    elif before.empty or (since - before.index[-1]).days > 7:
        why = YOUNG
    elif p.index[-1] != day:
        why = PRICE
    else:
        was = float(before.iloc[-1])
        q = None if printed is None else printed.get(before.index[-1])
        every = float(np.prod([f for k, f in zip(c["kind"], c["factor"]) if k != "dividend" and f == f]))
        large = float(np.prod([f for k, f in zip(c["kind"], c["factor"]) if k == "dividend" and f == f]))
        near = lambda k: q is not None and q == q and abs(q * k / was - 1) <= .012  # noqa: E731
        # a large dividend stands in the list of what is taken out of our prices; whether it was, these closes say (of four shares, PTC India's 23 rupees, it was not)
        out = large != 1 and near(every * large)
        if not out and not near(every):
            why = PRICE
        else:
            was /= large if out else 1.0
            extra = sum(r * then(d, (*COUNT, "rights")) for d, r in zip(paid["date"], paid["rupees"]))
            without, up = (float(p.iloc[-1]) / was - 1) * 100, ((float(p.iloc[-1]) + extra) / was - 1) * 100
    n = lambda v, k: None if v is None else round(v, k)  # noqa: E731
    return [None if why == AMOUNT else n(mine, 4), number(up, 4), number(without, 4), why, n(lump, 4) if abs(lump - mine) > .004 and why != AMOUNT else 0]
