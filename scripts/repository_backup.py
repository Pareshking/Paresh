"""Weekly copy of the whole repository on R2, so that losing GitHub does not lose the work (S332).

    python scripts/repository_backup.py              # make and prove a copy here; writes nothing to R2
    python scripts/repository_backup.py --publish    # the weekly job (repository_backup.yml)

User, 28 Dec 2026: "use this key for our GitHub code back up so even if GitHub ban it for resources usage all our work don't
go for toss, have a weekly upload and keep only two copy", and "Yes, add monthly copy". Reader: the owner, on the day GitHub
is gone (docs/RESTORE_WITHOUT_GITHUB.md).

backup/repository/<date>/ holds four files:
  paresh.bundle             every branch, tag and pull-request version, with the full history
  github_text.tar.gz        issues, pull requests, their comments and line comments, the release's file list
  data_only_on_github.tar   the release's files that R2 does not already hold byte for byte
  manifest.json             written last, once the other three were read back and the bundle was cloned

What is kept: the newest two copies, and the newest older one that is the last of its month. An older copy goes only after
the new one is proved, and only if the new one is not poorer than any copy held: a repository emptied or rewritten must not
push the good copies out, however many weeks nobody looks. Then the run fails every week until a person has looked and runs
it with --accept-poorer. A folder without manifest.json is an unfinished run; the next good run removes it.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile
from collections import Counter
from datetime import datetime, UTC
from pathlib import Path

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.storage.manifest import sha256_file  # noqa: E402
from src.storage.r2 import R2Archive, R2Config, megabytes  # noqa: E402

API = "https://api.github.com"
PREFIX = "backup/repository/"
MANIFEST = "manifest.json"
BUNDLE, TEXT, DATA = "paresh.bundle", "github_text.tar.gz", "data_only_on_github.tar"
MAIN = "refs/heads/main"
KEEP_WEEKLY = 2
MAX_FOLDERS_DELETED = 2         # in one run, oldest first; a normal week removes one
NOT_POORER = .9                 # of the previous copy's files in main, and of its issues

# Text a clone does not carry. Reviews without a line comment are not here: GitHub lists them one pull request at a time.
TEXT_LISTS = {"issues": "issues?state=all", "issue_comments": "issues/comments", "pulls": "pulls?state=all",
              "line_comments": "pulls/comments", "labels": "labels", "releases": "releases"}

# Large release files that R2 can give back another way: left out while R2 holds the keys named here.
LEFT_OUT = {
    "bse_daily.parquet": ("archive/bse/daily/", "R2 keeps the monthly copies of bse/daily; the days since come from BSE"),
    "nse_raw_pack.parquet": ("archive/nse/prices_daily/", "built from nse/prices_daily by build_nse_long_prices.py"),
}
_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_SHA = re.compile(r"[0-9a-f]{64}")


def git(*args: str, cwd: Path | None = None) -> str:
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout


def refs(source: Path) -> dict[str, str]:
    """Every ref of a repository or a bundle, by name."""
    rows = (line.split("\t") for line in git("ls-remote", str(source)).splitlines())
    return {name: sha for sha, name in rows if name != "HEAD" and not name.endswith("^{}")}


def make_bundle(url: str, work: Path) -> tuple[Path, Path]:
    """The repository as GitHub has it now (a mirror clone), and one file holding all of it."""
    mirror, bundle = work / "mirror.git", work / BUNDLE
    git("clone", "--quiet", "--mirror", url, str(mirror))
    git("bundle", "create", "--quiet", str(bundle), "--all", cwd=mirror)
    return mirror, bundle


def prove_bundle(bundle: Path, expected: dict[str, str], work: Path) -> dict:
    """Clone from the file alone: every ref must be the one GitHub has. Returns what the manifest says of it."""
    clone = work / "proof.git"
    git("clone", "--quiet", "--mirror", str(bundle), str(clone))
    got = refs(clone)
    if got != expected or MAIN not in got:
        wrong = sorted(set(got.items()) ^ set(expected.items()))
        raise SystemExit(f"::error::The copy does not restore: {len(wrong)} refs differ, first {wrong[:3]}")
    git("fsck", "--connectivity-only", cwd=clone)
    return {"main": got[MAIN], "main_files": len(git("ls-tree", "-r", "--name-only", MAIN, cwd=clone).splitlines()),
            "refs": dict(Counter(name.split("/")[1] for name in got))}


def session(token: str) -> requests.Session:
    s = requests.Session()
    s.mount("https://", HTTPAdapter(max_retries=Retry(total=4, backoff_factor=2, status_forcelist=(500, 502, 503, 504))))
    s.headers.update({"Accept": "application/vnd.github+json"} | ({"Authorization": f"Bearer {token}"} if token else {}))
    return s


def pages(s: requests.Session, url: str) -> list[dict]:
    out: list[dict] = []
    for page in range(1, 1000):
        r = s.get(url, params={"per_page": 100, "page": page}, timeout=60)
        r.raise_for_status()
        out += r.json()
        if len(r.json()) < 100:
            break
    return out


def github_text(s: requests.Session, repo: str, work: Path) -> tuple[Path, dict[str, int], list[dict]]:
    """Issues, pull requests and what was said on them, as GitHub's own JSON; and the release's files."""
    folder, counts = work / "text", {}
    folder.mkdir()
    for name, path in TEXT_LISTS.items():
        rows = pages(s, f"{API}/repos/{repo}/{path}")
        (folder / f"{name}.json").write_text(json.dumps(rows), encoding="utf-8")
        counts[name] = len(rows)
        if name == "releases":
            assets = [a for release in rows for a in release["assets"]]
    with tarfile.open(work / TEXT, "w:gz") as tar:
        tar.add(folder, arcname="text")
    return work / TEXT, counts, assets


def sort_assets(assets: list[dict], keys: list[str]) -> tuple[list[dict], dict[str, str], dict[str, str]]:
    """The release's files as (to copy, on R2 already, left out). On R2 means a payload stored under the file's own SHA-256."""
    held = {sha: k for k in keys if not k.startswith(("archive/manifests/", PREFIX)) for sha in _SHA.findall(k)}
    copy, on_r2, left = [], {}, {}
    for a in assets:
        root, why = LEFT_OUT.get(a["name"], ("", ""))
        if key := held.get((a.get("digest") or "").removeprefix("sha256:")):
            on_r2[a["name"]] = key
        elif root and any(k.startswith(root) for k in keys):
            left[a["name"]] = why
        else:
            copy.append(a)
    return copy, on_r2, left


def release_files(s: requests.Session, assets: list[dict], work: Path) -> Path:
    """The files to copy, each held to GitHub's own size and checksum, in one tar."""
    folder = work / "release"
    folder.mkdir()
    for a in assets:
        path = folder / a["name"]
        with s.get(a["url"], headers={"Accept": "application/octet-stream"}, stream=True, timeout=120) as r:
            r.raise_for_status()
            with path.open("wb") as fh:
                for chunk in r.iter_content(1 << 20):
                    fh.write(chunk)
        said = (a.get("digest") or "").removeprefix("sha256:")
        if path.stat().st_size != a["size"] or (said and sha256_file(path) != said):
            raise SystemExit(f"::error::{a['name']} did not arrive whole; no copy was made")
    with tarfile.open(work / DATA, "w") as tar:
        for path in sorted(folder.iterdir()):
            tar.add(path, arcname=path.name)
    return work / DATA


