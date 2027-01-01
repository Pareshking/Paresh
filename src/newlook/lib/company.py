"""Money in and out, loans and owners of one company, for the stock page (S359): what is counted, no words (lib/stock_words.py has those).

Read from data/reference/screener_companies.csv, the pages' copy of the store the weekly job writes (src/loaders/screener_company.py; the
job: scripts/screener_companies.py). \u20b9 crore, whole ones. The rules, each with an example, for a second reader: docs/archive/S359_COMPANIES/rules.md.

What the figures are, and what they are not:
- `cash_operating` is before interest and rent on leases, as companies file it; what went into buildings and machines is that less the source's
  "free cash flow": bought less sold.
- `borrowings` are loans and what is owed on leases together. The money in the bank is not in these tables.
- Owners are given in % of all shares. How many shares there were on a day comes from another file, where there is one (`counts`).
"""
from __future__ import annotations

from functools import partial
from pathlib import Path

import pandas as pd

from src.newlook.lib import price_to_profit
from src.newlook.lib.shares import num, shown

FILE = "reference/screener_companies.csv"
ROOT = Path(__file__).resolve().parents[3]
OLD = pd.DateOffset(months=27)      # accounts that ended longer ago say nothing of today: a year is filed within five months, and the next one a year after
MOSTLY = .5                         # other income over this part of what was earned: a one-off or an investment, not the business
SHARE = .1                          # what lenders and owners brought is worth a bar of its own from this part of the longest one
COSTLY = .2                         # interest over this part of what came in belongs into the answer: it is not taken off what came in
RAISED = .1                         # new money of a year, of all money in the business: it lowers what each \u20b9100 earned
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
# Whose money in and out is not asked about, and why (stock_words.TRADE): beside the lenders, insurers and holding companies of price_to_profit
PASSES = {"Stockbroking & Allied", "Exchange and Data Platform", "Depositories, Clearing Houses and Other Intermediaries", "Financial Technology (Fintech)"}
GROUPS = {"Holding Company", "Investment Company"}      # the exchange's word for them, whatever they live on
BROKERS = {"CHOICEIN"}              # of those, one that lives on its customers as a broker; its filing has no line that says so


def read(path: Path | None = None) -> pd.DataFrame | None:
    """Every company the store holds, by code; None while there is no file."""
    path = path or ROOT / "data" / FILE
    if not path.exists():
        return None
    t = pd.read_csv(path, parse_dates=["period_end", "read"], dtype={"months": float})
    return t.sort_values(["symbol", "part", "period_end"]).set_index("symbol")


def trade(own: str | None, basic: str | None, handles: bool = False) -> str | None:
    """What makes the question of its money another one: "a lender", "an insurer", "a holding company" (price_to_profit), "passes" where its
    customers' money goes through its accounts (of a so-called holding company only if it `handles` it); None for every other."""
    return own or ("passes" if basic in PASSES or handles and basic in GROUPS else None)


def handles(s: str, q: pd.DataFrame) -> bool:
    """Whether a part of its money is its customers', by its last quarters (profits.read): a tenth of its sales is interest on loans (JM Financial,
    Edelweiss, Religare), or it is a broker. Rane Holdings, which makes parts of cars, is asked about its money like every maker."""
    return s in BROKERS or "f_lent" in q and q["f_lent"].sum() >= .1 * q["f_sales"].sum() > 0


def name(end: pd.Timestamp) -> str:
    return f"{MONTHS[end.month - 1]} {end.year}"


def _ok(v) -> bool:
    return v is not None and v == v


def unbroken(rows: pd.DataFrame) -> pd.DataFrame:
    """The dates at the end of a series that stand beside each other: one basis (the whole group, or the company alone) and no year left out.
    A group's page may begin with years of the company alone, and a year may be missing (Anand Rathi: 2016, 2018)."""
    if rows.empty:
        return rows
    k, last = len(rows) - 1, rows["basis"].iloc[-1]
    while k and rows["basis"].iloc[k - 1] == last and (rows["period_end"].iloc[k] - rows["period_end"].iloc[k - 1]).days <= 31 * max(12, rows["months"].iloc[k] or 12) + 5:
        k -= 1
    return rows.iloc[k:]


def of(table: pd.DataFrame | None, codes: list[str], day: pd.Timestamp) -> dict | None:
    """Everything counted for the first of `codes` the store has: None when it has none of them."""
    code = next((c for c in codes if table is not None and c in table.index), None)
    if code is None:
        return None
    t = table.loc[[code]]
    t = t[t["period_end"] <= day]
    a = t[t["part"] == "accounts"]
    ttm = t[t["part"] == "twelve_months"].tail(1)
    out = {"code": code, "read": t["read"].max(), "years": unbroken(a[a["sales"].notna() | a["pbt"].notna()])}
    out["money"] = money(unbroken(a[a["cash_operating"].notna()]), day)
    out["loans"] = loans(a[a["borrowings"].notna()], day)
    out["took"] = took(ttm.iloc[0] if len(ttm) else None, out["years"], day)
    out["lend_now"] = lend(ttm.iloc[0]) if len(ttm) else None
    out["earned"] = earned(a, day)
    out["owners"] = owners(t[t["part"] == "owners"], day)
    return out


