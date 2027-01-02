#!/usr/bin/env python3
"""Build and extend data/nse_prices/ (NSE's own closes and corporate actions).

    python scripts/sync_nse_prices.py --build --cache data_cache/nse_bundles   # from a bundle cache
    python scripts/sync_nse_prices.py --update                                 # fetch the sessions since
    python scripts/sync_nse_prices.py --refresh-actions                        # re-read every action

`--build` keeps the stocks the record needs (the Nifty Total Market, every name the
membership history lists, and the old symbols of the renames in notes.json).
`--update` appends the sessions after the last committed one, read from R2 where
scripts/nse_collect.py stores them (`--source nse` downloads them instead), and then
re-reads every corporate action in the file's span. A source that cannot be read
leaves the committed file as it was.
`--refresh-actions` only re-reads the actions (S56, 12 Oct 2026: the committed file
predated keeping rights rows and their face values, so 14 rights ex-dates since
Sep 2024 moved the NSE closes raw). A refresh never drops an action already on file.
See src/loaders/nse_prices.py.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import src.engine.pipeline  # noqa: E402,F401  (import order: avoids a circular import)
from src.core import config  # noqa: E402
from src.engine.membership import load_history_or_none  # noqa: E402
from src.loaders import former_members, nse_adjusted as na, nse_history as nh  # noqa: E402
from src.loaders import nse_prices as npx  # noqa: E402
from src.loaders.nse_identity import EQUITY_L as EQUITY_LIST  # noqa: E402
from src.loaders.indices_loader import fetch_indices_data  # noqa: E402


def nifty_1000_symbols() -> set[str]:
    """The Nifty 1000's members today (empty without the list): owner, 22 Nov 2026, its
    members follow the 750's price process, this file included. They join it only by
    `--backfill`, with the file's whole span, never as a column of the latest sessions."""
    from src.loaders.extra_universe_loader import NIFTY_1000_PATH

    path = Path(NIFTY_1000_PATH)
    if not path.exists():
        return set()
    listed = pd.read_csv(path)
    listed.columns = [str(c).strip() for c in listed.columns]
    return {str(s).strip().upper() for s in listed["Symbol"].dropna()}


def ultra_nano_symbols(path: Path | None = None) -> set[str]:
    """Every stock of the Ultra Nano band, whatever its state (empty without the list). `--backfill --ultra-nano` adds them, so
    that a payout of a tenth of the price or more leaves their Screener closes as it does the 750's: the rule needs
    NSE's own move over the ex-date (price_source.take_out_payouts), and EXPLEOSOL, which paid Rs 110 on 906.60 on
    31 Jul 2026, had no NSE closes on file (S331, F93)."""
    from scripts.build_ultra_nano_band import BAND_PATH

    path = path or BAND_PATH
    if not path.exists():
        return set()
    band = pd.read_csv(path)
    return {str(s).strip().upper() for s in band["Symbol"].dropna()}


def listed_symbols() -> set[str]:
    """Every stock on a list the site ranks beside the 750: the Nifty 1000, the > Rs 2,000 Cr list and the Ultra Nano band. Their
    actions are kept although this file holds no close for some of them: the stock page reads the list, and for 80 of these stocks
    it could say that NSE lists no split, bonus or rights issue when it does (F94; GNRL's 1:10 split of 5 Nov 2026, S426)."""
    from src.loaders.extra_universe_loader import LIST_PATH

    out = nifty_1000_symbols() | ultra_nano_symbols()
    if Path(LIST_PATH).exists():
        out |= {str(s).strip().upper() for s in pd.read_csv(LIST_PATH)["Symbol"].dropna()}
    return out


def needed(notes: dict, *, nifty_1000: bool = False, ultra_nano: bool = False) -> list[str]:
    core = fetch_indices_data(["NIFTY TOTAL MARKET"])["Symbol"].unique().tolist()
    syms = set(core) | set(former_members.symbols_needed(load_history_or_none(), core))
    if nifty_1000:
        syms |= nifty_1000_symbols()
    if ultra_nano:
        syms |= ultra_nano_symbols()
    syms |= set(notes.get("renames", {}))
    # The old symbols of renames into anything needed (nse_identity), so the
    # history before a ticker change is kept and joined.
    from src.loaders.nse_identity import auto_renames

    syms |= {old for old, a in auto_renames().items() if a["new_symbol"] in syms}
    return sorted(syms)