def copies(archive) -> tuple[list[str], list[str]]:
    """The dates that hold a finished copy, and the dates of unfinished ones, oldest first."""
    held: dict[str, set[str]] = {}
    for key in archive.list_keys(PREFIX):
        day, _, name = key[len(PREFIX):].partition("/")
        if _DATE.match(day):
            held.setdefault(day, set()).add(name)
    return sorted(d for d in held if MANIFEST in held[d]), sorted(d for d in held if MANIFEST not in held[d])


def kept(dates: list[str]) -> set[str]:
    """The newest two, and the newest older copy that is the last of its month (so one copy is always over two weeks old)."""
    dates = sorted(dates)
    month_last = {d[:7]: d for d in dates}
    monthly = [d for d in dates[:-KEEP_WEEKLY] if month_last[d[:7]] == d]
    return set(dates[-KEEP_WEEKLY:]) | set(monthly[-1:])


def poorer(new: dict, old: dict, mirror: Path) -> list[str]:
    """Why the new copy may not push this older one out: history rewritten, or far fewer files or issues."""
    out = []
    same_line = subprocess.run(["git", "merge-base", "--is-ancestor", old["main"], new["main"]], cwd=mirror,
                               capture_output=True, check=False).returncode == 0
    if not same_line:
        out.append(f"main no longer contains {old['main'][:8]}, where the copy of {old['date']} stood")
    for what, now, before in (("files in main", new["main_files"], old["main_files"]),
                              ("issues and pull requests", new["text"]["issues"], old["text"]["issues"])):
        if now < NOT_POORER * before:
            out.append(f"{what}: {now}, and {before} on {old['date']}")
    return out


def load(archive, day: str) -> dict:
    return json.loads(archive.get_bytes(f"{PREFIX}{day}/{MANIFEST}"))


