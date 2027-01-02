"""Which caches a data commit makes old (S314; owner, 24 Dec 2026: "Clear only the caches whose data changed").

Every pull dropped every cache, though most data commits touch only small files that no costly figure reads. When the
files a pull changed are all in SMALL_FILES, app.py makes a part drop instead: every cache goes except the ones in
KEPT and KEPT_DATA, and of those the ones that read a changed file (SMALL_FILES names them) go too.

A kept entry is safe because its key names what it is built from, and what the key leaves out can only change by a
commit of another file, which drops everything, or in one of two published files, which a part drop asks about first: the
NSE closes and the long NSE file must be the revisions held at the last full drop, or everything goes. The Screener
store's revision is in the keys, and its pointer is dropped and read again, so a new night's prices are read at once.

Everything else drops all: a file not listed, code, an unknown baseline, a check that fails. A new Streamlit cache must be
put in one of the lists here (tests/test_s314_cache_scope.py finds them all); when in doubt, among the cleared ones.
"""

from __future__ import annotations

import os
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# {file: the kept caches that read it}. Traced on every page, 24 Dec 2026: most are read afresh on each run, by no cache.
# Not here: data/nse_indices_recent.csv, whose closes reach benchmark series that keys name only by their last date.
SMALL_FILES: dict[str, tuple[str, ...]] = {
    "data/breadth_history.csv": ("src/ui/views/dashboard_home_view.py:_history_reads",),
    "data/fii_dii_flows.csv": (),
    "data/indices_sync_meta.json": (),            # fetch_indices_data reads it, and is always cleared
    "data/nsdl_fpi_daily.csv": (),
    "data/nse_dii.csv": (),
    "data/qualified_now.json": (),
    "data/results_calendar.csv": (),
    "data/results_calendar_meta.json": (),
}

# st.cache_resource entries a part drop leaves.
KEPT = frozenset({
    "app.py:_resolved_prices_shared",       # store revision, symbols, data/nse_prices and data/reference stamps
    "app.py:_adjusted_frames_shared",       # the above, the last row and the corporate actions
    "app.py:_adjusted_deep_shared",         # the deep frame's fingerprint and the corporate actions
    "app.py:_own_choice_shared",            # the same three keys for a reader's own indices
    "src/loaders/screener_cache.py:_read_revision",       # an immutable revision
    "src/ui/daily_history.py:_built",                     # the frame's fingerprint; the long file is asked about
    "src/ui/views/track_record_view.py:_system_prices",   # store revision; the membership history is not a small file
})
# st.cache_data entries it leaves: the costly ones whose keys hold the prices' whole-value fingerprint.
KEPT_DATA = frozenset({
    "src/engine/backtester.py:run_backtest",              # every argument; what is not in the key is committed or priced
    "src/engine/model_record.py:_month_books",            # prices, membership and tradebook
    "src/ui/views/dashboard_home_view.py:_history_reads", # prices and ranking; the breadth history is mapped above
    "src/ui/views/ranking_view.py:_qualified_trail",      # prices and symbols
})
# The module memos it leaves: nse_prices' corporate-action factors, keyed on the closes and the actions themselves, and its record frames, keyed on the NSE files, the prices, the membership and the store
# itself. Rebuilding it was the largest single cost of a page after a pull (about 3 of 7.6 s, 24 Dec 2026).
KEPT_MEMOS = frozenset({"_BASIS_MEMO", "_FACTORS_MEMO"})
# What it clears. The rankings, market caps, lists and pointers move without a commit; the rest are cheap, or their
# keys do not name all they read. app.py's own are cleared there, where they are defined.
CLEARED_IN_APP = ("load_mcaps_cached", "_fetch_ranking_snapshot", "_validate_precomputed_contract", "_load_tv_cached",
                  "_run_engine_base", "_ranked_shared")
