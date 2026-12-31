"""A company's yearly tables and its owners from its Screener.in page (S359), and the store they are kept in.

The page scripts/screener_earnings.py downloads for the quarters (src/loaders/screener_quarters.py) carries five more tables. Each
is a ``<section>`` with one column a date (``data-date-key="2026-03-31"``):

    profit-loss     sales or "Revenue" (banks, lenders) to dividends paid, year by year, and "TTM", the last four quarters
    balance-sheet   what it owns and owes on the last day of each year, and of the half year after it
    cash-flow       money in and out, year by year
    ratios          days of unpaid bills and stock, return on capital (banks: on their own money)
    shareholding    who holds it, in % of all shares, and how many holders: quarter by quarter. The page's second table, year by
                    year, is not read: its quarters are the first one's, and before 2023 it counts foreign holders another way (ITC)

Rs crore, whole ones; % where the page says so. What this file knows of them:

- A row is taken only by its name (``ROWS``). One it knows and leaves, because it is worked out of the others (``LEFT``), is no
  finding; any other is dropped and counted (``Company.unknown``), never guessed.
- A year may not have twelve months: the page writes "Mar 2026 18m" (Siemens). ``months`` says so.
- A column of a group's page may be the company's alone: "Mar 2018 (S)". ``basis`` says so, for each table and date by itself.
- An empty cell is None, not nought: a year may have sales and no money in and out (Siemens, September 2025).
- "Borrowings" are loans and what is owed on leases together; the page does not part them.

The store (scripts/screener_earnings.py writes it, R2 ``fundamentals/screener_companies``) has one row a company, part and date:
``accounts`` (the four tables of one date), ``twelve_months`` (TTM, dated by the page's last quarter) and ``owners``. ``read`` is the
day the page was read; a figure that changed keeps its earlier reading as a row with ``superseded_on``. The pages read a smaller
copy, ``data/reference/screener_companies.csv`` (``PAGE_COLUMNS``, the readings of now, the last twelve years and quarters).
"""
from __future__ import annotations

import re
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, field

import pandas as pd

from src.loaders.screener_quarters import _CELL, _DATE_KEY, _ROW, _basis, _label, _number, _text

# table -> {a row's name on the page -> its column here}
ROWS: dict[str, dict[str, str]] = {
    "profit-loss": {"sales": "sales", "revenue": "sales", "expenses": "expenses", "operating profit": "operating_profit", "financing profit": "operating_profit",
                    "other income": "other_income", "interest": "interest", "depreciation": "depreciation", "profit before tax": "pbt", "tax pct": "tax_pct",
                    "net profit": "net_profit", "eps in rs": "eps", "dividend payout pct": "payout_pct"},
    "balance-sheet": {"equity capital": "equity", "share capital": "equity", "preference capital": "preference", "reserves": "reserves", "deposits": "deposits",
                      "borrowings": "borrowings", "borrowing": "borrowings", "other liabilities": "other_liabilities", "total liabilities": "total_liabilities",
                      "fixed assets": "fixed_assets", "cwip": "being_built", "investments": "investments", "other assets": "other_assets", "total assets": "total_assets"},
    "cash-flow": {"cash from operating activity": "cash_operating", "cash from investing activity": "cash_investing", "cash from financing activity": "cash_financing",
                  "net cash flow": "cash_net", "free cash flow": "cash_free"},
    "ratios": {"debtor days": "debtor_days", "inventory days": "inventory_days", "days payable": "payable_days", "working capital days": "working_capital_days",
               "roce pct": "roce_pct", "roe pct": "roe_pct"},
    "shareholding": {"promoters": "founders", "fiis": "foreign", "diis": "funds", "government": "government", "public": "public", "others": "others", "no. of shareholders": "holders"},
}
LEFT = {"sales growth", "revenue growth", "opm pct", "financing margin pct", "cash conversion cycle"}     # worked out of the rows above
LEFT_FROM = ("cfo/",)                                                                               # and by their first letters: "CFO/EBITDA Share of ..."
ACCOUNTS = ("profit-loss", "balance-sheet", "cash-flow", "ratios")
KEYS = ["symbol", "part", "period_end"]
COLUMNS = [*KEYS, "months", "basis", "sales_label", *dict.fromkeys(c for t in ROWS.values() for c in t.values()), "read"]
VALUES = [c for c in COLUMNS if c not in (*KEYS, "months", "basis", "sales_label", "read")]
# What the stock page reads (src/newlook/lib/company.py).
PAGE_COLUMNS = [*KEYS, "months", "basis", "sales_label", "sales", "other_income", "interest", "pbt", "tax_pct", "net_profit", "eps", "equity", "reserves", "borrowings",
                "investments", "cash_operating", "cash_financing", "cash_free", "roce_pct", "founders", "foreign", "funds", "government", "holders", "read"]
