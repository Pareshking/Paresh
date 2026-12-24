"""S322: the small leads the 23 Dec audits passed on (docs/PENDING_ALL.md section G)."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _script(name: str):
    spec = importlib.util.spec_from_file_location(f"s322_{name}", ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_SYMBOLCHANGE = (b"NAME OF THE COMPANY,OLD SYMBOL,NEW SYMBOL,EFFECTIVE DATE\n"
                 b"Acme Limited,ACME,ACMENEW,30-OCT-2019\n")


def test_g9_the_heading_row_of_nses_symbol_changes_is_not_a_change(tmp_path):
    from src.loaders.nse_identity import symbol_changes

    path = tmp_path / "symbolchange.csv"
    path.write_bytes(_SYMBOLCHANGE)
    assert symbol_changes(path)["old"].tolist() == ["ACME"]
    sync = _script("sync_nse_reference")
    rows = sync.parse_csv(_SYMBOLCHANGE, sync.HEADERLESS["symbolchange.csv"])
    assert [r["old_symbol"] for r in rows] == ["ACME"]


def test_g1_a_month_ending_on_a_weekend_counts_from_its_last_session():
    import pandas as pd

    from src.engine import market_questions as mq

    days = pd.bdate_range("2026-01-01", "2027-01-29")     # 30-31 Jan 2027 is a weekend
    close = pd.Series(100.0, index=days)
    close[close.index >= "2027-01-01"] = 200.0            # January stands far above the ten months
    friday = pd.Timestamp("2027-01-29")
    assert mq.last_month_end(close, friday) == friday
    assert mq.ten_month_gap(close, friday) == mq.ten_month_today(close, friday)
    assert mq.ten_month_gap(close, friday) > 50
    # A session still to come in the month, or a benchmark a day behind: December's reading.
    for at in ("2027-01-28", "2027-01-29"):
        behind = close.loc[:"2027-01-28"]
        assert mq.last_month_end(behind, pd.Timestamp(at)) == pd.Timestamp("2026-12-31")
        assert mq.ten_month_gap(behind, pd.Timestamp(at)) == 0
