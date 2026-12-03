"""How much dividend income the momentum book gives up against the index it is
compared with (audit 11 Nov 2026, TODO S125; read-only research).

Every return on the site is price only, on both sides, so this gap is not in any
figure shown. It measures, from NSE's own corporate-action rows (the long file's
actions pack, release data-latest) and NSE's raw closes (the raw pack):

  book      the record's rules on the Nifty 500 from 2010 (six-monthly reset, the
            15% hold cap, 5% buys, as in cost_and_index_tax.py): each period's
            holdings at their weights, each dividend's amount over the raw close
            before its ex-date
  members   the same yield for an equal-weighted book of the Nifty 500's members
            on each date (point-in-time). Not the index, which is cap-weighted:
            equal weight is the like-for-like baseline for an equal-weight book.

Coverage: the actions pack is NSE's daily Bc files only, complete from 2020; the
summary is 2020-2025. Even there some dividends are missing (INFY shows one a year,
not two), so both yields read low; the gap between them is what this measures.

A dividend is "in prices" when the adjuster applied it (nse_adjusted.action_factors,
verdict "large dividend": 10% of the last close or more, LARGE_DIVIDEND, and the
ex-date close fell by at least half the payout). A large dividend the adjuster
did not apply is in no price, so it is counted on its own and in the gap; one
the adjuster marked a duplicate of a payout already counted is left out. Each
dividend is booked to its ex-date's year (S264 C14-015: every 10%+ dividend was
put "in prices", and booked to its period's start year). Weights are each
period's starting weights (drift inside a period is ignored).

Renamed stocks: dividends and raw closes are filed under the ticker of their day;
the book holds the latest ticker. The long file's report maps one to the other
(`renames_landed`), and members are asked for in the same latest-ticker form.

    python scripts/research/dividend_gap.py <nse_long_close.parquet> <nse_actions_pack.parquet> \
        <nse_raw_pack.parquet> <nse_long_report.json>
"""
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts" / "research"))
import rebalance_rules_after_tax as rr  # noqa: E402
from src.engine import index_universe as iu  # noqa: E402
from src.engine.membership import members_on  # noqa: E402
from src.loaders.nse_adjusted import LARGE_DIVIDEND, _dividends, action_factors  # noqa: E402

RULE = "4 semi_reset"
# Where each dividend's income is: not in any price (small, or large and not applied), or in the prices.
BUCKETS = ("small", "large, not applied", "large, in prices")


def dividend_yields(actions: pd.DataFrame, raw: pd.DataFrame) -> pd.DataFrame:
    """(symbol, ex-date, yield on the last raw close, bucket), one row per payout."""
    raw = raw[(raw["mkt"] == "N")].sort_values("date")
    close = raw.pivot_table(index="date", columns="symbol", values="close", aggfunc="last")
    close.index = pd.DatetimeIndex(close.index)
    return classify(_dividends(actions), close, action_factors(close, actions)[1])


def classify(divs: pd.DataFrame, close: pd.DataFrame, verdicts: pd.DataFrame) -> pd.DataFrame:
    """Each dividend's yield and bucket, from the adjuster's own verdicts (`action_factors`' rows)."""
    v = verdicts[verdicts["kind"] == "dividend"]
    verdict = {(str(r.symbol), pd.Timestamp(r.date)): r.verdict for r in v.itertuples(index=False)}
    rows = []
    for r in divs.itertuples(index=False):
        if r.symbol not in close.columns or not (r.amount > 0):
            continue
        s = close[r.symbol]
        when = pd.Timestamp(r.date)
        before = s[s.index < when].dropna()
        if before.empty or (when - before.index[-1]).days > 10:
            continue
        said = verdict.get((str(r.symbol), when))
        if said == "duplicate":
            continue                      # the same payout, read on another date for the same session
        y = float(r.amount) / float(before.iloc[-1])
        bucket = ("large, in prices" if said == "large dividend" else
                  "large, not applied" if y >= LARGE_DIVIDEND else "small")
        rows.append({"symbol": r.symbol, "date": when, "y": y, "bucket": bucket})
    return pd.DataFrame(rows, columns=["symbol", "date", "y", "bucket"])