CLEARED = (
    "src/engine/breadth.py:compute_hl_timeseries",
    "src/engine/breadth.py:compute_ma_breadth",
    "src/loaders/extra_universe_loader.py:fetch_company_names",
    "src/loaders/extra_universe_loader.py:fetch_members",
    "src/loaders/extra_universe_loader.py:fetch_nifty_1000_members",
    "src/loaders/indices_loader.py:fetch_indices_data",
    "src/loaders/nse_classification.py:fetch_levels_map",
    "src/loaders/nse_classification.py:fetch_sector_map",
    "src/loaders/price_loader.py:_market_regime_values",
    "src/loaders/price_loader.py:fetch_benchmark_history",
    "src/loaders/screener_cache.py:_current_pin",
    "src/loaders/screener_cache.py:_fetch_https_store",
    "src/loaders/tv_loader.py:load_tv_classification",
    "src/ui/daily_history.py:_long_column",
    "src/ui/indices_data.py:_frame_fields",
    "src/ui/screener_table.py:_year_paths",
    "src/ui/views/backtest_view.py:_derived",
    "src/ui/views/backtest_view.py:_fingerprint_once",
    "src/ui/views/backtest_view.py:_early_close",
    "src/ui/views/backtest_view.py:_early_value",
    "src/ui/views/backtest_view.py:_long_file",
    "src/ui/views/backtest_view.py:_long_value",
    "src/ui/views/dashboard_home_view.py:_month_so_far",
    "src/ui/views/dashboard_home_view.py:_qualify_cached",
    "src/ui/views/market_questions_view.py:_chart_series",
    "src/ui/views/market_questions_view.py:_readings",
    "src/ui/views/ranking_view.py:_best_mix",
    "src/ui/views/ranking_view.py:_new_high_counts",
    "src/ui/views/ranking_view.py:_new_listings",
    "src/ui/views/ranking_view.py:_rankings_csv",
    "src/ui/views/sector_view.py:_model",
    "src/ui/views/stock_view.py:_nse_action_list_read",
    "src/ui/views/watchlist_view.py:nse_lists",
)

# On `sys`, as the served revision (src.core.memory): they must outlive code_reload.
_FILES_ATTR, _PUBLISHED_ATTR, _DUE_ATTR = "_umiya_files_seen", "_umiya_published_at_full_drop", "_umiya_part_files_due"
_APP_DUE_ATTR = "_umiya_app_part_due"
ASK_WAIT_S = 5.0        # the longest a drop waits for the published files
# Not the app's inputs, or written while it runs outside git.
_SKIP_DIRS = frozenset({"data_cache", "__pycache__", "node_modules", "artifacts", "venv"})


def _stamps(root: Path) -> dict[str, tuple[int, int]]:
    """{path: (mtime_ns, size)} of the checkout: git rewrites only the files a pull changes."""
    out: dict[str, tuple[int, int]] = {}
    for folder, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in _SKIP_DIRS and (not d.startswith(".") or d == ".streamlit")]
        for name in files:
            path = os.path.join(folder, name)
            st = os.stat(path)
            out[os.path.relpath(path, root).replace(os.sep, "/")] = (st.st_mtime_ns, st.st_size)
    return out


def files_changed(root: Path = ROOT, holder=None) -> frozenset[str] | None:
    """The files changed, added or removed since the last call in this process; None on the first or on failure."""
    box = sys if holder is None else holder
    before = getattr(box, _FILES_ATTR, None)
    try:
        now = _stamps(root)
    except OSError:                           # a file went mid-walk: no baseline, so the next pull drops all
        setattr(box, _FILES_ATTR, None)
        return None
    setattr(box, _FILES_ATTR, now)
    if before is None:
        return None
    return frozenset(p for p in before.keys() | now.keys() if before.get(p) != now.get(p))


def has_baseline(holder=None) -> bool:
    return getattr(sys if holder is None else holder, _FILES_ATTR, None) is not None


def is_small(files) -> bool:
    """True when `files` is known, not empty and all of it is in SMALL_FILES."""
    return bool(files) and set(files) <= SMALL_FILES.keys()


def due(files, holder=None) -> None:
    """The changed files of a part drop that is due; kept until one run takes them, with those of a run that stopped."""
    box = sys if holder is None else holder
    setattr(box, _DUE_ATTR, getattr(box, _DUE_ATTR, frozenset()) | frozenset(files))


def take_due(holder=None) -> frozenset[str]:
    return vars(sys if holder is None else holder).pop(_DUE_ATTR, frozenset())


def app_clears_due(holder=None) -> None:
    """app.py's own caches (CLEARED_IN_APP) are to be cleared. They are defined after Streamlit calls where a second
    click can stop the run, so this stays until a run has cleared them."""
    setattr(sys if holder is None else holder, _APP_DUE_ATTR, True)


def run_app_clears(caches, holder=None) -> bool:
    """Clear them when due; True when it did. The mark goes only after the last one."""
    box = vars(sys if holder is None else holder)
    if not box.get(_APP_DUE_ATTR):
        return False
    for cached in caches:
        cached.clear()
    box.pop(_APP_DUE_ATTR, None)
    return True


