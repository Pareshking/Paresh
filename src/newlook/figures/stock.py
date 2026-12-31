"""The stock page's figures (S388), begun on 31 December 2026: no page stands on them yet. One share, whichever the site knows: a ranked one of the three lists, another share of the exchange, a new listing, one
whose code changed, one that is gone. What all shares have in common is read once for a day's prices (`Ground`); a share is then a matter of a moment.

Its own figures are the Screener's and the Watchlist's (lib/shares.py, lib/price_to_profit.py, lib/paid.py), so that one share reads the same on every page.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd

from src.newlook.figures import screener
from src.newlook.lib import everybody, names, paid, price_to_profit, profits, shares, systems
from src.newlook.lib.book_figures import iso, last_close
from src.newlook.lib.shares import num

SHORT = screener.SHORT
MONTHS = screener.MONTHS
CLOSELY = pd.DateOffset(years=5)        # a point for every session of the last five years, before them one a week
NEWS = pd.DateOffset(months=12)         # how long the page names a share's code of before
FRESH = 60                              # fewer sessions have no ordinary day
# what the drawing shows and the site does not hold: for each the file it needs. The page says "Not here yet" in its place.
NOT_HELD = {
    "money": "cash flow of each company, year by year (operating, plant, lenders, owners): about 1,500 companies x 3 years, 0.3 MB; no job writes it",
    "loans": "loans, bank balance and interest at the end of each half year: 0.2 MB; no job writes it",
    "owners": "shares held by founders, foreign holders, Indian funds and the public, quarter by quarter: 0.5 MB; no job writes it",
    "reported": "the hour each result was filed, thirteen quarters: 0.4 MB; no job writes it (data/results_calendar.csv has the coming meetings only)",
    "parts": "sales and profit of the parts of a business (ITC's cigarettes): by hand for each company; not planned",
    "makes": "one plain sentence on what the company does: about 1,200 of them, by hand or drafted once and read; no file",
    "limits": "the lowest and highest price allowed each day (NSE's sec_list, one file a day): 0.1 MB a day; no job writes it (S383's question on locked shares needs it too)",
}


@dataclass
class Ground:
    """What every share's page rests on, for one day's prices."""
    all: everybody.Everybody
    have: dict[str, systems.System]
    px: pd.DataFrame                    # closes of the ranked shares, as the ranking reads them
    lines: pd.DataFrame                 # the closes the record's own averages of 200 days are counted on
    rupees: pd.DataFrame                # \u20b9 crore of each that changed hands, day by day
    of: dict[str, dict]                 # a ranked share's row, of the largest list it stands in
    quarters: pd.DataFrame
    end: pd.Timestamp                   # the quarter the figures are of
    inputs: price_to_profit.Inputs
    paid: pd.DataFrame
    paid_to: pd.Timestamp | None
    sector: dict[str, str]
    fine: dict[str, dict]
    order: dict[str, dict[str, list]]   # list -> share -> the Screener's row of it
    middle: dict[str, float | None]     # sector -> times of profit of its middle company


def ground(site: Any) -> Ground:
    from src.engine.model_record import average_closes
    from src.loaders.nse_classification import fetch_levels_map, fetch_sector_map
    from src.ui.formats import to_session
    e = everybody.read(site, "the stock page")
    day, have = e.day, {k: y for k, y in e.lists.items() if y is not None}
    px = pd.concat([y.prices for y in have.values()], axis=1)
    px = to_session(px.loc[:, ~px.columns.duplicated()], day)
    vol = [y.volume for y in have.values() if y.volume is not None]
    vol = pd.concat(vol, axis=1) if vol else None
    of: dict[str, dict] = {}
    for k in everybody.LISTS:
        for t in (have[k].ranking.drop_duplicates("Symbol").to_dict("records") if k in have else []):
            of.setdefault(t["Symbol"], t)
    q = profits.read()
    held = fetch_sector_map()
    sector = {s: names.sector(held.get(s) or t.get("Industry")) for s, t in of.items()}
    inputs = price_to_profit.site_inputs(day, last_close(px, day), px)
    table = price_to_profit.table([s for s in px.columns if s in of], inputs)
    main = set(have["total_market"].ranking["Symbol"])
    by = pd.Series({s: sector[s] for s in table.index if s in main})
    middle = {k: num(price_to_profit.middle(table.loc[g.index])) if len(g) >= 8 else None for k, g in by.groupby(by)}
    pay, to = paid.payments(day, lambda s: e.shares.new_code.get(s, s))
    lines = pd.concat([to_session(average_closes(y.deep, y.system), day) for y in have.values()], axis=1)
    return Ground(e, have, px, lines.loc[:, ~lines.columns.duplicated()], shares.rupees_traded(px, None if vol is None else vol.loc[:, ~vol.columns.duplicated()]), of, q, profits.quarter_of(q, day), inputs, pay, to,
                  sector, fetch_levels_map(), {SHORT[k]: {r[0]: r for r in screener.in_order(y)} for k, y in have.items()}, middle)


# ── which share ───────────────────────────────────────────────────────────────

def which(g: Ground, typed: str) -> dict:
    """{"s": the code its figures stand under, "code": today's code, "kind": "ranked", "listed", "gone" or "unknown", "into": where an old code leads}."""
    s, sh = str(typed or "").strip().upper(), g.all.shares
    back = {n: o for o, n in sh.new_code.items()}
    own = s if s in g.of else back.get(s) if back.get(s) in g.of else None
    if own is None:                                                     # an old code of a ranked or a listed share
        now = sh.old_codes.get(s)
        two = next((t for t in g.all.names.get("two", []) if t["typed"] == s), None)
        if two:
            return {"s": s, "code": s, "kind": "two", "into": two["into"]}
        if now:
            return which(g, now) | {"typed": s}
    if own is not None:
        return {"s": own, "code": sh.new_code.get(own, own), "kind": "ranked"}
    if s in sh.others:
        return {"s": s, "code": s, "kind": "listed"}
    return {"s": s, "code": s, "kind": "gone" if any(r[0] == s for r in sh.gone({})) or s in g.all.beside.columns or s in g.all.printed.columns else "unknown"}


def closes_of(g: Ground, s: str) -> pd.Series:
    """Every close the site has of it, splits and the like taken out: NSE's long file, the days since from the ranking's own closes."""
    from src.loaders import nse_long
    long = nse_long.load_columns([s])
    old = long[s].dropna() if long is not None and s in long.columns else pd.Series(dtype=float, index=pd.DatetimeIndex([]))
    own = g.px[s].dropna() if s in g.px.columns else g.all.beside[s].dropna() if s in g.all.beside.columns else pd.Series(dtype=float, index=pd.DatetimeIndex([]))
    old, own = old[:g.all.day], own[:g.all.day]
    if old.empty or own.empty:
        return old if own.empty else own
    both = (own / old).dropna()
    step = float(both.iloc[:20].median()) if len(both) else 1.0
    return pd.concat([old[:own.index[0] - pd.Timedelta(days=1)] * step, own])


# ── price and place ───────────────────────────────────────────────────────────

def price(g: Ground, s: str, p: pd.Series) -> dict:
    """The close, its change against its own ordinary days, its highs, and the line of the picture: [days since the first, close, average of 200 days, of
    50, the market's index, \u20b9 crore traded]."""
    day, market = g.all.day, g.all.index
    own = g.lines[s][g.lines[s].first_valid_index():] if s in g.lines.columns else p     # the rule's own average where it has one: one figure on every page
    e2, e5 = own.ewm(span=200, min_periods=160).mean(), p.ewm(span=50, min_periods=30).mean()
    move = (p.pct_change() * 100).dropna().tail(250)
    year = p[day - pd.DateOffset(years=1):]
    traded = g.rupees[s] if s in g.rupees.columns else pd.Series(dtype=float)
    weekly = set(p.groupby(p.index.to_period("W")).tail(1).index)
    keep = [d for d in p.index if d > day - CLOSELY or d in weekly or d in (p.index[0], p.idxmax())]
    first = next(d for d in p.index if p[d] >= p.iloc[-1] * (1 - 1e-9))
    at = lambda v, d, k=2: num(v.get(d), k)  # noqa: E731
    today = float(move.iloc[-1]) if len(move) and p.index[-1] == day else None
    return {"close": num(p.iloc[-1], 2), "last": iso(p.index[-1]), "sessions": len(p), "from": iso(p.index[0]), "move": num(today, 2),
            "ordinary": num(move.abs().median(), 1) if len(move) >= FRESH else None,
            "larger": None if today is None or len(move) < FRESH else int(round((move.abs() < abs(today)).mean() * 100)),
            "hi": [num(year.max(), 2), iso(year.idxmax())] if len(year) else None, "top": [num(p.max(), 2), iso(p.idxmax())], "first": iso(first),
            "e200": num(e2.iloc[-1], 2), "e50": at(e5, p.index[-1]),
            "px": [[(d - p.index[0]).days, at(p, d), at(e2, d), at(e5, d), at(market, d, 1), at(traded, d, 2)] for d in keep]}


def place(g: Ground, s: str) -> dict:
    """Where it stands in each list that holds it, the five periods the place is made of, its sector, and how the rule sees it."""
    t, out = g.of[s], {"lists": []}
    for k in everybody.LISTS:
        if k not in g.have or s not in g.order[SHORT[k]]:
            continue
        y, r = g.have[k], g.order[SHORT[k]][s]
        u = y.ranking.set_index("Symbol").loc[s]
        among = [q for q in g.order[SHORT[k]].values() if q[4] is not None]
        room, line = screener.lines(u.to_dict(), y.rules)
        one = {"k": SHORT[k], "place": r[1], "of": len(y.ranking), "ago": [None if pd.isna(u.get(f"Rank (-{m}M)")) else int(u[f"Rank (-{m}M)"]) for m in (6, 3, 2, 1)],
               "among": r[4], "pass": len(among), "held": r[5], "since": r[7], "score": r[6], "room": room, "line": line}
        if r[5]:
            b = y.series.table.set_index("Symbol").loc[s] if s in set(y.series.table["Symbol"]) else None
            one["bought"] = None if b is None else [num(b["Entry Price"], 2), num(b["Return since Entry %"])]
        out["lists"].append(one)
    ix = lambda m: float(g.all.index.asof(g.all.day) / g.all.index.asof(g.all.day - pd.DateOffset(months=m)) - 1) * 100  # noqa: E731
    first = next(k for k in everybody.LISTS if k in g.have and s in g.order[SHORT[k]])
    r = g.have[first].ranking
    same = r[r["Symbol"].map(g.sector) == g.sector[s]]
    out["per"] = [[m, None if pd.isna(t[f"{m}M Return"]) else num(t[f"{m}M Return"] * 100), num(ix(m)), num(same[f"{m}M Return"].median() * 100),
                   None if pd.isna(t[f"{m}M Return"]) else int((r[f"{m}M Return"] > t[f"{m}M Return"]).sum()) + 1, num(t[f"{m}M Sharpe"], 2), num(t[f"Max DD {m}M"]), num(r[f"Max DD {m}M"].median())] for m in MONTHS]
    ok = same["Above 50 EMA"].astype(bool) & same["Near 52W High"].astype(bool)
    out["sec"] = [g.sector[s], len(same), int((same["Rank"] < t["Rank"]).sum()) + 1, int(ok.sum())]
    out["fails"] = [w for w, c in (("high", t["Near 52W High"]), ("average", t["Above 50 EMA"])) if not bool(c)]
    out["value"], out["size"] = num(t["Market Cap (Cr)"], 0), shares.size_of(t.get("Indices"))
    return out


# ── results ───────────────────────────────────────────────────────────────────

def results(g: Ground, s: str) -> dict:
    """Its quarters as filed and without other income, and what lib/shares.py says of them, as on the Screener."""
    full = s in g.have["total_market"].ranking["Symbol"].values
    e = shares.earned([s], g.quarters, g.end, g.inputs, {s} if g.sector.get(s) == "Finance" else set())[s]
    e.pop("exact")
    q = g.quarters[g.quarters["symbol"] == s].drop_duplicates("quarter_end", keep="last").sort_values("quarter_end").tail(13).copy()
    q["core"] = profits.without_other_income(q) if len(q) else []
    e["q"] = [[iso(r.quarter_end), num(r.sales, 2), num(r.net_profit, 2), num(r.core, 2), num(r.other_income, 2), num(r.eps, 2), num(r.pbt, 2)] for r in q.itertuples()]
    t = price_to_profit.table([s], g.inputs).loc[s]
    e["year"] = [num(t[c], 3) for c in ("profit_a_share", "business_a_share")]
    e["middle"], e["full"] = g.middle.get(g.sector.get(s)), int(full)
    return e


def dividends(g: Ground, s: str, p: pd.Series) -> dict:
    d = g.paid[g.paid["code"] == s]
    c = g.all.changed[g.all.changed["code"] == s]
    y = paid.year(s, d, p, c, g.all.printed[s] if s in g.all.printed.columns else None, g.all.day, any(s in t["into"] for t in g.all.names.get("two", [])))
    return {"year": [num(v, 2) if isinstance(v, float) else v for v in y], "each": [[iso(r.date), num(r.rupees, 2)] for r in d.itertuples()], "to": iso(g.paid_to) if g.paid_to is not None else None}


def changed(g: Ground, s: str) -> list[list]:
    c = g.all.changed[g.all.changed["code"] == s].sort_values("date")
    return [[iso(r.date), r.kind, num(r.factor, 4), r.status] for r in c.itertuples()]


# ── one share ─────────────────────────────────────────────────────────────────

def one(g: Ground, typed: str) -> dict:
    w = which(g, typed)
    s, sh = w["s"], g.all.shares
    out: dict[str, Any] = {"as_of": iso(g.all.day), "who": w}
    if w["kind"] in ("unknown", "two"):
        return out
    p = closes_of(g, s)
    first = sh.nse["first"].get(s)
    ren = sh.renamed
    w |= {"n": sh.name(s), "first": iso(first) if first is not None and pd.notna(first) else None, "series": sh.nse["series"].get(s) if s in sh.nse.index else None,
          "was": [[str(v) if not isinstance(v, pd.Timestamp) else iso(v) for v in r] for r in ren[(ren.iloc[:, 1] == w["code"])].to_numpy().tolist()][-1:] if len(ren) else []}
    if len(p):
        out["price"] = price(g, s, p)
    if w["kind"] == "ranked":
        out["place"] = place(g, s)
        out["ind"] = [v for c in ("NSE_Industry", "NSE_Basic_Industry") if (v := g.fine.get(c, {}).get(s))]
        out["pay"] = dividends(g, s, p)
    out["earn"] = results(g, s) if s in set(g.quarters["symbol"]) else None
    out["changed"] = changed(g, s)
    out["not_here"] = sorted(NOT_HELD)
    return out