YEARS, QUARTERS = 13, 12        # what the pages' copy keeps of each: dates of the accounts (twelve years and a half year), quarters of the owners

_MONTHS = re.compile(r"\b(\d{1,2})m\b")
_TABLE = re.compile(r"<table[^>]*>(.*?)</table>", re.S | re.I)


@dataclass
class Company:
    rows: list[dict] = field(default_factory=list)          # one for each part and date, with the columns it has
    unknown: Counter = field(default_factory=Counter)       # (table, name of a row this file does not know) -> how often
    missing: list[str] = field(default_factory=list)        # tables the page does not have, or has empty


def _section(page: str, name: str) -> str | None:
    found = re.search(rf'<section[^>]*\bid="{re.escape(name)}"[^>]*>(.*?)</section>', page or "", re.S | re.I)
    return found.group(1) if found else None


def _head(row: str) -> list[tuple[str | None, str]]:
    """(date or None, what is written) of each column after the names. "TTM" has no date."""
    cells = re.findall(r"<t[dh]([^>]*)>(.*?)</t[dh]>", row, re.S | re.I)[1:]
    return [((_DATE_KEY.search(a) or [None, None])[1], _text(b)) for a, b in cells]


def _table(name: str, section: str, out: Company) -> list[tuple[str | None, str, dict]]:
    """[(date, what stands over the column, {column: figure})] of the first table of a section; the ones after it are not read."""
    found = _TABLE.search(section)
    rows = _ROW.findall(found.group(1)) if found else []
    if not rows or not _DATE_KEY.search(rows[0]):
        return []
    head = _head(rows[0])
    made: list[dict] = [{} for _ in head]
    for row in rows[1:]:
        cells = [_text(c) for c in _CELL.findall(row)]
        if len(cells) != len(head) + 1:                     # a row of buttons or of another shape is no figure
            continue
        said = _label(cells[0]).replace(" %", " pct")       # "tax pct" is not "tax": the sign says that the row is no rupees
        column = ROWS[name].get(said)
        if column is None:
            if said and said not in LEFT and not said.startswith(LEFT_FROM):
                out.unknown[(name, said)] += 1
            continue
        for at, v in zip(made, cells[1:], strict=True):
            if at.get(column) is None:                      # a second row of the same name does not write over the first
                at[column] = _number(v.rstrip("%"))
        if said in ("sales", "revenue"):
            for at in made:
                at.setdefault("sales_label", cells[0].rstrip("+").strip())
    return [(d, said, at) for (d, said), at in zip(head, made, strict=True)]


def parse_company(page: str, last_quarter: str | None = None) -> Company:
    """The five tables of a company's page. `last_quarter`: the end of the page's last quarter, the date of its twelve months."""
    out, dated = Company(), {}
    for name in ROWS:
        section = _section(page, name)
        columns = _table(name, section, out) if section else []
        if not any(v is not None for _, _, at in columns for k, v in at.items() if k != "sales_label"):
            out.missing.append(name)
            continue
        basis = "" if name == "shareholding" else _basis(_text(section.split("<table", 1)[0]).lower()) or "standalone"      # see screener_quarters: a page that names none is a company alone
        for d, said, at in columns:
            if not any(v is not None for k, v in at.items() if k != "sales_label"):
                continue                                    # an empty column says nothing
            months = int(m.group(1)) if (m := _MONTHS.search(said)) else 12
            own = "standalone" if "(S)" in said else basis
            if name == "shareholding":
                if d:
                    dated["owners", d] = {"basis": None, "months": None, **at}
            elif d is None:
                if said.upper().startswith("TTM") and last_quarter:
                    dated["twelve_months", last_quarter] = {"basis": own, "months": 12, **at}
            else:
                row = dated.setdefault(("accounts", d), {"basis": own, "months": None})
                if row["basis"] != own:                     # two tables of one date on two bases: the first one's stands alone
                    continue
                if name in ("profit-loss", "cash-flow"):
                    row["months"] = row["months"] or months
                row.update({k: v for k, v in at.items() if v is not None or k not in row})
    out.rows = [{"part": part, "period_end": d, **row} for (part, d), row in sorted(dated.items())]
    return out


