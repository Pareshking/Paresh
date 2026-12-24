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