def face_values(path: Path = EQUITY_LIST) -> dict[str, float]:
    """Today's face value per symbol, from NSE's equity list (data/reference/nse)."""
    try:
        eq = pd.read_csv(path)
    except (OSError, ValueError):
        return {}
    eq.columns = [str(c).strip().upper() for c in eq.columns]
    if "SYMBOL" not in eq or "FACE VALUE" not in eq:
        return {}
    fv = pd.to_numeric(eq["FACE VALUE"], errors="coerce")
    return {s: float(v) for s, v in zip(eq["SYMBOL"].astype(str).str.strip(), fv) if v > 0}


def keep_actions(actions: pd.DataFrame, symbols: set[str],
                 today_fv: dict[str, float] | None = None) -> pd.DataFrame:
    """The rows that can move a price, the kinds nse_adjusted.BASIS_KINDS names (splits, bonuses, consolidations,
    demergers, schemes, rights issues and dividends; the long file reads the same list, S264 C02-024), the rights
    issues with the face value that prices them (nse_adjusted._rights).

    A daily Bc row carries no face value; NSE's yearly list does. A rights row
    without one takes the symbol's face value from another of its rows (the
    nearest in time, as _rights does), else today's from NSE's equity list --
    but only when no split or consolidation since could have changed it.
    """
    if actions.empty:
        return pd.DataFrame(columns=npx.ACTION_COLS)
    # Bonus preference shares are a payout the ranking left in until config.RANKING_AS_BACKTEST (S402); nse_prices.load drops them when it is off.
    a = na.basis_actions(actions, na.READ_KINDS if config.RANKING_AS_BACKTEST else na.BASIS_KINDS)
    a = a[a["symbol"].isin(symbols)]
    a = nh.dedupe_actions(a.assign(record_date=a.get("record_date"), bc_start=a.get("bc_start"),
                                   bc_end=a.get("bc_end")))
    a = a.reindex(columns=list(dict.fromkeys([*npx.ACTION_COLS, *a.columns])))
    a["face_value"] = pd.to_numeric(a["face_value"], errors="coerce")
    all_fv = pd.to_numeric(actions["face_value"], errors="coerce") if "face_value" in actions \
        else pd.Series(float("nan"), index=actions.index)
    all_ex = pd.to_datetime(actions["ex_date"], errors="coerce")
    known = actions.assign(_fv=all_fv, _d=all_ex)[all_fv > 0]
    today_fv = face_values() if today_fv is None else today_fv
    ex = pd.to_datetime(a["ex_date"], errors="coerce")
    for i in a.index[(a["kind"] == "rights") & a["face_value"].isna()]:
        sym = a.at[i, "symbol"]
        k = known[known["symbol"] == sym]
        if len(k):
            a.at[i, "face_value"] = k.loc[(k["_d"] - ex[i]).abs().idxmin(), "_fv"]
            continue
        resplit = (actions["symbol"] == sym) & actions["kind"].isin(["split", "consolidation"]) & (all_ex >= ex[i])
        if sym in today_fv and not resplit.any():
            a.at[i, "face_value"] = today_fv[sym]
    return a[npx.ACTION_COLS].reset_index(drop=True)


def _keys(f: pd.DataFrame) -> pd.Series:
    return (f["symbol"].astype(str) + "|" + f["kind"].astype(str) + "|"
            + pd.to_datetime(f["ex_date"], errors="coerce").dt.strftime("%Y-%m-%d"))


