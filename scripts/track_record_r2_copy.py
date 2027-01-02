"""The track-record ledger's nightly R2 copy, and the check that it matches git (owner, 22 Nov 2026, S174 "1 a" D2).

The ledger stays in git (the record of truth). Each night, for every ledger file, the shadow books' ledgers and the
stored books the record's months are priced from (data/record_books.json, S185; both added by S311): if R2's current copy
(dataset record/ledger/<file stem>) already holds git's exact bytes, nothing is written; otherwise git's bytes
are published as a new revision dated today. Either way the copy is then read back from R2 and its SHA-256
compared with git's; a mismatch fails the run, which fires the scheduled-failure alert.

Read by: this check. No page reads the copy: it is for a person restoring a file git has lost (S311, audit U03-09;
this line named an app backup path that does not exist).

    python scripts/track_record_r2_copy.py            # copy where needed, then check
    python scripts/track_record_r2_copy.py --check    # check only, write nothing
"""
from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Every system's ledger (src/engine/systems.LEDGERS): the Nifty 1000's, first written at the 1-5 Dec 2026 freeze,
# was left out (S236, site audit 28 Nov); until then the run warns that it is not in the checkout.
LEDGER_FILES = ("data/track_record.json", "data/track_record_1000.json", "data/track_record_nano.json",
                "data/track_record_combined.json", "data/track_record_500.json")
# The Nifty 500's record begins by hand, after the user's yes (S446): until then no warning each night. Take this out with
# its first write.
NOT_BEGUN = ("data/track_record_500.json",)
DATASET_ROOT = "record/ledger"


def evidence_files(root: Path = ROOT) -> list[str]:
    """The stored books and every shadow book's ledger in the checkout (engine track_record.SHADOWS: a shadow's file
    first appears with its first freeze, so one that is not there yet is not a warning)."""
    return [str(p.relative_to(root)) for p in [root / "data" / "record_books.json",
                                               *sorted((root / "data").glob("track_record_shadow*.json"))] if p.exists()]


def dataset_of(path: str) -> str:
    return f"{DATASET_ROOT}/{Path(path).stem}"


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def r2_sha(reader, dataset: str) -> str | None:
    """SHA-256 of R2's current copy, or None when R2 has none yet."""
    try:
        ref = reader.resolve_current(dataset)
    except FileNotFoundError:
        return None
    return sha(reader.read_bytes(ref))


def run(reader, publish, files=LEDGER_FILES, root: Path = ROOT, check_only: bool = False,
        today: str | None = None) -> list[str]:
    """The files whose R2 copy does not match git after the run ([] when every one matches)."""
    from src.core.market_time import ist_today  # main() puts ROOT on the path first

    bad = []
    for rel in files:
        path = root / rel
        if not path.exists():
            if rel in NOT_BEGUN:
                print(f"{rel}: this record has not begun; nothing to copy.")
            else:
                print(f"::warning::{rel} is not in the checkout; nothing to copy.")
            continue
        want, ds = sha(path.read_bytes()), dataset_of(rel)
        have = r2_sha(reader, ds)
        if have != want and not check_only:
            publish(path, dataset=ds, source="git", key_root=ds, pipeline_version="track-record-r2-copy",
                    as_of=today or ist_today().isoformat())
            print(f"{rel}: R2 copy was {'missing' if have is None else have[:12]}; published {want[:12]}")
            have = r2_sha(reader, ds)
        if have == want:
            print(f"{rel}: R2 copy matches git ({want[:12]})")
        else:
            print(f"::error::{rel}: R2 copy {'missing' if have is None else have[:12]} does not match git {want[:12]}")
            bad.append(rel)
    return bad


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true", help="compare only; write nothing")
    args = ap.parse_args()
    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, str(ROOT / "scripts"))
    from r2_publish import publish

    from src.loaders.app_source import r2_config
    from src.storage.r2 import R2Archive
    from src.storage.reader import R2DatasetReader

    config = r2_config()
    if config is None:
        print("::error::R2 keys are not configured.")
        return 2
    bad = run(R2DatasetReader(R2Archive(config)), publish, (*LEDGER_FILES, *evidence_files()), check_only=args.check)
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
