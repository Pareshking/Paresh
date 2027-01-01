"""F93: the Ultra Nano band's stocks join the NSE closes only when asked, so a large payout can leave their prices."""
import json
from pathlib import Path

import pandas as pd
import yaml

from scripts import sync_nse_prices as sync
from src.loaders import price_source as ps

ROOT = Path(__file__).resolve().parents[1]


def _band(tmp_path):
    path = tmp_path / "band.csv"
    path.write_text("Symbol,Series,MarketCapCr,State,AsOf\nEXPLEOSOL,EQ,1182,eligible,2026-12-24\n"
                    "SMALLONE,EQ,850,priced,2026-12-24\nFADING,EQ,700,tracked,2026-12-24\n")
    return path


def test_the_whole_band_is_read(tmp_path):
    assert sync.ultra_nano_symbols(_band(tmp_path)) == {"EXPLEOSOL", "SMALLONE", "FADING"}
    assert sync.ultra_nano_symbols(tmp_path / "absent.csv") == set()


def test_the_band_is_added_only_when_asked(monkeypatch):
    monkeypatch.setattr(sync, "fetch_indices_data", lambda names: pd.DataFrame({"Symbol": ["AAA"]}))
    monkeypatch.setattr(sync.former_members, "symbols_needed", lambda history, core: [])
    monkeypatch.setattr(sync, "nifty_1000_symbols", lambda: {"BBB"})
    monkeypatch.setattr(sync, "ultra_nano_symbols", lambda: {"EXPLEOSOL"})
    assert "EXPLEOSOL" not in sync.needed({}, nifty_1000=True)
    assert {"AAA", "BBB", "EXPLEOSOL"} <= set(sync.needed({}, nifty_1000=True, ultra_nano=True))


def test_a_payout_needs_the_stocks_nse_closes():
    """EXPLEOSOL, 31 Jul 2026: 906.60 to 802.85 with Rs 110 paid. -11.4% as Screener reads it, +0.7% to the holder."""
    days = pd.to_datetime(["2026-07-29", "2026-07-30", "2026-07-31", "2026-08-03"])
    raw = pd.DataFrame({"EXPLEOSOL": [925.40, 906.60, 802.85, 805.15]}, index=days)
    factor = 802.85 / (802.85 + 110)
    nse = raw.copy()
    nse.loc[nse.index < days[2], "EXPLEOSOL"] *= factor
    nse.attrs["payouts"] = [("EXPLEOSOL", days[2], factor)]
    out, report = ps.take_out_payouts(raw, nse)
    assert report["applied"] == ["EXPLEOSOL 2026-07-31"]
    assert round(100 * (out["EXPLEOSOL"].iloc[2] / out["EXPLEOSOL"].iloc[1] - 1), 1) == 0.7
    out, report = ps.take_out_payouts(raw, nse.drop(columns="EXPLEOSOL"))      # no NSE closes on file: left in
    assert out is raw and not report["applied"]


def test_a_copy_is_kept_before_anything_is_written_and_a_restore_does_nothing_else():
    """The run replaces the published closes; nse_closes_restore.yml puts back what it kept, after the same two checks."""
    read = lambda name: yaml.safe_load((ROOT / ".github/workflows" / name).read_text(encoding="utf-8"))["jobs"]  # noqa: E731
    build, back = read("nse_prices_backfill.yml")["backfill"], read("nse_closes_restore.yml")["restore"]
    said = [s.get("run", "") + s.get("uses", "") for s in build["steps"]]
    first = lambda text: next(i for i, s in enumerate(said) if text in s)  # noqa: E731
    assert first("before/actions.parquet") < first("upload-artifact") < first("--backfill")
    told = "\n".join(s.get("run", "") for s in back["steps"])
    order = [told.index(x) for x in ("gh run download", "check_ranking_frames", "canonical_parity_check", "publish_nse_closes.sh", "commit_and_push.sh")]
    assert order == sorted(order) and "sync_nse_prices" not in told


def test_the_older_closes_can_be_published_again_over_newer_ones_of_the_same_day(monkeypatch, tmp_path):
    from scripts import r2_publish
    from src.storage import publish as storage_publish
    from tests import _r2_stub as stub

    client = stub.Client()
    adapter = stub.archive(client)
    monkeypatch.setattr(storage_publish, "R2Archive", lambda _config: adapter)
    monkeypatch.setattr(storage_publish.R2Config, "from_env", classmethod(lambda cls: None))
    path, days = tmp_path / "closes.parquet", pd.to_datetime(["2026-12-03", "2026-12-04"])

    def publish(columns):
        pd.DataFrame(1.0, index=days, columns=columns).to_parquet(path)
        r2_publish.publish(path, dataset="nse/closes_2y", source="t", key_root="archive/nse/closes_2y", pipeline_version="t", skip_if_published=True)
        now = json.loads(client.store["archive/manifests/nse/closes_2y/2026-12-04/current.json"])
        return now["object_key"]

    before, wider = publish(["AAA"]), publish(["AAA", "EXPLEOSOL"])
    assert before != wider and publish(["AAA"]) == before