def refreshed(old: pd.DataFrame, new: pd.DataFrame) -> pd.DataFrame:
    """The re-read actions, plus any action on file the re-read lacks: never fewer.

    A row on file whose ex-date, day and month exchanged, is a re-read row's for the same
    symbol and kind is not lacking. It is the Bc file's twin of a yearly-list row, which
    the re-read drops (nse_bundle.drop_swapped_twins) and read_r2 kept until S264 C02-020:
    EFCIL's Rights 8:103 stood on 7 May and 5 Jul 2026, RELTD's 1:9 on 8 Jun and 6 Aug.
    """
    lost = old[~_keys(old).isin(set(_keys(new)))] if len(old) else old
    if len(lost):
        d = pd.to_datetime(lost["ex_date"], errors="coerce")
        ok = d.notna() & (d.dt.day <= 12) & (d.dt.day != d.dt.month)
        swapped = pd.to_datetime({"year": d.dt.year.where(ok, 2000), "month": d.dt.day.where(ok, 1),
                                  "day": d.dt.month.where(ok, 1)}, errors="coerce")
        twin = lost["symbol"].astype(str) + "|" + lost["kind"].astype(str) + "|" + swapped.dt.strftime("%Y-%m-%d")
        lost = lost[~(ok & twin.isin(set(_keys(new))))]
    out = pd.concat([new, lost.reindex(columns=npx.ACTION_COLS)], ignore_index=True)
    return out.drop_duplicates(subset=["symbol", "series", "kind", "ex_date", "purpose"]).reset_index(drop=True)


def refresh_actions(closes: pd.DataFrame, actions: pd.DataFrame, notes: dict, *,
                    reader=None, archive=None) -> pd.DataFrame:
    """Every corporate action in the committed span, re-read from R2, kept as keep_actions keeps them."""
    from scripts.nse_history_audit import read_actions

    if reader is None:
        from src.storage.r2 import R2Archive, R2Config
        from src.storage.reader import R2DatasetReader

        archive = archive or R2Archive(R2Config.from_env())
        reader = R2DatasetReader(archive)
    since, until = closes.index[0].date(), closes.index[-1].date()
    acts = read_actions(reader, archive or reader.archive, since, until)
    if acts.empty:
        raise RuntimeError("no corporate actions read from R2")
    ex = pd.to_datetime(acts["ex_date"], errors="coerce")
    # A week past the last session: an ex-date on the next one is known before it.
    acts = acts[(ex >= pd.Timestamp(since)) & (ex <= pd.Timestamp(until) + pd.Timedelta(days=7))]
    return refreshed(actions, keep_actions(acts, set(closes.columns) | set(needed(notes)) | listed_symbols()))


def tally(actions: pd.DataFrame) -> str:
    if not len(actions):
        return "none"
    counts = actions["kind"].value_counts()
    fv = pd.to_numeric(actions["face_value"], errors="coerce")
    priced = int(((actions["kind"] == "rights") & (fv > 0)).sum())
    return ", ".join(f"{k} {int(v)}" for k, v in counts.items()) + f" (rights with a face value: {priced})"


def refresh(directory: Path = npx.DIR) -> int:
    data = npx.load(directory)
    if data is None:
        print("nothing committed; run --build first")
        return 1
    try:
        acts = refresh_actions(data["closes"], data["actions"], data["notes"])
    except Exception as exc:  # noqa: BLE001  no credentials, no network: keep the file
        print(f"corporate actions not re-read ({type(exc).__name__}: {exc}); committed file kept")
        return 1
    print(f"actions before: {tally(data['actions'])}")
    print(f"actions after:  {tally(acts)}")
    _put({"actions.parquet": acts}, Path(directory))
    return 0


def _put(frames: dict[str, pd.DataFrame], directory: Path) -> None:
    """Write each frame beside its file, then put them all in place (S264 C07-033).

    Written in place, an interrupted run left a cut-off parquet, or new closes beside old actions; actions
    are applied on load, so a missed split moved raw closes, and the 750's record is struck on these files.
    Every file is written in full before the first is replaced."""
    tmp = {}
    for name, frame in frames.items():
        tmp[name] = directory / f".{name}.tmp"
        frame.to_parquet(tmp[name], compression="zstd")
    for name, path in tmp.items():
        os.replace(path, directory / name)


def write(closes: pd.DataFrame, actions: pd.DataFrame, directory: Path = npx.DIR) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    _put({"closes.parquet": closes.sort_index().astype("float32"), "actions.parquet": actions}, directory)


def special(notes: dict) -> list[date]:
    """Weekend sessions NSE held (notes.json), which no weekday calendar lists."""
    return [date.fromisoformat(d) for d in notes.get("special_sessions", {})]


