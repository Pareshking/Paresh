"""Makes the figures of the new pages at night and puts them in R2, so that no visitor waits for them and the site's server never makes them (S393).

The same code as the site's: each page's own figures(), in a process of its own that starts with nothing kept, as after a restart. The result is
stored under the name the site looks for (src/newlook/lib/version.py), and a page is left out, for the site to make itself, when

    it could not be made                         the log says why
    it read a file that is not in its name       its name could then stand for figures of another evening
    its name was another one when all was made   something new came in while it was being made

Nothing is made while the index files end a day before the prices: between 23:38 and 23:43 on 31 December 2026 the two were of different evenings,
and figures made then are of both. The next run has them, and the site shows the evening before until then.

A page whose name is the one R2's file has already is taken over from there. Run by the job `night` in .github/workflows/app_pack.yml, after the
app pack. Read by src/newlook/lib/night.py, on the site.

    python scripts/newlook_night.py --publish              # what is new, to R2
    python scripts/newlook_night.py --out DIR              # both files in a folder, nothing written to R2
    python scripts/newlook_night.py --out DIR --pages market sectors
"""
from __future__ import annotations

import argparse
import json
import os
import resource
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
# the pages in the order they are made: the slow ones first, so that the last process does not wait alone
PAGES = ("screener", "guide", "market", "dashboard", "data", "sectors", "portfolio", "actions", "watchlist", "indices")
STOCK = "stock"
# what the site's loaders keep in their own folder of what R2 or the release holds; the closes and the long file stand in every name by their revision
OWN = {f"nse_{f}{end}" for f in ("long_close.parquet", "prices_closes.parquet") for end in ("", ".revision", ".part")}
OPENED: set[str] = set()
PACK = os.path.join("src", "loaders", "app_pack.py")


# ── one process: one page, or a part of the shares ────────────────────────────

def _trace() -> None:
    def hook(event: str, args: tuple) -> None:
        if event == "open" and isinstance(args[0], (str, os.PathLike)) and not _by_the_pack():
            OPENED.add(os.fspath(args[0]))
    sys.addaudithook(hook)


def _by_the_pack() -> bool:
    """The app pack puts its 36 files down and compares them with the checkout's, whatever page asks first: no page has read them by that. On
    GitHub's machine, where no pack lies yet, every page was left out for it (run 53021922268, 1 January 2027)."""
    at = sys._getframe(1)
    while at is not None:
        if at.f_code.co_filename.endswith(PACK):
            return True
        at = at.f_back
    return False


def unnamed(opened: set[str], named: set[str]) -> list[str]:
    """The data files among `opened` that the page's name does not hold."""
    from src.core.config import DATA_DIR
    from src.loaders import app_pack
    packed = app_pack._STATE["dir"]             # what the pages read of the app pack lies in a folder of its own
    out = set()
    for p in map(os.path.abspath, opened):
        for base, known in ((ROOT / "data", named), (Path(packed or ROOT) / "data", named), (Path(DATA_DIR).resolve(), OWN)):
            if Path(p).is_relative_to(base):
                rel = Path(p).relative_to(base).as_posix()
                if rel not in known and not rel.endswith(".part"):
                    out.add(rel)
                break
    return sorted(out)


def _site() -> SimpleNamespace:
    """What app.py hands a page (its call of `draw`), with no list loaded: the page then reads all three itself (lib/systems.py, all_of)."""
    from src.core.config import DEFAULT_LOOKBACK_WEIGHTS
    from src.loaders.price_loader import fetch_benchmark_history
    return SimpleNamespace(system=None, ranking=None, prices=None, deep_prices=None, volume=None, weights=DEFAULT_LOOKBACK_WEIGHTS, show=None,
                           benchmark=lambda: fetch_benchmark_history(period="5y"))


def _module(page: str) -> Any:
    import importlib
    return importlib.import_module(f"src.newlook.figures.{page}")


def _name(page: str) -> str:
    m = _module(page)
    return m._key() if page == STOCK else m.KEPT._key()


