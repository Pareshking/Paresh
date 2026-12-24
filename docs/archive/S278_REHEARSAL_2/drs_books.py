"""S185 store comparison: a system's held books, formed by the freeze's own code on prices cut at 1 Dec 2026.

Run from a checkout of main with PYTHONPATH=. (store_compare.sh does this):
    python drs_books.py OUT.json LEDGER.json SYSTEM
It wraps scripts/update_track_record.py --dry-run: the price frame and the benchmark end at CUT, nothing is
archived or written except OUT.json ({"YYYY-MM": {symbol: weight}}). Rehearsal 2, 24 Dec 2026 (TODO S278).
"""
import json
import sys
from pathlib import Path

import pandas as pd

CUT = pd.Timestamp("2026-12-01")


def main() -> int:
    out = Path(sys.argv[1])
    ledger = sys.argv[2]
    system = sys.argv[3] if len(sys.argv) > 3 else "750"
    sys.argv = ["update_track_record.py", "--system", system, "--ledger", ledger,
                "--archive-dir", str(out.parent / "bundles"), "--dry-run"]
    import scripts.update_track_record as utr
    from src.engine import freeze_bundle

    basis = utr.nse_prices.basis_frame

    def basis_to_cut(*a, **k):
        frame, info = basis(*a, **k)
        if frame is not None:
            frame = frame.loc[:CUT]
            info["last_session_on_file"] = info["frame_last_session"] = frame.index.max()
        return frame, info

    bench = utr.fetch_benchmark_history
    utr.nse_prices.basis_frame = basis_to_cut
    utr.fetch_benchmark_history = lambda *a, **k: bench(*a, **k).loc[:CUT]
    utr._keep_exposure = lambda *a, **k: None
    utr._code_sha = lambda: "s185-store-compare"
    runs = []
    backtest = utr.run_backtest

    def keep_run(*a, **k):
        run = backtest(*a, **k)
        runs.append(run)
        return run

    utr.run_backtest = keep_run
    print("rc", utr.main())
    if not runs:
        print("no backtest ran")
        return 1
    books = freeze_bundle.held_books(runs[0])
    out.write_text(json.dumps(books))
    for key in sorted(books)[-2:]:
        print(key, len(books[key]), ", ".join(f"{s} {w:.6f}" for s, w in sorted(books[key].items())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
