"""NSE Momentum Dashboard -- production entry point.

Resolves the reader's settings, loads prices through the cached pipeline,
serves the precomputed ranking when its contract matches (computing it
otherwise), and routes the pages through st.navigation.
"""

import concurrent.futures
import hashlib
import json
import time as _time

_RUN_T0 = _time.perf_counter()  # S220: this rerun's start, for the Backtest stage timings
import warnings

import pandas as pd
import streamlit as st

# Suppress runtime noise
warnings.filterwarnings("ignore", category=RuntimeWarning, module="numpy")
warnings.filterwarnings("ignore", message=".*replace.*st\\.components\\.v1\\.html.*")
warnings.filterwarnings("ignore", message=".*st\\.components\\.v1\\.html.*")

# Before any other app import: load the current src/ and r2/ code if a pull
# changed it since this process imported it (src/core/code_reload.py).
#
# Streamlit Cloud can keep an already-imported code_reload module alive while
# pulling a newer app.py. Keep this bootstrap compatible with both versions so
# a mixed deployment can never fail merely because app_import_guard was added
# in a later commit. If the old module is still resident, reload it first;
# if even that is unavailable, use its existing lock for the import window.
import importlib
import sys
import threading
from contextlib import contextmanager

# The lock of the import window below, one for the life of the process (code_reload keeps it on `sys` under this name).
# These first imports stand under it too: on 1 Jan 2027, 14:18 UTC, one visitor's run stood here while another's dropped
# src/ for a pull, and its reader saw `KeyError: 'src.core.memory'` (S427).
_import_lock = vars(sys).setdefault("_paresh_app_import_lock", threading.RLock())

with _import_lock:
    from src.core import code_reload as _code_reload
    from src.core import memory as _memory

    # Nothing above the module drop below may import a NAME from src/: on a pull
    # the module still loaded is the old one, and a name added since is missing.
    # 16-17 Nov 2026: `from src.core.memory import fix_mmap_threshold` here took
    # every page down with an ImportError from the pull of #545 until a reboot.
    if not hasattr(_memory, "fix_mmap_threshold"):
        _memory = importlib.reload(_memory)
    release_freed_memory = _memory.release_freed_memory

    # pyarrow on malloc, not mimalloc: ~85 MB lower peaks with 4 readers (TODO S64).
    _memory.use_system_arrow_pool()
    getattr(_memory, "fix_mmap_threshold", lambda: False)()

    if not hasattr(_code_reload, "app_import_guard"):
        _code_reload = importlib.reload(_code_reload)

    app_import_guard = getattr(_code_reload, "app_import_guard", None)
    if app_import_guard is None:
        _legacy_lock = getattr(_code_reload, "_LOCK", None)
        if _legacy_lock is None:
            _legacy_lock = threading.RLock()

        @contextmanager
        def app_import_guard():
            with _legacy_lock:
                yield

    mark_loaded = _code_reload.mark_loaded
    reload_if_changed = _code_reload.reload_if_changed
    # Streamlit's own eviction of src/ and r2/ waits for the import window below
    # (code_reload.guard_streamlit_evictions; 26 Nov 2026: KeyError: 'src' on a pull).
    getattr(_code_reload, "guard_streamlit_evictions", lambda: False)()

# The drop a run has seen is due (S303 F14, 16 Dec 2026): set on `sys` the moment a pull or the memory guard is
# seen, taken once the imports and st.set_page_config are done. A run stopped in between (a second click's rerun
# request raises Streamlit's RerunException at st.set_page_config, a BaseException) or failed there lost the drop
# for good: the stopped run had re-imported the code and marked the revision seen, so no later run cleared, and the old
# caches (the R2 price pointer among them) stayed up to their hour. 16 Dec 13:45 UTC: ca3b096 re-imported the code,
# no drop was recorded, and the shared prices answered warm.
_DROP_DUE = "_umiya_cache_drop_due"


def _new_revision_pulled() -> bool:
    """True on the first run after Streamlit Cloud pulled a new commit into this process.

    Written to survive a mixed deployment: on the pull that first brings this
    code, the src.core.memory still loaded is the old one, without
    revision_changed, so it is reloaded first; any failure reads as "no".
    """
    try:
        from src.core import build_info as _bi
        from src.core import memory as _mem

        if not hasattr(_mem, "revision_changed"):
            _mem = importlib.reload(_mem)
        return bool(_mem.revision_changed(_bi.deployed_revision()))
    except Exception:  # noqa: BLE001 - never let the check take a page down
        return False


def _small_pull(pulled: bool) -> bool:
    """True when every file this pull changed is one the price frames do not read (S314, src/core/cache_scope.py).

    Also takes the first run's baseline. Any failure reads as "no": everything is then dropped, as before."""
    try:
        from src.core import cache_scope as _scope

        if not (pulled or not _scope.has_baseline()):
            return False
        if not pulled:
            _scope.files_changed()
            _scope.note_full_drop()
            return False
        changed = _scope.files_changed()
        if not _scope.is_small(changed):
            return False
        _scope.due(changed)
        return True
    except Exception:  # noqa: BLE001 - never let the check take a page down
        return False


def _empty_src() -> None:
    """code_reload.drop: src/ and r2/ out of sys.modules, when no other run is halfway through loading one of them (S427). A pull that first brings
    `drop` finds the old module loaded, without it: then the plain way."""
    drop = getattr(_code_reload, "drop", None)
    if drop is not None:
        return drop()
    for name in [n for n in list(sys.modules) if n in ("src", "r2") or n.startswith(("src.", "r2."))]:
        sys.modules.pop(name, None)


_TRIED = "_import_tries"


@contextmanager
def _import_window():
    """The reload and the imports under one lock. A run that finds the checkout half written is started again (S427).

    A pull writes its files one by one, app.py before src/, and a visitor may come in between: on 1 Jan 2027, 14:18 UTC,
    `cannot import name 'new_look'`, on the screen until that reader loaded the page again. Three times, a second apart;
    a fault that is still there then is a real one and shows as it always did."""
    try:
        with app_import_guard():
            yield
    except (ImportError, KeyError, AttributeError, NameError, SyntaxError):
        tried = st.session_state.get(_TRIED, 0)
        if tried >= 3:
            raise
        st.session_state[_TRIED] = tried + 1
        with _import_lock:          # what was imported so far may be of the old code: all of it again
            _empty_src()
        _time.sleep(1)
        getattr(_code_reload, "start_again", st.rerun)()        # on the page asked for; st.rerun() here would open the Dashboard
    st.session_state.pop(_TRIED, None)


