"""The Configuration page: the settings that decide the ranking and the backtest, in five sections (_SECTIONS)
drawn on every run, under an index of links to each.
"""

import csv
import html
import os
import threading
import time
from datetime import UTC, datetime

import pandas as pd
import streamlit as st

from src.ui import page_kit as kit
from src.ui import formats as _fmt
from src.ui import system_param

from src.core.config import (
    CRORE,
    DEFAULT_LOOKBACK_WEIGHTS,
    INDICES_LOCAL,
    INDICES_URLS,
    MCAPS_FILE,
    TV_CLASSIFICATION_FILE,
)
from src.loaders.nse_classification import CLASSIFICATION_PATH as NSE_CLASSIFICATION_FILE
from src.engine.corporate_actions import load_events
from src.engine.extra_universe import (
    FLOOR_RUPEES, NANOCAP_250_NAME, SYSTEM_750, SYSTEM_1000, SYSTEM_COMBINED, SYSTEM_NAMES, SYSTEM_NANO, SYSTEMS,
    nano_terms,
)
from src.engine.systems import inception, retired
from src.engine.track_record import TRACK_RECORD_CONFIG
from src.loaders.nse_long import FIRST_DAY as LONG_FILE_FROM
from src.loaders.extra_universe_loader import NIFTY_1000_PATH, membership_summary
from src.loaders.indices_loader import get_sync_metadata, sync_official_nse_indices
from src.ui.components import age_phrase, freshness_or_unknown, render_data_quality_footer
from src.ui.widget_state import forget, remember, resolve
from src.ui import risk_settings
from src.ui import rule_settings as rs
from src.ui.theme import render_saas_table
from src.engine.momentum import MIN_OBSERVATIONS
from src.core.market_time import INDIA_TZ
from src.loaders.app_pack import resolve as _pack
from src.core import datasets as _datasets

# Sync and Purge clear st.cache_data for the WHOLE PROCESS, not the clicking
# reader: every other visitor's next rerun then pays the cold engine build
# (~30 s), and Sync also re-downloads every index file from niftyindices.com.
# The app is public, so one reader clicking repeatedly would do that to
# everyone. One clear per window, shared across sessions; module state is
# process-wide in Streamlit.
GLOBAL_REFRESH_COOLDOWN_S = 15 * 60
_refresh_lock = threading.Lock()
_last_global_refresh = [float("-inf")]


def _claim_global_refresh(now: float | None = None) -> float:
    """0.0 when this caller may clear the shared caches, else seconds to wait."""
    now = time.monotonic() if now is None else now
    with _refresh_lock:
        wait = _last_global_refresh[0] + GLOBAL_REFRESH_COOLDOWN_S - now
        if wait > 0:
            return wait
        _last_global_refresh[0] = now
        return 0.0


def _refused_refresh(wait: float) -> None:
    st.toast(
        f"Data was refreshed moments ago. Try again in {max(1, round(wait / 60))} min.",
        icon="⏳",
    )


# The numbers this page's text quotes, each read from its rule (S264 C08-032).
_CFG = TRACK_RECORD_CONFIG
_GAP = f"{1 - float(_CFG['high_pct']):.0%}"                          # the 52-week-high filter's gap, 20%
_FLOOR = f"₹{_fmt.indian_group(int(FLOOR_RUPEES // CRORE))} Cr"      # the > ₹2,000 Cr list's floor
DEFAULT_INDICES = ("NIFTY TOTAL MARKET",)                            # the indices ranked until one is chosen

# The page's five sections, in order: anchor id, title, one short line, and
# which pages a change reaches (the heading's tooltip). One list feeds the
# index and the section headers, so the two cannot disagree.
_SECTIONS = [
    ("cfg-universe", "Universe",
     "Which stocks are ranked, from the official NSE lists.", "every page"),
    ("cfg-score", "Momentum score",
     "How much each lookback window counts.",
     "ranks on every page, and the backtest's starting weights"),
    # Owner, 29 Nov 2026: the Backtest's extra fields belong here too, opening on the live rules.
    ("cfg-rules", "Buy and sell rules",
     "The Backtest's starting rules: what a stock must pass to be bought, and to stay held. "
     "The track record keeps its own.",
     "the Backtest only"),
    ("cfg-limits", "Portfolio limits",
     "The Backtest's caps and floor. The track record's own limits: "
     f"{float(_CFG['stock_cap']):.0%} a stock, {float(_CFG['sector_cap']):.0%} a sector, no floor.",
     "the Backtest only"),
    ("cfg-health", "Data health",
     "Price corrections and data files.", "nothing; this section only reports"),
]


@st.dialog("Index files on disk", width="medium")
def _index_files_dialog() -> None:
    """Read-only: which constituent lists are on disk, and how fresh."""
    for idx_name, path in INDICES_LOCAL.items():
        if os.path.exists(path):
            size = os.path.getsize(path)
            # The file's time in IST, labelled: the server's own clock is UTC (S264 C08-030).
            stamp = datetime.fromtimestamp(os.path.getmtime(path), tz=INDIA_TZ)
            mtime = f"{_fmt.date(stamp)}, {stamp:%H:%M} IST"
            # As CSV, so a quoted name with a comma in it keeps the Symbol in the third column (S264 X00-010).
            with open(path, encoding="utf-8", newline="") as f:
                rows = list(csv.reader(ln for ln in f.read().splitlines()[1:] if ln.strip()))
            dummies = [r[2] for r in rows if len(r) > 2 and r[2].upper().startswith("DUMMY")]
            held = f" (one is NSE's placeholder {', '.join(dummies)})" if len(dummies) == 1 else (
                f" ({len(dummies)} are NSE's placeholders)" if dummies else "")
            st.caption(
                f"**{idx_name.title()}**: `{len(rows)}` rows in NSE's file{held} ({size/1024:.1f} KB) · {mtime}"
            )
        else:
            st.caption(f"**{idx_name.title()}**: File missing at `{path}`")
    # S236 F21 (site audit, 28 Nov 2026): Smallcap 250 and Microcap 250 read 251 with no word why.
    st.caption("A list can hold more rows than its name: NSE keeps a demerged company in its parent's index "
               "until it excludes it (HEG Ltd. beside HEG Advanced Materials, Nov 2026), and holds a placeholder "
               "(DUMMY…) until a demerged company lists.")


