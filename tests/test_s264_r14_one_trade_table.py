"""S264 C04-020 (owner, 4 Dec 2026: "One builder, screen's names"): the Backtest's download writes the page's trade table.

Two `trades_table`s turned one run's trades into two tables, and the Backtest page used both: the page's
(portfolio_report: "Days held", "Exit rule", "Return %", the entry signal, rank and weight taken from the rebalance
log where a trade has none, the industry map for a blank sector) and the ZIP's (backtest_export: "Holding days",
"Reason for exit", "Price return %", none of those filled). The ZIP's backtest_trades.csv is now the page's table,
numbered and sorted by entry date, with dates as text and status marks dropped. The page's own table must not move:
it is compared here with its code as it stood before the change (3eaadc9).
"""
from __future__ import annotations

import ast
import inspect
import json
from pathlib import Path

import numpy as np
import pandas as pd

from src.engine import backtest_export as bx
from src.engine import portfolio_report as pr
from src.engine.backtester import run_backtest
from src.ui.views import backtest_view as bv
from src.ui.views.portfolio_page import history_spec
from tests._synthetic import walk

ROOT = Path(__file__).resolve().parents[1]
SECTORS = {f"S{i}": ("Banks" if i < 4 else "IT" if i < 8 else "Auto") for i in range(12)}


def _run():
    """A run with closed and open trades, plus one live-month row as model_record.with_live_month leaves it: no signal
    date, rank or weight and a blank sector, its rank and weight only on its buy line in the rebalance log."""
    px = walk(900, 12, 11, end="2026-08-18")
    res = run_backtest("c04_020", px, top_n=4, rebal_freq=21, ema_period=20, high_pct=0.0, stock_cap=0.4,
                       sector_cap=0.6, cost_bps=30.0, buffer_n=6, sector_map=SECTORS)
    fill, last = px.index[-5], px.index[-1]
    entry, mark = float(px.loc[fill, "S5"]), float(px.loc[last, "S5"])
    live = {"Symbol": "S5", "Sector": "", "Entry Date": f"{fill:%d %b %Y}", "Entry Price": entry,
            "Entry Signal Date": pd.NaT, "Entry Rank": np.nan, "Entry Weight %": np.nan, "Exit Signal Date": pd.NaT,
            "Exit Date": f"Not exited (mark {last:%d %b %Y})", "Exit Price": mark, "Exit Rank": np.nan,
            "Return %": mark / entry - 1, "Holding (Days)": (last - fill).days, "Reason for Exit": "🟢 Still held",
            "Status": "Open"}
    line = {"Period": f"{fill:%d %b %Y} → {last:%d %b %Y}", "Period Start": fill, "Action": "🟢 BUY (Entry)",
            "Symbol": "S5", "Price": entry, "Return %": 0.0, "Weight %": 12.5,
            "Reason / Signal": "New Momentum Leader (Rank #7)"}
    res = {**res, "closed_trades": pd.concat([res["closed_trades"], pd.DataFrame([live])], ignore_index=True),
           "tradebook": pd.concat([res["tradebook"], pd.DataFrame([line])], ignore_index=True)}
    return px, res, {"close": px, "sector_map": SECTORS}


# ── The page's table as it was before C04-020 (src/engine/portfolio_report.py at 3eaadc9, line for line) ──────────

FIELDS_BEFORE = ["Symbol", "Industry", "Entry signal date", "Entry date", "Entry price", "Entry rank",
                 "Entry weight %", "Exit signal date", "Exit date", "Exit price", "Exit rank", "Return %",
                 "Days held", "Exit rule", "Status"]


def _date_before(v):
    t = pd.to_datetime(str(v)[:11] if isinstance(v, str) else v, errors="coerce", format="mixed")
    return None if pd.isna(t) else pd.Timestamp(t).normalize()