def _named(page: str) -> set[str]:
    from src.loaders import shared_prices
    from src.newlook.lib import version
    return {*_module(page).FILES, *version.LISTS, *version.APART, *(n.removeprefix("data/") for n in shared_prices.watched_files())}


def one(page: str, out: Path, share: int, of: int) -> None:
    """Makes a page here and writes it, with what is to be known of it, into `out`."""
    _trace()
    from src.newlook import frame
    from src.newlook.lib import kept, night, pieces
    night._archive = lambda: None                                   # nothing is taken from the file this run is to replace
    started, key, m = time.perf_counter(), _name(page), _module(page)
    pieces._made = lambda: out / "made"
    about: dict[str, Any] = {"key": key, "code": kept.code()}      # `code`: the site shows them a while longer when only the data is new
    if page == STOCK:
        m._asked = lambda: ""
        about["first"] = m.figures(_site())["co"]
        ground, every = m._memory()["ground"], None
        about["ground_s"] = round(time.perf_counter() - started, 1)
        about["unknown"] = {k: v for k, v in m.page(ground, "~").items() if k not in ("co", "typed", "code")}
        about["left_out"], every = [], m.codes(ground)
        about["codes"] = len(every)
        about["whole"] = m._memory().get("until", float("inf")) == float("inf")
        with open(out / f"stock-{share}.lines", "w", encoding="utf-8") as fh:
            for code in every[share::of]:
                try:
                    fh.write(code + "\t" + frame.text(m.page(ground, code)).decode() + "\n")
                except Exception as exc:  # noqa: BLE001 - the site makes this one itself
                    about["left_out"].append(code)
                    print(f"::warning::the page of {code} could not be made ({type(exc).__name__}: {exc})", flush=True)
    else:
        m.figures(_site())
        data = m.KEPT.made[m.KEPT.name][1]["data"]                  # without what only the owner sees (figures/data.py)
        (out / f"{page}.json").write_bytes(frame.text(data))
        names = [*(data.get("_with") or {}).values(), (data.get("_each") or {}).get("at")]
        about["as_of"] = str(data.get("as_of") or "")
        about["whole"] = m.KEPT.name not in m.KEPT.until            # False: a list or a book could not be read (S427)
        about["made"] = sorted({n.split("/made/")[1].split("/")[0] for n in names if isinstance(n, str) and "/made/" in n})
    about |= {"same": _name(page) == key, "unnamed": unnamed(OPENED, _named(page)), "seconds": round(time.perf_counter() - started, 1),
              "mb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024}
    (out / f"{page}-{share}.about").write_text(json.dumps(about), encoding="utf-8")


# ── the run ───────────────────────────────────────────────────────────────────

def _child(*args: str, memo: Path) -> str | None:
    """What a process of its own said on its way; None when it failed. Its warnings are passed on, its log only when it failed."""
    env = os.environ | {"APP_DISK_MEMO_DIR": str(memo), "PYTHONPATH": str(ROOT)}
    done = subprocess.run([sys.executable, str(Path(__file__).resolve()), *args], env=env, capture_output=True, text=True, check=False)
    lines = done.stdout.splitlines()
    for line in [x for x in lines if x.startswith("::")] + ((lines + done.stderr.splitlines())[-25:] if done.returncode else []):
        print(line, flush=True)
    return None if done.returncode else done.stdout


def names(pages: list[str], work: Path) -> dict[str, str]:
    """The names the figures would have now, asked by a new process: this one's loaders may still go by an earlier answer."""
    said = _child("--names", *pages, memo=work / "memo-names")
    if said is None:
        raise RuntimeError("the names of the figures could not be read")
    return json.loads(next(x for x in said.splitlines() if x.startswith("NAMES "))[6:])


def days(work: Path) -> tuple[str, str]:
    """(the last day of the prices, the last day of the index files)."""
    said = _child("--days", memo=work / "memo-names")
    if said is None:
        raise RuntimeError("the days of the prices and of the index files could not be read")
    prices, index = next(x for x in said.splitlines() if x.startswith("DAYS ")).split()[1:]
    return prices, index


def _make(page: str, work: Path, share: int = 0, of: int = 1) -> dict | None:
    memo = work / f"memo-{page}-{share}"
    if _child("--one", page, "--share", str(share), "--of", str(of), "--out", str(work), memo=memo) is None:
        print(f"::warning::{page} could not be made in the night; the site makes it itself")
        return None
    about = json.loads((work / f"{page}-{share}.about").read_text(encoding="utf-8"))
    print(f"{page}{f' {share + 1}/{of}' if of > 1 else ''}: {about['seconds']} s, {about['mb']} MB", flush=True)
    if about["unnamed"]:
        print(f"::error::{page} read files that are not in its name, so it is left out: {', '.join(about['unnamed'])}")
        return None
    if not about.get("whole", True):
        print(f"::warning::{page}: something could not be read while it was being made; it is left out, and the site makes it itself")
        return None
    if not about["same"]:
        print(f"::warning::{page}: something new came in while it was being made; it is left out")
        return None
    return about


def pages_file(at: Path, made: dict[str, dict], work: Path, old: dict | None) -> None:
    """The file of the ten pages: those made now, and from R2's own file those that are the same."""
    from src.newlook.lib import night

    def parts():
        for page, about in made.items():
            if "from" not in about:
                yield f"{page}.json", (work / f"{page}.json").read_bytes()
        there = {n: None for a in made.values() for n in a["made"]}
        for name in there:
            for p in next(a["made"][name] for a in made.values() if name in a["made"]):
                mine = work / "made" / name / p
                yield f"made/{name}/{p}", mine.read_bytes() if mine.is_file() else night._part(old, f"made/{name}/{p}")
        for page, about in made.items():
            if "from" in about:
                yield f"{page}.json", night._part(old, f"{page}.json")
    night.write(at, {p: {k: v for k, v in a.items() if k != "from"} for p, a in made.items()}, parts(), made_at=_now())


def _now() -> str:
    from src.core.market_time import ist_now
    return ist_now().isoformat(timespec="seconds")


def stock_file(at: Path, about: dict, work: Path, of: int) -> None:
    from src.newlook.lib import night

    def parts():
        for i in range(of):
            with open(work / f"stock-{i}.lines", encoding="utf-8") as fh:
                for line in fh:
                    code, text = line.rstrip("\n").split("\t", 1)
                    yield f"{code}.json", text.encode()
    night.write(at, {STOCK: about}, parts(), made_at=_now())


def _checked(at: Path, which: str) -> Path:
    """The file as the site would open it, every part read back."""
    from src.newlook.lib import night
    s = night._opened(at)
    for name in s["list"]["files"]:
        night._part(s, name)
    print(f"{which}: {at.stat().st_size / 1e6:.1f} MB, {len(s['list']['files'])} parts, pages {', '.join(s['list']['pages'])}")
    return at


def _held(which: str, archive: Any, work: Path) -> dict | None:
    """R2's file as it is now; None when there is none that can be read."""
    from src.newlook.lib import night
    if archive is None:
        return None
    try:
        return night._fetch(which, {}, archive)
    except Exception as exc:  # noqa: BLE001
        print(f"R2's {which} file cannot be read ({type(exc).__name__}); everything is made anew.")
        return None


def _put(at: Path, which: str, archive: Any) -> None:
    from src.newlook.lib import night
    archive.put_file(night.KEYS[which], at, content_type="application/zip", immutable=False, verify=True)
    print(f"{which}: in R2.")


def run(out: Path, archive: Any = None, only: list[str] | None = None, jobs: int = 2, work: Path | None = None) -> int:
    """Makes what is new, writes both files into `out` and, with an `archive`, to R2. The number of pages that are left out."""
    from src.newlook.lib import night
    out.mkdir(parents=True, exist_ok=True)
    asked = [p for p in (*PAGES, STOCK) if not only or p in only]
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        work = Path(tmp)
        os.environ["APP_DISK_MEMO_DIR"] = str(work / "memo-run")
        prices, index = days(work)
        if index < prices:
            print(f"The prices are of {prices}, the index files of {index}: nothing is made of two evenings. The next run has both.")
            return 0
        now, left = names(asked, work), 0
        old = _held("pages", archive, work)
        made = {p: {**old["list"]["pages"][p], "from": True} for p in PAGES if p in asked and old and night._name(old, p) == now[p]}
        new = [p for p in PAGES if p in asked and p not in made]
        if new:
            with ThreadPoolExecutor(jobs) as pool:
                for page, about in zip(new, pool.map(lambda p: _make(p, work), new), strict=True):
                    if about is not None and about["key"] == now[page]:
                        about["made"] = {n: sorted(f.name for f in (work / "made" / n).iterdir()) for n in about["made"]}
                        made[page] = about
            after = names(new, work)
            made = {p: a for p, a in made.items() if "from" in a or after[p] == a["key"]}
            left += len(new) - sum(p in made for p in new)
            pages_file(work / "pages.zip", made, work, old)
            at = _checked(night.put_in_place("pages", work / "pages.zip"), "pages")
            if archive is not None:
                _put(at, "pages", archive)
            at.replace(out / at.name)
        else:
            print("pages: R2 has them all under tonight's names; nothing is made.")
        if STOCK in asked:
            left += _shares(out, archive, now[STOCK], jobs, work)
    return left


def _shares(out: Path, archive: Any, key: str, jobs: int, work: Path) -> int:
    from src.newlook.lib import night
    if (old := _held("stock", archive, work)) and night._name(old, STOCK) == key:
        print("stock: R2 has every share under tonight's name; nothing is made.")
        return 0
    with ThreadPoolExecutor(jobs) as pool:
        parts = list(pool.map(lambda i: _make(STOCK, work, i, jobs), range(jobs)))
    if any(p is None or p["key"] != key for p in parts) or names([STOCK], work)[STOCK] != key:
        print("::warning::the pages of the shares are left out; the site makes them itself")
        return 1
    about = {k: parts[0][k] for k in ("key", "code", "first", "unknown", "codes")} | {"left_out": sorted(c for p in parts for c in p["left_out"])}
    stock_file(work / "stock.zip", about, work, jobs)
    at = _checked(night.put_in_place("stock", work / "stock.zip"), "stock")
    if archive is not None:
        _put(at, "stock", archive)
    at.replace(out / at.name)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--publish", action="store_true", help="write to R2")
    ap.add_argument("--out", type=Path, help="a folder for the two files")
    ap.add_argument("--pages", nargs="*", help="these pages alone")
    ap.add_argument("--jobs", type=int, default=2, help="processes at once; each needs about 1.2 GB")
    ap.add_argument("--one", help=argparse.SUPPRESS)
    ap.add_argument("--share", type=int, default=0, help=argparse.SUPPRESS)
    ap.add_argument("--of", type=int, default=1, help=argparse.SUPPRESS)
    ap.add_argument("--names", nargs="*", help=argparse.SUPPRESS)
    ap.add_argument("--days", action="store_true", help=argparse.SUPPRESS)
    args = ap.parse_args()
    if args.one:
        one(args.one, args.out, args.share, args.of)
        return 0
    if args.names is not None:
        print("NAMES " + json.dumps({p: _name(p) for p in args.names}), flush=True)
        return 0
    if args.days:
        from src.loaders import benchmark_store, screener_cache
        store = screener_cache.configured()[0]
        ends = [benchmark_store.read()["nifty500"].dropna().index.max() if x is None else x.index.max() for x in (store, None)]
        print("DAYS", *(f"{e:%Y-%m-%d}" for e in ends), flush=True)
        return 0
    if args.publish == bool(args.out):
        ap.error("either --publish or --out DIR")
    if args.publish and args.pages:
        ap.error("--publish makes every page: a file with a few of them would take the others from the site")
    archive = None
    if args.publish:
        from src.newlook.lib import night
        if (archive := night._archive()) is None:
            print("::error::R2 keys are not configured.")
            return 2
    with tempfile.TemporaryDirectory() as tmp:
        return 1 if run(args.out or Path(tmp), archive, args.pages, args.jobs) else 0


if __name__ == "__main__":
    raise SystemExit(main())