@st.dialog("Corporate actions adjusted, by date", width="large")
def _spike_sessions_dialog(rows: list[dict]) -> None:
    """Read-only: every flagged session, newest first, and how each is handled."""
    kit.caption(
        "Each is neutralised in memory before ranking and in the backtest, by rescaling "
        "the history before it. Stored prices are never edited, so a later correction "
        "from the provider is not applied twice."
    )
    kit.caption(
        "A split or bonus should have been adjusted away by the data provider and was not; "
        "re-fetching fixes it. A possible demerger matches no standard ratio; providers "
        "generally don't adjust for these because the parent's price genuinely falls while "
        "shareholders receive stock in the new entity."
    )
    render_saas_table(pd.DataFrame(rows))


def _freshness_table() -> None:
    """Every source's latest date and whether it is current: the one place to check."""
    items = freshness_or_unknown("Configuration")
    if not items:
        return
    rows = [{
        "Source": str(i["label"]),
        "Latest": str(i["as_of"]) + (f" · {i['coverage']}" if i.get("coverage") else ""),
        "Age": age_phrase(i).strip(" ·()") or "current",
        "Status": "Behind" if i["stale"] else "Current",
    } for i in items]
    # On a phone each verdict reads under its date: the Status column ended past a 412 px box (S273).
    render_saas_table(pd.DataFrame(rows), narrow_under={"Latest": "Status"})
    session =next((i.get("date") for i in items if i.get("label") == "Prices" and i.get("date")), None)
    files = file_dates(session)
    if files:
        st.html('<div class="cfg-sub">Files the pages read</div>')
        # Every column on a desktop screen (1 Dec 2026, the owner: "add the column fix"): on one line each the rows
        # ran to 1,738 px in an 871 px box, with no scrollbar, so Status was never seen. "Read by" goes under the
        # file's name as a muted note and the rule wraps; every row stays in view (the frame is sized to them). On a
        # phone (owner's screenshot, 4 Dec 2026) the verdict reads under the date, so it is seen without a sideways
        # drag; the rule stays to the right (S273).
        render_saas_table(pd.DataFrame(files), wrap=("Its rule",), note_under={"File": "Read by"},
                          narrow_under={"Latest": "Status"})
        st.caption("Each file against the prices’ session, by its own rule: how many sessions late it may be, and why. "
                   "A page that reads a late file says where its figure ends.")


_DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "data")
DAILY, MONTHLY, WEEKLY = _datasets.DAILY, _datasets.MONTHLY, _datasets.WEEKLY
# Dated by a month, not a day: shown as "Oct 2026", not as the month's first day.
_MONTH_DATED = ("month", "book_month", "through")

# Staleness audit, 21 Nov 2026 (S164): the freshness table listed four sources, all current, and left out every
# file that lagged. Each file a page reads, its date, and its rule: the `page` rows of src/core/datasets.py (S248),
# which the night catch-up reads too. (name, file under data/, read by, how its date is read, kind, sessions it may
# lag, the rule in words.)
def _under_data(file: str) -> str:
    return os.path.join(*file.split("/")[1:]) if file else ""


# The eighth field: the file a freeze moves its rows into, under data/ ("" for most), S294.
FILE_RULES: list[tuple[str, str, str, str, str, int, str, str]] = [
    (d.name, _under_data(d.file), d.readers, d.how, d.kind, d.lag, d.why, _under_data(d.frozen_into))
    for d in _datasets.DATASETS if d.page
]


def _file_date(path: str, how: str, frozen: str | None = None):
    """The last date a file holds (with the file a freeze moves its rows into), or None when it is missing or
    unreadable."""
    return _datasets.read_date(_pack(path), how, _pack(frozen) if frozen else None)


def _sessions_between(start: pd.Timestamp, end: pd.Timestamp) -> int:
    """NSE sessions after `start` up to `end`: 0 when the file is on the session."""
    return _datasets.sessions_between(start, end)


def file_dates(session, root: str | None = None) -> list[dict]:
    """One row per file a page reads: its last date, its rule and whether it keeps it, against `session`
    (the prices' date). Empty without a session."""
    if session is None or pd.isna(pd.Timestamp(session)):
        return []
    session = pd.Timestamp(session).normalize()
    rows = []
    for name, file, readers, how, kind, lag, why, frozen in FILE_RULES:
        path = os.path.join(root or _DATA, file)
        frozen = os.path.join(root or _DATA, frozen) if frozen else None
        if file == os.path.join("nse_prices", "closes.parquet") and root is None and not os.path.exists(path):
            # Not in git (.gitignore): the app reads the published copy, so that copy is dated (S224 (f)).
            from src.loaders.nse_prices import closes_path
            found = closes_path()
            path = str(found) if found is not None else path
        last = _file_date(path, how, frozen)
        if last is None or pd.isna(last):
            latest, status = "Not on this server", "Not checked"
        elif kind == MONTHLY:
            # Finished months: the last month-end before the session's month, or the one before it until the
            # month's job has run (the 6th).
            months = (session.to_period("M") - last.to_period("M")).n
            allowed = _datasets.months_allowed(lag, session)
            latest = f"{last:%b %Y}" if how in _MONTH_DATED else _fmt.date(last)
            status = "Within its rule" if months <= allowed else "Behind its rule"
        elif kind == WEEKLY:
            days = (session - last).days
            latest = _fmt.date(last)
            status = "Within its rule" if days <= lag else f"{days} days old, behind its rule"
        else:
            behind = _sessions_between(last, session)
            latest = _fmt.date(last)
            status = ("On the session" if behind == 0 else
                      f"{behind} session{'s' if behind != 1 else ''} late, within its rule" if behind <= lag else
                      f"{behind} session{'s' if behind != 1 else ''} late, behind its rule")
        rule = ("On the session" if kind == DAILY and lag == 0 else
                f"Up to {lag} session{'s' if lag != 1 else ''} late" if kind == DAILY else
                f"Up to {lag} days old" if kind == WEEKLY else
                "The last finished month") + f". {why[0].upper()}{why[1:]}."
        rows.append({"File": name, "Read by": readers, "Latest": latest, "Its rule": rule, "Status": status})
    return rows