def _table_before(trades, tradebook, sessions, industry=None):
    if trades is None or trades.empty:
        return pd.DataFrame(columns=FIELDS_BEFORE)
    sessions = pd.DatetimeIndex(sessions).normalize()
    rank_at = {}
    if tradebook is not None and len(tradebook):
        for _, r in tradebook[tradebook["Action"].astype(str).str.contains("BUY")].iterrows():
            start = _date_before(str(r["Period"]).split("→")[0].strip())
            m = pd.Series([str(r.get("Reason / Signal", ""))]).str.extract(r"Rank #(\d+)")[0].iloc[0]
            if start is not None:
                rank_at[(str(r["Symbol"]), start)] = (int(m) if isinstance(m, str) else None,
                                                     pd.to_numeric(r.get("Weight %"), errors="coerce"))

    def before(d):
        if d is None:
            return None
        prior = sessions[sessions < d]
        return prior[-1] if len(prior) else None
    rows = []
    for _, t in trades.iterrows():
        sym, ein = str(t["Symbol"]), _date_before(t.get("Entry Date"))
        es = _date_before(t.get("Entry Signal Date")) or before(ein)
        er = t.get("Entry Rank")
        line = rank_at.get((sym, ein), (None, np.nan))
        er = int(er) if pd.notna(er) else line[0]
        ew = pd.to_numeric(t.get("Entry Weight %"), errors="coerce")
        ew = float(ew) if pd.notna(ew) else float(line[1])
        open_ = str(t.get("Status")) == "Open"
        eout = None if open_ else _date_before(t.get("Exit Date"))
        xs = None if open_ else (_date_before(t.get("Exit Signal Date")) or before(eout))
        xr = t.get("Exit Rank")
        held = pd.to_numeric(t.get("Holding (Days)"), errors="coerce")
        sec = t.get("Sector")
        rows.append([sym, sec if isinstance(sec, str) and sec else (industry or {}).get(sym, ""),
                     es, ein, float(t["Entry Price"]), er, ew,
                     xs, eout, float(t["Exit Price"]) if pd.notna(t.get("Exit Price")) else None,
                     int(xr) if pd.notna(xr) else None, float(t["Return %"]) * 100, int(held) if pd.notna(held) else None,
                     "Still held" if open_ else str(t.get("Reason for Exit", "")), "Open" if open_ else "Closed"])
    out = pd.DataFrame(rows, columns=FIELDS_BEFORE)
    return out.sort_values(["Status", "Exit date", "Entry date"], ascending=[False, False, False],
                           na_position="first").reset_index(drop=True)


def test_the_pages_trade_table_is_as_it_was():
    """Same columns, same order, same values: the table the page builds now and the one its code built before."""
    px, res, h = _run()
    before = _table_before(res["closed_trades"], res["tradebook"], px.index, SECTORS)
    now = bv._trades(res, h)
    assert list(now.columns) == pr.TRADE_FIELDS == FIELDS_BEFORE
    pd.testing.assert_frame_equal(now, before, check_exact=True)
    # And the rows the page draws from it (_derived hands the table to history_spec).
    drawn = [json.dumps(history_spec(t, res["tradebook"], []), default=str) for t in (now, before)]
    assert drawn[0] == drawn[1]
    assert (now["Status"] == "Open").sum() >= 2 and (now["Status"] == "Closed").sum() >= 2


def test_one_builder_for_the_page_and_its_download():
    homes = [p.relative_to(ROOT).as_posix() for p in sorted((ROOT / "src").rglob("*.py"))
             if any(isinstance(n, ast.FunctionDef) and n.name == "trades_table"
                    for n in ast.parse(p.read_text(encoding="utf-8")).body)]
    assert homes == ["src/engine/portfolio_report.py"]
    # The download reads none of the engine's trade fields: it only formats the page's table.
    src = inspect.getsource(bx.trades_file)
    assert not [f for f in ("Holding (Days)", "Reason for Exit", "Entry Price", "Exit Date", "Entry Rank", "Sector")
                if f'"{f}"' in src]
    tree = ast.parse((ROOT / "src/ui/views/backtest_view.py").read_text(encoding="utf-8"))
    bodies = {n.name: ast.unparse(n) for n in tree.body if isinstance(n, ast.FunctionDef)}
    assert "_trades(_res, _h)" in bodies["_derived"] and "trades_file(_trades(res, h))" in bodies["_export"]
    assert [name for name, body in bodies.items() if "trades_table(" in body] == ["_trades"]