with _import_window():
    # A pull into this running process must not stack a second copy of every
    # cache (owner's log, 15 Nov 2026: 57 pulls and 2 restarts, resident memory
    # after each pull rising to ~2,450 MB; restricted for memory at 11:24 UTC).
    # On a new revision every src/ and r2/ module is dropped, so their memos go
    # with them, and the caches are cleared once the imports below are done.
    _revision_pulled = _new_revision_pulled()
    _part_pull = _small_pull(_revision_pulled)
    # The same clear when memory passes the guard between pulls (16 Nov 2026:
    # 185 -> 1,594 MB in 24 h with no pull; src/core/memory.GUARD_MB).
    _memory_guard = False
    if not _revision_pulled:
        try:
            from src.core import memory as _mem_guard

            _memory_guard = bool(getattr(_mem_guard, "over_guard", lambda: False)())
        except Exception:  # noqa: BLE001
            _memory_guard = False
    if _revision_pulled or _memory_guard:
        # The guard drops all, also when a part drop was still due: the modules go below, and that drop skips those.
        if _revision_pulled or getattr(sys, _DROP_DUE, None) in (None, "DROP_PART"):
            # A part drop never replaces a full one still due from a run that was stopped.
            if _part_pull and getattr(sys, _DROP_DUE, None) in (None, "DROP_PART"):
                setattr(sys, _DROP_DUE, "DROP_PART")
            else:
                setattr(sys, _DROP_DUE, "DROP_REVISION" if _revision_pulled else "DROP_GUARD")
        try:
            from src.core import memory as _mem_old

            if hasattr(_mem_old, "clear_module_memos"):
                if _part_pull:              # the modules stay, and so does the memo whose key names all it reads (S314)
                    from src.core.cache_scope import KEPT_MEMOS as _kept_memos

                    _mem_old.clear_module_memos(sys.modules, keep=_kept_memos)
                else:
                    _mem_old.clear_module_memos(sys.modules)
        except Exception:  # noqa: BLE001 -- the memos stay (memory, not numbers); the log says why (S264 C01-008)
            # The project's logger by name: the src modules are being dropped in this window.
            import logging
            logging.getLogger("nse_momentum").warning("Module memos not cleared", exc_info=True)
        # A pull of small data files changed no code, so the modules stay (S314); their memos went above.
        if not _part_pull:
            _empty_src()
    _code_reloaded = reload_if_changed()
    
    # Core & Loaders
    from src.core import startup_metrics as metrics
    from src.core.config import (
        DEFAULT_LOOKBACK_WEIGHTS,
        DATA_DIR,
        MCAP_PR_FILE,
        REPO_MCAP_FILE,
        REPO_ATH_FILE,
    )
    from src.core.logger import logger
    from src.core.market_time import ist_today
    from src.core import memory as _mem_reason
    from src.core import new_look

    from src.engine import pipeline
    from src.engine.corporate_actions import adjust_ohlc, load_events
    from src.loaders.indices_loader import fetch_indices_data
    from src.loaders import extra_universe_loader as extra_loader
    from src.engine.extra_universe import (
        SYSTEM_750, SYSTEM_1000, SYSTEM_COMBINED, SYSTEM_INCEPTION, SYSTEM_NAMES, SYSTEM_NANO,
    )
    from src.core.universe_reconciliation import reconcile_symbols
    from src.engine.momentum import MIN_OBSERVATIONS, too_new_to_rank
    from src.loaders.mcap_loader import fetch_market_caps
    from src.loaders.price_loader import (
        fetch_benchmark_history,
        get_market_regime,
        TOTAL_MARKET_REGIME,
        warm_regime,
    )
    from src.loaders.tv_loader import load_tv_classification
    from src.loaders.screener_cache import fetch_screener_store as _fetch_screener_store
    # Imported HERE, on the script thread, before load_all_data's thread pool.
    # The pool's ranking download imported src.storage.reader lazily while
    # the script thread imported it through r2_streamlit, and Python's import
    # lock raised _DeadlockError on the race: every cold start logged "R2
    # rankings unavailable (_DeadlockError ...)" and fell back to the release
    # file. Already in sys.modules, the lazy imports below are lookups.
    from src.storage import reader as _r2_reader  # noqa: F401
    from src.loaders import ranking_store as _ranking_store  # noqa: F401
    from r2.consumers import r2_streamlit as _r2_streamlit  # noqa: F401

    # UI Design System, Components & Views
    from src.ui.ema_utils import count_above_ema
    from src.ui.components import (
        render_header_kpi_bar,
    )
    from src.ui import page_kit as kit
    from src.ui.page_kit import editorial_style as _editorial_style
    from src.ui.page_kit import safe_json       # S138: the hidden metrics div
    from src.ui import host_history, risk_settings, system_param, watchlist_store
    from src.ui.theme import inject_custom_css
    from src.ui.widget_state import resolve
    from src.ui.views.backtest_view import render_backtest_view
    from src.ui.views.market_view import render_market_view
    from src.ui.views.config_view import DEFAULT_INDICES, owner_mode, render_config_view
    from src.ui.views.data_view import render_data_view
    from src.ui.views.guide_view import render_guide_view
    from src.ui.views.indices_view import render_indices_view
    from src.ui.views.portfolio_view import render_portfolio_view
    from src.ui.views.actions_view import render_actions_view
    from src.ui.views.actions_page import record_start_line
    from src.ui.views.dashboard_home_view import render_home_view
    from src.ui.views.ranking_view import not_ranked_reason, render_ranking_view, system_note
    from src.ui.views.sector_view import render_sector_view
    from src.ui.views.watchlist_view import render_watchlist_view
    
    # Page Config: 100% Widescreen, Sidebar Collapsed
    st.set_page_config(
        page_title="Paresh Patel",
        page_icon="📈",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    
    # Through the code_reload loaded NOW: a reload above drops code_reload too, and the
    # name bound at the top would record into the dropped copy (S264 C01-015). Imported
    # here, not looked up, so the live copy exists even if no import above re-imported it.
    mark_loaded = importlib.import_module("src.core.code_reload").mark_loaded
    mark_loaded()  # the baseline reload_if_changed() compares against next run
metrics.mark_code_current()  # loaded_revision: the src/ now running is disk's


def _record_drop(kind: str, why: str | None = None) -> None:
    """The drop's reason (src.core.memory's DROP_* name) and time for the telemetry (S304); never fails a page."""
    try:
        _mem_reason.record_cache_drop(getattr(_mem_reason, kind), why=why)
    except Exception:  # noqa: BLE001
        logger.warning("Cache drop not recorded (%s).", kind)


# Taken here, after this run's last yield point (st.set_page_config above), in one atomic pop: exactly one run
# drops, the one that saw the pull or, if that one did not get this far, the next.
_drop_due = vars(sys).pop(_DROP_DUE, None)
_why_all = None         # why a pull of small files drops everything after all (S314)
_part_dropped = False   # the prices were kept; app.py's own caches that must go are cleared where they are defined
if _drop_due:
    from src.core import cache_scope as _cache_scope  # noqa: E402
    from src.core.memory import drop_caches_for_new_revision as _drop_caches  # noqa: E402

    if _drop_due == "DROP_PART":
        _why_all = _cache_scope.refused()
        if _why_all is None:
            _cache_scope.app_clears_due()
            _freed = _drop_caches(_cache_scope.part_clears(
                _cache_scope.take_due() | _cache_scope.pack_files()))
            _part_dropped = not _freed["errors"]
            _why_all = ", ".join(_freed["errors"]) or None
        if _why_all:
            logger.info("Small-file pull: all caches dropped, %s.", _why_all)
            _drop_due = "DROP_REVISION"
    if not _part_dropped:
        _cache_scope.renew_published()
        _freed = _drop_caches([st.cache_data.clear, st.cache_resource.clear])
        _cache_scope.note_full_drop()
    _record_drop(_drop_due, _why_all)
    logger.info("%s, resident %s -> %s MB%s%s",
                {"DROP_REVISION": "New revision pulled: modules re-imported and caches dropped",
                 "DROP_PART": "New revision pulled, small data files only: prices and their figures kept, other caches dropped",
                 }.get(_drop_due, "Memory guard: modules re-imported and caches dropped"),
                _freed["before_mb"], _freed["after_mb"],
                f" (errors: {_freed['errors']})" if _freed["errors"] else "",
                "" if (_revision_pulled or _memory_guard) else " (due from an earlier run that did not finish)")

# S303 F2: a new app pack since the last run. The cached loaders still hold the previous pack's files (the
# sector labels for a day), so both caches go, as on a revision pull: cache_resource holds the R2 price pointer
# (screener_cache._current_pin, kept an hour), so the new night's prices are read at once, not up to an hour late.
try:
    from os import environ as _environ

    from src.loaders import app_pack as _app_pack_state

    # A pack switch that is due happens here, before this run's loaders read. After a pull the module is imported
    # afresh (its check time reset) while the held pack survives, so the switch used to happen at the run's first
    # read and the next run dropped every cache a second time (15 Dec 2026: the first visitor after the night's
    # commit waited 25.7 s, then 17.3 s). Now a pull's drop above covers it; between pulls it is dropped here.
    if _environ.get(_app_pack_state.OFF_ENV) != "1":
        _app_pack_state.refresh()
    _pack_files = _app_pack_state.replaced_files()
    if _app_pack_state.take_replaced() and not _drop_due:
        from src.core import cache_scope as _cache_scope
        from src.core.memory import drop_caches_for_new_revision as _drop_pack_caches

        if _cache_scope.is_small(_pack_files) and _cache_scope.refused() is None:     # S314
            _cache_scope.app_clears_due()
            _pack_freed = _drop_pack_caches(_cache_scope.part_clears(_pack_files | _app_pack_state.replaced_files()))
            _part_dropped = not _pack_freed["errors"]
        if not _part_dropped:
            _cache_scope.renew_published()
            _pack_freed = _drop_pack_caches([st.cache_data.clear, st.cache_resource.clear])
            _cache_scope.note_full_drop()
        _record_drop("DROP_PACK")
        logger.info("New app pack: %s, resident %s -> %s MB%s",
                    "prices and their figures kept, other caches dropped" if _part_dropped else "caches dropped", _pack_freed["before_mb"],
                    _pack_freed["after_mb"], f" (errors: {_pack_freed['errors']})" if _pack_freed["errors"] else "")
except Exception as _exc:  # noqa: BLE001 -- the caches then expire on their own TTL, as before
    logger.warning("Could not check for a new app pack (%s).", type(_exc).__name__)

if _code_reloaded:
    logger.info("Reloaded app code changed on disk: %s", ", ".join(_code_reloaded))

# The new look (S388): None unless the switch, this visitor and this page all say so. A new page brings its own CSS.
_look = new_look.begin(owner_mode)
_say_error = _look.failed if _look else st.error

# Inject Pure Paper White Design System
if not _look:
    inject_custom_css()
# Editorial type on every page (owner, 7 Nov: prototype seen, "continue").
if not _look:
    _editorial_style()

# Seed freshness dates from committed repo files so the ribbon always has
# something to show even before the loaders run (or on warm-cache reruns
# where cached loader bodies don't re-execute and can't re-note the facts).
# The loaders overwrite these with live dates when they run cold. The newest AsOf, as the loaders and
# Production QA read it (S303 F3), not the first row's.
try:
    import os as _os
    from src.loaders.app_pack import resolve as _pack

    _snap = pd.read_csv(_pack(REPO_MCAP_FILE)) if _os.path.exists(REPO_MCAP_FILE) else None
    if _snap is not None and "AsOf" in _snap.columns and len(_snap):
        _d = max((str(v).strip() for v in _snap["AsOf"].dropna()), default="")
        if _d and "mcap_as_of" not in metrics.snapshot().get("facts", {}):
            metrics.note("mcap_as_of", _d)
            metrics.note("mcap_path", "repo_snapshot")
    _ath = pd.read_csv(_pack(REPO_ATH_FILE)) if _os.path.exists(REPO_ATH_FILE) else None
    if _ath is not None and "AsOf" in _ath.columns and len(_ath):
        _d = max((str(v).strip() for v in _ath["AsOf"].dropna()), default="")
        if _d and "ath_as_of" not in metrics.snapshot().get("facts", {}):
            metrics.note("ath_as_of", _d)
            metrics.note("ath_path", "repo_snapshot")
except Exception as _exc:
    logger.warning("Could not seed freshness dates from repo snapshots (%s).", type(_exc).__name__)


# ── State Initialization ─────────────────────────────────────────────────────
if "cfg_indices" not in st.session_state:
    st.session_state["cfg_indices"] = ["NIFTY TOTAL MARKET"]
# Every cfg_* setting is read through one resolver: the widget's own value
# while it exists, then a mirror key that Streamlit's widget-state garbage
# collection cannot evict, then the documented default. Seeding session state
# from here is what these lines used to do, and it could not survive a run that
# does not draw the weight sliders (then another section of the Configuration
# tab's left-nav; now any other page) -- that run evicted the weight keys, and
# the absence guard then "restored" the DEFAULTS over a reader's own settings,
# silently, on the next run. See src/ui/widget_state.py.
selected_indices = st.session_state["cfg_indices"]
raw_w = [
    resolve(f"cfg_w{i}", float(default), lo=0.0, hi=1.0)
    for i, default in enumerate(DEFAULT_LOOKBACK_WEIGHTS, start=1)
]
total_w = sum(raw_w)
if total_w <= 0:
    # Every weight at zero is not a configuration, it is a broken one -- and the
    # old fallback quietly ranked the whole universe on EQUAL weights while the
    # Configuration tab still described 10/30/30/20/10. That is a different
    # strategy presented under the configured one's name. Rank on the documented
    # defaults and say so, rather than shipping a silent methodology swap.
    raw_w = list(DEFAULT_LOOKBACK_WEIGHTS)
    total_w = sum(raw_w)
    st.warning(
        "All five momentum lookback weights were zero, which cannot rank "
        "anything. Ranking is using the defaults "
        f"({' · '.join(f'{w:.0%}' for w in DEFAULT_LOOKBACK_WEIGHTS)}). "
        "Set them in **Configuration → Momentum score**."
    )
weights = tuple(w / total_w for w in raw_w)
# What the engine is handed, observable from outside: the Configuration panel
# can describe one vector while a session-state fault hands the engine another.
metrics.note("ranking_weights", [round(w, 6) for w in weights])

# The Configuration tab's own table of defaults and ranges (risk_settings.RISK).
sector_cap = risk_settings.risk("cfg_sc") / 100.0
stock_cap = risk_settings.risk("cfg_stc") / 100.0
# The liquidity floor, ₹ Cr of 20-day average traded value; 0 when off.
liquidity_floor_cr = float(risk_settings.risk("cfg_lfv")) if risk_settings.risk("cfg_lf") else 0.0


# ── Cached Data Pipeline ─────────────────────────────────────────────────────
# The engine's memo key AND the precomputed table's validity contract are the
# same fingerprint, so it lives in src/engine/pipeline beside the arithmetic it
# describes -- the nightly job stamps the artifact with it and production
# re-checks it before trusting a single row.
_price_hash = pipeline.price_fingerprint
_symbols_hash = pipeline.symbols_fingerprint


@st.cache_data(show_spinner=False, ttl=3600)
def load_mcaps_cached(sym_key: str, _symbols: list[str]) -> pd.Series:
    metrics.incr("memo_miss_market_caps")
    return fetch_market_caps(list(_symbols), force_refresh=False)


def _shared(frame):
    """A per-rerun view of a frame held by st.cache_resource.

    st.cache_data pickles its value and unpickles a fresh copy on EVERY hit:
    for the price frames that was ~130 MB allocated and ~2 s of CPU on every
    rerun of every session, measured with memray on 2026-10-08, and it is what
    took the process over Streamlit Cloud's memory limit with a few readers
    at once. st.cache_resource hands out the one stored object instead, so
    each rerun gets a shallow copy: free, and under pandas 3 copy-on-write any
    write to it copies the touched block and never reaches the shared frame
    (raw numpy writes raise instead). tests/test_shared_price_cache.py.
    """
    return None if frame is None else frame.copy(deep=False)


@st.cache_resource(show_spinner=False, ttl=3600, max_entries=4)
def _adjusted_frames_shared(
    price_hash: str, events_key: str, _frames: dict, _events: list
) -> tuple[dict, list, str]:
    """Neutralise flagged splits and demergers before the engine reads a price.

    run_backtest has done this since the guard was written; the SCREENER never
    did. The two therefore disagreed about the same stock: the Backtest tab
    priced ABFRL's 1:3 split as the non-event it was, while the ranking on the
    front page scored it through a phantom -67% session and buried it.

    Measured against the published snapshot on 2026-09-15, eight of the 750
    names carried such a session inside a live lookback -- PGIL, HEG,
    INDIAGLYCO and TDPOWERSYS inside ALL FIVE of them, so 100% of each score
    was drawn across a crash that never happened. Every one of the fourteen
    logged events was still sitting in the prices, none had been restated away.

    Cached on the price hash AND the event log: the adjustment is a handful of
    column multiplies, but it must not re-run on every slider tick -- and a
    log that gains an event over unchanged prices must not be served the old
    adjustment for up to an hour.

    Also returns the whole-history price_fingerprint of the adjusted adj_close
    (owner decision 3B), computed here once per frame instead of on every
    rerun (S208).
    """
    metrics.incr("memo_miss_corporate_actions")
    return _adjusted_frames(_frames, _events)


def _adjusted_frames(_frames: dict, _events: list) -> tuple[dict, list, str]:
    """_adjusted_frames_shared's work, uncached."""
    adjusted, applied = adjust_ohlc(_frames, _events)
    metrics.note("corporate_actions_applied", len(applied))
    if applied:
        logger.info(
            "Neutralised %d flagged corporate action(s) before ranking: %s",
            len(applied),
            ", ".join(sorted({str(e.get("symbol")) for e in applied})),
        )
    return adjusted, applied, _price_hash(adjusted.get("adj_close"))


@st.cache_resource(show_spinner=False, ttl=3600, max_entries=3)
def _own_choice_shared(kind: str, key: str, _build):
    """The price frames for a reader's own "Indices to rank" (Configuration), kept apart from the systems' (S310 P5).

    The shared caches below hold four entries, one per system. A reader who picked other indices added a fifth key and
    pushed a system's frames out for every reader, whose next visit rebuilt them (6.9 s live, S304; audit U11-08). Such
    a choice is held here instead: the three kinds of one choice at a time ("prices", "adjusted", "deep"), so a second
    reader's own choice replaces the first's and never a system's. Not kept on disk."""
    return _build()


@st.cache_resource(show_spinner=False, ttl=3600, max_entries=4)
def _adjusted_deep_shared(
    deep_hash: str, events_key: str, _deep: pd.DataFrame, _events: list
) -> tuple[pd.DataFrame | None, int, str]:
    """The deep history (Screener's whole store) through the same corporate-action pass (S264 C01-005).

    The Portfolio's periods, drawdown and risk and the Dashboard's book risk read these closes
    directly. Before this they skipped the pass the ranking gets, so a split Screener had not yet
    restated would have read there as a real loss. run_backtest runs the pass again on what it is
    given; that does nothing a second time, since a neutralised step is no longer in the prices.

    Kept apart from _adjusted_frames_shared so the events applied to the ranking's frames, which
    key the ranking cache, stay what they were. Returns (None, 0, deep_hash) when nothing applies,
    so the caller keeps its own frame and fingerprint.
    """
    return _adjusted_deep(deep_hash, _deep, _events)


def _adjusted_deep(deep_hash: str, _deep: pd.DataFrame, _events: list) -> tuple[pd.DataFrame | None, int, str]:
    """_adjusted_deep_shared's work, uncached."""
    adjusted, applied = adjust_ohlc({"close": _deep}, _events)
    if not applied:
        return None, 0, deep_hash
    out = adjusted["close"]
    return out, len(applied), _price_hash(out)


def _adjust_for_corporate_actions(
    price_hash: str, events_key: str, _frames: dict, _events: list, own_choice: bool = False
) -> tuple[dict, list, str]:
    """_adjusted_frames_shared, as private copies for this rerun, and the
    adjusted adj_close's fingerprint. `own_choice`: a reader's own indices (_own_choice_shared)."""
    if own_choice:
        adjusted, applied, fingerprint = _own_choice_shared(
            "adjusted", f"{price_hash}|{events_key}", lambda: _adjusted_frames(_frames, _events))
    else:
        adjusted, applied, fingerprint = _adjusted_frames_shared(price_hash, events_key, _frames, _events)
    return ({k: _shared(v) for k, v in adjusted.items()},
            [dict(e) for e in applied], fingerprint)


# Ten minutes, not an hour, and the reason is NEGATIVE caching.
#
# @st.cache_data stores a failure as readily as a success. The container that
# started at 03:27 UTC on 2026-09-16 asked for an artifact the nightly job had
# not published yet, got a 404, and cached it -- so when the artifact landed
# twenty minutes later the app went on skipping it for the rest of the hour and
# rebuilt the engine on every cold start in between. The probe recorded exactly
# that: ranking_snapshot=http_404 against a file that by then downloaded fine.
#
# The asymmetry decides the number. Re-fetching costs 200 KB and ~0.04s on a
# file that changes once a day; NOT re-fetching costs a full engine build and
# leaves the artifact ignored for up to an hour after it appears.
_RANKING_SNAPSHOT_TTL_S = 600


@st.cache_data(show_spinner=False, ttl=_RANKING_SNAPSHOT_TTL_S)
def _fetch_ranking_snapshot(system: str = SYSTEM_750) -> tuple:
    """Download the published ranking. Validated separately, and later.

    Split from the check on purpose. The contract cannot be evaluated until the
    price frame is loaded and fingerprinted, but the DOWNLOAD depends on none of
    that -- so it is submitted to the same pool that already overlaps market
    caps and the regime fetch, and by the time there is something to check
    against, the bytes have arrived. A hit then costs nothing on the critical
    path, and a miss costs one request nobody waited for.
    """
    from src.loaders import ranking_store

    return ranking_store.fetch_snapshot(system=system)


@st.cache_data(show_spinner=False, ttl=_RANKING_SNAPSHOT_TTL_S)
def _validate_precomputed_contract(
    published_json: str, expected_json: str
) -> tuple[bool, str]:
    """Memoise the pure contract comparison across Streamlit reruns.

    The published contract and the expected contract are the complete inputs
    to this decision. The parquet itself remains the separately cached value;
    this cache only prevents repeating the same validation work and log noise
    when Streamlit reruns the script without changing any ranking input.
    """
    from src.loaders import ranking_store

    metrics.incr("memo_miss_ranking_contract_validation")
    published = json.loads(published_json)
    expected = json.loads(expected_json)
    return ranking_store.matches(published, expected)


_RANKED_SESSION_HASHES: dict[str, str | None] = {}


def _ranked_session_hash(adj_close: pd.DataFrame, frame_hash: str) -> str | None:
    """pipeline.ranked_session_fingerprint, once per frame: Streamlit reruns the ranking stage on
    every interaction, and the frame's own fingerprint already names the frame (S208)."""
    if frame_hash not in _RANKED_SESSION_HASHES:
        if len(_RANKED_SESSION_HASHES) >= 8:
            _RANKED_SESSION_HASHES.clear()
        _RANKED_SESSION_HASHES[frame_hash] = pipeline.ranked_session_fingerprint(adj_close)
    return _RANKED_SESSION_HASHES[frame_hash]


def _precomputed_ranking(
    fetched: tuple,
    price_hash: str,
    sym_key: str,
    weights: tuple[float, ...],
    universe: list[str],
    applied_actions: list | None,
    *,
    # Required, as in ranking_store.ranking_terms: a term left at a default here is the drift that
    # rejects every valid table (S264 T01-020).
    price_source: str | None,
    price_as_of: str | None,
    too_new=None,
    ranked_price_hash=None,
) -> pd.DataFrame | None:
    """The nightly job's ranking, but only if it describes exactly this state.

    Thirty of the eighty-nine seconds of a cold start were spent deriving a
    table that is a pure function of inputs this job already had. It ranks the
    same frame it publishes, and stamps the answer with a contract naming every
    input. Production re-checks all of them.

    A miss is normal and cheap: different weights, a universe change, a price
    frame that has moved on since the job ran, or no asset at all. Each returns
    None and the engine runs exactly as it did before. The one outcome worth
    preventing is a HIT that should have been a miss -- a ranking served fast
    against a configuration it does not describe -- which is why every field is
    compared and nothing is inferred.
    """
    from src.loaders import ranking_store

    frame, published = fetched
    if frame is None:
        return None

    # PR #262 expanded the stock-page rank path to 6M/3M/2M/1M/Now.
    # Older published artifacts can still have a matching input contract
    # because that output schema was not part of the historical contract.
    # Never serve such a table: fall through to the same canonical engine that
    # produced the artifact in the first place. The next scheduled publication
    # will replace the stale table once it is rebuilt with the new columns.
    required_rank_history = [
        f"Rank (-{months}M)" for months in pipeline.RANK_HISTORY_MONTHS
    ]
    missing_rank_history = [
        column for column in required_rank_history if column not in frame.columns
    ]
    if missing_rank_history:
        logger.info(
            "Precomputed ranking rejected (missing rank history columns): %s",
            ", ".join(missing_rank_history),
        )
        metrics.note("ranking_precompute", "miss_missing_rank_history_columns")
        return None

    expected = ranking_store.ranking_terms(
        price_fingerprint=price_hash,
        price_source=price_source,
        # The session the engine would STOP on, which the fingerprint cannot
        # see. It hashes the last row, the shape and the last date; the ranked
        # session is chosen by walking BACK from there over coverage. Two
        # frames can therefore fingerprint identically -- same shape, same
        # final row, right down to its NaNs -- while an earlier session is
        # thin in one and healed in the other, and rank a different day.
        # Verified: publisher 2026-09-09, reader 2026-09-10, one fingerprint.
        # Without this the reader accepts a table for a session it would not
        # have ranked, and every other contract term still matches.
        price_as_of=price_as_of,
        symbols_fingerprint=sym_key,
        weights=weights,
        universe=universe,
        # The price fingerprint is blind to these: an adjustment rewrites
        # history BEFORE its own date and leaves the last row alone. See
        # ranking_store.actions_digest.
        applied_actions=applied_actions,
    )
    published_contract_json = json.dumps(
        published or {}, sort_keys=True, separators=(",", ":")
    )
    expected_contract_json = json.dumps(
        expected, sort_keys=True, separators=(",", ":")
    )
    ok, reason = _validate_precomputed_contract(
        published_contract_json, expected_contract_json
    )
    ranked_fp, basis = None, "frame"
    if not ok and reason == "price_fingerprint differs" and callable(ranked_price_hash):
        # S265: the frame may only have grown a session it does not rank (NSE's closes published
        # after the nightly job ran). Compare again on the frame the engine ranks, which
        # pipeline.ranked_session_fingerprint gives only when a match is the same answer.
        ranked_fp = ranked_price_hash()
        if ranked_fp and ranked_fp != price_hash:
            ranked_ok, ranked_reason = _validate_precomputed_contract(
                published_contract_json,
                json.dumps({**expected, "price_fingerprint": ranked_fp},
                           sort_keys=True, separators=(",", ":")),
            )
            if ranked_ok:
                ok, basis = True, "ranked_session"
            elif ranked_reason != "price_fingerprint differs":
                reason = ranked_reason  # the ranked frame matched; this term is what differs
    if not ok:
        # Logged, not silent: "the precompute did not hit" and "the precompute
        # does not exist" need very different fixes, and only this line tells
        # them apart from outside the container.
        # Streamlit reruns this on every interaction; production logged the same
        # rejection pair dozens of times a minute. Log a decision once per
        # distinct (reason, published, expected) and keep the metrics per-run.
        log_rejection = metrics.note_if_changed(
            "ranking_precompute_rejection_key",
            f"{reason}|{published_contract_json}|{expected_contract_json}",
        )
        if log_rejection:
            logger.info("Precomputed ranking rejected (%s); computing instead.", reason)
        metrics.note("ranking_precompute", f"miss_{reason.replace(' ', '_')}")
        # Which side moved: the published table's session and price fingerprint beside this frame's, read by
        # Production QA. On 1-2 Dec 2026 the precompute missed for hours after some price writes, and
        # "fingerprint differs" alone could not say whether the table or the app's prices were the older.
        metrics.note("ranking_precompute_published_as_of", str((published or {}).get("price_as_of", "")))
        metrics.note("ranking_precompute_expected_as_of", str(price_as_of or ""))
        # Whole, not cut: the first 12 characters are only the date ("2026-12-01 0"), all
        # that the 2 Dec miss showed of either side (S265).
        metrics.note("ranking_precompute_published_fp", str((published or {}).get("price_fingerprint", "")))
        metrics.note("ranking_precompute_expected_fp", str(price_hash or ""))
        metrics.note("ranking_precompute_ranked_fp", str(ranked_fp or ""))
        metrics.note("ranking_precompute_basis", "")  # a hit's basis must not outlive it
        # A contract miss must still tell us whether the published table
        # actually describes the current universe. Do this for EVERY rejection
        # reason, not only a symbols_fingerprint miss: price_fingerprint and
        # price_as_of can change independently while a 749-row table remains
        # the real underlying problem. DUMMY symbols are excluded by the same
        # canonical rule used by the universe loader.
        if "Symbol" in frame:
            reconciliation = reconcile_symbols(
                expected=universe,
                actual=frame["Symbol"].dropna().tolist(),
                # Called only here, on a rejection: a hit never pays for it.
                too_new=too_new() if callable(too_new) else (too_new or ()),
            )
            if log_rejection:
                logger.info(
                    "Precomputed universe reconciliation: expected=%d published=%d "
                    "missing=%s new_listings=%d (under %d sessions) extra=%s duplicates=%s",
                    reconciliation["expected_count"],
                    reconciliation["published_count"],
                    ",".join(reconciliation["missing"][:20]) or "-",
                    len(reconciliation["new_listings"]),
                    MIN_OBSERVATIONS,
                    ",".join(reconciliation["extra"][:20]) or "-",
                    ",".join(reconciliation["duplicates"][:20]) or "-",
                )
            metrics.note(
                "ranking_precompute_published_symbols",
                reconciliation["published_count"],
            )
            metrics.note(
                "ranking_precompute_expected_symbols",
                reconciliation["expected_count"],
            )
            metrics.note(
                "ranking_precompute_universe_added",
                ",".join(reconciliation["extra"][:20]) or "none",
            )
            metrics.note(
                "ranking_precompute_universe_missing",
                ",".join(reconciliation["missing"][:20]) or "none",
            )
            metrics.note(
                "ranking_precompute_universe_duplicates",
                ",".join(reconciliation["duplicates"][:20]) or "none",
            )
        return None

    metrics.note("ranking_precompute", "hit")
    metrics.note("ranking_precompute_rows", int(len(frame)))
    # "frame": the whole frame matched; "ranked_session": the frame cut to the session it ranks (S265).
    metrics.note("ranking_precompute_basis", basis)
    acceptance_key = "|".join([
        str((published or {}).get("price_as_of", "")),
        str(len(frame)),
        str((published or {}).get("price_fingerprint", "")),
        str((published or {}).get("pipeline_version", "")),
        basis,
    ])
    if metrics.note_if_changed("ranking_precompute_acceptance_key", acceptance_key):
        logger.info(
            "Precomputed ranking accepted: %d rows, as of %s, matched on the %s -- engine skipped.",
            len(frame), str((published or {}).get("price_as_of", "?")),
            "frame cut to its ranked session" if basis == "ranked_session" else "whole frame",
        )
    return frame


def _price_inputs_key() -> str:
    """When the NSE fill's inputs last changed: data/nse_prices and data/reference.

    middle_close and the weekly splice read these committed files, and the
    nightly sync rewrites them under a running process, so the shared price
    frames are keyed on them as well as on the Screener revision. A stat of a
    few dozen files; nothing is read.
    """
    from pathlib import Path

    parts = []
    for folder in ("nse_prices", "reference"):
        root = Path(__file__).resolve().parent / "data" / folder
        try:
            for path in sorted(root.iterdir()):
                st_ = path.stat()
                parts.append(f"{folder}/{path.name}:{st_.st_mtime_ns}:{st_.st_size}")
        except OSError:
            parts.append(f"{folder}:missing")
    return "|".join(parts)


@st.cache_resource(show_spinner=False, ttl=3600, max_entries=4)
def _resolved_prices_shared(store_revision: str, symbols_key: str, inputs_key: str,
                            _store: pd.DataFrame | None, _symbols: list[str]):
    """Shape the store and fill it from NSE, once per revision, universe and NSE files.

    This used to run on every rerun: the shaped store came back as a 35 MB
    cache_data copy and the NSE fill and weekly splice rebuilt ~50 MB more,
    every click, in every session. Shared now; _resolve_price_source hands
    each rerun shallow copies.

    The build is src/loaders/shared_prices.build (it also computes the deep
    history's fingerprint once per data state, S208). A miss here (a cache
    drop, the hour's expiry) asks this machine's disk first, under a key of
    every file the build reads (S304 A); `inputs_key` keys this layer only.
    """
    from src.loaders import shared_prices

    metrics.incr("memo_miss_screener_shape")
    return shared_prices.resolved(store_revision, symbols_key, _store, _symbols)


def _resolve_price_source(symbols, own_choice: bool = False):
    """(frames the engine scores, the deep close history) -- Screener, then NSE.

    `own_choice`: the symbols come from a reader's own "Indices to rank", built in _own_choice_shared so that they
    do not push a system's frames out of _resolved_prices_shared (S310 P5).

    No Yahoo (owner, 2026-10-02). Screener carries no intraday high, so the
    52-week high is measured on closes. A
    store that cannot reach the 12-month lookback is refused, and NSE's own
    closes rank instead; (None, None) when neither can serve.

    The deep history is Screener's whole store for these symbols (about ten
    years): the backtest and the track record want depth, not the ranking's
    400-day fill window.
    """
    import copy

    from r2.consumers import r2_streamlit
    from src.loaders import price_source as _ps

    _ps.preferred()  # reports a stale UMIYA_PRICE_SOURCE setting
    # Memory at each boundary (ported from #417). After #420 the shaping, the
    # NSE fill and the deep history all happen inside _resolved_prices_shared,
    # once per data state, so a warm rerun shows ~0 between these two points.
    metrics.memory_checkpoint("resolve_price_source:before_screener")
    store_result = _fetch_screener_store(r2_streamlit.configuration_key())
    store, store_revision = store_result if store_result is not None else (None, "none")
    metrics.memory_checkpoint("resolve_price_source:after_screener_fetch")
    symbols = list(symbols)
    symbols_key, inputs_key = _symbols_hash(symbols), _price_inputs_key()
    if own_choice:
        from src.loaders import shared_prices

        usable, src, deep, deep_fingerprint = _own_choice_shared(
            "prices", f"{store_revision}|{symbols_key}|{inputs_key}", lambda: shared_prices.build(store, symbols))
    else:
        usable, src, deep, deep_fingerprint = _resolved_prices_shared(
            store_revision, symbols_key, inputs_key, store, symbols,
        )
    metrics.memory_checkpoint("resolve_price_source:after_resolved_prices")
    if not usable and r2_streamlit.enabled():
        raise RuntimeError("Configured immutable Screener dataset is not usable")
    if src is not None:
        src = copy.copy(src)  # the dataclass is rewritten below, never the shared one
        for name in ("adj_close", "close", "high", "low", "volume"):
            setattr(src, name, _shared(getattr(src, name)))
        src.notes = list(src.notes)
        # Everything the shared frames were built from, for the caches downstream (S264 C01-001).
        src.data_state = "|".join([store_revision, symbols_key,
                                   hashlib.md5(inputs_key.encode()).hexdigest()[:12]])
        if src.weekly_fill is not None:
            src.weekly_fill = dict(src.weekly_fill)
    deep_view = _shared(deep)
    pipeline.remember_fingerprint(deep_view, deep_fingerprint)  # read by the pages (S208)
    return src, deep_view


@st.cache_data(show_spinner=False, ttl=86400)
def _load_tv_cached() -> dict:
    # load_tv_classification read from disk on every Streamlit rerun with no
    # caching at all. TV sector data changes at most once a day.
    return load_tv_classification()


# Bounded. Unbounded, every weight vector anyone tried stayed for an hour:
# the ranking cache held the whole engine with the ranking, 56 MB an entry,
# and five slider moves took the process from 117 MB of cache to 449 MB
# (measured 2026-10-08).
#
# Shared, not copied (TODO S62). As cache_data every hit unpickled a private
# ~106 MB engine for each session on each rerun. One engine per price state is
# built here and never handed out: _ranked_shared ranks on a view of it, and
# run_momentum_pipeline gives each rerun a view of that (pipeline.engine_view),
# because rank_with_weights writes weights, momentum_scores and diagnostics on
# the engine it is given and the Portfolio page reads them.
@st.cache_resource(show_spinner=False, ttl=3600, max_entries=2)
def _run_engine_base(
    price_hash: str,
    index_hash: str,
    pipeline_version: str,
    actions_key: str,
    _adj_close: pd.DataFrame,
    _high_prices: pd.DataFrame,
    _low_prices: pd.DataFrame,
    _close_prices: pd.DataFrame,
    _volume_data: pd.DataFrame,
    _idx_info: pd.DataFrame,
    _market_caps: pd.Series,
    _corporate_actions: list | None = None,
):
    # Expensive: constructs the engine, computes 5×_calendar_period_metrics,
    # and pre-computes all weight-independent signal columns (EMA, 52W high,
    # ATH, drawdowns, persistence) so weight-slider changes in
    # run_momentum_pipeline skip the signal recomputation entirely.
    # _idx_info and _market_caps are underscore-prefixed (excluded from the
    # cache key); price_hash + index_hash already encode data state, and
    # actions_key the adjustments -- which rewrite history BEFORE their date
    # and so are invisible to price_hash (see ranking_store.actions_digest).
    metrics.incr("memo_miss_engine_base")
    return pipeline.build_engine(
        _adj_close, _high_prices, _low_prices, _close_prices, _volume_data,
        _idx_info, _market_caps, corporate_actions=_corporate_actions,
    )


@st.cache_resource(show_spinner=False, ttl=3600, max_entries=4)
def _ranked_shared(
    base_hash: str,
    weights: tuple[float, ...],
    _calc,
    _index_info: pd.DataFrame,
    _market_caps: pd.Series,
    _close_prices: pd.DataFrame,
):
    # Cheap: weighted sum of the pre-computed z-scores + final ranking table.
    # Only re-runs when weights change; price/universe changes invalidate
    # base_hash, which also misses _run_engine_base first. No high frame and no
    # intraday flag (S264 C05-010, T04-014: rank_with_weights).
    metrics.incr("memo_miss_quant_engine")
    return pipeline.rank_with_weights(
        pipeline.engine_view(_calc), weights, _index_info, _market_caps,
        _close_prices,
    )


from src.core.cache_scope import run_app_clears as _run_app_clears  # noqa: E402

# Due since this run's part drop, or an earlier one's that was stopped before here (CLEARED_IN_APP).
_run_app_clears((load_mcaps_cached, _fetch_ranking_snapshot, _validate_precomputed_contract, _load_tv_cached,
                 _run_engine_base, _ranked_shared))


def run_momentum_pipeline(
    base_hash: str,
    weights: tuple[float, ...],
    _calc,
    _index_info: pd.DataFrame,
    _market_caps: pd.Series,
    _close_prices: pd.DataFrame,
):
    """_ranked_shared, as this rerun's own engine view and ranking table."""
    calc, rank_df = _ranked_shared(
        base_hash, weights, _calc, _index_info, _market_caps,
        _close_prices,
    )
    return pipeline.engine_view(calc), _shared(rank_df)


def _system_universe(system: str, indices: list[str]) -> pd.DataFrame:
    """The stocks a system ranks: the 750, Nano Cap, or both as one list. Nano Cap reads no "Indices to rank", but is the list
    less today's 750, as the night's job takes it: with an empty base a share NSE had just taken into the 750 stood in both
    (S451: DHOOTTRANS from 31 Dec 2026)."""
    base = fetch_indices_data(indices if system != SYSTEM_NANO else list(DEFAULT_INDICES))
    return extra_loader.system_universe(system, base, extra_loader.extra_members(system))


def _default_universe(system: str, indices) -> bool:
    """Whether `system` on `indices` is the system's own universe, the one the nightly jobs build for: the default
    "Indices to rank", or Nano Cap, which reads none (S310 P5)."""
    return system == SYSTEM_NANO or list(indices) == list(DEFAULT_INDICES)


def load_all_data(indices: list[str], system: str = SYSTEM_750):
    """The ranking and prices for one system.

    SYSTEM_750 (the default) is the app as it always was, to the byte: same
    caches, same keys, same precomputed table. Nano Cap brings its own member
    list, Yahoo file and month-end market caps; Combined is both, ranked as
    one list. The 750's Yahoo cache only ever holds the 750: extra stocks come
    from their own file, so they cannot move the 750's coverage judgements.
    """
    force = st.session_state.pop("force_refresh", False)
    if force:
        st.cache_data.clear()
        # The price frames live in cache_resource now (_shared); a refresh drops them too.
        st.cache_resource.clear()

    # Snapshot cache presence BEFORE any fetch, so "was this container cold?"
    # is answered with evidence rather than inferred from a deploy happening.
    # The two files the app keeps on disk: NSE's closes (nse_prices) and NSE's
    # market caps. prices.parquet and market_caps.parquet, listed here until
    # 2 Dec 2026, were Yahoo-era caches nothing writes (S264 C01-011).
    from src.loaders.nse_prices import CLOSES_CACHE_NAME

    metrics.record_cache_presence({
        "nse_closes": f"{DATA_DIR}/{CLOSES_CACHE_NAME}",
        "mcap_pr": MCAP_PR_FILE,
    })

    with metrics.stage("universe"):
        idx_info = _system_universe(system, indices)
    if idx_info.empty:
        return None

    symbols = idx_info["Symbol"].unique().tolist()
    metrics.note("universe_symbols", len(symbols))
    sym_key = _symbols_hash(symbols)
    # A reader's own indices are not a system's universe: their frames stay out of the systems' caches (S310 P5).
    own_choice = not _default_universe(system, indices)
    # The part of the list the 750's caches serve, and the part they do not.
    core_syms, extra_syms = extra_loader.split_symbols(system, idx_info)
    core_key = sym_key if not extra_syms else _symbols_hash(core_syms)

    def _mcaps_for_system() -> pd.Series:
        caps = load_mcaps_cached(core_key, core_syms) if core_syms else pd.Series(dtype=float)
        # NSE's daily file first, the month-end list only for a stock it lacks: the list's 30 Oct values
        # stood beside 27 Nov prices, JLHL ₹8,430 Cr against NSE's ₹11,320 Cr (S236).
        return pd.concat([caps, extra_loader.system_market_caps(extra_syms)]) if extra_syms else caps

    # mcaps + the regime's closes have no dependency on price_history — submit them to
    # background threads so the three fetches overlap on cold start. The regime itself is
    # computed after the prices, bounded by their last session (S216); the pool only reads its
    # closes into the cache (S264 C01-003: it computed an unbounded regime that was always replaced).
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as _pool:
        _fut_mcaps = _pool.submit(_mcaps_for_system)
        _fut_regime = _pool.submit(warm_regime, TOTAL_MARKET_REGIME)
        # Nothing about the download depends on the prices below, only the
        # CHECK does -- so it overlaps the price work instead of following it.
        # Each system has its own table (scripts/precompute_systems.py).
        _fut_ranking = _pool.submit(_fetch_ranking_snapshot, system)

        # Every PRICE frame, together, from one source decision. price_source
        # decides for BOTH the app and the nightly precompute, so the two
        # cannot end up scoring different data while the ranking contract
        # still matches -- a wrong answer served fast, which nothing
        # downstream could detect. Screener first, NSE for what it lacks; no
        # Yahoo (owner, 2026-10-02).
        with metrics.stage("price_source"):
            _src, _deep_adj_close = _resolve_price_source(symbols, own_choice=own_choice)
            if _src is None:
                return None
            adj_close, close_p = _src.adj_close, _src.close
            high_p, low_p, vol_p = _src.high, _src.low, _src.volume
            # Close-only sources: no open, so the chart draws a flat close
            # rather than a candle with a fictional body.
            open_p = None
            # Memo key for the corporate-action pass below: the data state the frames came from AND
            # their last row. The last row alone is blind to a restated older row, and the pass also
            # returns the whole-history fingerprint, so a stale hit undid owner decision 3B (S264 C01-001).
            p_hash_raw = f"{_src.data_state}|{pipeline.frame_memo_key(adj_close)}"
            metrics.note("price_source", _src.source)
            metrics.note("price_high_basis", _src.high_basis)
            metrics.note("price_intraday", "yes" if _src.intraday else "no")
            _selection_as_of = str(pipeline.ranking_as_of(adj_close))
            _selection_key = "|".join([
                _src.source,
                _selection_as_of,
                _src.high_basis,
                "yes" if _src.intraday else "no",
            ])
            if metrics.note_if_changed("price_source_selection_key", _selection_key):
                logger.info(
                    "Ranking price source selected: source=%s as_of=%s high_basis=%s intraday=%s",
                    _src.source,
                    _selection_as_of,
                    _src.high_basis,
                    "yes" if _src.intraday else "no",
                )

            # AFTER the source is chosen, never before. These describe the
            # frame the engine will actually score, and computing them from the
            # Yahoo frame while the ranking came from screener is exactly the
            # disagreement the ribbon exists to prevent: production showed
            # "16 Sep - 2 trading days behind" over a table dated 18 Sep,
            # because Yahoo's 17th and 18th were too thin to rank while
            # screener had both at 100%.
            try:
                _ranked = pipeline.ranking_as_of(adj_close)
                metrics.note("price_as_of", _ranked)
                _idx = pd.DatetimeIndex(adj_close.index)
                metrics.note("price_frame_last_row", str(_idx[-1].date()))

                _n = int(adj_close.shape[1])
                _cov = adj_close.notna().sum(axis=1)
                _ts = pd.Timestamp(_ranked)
                if _n and _ts in adj_close.index:
                    metrics.note("price_coverage", f"{int(_cov.loc[_ts])}/{_n}")
                # A newer session held back, named so a reader can tell a
                # deliberate wait from a broken pipeline.
                _newer = [d for d in _idx if d > _ts]
                if _newer and _n:
                    _d = _newer[-1]
                    metrics.note("price_deferred_as_of", str(_d.date()))
                    metrics.note("price_deferred_coverage", f"{int(_cov.loc[_d])}/{_n}")
                else:
                    # Nothing held back now: an earlier load's held-back session is ranked (S310 F25).
                    metrics.forget("price_deferred_as_of", "price_deferred_coverage")
            except Exception as _exc:
                logger.warning("Price freshness notes unavailable (%s).", type(_exc).__name__)

        with metrics.stage("corporate_actions"):
            from src.loaders.ranking_store import actions_digest

            _ca_events = load_events()
            _adj, _ca_applied, _adj_close_hash = _adjust_for_corporate_actions(
                p_hash_raw,
                actions_digest(_ca_events),
                {"adj_close": adj_close, "close": close_p,
                 "high": high_p if high_p is not None else close_p,
                 "low": low_p if low_p is not None else close_p},
                _ca_events,
                own_choice=own_choice,
            )
            _ca_key = actions_digest(_ca_applied)
            adj_close, close_p = _adj["adj_close"], _adj["close"]
            pipeline.remember_fingerprint(adj_close, _adj_close_hash)  # read by the pages (S208)
            if _deep_adj_close is not None:
                _deep_fp, _deep_events = pipeline.known_fingerprint(_deep_adj_close), actions_digest(_ca_events)
                if own_choice:
                    _deep_out, _deep_n, _deep_hash = _own_choice_shared(
                        "deep", f"{_deep_fp}|{_deep_events}",
                        lambda: _adjusted_deep(_deep_fp, _deep_adj_close, _ca_events))
                else:
                    _deep_out, _deep_n, _deep_hash = _adjusted_deep_shared(
                        _deep_fp, _deep_events, _deep_adj_close, _ca_events,
                    )
                metrics.note("corporate_actions_applied_deep", _deep_n)
                if _deep_out is not None:
                    _deep_adj_close = _shared(_deep_out)
                    pipeline.remember_fingerprint(_deep_adj_close, _deep_hash)  # read by the pages (S208)
            if _src.intraday:
                high_p, low_p = _adj["high"], _adj["low"]

        with metrics.stage("market_caps"):
            mcaps = _fut_mcaps.result()
        with metrics.stage("market_regime"):
            _fut_regime.result()
        with metrics.stage("ranking_snapshot_fetch"):
            _fetched_ranking = _fut_ranking.result()

    p_hash = _adj_close_hash  # computed once in the cached adjustment (S208)
    i_hash = f"{len(idx_info)}_{sym_key}"
    base_hash = f"{p_hash}_{i_hash}_{pipeline.PIPELINE_VERSION}_{_ca_key}"

    def _build_engine_and_rank():
        """The 30 seconds. Deferred, so a cold start need not pay it at all."""
        with metrics.stage("engine_base"):
            calc_base = _run_engine_base(
                p_hash,
                i_hash,
                pipeline.PIPELINE_VERSION,
                _ca_key,
                adj_close,
                high_p,
                low_p,
                close_p,
                vol_p,
                idx_info,
                mcaps,
                _ca_applied,
            )
        with metrics.stage("quant_engine"):
            return run_momentum_pipeline(
                base_hash,
                weights,
                calc_base,
                idx_info,
                mcaps,
                close_p,
            )

    # The precomputed table, if the nightly job ranked exactly this frame under
    # exactly these weights. Every input is re-checked; anything unverifiable
    # falls straight through to the computation above. See ranking_store.
    calc = None
    rank_df = None
    with metrics.stage("precomputed_ranking"):
        rank_df = _precomputed_ranking(
            _fetched_ranking, p_hash, _symbols_hash(symbols), weights,
            sorted(idx_info["Symbol"].unique().tolist()) if "Symbol" in idx_info else [],
            _ca_applied,
            price_source=_src.source,
            # Same frame the fingerprint above is taken from, and the same call
            # scripts/sync_data.py makes, so the two sides are comparable.
            price_as_of=pipeline.ranking_as_of(adj_close),
            too_new=lambda: too_new_to_rank(adj_close),
            ranked_price_hash=lambda: _ranked_session_hash(adj_close, p_hash),
        )

    if rank_df is None:
        calc, rank_df = _build_engine_and_rank()

    return {
        # No page asks for the engine any more. `_build_engine_and_rank` still
        # runs when the precomputed ranking cannot be verified: then there IS
        # no ranking without it.
        "calc": calc,
        "rank_df": rank_df,
        "adj_close": adj_close,
        # Screener's whole store for these symbols, unfilled: weekly before mid-2025.
        # The pages that must agree with the track record read it (Dashboard, Actions,
        # Screener, Watchlist, Portfolio; S193 A4). Readings a year or more back do
        # not: Market and Sectors read src/ui/daily_history.frame(adj_close), and a
        # stock's chart daily_history.stock_close (S193 B, owner 23 Nov 2026).
        "deep_adj_close": _deep_adj_close,
        "close_prices": close_p,
        "high_prices": high_p,
        "low_prices": low_p,
        "volume_data": vol_p,
        "open_prices": open_p,
        "idx_info": idx_info,
    }


# ── Load Market Data ─────────────────────────────────────────────────────────
with st.spinner("Loading market data…"):
    with metrics.stage("data_pipeline_total"):
        # ?sys= keeps the choice across a stock link's reload (system_param).
        system = system_param.current()
        _ended = system_param.retired_choice()
        if _ended:
            # Combined from January 2027 (S198 (e) D4): a shared ?sys=combined link opens the 750, saying why.
            from src.engine.systems import retired_line
            st.info(retired_line(_ended))
        data = None
        # A raise here showed Streamlit's exception box, not the page's own message, and the start-up metrics
        # were never published (S264 C01-032): it is caught, logged with its traceback, and reported below.
        _load_error = False
        try:
            data = load_all_data(selected_indices, system)
        except Exception:  # noqa: BLE001 -- reported below as data_init_error
            if system == SYSTEM_750:
                _load_error = True
                logger.exception("%s failed to load.", system)
            else:
                logger.warning("%s failed to load.", system, exc_info=True)
        if system != SYSTEM_750 and (not data or data["rank_df"].empty):
            st.warning(f"{SYSTEM_NAMES[system]} could not be loaded just now, so the app shows "
                       "Nifty 750.")
            system = SYSTEM_750
            try:
                data = load_all_data(selected_indices, system)
            except Exception:  # noqa: BLE001 -- reported below as data_init_error
                _load_error = True
                data = None
                logger.exception("%s failed to load.", system)
        # The chosen system, not a fallback, is what the address keeps.
        system_param.sync_url(system_param.current())

def _emit_startup_metrics(outcome: str) -> None:
    """Publish this process's cold-start telemetry as a hidden, inert element.

    Called on the failure path as well as the success path: a cold start that
    fails is precisely when the stage timings and retry counts matter most,
    and st.stop() would otherwise end the script before they were ever
    published.
    """
    metrics.note("script_outcome", outcome)
    metrics.note("script_run_completed_at_s", metrics.since_start())
    st.markdown(
        '<div id="umiya-startup-metrics" style="display:none">'
        # public_snapshot, not snapshot: this div is hidden, not private, and
        # which upstream feed the prices came from does not belong in HTML
        # anyone can view-source. Timings and counters are untouched.
        + safe_json(metrics.public_snapshot())
        + "</div>",
        unsafe_allow_html=True,
    )


if not data:
    _say_error("Prices could not be loaded just now, so no page can be shown. Nothing saved is lost; reload in a minute.")
    kit.disclaimer()
    _emit_startup_metrics("data_init_error" if _load_error else "data_init_failed")
    st.stop()

# `calc` is None whenever the precomputed ranking was accepted, which is the
# common cold start -- see _precomputed_ranking. No page builds the engine to
# read from it any more; it exists here only for the empty-ranking diagnostics
# below, which can only be reached when the engine did run.
calc = data["calc"]
rank_df = data["rank_df"]
adj_close = data["adj_close"]
deep_adj_close = data.get("deep_adj_close")
# Both are past the corporate-action pass, so the fallback reads the same basis (S264 C01-005).
if deep_adj_close is None or deep_adj_close.empty:
    deep_adj_close = adj_close
high_prices = data["high_prices"]
low_prices = data["low_prices"]
volume_data = data["volume_data"]
# One session for the header and the page under it (S216): Nifty Total Market (S165), the line the Market
# page reads, bounded by the ranking's session when there are prices, the pill's (S309 L13: the frame's last row
# can be a session the ranking holds back, and the line then read a day past its own pill).
if adj_close is not None and not adj_close.empty:
    from src.ui.formats import session_of as _session_of
    _last_px = _session_of(adj_close)
    regime_data = get_market_regime(TOTAL_MARKET_REGIME, end=f"{_last_px:%Y-%m-%d}")
else:
    regime_data = get_market_regime(TOTAL_MARKET_REGIME)


# An empty ranking is a pipeline failure, not a view to render. Twelve tabs of
# empty frames produced a TypeError in the Qualified tab rather than telling
# anyone what went wrong, so stop here and report what the engine actually saw.
if rank_df.empty:
    # An empty ranking can only come from the live engine -- the precomputed
    # table is never published empty -- so calc is populated here by
    # construction. getattr keeps the diagnostics optional either way.
    diag = getattr(calc, "ranking_diagnostics", {}) or {}
    metrics.note("ranking_diagnostics", diag)
    # The engine's counts go to the log and the startup metrics, not to the reader (S193 E).
    logger.error("The ranking is empty: %s", diag)
    _say_error("No stock could be ranked from the prices loaded just now, so no page can be shown. "
               "The published ranking and the model book are unchanged; reload in a few minutes.")
    kit.disclaimer()
    _emit_startup_metrics("empty_ranking")
    st.stop()

# Merge TradingView granular classification
tv_map = _load_tv_cached()


def _with_tv(frame: pd.DataFrame) -> pd.DataFrame:
    if tv_map:
        frame["TV_Sector"] = frame["Symbol"].map(
            lambda s: tv_map.get(s, {}).get("TV_Sector", "")
        )
        frame["TV_Industry"] = frame["Symbol"].map(
            lambda s: tv_map.get(s, {}).get("TV_Industry", "")
        )
    else:
        frame["TV_Sector"] = ""
        frame["TV_Industry"] = frame.get("Industry", "")
    return frame


rank_df = _with_tv(rank_df)
# The average a holding is kept above from the January 2027 book, beside the published table's 50D pair, for every page
# that says what the next check sells (exit_watch.rules_at).
from src.engine.exit_watch import with_exit_average  # noqa: E402
from src.engine.model_record import average_closes  # noqa: E402
from src.loaders.closes_beside import with_highs  # noqa: E402
from src.ui.formats import session_of, to_session  # noqa: E402
# To the ranking's session: the closes can run a session ahead of it while the newest day is still being published.
rank_df = with_exit_average(rank_df, to_session(average_closes(deep_adj_close, system), session_of(adj_close)))
# One all-time high and one day of it on every page (S368): added here, so the published table and its contract stay as they are.
rank_df = with_highs(rank_df, to_session(adj_close, session_of(adj_close)))

# ── The system ───────────────────────────────────────────────────────────────
# Owner, 2026-09-27: three systems in one app, chosen in Configuration, and
# every page follows the choice. The data above is the chosen system's.
if system in (SYSTEM_NANO, SYSTEM_COMBINED):
    # One taxonomy per system (actions.system_industry): Nano Cap and Combined group every stock by its
    # TradingView sector, the list's industry where TradingView has none; the 1000 keeps NSE's industry (S175).
    # From the January 2027 book Nano Cap's plan reads NSE's sector instead, as its record's cap does.
    from src.engine.actions import system_industry
    from src.engine.model_record import nse_cap_since
    # From the January 2027 book Nano Cap's cap reads NSE's sector, as the record's does (S226,
    # model_record.record_cap); the plan previews that book once the prices reach 1 Dec 2026.
    _nse_since, _nse = nse_cap_since(system), None
    if _nse_since is not None and adj_close is not None and not adj_close.empty and adj_close.index.max() >= _nse_since:
        from src.loaders.nse_classification import fetch_sector_map
        _nse = rank_df["Symbol"].astype(str).str.upper().map(fetch_sector_map())
    rank_df["Industry"], rank_df["TV_Sector"] = (
        system_industry(rank_df["Industry"], rank_df["TV_Sector"], system, _nse),
        # TradingView's sector stays TradingView's, so a grouping named for it is.
        system_industry(rank_df["Industry"], rank_df["TV_Sector"], system))
system_name = SYSTEM_NAMES[system]


def _system_line() -> None:
    """The Screener's footnote for Nano Cap and Combined: what is ranked."""
    if system == SYSTEM_750:
        return
    members = set(data["idx_info"]["Symbol"]) if data.get("idx_info") is not None else set()
    if system == SYSTEM_1000:
        kit.note(*system_note(system_name, rank_df["Symbol"], members, nano=False,
                              reason=not_ranked_reason(system), prices=adj_close), kind="warning")   # members missing
        return
    # What this system ranks, and its rule for a stock too new: scope and method, so a neutral note.
    kit.note(*system_note(system_name, rank_df["Symbol"], members, nano=system == SYSTEM_NANO, prices=adj_close),
             kind="info")


def _before_inception() -> bool:
    """A system other than the Nifty 750 before the month its record starts (SYSTEM_INCEPTION:
    Nano Cap and Combined Oct 2026, the Nifty 1000 Nov 2026)."""
    if system == SYSTEM_750:
        return False
    as_of = pd.Timestamp(adj_close.index[-1]) if adj_close is not None and len(adj_close) else pd.Timestamp(ist_today())
    return pd.Period(as_of, freq="M") < pd.Period(SYSTEM_INCEPTION[system], freq="M")


def _record_start() -> str:
    """For a system other than the Nifty 750: when its book and record begin, the day named (S203 ac.empty.2)."""
    return record_start_line(system_name, SYSTEM_INCEPTION[system])


# ── Navigation ───────────────────────────────────────────────────────────────
# Keep the canonical page declarations and st.navigation router unchanged.
# The only experiment here is the user-facing trigger: a compact popover
# replaces the permanent eleven-item navigation row.



def _page_dashboard() -> None:
    # The home page (owner, 7 Nov 2026): book at risk, next rebalance, size
    # leadership, sector leaders. The same book and plan as Actions.
    # Rebuilt 20 Nov 2026 from the approved mock-up (S149): verdict first,
    # against Nifty Total Market, with NSE's momentum indices and flows.
    render_home_view(rank_df, deep_adj_close, fetch_benchmark_history(period="5y"),
                     system=system, volume=volume_data)


def _screener_book() -> list[str] | None:
    # The model book for the Screener's "Held" marks (S87): the same cached
    # record run as the Dashboard (same arguments, so one computation serves
    # both). A failure here costs the marks, never the Screener. None, not []:
    # an empty list read as "the book holds none of these", so every stock page
    # said "is not in the model book" (S309 F26).
    try:
        from src.ui.canonical_book import current_book
        book, _ = current_book(deep_adj_close, fetch_benchmark_history(period="5y"), system)
        return [] if book is None or book.empty else book["Symbol"].tolist()
    except Exception:  # noqa: BLE001
        logger.exception("Screener: the model book could not be read for the Held marks.")
        return None


def _page_screener() -> None:
    # What is ranked comes last, under the top-50 moves (owner, 2026-09-27).
    # The Sector column shows NSE's sector on every system (S189 item 6 (a)), and the search offers
    # NSE's other levels (S226): a copy, because rank_df's Industry is also the model plan's sector
    # cap on Nano and Combined.
    render_ranking_view(
        _nse_display(), adj_close, high_prices, low_prices, volume_data,
        open_prices=data.get("open_prices"),
        regime=regime_data,
        footnote=_system_line,
        book_symbols=_screener_book(),
        history_prices=deep_adj_close,
        members=data["idx_info"]["Symbol"].astype(str).tolist() if data.get("idx_info") is not None else [],
        other_rankings=_other_rankings,
        system=system,
    )


def _daily_history() -> pd.DataFrame:
    """The ranking frame, daily over its whole span (S193 B): for readings a year or more back.

    The nightly job publishes the 750's fill on the default indices (S304 B), read when it matches. Any other frame
    is filled here without asking for it: the published copy (~10 MB) could only miss, and its miss overwrote the
    `daily_history_published` reading S304 is judged by (S310 P5, audit U11-06)."""
    from src.ui import daily_history

    return daily_history.frame(adj_close, published=system == SYSTEM_750 and _default_universe(system, selected_indices))


def _nse_display() -> pd.DataFrame:
    """rank_df for a page that only shows and filters: NSE's four levels where the classification
    file covers 90% of the stocks (S226). Never passed to the plan, the record or a backtest."""
    from src.loaders.nse_classification import with_nse_levels
    return with_nse_levels(rank_df, system)


def _page_sectors() -> None:
    # Grouped by NSE's levels on every system once the file covers them (S226); the copy says
    # whether its Industry is NSE's sector, so NSE's indices are set beside it on Nano too.
    render_sector_view(_nse_display(), adj_close, history_prices=_daily_history(),
                       benchmark_close=fetch_benchmark_history(period="5y"), system=system, book=_screener_book)


def _page_portfolio() -> None:
    # The pinned model book: no Configuration limits reach it, and no engine is
    # built for it. It reads the same deep closes as Dashboard, Actions, Screener and
    # Watchlist, so the book's values and its rank trail agree on every page (S193 A4,
    # owner 23 Nov 2026: "rank must come from same engine for all"; the ranking's own
    # frame fills gaps only for its last 400 days, which moved the 3M-ago rank by 1-5).
    # The served system, not the chosen one: after a fallback to the 750 the record must replay on its own prices (S310 F14).
    render_portfolio_view(prices=deep_adj_close, rank_df=rank_df, system=system)


def _ranked_list() -> tuple[str | None, str]:
    """The list actually ranked when it is not the chosen system's: the Nifty 1000
    without NSE's list on disk ranks the 750 (THREE_SYSTEMS.md), and says so."""
    if system == SYSTEM_1000 and extra_loader.extra_members(SYSTEM_1000).empty:
        return SYSTEM_NAMES[SYSTEM_750], "The Nifty 1000's list is not available, so the Nifty 750 is ranked."
    return None, ""


def _other_rankings() -> dict:
    """{system name: ranking} for the other systems, from the rankings their own
    Screener serves, and only those of the same session as this one's prices, ranked by the running code's
    rules: after a change of ranking version this system ranks live and the others' stored tables are still
    the old rules' until the night republishes them (S311)."""
    # The session this system ranked, by the rule each system publishes its own with (price_as_of), not the
    # last row of a different frame (S264 C01-002).
    as_of = pipeline.ranking_as_of(adj_close) if adj_close is not None and len(adj_close.index) else ""
    out = {}
    # A system that has ended is left out: its address opens the 750 (S198 (e) D4).
    from src.engine.systems import others_running
    for other in others_running(system, (SYSTEM_750, SYSTEM_NANO, SYSTEM_1000, SYSTEM_COMBINED)):
        frame, published = _fetch_ranking_snapshot(other)
        terms = published or {}
        if (frame is not None and str(terms.get("price_as_of") or "") == as_of
                and terms.get("pipeline_version") == pipeline.PIPELINE_VERSION):
            out[SYSTEM_NAMES[other]] = frame
    return out


def _page_watchlist() -> None:
    # The same Held marks and qualified trail as the Screener (S184); the same plan
    # as Actions and the Dashboard (model_plan on the deep closes, S154).
    ranked_name, ranked_note = _ranked_list()
    members = data["idx_info"]["Symbol"].astype(str).tolist() if data.get("idx_info") is not None else []
    render_watchlist_view(rank_df, adj_close, book_symbols=_screener_book(),
                          history_prices=deep_adj_close,
                          benchmark_close=fetch_benchmark_history(period="5y"),
                          system=system, system_name=system_name,
                          ranked_name=ranked_name, ranked_note=ranked_note,
                          members=members, other_rankings=_other_rankings)


def _page_indices() -> None:
    render_indices_view()


def _page_market() -> None:
    # Labels only (no plan on Market): NSE's sector and levels, as the Screener (S226 (A)).
    render_market_view(_nse_display(), adj_close, history_prices=_daily_history(),
                        benchmark_close=fetch_benchmark_history(period="5y"), system=system)


def _page_backtest() -> None:
    metrics.note("backtest_script_to_view_s", round(_time.perf_counter() - _RUN_T0, 2))  # S220
    # Research runs on NSE's long price file only (S174, owner 21 Nov 2026: the
    # "Live system" tab is gone; Portfolio owns the record). The system picker does
    # not apply: a run picks its own universe in the page's settings.
    render_backtest_view(
        rank_df=rank_df,
        stock_cap=stock_cap,
        sector_cap=sector_cap,
        weights=weights,
        liquidity_floor_cr=liquidity_floor_cr,
    )


def _page_actions() -> None:
    # The model book comes from the same pinned run as the Track Record's
    # month-to-date (record_run), so the two pages describe one portfolio.
    render_actions_view(
        rank_df, deep_adj_close, fetch_benchmark_history(period="5y"),
        model_book_note=_record_start() if _before_inception() else None,
        system=system,
    )


def _page_configuration() -> None:
    render_config_view(rank_df)


def _page_data() -> None:
    render_data_view()


def _page_guide() -> None:
    render_guide_view(rank_df)


# Titles and order are the app's public surface: the production QA probe walks
# them by name and tests/test_qa_tab_list_matches_the_app.py pins them, so a
# rename here without one there is a failing build, not a silent drift.
_PAGES = [
    # The Dashboard is the home page, served at "/" (owner, 7 Nov 2026);
    # "dashboard" is the redirect below. The Screener has its own address.
    # In the menu's groups (owner, 7 Nov): My book, then Market, then Method.
    st.Page(_page_dashboard, title="Dashboard", default=True),
    st.Page(_page_actions, title="Actions", url_path="actions"),
    st.Page(_page_screener, title="Screener", url_path="screener"),
    st.Page(_page_portfolio, title="Portfolio", url_path="portfolio"),
    st.Page(_page_market, title="Market", url_path="market"),
    st.Page(_page_indices, title="Indices", url_path="indices"),
    st.Page(_page_sectors, title="Sectors", url_path="sectors"),
    st.Page(_page_watchlist, title="Watchlist", url_path="watchlist"),
    st.Page(_page_backtest, title="Backtest", url_path="backtest"),
    st.Page(_page_configuration, title="Configuration", url_path="configuration"),
    st.Page(_page_data, title="Data", url_path="data"),
    st.Page(_page_guide, title="Guide", url_path="guide"),
]

# Addresses that moved: Qualified and Exit Watch became Actions. A bookmark to
# either still lands there. These are redirects, not pages -- they are left out
# of _PAGES, so no menu shows them, and their titles are not the app's tabs.
_MOVED = {"qualified": "Qualified", "exit-watch": "Exit Watch", "track-record": "Track Record",
          "dashboard": "Dashboard link", "home": "Home link", "breadth": "Breadth link",
          "stock": "Stock link"}
# Where a moved address now lands (Actions unless listed): the record is part of Portfolio.
# The Dashboard is the default page, which Streamlit serves at "/" only, so a
# typed /dashboard is a redirect to it (as /screener was until 7 Nov). /home was
# the Dashboard's declared url_path, which Streamlit ignores for the default
# page, so /home showed "Page not found" (found 8 Nov on the live site): it is a
# redirect now too.
# The Market page was served at /breadth until 21 Nov 2026 (owner: "change the
# address from /breadth to /market with a redirect"); old links land on it.
# /stock?stock=X (CI's and QA's address for the stock page) showed "Page not found"
# before the ?stock rule below moved it to the Screener (S193 item K, 23 Nov 2026).
_MOVED_TO = {"track-record": "Portfolio", "dashboard": "Dashboard", "home": "Dashboard", "breadth": "Market",
             "stock": "Screener"}


def _moved_page(path: str):
    def _go() -> None:
        # The query string goes along, so a bookmark's ?system= still applies.
        st.switch_page(next(p for p in _PAGES if p.title == _MOVED_TO.get(path, "Actions")),
                       query_params=st.query_params.to_dict())
    _go.__name__ = f"_moved_{path.replace('-', '_')}"
    return st.Page(_go, title=_MOVED[path], url_path=path)


# position="hidden" keeps Streamlit's own navigation out of the hidden header.
_nav = st.navigation(_PAGES + [_moved_page(p) for p in _MOVED], position="hidden")
# Each page names itself in the browser tab ("Actions · Paresh Patel");
# every tab read "Paresh Patel" (pre-launch audit, WCAG 2.4.2).
_page_name = getattr(_nav, "title", None)   # a test stubs Page without one
if _look:
    _page_name = _look.tab(_page_name)
st.set_page_config(page_title=f"{_page_name} · Paresh Patel" if _page_name else "Paresh Patel")

# The stock page is a route of the Screener (?stock=SYMBOL). Links to it are
# relative, so one clicked on another page -- a sector leader on Sectors --
# arrives as /sectors?stock=X, and that page has no idea what to do with it:
# the click reloaded Sectors. Send any stock request to the Screener.
# The Screener is not the first page since the Dashboard became home, so it is
# found by name (only when a stock is asked for, as before).
if st.query_params.get("stock") and not _look:       # the new stock page has an address of its own
    _screener_page = next(p for p in _PAGES if p.title == "Screener")
    if _nav.title != _screener_page.title:
        st.switch_page(_screener_page, query_params={"stock": st.query_params["stock"],
                                                     **system_param.url_params()})

# ── Top Header KPI Bar & Alerts ──────────────────────────────────────────────
total_stocks = len(rank_df)

above_ema = count_above_ema(rank_df)
pct_above_ema = (above_ema / total_stocks * 100) if total_stocks > 0 else 0.0

if not _look:       # a new page has a header of its own, and reads the reader's list in the browser
    render_header_kpi_bar(
        regime=regime_data,
        total_stocks=total_stocks,
        above_ema=above_ema,
        pct_above_ema=pct_above_ema,
        near_high=count_above_ema(rank_df, "Near 52W High"),
        nav_pages=_PAGES,
        active_page=_nav,
        show_market=getattr(_nav, "title", "") != "Dashboard",
        # The selected system's members, for the line naming those it cannot rank (S296).
        members=data["idx_info"]["Symbol"].tolist() if data.get("idx_info") is not None else None,
        rank_df=rank_df,
        # The ranking's frame, so a member with years of prices and no recent close is not called too new (S309 F23).
        prices=adj_close,
    )

    # The reader's watchlist lives in their browser; bring it into the session
    # before any page reads it (src/ui/watchlist_store.py).
    watchlist_store.sync()
# On paresh.streamlit.app, one Back press per step and an address bar that
# follows the page (S236 F16, src/ui/host_history.py).
host_history.mount()


if _look:
    # What a new page's figures are made from (src/newlook/figures): this run's frames, and functions for what few need.
    _look.draw(ranking=rank_df, prices=adj_close, deep_prices=deep_adj_close, high=high_prices, low=low_prices,
               volume=volume_data, regime=regime_data, system=system, weights=weights, loaded=data,
               nse_ranking=_nse_display, daily_prices=_daily_history, book=_screener_book,
               other_rankings=_other_rankings, benchmark=lambda: fetch_benchmark_history(period="5y"))
else:
    new_look.say_earlier()
    _nav.run()
    kit.disclaimer()   # under every page (owner, 24 Dec 2026; S328)
# Which page took the process to its peak: the log line memory_checkpoint
# writes when the peak climbs 50 MB names this label.
metrics.memory_checkpoint(f"page:{_nav.url_path or 'dashboard'}")
# Hand the page's freed memory back (src/core/memory.py): without it every
# History change left 70-130 MB in the thread's malloc arena for good.
_trim_s = release_freed_memory()
if _trim_s is not None:
    metrics.note("malloc_trim_last_s", round(_trim_s, 4))

# ── Cold-start telemetry ─────────────────────────────────────────────────────
# Hidden, inert element carrying this process's startup measurements so a
# production probe can read a real cold start from outside the container.
_emit_startup_metrics("ok")