def _sync_time_ist(iso, text) -> datetime | None:
    """A sync stamp in IST, or None when there is none.

    The writer (indices_loader.sync_official_nse_indices) stores UTC with the zone written since S264 C01-020;
    before that it stored `datetime.now()` with no zone, on UTC machines (GitHub's runners, the app's
    container). So a stamp with a zone is converted as it stands, and one with no zone, as the published file
    still holds until the next sync, is read as UTC; both are shown in IST, labelled, as the rest of the
    site's times are (S264 C01-020, C02-008). The ISO `timestamp` is read first; the "02 Dec 2026, 14:33"
    text is the fallback."""
    t = None
    for raw, fmt in ((iso, None), (text, "%d %b %Y, %H:%M")):
        if not raw:
            continue
        try:
            t = datetime.fromisoformat(str(raw)) if fmt is None else datetime.strptime(str(raw), fmt)
            break
        except ValueError:
            continue
    if t is None:
        return None
    return (t if t.tzinfo else t.replace(tzinfo=UTC)).astimezone(INDIA_TZ)


def system_options(nano_list: bool, n1000: bool, today=None) -> list[str]:
    """The systems the selector offers: the 750; the 1000 once NSE's list is on disk; Nano and Combined once their
    list is. Combined is offered until its record ends (December 2026, S198 (e) D4); its record stays on Portfolio."""
    return [s for s in SYSTEMS if s == SYSTEM_750 or (s == SYSTEM_1000 and n1000)
            or (s in (SYSTEM_NANO, SYSTEM_COMBINED) and nano_list and not retired(s, today))]


def _section_data_sync(sync_meta: dict, tot_stk: int, engine_stocks: int) -> None:
    sync_ok = sync_meta.get("last_attempt_ok")
    attempt_at = _sync_time_ist(sync_meta.get("last_attempt_timestamp"), sync_meta.get("last_attempt"))
    last_attempt = None if attempt_at is None else f"{_fmt.date(attempt_at)}, {attempt_at:%H:%M} IST"
    attempt_fetched = sync_meta.get("last_attempt_fetched")
    attempt_errors = sync_meta.get("last_attempt_errors") or {}

    synced_at = _sync_time_ist(sync_meta.get("timestamp"), sync_meta.get("last_synced"))
    # "2 Dec 2026" at "20:03 IST": the site writes "7 Nov 2026", not the stored "07 Nov 2026" (F5).
    sync_day = "Never synced" if synced_at is None else _fmt.date(synced_at)
    sync_time = "" if synced_at is None else f"{synced_at:%H:%M} IST"
    tiles = [
        kit.Reading("Last synced", sync_day, f"at {sync_time}" if sync_time else ""),
        # Each count says what it counts (audit F12): the header's Universe
        # is the ranked figure; the index lists can hold a few more names.
        kit.Reading("In the index files", f"{tot_stk:,}", "unique stocks across the synced lists"),
    ]
    if engine_stocks != tot_stk:
        tiles.append(kit.Reading("Ranked now", f"{engine_stocks:,}",
                                 f"the header's Universe: members with {MIN_OBSERVATIONS}+ days of prices"))
    kit.readings(tiles, "Index sync")
    _freshness_table()
    if sync_ok is False:
        kit.note(
            f"The last sync ({last_attempt or 'time unknown'}) did not complete.",
            f"It fetched {attempt_fetched if attempt_fetched is not None else '?'} index "
            f"file(s) and {len(attempt_errors)} failed; the figures above are from the "
            "last complete sync.",
            kind="warning",
        )

    # Owner, 2026-09-27: three systems in one app; every page follows this.
    # Owner, 21 Nov 2026 (S175): four. Nifty 1000 is offered once its list is on disk.
    nano = membership_summary()
    n1000 = os.path.exists(NIFTY_1000_PATH)
    options = system_options(bool(nano), n1000)
    count = f"{nano.get('count', '?')} stocks · " if nano else ""
    # Nano's rule in words follows its newest list: ₹2,000 Cr outside the 750, from the first Ultra Nano Cap list
    # ₹1,000 Cr outside the Nifty 1000 (extra_universe.nano_terms, S198 (e)).
    terms = nano_terms(nano.get("rule", "") if nano else "")
    captions = {
        SYSTEM_750: f"Default · record since {inception(SYSTEM_750):%b %Y}",
        SYSTEM_1000: (f"NSE's Nifty 1000: the 750 plus {NANOCAP_250_NAME} (our name for NSE's other "
                      f"250; not an index NSE publishes) · record from {inception(SYSTEM_1000):%b %Y}, "
                      f"{inception(SYSTEM_1000):%B} reconstructed"),
        SYSTEM_NANO: f"{terms['rule'][:1].upper()}{terms['rule'][1:]} · {count}record from {inception(SYSTEM_NANO):%b %Y}",
        SYSTEM_COMBINED: f"The 750 and > {_FLOOR}, ranked together · record from {inception(SYSTEM_COMBINED):%b %Y}",
    }
    combined = (f"; Combined ranks the 750 and > {_FLOOR} as one list" if SYSTEM_COMBINED in options else "")
    current = system_param.current()
    chosen = st.segmented_control(
        "System", options,
        default=current if current in options else options[0],
        required=True,
        format_func=SYSTEM_NAMES.get,
        key="cfg_system_radio",
        help="Every page follows this choice. Nifty 1000 is NSE's index, the 750 and 250 more. "
             f"{terms['name']} is every stock of {terms['rule']}, fixed at each "
             "month-end" + (f" (list of {nano.get('as_of')})" if nano else "")
             + f", ranked among themselves{combined}.",
    ) or (current if current in options else options[0])
    st.caption(captions[chosen])
    if chosen != current:
        st.session_state["cfg_system"] = chosen
        st.rerun()

    # Which indices feed the ranking. Chosen first, synced second.
    available_indices = list(INDICES_URLS.keys())
    curr_indices = st.session_state.get("cfg_indices", list(DEFAULT_INDICES))
    new_indices = st.multiselect(
        "Indices to rank",
        available_indices,
        default=curr_indices,
        format_func=str.title,
        key="cfg_indices_multiselect",
    )
    if new_indices != curr_indices:
        st.session_state["cfg_indices"] = new_indices
        st.session_state.pop("data_loaded_key", None)
        st.rerun()

    if st.button(f"Index files on disk ({len(INDICES_LOCAL)})", type="tertiary",
                 icon=":material/folder_open:", key="dlg_cfg_index_files"):
        _index_files_dialog()

    # Both buttons act for the whole site (they clear the shared caches), so a
    # visitor does not see them (owner, 8 Nov 2026). The owner opens
    # Configuration with ?owner=<OWNER_KEY>, the key set in the app's secrets;
    # with no key set they show to nobody, and the nightly jobs keep the data fresh.
    if not owner_mode():
        return
    with st.container(horizontal=True, vertical_alignment="center", key="cfg_sync_row"):
        if st.button("Sync from niftyindices.com", type="primary", key="btn_sync_indices",
                     help="Fetch the latest official constituent lists. One sync at a time, "
                          "app-wide."):
            _wait = _claim_global_refresh()
            if _wait:
                _refused_refresh(_wait)
            else:
                with st.status("Syncing NSE constituents…", expanded=True) as _sync_status:
                    _sync_status.write("Downloading index CSV files from niftyindices.com…")
                    res = sync_official_nse_indices(force=True)
                    st.session_state["force_refresh"] = True
                    st.session_state.pop("data_loaded_key", None)
                    st.cache_data.clear()
                    st.cache_resource.clear()  # the shared price frames (app.py _shared)
                    if res.get("last_attempt_ok"):
                        n = res["total_stocks"]
                        _sync_status.update(
                            label=f"Synced {n} constituents successfully",
                            state="complete",
                            expanded=False,
                        )
                    else:
                        fetched = res.get("last_attempt_fetched", 0)
                        errors = len(res.get("last_attempt_errors") or {})
                        _sync_status.update(
                            label=f"Sync incomplete — {fetched} downloaded, {errors} failed",
                            state="error",
                            expanded=False,
                        )
                    st.rerun()
        if st.button("Clear cached files", type="secondary", key="btn_purge_cache",
                     help="Drop the cached prices and index lists and load them again."):
            _wait = _claim_global_refresh()
            if _wait:
                _refused_refresh(_wait)
            else:
                st.session_state["force_refresh"] = True
                st.session_state.pop("data_loaded_key", None)
                st.cache_data.clear()
                st.cache_resource.clear()  # the shared price frames (app.py _shared)
                from src.core import disk_memo
                disk_memo.clear("resolved_prices", "daily_history")   # and their copies on disk (S304 A)
                st.rerun()



