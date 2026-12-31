"""A name for everything a page's figures are made from: the store's revision, the files app.py watches, the page's own files and the code.
Stamps alone, nothing is loaded (on R2; the published file elsewhere has no revision but its content), so it is
cheap enough for the first moment of a run (lib/kept.py, route.py)."""
from __future__ import annotations

from pathlib import Path

from src.core import disk_memo

ROOT = Path(__file__).resolve().parents[3]


def stamp(path: Path | None) -> tuple:
    try:
        s = path.stat()
        return s.st_size, s.st_mtime_ns
    except (OSError, AttributeError):
        return (None,)


def held(name: str) -> Path:
    """Where a file under data/ lies on this machine."""
    from src.loaders import app_pack
    return Path(app_pack.resolve(ROOT / "data" / name))


def long_file() -> str:
    """The revision of NSE's long file of daily closes this machine holds."""
    from src.core.config import DATA_DIR
    from src.loaders import nse_long
    try:
        return (Path(DATA_DIR) / f"{nse_long.CLOSE_FILE}.revision").read_text(encoding="utf-8").strip()
    except OSError:
        return "none"


def of(page: str, files: tuple[str, ...], *more) -> str:
    """`files`: under data/."""
    from src.loaders import screener_cache, shared_prices
    watched = tuple((name, *stamp(path)) for name, path in shared_prices.watched_files().items())
    own = tuple((f, *stamp(held(f))) for f in files)
    return disk_memo.digest(f"newlook_{page}", screener_cache.revision(), watched, own, long_file(), *more, disk_memo.code_fingerprint())