def build(cache: Path, since: date, until: date) -> int:
    notes = json.loads((npx.DIR / "notes.json").read_text())
    prices, actions, missing = nh.read_cache(cache, since, until, special(notes))
    if prices.empty:
        print("no cached sessions")
        return 1
    wide = na.wide(prices)["close"]
    wide.index = pd.DatetimeIndex(wide.index)
    cols = [s for s in needed(notes) if s in wide.columns]
    write(wide[cols], keep_actions(actions, set(cols)))
    print(f"wrote {len(cols)} symbols x {len(wide)} sessions "
          f"({wide.index[0]:%Y-%m-%d} to {wide.index[-1]:%Y-%m-%d}); {len(missing)} weekdays uncached")
    return 0


def renamed_since(closes: pd.DataFrame, wide: pd.DataFrame) -> set[str]:
    """The new tickers of stocks on file that NSE renamed within the sessions just read (`wide`, raw closes).

    needed() names a past member by the ticker the membership history holds, and adds the old tickers of a needed
    stock, not the new one of a past member renamed after it left: MAHSCOOTER (left the 750 on 30 Sep 2026) became
    BAJAJNIV on 8 Dec, and its series on file would have ended on 7 Dec (S311, a lead of the 23 Dec audit). Taken
    only when the new ticker starts inside `wide` and runs on from the old one (nse_prices.continuous), so the
    column is whole and the two join on load; a rename older than the read keeps ending where it does."""
    from src.loaders.nse_identity import auto_renames

    out = set()
    for old, a in auto_renames(set(closes.columns)).items():
        new = a["new_symbol"]
        if new in closes.columns or new not in wide.columns:
            continue
        first = wide[new].first_valid_index()
        before = closes[old].combine_first(wide[old]) if old in wide.columns else closes[old]
        if first is not None and first > wide.index[0] and before.notna().any() and not npx.continuous(before, wide[new]):
            out.add(new)
    return out


def merge_sessions(closes: pd.DataFrame, actions: pd.DataFrame, prices: pd.DataFrame,
                   new_actions: pd.DataFrame, notes: dict) -> tuple[pd.DataFrame, pd.DataFrame, int]:
    """(closes, actions, sessions appended): the committed file plus newly read sessions.

    Sessions already on file keep their stored closes; a blank on file is filled from the re-read, and dates not
    yet there are added (S276).
    """
    wide = na.wide(prices)["close"]
    wide.index = pd.DatetimeIndex(wide.index)
    # A Nifty 1000 member joins only by --backfill (whole span); once on file it is extended.
    # A column already on file is never dropped, history included (S263 C-F2): a stock that leaves today's lists
    # keeps the closes a past month's book or replay was priced on. needed() is read once: a second call with
    # nifty_1000=True, intersected with this one, added nothing for two more index-list loads (S264 C07-033).
    cols = sorted(set(closes.columns) | (set(needed(notes)) & set(wide.columns)) | renamed_since(closes, wide))
    # Stored closes win, whatever the order (S276): concat + sort_index + keep="first" left the winner to an unstable
    # sort, which let the re-read replace a stored close on about half the overlapping dates.
    merged = closes.reindex(columns=cols).combine_first(wide.reindex(columns=cols)).sort_index()
    acts = pd.concat([actions, keep_actions(new_actions, set(cols))], ignore_index=True)
    acts = acts.drop_duplicates(subset=["symbol", "series", "kind", "ex_date", "purpose"]).reset_index(drop=True)
    return merged, acts, int(len(merged) - len(closes))


# R2 sessions this many days before the file's last are read again on every update
# (audit A7, 7 Nov 2026): a weekend session (Muhurat, a Budget Sunday) that reached R2
# after the following Monday was appended was skipped for good, since only days after
# the last one on file were read. Sessions already on file keep their stored closes
# (merge_sessions); only a date the file lacks is added.
R2_LOOKBACK_DAYS = 14