def _sync_all_row() -> None:
    """Owner only, at the foot of the page: start the night catch-up now (S249). It starts only the jobs whose files
    are behind, one chain at a time (src/core/sync_all.py)."""
    from src.core import sync_all
    from src.core.config import PRICE_SNAPSHOT_REPO

    try:
        token = str(st.secrets.get("GITHUB_DISPATCH_TOKEN", "") or "")
    except Exception:  # noqa: BLE001 - no secrets file
        token = ""
    with st.container(key="cfg_sync_all"):
        pressed = st.button("Sync everything behind", type="tertiary", icon=":material/sync:", key="btn_sync_all",
                            disabled=not token,
                            help="Starts the nightly jobs whose files are behind, prices first, one after another. "
                                 "A job already running is left to finish; the track record is never started.")
        if not token:
            st.caption("Needs GITHUB_DISPATCH_TOKEN in the app’s secrets: this repository, Actions read and write.")
        if pressed:
            wait = sync_all.claim()
            if wait:
                kit.note("Started moments ago.", f"Try again in {max(1, round(wait / 60))} min.", kind="info")
            else:
                ok, said = sync_all.start(token, PRICE_SNAPSHOT_REPO)
                if ok:
                    kit.note("Started.", said, kind="info")
                    st.caption(f"[What it started]({sync_all.RUNS_URL.format(repo=PRICE_SNAPSHOT_REPO)})")
                else:
                    kit.note("The sync could not start.", said, kind="warning")


def owner_mode() -> bool:
    """True when the page was opened with the owner's key (?owner=<OWNER_KEY>).

    The key is taken out of the address bar once read, and a match is kept for the session, so it does not stay
    in the browser's history of later pages or go out in a copied link (S264 C08-034; OWASP: no secrets in URLs).
    The first request still carries it; a sign-in in place of the key is the owner's call."""
    import hmac
    if st.session_state.get(_OWNER_STATE):
        return True
    try:
        key = str(st.secrets.get("OWNER_KEY", "") or "")
    except Exception:  # noqa: BLE001 - no secrets file: nobody is the owner
        key = ""
    given = str(st.query_params.get("owner", "") or "")
    if given:
        try:
            del st.query_params["owner"]
        except (KeyError, AttributeError):  # already gone, or no URL to edit (a bare script run)
            pass
    ok = bool(key) and hmac.compare_digest(given, key)
    if ok:
        st.session_state[_OWNER_STATE] = True
    return ok


_OWNER_STATE = "_cfg_owner_ok"


# The five lookback windows, their canonical keys, and the documented default
# for each. One list so the pill, the sliders and the reset button cannot drift.
_WINDOWS: list[tuple[str, str, float]] = [
    ("1M", "cfg_w1", DEFAULT_LOOKBACK_WEIGHTS[0]),
    ("3M", "cfg_w2", DEFAULT_LOOKBACK_WEIGHTS[1]),
    ("6M", "cfg_w3", DEFAULT_LOOKBACK_WEIGHTS[2]),
    ("9M", "cfg_w4", DEFAULT_LOOKBACK_WEIGHTS[3]),
    ("12M", "cfg_w5", DEFAULT_LOOKBACK_WEIGHTS[4]),
]

