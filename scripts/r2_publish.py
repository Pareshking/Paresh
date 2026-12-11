"""Publish a validated production artifact to the canonical R2 archive (command line).

Same-date source data can legitimately change (for example when a vendor
restates corporate-action-adjusted history). Therefore the archive is
content-addressed: every distinct byte-level source snapshot is immutable and
preserved as a revision. A mutable current pointer identifies the latest
validated revision for each dataset/date.
"""

from __future__ import annotations

import argparse
from pathlib import Path

# The publisher itself is src/storage/publish.py (S264 C12-016); this script is its command line.
# The names below are re-exported for the scripts and tests that import them from here.
from src.storage.publish import (  # noqa: F401
    _immutable_manifest_contract,
    _publish_manifest,
    describe_parquet,
    publish,
)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--path", type=Path, required=True)
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--source", required=True)
    parser.add_argument("--key-root", required=True)
    parser.add_argument("--pipeline-version", required=True)
    parser.add_argument(
        "--release-tag",
        default=None,
        help="the GitHub release that already holds these same bytes, given with --release-asset; "
        "omit both when the file is not a release asset (the manifest records null). Nothing is "
        "uploaded to or checked against a release here (S264 C12-015)",
    )
    parser.add_argument(
        "--release-asset",
        default=None,
        help="the asset's name on --release-tag (it can differ from the local file's name, which "
        "the manifest records as file_name)",
    )
    parser.add_argument(
        "--skip-if-published",
        action="store_true",
        help=(
            "Exit cleanly when this dataset's as_of already points at these "
            "exact bytes and the object and manifest it names exist, instead "
            "of re-writing and re-verifying them."
        ),
    )
    args = parser.parse_args()
    if (args.release_tag is None) != (args.release_asset is None):
        parser.error("--release-tag and --release-asset are given together, or neither")

    publish(
        args.path,
        dataset=args.dataset,
        source=args.source,
        key_root=args.key_root,
        pipeline_version=args.pipeline_version,
        release_tag=args.release_tag,
        release_asset=args.release_asset,
        skip_if_published=args.skip_if_published,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