def update(pause: float, source: str = "r2") -> int:
    data = npx.load()
    if data is None:
        print("nothing committed to extend; run --build first")
        return 1
    closes, actions, notes = data["closes"], data["actions"], data["notes"]
    last = closes.index[-1].date()
    days = sorted(set(nh.weekdays(last + timedelta(days=1), date.today()))
                  | {d for d in special(notes) if d > last})
    if not days:
        # A weekend session that reaches R2 now is picked up by the next update with a
        # new weekday, which reads R2_LOOKBACK_DAYS back.
        print(f"up to date ({last})")
        return refresh() if source == "r2" else 0
    if source == "r2":
        # The collector keeps every session on R2 (nse_collect.yml); read them there,
        # from R2_LOOKBACK_DAYS before the last one on file (weekends included).
        try:
            prices, new_actions, bad = nh.read_r2(last - timedelta(days=R2_LOOKBACK_DAYS),
                                                  max(date.today(), last))
        except Exception as exc:  # noqa: BLE001  no credentials, no network: keep the file
            print(f"R2 unreadable ({type(exc).__name__}: {exc}); committed file kept")
            return 1
        print(f"{len(days)} weekdays since {last}: {prices['date'].nunique() if len(prices) else 0} on R2"
              + (f", unreadable: {bad}" if bad else ""))
        if bad:
            return 1                       # a half-read month would be a silent gap
    else:
        with tempfile.TemporaryDirectory() as tmp:
            tally = nh.fetch_days(days, Path(tmp), pause=pause)
            prices, new_actions, _ = nh.read_cache(Path(tmp), days[0], days[-1], special(notes))
        print(f"{len(days)} weekdays since {last}: {tally}")
        if prices.empty and tally["blocked"]:
            return 1
    if prices.empty:
        print("no new sessions; committed file kept")
        return 0
    merged, acts, added = merge_sessions(closes, actions, prices, new_actions, notes)
    if added == 0:
        print(f"up to date ({last}); no session on R2 the file lacks")
        return refresh() if source == "r2" else 0
    write(merged, acts)
    print(f"appended {added} sessions; file now ends {merged.index[-1]:%Y-%m-%d}")
    if source == "r2":
        refresh()                          # a failure keeps the actions just written
    return 0


def backfill_columns(closes: pd.DataFrame, actions: pd.DataFrame, prices: pd.DataFrame,
                     new_actions: pd.DataFrame, lacking: list[str]
                     ) -> tuple[pd.DataFrame, pd.DataFrame, list[str], list[str]]:
    """(closes, actions, added, not found): `lacking` added over the file's whole span.

    Columns and closes already on file are not touched; only new columns are joined.
    """
    wide = na.wide(prices)["close"]
    wide.index = pd.DatetimeIndex(wide.index)
    add = [s for s in lacking if s in wide.columns and wide[s].notna().any()]
    if not add:
        return closes, actions, [], sorted(lacking)
    merged = closes.join(wide[add].reindex(closes.index))
    acts = pd.concat([actions, keep_actions(new_actions, set(add))], ignore_index=True)
    acts = acts.drop_duplicates(subset=["symbol", "series", "kind", "ex_date", "purpose"]).reset_index(drop=True)
    return merged, acts, add, sorted(set(lacking) - set(add))


def backfill(raw_pack: Path | None = None, *, ultra_nano: bool = False) -> int:
    """Add every needed stock the file lacks (the Nifty 1000's), over its whole span: from the raw pack when one is
    given (NSE's bhavcopy for every security from 2010), else from R2 (which holds most only from 5 Oct 2026)."""
    data = npx.load()
    if data is None:
        print("nothing committed to extend; run --build first")
        return 1
    closes, actions, notes = data["closes"], data["actions"], data["notes"]
    lacking = sorted(s for s in needed(notes, nifty_1000=True, ultra_nano=ultra_nano) if s not in closes.columns)
    if not lacking:
        print(f"every needed stock is on file ({closes.shape[1]})")
        return 0
    first, last = closes.index[0].date(), closes.index[-1].date()
    if raw_pack is not None:
        print(f"{len(lacking)} needed stocks not on file; reading the raw pack {first} to {last}")
        prices = pd.read_parquet(raw_pack)
        d = pd.to_datetime(prices["date"]).dt.date
        prices, new_actions = prices[(d >= first) & (d <= last)], pd.DataFrame()
    else:
        print(f"{len(lacking)} needed stocks not on file; reading R2 {first} to {last}")
        try:
            prices, new_actions, bad = nh.read_r2(first, last)
        except Exception as exc:  # noqa: BLE001  no credentials, no network: keep the file
            print(f"R2 unreadable ({type(exc).__name__}: {exc}); committed file kept")
            return 1
        if bad:
            print(f"unreadable days {bad}; committed file kept")   # a half-read span would be a silent gap
            return 1
    merged, acts, added, absent = backfill_columns(closes, actions, prices, new_actions, lacking)
    if added:
        write(merged, acts)
    print(f"added {len(added)} stocks over {len(closes)} sessions; on no session in the source: {absent}")
    return refresh() if added and raw_pack is not None else 0