# What each window measures, shown as its slider's tooltip. Every window runs
# from its calendar start to the latest close; none skips the latest month.
# Session counts are approximate because the windows are calendar-anchored.
_WINDOW_HELP = {
    "1M": "1 calendar month to the latest close, about 21 sessions. "
          "Recent acceleration; noisy on its own.",
    "3M": "3 months to the latest close, about 63 sessions. The main swing of a "
          "trend; more weight favours fast breakouts.",
    "6M": "6 months to the latest close, about 126 sessions. An established trend.",
    "9M": "9 months to the latest close, about 189 sessions. Persistence; more "
          "weight favours slow, persistent trends.",
    "12M": "12 months to the latest close (about 250 sessions). The long base; "
           "guards against spikes.",
}


def _section_momentum_signal() -> None:
    # Resolve once, and hand the SAME numbers to the pill and to the sliders.
    # Reading them separately is what let the two disagree on screen.
    current = {key: resolve(key, default, lo=0.0, hi=1.0)
               for _label, key, default in _WINDOWS}
    raw_w = [current[key] for _label, key, _d in _WINDOWS]
    tot_w = sum(raw_w)
    # All-zero falls back to what app.py actually ranks on -- the documented
    # defaults -- not an equal split the ranking never uses.
    _fallback = [float(w) for w in DEFAULT_LOOKBACK_WEIGHTS]
    norm_w = (
        [w / tot_w for w in raw_w] if tot_w > 0
        else [w / sum(_fallback) for w in _fallback]
    )

    # The split as a bar, labelled. "Weight vector:" is also what the
    # production QA probe reads back off the page, so the wording stays.
    # Ink only, one step per window (Ledger: colour is kept for up and down).
    shades = ("var(--c-rule)", "var(--c-rule_strong)", "var(--c-muted)", "var(--c-text_2)", "var(--c-ink)")
    segs = "".join(
        f'<span style="width:{w * 100:.2f}%;background:{c};color:{"var(--c-ink)" if i < 2 else "var(--c-white)"}">'
        f"{html.escape(lbl)} {w:.0%}</span>"
        for i, ((lbl, _k, _d), w, c) in enumerate(zip(_WINDOWS, norm_w, shades)) if w > 0
    )
    st.html(
        '<div class="cfg-wbar-h">How the score weighs each window · Weight vector: '
        + " · ".join(f"{w:.0%}" for w in norm_w)
        + f'</div><div class="cfg-wbar">{segs}</div>'
    )

    if st.button("Reset to defaults (weights only)", key="cfg_w_reset",
                 help="Puts the five window weights back to the defaults; the indices and other settings stay as they are."):
        # Write the mirror and DROP the widget's own state, so the sliders read
        # the restored value on the next run. Writing the widget key instead is
        # legal only above the widget, and was the shape that crashed the tab.
        for _label, key, default in _WINDOWS:
            remember(key, float(default))
            forget(key)
        st.rerun()

    wc = st.columns(5, vertical_alignment="top")
    for col, (label, key, _default) in zip(wc, _WINDOWS):
        # Hand the widget an EXPLICIT value. Relying on session state alone is
        # what produced the reported defect: measured against the live app on
        # 2026-09-11, these five were the only sliders in the whole DOM without
        # one, and the only five rendering at their minimum -- 0.00 beside a
        # pill reading the correct weights from the same state. The Backtest
        # tab's five, identical in range and step but given a value, were
        # correct in the same frame.
        shown = col.slider(
            label, min_value=0.0, max_value=1.0,
            value=float(current[key]), step=0.05, key=key, help=_WINDOW_HELP[label],
        )
        # Record it where eviction cannot reach it, so a visit to another page
        # no longer reverts a reader's own weights to the defaults.
        remember(key, float(shown))
        current[key] = float(shown)

    # A vector that sums to zero cannot rank anything. Say so and leave the
    # controls alone: the previous repair wrote `st.session_state[key]` AFTER
    # the slider existed, which raises StreamlitWidgetAlreadyInstantiatedError
    # and took the entire Configuration tab down for anyone who dragged all
    # five to zero. `app.py` ranks on the documented defaults meanwhile, and
    # says so there too.
    if sum(current.values()) <= 0:
        kit.note(
            "All five lookback weights are zero, which cannot rank anything.",
            "Ranking is using the documented defaults "
            f"({' · '.join(f'{w:.0%}' for w in DEFAULT_LOOKBACK_WEIGHTS)}) "
            "until you set one: press Reset to defaults above.",
            kind="warning",
        )

    kit.caption("Weights are normalised to 100%.")


# The Portfolio limits widgets (the Backtest's caps and floor) read their defaults
# and ranges from risk_settings.RISK. Same reason as the weight sliders: Streamlit
# evicts the state of a widget a run did not draw (a run of another page), and a
# slider with a key but no value then falls back to its `min_value`. Here that is
# silently DESTRUCTIVE rather than merely visible -- a 30% sector cap would come
# back as 15% and a 5% stock cap as 2%, both of them plausible numbers that now
# genuinely bind the backtest. (The model book on Portfolio and Actions is pinned
# to the record's limits and reads none of these.)
# Volatility targeting was removed (owner, 12 Oct 2026): no page used it.
_risk = risk_settings.risk
_SC, _STC, _LFV = (risk_settings.RISK[k][1:] for k in ("cfg_sc", "cfg_stc", "cfg_lfv"))


