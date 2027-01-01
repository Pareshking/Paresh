"""Check the long NSE price file against independent price histories, every stock, every day.

    python scripts/audit_long_prices.py --ours nse_long_close.parquet \
        --ref yahoo=yahoo_close.parquet --ref screener=screener_prices.parquet --out audit/

The long file (scripts/build_nse_long_prices.py) is NSE's own closes adjusted
for splits, bonuses and demergers on today's basis. A reference adjusted the
same way should sit on the same level every day, so the log of ours / theirs is
flat. Three checks:

1. LEVELS. For each stock and reference, the share of common days within 2%
   and within 5% (dividends are not in either; a reference that adjusts for
   them drifts slowly, never steps).
2. BREAKS. Days the log ratio steps by more than 5% and stays there (the
   median of the next 10 common days against the previous 10), one per event
   (a step within 10 common days of the last is the same one). Whichever
   series moved that day is the one at fault: ours jumping while the
   reference is flat is an action we missed, or applied wrongly.
3. BIG MOVES. Every day our close moved more than 21% either way. Each
   reference covering the day either agrees (moved the same way within 5%,
   or over the two days around it, as references sometimes date a split a
   day apart) or is flat (moved less than 10%). Confirmed when more agree
   than are flat, fake when more are flat, disputed on a tie, unverified
   when no reference covers it.

A reference is wide (dates x symbols), or a (symbol, field) frame with a Close
field, or a folder that holds SS's store as the Friday job saves it (`store`).
Nothing here reaches the network.

--raw-pack is the build's raw-history pack (nse_raw_pack.parquet, written next
to the long file, which is where it is looked for when not given). Our close
over NSE's raw close is the factor the build applied, so the day it last
changes is the stock's last action; LEVELS uses it (see `levels`).

--no-confirm names references that leave some older actions unadjusted (NSE's
MarketLens keeps BHARTIARTL's 2009 and TATACONSUM's 2010 splits as raw falls;
TejHQ adjusts only within an ISIN, and a split changes it). Such a reference
can show a move is fake -- flat on the day ours jumped -- but its own jump
never confirms ours.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

BIG = np.log(1.21)       # the owner's line (2026-10-03): a move beyond 21% either way
STEP = np.log(1.05)      # a break in the level against a reference
SAME = np.log(1.05)      # a reference "moved the same way" within 5%
FLAT = np.log(1.10)      # a reference that moved less than 10% did not see the move
WINDOW = 10              # common days either side of a break
STORE_SESSIONS = 1000    # SS's first page, held of every share
DIVIDEND_FLOOR = 0.03    # dividends of this part of the last close or more are looked up for a break: STEP is 4.8% of it, less the day's noise
DIVIDEND_DAYS = 5        # calendar days between a break and the ex-date that explains it
DIVIDEND_MATCH = 0.015   # the break's step against the dividend's own
ACTION_STEP = np.log(1.005)  # ours / NSE's raw close changing by more than 0.5%: an action applied that day


def store(folder: Path) -> pd.DataFrame:
    """SS's store (ss_prices_*.parquet, a row a share and day, in paise) as one table in rupees: its last STORE_SESSIONS sessions. The job renews it
    every Friday and takes a share anew after a split, so this reference ends where the long file does, where a copy of it ages with every action
    (the one of 1 October 2026 did). Every share has these sessions; older ones are held of some only, with split-offs SS never took out."""
    files = sorted(folder.glob("*prices_*.parquet"))
    if not files:
        raise FileNotFoundError(f"{folder}: no ss_prices_*.parquet")
    rows = pd.concat([pd.read_parquet(f, columns=["date", "symbol", "close"]) for f in files], ignore_index=True)
    return rows.assign(date=pd.to_datetime(rows["date"]), close=rows["close"] / 100).pivot(index="date", columns="symbol", values="close").iloc[-STORE_SESSIONS:]


def closes(path: Path) -> pd.DataFrame:
    frame = store(path) if path.is_dir() else pd.read_parquet(path)
    if isinstance(frame.columns, pd.MultiIndex):
        frame = frame.xs("Close", axis=1, level=1)
    frame.index = pd.DatetimeIndex(frame.index).normalize()
    frame = frame[~frame.index.duplicated(keep="last")].sort_index()
    return frame.apply(pd.to_numeric, errors="coerce").where(lambda x: x > 0).astype("float64")


def last_actions(ours: pd.DataFrame, raw: pd.DataFrame) -> pd.DataFrame:
    """Per stock: the last day the build's factor (our close / NSE's raw close) changes, i.e. the stock's last
    action applied (NaT if none), and the first and last days NSE's raw close covers it.

    A day NSE did not deal in the stock (a BSE-filled cell, a gap) has no factor and is skipped; a change is dated
    to the next day both are held. A hand correction (notes.json) moves the factor for its day too.
    """
    cols = ours.columns.intersection(raw.columns)
    f = np.log(ours[cols].astype("float64") / raw[cols].reindex(ours.index))
    f = f.where(np.isfinite(f))
    step = f.ffill().diff().abs() > ACTION_STEP
    return pd.DataFrame({
        "last_action": step.apply(lambda s: s.index[s.to_numpy()].max() if s.any() else pd.NaT),
        "raw_first": f.apply(lambda s: s.first_valid_index()),
        "raw_last": f.apply(lambda s: s.last_valid_index()),
    })


def levels(ours: pd.DataFrame, ref: pd.DataFrame, actions: pd.DataFrame | None = None) -> pd.DataFrame:
    """Per stock: common days, and the share within 2% and 5% of the reference.

    A reference is a snapshot: a split, bonus or consolidation after its last day
    puts our whole adjusted history at one clean ratio to it (TECHM's 1:1 bonus of
    30 Nov 2026 at x0.5, CCAVENUE's Re 1 -> Rs 10 consolidation of 13 Oct 2026 at
    x10, against references ending 1 Oct 2026). Such a stock is compared on that
    ratio and named in `after_reference` (the ratio's label), so the share measures
    the level, not the snapshot's age. A wrong action after the snapshot would sit
    on a clean ratio too: the Screener audit, on today's data, is the check for it.

    Only a reference whose last close for the stock is before ours can be a snapshot
    taken before an action: one that runs to our last close and sits on a clean ratio
    is a level fault and is scored as one (S264 C10-013). With `actions` (last_actions
    on the build's raw pack), the ratio is given only where the reference's last close
    is before the stock's last action: a stock whose whole history sits on a clean ratio
    with no action after the snapshot is a level fault (a wrong split applied to all of
    it). Where the raw closes do not cover the stock from the reference's last close to
    ours (a rename, a BSE-filled end), or no `actions` are given, the action is not
    checked and the ratio is given as before; `action_checked` says which.
    """
    cols = ours.columns.intersection(ref.columns)
    a, b = ours[cols].align(ref[cols], join="inner")
    lr = np.log(a / b)
    n = lr.notna().sum()
    med = lr.median()
    after = pd.Series("", index=lr.columns, dtype=object)
    checked = pd.Series(False, index=lr.columns)
    for c in lr.columns:
        m = med[c]
        if not np.isfinite(m) or abs(m) <= np.log(1.02) or n[c] == 0:
            continue
        ref_last, our_last = ref[c].last_valid_index(), ours[c].last_valid_index()
        if ref_last is None or our_last is None or ref_last >= our_last:
            continue
        if actions is not None and c in actions.index:
            act = actions.loc[c]
            if pd.notna(act["raw_first"]) and act["raw_first"] <= ref_last and act["raw_last"] >= our_last:
                checked[c] = True
                if pd.isna(act["last_action"]) or act["last_action"] <= ref_last:
                    continue   # no action after the snapshot: the ratio is ours, a level fault
        label = ratio_name(float(np.exp(m)))
        if label and ((lr[c] - m).abs() <= np.log(1.02)).sum() / n[c] >= 0.99:
            after[c] = label
    shift = med.where(after != "", 0.0)
    lr = lr - shift
    return pd.DataFrame({
        "days": n,
        "within_2pct": (lr.abs() <= np.log(1.02)).sum() / n.replace(0, np.nan),
        "within_5pct": (lr.abs() <= np.log(1.05)).sum() / n.replace(0, np.nan),
        "median_gap": np.exp(lr.median()) - 1,
        "first": lr.apply(lambda s: s.first_valid_index()),
        "last": lr.apply(lambda s: s.last_valid_index()),
        "after_reference": after,
        "action_checked": checked,
    })


def breaks(ours: pd.DataFrame, ref: pd.DataFrame, name: str) -> pd.DataFrame:
    """Days the level against the reference steps and stays stepped, and who moved."""
    rows = []
    for sym in ours.columns.intersection(ref.columns):
        both = pd.concat([ours[sym], ref[sym]], axis=1, keys=["o", "r"]).dropna()
        if len(both) < 2 * WINDOW + 1:
            continue
        lr = np.log(both["o"] / both["r"]).to_numpy()
        step = np.abs(np.diff(lr))
        last = None
        for i in np.flatnonzero(step > STEP) + 1:
            before = np.median(lr[max(0, i - WINDOW):i])
            after = np.median(lr[i:i + WINDOW])
            if abs(after - before) <= STEP or i < 3 or i + 3 > len(lr):
                continue
            if last is not None and i - last <= WINDOW:
                continue  # one event, not every day around it (S264 C10-013; audit_against_screener does the same)
            last = i
            mo = both["o"].iloc[i] / both["o"].iloc[i - 1]
            mr = both["r"].iloc[i] / both["r"].iloc[i - 1]
            rows.append({"symbol": sym, "ref": name, "date": both.index[i].date(),
                         "level_step": float(np.exp(after - before)), "ours_move": float(mo),
                         "ref_move": float(mr),
                         "who": ("ours" if abs(np.log(mo)) > abs(np.log(mr)) else name)})
    return pd.DataFrame(rows, columns=["symbol", "ref", "date", "level_step", "ours_move",
                                       "ref_move", "who"])


def name_dividends(br: pd.DataFrame, paid: pd.DataFrame | None) -> pd.DataFrame:
    """`breaks` with a column `dividend`: "Rs 6.75, 4.8%" where a dividend on NSE's own list explains the break, "" elsewhere (S247 (a), (d)).

    A reference that takes dividends out of its past closes steps by 1 - dividend / last close on the ex-date, and our close, which keeps them
    in, is the side that moved. So: a break on our side, within DIVIDEND_DAYS of an ex-date of `paid` (audit_raw_bars.large_dividends), whose
    step is that dividend's within DIVIDEND_MATCH. The break is not an action we missed."""
    out = br.assign(dividend="")
    if paid is None or paid.empty or br.empty:
        return out
    by = {s: g for s, g in paid.assign(ex=pd.to_datetime(paid["ex_date"])).groupby("symbol")}
    for i, r in br[br["who"] == "ours"].iterrows():
        d = by.get(r["symbol"])
        if d is None:
            continue
        near = d[((d["ex"] - pd.Timestamp(r["date"])).abs().dt.days <= DIVIDEND_DAYS) & ((1 - d["yield"]) - r["level_step"]).abs().le(DIVIDEND_MATCH)]
        if len(near):
            x = near.iloc[0]
            out.at[i, "dividend"] = f"Rs {x['amount']:g}, {x['yield'] * 100:.1f}%"
    return out


def big_moves(ours: pd.DataFrame, refs: dict[str, pd.DataFrame],
              no_confirm: frozenset[str] = frozenset()) -> pd.DataFrame:
    """Every move beyond 21% in ours, with what each reference did that day."""
    prev = ours.ffill().shift(1)
    move = ours / prev
    hit = (np.log(move).abs() > BIG) & ours.notna()
    rows = []
    for (day, sym) in hit.stack()[lambda s: s].index:
        m = float(move.at[day, sym])
        row = {"symbol": sym, "date": day.date(), "move": m}
        seen, agree, flat = 0, 0, 0
        for name, ref in refs.items():
            if sym not in ref.columns:
                continue
            s = ref[sym].dropna()
            if day not in s.index or s.index.get_loc(day) == 0:
                continue
            i = s.index.get_loc(day)
            # A reference may skip days (Screener is every 2-4 days in 2021-2024),
            # so ours is measured over the reference's own span, not one session.
            o = ours[sym].ffill()
            def span(a, b):
                return (s.iloc[b] / s.iloc[a], o.get(s.index[b], np.nan) / o.get(s.index[a], np.nan))  # noqa: B023
            r1, o1 = span(i - 1, i)
            r2, o2 = span(max(i - 2, 0), min(i + 1, len(s) - 1))
            row[f"{name}_move"] = float(r1)
            seen += 1
            if (np.isfinite(o1) and abs(np.log(r1 / o1)) <= SAME) or (
                    np.isfinite(o2) and abs(np.log(r2 / o2)) <= SAME and abs(np.log(r2)) > BIG / 2):
                if name in no_confirm:
                    seen -= 1          # its jump says nothing either way
                else:
                    agree += 1
            elif abs(np.log(r1)) < FLAT and abs(np.log(r2)) < FLAT:
                flat += 1
        row["refs"] = seen
        # A majority, not any one: a reference missing the same adjustment
        # "confirmed" SHRIRAMFIN's x4.7 jump while Yahoo and eod2 were flat.
        row["agree"], row["flat"] = agree, flat
        row["verdict"] = ("unverified" if not seen else "confirmed" if agree > flat
                          else "fake" if flat > agree else "disputed")
        rows.append(row)
    return pd.DataFrame(rows)


def ratio_name(m: float) -> str:
    """The clean split or bonus a move looks like, if any."""
    from src.engine.corporate_actions import classify_ratio

    label, gap = classify_ratio(m)
    return label if gap is not None and gap <= 0.04 else ""


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ours", type=Path, required=True)
    ap.add_argument("--ref", action="append", default=[], help="name=path, repeatable")
    ap.add_argument("--no-confirm", action="append", default=[],
                    help="a reference whose own big moves never confirm ours (repeatable)")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--raw-pack", type=Path, default=None,
                    help="the build's nse_raw_pack.parquet (default: next to --ours, if there)")
    ap.add_argument("--actions", type=Path, default=None,
                    help="NSE's action list (audit_raw_bars.read_actions): a break that a dividend explains is then named")
    args = ap.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)

    ours = closes(args.ours)
    refs = {n: closes(Path(p)) for n, p in (r.split("=", 1) for r in args.ref)}
    summary: dict = {"stocks": int(ours.shape[1]), "sessions": int(ours.shape[0]),
                     "first": str(ours.index[0].date()), "last": str(ours.index[-1].date())}
    raw_pack = args.raw_pack or args.ours.parent / "nse_raw_pack.parquet"
    actions = paid = None
    if raw_pack.exists():
        from src.loaders import nse_adjusted as na

        pack = pd.read_parquet(raw_pack)
        raw = na.wide(pack.assign(date=pd.to_datetime(pack["date"])))["close"]
        raw.index = pd.DatetimeIndex(raw.index).normalize()
        actions = last_actions(ours, raw)
        if args.actions is not None:
            from audit_raw_bars import large_dividends, read_actions

            paid = large_dividends(pack, read_actions(args.actions), set(ours.columns), DIVIDEND_FLOOR)
    summary["raw_pack"] = str(raw_pack) if actions is not None else None

    lv = []
    for name, ref in refs.items():
        t = levels(ours, ref, actions).assign(ref=name)
        lv.append(t)
        good = t[t["days"] >= 60]
        days = int(good["days"].sum())
        summary[f"{name}_levels"] = {
            "stocks": int(len(good)), "common_days": days,
            "days_behind": int((ours.index[-1] - ref.index[-1]).days),
            # No stock with 60+ common days: no share, written null (NaN is not valid JSON).
            "days_within_2pct": round(float((good["within_2pct"] * good["days"]).sum() / days), 4)
            if days else None,
            "stocks_99pct_within_2pct": int((good["within_2pct"] >= 0.99).sum()),
            "after_reference": {k: v for k, v in good["after_reference"].items() if v},
            # given the ratio without the action check (no raw pack, or raw closes not covering the span)
            "after_reference_unchecked": sorted(k for k, v in good["after_reference"].items()
                                                if v and not good.at[k, "action_checked"]),
        }
    pd.concat(lv).rename_axis("symbol").reset_index().to_csv(args.out / "levels.csv", index=False)

    br = pd.concat([breaks(ours, ref, n) for n, ref in refs.items()], ignore_index=True)
    br = name_dividends(br, paid)
    br.to_csv(args.out / "breaks.csv", index=False)
    summary["breaks"] = br.groupby(["ref", "who"]).size().rename("n").reset_index().to_dict("records")
    # The breaks on our side that no dividend explains, per reference, and the explained ones by name. None without
    # NSE's list: then nothing was explained, and nothing may be read as clean.
    told = br[br["dividend"] != ""]
    left = br[(br["who"] == "ours") & (br["dividend"] == "")]["ref"].value_counts()
    summary["breaks_unexplained"] = None if paid is None else {n: int(left.get(n, 0)) for n in refs}
    summary["breaks_by_dividend"] = [f"{r.symbol} {r.date} ({r.ref}): {r.dividend}" for r in told.itertuples()]

    bm = big_moves(ours, refs, frozenset(args.no_confirm))
    if not bm.empty:
        bm["looks_like"] = bm["move"].map(ratio_name)
        bm["direction"] = np.where(bm["move"] > 1, "up", "down")
    bm.to_csv(args.out / "big_moves.csv", index=False)
    summary["big_moves"] = ({f"{d} {v}": int(n) for (d, v), n in
                             bm.groupby(["direction", "verdict"]).size().items()} if not bm.empty else {})
    (args.out / "summary.json").write_text(json.dumps(summary, indent=1, default=str))
    print(json.dumps(summary, indent=1, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