def fill_short_columns(closes: pd.DataFrame, raw: pd.DataFrame, symbols: list[str]
                       ) -> tuple[pd.DataFrame, dict[str, int]]:
    """(closes, {symbol: sessions filled}): each of `symbols` given the sessions before its first stored close.

    Only empty cells before a column's first close are filled; a stored close is never changed. `raw` is NSE's
    bhavcopy rows (the long file's raw pack, the same rows R2's daily dataset holds), so the file stays raw closes
    with the corporate actions applied on load, as for every other column.
    """
    wide = na.wide(raw)["close"]
    wide.index = pd.DatetimeIndex(wide.index)
    out, filled = closes.copy(), {}
    for sym in symbols:
        if sym not in wide.columns or sym not in out.columns:
            continue
        first = out[sym].first_valid_index()
        if first is None:
            continue
        before = out.index < first
        src = wide[sym].reindex(out.index)
        add = before & out[sym].isna() & src.notna()
        if add.any():
            out.loc[add, sym] = src[add].astype(out[sym].dtype)
            filled[sym] = int(add.sum())
    return out, filled


def fill_short(raw_pack: Path) -> int:
    """`--fill-short`: give every needed column that starts after the file does its earlier sessions from the raw pack.

    R2's daily dataset holds most securities only from 5 Oct 2026, so a stock the monthly append met only then got
    a column of a few weeks (237 on 22 Nov 2026, all of them stocks the 750's record needs). The raw pack holds NSE's
    bhavcopy for every security from 2010. Then the corporate actions are re-read over the whole span (refresh), as
    the monthly update does. Owner, 22 Nov 2026: "fill the 237 with the parity check".
    """
    data = npx.load()
    if data is None:
        print("nothing committed to extend; run --build first")
        return 1
    closes, actions, notes = data["closes"], data["actions"], data["notes"]
    start, last = closes.index[0], closes.index[-1]
    wanted = set(needed(notes, nifty_1000=True))
    short = sorted(s for s in closes.columns
                   if s in wanted and (fv := closes[s].first_valid_index()) is not None and fv > start)
    if not short:
        print("no needed column starts after the file")
        return 0
    raw = pd.read_parquet(raw_pack)
    raw = raw[(pd.to_datetime(raw["date"]) >= start) & (pd.to_datetime(raw["date"]) <= last)]
    merged, filled = fill_short_columns(closes, raw, short)
    write(merged, actions)
    left = sorted(set(short) - set(filled))
    print(f"{len(short)} needed columns started after {start:%Y-%m-%d}; filled {len(filled)} "
          f"({sum(filled.values())} sessions); nothing earlier in the raw pack for {len(left)}: {left[:30]}")
    return refresh()


def fill_holes_columns(closes: pd.DataFrame, raw: pd.DataFrame, extra: pd.DataFrame | None = None
                       ) -> tuple[pd.DataFrame, dict[str, int], int]:
    """(closes, {symbol: sessions filled}, how many came from the full bhavcopy): every empty cell of every column,
    from its first stored close to the file's end, filled where NSE has a close for it (S276).

    `raw` is NSE's bhavcopy rows (the long file's raw pack, as --fill-short reads); `extra` the stock-days Pd left
    out, from NSE's full bhavcopy (data/nse_prices/full_extra.parquet; None reads the committed file). A stored close
    is never changed and nothing is added before a column's first close (--fill-short's part), so the file stays raw
    closes with the actions applied on load. A day NSE did not deal in a stock stays empty: no price exists for it.
    """
    from src.loaders import nse_bundle as nb

    with_extra, n_extra = nb.with_full_extra(raw, extra)
    wide = na.wide(with_extra)["close"]
    wide.index = pd.DatetimeIndex(wide.index)
    base = na.wide(raw)["close"] if n_extra else wide
    base.index = pd.DatetimeIndex(base.index)
    out, filled, from_full = closes.copy(), {}, 0
    for sym in out.columns:
        if sym not in wide.columns:
            continue
        first = out[sym].first_valid_index()
        if first is None:
            continue
        src = wide[sym].reindex(out.index)
        add = (out.index >= first) & out[sym].isna() & src.notna()
        if add.any():
            # The file is float32; the full bhavcopy's rows come as float64, which pandas will not narrow in place.
            out.loc[add, sym] = src[add].astype(out[sym].dtype)
            filled[sym] = int(add.sum())
            if n_extra:
                pd_src = base[sym].reindex(out.index) if sym in base.columns else pd.Series(index=out.index)
                from_full += int((add & pd_src.isna()).sum())
    return out, filled, from_full