def _section_portfolio_risk() -> None:
    # Same exposure as the weight sliders, and worse in consequence: an evicted
    # weight comes back as an obvious 0.00, but an evicted cap comes back as a
    # PLAUSIBLE number -- a 30% sector cap as 15%, a 5% stock cap as 2% -- and
    # both genuinely bind the backtest. Every widget below is handed an
    # explicit resolved value and mirrored afterwards.
    # The medium gap: on a phone the two sliders stack, and the large one left 63 px between them (PAGE_DESIGN, S273).
    lc, rc = st.columns(2, gap="medium", vertical_alignment="top")
    new_sc = lc.slider(
        "Most in one sector (%)", min_value=_SC[0], max_value=_SC[1], step=5,
        value=_risk("cfg_sc"), key="cfg_sc",
    )
    remember("cfg_sc", int(new_sc))
    new_stc = rc.slider(
        "Most in one stock (%)", min_value=_STC[0], max_value=_STC[1], step=1,
        value=_risk("cfg_stc"), key="cfg_stc",
    )
    remember("cfg_stc", int(new_stc))
    if new_stc > new_sc:
        kit.note(f"The stock cap ({new_stc}%) is above the sector cap ({new_sc}%).",
                 "No book can satisfy both; lower the stock cap.", kind="warning")
    else:
        # The Backtest's holdings count (20 unless the reader changed it): the
        # caps act there. A cap at or below 1/n admits one fully invested book.
        n_hold = int(st.session_state.get("bt_top_n") or rs.rule("cfg_r_top_n"))
        if new_stc * n_hold <= 100:
            kit.note(
                f"At {new_stc}% per stock and {n_hold} backtest holdings, every stock sits at the cap.",
                "Equal weight and inverse volatility then give the same book. Raise it to "
                f"{100 // n_hold + 2}% or more for the weighting to matter.",
                kind="warning",
            )

    # Owner, 2026-09-27: off by default; every system; the track record's
    # pinned configuration never uses it (src/engine/liquidity.py).
    st.html('<div class="cfg-rule"></div>')
    new_lf = st.toggle(
        "Liquidity floor",
        value=_risk("cfg_lf"), key="cfg_lf",
        help="A stock whose 20-day average traded value (close × volume) is below "
             "the floor is not bought at a Backtest rebalance.",
    )
    remember("cfg_lf", bool(new_lf))
    new_lfv = st.number_input(
        "Floor (₹ Cr a day)", min_value=_LFV[0], max_value=_LFV[1], step=1,
        value=int(_risk("cfg_lfv")), key="cfg_lfv", disabled=not new_lf, width=220,
    )
    remember("cfg_lfv", int(new_lfv))


# What the backtests of 28 Nov 2026 found for each rule (TODO S243; docs/archive/INDICATOR_SEARCH_2026-11-28.md).
# Nifty 500 as it stood, Jan 2010 - Nov 2026, the record's other settings; "every universe and size" = the 7
# Backtest universes x 20 / 25 / 30 holdings (21 runs). In-sample: each rule was found on this same history.
_RESEARCH_NOTES: list[tuple[str, str, str, str, str]] = [
    ("Loose exits", "To keep: EMA 200, top 90",
     "24.4% a year against 18.8%, ahead in both halves; trades 23% of the book a month against 40%; "
     "max drawdown −36.8% against −38.7%; under the six-monthly reset +5.3 pts, and +5.1 to +5.3 pts after tax",
     "Ahead in 21 of 21, median +2.4 pts a year; max drawdown deeper in 11",
     "Recorded forward as a shadow book from December 2026"),
    ("Skip the latest 5 days", "Leave out the latest sessions: 5",
     "23.1% a year (+4.3 pts), ahead in both halves; 0.5 to 0.7 pts of the gain goes in tax",
     "Ahead in 11 of 21, median +0.1 pts: the gain is the Nifty 500's and Nifty Total Market's at 20 holdings",
     "Recorded forward as a shadow book from December 2026"),
    ("Loose exits + skip 5", "Both of the above",
     "27.5% a year (+8.7 pts); skip 5 adds +1.7 pts to loose exits in 2010-17",
     "Ahead in 21 of 21, median +2.8 pts a year",
     "Recorded forward as a shadow book from December 2026"),
    ("25 or 30 holdings", "Holdings; keep within about 4.5 times them",
     "Today's rules 20.0% / 20.8% a year at 25 / 30; with loose exits 25.1% / 25.0% (20: 24.4%)",
     "Loose exits ahead at every size",
     "Not adopted. 30 names spread the risk at about the same return"),
    ("No 1-month window", "Momentum score: 1M weight 0 (this also changes your ranks)",
     "+1.0 pts alone; across the 16 combinations tried +0.0 (2010-17 +0.7, 2018-26 −0.5)",
     "Nifty Total Market 2022-26: +2.1 pts",
     "Not adopted: no effect over 16 years"),
    ("Sector cap 30%", "Portfolio limits: most in one sector 30%",
     "+0.9 pts a year; with skip 5, −0.3", "Not run", "Not adopted"),
    ("Keep within 30% of the 52-week high", "To keep: within 30% of the 52-week high",
     "No change", "Not run", "Not adopted"),
    ("No new buy above the upper Bollinger band", "Not a setting",
     "+2.6 pts alone; on top of skip 5 +0.8, but −0.6 in 2018-26", "Not run",
     "Dropped: fails the later half"),
    ("3-month return above 0 to buy", "Not a setting",
     "+0.1 pts; blocks 1.6% of buys", "Not run", "Dropped: no effect"),
    ("Daily stop at −15%, from the buy or trailing", "Not a setting (the Backtest acts monthly)",
     "−2.0 / −2.8 pts a year; max drawdown 3 pts shallower", "Not run", "Dropped: costs more than it saves"),
    ("Relative strength against the index, and its Supertrend", "Not a setting",
     "As a buy or keep filter: nothing (it points the wrong way, t −2.3); as a daily sell: −8.5 to −12 pts a year "
     "with cash earning 6.5%, though max drawdown is 3 to 12 pts shallower",
     "Not run", "Dropped"),
    ("Switching rules by market state", "Not a setting",
     "Skip 5 and the Bollinger block earn their gain in rising, broad, calm markets and hurt in none",
     "Not run", "Dropped: switching would change little"),
]


def _set_rules() -> None:
    """The one-click sets: write every rule, then clear the choice so the same set can be picked again."""
    name = st.session_state.get("cfg_r_preset")
    if name in rs.PRESETS:
        rs.apply(rs.PRESETS[name])
    st.session_state["cfg_r_preset"] = None