# ── money in and out ──────────────────────────────────────────────────────────

def _spent(r) -> float | None:
    return r.cash_operating - r.cash_free if _ok(r.cash_free) else None


def money(rows: pd.DataFrame, day: pd.Timestamp) -> dict | None:
    """The last three years together (fewer where there are fewer; the last period alone where it was no year of twelve months), and each year."""
    if rows.empty or rows["period_end"].iloc[-1] < day - OLD:
        return None
    each = [[("year" if r.months == 12 else f"{int(r.months)} months") + " to " + name(r.period_end), shown(r.cash_operating, 2), shown(_spent(r), 2), shown(r.cash_financing, 2), False]
            for r in rows.itertuples()]
    w = rows.tail(3)
    if w["months"].iloc[-1] != 12:
        w = w.tail(1)
    elif (w["months"] != 12).any():
        w = w[w["period_end"] > w.loc[w["months"].ne(12).to_numpy()]["period_end"].max()]
    came, spent = float(w["cash_operating"].sum()), [_spent(r) for r in w.itertuples()]
    spent = float(sum(spent)) if all(v is not None for v in spent) else None
    brought = float(w["cash_financing"].sum()) if w["cash_financing"].notna().all() else None
    interest = float(w["interest"].sum()) if w["interest"].notna().all() else None
    longest = max(abs(came), abs(spent or 0))
    return {"each": each, "n": len(w), "months": int(w["months"].iloc[-1]), "from": w["period_end"].iloc[0] - pd.DateOffset(months=int(w["months"].iloc[0])), "to": w["period_end"].iloc[-1],
            "came": came, "spent": spent, "brought": brought, "interest": interest, "last": float(w["cash_operating"].iloc[-1]),
            "show_brought": brought is not None and brought > 0 and brought >= SHARE * longest}


# ── loans, and what they cost ─────────────────────────────────────────────────

def loans(rows: pd.DataFrame, day: pd.Timestamp) -> dict | None:
    """Loans and leases on the last day we have, and half a year or a year before."""
    if rows.empty or rows["period_end"].iloc[-1] < day - OLD:
        return None
    b, a = rows.iloc[-1], rows.iloc[-2] if len(rows) > 1 else None
    months = round((b["period_end"] - a["period_end"]).days / 30.44) if a is not None else None
    if a is not None and (a["basis"] != b["basis"] or months > 13):
        a = None
    return {"on": b["period_end"], "now": float(b["borrowings"]), "was_on": None if a is None else a["period_end"], "was": None if a is None else float(a["borrowings"]), "months": months,
            "investments": num(b["investments"], 0)}


def _took(r) -> dict | None:
    """What lenders took of what was earned before interest and tax; `alone`: without other income, where that made most of it."""
    if not _ok(r["interest"]) or not _ok(r["pbt"]):
        return None
    interest, base = float(r["interest"]), float(r["pbt"] + r["interest"])
    other = float(r["other_income"]) if _ok(r["other_income"]) else 0.0
    alone = base > 0 and other > MOSTLY * base
    base -= other if alone else 0
    return {"interest": interest, "base": base, "other": other, "alone": alone, "of": interest / base * 100 if base > 0 else None}


def took(ttm, years: pd.DataFrame, day: pd.Timestamp) -> dict | None:
    """Of the last four quarters; of the last year where the page has no such column."""
    if ttm is not None and (one := _took(ttm)) is not None and ttm["period_end"] >= day - OLD:
        return one | {"twelve": True, "to": ttm["period_end"]}
    if len(years) and years["period_end"].iloc[-1] >= day - OLD and years["months"].iloc[-1] == 12 and (one := _took(years.iloc[-1])) is not None:
        return one | {"twelve": False, "to": years["period_end"].iloc[-1]}
    return None


def lend(r) -> dict | None:
    """The picture's figures for one year, by the sentence's own rule: `lend` False where the business earned nothing (there is no part of nothing), `alone` where other income made most of it and is left out. None: we do not have it."""
    one = _took(r)
    return None if one is None else {"lend": False if one["of"] is None else shown(one["of"], 2)} | ({"alone": True} if one["alone"] else {})