def _published() -> tuple[str | None, str | None]:
    """The revisions on this machine's disk of the two published files no key names: NSE's closes and the long file."""
    from src.core.config import DATA_DIR
    from src.loaders import nse_long, nse_prices

    return (nse_prices._held_revision(Path(DATA_DIR) / nse_prices.CLOSES_CACHE_NAME),
            nse_long._held_revision(Path(DATA_DIR) / nse_long.held_closes()))


def _ask_published() -> None:
    """Bring both to the revision published now, as the first build after a full drop would."""
    from src.core.config import DATA_DIR, NSE_LONG_BASE_URL
    from src.loaders import nse_long, nse_prices, price_history

    nse_prices.closes_path()
    if not (price_history.on() and nse_long._fetch(price_history.CLOSE_FILE, NSE_LONG_BASE_URL, Path(DATA_DIR))):
        nse_long._fetch(nse_long.CLOSE_FILE, NSE_LONG_BASE_URL, Path(DATA_DIR))


def renew_published() -> None:
    """Before a full drop: bring the published files to the revisions its first build would read, for note_full_drop.

    Without it the note held the copies from before the drop, and the first build then fetched newer ones: the next
    small pull found them changed and dropped everything (live, 28 Dec 2026 12:59 UTC). Never raises: the pages then
    ask by themselves, and at worst the next part drop is refused."""
    try:
        from src.loaders import nse_prices

        nse_prices._CLOSES_CHECKED.clear()
        _ask_published_in_time()
    except Exception as exc:  # noqa: BLE001
        from src.core.logger import logger

        logger.warning("Published NSE files not asked for before the drop (%s).", type(exc).__name__)


def _ask_published_in_time(seconds: float | None = None) -> bool:
    """_ask_published, waited for at most ASK_WAIT_S: the drop waits on it, and other readers get the old caches
    meanwhile (its own timeouts reach 30 s a question and 60 s a file). False when it failed or is not done; it then
    goes on in the background, and what it brings later differs from the note, so the next part drop is refused."""
    done = []

    def ask() -> None:
        try:
            _ask_published()
            done.append(True)
        except Exception as exc:  # noqa: BLE001 -- the caller drops everything or keeps the older note
            from src.core.logger import logger

            logger.warning("Published NSE files not asked for (%s).", type(exc).__name__)

    asking = threading.Thread(target=ask, name="ask-published", daemon=True)
    asking.start()
    asking.join(ASK_WAIT_S if seconds is None else seconds)
    return bool(done)


def note_full_drop(holder=None) -> None:
    """Keep the published files' revisions on disk now: all built from here on read these or later ones."""
    box = sys if holder is None else holder
    try:
        setattr(box, _PUBLISHED_ATTR, _published())
    except Exception:  # noqa: BLE001 -- unknown: the next part drop is refused
        setattr(box, _PUBLISHED_ATTR, None)


def refused(holder=None) -> str | None:
    """Why a part drop will not do now, or None. Asks for the newest app pack and published files, as a pull does."""
    box = sys if holder is None else holder
    try:
        from src.loaders import app_pack, nse_prices

        nse_prices._CLOSES_CHECKED.clear()        # first: a full drop after a refusal must ask for the closes as well
        if os.environ.get(app_pack.OFF_ENV) != "1":
            app_pack.ask_again()
            app_pack.refresh()
        replaced = app_pack.replaced_files()
        if replaced and not is_small(replaced):
            return "the new app pack changes " + ", ".join(sorted(replaced - SMALL_FILES.keys())[:5])
        noted = getattr(box, _PUBLISHED_ATTR, None)
        if noted is not None and None not in noted:        # unknown: nothing to compare, so nothing is asked
            if not _ask_published_in_time():
                return "the published NSE files did not answer"
            if _published() == noted:
                return None
        return "a published NSE file is not known to be the one the figures were built from"
    except Exception as exc:  # noqa: BLE001 -- in doubt, everything goes
        return f"check failed ({type(exc).__name__})"


def pack_files() -> frozenset[str]:
    from src.loaders import app_pack

    return app_pack.replaced_files()


def _clear(name: str):
    path, function = name.split(":")

    def clear() -> None:
        # A module not loaded has filled no cache since the last full drop, which re-imports every module.
        module = sys.modules.get(path.removesuffix(".py").replace("/", "."))
        if module is not None:
            getattr(module, function).clear()

    clear.__qualname__ = name
    return clear


def part_clears(files) -> list:
    """The clears of a part drop for these changed files, for src.core.memory.drop_caches_for_new_revision."""
    readers = {name for f in files for name in SMALL_FILES[f]}
    return [_clear(name) for name in (*CLEARED, *sorted(readers))]