def _rule_input(col, label: str, key: str, step, *, placeholder: str | None = None, help: str | None = None):
    """One rule's box, handed its resolved value and mirrored after (see widget_state)."""
    _d, lo, hi = rs.RULES[key]
    as_int = isinstance(step, int)
    v = rs.rule(key)
    shown = col.number_input(
        label, min_value=lo, max_value=hi, value=(None if v is None else (int(v) if as_int else float(v))),
        step=step, key=key, placeholder=placeholder, help=help)
    remember(key, shown)
    return shown


def _section_rules() -> None:
    now = rs.rules()
    match = next((n for n, vals in rs.PRESETS.items() if {**rs.live(), **vals} == now), None)
    st.pills("Set every rule to", list(rs.PRESETS), selection_mode="single", key="cfg_r_preset",
             on_change=_set_rules,
             help="The live rules, or a shadow book's: the books recorded forward on Portfolio. A shadow is "
                  "recorded on the live universe; here its rules start the Backtest on whichever universe you pick.")
    kit.caption(f"Now: {match}." if match else "Now: your own rules (" + "; ".join(rs.changed()) + ").")

    c1, c2 = st.columns(2)
    _rule_input(c1, "Holdings", "cfg_r_top_n", 1)
    _rule_input(c2, "Keep a holding while its rank is within the top", "cfg_r_keep", 1,
                help="A stock already held is sold only when it ranks below this. Below the number of "
                     "holdings it is raised to it.")
    b, k = st.columns(2)
    b.caption("To buy")
    k.caption("To keep holding (blank = same as buy)")
    _rule_input(b, "Close above its EMA of (sessions)", "cfg_r_ema", 1, help=f"The live rule is {int(_CFG['ema_period'])}.")
    _rule_input(k, "Close above its EMA of (sessions) ", "cfg_r_exit_ema", 1, placeholder="same as buy",
                help="A holding is sold when its close falls below this average.")
    _rule_input(b, "Within this % of its 52-week high", "cfg_r_52w", 0.5, help=f"The live rule is {_GAP}.")
    _rule_input(k, "Within this % of its 52-week high ", "cfg_r_exit_52w", 0.5, placeholder="same as buy",
                help="A holding is sold when its close is further than this below its 52-week high.")
    _rule_input(b, "Within this % of its all-time high", "cfg_r_ath", 0.5, placeholder="no rule",
                help=f"All-time high = the highest close on file up to each signal date, since {LONG_FILE_FROM.year}.")
    _rule_input(k, "Within this % of its all-time high ", "cfg_r_exit_ath", 0.5, placeholder="same as buy")
    _rule_input(st, "All-time-high rule: years of prices on file before it applies", "cfg_r_ath_years", 0.5,
                help=f"The price history starts in {LONG_FILE_FROM:%b %Y}, so a stock trading before then may have its real "
                     "peak earlier; it is held to the rule only after this many years on file.")
    s1, s2 = st.columns([2, 1])
    score = s1.radio("Score each lookback window by", list(rs.SCORES), key="cfg_r_score", horizontal=True,
                     index=list(rs.SCORES).index(rs.rule("cfg_r_score")),
                     format_func=lambda m: {"sharpe": "Sharpe", "return": "Plain return"}[m]
                     + (" (the live rule)" if m == rs.RULES["cfg_r_score"][0] else ""))
    remember("cfg_r_score", score)
    _rule_input(s2, "Leave out the latest sessions (days)", "cfg_r_skip", 1,
                help="The score is read this many sessions before each signal day; the rules and the purchase "
                     f"stay on the signal day. The live rule is {rs.RULES['cfg_r_skip'][0]}.")
    kit.caption("The Backtest opens on these rules, and a run can still change them there. The ranks, the model "
                "book and the track record keep the live rules.")

    with st.expander("What the backtests found for each rule (28 Nov 2026)", icon=":material/science:"):
        kit.caption("Nifty 500 as it stood, Jan 2010 to Nov 2026, 20 holdings, the live rules otherwise. Every "
                    "universe and size: the seven Backtest universes at 20, 25 and 30 holdings. Each rule was "
                    "found on this same history, so each figure flatters it; the shadow books test them on months "
                    "to come, and a gain of 2 to 5 pts a year takes 6 years or more of them to tell from luck. "
                    + _fmt.PTS_NOTE)
        # Text blocks, not a table: five columns of sentences do not fit a phone (S237's table rule).
        for name, how, n500, every, stands in _RESEARCH_NOTES:
            lines = [f"**{name}** · {how}.", f"Nifty 500: {n500}."]
            if every != "Not run":
                lines.append("Every universe and size: "
                             + (every if every.startswith("Nifty") else every[0].lower() + every[1:]) + ".")
            lines.append(f"*{stands}.*")
            st.markdown("  \n".join(lines))


def _day(value) -> str:
    """The log's ISO date as 1 Oct 2026; a dash when it is missing or unreadable."""
    try:
        return _fmt.date(pd.Timestamp(value))
    except (TypeError, ValueError):
        return "–"


