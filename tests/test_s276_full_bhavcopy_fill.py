"""S276 (owner, 7 Dec 2026: "We should and we must fill all those holes, Now"): the stock-days Pd left out, read
from NSE's full bhavcopy, reach the long file and the two-year closes without ever replacing a close Pd gave."""
from __future__ import annotations

import importlib.util
import io
import zipfile
from datetime import date
from pathlib import Path

import pandas as pd

from src.loaders import nse_bundle as nb

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _rows(day, mkt="N", series="EQ", volume=100, **close):
    return pd.DataFrame([{"date": pd.Timestamp(day), "mkt": mkt, "series": series, "symbol": s, "security": s,
                          "prev_close": c, "open": c, "high": c, "low": c, "close": c, "value": c * volume,
                          "volume": volume, "trades": 1, "corp_ind": None, "hi_52w": None, "lo_52w": None,
                          "ind_sec": None} for s, c in close.items()], columns=nb.PRICE_COLUMNS)


# ── nse_bundle.with_full_extra: what the long build and --fill-holes read ───────────────────────────────────────────

def test_extras_add_only_a_stock_pd_left_out_and_only_on_sessions_the_prices_hold():
    prices = pd.concat([_rows("2025-03-27", AAA=10.0, BHEL=210.0), _rows("2025-03-28", AAA=11.0)])
    extra = pd.concat([_rows("2025-03-28", mkt="F", AAA=99.0, BHEL=216.43),   # AAA is Pd's: its 11.0 stands
                       _rows("2025-03-31", mkt="F", BHEL=220.0)])            # a session prices do not hold
    out, added = nb.with_full_extra(prices, extra)
    assert added == 1
    day = out[out["date"] == pd.Timestamp("2025-03-28")].set_index("symbol")["close"]
    assert day.to_dict() == {"AAA": 11.0, "BHEL": 216.43}
    assert pd.Timestamp("2025-03-31") not in set(out["date"])


def test_a_row_the_collector_already_added_is_not_added_twice():
    prices = pd.concat([_rows("2025-03-28", AAA=11.0), _rows("2025-03-28", mkt="F", BHEL=216.43)])
    out, added = nb.with_full_extra(prices, _rows("2025-03-28", mkt="F", BHEL=216.43))
    assert added == 0 and len(out) == 2


def test_no_extras_file_leaves_the_prices_as_they_are(tmp_path):
    assert nb.read_full_extra(tmp_path / "absent.parquet").empty
    prices = _rows("2025-03-28", AAA=11.0)
    out, added = nb.with_full_extra(prices, nb.read_full_extra(tmp_path / "absent.parquet"))
    assert added == 0 and out is prices


# ── sync_nse_prices.fill_holes_columns: the two-year closes ─────────────────────────────────────────────────────────

def test_fill_holes_fills_inside_a_column_and_never_changes_a_stored_close():
    mod = _load("sync_nse_prices")
    idx = pd.DatetimeIndex(["2025-03-26", "2025-03-27", "2025-03-28", "2025-03-31"])
    closes = pd.DataFrame({"AAA": [10.0, float("nan"), 12.0, 13.0],
                           "BHEL": [208.0, 210.0, float("nan"), 220.0],
                           "NEW": [float("nan"), float("nan"), 5.0, float("nan")]}, index=idx)
    raw = pd.concat([_rows("2025-03-26", AAA=99.0, BHEL=99.0, NEW=4.0),    # NEW before its first close: not added
                     _rows("2025-03-27", AAA=11.0, BHEL=99.0),              # BHEL's stored 210 stands
                     _rows("2025-03-28", AAA=99.0, NEW=5.0),                # Pd left BHEL out
                     _rows("2025-03-31", AAA=13.0, BHEL=220.0)])            # Pd left NEW out; the full file too
    extra = _rows("2025-03-28", mkt="F", BHEL=216.43)
    out, filled, from_full = mod.fill_holes_columns(closes.astype("float32"), raw, extra)   # the file's dtype
    out = out.astype("float64").round(2)
    assert filled == {"AAA": 1, "BHEL": 1}
    assert from_full == 1
    assert out["AAA"].tolist() == [10.0, 11.0, 12.0, 13.0]
    assert out["BHEL"].tolist() == [208.0, 210.0, 216.43, 220.0]
    assert pd.isna(out.loc["2025-03-26", "NEW"]) and pd.isna(out.loc["2025-03-31", "NEW"])   # no trade: a hole


