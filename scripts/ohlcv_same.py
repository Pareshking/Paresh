"""Exit 0 when nse_long_ohlcv.parquet was made from the closes and the raw pack that stand on the release now (S338, nse_long_ohlcv.yml).

    python3 scripts/ohlcv_same.py assets.tsv last/nse_long_ohlcv_report.json

`assets.tsv`: each file of the release and its sha256, as GitHub gives it ("sha256:..."). Anything missing or unreadable counts as
"not the same", so the run goes on. Python's own library alone: it runs before anything is installed.
"""
import json
import sys
from pathlib import Path


def same(assets: str, report: str) -> bool:
    digest = dict(line.split("\t", 1) for line in assets.splitlines() if "\t" in line)
    try:
        last = json.loads(report)
        made, own = last["made_from"], {last["file"]: last["sha256"]}
    except (ValueError, KeyError, TypeError):
        return False
    return bool(made) and all(digest.get(name) == f"sha256:{sha}" for name, sha in {**made, **own}.items())


def main(argv=None) -> int:
    assets, report = (Path(p) for p in (argv or sys.argv[1:]))
    if not report.exists():
        print("No file made before.")
        return 1
    if same(assets.read_text(encoding="utf-8"), report.read_text(encoding="utf-8")):
        print("The closes and the raw pack are those of the last file, and it stands on the release: nothing to do.")
        return 0
    print("The closes, the raw pack or the file itself are not those of the last run.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