def put_manifest(archive, manifest: dict) -> None:
    archive.put_bytes(f"{PREFIX}{manifest['date']}/{MANIFEST}", json.dumps(manifest, indent=1).encode(),
                      content_type="application/json", immutable=False)


def publish(archive, day: str, files: list[Path], work: Path) -> Path:
    """Upload, then read every file back and compare. Returns the bundle as R2 gives it."""
    for path in files:
        key = f"{PREFIX}{day}/{path.name}"
        archive.put_file(key, path, content_type="application/octet-stream", immutable=False, verify=False)
        back = archive.get_file(key, work / "back" / path.name)
        if sha256_file(back) != sha256_file(path):
            raise SystemExit(f"::error::{key} does not read back as it was sent")
        print(f"saved and read back: {key}, {megabytes(path.stat().st_size)}")
    return work / "back" / BUNDLE


def thin(archive, day: str) -> list[str]:
    """Remove the copies the rule does not keep, and unfinished ones older than today's. manifest.json goes first."""
    done, unfinished = copies(archive)
    stay = kept(done)
    if day not in stay:
        raise SystemExit(f"::error::{day} is not among the copies to keep ({sorted(stay)}); nothing deleted")
    drop = [d for d in done if d not in stay] + [d for d in unfinished if d < day]
    if len(drop) > MAX_FOLDERS_DELETED:
        print(f"::warning::{len(drop)} old copies to remove; the oldest {MAX_FOLDERS_DELETED} now, the rest next time")
        drop = sorted(drop)[:MAX_FOLDERS_DELETED]
    for d in drop:
        for key in sorted(archive.list_keys(f"{PREFIX}{d}/"), key=lambda k: not k.endswith("/" + MANIFEST)):
            archive.delete(key)
        print(f"deleted the copy of {d}")
    print(f"copies kept: {', '.join(sorted(stay))}")
    return drop


def run(repo: str, url: str, day: str, archive, s: requests.Session, work: Path, write: bool, accept: bool = False) -> dict:
    if write and day in copies(archive)[0]:
        print(f"a finished copy of {day} is already there; no second one is made")
        if accept:
            put_manifest(archive, load(archive, day) | {"accepted": True})
            thin(archive, day)
        return {}
    mirror, bundle = make_bundle(url, work)
    text, counts, assets = github_text(s, repo, work)
    copy, on_r2, left = sort_assets(assets, list(archive.list_keys("")))
    files = [bundle, text, release_files(s, copy, work)]
    held = publish(archive, day, files, work) if write else bundle
    manifest = {
        "date": day, "made_at": datetime.now(UTC).isoformat(timespec="seconds"), "repository": repo,
        **prove_bundle(held, refs(mirror), work), "text": counts,
        "files": {p.name: {"bytes": p.stat().st_size, "sha256": sha256_file(p)} for p in files},
        "release": {"copied": [a["name"] for a in copy], "on_r2": on_r2, "left_out": left},
    }
    print(f"restores: {manifest['refs']}, main at {manifest['main'][:8]} with {manifest['main_files']} files; "
          f"text {counts}; release: {len(copy)} files copied, {len(on_r2)} on R2 already, left out {sorted(left)}")
    if not write:
        return manifest
    before = [load(archive, d) for d in copies(archive)[0] if d < day]
    put_manifest(archive, manifest | {"accepted": accept})
    names = {n for part in manifest["release"].values() for n in part}
    if gone := sorted({n for old in before[-1:] for part in old["release"].values() for n in part} - names):
        print(f"::warning::release files gone since {before[-1]['date']}: {', '.join(gone[:8])}")
    # What a person accepted once is not asked again: the copies before it are not compared with any more.
    since = max((old["date"] for old in before if old.get("accepted")), default="")
    if (why := [w for old in before if old["date"] >= since for w in poorer(manifest, old, mirror)]) and not accept:
        raise SystemExit("::error::The new copy is saved, but it is poorer than an older one, so none was deleted. If that is "
                         "right, run it by hand with accept_poorer: " + "; ".join(why))
    thin(archive, day)
    return manifest


def main() -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("--publish", action="store_true", help="write the copy to R2 and thin the older ones")
    ap.add_argument("--accept-poorer", action="store_true", help="a person has looked: thin although the new copy is poorer")
    ap.add_argument("--repo", default=os.getenv("GITHUB_REPOSITORY", "Pareshking/Paresh"))
    a = ap.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        run(a.repo, f"https://github.com/{a.repo}.git", f"{datetime.now(UTC):%Y-%m-%d}", R2Archive(R2Config.from_env()),
            session(os.getenv("GITHUB_TOKEN", "")), Path(tmp), a.publish, a.accept_poorer)
    return 0


if __name__ == "__main__":
    sys.exit(main())