def year_end(rows: list[dict]) -> str | None:
    """The end of the last year of the accounts a page has."""
    return max((r["period_end"] for r in rows if r["part"] == "accounts" and r["months"]), default=None)


def stopped(rows: list[dict], newest: str) -> bool:
    """The accounts on a page of the whole group ended over fifteen months before `newest`, the newest quarter end: it has no subsidiaries any
    more and files the company alone (GVT&D's group ends in 2010, AU Bank's in 2017). The page of the company alone is needed then."""
    end = year_end(rows)
    return end is not None and pd.Timestamp(end) < pd.Timestamp(newest) - pd.DateOffset(months=15)


# ── the store ─────────────────────────────────────────────────────────────────

def frame(rows: Iterable[dict]) -> pd.DataFrame:
    out = pd.DataFrame(list(rows)).reindex(columns=COLUMNS)
    for c in VALUES + ["months"]:
        out[c] = pd.to_numeric(out[c], errors="coerce")
    return out


def _plain(x: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    """Days and words as text, as a page gives them: a parquet file gives them back as dates and categories."""
    x = x.reindex(columns=columns).copy()
    for c in ("period_end", "read", "superseded_on"):
        at = pd.to_datetime(x[c], errors="coerce")
        x[c] = at.dt.strftime("%Y-%m-%d").astype(object).where(at.notna(), None)
    for c in ("symbol", "part", "basis", "sales_label"):
        x[c] = x[c].astype(object).where(x[c].notna(), None)
    return x


def _changed(a: pd.DataFrame, b: pd.DataFrame) -> pd.Series:
    """Where two tables of the same rows differ, None being like None."""
    out = a["basis"].fillna("") != b["basis"].fillna("")
    for c in VALUES + ["months"]:
        x, y = a[c], b[c]
        out |= (x.isna() != y.isna()) | ((x - y).abs() > 1e-9)
    return out


def merge(stored: pd.DataFrame | None, new: pd.DataFrame, today: str) -> pd.DataFrame:
    """This reading stands for every date it shows; a figure that changed keeps its earlier reading with the day it was replaced,
    as the quarters do (owner, 25 Nov 2026). A date the page does not show any more stays as it was read last."""
    columns = [*COLUMNS, "superseded_on"]
    new = _plain(new.assign(superseded_on=None).drop_duplicates(KEYS, keep="last"), columns)
    if stored is None or stored.empty:
        return new.sort_values(KEYS, ignore_index=True)
    stored = _plain(stored, columns)
    old, now = stored[stored["superseded_on"].notna()], stored[stored["superseded_on"].isna()]
    seen, fresh = now.set_index(KEYS), new.set_index(KEYS)
    both = seen.index.intersection(fresh.index)
    gone = _changed(seen.loc[both], fresh.loc[both])
    replaced = seen.loc[both][gone.to_numpy()].assign(superseded_on=today).reset_index()
    parts = [x for x in (old, seen.loc[seen.index.difference(both)].reset_index(), replaced, new) if len(x)]
    return pd.concat(parts, ignore_index=True)[columns].sort_values([*KEYS, "superseded_on"], na_position="last", ignore_index=True)


def write(store: pd.DataFrame, path, as_of: str) -> None:
    """Parquet, zstd, the text as categories. `as_of` dates the R2 revision, as in the quarters' store."""
    out = store.copy()
    for c in ("symbol", "part", "basis", "sales_label"):
        out[c] = out[c].astype("category")
    for c in ("period_end", "read", "superseded_on"):
        out[c] = pd.to_datetime(out[c])
    out["as_of"] = pd.Timestamp(as_of)
    out.to_parquet(path, index=False, compression="zstd")


def for_pages(store: pd.DataFrame) -> pd.DataFrame:
    """The pages' copy: the readings of now, what the stock page reads of them, the last dates of each company."""
    now = store[store["superseded_on"].isna()].sort_values(KEYS)
    keep = now.groupby(["symbol", "part"], sort=False).cumcount(ascending=False)
    most = now["part"].map({"accounts": YEARS, "owners": QUARTERS, "twelve_months": 1})
    out = now[keep < most][PAGE_COLUMNS].copy()
    return out.dropna(axis=0, how="all", subset=[c for c in PAGE_COLUMNS if c in VALUES]).reset_index(drop=True)