def test_the_download_writes_the_pages_table_under_its_names_in_entry_order():
    px, res, h = _run()
    page = bv._trades(res, h)
    file = bx.trades_file(page)
    assert list(file.columns) == bx.TRADE_COLUMNS == ["Trade #", *pr.TRADE_FIELDS, "Mark date"]
    assert len(file) == len(page) and file["Trade #"].tolist() == list(range(1, len(file) + 1))
    keys = list(zip(file["Entry date"], file["Symbol"]))
    assert keys == sorted(keys)
    page = page.sort_values(["Entry date", "Symbol"], kind="stable").reset_index(drop=True)

    def iso(s):
        return [("" if v is None or pd.isna(v) else f"{pd.Timestamp(v):%Y-%m-%d}") for v in s]
    for col in ("Entry signal date", "Entry date", "Exit signal date", "Exit date"):
        assert file[col].tolist() == iso(page[col]), col
    for col, places in (("Entry price", 4), ("Entry weight %", 3), ("Exit price", 4), ("Return %", 2)):
        np.testing.assert_array_equal(file[col].to_numpy(float), pd.to_numeric(page[col]).round(places).to_numpy(float))
    for col in ("Entry rank", "Exit rank", "Days held"):
        pd.testing.assert_series_equal(file[col], pd.to_numeric(page[col]).astype("Int64"), check_names=False)
    # The page's words have no status mark, so stripping one changes nothing.
    for col in ("Symbol", "Industry", "Exit rule", "Status"):
        assert file[col].tolist() == page[col].tolist(), col
    # The one column the page has not: an open trade's mark, the session its days held run to.
    opened = file["Status"] == "Open"
    assert (file.loc[~opened, "Mark date"] == "").all()
    for _, r in file[opened].iterrows():
        assert r["Exit price"] == round(float(px.loc[r["Mark date"], r["Symbol"]]), 4)


def test_the_download_carries_the_live_month_fields_the_page_fills():
    px, res, h = _run()
    file = bx.trades_file(bv._trades(res, h))
    row = file[(file["Symbol"] == "S5") & (file["Entry date"] == f"{px.index[-5]:%Y-%m-%d}")].iloc[0]
    assert row["Entry rank"] == 7 and row["Entry weight %"] == 12.5      # from its buy line in the rebalance log
    assert row["Entry signal date"] == f"{px.index[-6]:%Y-%m-%d}"         # the session before the fill
    assert row["Industry"] == "IT"                                       # the run's industry map, for a blank sector
    assert row["Exit rule"] == "Still held" and row["Status"] == "Open" and row["Exit date"] == ""
    assert row["Mark date"] == f"{px.index[-1]:%Y-%m-%d}"


def test_the_rules_file_names_the_columns_as_the_file_does():
    px, res, h = _run()
    file = bx.trades_file(bv._trades(res, h))
    spec = bx.RunSpec(mode="Research run", universe="Test index", benchmark="Nifty 500", first_fill=None,
                      last_session=None, top_n=4, rebal_freq=21, buffer_n=6, weight_method="Equal Weight",
                      cost_bps=30.0, stock_cap=0.4, sector_cap=0.6, weights=(1, 1, 1, 1, 1), liquidity_floor_cr=0.0,
                      price_basis="synthetic closes", has_industry_map=True, stats=res["stats"])
    rules = bx.rules_table(spec, file)
    cols = rules[rules["Section"] == "Columns in the trades file"]
    assert cols["Item"].tolist() == list(file.columns) == list(bx.COLUMN_NOTES)
    text = rules.to_csv(index=False)
    assert not [old for old in ("Holding days", "Reason for exit", "Price return %", "Mark price") if old in text]
    assert "Return % in the trades file is before costs" in text