def fill_holes(raw_pack: Path) -> int:
    """`--fill-holes`: fill every empty cell inside each column from the raw pack and NSE's full bhavcopy (S276).

    Owner, 7 Dec 2026: "We should and we must fill all those holes, Now". Pd left out traded stocks on some days
    (28 Mar 2025: ATGL, BHEL, IRCTC, NHPC, UNIONBANK); the monthly append fills a blank only from the sessions it
    re-reads (R2_LOOKBACK_DAYS). The workflow runs the parity check before anything is published, so a frozen month
    that would move stops the run.
    """
    data = npx.load()
    if data is None:
        print("nothing committed to extend; run --build first")
        return 1
    closes, actions = data["closes"], data["actions"]
    start, last = closes.index[0], closes.index[-1]
    raw = pd.read_parquet(raw_pack)
    raw = raw[(pd.to_datetime(raw["date"]) >= start) & (pd.to_datetime(raw["date"]) <= last)]
    merged, filled, from_full = fill_holes_columns(closes, raw)
    if filled:
        write(merged, actions)
    top = sorted(filled.items(), key=lambda kv: -kv[1])[:15]
    print(f"NSE_FILL_HOLES filled {sum(filled.values())} cells in {len(filled)} columns "
          f"({from_full} from NSE's full bhavcopy, the rest from the raw pack); most: {top}")
    return 0


def presence(read: pd.DataFrame, stored: pd.DataFrame) -> tuple[int, int]:
    """(on file but blank in the read, blank on file but in the read): a value against a blank is a disagreement
    too, which a difference of closes cannot see (S276)."""
    read, stored = read.reindex_like(stored), stored
    return (int((stored.notna() & read.isna()).to_numpy().sum()),
            int((stored.isna() & read.notna()).to_numpy().sum()))


def rehearse_append(sessions: int = 5) -> int:
    """Run the real append path on a copy of the file with its last sessions cut off.

    Reads those sessions from R2, merges them back through `merge_sessions` and checks the
    result equals what is committed. Nothing is written. It proves the append works with
    live R2 without waiting for a new trading day. A session R2 does not hold yet (the
    collector runs every four hours) is skipped, not counted as a failure.
    """
    data = npx.load()
    if data is None:
        print("nothing committed to rehearse on")
        return 1
    closes, actions, notes = data["closes"], data["actions"], data["notes"]
    try:
        from src.storage.r2 import R2Archive, R2Config

        r2 = nh.r2_days(R2Archive(R2Config.from_env()))
    except Exception as exc:  # noqa: BLE001
        print(f"R2 unreadable: {type(exc).__name__}: {exc}")
        return 1
    held = [d for d in closes.index if d.date() in r2]
    cut = held[-sessions:]
    if not cut:
        print("no committed session is on R2 to rehearse with")
        return 1
    trimmed = closes.loc[~closes.index.isin(cut)]
    prices, new_actions, bad = nh.read_r2(cut[0].date(), cut[-1].date())
    if bad:
        print(f"unreadable on R2: {bad}")
        return 1
    merged, _acts, added = merge_sessions(trimmed, actions, prices, new_actions, notes)
    back = merged.reindex(index=cut, columns=closes.columns)
    off = int(((back - closes.loc[cut]).abs().stack() > 0.01).sum())
    lost, gained = presence(back, closes.loc[cut])
    behind = [str(d.date()) for d in closes.index[-3:] if d.date() not in r2]
    print(f"rehearsal: cut {len(cut)} sessions ({cut[0]:%Y-%m-%d} to {cut[-1]:%Y-%m-%d}), re-read from R2, "
          f"{added} appended, {off} closes differ from the committed file, {lost} on file but blank in the "
          f"re-read, {gained} blank on file but in the re-read; committed but not yet on R2: {behind or 'none'}")
    return 0 if (added == len(cut) and off == 0 and lost == 0 and gained == 0) else 1


