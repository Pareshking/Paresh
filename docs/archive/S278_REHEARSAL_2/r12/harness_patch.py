"""Sandbox-only change to scripts/rehearse_january.py for r12 (option (b), coordinator 27 Dec 05:12 UTC).

offline_caps: when REHEARSAL_NSE_CAPS names a parquet of nse_bundle.parse_market_caps output (NSE's mcap file of
the newest session, with its Category column), the night's caps are NSE's own rows, category kept, with the ranked
stocks' caps replaced by the moved caps of data/nse_market_caps.csv (as `prepare` moved them). So
extra_universe.members screens Listed/Permitted as it does on R2's rows, and PR A's rule is exercised.
nano_list: first rebuilds the band with the sandbox's own build_ultra_nano_band.build_band on the same caps
(what the 28 and 29 Dec nights do), then builds the list as before.
Usage: python -I harness_patch.py <sandbox>/scripts/rehearse_january.py
"""
import sys
from pathlib import Path

p = Path(sys.argv[1]); t = p.read_text(encoding="utf-8")
OLD_CAPS = '    from src.core.config import CRORE\n\n    data = root / "data"\n    caps = pd.read_csv(data / "nse_market_caps.csv")\n'
NEW_CAPS = '''    from src.core.config import CRORE

    data = root / "data"
    nse_caps = os.environ.get("REHEARSAL_NSE_CAPS")
    if nse_caps:  # r12 (b): NSE's own file with its Category column; ranked stocks' caps moved as prepared
        nse = pd.read_parquet(nse_caps)
        own = pd.read_csv(data / "nse_market_caps.csv")
        own_asof = pd.to_datetime(own["AsOf"], errors="coerce")
        own = own[own_asof == own_asof.max()]
        moved = dict(zip(own["Symbol"].astype(str).str.strip(), pd.to_numeric(own["MarketCap"], errors="coerce")))
        out = nse[["symbol", "series", "security", "category", "mcap"]].copy()
        out["symbol"] = out["symbol"].astype(str).str.strip()
        hit = out["symbol"].isin(moved)
        out.loc[hit, "mcap"] = out.loc[hit, "symbol"].map(moved)
        missing = sorted(set(moved) - set(out["symbol"]))
        eq = pd.read_csv(data / "reference" / "nse" / "equity_l.csv", dtype=str)
        eq.columns = [c.strip() for c in eq.columns]
        eq = eq.assign(SYMBOL=eq["SYMBOL"].str.strip()).drop_duplicates("SYMBOL").set_index("SYMBOL")
        extra = pd.DataFrame({"symbol": missing, "mcap": [moved[s] for s in missing],
                              "series": [str(eq["SERIES"].get(s, "")).strip() or None for s in missing],
                              "security": [eq["NAME OF COMPANY"].get(s, "") for s in missing], "category": "Listed"})
        print(f"  rehearsal: NSE's caps file {len(out)} rows ({int(hit.sum())} moved as prepared), "
              f"{len(extra)} ranked stocks it lacks added as Listed; categories "
              f"{out['category'].fillna('').str.strip().value_counts().to_dict()}")
        return pd.concat([out, extra], ignore_index=True).dropna(subset=["mcap"]).reset_index(drop=True)
    caps = pd.read_csv(data / "nse_market_caps.csv")
'''
OLD_LIST = '    data = root / "data"\n    caps = offline_caps(root)\n'
NEW_LIST = '''    data = root / "data"
    caps = offline_caps(root)
    if os.environ.get("REHEARSAL_NSE_CAPS"):  # r12 (b): the band as the 28/29 Dec nights rebuild it, by this code
        import scripts.build_ultra_nano_band as band_mod
        band_asof = pd.to_datetime(pd.read_parquet(os.environ["REHEARSAL_NSE_CAPS"])["date"]).max().date()
        band = band_mod.build_band(caps, band_mod._symbols(band_mod.NIFTY_1000), band_mod.previous_states(),
                                   band_asof)
        band.to_csv(band_mod.BAND_PATH, index=False)
        print(f"  rehearsal: band rebuilt by this code from NSE's {band_asof} caps: {len(band)} rows, "
              f"{band['State'].value_counts().to_dict()}")
'''
for old, new in ((OLD_CAPS, NEW_CAPS), (OLD_LIST, NEW_LIST)):
    assert t.count(old) == 1, ("anchor not found once", old[:60])
    t = t.replace(old, new)
assert "\nimport os\n" in t, "rehearse_january.py does not import os"
p.write_text(t, encoding="utf-8")
print("patched", p)
