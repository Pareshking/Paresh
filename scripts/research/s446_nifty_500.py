"""S446: the site's rule on the Nifty 500, 2026 worked out and the January 2027 portfolio. Read only: it writes into
--out and nowhere else.

    UMIYA_SCREENER_URL=<store> UMIYA_NSE_LONG_URL=<folder of nse_closes.parquet> UMIYA_DATA_DIR=<cache> \
        python scripts/research/s446_nifty_500.py --out docs/archive/S446_NIFTY_500
        (with --check: the comparison with the 750 and the tests of the January portfolio, into checks.json)
    ... --check     the comparison with the 750 and the tests of the January portfolio, into checks.json

No second engine. Every step is a function the site or the monthly freeze already calls: the price frame
(nse_prices.basis_frame), the former members (former_members.with_former_members), the industries of the cap
(model_record.record_cap), the live record's run (model_record.record_run_uncached: each month's portfolio and the one
held now) and the freeze's own run (run_backtest with RECORD_CONFIG, as scripts/update_track_record.py calls it), the
months read off its curve by calendar_month_returns. What is added is one entry in the tables of systems, held in
this process only: the key "500", its list (membership_history.json, indices.nifty_500) and its first month.

The 750 goes through the same lines three times: with the portfolios the record stored (as the pages and the freeze
run it), without them (as its January to September were worked out, and as the Nifty 500 must be, which has none
stored) and through the freeze's call.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from src.engine import extra_universe, freeze_bundle, index_universe, model_record, rebalance_calendar, systems  # noqa: E402
from src.engine.backtester import run_backtest  # noqa: E402
from src.engine.extra_universe import SYSTEM_750  # noqa: E402
from src.engine.membership import HISTORY_PATH, members_on  # noqa: E402
from src.engine.track_record import (LEDGER_PATH, RECORD_CONFIG, calendar_month_returns,  # noqa: E402
                                     config_fingerprint_for_month, config_for_month, load_ledger, months_to_cover,
                                     run_backtest_kwargs)
from src.loaders import extra_universe_loader, former_members, nse_prices, price_source  # noqa: E402
from src.loaders.price_loader import fetch_benchmark_history  # noqa: E402

SYSTEM_500 = "500"
INDEX = {SYSTEM_750: "nifty_total_market", SYSTEM_500: "nifty_500"}
LIST_FILE = {SYSTEM_750: former_members.INDEX_FILE, SYSTEM_500: ROOT / "data" / "indices" / "ind_nifty500list.csv"}
MONTH = pd.Period("2027-01", freq="M")
IST = timezone(timedelta(hours=5, minutes=30))
PLAN = ROOT / "docs" / "archive" / "S358_PLAN_30_DEC_2026.md"   # the 750's January shares, saved from the page before its trades


def register(since: str | None = None) -> None:
    """The Nifty 500 in this process's tables of systems, with the 750's first month (January 2026). `since`: the
    list's history from that day only (a test of how much the older leavers in the frame move)."""
    extra_universe.SYSTEM_INCEPTION[SYSTEM_500] = str(systems.INCEPTION)
    before = systems.membership_for

    def membership_for(system: str):
        if system != SYSTEM_500:
            return before(system)
        history = index_universe.index_history(INDEX[SYSTEM_500])
        if since is None:
            return history
        on = pd.Timestamp(since)
        return {**history, "baseline": {"date": since, "symbols": sorted(members_on(history, on))},
                "changes": [c for c in history["changes"] if pd.Timestamp(c["date"]) > on]}

    systems.membership_for = model_record.membership_for = membership_for


def cut(until: str) -> None:
    """NSE's closes end at `until` in this process: a run that cannot have read a later one."""
    read = nse_prices.load

    def load(*args, **kwargs):
        data = read(*args, **kwargs)
        return None if data is None else {**data, "closes": data["closes"].loc[:until], "of": (data.get("of"), until)}

    nse_prices.load = load


def sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def closes_for(system: str, store: pd.DataFrame) -> pd.DataFrame:
    """Screener's closes of the system's list of today, as update_track_record.main takes them."""
    listed = pd.read_csv(LIST_FILE[system])
    symbols = [str(s).strip() for s in listed["Symbol"]]
    closes = store.xs("Close", axis=1, level=-1)
    closes.index = pd.DatetimeIndex(closes.index).normalize()
    closes = closes[~closes.index.duplicated(keep="last")].sort_index()
    return closes[[s for s in symbols if s in closes.columns]].astype(float)


def live(system: str, closes: pd.DataFrame, bench: pd.Series, *, stored: bool) -> dict:
    """The live record's run (what the pages show), holding the stored portfolios or none of them."""
    load = freeze_bundle.load_books
    if not stored:
        freeze_bundle.load_books = lambda *a, **k: {}
    try:
        return model_record.record_run_uncached(closes, bench, system)
    finally:
        freeze_bundle.load_books = load


def freeze(system: str, closes: pd.DataFrame, bench: pd.Series, store: pd.DataFrame) -> dict:
    """The monthly freeze's call (update_track_record.main), with no stored portfolio, as a rebuild runs it."""
    membership = systems.membership_for(system)
    start = systems.inception(system)
    months = months_to_cover(pd.Timestamp(closes.index[-1]), start)
    frame, info = nse_prices.basis_frame(closes, membership, months=months, screener=store)
    frame = former_members.with_former_members(frame, membership)
    months = months_to_cover(pd.Timestamp(frame.index[-1]), start)
    sector_map, before = model_record.record_cap(frame.columns, system, dict(RECORD_CONFIG))
    out = run_backtest(f"s446_{system}_{months}_{frame.shape[1]}", frame, **run_backtest_kwargs(RECORD_CONFIG), sector_map=sector_map,
                       sector_before=before, _benchmark_close=bench, backtest_months=months, _membership=membership,
                       _actions=[])
    return {**out, "frame": frame, "info": info, "sector_map": sector_map}


def months_of(run: dict) -> pd.DataFrame:
    """Each calendar month's return and the index's, and this month's so far."""
    out = pd.DataFrame({"portfolio": calendar_month_returns(run["equity_curve"]), "index": calendar_month_returns(run["benchmark"])})
    return out[out.index >= systems.INCEPTION]


def portfolio(run: dict, fill: pd.Timestamp) -> pd.DataFrame:
    """The trades and holdings struck at `fill`: symbol, act (bought, kept, sold), weight, price, the reason given."""
    book = run["tradebook"]
    rows = book[pd.to_datetime(book["Period Start"]) == fill]
    act = {"🟢": "bought", "🔴": "sold", "⚪": "kept"}
    return pd.DataFrame({"symbol": rows["Symbol"], "act": [act[a[0]] for a in rows["Action"]], "weight_pct": rows["Weight %"],
                         "price": rows["Price"], "return_pct": 100 * rows["Return %"], "reason": rows["Reason / Signal"]}
                        ).reset_index(drop=True)


def fills(run: dict) -> list[pd.Timestamp]:
    return sorted(pd.to_datetime(run["tradebook"]["Period Start"]).unique())


def held(run: dict, fill: pd.Timestamp) -> dict[str, float]:
    rows = portfolio(run, fill)
    return {r.symbol: float(r.weight_pct) for r in rows.itertuples() if r.act != "sold"}


def planned() -> dict[str, int]:
    """{share: place} of the 750's January portfolio as the page showed it before the trades (S358)."""
    text = PLAN.read_text(encoding="utf-8").split("## Nifty Total Market (750)")[1].split("## Nifty 1000")[0]
    bought = text.split("**Purchases")[1].split("Next in line")[0]
    out = {m[0]: int(m[1]) for m in re.findall(r"^\| (\S+) \| [^|]+ \| #(\d+) ", bought, flags=re.M)}
    stay = text.split("**Stay")[1]
    return out | {m[0]: int(m[1]) for m in re.findall(r"(\S+) #(\d+)", stay)}