def test_fill_holes_without_extras_fills_from_the_raw_pack_alone():
    mod = _load("sync_nse_prices")
    idx = pd.DatetimeIndex(["2025-03-27", "2025-03-28"])
    closes = pd.DataFrame({"AAA": [10.0, float("nan")]}, index=idx)
    out, filled, from_full = mod.fill_holes_columns(closes, _rows("2025-03-28", AAA=11.0),
                                                    pd.DataFrame(columns=nb.PRICE_COLUMNS))
    assert filled == {"AAA": 1} and from_full == 0 and out["AAA"].tolist() == [10.0, 11.0]


# ── scripts/nse_full_extra.py: building the committed file ──────────────────────────────────────────────────────────

FULL_UDIFF_28 = (
    "TradDt,BizDt,Sgmt,Src,FinInstrmTp,FinInstrmId,ISIN,TckrSymb,SctySrs,XpryDt,FininstrmActlXpryDt,StrkPric,"
    "OptnTp,FinInstrmNm,OpnPric,HghPric,LwPric,ClsPric,LastPric,PrvsClsgPric,UndrlygPric,SttlmPric,OpnIntrst,"
    "ChngInOpnIntrst,TtlTradgVol,TtlTrfVal,TtlNbOfTxsExctd,SsnId,NewBrdLotQty,Rmks,Rsvd1,Rsvd2,Rsvd3,Rsvd4\n"
    "2025-03-28,2025-03-28,CM,NSE,STK,1,INE1,AAA,EQ,,,,,AAA LTD,1,1,1,11,1,10,,,,,5,55,1,F1,1,,,,,\n"
    "2025-03-28,2025-03-28,CM,NSE,STK,2,INE257A01026,BHEL,EQ,,,,,BHEL,214,218,212,216.43,216.5,213.1,,,,,"
    "9000000,1950000000,90000,F1,1,,,,,\n"
)


def _zip(path: Path, body: str):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("BhavCopy_NSE_CM_0_0_0_20250328_F_0000.csv", body)
    path.write_bytes(buf.getvalue())


def test_extras_for_reads_the_cache_and_names_the_days_it_could_not_read(tmp_path):
    mod = _load("nse_full_extra")
    _zip(tmp_path / "2025-03-28.zip", FULL_UDIFF_28)
    pack = pd.concat([_rows("2025-03-27", AAA=10.0), _rows("2025-03-28", AAA=11.0)])
    rows, unread = mod.extras_for(pack, [date(2025, 3, 27), date(2025, 3, 28)],
                                  lambda d: mod.cached_body(tmp_path, d), log=lambda *_: None)
    assert unread == [date(2025, 3, 27)]
    assert rows["symbol"].tolist() == ["BHEL"] and rows["mkt"].tolist() == [nb.FULL_MKT]
    assert float(rows["close"].iloc[0]) == 216.43


def test_a_refusal_from_nse_leaves_that_day_and_every_later_one_unread():
    mod = _load("nse_full_extra")
    pack = pd.concat([_rows(d, AAA=10.0) for d in ("2025-03-26", "2025-03-27", "2025-03-28")])

    def read(day):
        if day >= date(2025, 3, 27):
            raise nb.NSEBlocked("403")
        return None

    rows, unread = mod.extras_for(pack, [date(2025, 3, 26), date(2025, 3, 27), date(2025, 3, 28)], read,
                                  log=lambda *_: None)
    assert rows.empty
    assert unread == [date(2025, 3, 26), date(2025, 3, 27), date(2025, 3, 28)]   # the 26th had no file at all


def test_merged_keeps_the_days_not_read_again_and_replaces_the_ones_read():
    mod = _load("nse_full_extra")
    old = pd.concat([_rows("2025-03-27", mkt="F", OLD=1.0), _rows("2025-03-28", mkt="F", STALE=2.0)])
    new = _rows("2025-03-28", mkt="F", BHEL=216.43)
    out = mod.merged(old, new, {date(2025, 3, 28)})
    assert list(zip(out["date"].dt.date, out["symbol"])) == [(date(2025, 3, 27), "OLD"), (date(2025, 3, 28), "BHEL")]
    assert list(out.columns) == nb.PRICE_COLUMNS