def book_by_year(divs: pd.DataFrame, weights: pd.Series, into: dict[int, dict[str, float]]) -> None:
    """Add each dividend's weighted yield to its ex-date's year and bucket."""
    if divs.empty:
        return
    w = weights.reindex(divs["symbol"]).fillna(0.0).to_numpy()
    part = pd.Series(divs["y"].to_numpy() * w, index=divs.index)
    for (yr, bucket), v in part.groupby([divs["date"].dt.year, divs["bucket"]]).sum().items():
        into.setdefault(int(yr), dict.fromkeys(BUCKETS, 0.0))[bucket] += float(v)


def main(long_path: str, actions_path: str, raw_path: str, report_path: str) -> None:
    close = pd.read_parquet(long_path)
    if "date" in close.columns:
        close = close.set_index("date")
    close.index = pd.DatetimeIndex(close.index)
    bench = pd.read_csv(ROOT / "data" / "benchmarks.csv", parse_dates=["date"]).set_index("date")["nifty500"]
    res, _ = rr.run(close, bench, "nifty_500", "2010-01-01", RULE)
    tb = res["tradebook"]
    tb = tb[tb["Action"].astype(str).str.contains("BUY|HOLD", regex=True)].copy()
    tb["start"] = pd.to_datetime(tb["Period Start"])
    starts = sorted(tb["start"].unique())
    end_of = dict(zip(starts, starts[1:] + [pd.Timestamp(res["equity_curve"].index[-1])]))

    divs = dividend_yields(pd.read_parquet(actions_path), pd.read_parquet(raw_path,
                           columns=["date", "mkt", "symbol", "close"]))
    divs = divs[(divs["y"] > 0) & (divs["y"] < 1)]
    renames = json.loads(Path(report_path).read_text(encoding="utf-8")).get("renames_landed", {})
    divs["symbol"] = divs["symbol"].map(lambda x: renames.get(x, x))
    membership = iu.index_history("nifty_500")

    book, members = {}, {}
    for st in starts:
        en = end_of[st]
        held = tb[tb["start"] == st].set_index("Symbol")["Weight %"].astype(float) / 100
        d = divs[(divs["date"] > st) & (divs["date"] <= en)]
        book_by_year(d, held, book)
        mem = members_on(membership, st, canonical=True) or set()
        if mem:
            book_by_year(d[d["symbol"].isin(mem)], pd.Series(1.0 / len(mem), index=sorted(mem)), members)

    out = pd.DataFrame({f"{who} {b} %": {y: v[b] * 100 for y, v in got.items()}
                        for who, got in (("book", book), ("members", members)) for b in BUCKETS}).sort_index()
    out = out.fillna(0.0)
    for who in ("book", "members"):
        out[f"{who} not in prices %"] = out[f"{who} small %"] + out[f"{who} large, not applied %"]
    out["gap, not in prices, pts"] = out["members not in prices %"] - out["book not in prices %"]
    print(out.round(2).to_string())
    # The pack holds NSE's daily Bc files only; they cover every session from 2020
    # (2010 and 2019 in part, 2011-18 hardly at all). The yearly lists that fill
    # 2011-18 are on R2. So the full years are 2020-2025.
    full = out.loc[2020:2025]
    print("\n2020-2025 a year: book", round(full["book not in prices %"].mean(), 2), "% not in prices (of it",
          round(full["book large, not applied %"].mean(), 2), "% large, not applied; +",
          round(full["book large, in prices %"].mean(), 2), "% large, in prices); members",
          round(full["members not in prices %"].mean(), 2), "%; gap", round(full["gap, not in prices, pts"].mean(), 2), "pts")
    print("large dividends not applied (in no price):", int((divs["bucket"] == "large, not applied").sum()),
          "; applied:", int((divs["bucket"] == "large, in prices").sum()), "; small:", int((divs["bucket"] == "small").sum()))


if __name__ == "__main__":
    main(*sys.argv[1:5])