def check(out: Path, store: pd.DataFrame, bench: pd.Series) -> int:
    """checks.json: the same lines on the 750 against what is published for it, and the January portfolio under other
    price frames."""
    c750, c500 = closes_for(SYSTEM_750, store), closes_for(SYSTEM_500, store)
    register()
    published, alone = live(SYSTEM_750, c750, bench, stored=True), live(SYSTEM_750, c750, bench, stored=False)
    table, page = months_of(freeze(SYSTEM_750, c750, bench, store)), months_of(alone)
    ledger = load_ledger(LEDGER_PATH)["months"]
    months = {m: {"published_as": r["origin"], "published": r["strategy"], "same_code": round(float(table.at[pd.Period(m, "M"), "portfolio"]), 6),
                  "the_pages_path": round(float(page.at[pd.Period(m, "M"), "portfolio"]), 6)} for m, r in ledger.items()}
    for row in months.values():
        row["difference"] = round(row["same_code"] - row["published"], 6)
    stored: dict[str, dict[str, float]] = {}
    for month in freeze_bundle.load_books()[SYSTEM_750].values():
        for r in month["book"]:
            if "SELL" not in r["Action"]:
                stored.setdefault(str(r["Period Start"])[:10], {})[r["Symbol"]] = float(r["Weight %"])
    books = {}
    for day, book in sorted(stored.items()):
        mine = held(alone, pd.Timestamp(day))
        books[day] = {"stored": len(book), "only_stored": sorted(set(book) - set(mine)), "only_worked_out": sorted(set(mine) - set(book)),
                      "largest_weight_gap_points": round(max(abs(book[s] - mine[s]) for s in set(book) & set(mine)), 6)}
    last = fills(alone)[-1]
    place = {r["Symbol"]: r["Rank at Signal"] for r in alone["month_changes"].to_dict("records")}
    plan, mine, pages = planned(), held(alone, last), held(published, last)
    january = {"before_the_trades": len(plan), "only_in_the_plan": sorted(set(plan) - set(mine)), "only_worked_out": sorted(set(mine) - set(plan)),
               "places_that_differ": {s: [plan[s], place.get(s)] for s in plan if s in mine and plan[s] != place.get(s)},
               "largest_weight_gap_to_the_pages_points": round(max(abs(pages[s] - mine.get(s, 0)) for s in pages), 6)}

    main_run = live(SYSTEM_500, c500, bench, stored=False)
    base, base_months = held(main_run, fills(main_run)[-1]), months_of(main_run)["portfolio"].round(6)
    tests = {}

    def against(name: str, run: dict) -> None:
        other, day = held(run, fills(run)[-1]), fills(run)[-1]
        both = set(base) & set(other)
        early = {str(f.date()): sorted(set(held(run, f)) ^ set(held(main_run, f))) for f in fills(run)[:-1]}
        theirs = months_of(run)["portfolio"].round(6)
        moved = {str(m): [float(base_months[m]), float(theirs[m])] for m in theirs.index.intersection(base_months.index)
                 if abs(theirs[m] - base_months[m]) > 1e-6}
        tests[name] = {"bought_at": f"{day:%Y-%m-%d}", "in_both": len(both), "only_here": sorted(set(other) - set(base)), "only_in_january_2027_json": sorted(set(base) - set(other)),
                       "largest_weight_gap_points": round(max(abs(base[s] - other[s]) for s in both), 6),
                       "earlier_months_with_other_shares": {k: v for k, v in early.items() if v},
                       "months_that_differ_here_and_there": moved}

    original = systems.membership_for
    for since, name in (("2021-10-29", "the list's leavers since October 2021 only, as the 750's frame"), ("2025-12-31", "the list's leavers of 2026 only")):
        register(since)
        against(name, live(SYSTEM_500, c500, bench, stored=False))
        systems.membership_for = model_record.membership_for = original
    wide = pd.concat([c500, c750[[c for c in c750.columns if c not in c500.columns]]], axis=1)
    against("the 750's shares in the frame too, only the Nifty 500's may be held", live(SYSTEM_500, wide, bench, stored=False))
    smaller = [s for s in extra_universe_loader.members()["Symbol"] if s not in wide.columns]
    wide = pd.concat([wide, store.xs("Close", axis=1, level=-1).reindex(columns=smaller).astype(float)], axis=1)
    against("Ultra Nano's shares in the frame as well, as the freeze would read them today (its fallback for a system it does not know)",
            live(SYSTEM_500, wide, bench, stored=False))
    cut("2026-12-31")
    against("no price after 31 December 2026 read", live(SYSTEM_500, c500.loc[:"2026-12-31"], bench.loc[:"2026-12-31"], stored=False))
    result = {"made": f"{datetime.now(IST):%Y-%m-%d %H:%M:%S} IST", "the_750": {"months": months, "stored_portfolios": books, "january_2027": january},
              "the_nifty_500s_january_portfolio": tests}
    (out / "checks.json").write_text(json.dumps(result, indent=1, ensure_ascii=False, default=str) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=1, ensure_ascii=False, default=str))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--check", action="store_true", help="the comparison with the 750 and the tests, into checks.json")
    ap.add_argument("--dump", type=Path, help="a folder for the working tables (not kept)")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    body, source = price_source.fetch_screener_store_bytes()
    store = pd.read_parquet(io.BytesIO(body))
    bench = fetch_benchmark_history(period="5y")
    if args.check:
        return check(args.out, store, bench)
    register()
    worked = datetime.now(IST)

    c750, c500 = closes_for(SYSTEM_750, store), closes_for(SYSTEM_500, store)
    runs = {"750 as published": live(SYSTEM_750, c750, bench, stored=True),
            "750 worked out": live(SYSTEM_750, c750, bench, stored=False),
            "500 worked out": live(SYSTEM_500, c500, bench, stored=False)}
    frozen = {"750": freeze(SYSTEM_750, c750, bench, store), "500": freeze(SYSTEM_500, c500, bench, store)}

    five = runs["500 worked out"]
    meta = five["live_meta"]
    signal = rebalance_calendar.signal_day(MONTH - 1, pd.DatetimeIndex(frozen["500"]["frame"].index))
    fill = fills(five)[-1]
    now = portfolio(five, fill)
    places = {r["Symbol"]: r["Rank at Signal"] for r in five["month_changes"].to_dict("records")}
    since = {r["Symbol"]: pd.Timestamp(r["Entry Date"]) for r in five["month_changes"].to_dict("records") if pd.notna(r["Entry Date"])}
    frame = frozen["500"]["frame"]
    sectors = frozen["500"]["sector_map"]
    the_750 = held(runs["750 as published"], fills(runs["750 as published"])[-1])
    names = dict(zip(*[pd.read_csv(LIST_FILE[SYSTEM_750])[c].astype(str) for c in ("Symbol", "Company Name")]))

    def row(r) -> dict:
        place = places.get(r.symbol)
        out = {"symbol": r.symbol, "company": names.get(r.symbol, r.symbol), "industry": sectors.get(r.symbol),
               "place": int(place) if isinstance(place, (int, float)) or str(place).isdigit() else None,
               "close_30_dec": round(float(frame.at[signal, r.symbol]), 2), "close_31_dec": round(float(frame.at[fill, r.symbol]), 2)}
        if r.act == "sold":
            return out | {"held_since": f"{since[r.symbol]:%Y-%m-%d}", "return_pct": round(r.return_pct, 2), "reason": r.reason}
        return out | {"weight_pct": round(r.weight_pct, 4), "act": r.act, "held_since": f"{since[r.symbol]:%Y-%m-%d}",
                      "also_in_the_750s": r.symbol in the_750}

    shares = sorted((row(r) for r in now.itertuples() if r.act != "sold"), key=lambda x: (x["place"] is None, x["place"]))
    sold = [row(r) for r in now.itertuples() if r.act == "sold"]
    members = members_on(systems.membership_for(SYSTEM_500), rebalance_calendar.member_day(signal), canonical=True)
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    record = {
        "what": "The January 2027 portfolio of the site's rule on the Nifty 500, on paper (S446). Worked out after its purchase "
                "date, so it is not a recorded month; no later price was read for the choice of shares.",
        "worked_out_at_ist": f"{worked:%Y-%m-%d %H:%M:%S} IST",
        "system": {"key": SYSTEM_500, "pool": "Nifty 500, the list in force from 1 January 2027", "members": len(members)},
        "decided_on_close": f"{signal:%Y-%m-%d}", "bought_at_close": f"{fill:%Y-%m-%d}",
        "shares": shares, "sold_on_31_december": sold, "bought_on_31_december": [s["symbol"] for s in shares if s["act"] == "bought"],
        "cash_pct": round(100 - sum(s["weight_pct"] for s in shares), 4),
        "also_in_the_750s_january_portfolio": sorted(s["symbol"] for s in shares if s["also_in_the_750s"]),
        "only_in_the_750s_january_portfolio": sorted(set(the_750) - {s["symbol"] for s in shares}),
        "rule": {k: v for k, v in config_for_month(RECORD_CONFIG, MONTH).items()},
        "rule_fingerprint": config_fingerprint_for_month(RECORD_CONFIG, MONTH),
        "code_commit": commit, "script": "scripts/research/s446_nifty_500.py",
        "files_sha256": {
            "ranking_price_store": hashlib.sha256(body).hexdigest(),
            "nse_closes_two_years": sha(nse_prices.closes_path()),
            "data/nse_prices/actions.parquet": sha(nse_prices.DIR / "actions.parquet"),
            "data/nse_prices/notes.json": sha(nse_prices.DIR / "notes.json"),
            "data/former_member_prices.parquet": sha(former_members.PRICES_FILE),
            "data/membership_history.json": sha(HISTORY_PATH),
            "data/benchmarks.csv": sha(ROOT / "data" / "benchmarks.csv"),
        },
        "prices_reach": f"{pd.Timestamp(meta['as_of']):%Y-%m-%d}",
    }
    (args.out / "january_2027.json").write_text(json.dumps(record, indent=1, ensure_ascii=False, default=str) + "\n", encoding="utf-8")

    ledger = load_ledger(LEDGER_PATH)["months"]
    table = {k: months_of(r).round(6) for k, r in frozen.items()}   # as the ledger stores a month
    rows = []
    for m, r in table["500"].iterrows():
        fill_day = [f for f in fills(five) if rebalance_calendar.fill_book(f).to_period("M") == m]
        book = portfolio(five, fill_day[0]) if fill_day else pd.DataFrame(columns=["act", "symbol"])
        was = ledger.get(str(m), {})
        rows.append({"month": str(m), "made": "worked out", "portfolio_pct": round(100 * r["portfolio"], 2), "nifty_500_pct": round(100 * r["index"], 2),
                     "difference_points": round(100 * (r["portfolio"] - r["index"]), 2), "bought": int((book["act"] == "bought").sum()),
                     "sold": int((book["act"] == "sold").sum()), "the_750_same_code_pct": round(100 * table["750"].at[m, "portfolio"], 2),
                     "the_750_published_pct": round(100 * was["strategy"], 2) if was else None, "the_750_published_as": was.get("origin"),
                     "shares": " ".join(sorted(book[book["act"] != "sold"]["symbol"]))})
    out = pd.DataFrame(rows)
    out[out["month"] < str(MONTH)].to_csv(args.out / "months_2026.csv", index=False)

    if args.dump:
        args.dump.mkdir(parents=True, exist_ok=True)
        pd.to_pickle({"runs": {k: {x: v.get(x) for x in ("tradebook", "live_book", "month_changes", "live_meta", "equity_curve", "benchmark", "stats")}
                               for k, v in runs.items()}, "frozen": {k: {x: v.get(x) for x in ("tradebook", "equity_curve", "benchmark", "stats", "frame", "info", "sector_map")}
                                                                 for k, v in frozen.items()}, "table": table}, args.dump / "runs.pkl")
    print(json.dumps(record, indent=1, ensure_ascii=False, default=str)[:6000])
    print(out.drop(columns="shares").to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