def verify_r2(days: int = 10) -> int:
    """Read the last sessions on file back from R2 and compare their closes.

    Proves the R2 read works with the live credentials (an `--update` with nothing
    new never touches R2) and that R2 and the committed file agree.
    """
    data = npx.load()
    if data is None:
        print("nothing committed to compare")
        return 1
    closes = data["closes"]
    tail = closes.index[-days:]
    try:
        prices, _, bad = nh.read_r2(tail[0].date(), tail[-1].date())
    except Exception as exc:  # noqa: BLE001
        print(f"R2 unreadable: {type(exc).__name__}: {exc}")
        return 1
    wide = na.wide(prices)["close"] if len(prices) else pd.DataFrame()
    wide.index = pd.DatetimeIndex(wide.index)
    cols = [c for c in wide.columns if c in closes.columns]
    both = wide.reindex(index=tail, columns=cols)
    diff = (both - closes.loc[tail, cols]).abs()
    off = int((diff.stack() > 0.01).sum()) if len(cols) else -1
    missing = [str(d.date()) for d in tail if d not in wide.index]
    # Only the sessions R2 holds: a whole missing session is reported as such, not as blank cells.
    on_r2 = [d for d in tail if d in wide.index]
    lost, gained = presence(both.loc[on_r2], closes.loc[on_r2, cols]) if len(cols) else (0, 0)
    print(f"R2 read: {len(wide)} of the last {len(tail)} sessions on file, {len(cols)} symbols, "
          f"{off} closes differ by more than 0.01, {lost} on file but not on R2, {gained} on R2 but blank on file; "
          f"sessions missing on R2: {missing or 'none'}; unreadable: {bad or 'none'}")
    return 0 if (off == 0 and lost == 0 and gained == 0 and not missing and not bad) else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--build", action="store_true", help="rebuild from a bundle cache")
    mode.add_argument("--verify-r2", action="store_true",
                      help="read the last sessions back from R2 and compare with the file")
    mode.add_argument("--rehearse-append", action="store_true",
                      help="cut the last committed sessions, re-append them from R2, compare; writes nothing")
    mode.add_argument("--fill-short", action="store_true",
                      help="fill the sessions before each needed column's first close from --raw-pack, then re-read actions")
    ap.add_argument("--raw-pack", type=Path,
                    help="--backfill / --fill-short / --fill-holes: nse_raw_pack.parquet (release data-latest)")
    mode.add_argument("--fill-holes", action="store_true",
                      help="fill every empty cell inside each column from --raw-pack and NSE's full bhavcopy (S276)")
    mode.add_argument("--backfill", action="store_true",
                      help="add the needed stocks the file lacks (the Nifty 1000's) over its whole span, from R2")
    mode.add_argument("--update", action="store_true",
                      help="append the sessions since the last one on file, then re-read the actions")
    mode.add_argument("--refresh-actions", action="store_true",
                      help="re-read every corporate action in the file's span from R2")
    ap.add_argument("--ultra-nano", action="store_true",
                    help="--backfill: the Ultra Nano band's stocks too (ultra_nano_symbols)")
    ap.add_argument("--cache", default="data_cache/nse_bundles")
    ap.add_argument("--since", default="2024-09-30")
    ap.add_argument("--until", default=None)
    ap.add_argument("--source", choices=["r2", "nse"], default="r2",
                    help="r2: the days the collector already stored (default); nse: download them")
    ap.add_argument("--pause", type=float, default=1.0)
    args = ap.parse_args()
    if args.verify_r2:
        return verify_r2()
    if args.rehearse_append:
        return rehearse_append()
    if args.backfill:
        return backfill(args.raw_pack, ultra_nano=args.ultra_nano)
    if args.fill_short:
        if not args.raw_pack:
            ap.error("--fill-short needs --raw-pack")
        return fill_short(args.raw_pack)
    if args.fill_holes:
        if not args.raw_pack:
            ap.error("--fill-holes needs --raw-pack")
        return fill_holes(args.raw_pack)
    if args.refresh_actions:
        return refresh()
    if args.build:
        until = date.fromisoformat(args.until) if args.until else date.today()
        return build(Path(args.cache), date.fromisoformat(args.since), until)
    return update(args.pause, args.source)


if __name__ == "__main__":
    raise SystemExit(main())