def _section_data_health(rank_df: pd.DataFrame) -> None:
    _events = load_events()
    if not _events:
        st.success(
            "No corporate actions flagged. Every session in the price history "
            "moves within a plausible range."
        )
    else:
        _split = sum(1 for e in _events if e.get("kind") == "split/bonus")
        _other = len(_events) - _split
        kit.readings([
            kit.Reading("Corporate actions adjusted", f"{len(_events)}", "sessions, before ranking"),
            kit.Reading("Splits the provider missed", f"{_split}", "a re-fetch fixes these"),
            kit.Reading("Possible demergers", f"{_other}", "no standard ratio"),
        ], "Corporate actions")
        _rows = []
        for e in sorted(_events, key=lambda x: x.get("date", ""), reverse=True):
            _move = e.get("move")
            _rows.append(
                {
                    "Date": _day(e.get("date")),
                    "Symbol": e.get("symbol", "–"),
                    "Move": _fmt.pct(_move) if _move is not None else "–",
                    # A null ratio in the log raised TypeError on the format
                    # and took the Configuration page down.
                    "Ratio": (
                        f"{float(e['ratio']):.4f}"
                        if isinstance(e.get("ratio"), (int, float)) else "–"
                    ),
                    "Looks Like": e.get("looks_like", "–"),
                    "Kind": (
                        "Split / bonus"
                        if e.get("kind") == "split/bonus"
                        else "Possible demerger"
                    ),
                }
            )
        if st.button("All sessions, by date", type="tertiary",
                     icon=":material/table_rows:", key="dlg_cfg_sessions"):
            _spike_sessions_dialog(_rows)

    st.html('<div class="cfg-sub">Data files</div>')
    # Local copies on this server only. "Price History" (data/prices.parquet)
    # was listed here as "Missing" while prices were current: the app ranks
    # from the published price store (R2), and nothing reads that file except
    # a cold-start probe (owner, 7 Nov). It is gone from the table, the status
    # says what an absent file means, and server paths are not shown.
    # (dataset, file, what it means when the file is absent). Market caps are a
    # server cache, rebuilt from the repo's nse_market_caps.csv; the industry
    # file ships with the repo, so its absence is a real fault.
    cache_data = [
        ("Market Caps", MCAPS_FILE, "Not cached; rebuilt when needed"),
        ("TV Classification", TV_CLASSIFICATION_FILE, "Missing"),
        # NSE's four levels, from Screener.in (S189 6 (a)); the Screener and Sectors read it (S226).
        ("NSE Classification", NSE_CLASSIFICATION_FILE, "Missing"),
    ]
    cache_rows = []
    for label, path, absent in cache_data:
        exists = os.path.exists(path)
        size_mb = os.path.getsize(path) / (1024 * 1024) if exists else 0
        cache_rows.append(
            {
                "Dataset": label,
                "Local copy": "Present" if exists else absent,
                "Size": f"{size_mb:.1f} MB" if exists else "–",
                "File": os.path.basename(path),
            }
        )
    render_saas_table(pd.DataFrame(cache_rows))
    st.caption("Prices come from the published price store, not a local file; "
               "their date and coverage are in the line at the foot of the page.")



def _section(i: int):
    """One section: what it is on the left, its controls on the right."""
    anchor, title, what, reaches = _SECTIONS[i]
    box = st.container(key=f"cfgsec_{anchor.split('-')[1]}")
    left, right = box.columns([1, 2.4], gap="large")
    left.html(
        f'<div class="cfg-intro" id="{anchor}"><span>{i + 1}</span>'
        f'<h2 title="Changes: {html.escape(reaches)}">{html.escape(title)}</h2>'
        f"<p>{html.escape(what)}</p></div>"
    )
    return right


def render_config_view(rank_df: pd.DataFrame) -> None:
    """Everything that decides the ranking and the backtest, on one page."""
    sync_meta = get_sync_metadata()
    synced_stocks = sync_meta.get("total_stocks") or 0
    tot_stk = synced_stocks or len(rank_df)
    engine_stocks = len(rank_df)
    kit.page_head(
        "Configuration",
        "Changes apply as you make them. The model book on Portfolio and Actions keeps "
        "the track record's own settings.",
    )

    # What is in effect, read the same way the rest of the app reads it.
    raw_w = [resolve(key, d, lo=0.0, hi=1.0) for _l, key, d in _WINDOWS]
    tot = sum(raw_w)
    norm = [w / tot for w in raw_w] if tot > 0 else list(DEFAULT_LOOKBACK_WEIGHTS)
    is_default = all(abs(a - b) < 1e-6 for a, b in zip(norm, DEFAULT_LOOKBACK_WEIGHTS))
    indices = st.session_state.get("cfg_indices", list(DEFAULT_INDICES))
    system_note = (f" · {SYSTEM_NAMES.get(st.session_state.get('cfg_system'), '')}"
                   if st.session_state.get("cfg_system", SYSTEM_750) != SYSTEM_750 else "")
    # The weights are shown once, by the bar in Momentum score; the count of
    # corporate actions once, in Data health.
    kit.kv_line([
        # The > ₹2,000 Cr list ranks only its own stocks, not Nifty Total Market's (S193 C).
        ("Universe", f"{SYSTEM_NAMES[SYSTEM_NANO]} list" if st.session_state.get("cfg_system") == SYSTEM_NANO
         else (" + ".join(i.title() for i in indices) or "–") + system_note),
        ("Score weights", "Default" if is_default else "Yours"),
        ("Backtest rules", "Live" if not rs.changed() else "Yours"),
        ("Backtest max per stock · per sector", f"{_risk('cfg_stc')}% · {_risk('cfg_sc')}%"),
        ("Backtest liquidity floor", f"₹{_risk('cfg_lfv')} Cr" if _risk("cfg_lf") else "Off"),
    ], lead="In effect")

    st.html(
        '<nav class="cfg-index" aria-label="Sections">'
        + "".join(f'<a href="#{a}">{i + 1} · {html.escape(t)}</a>'
                  for i, (a, t, _w, _r) in enumerate(_SECTIONS))
        + "</nav>"
    )

    with _section(0):
        _section_data_sync(sync_meta, tot_stk, engine_stocks)
    with _section(1):
        _section_momentum_signal()
    with _section(2):
        _section_rules()
    with _section(3):
        _section_portfolio_risk()
    with _section(4):
        _section_data_health(rank_df)
    if owner_mode():
        _sync_all_row()

    # The page says the prices' date "is in the line at the foot of the page" (Data health), so it carries one:
    # the prices' date the header pill reads, "Data to <date> · NSE" (S173 rule 7). It had none (found 25 Nov 2026:
    # with a late source the pill drops "closes of", and the page then named no session at all).
    # Guarded as the table above is: an unguarded call here took the whole page down (S264 C08-029).
    prices = next((i for i in freshness_or_unknown("Configuration footer") if i.get("label") == "Prices"), None)
    render_data_quality_footer(as_of=prices.get("date") if prices else None)