def earned(rows: pd.DataFrame, day: pd.Timestamp) -> dict | None:
    """Earned on each \u20b9100 in the business in the last year, and whether money raised in that year lowers it. The source leaves one-off gains and costs out of it;
    `all_in`: what the year made with them, where that is a loss beside an earning or the other way round (Zetwerk, to March 2026: 4 on each 100, and a loss of 1,192 crore)."""
    rows = rows[rows["roce_pct"].notna()]
    if rows.empty or rows["period_end"].iloc[-1] < day - OLD:
        return None
    r = rows.iloc[-1]
    all_ = r["equity"] + r["reserves"] + r["borrowings"]
    base = float(r["pbt"] + r["interest"]) if _ok(r["pbt"]) and _ok(r["interest"]) else 0.0
    return {"to": r["period_end"], "months": int(r["months"]) if _ok(r["months"]) else 12, "of": float(r["roce_pct"]), "all_in": base if abs(base) >= .5 and base * r["roce_pct"] < 0 else None, "raised": bool(_ok(all_) and all_ > 0 and _ok(r["cash_financing"]) and r["cash_financing"] >= RAISED * all_)}


# ── the years of the picture ──────────────────────────────────────────────────

def years(rows: pd.DataFrame, lender: bool, factor: float, without, over=partial(price_to_profit.spread_over, "", None)) -> list[dict]:
    """The company's own years, oldest first, in the form of figures/stock.py `years_of`: from its yearly table. `without`: the site's one rule for the
    profit without other income; `over`: price_to_profit.spread_over of this company. A year of another length is left out."""
    rows = rows[(rows["months"] == 12) & rows["net_profit"].notna() & rows["sales"].notna()]
    if rows.empty:
        return []
    q = rows.reset_index().rename(columns={"period_end": "quarter_end"}).assign(sales_label="Revenue" if lender else "Sales")
    core = q["net_profit"] if lender else without(q)
    usual, out = q["other_income"].median(), []
    many = over(q["quarter_end"].tolist(), q["net_profit"].tolist(), (q["eps"] / factor).tolist())
    for r, x, n in zip(q.itertuples(), core, many, strict=True):
        sales = r.sales + (r.other_income if lender and _ok(r.other_income) else 0)
        eps = r.eps / factor if _ok(r.eps) else None
        odd = not lender and r.net_profit > 0 and r.other_income - usual > .25 * r.net_profit
        comparable = _ok(r.tax_pct) and 0 <= r.tax_pct <= 60 and _ok(r.other_income)
        one = {"e": name(r.quarter_end), "sales": shown(sales, 2), "net": shown(r.net_profit, 2), "x": shown(x, 2), "eps": num(eps, 2), "ex": num(price_to_profit.business_a_share(eps, r.net_profit, x, n), 5),
               "lend": None, "ok": True, "asfiled": bool(lender or not comparable), "m": None if lender or not sales else shown(r.net_profit / sales * 100, 3), "mx": None if lender or not sales else shown(x / sales * 100, 3)}
        out.append(one | ({"odd": True, "like": True} if odd else {}))
    return out


# ── owners ────────────────────────────────────────────────────────────────────

WHO = ("founders", "foreign", "funds")


def owners(rows: pd.DataFrame, day: pd.Timestamp) -> dict | None:
    """Who holds it, quarter by quarter, in % of all shares; "all others" are what is left: the public, the Government, the rest."""
    rows = rows[rows[list(WHO)].notna().any(axis=1)].tail(12)
    if rows.empty or rows["period_end"].iloc[-1] < day - OLD:
        return None
    each = []
    for r in rows.itertuples():
        v = [shown(getattr(r, k), 2) for k in WHO]
        each.append({"on": r.period_end, "of": [*v, shown(max(0.0, 100 - sum(x or 0 for x in v)), 2)], "holders": num(r.holders, 0), "government": shown(r.government, 2)})
    b = each[-1]
    before = [x for x in each[:-1] if x["on"] <= b["on"] - pd.DateOffset(months=11)]
    return {"each": each, "now": b, "was": before[-1] if before else each[0] if len(each) > 1 else None, "year": bool(before)}


def counts(x: dict, many: list | None) -> list[list]:
    """The rows of the page's picture: [quarter, all shares, founders, foreign holders, Indian funds, all others, holders, the same four in %], in crore
    shares where `many` has the number of shares of each of its days, else of 100."""
    out = []
    for i, r in enumerate(x["each"]):
        n = 100 if many is None else many[i]
        out.append([name(r["on"]), shown(n, 3), *(None if v is None else shown(n * v / 100, 3) for v in r["of"]), r["holders"], *r["of"]])
        if not pd.Timestamp(r["on"]).is_month_end:          # the count of a listing is of its own day (Gujarat Victory, 14 December)
            out[-1].append(f"{pd.Timestamp(r['on']):%Y-%m-%d}")
    return out
