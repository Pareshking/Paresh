"""Where the app gets its published data: R2 first, the release files second.

The nightly jobs publish the ranking table and the Screener price history to
both R2 and the GitHub release. (The Yahoo price files once kept on the release
went with Yahoo, retired on 2 Oct 2026.) R2 is the canonical archive (owner, 2026-09-27:
"the app should use R2"), so the app asks it first, through the same
manifest-checked reader every other consumer uses: the pointer names a
revision, the manifest names the object, and the object's size and SHA-256
must match before a byte is returned.

Anything short of that -- no keys configured, R2 unreachable, a failed
integrity check -- returns None and the caller goes on to the release file
exactly as before. Which one served each file is recorded in SOURCES and in
the startup metrics, and the page footer says so.

Keys come from the environment (Streamlit exports top-level secrets as
environment variables) or from an [r2] section in the Streamlit secrets, with
the names upper- or lower-case: R2_ACCOUNT_ID, R2_ACCESS_KEY_ID,
R2_SECRET_ACCESS_KEY, R2_ENDPOINT, R2_BUCKET.
"""

from __future__ import annotations

import os
import time
from typing import Any

from src.core import startup_metrics as metrics
# Imported here, once, not inside fetch_latest: the app fetches the ranking and
# the Screener store in parallel threads, and two threads importing
# src.storage.reader for the first time at once raised _DeadlockError, so R2
# rankings fell back to the release file on every cold start (log, 7 Oct 2026).
from src.storage.r2 import R2Archive
from src.storage.reader import R2DatasetReader
from src.core import code_reload
from src.core.logger import logger

# Dataset each published file is archived under (the --dataset its workflow
# passes to scripts/r2_publish.py).
RANKINGS = "snapshots/rankings"
SCREENER_STORE = "prices/screener"

_KEYS = ("R2_ACCOUNT_ID", "R2_ACCESS_KEY_ID", "R2_SECRET_ACCESS_KEY",
         "R2_ENDPOINT", "R2_BUCKET")

# file label -> "r2" or "release", for the footer.
# Kept in code_reload.PERSISTENT: the loaders that fill it are cached, so after
# a code reload they are not run again and a fresh dict would stay empty.
# code_reload is dropped on a pull too, and keeps PERSISTENT on `sys` so that a
# pull does not start it empty (S264 C01-015). A running process can hold a copy
# of code_reload older than this file: create PERSISTENT on it rather than
# importing the name (importing it took production down with an ImportError on
# 2026-09-27).
_PERSISTENT = code_reload.__dict__.setdefault("PERSISTENT", {})
SOURCES: dict[str, str] = _PERSISTENT.setdefault("app_source.SOURCES", {})


def _from_secrets() -> dict[str, str]:
    try:
        import streamlit as st

        secrets: Any = st.secrets
        section = secrets.get("r2") or secrets.get("R2") or {}
        out = {}
        for name in _KEYS:
            short = name[3:]  # ACCOUNT_ID ...
            for cand in (name, name.lower(), short, short.lower()):
                if cand in section:
                    out[name] = str(section[cand])
                    break
            else:
                if name in secrets:
                    out[name] = str(secrets[name])
        return out
    except Exception:
        return {}


def r2_config():
    """An R2Config from the environment or the Streamlit secrets, or None."""
    from src.storage.r2 import R2Config, R2ConfigurationError

    values = {k: os.getenv(k, "").strip() for k in _KEYS}
    if not all(values.values()):
        found = _from_secrets()
        values = {k: values[k] or found.get(k, "").strip() for k in _KEYS}
    if not all(values.values()):
        return None
    try:
        return R2Config.from_values({k[3:].lower(): v for k, v in values.items()})
    except R2ConfigurationError as exc:
        logger.warning("R2 keys present but unusable (%s); using release files.", exc)
        return None


def fetch_latest(dataset: str, label: str, *, archive=None) -> bytes | None:
    """The newest verified revision of `dataset`, or None. Never raises."""
    started = time.perf_counter()
    try:
        if archive is None:
            config = r2_config()
            if config is None:
                metrics.note(f"r2_{label}", "not_configured")
                return None
            archive = R2Archive(config)
        reader = R2DatasetReader(archive)
        ref = reader.resolve_current(dataset)
        body = reader.read_bytes(ref)
    except Exception as exc:
        logger.info("R2 %s unavailable (%s: %s); using the release file.",
                    label, type(exc).__name__, exc)
        UNREACHED.add(label)
        metrics.note(f"r2_{label}", type(exc).__name__)
        return None
    # Served: a one-off failure earlier in the process no longer calls this the backup copy (S264 C02-002).
    UNREACHED.discard(label)
    metrics.note(f"r2_{label}", "ok")
    metrics.note(f"r2_{label}_as_of", ref.as_of)
    metrics.note(f"r2_{label}_s", round(time.perf_counter() - started, 2))
    return body


# Labels R2 was configured for but did not serve (unreachable, or a failed integrity check): the pages'
# foot lines say the data is the backup copy (owner, 22 Nov 2026, S174 "1 a"). No keys is not counted:
# a local or CI run never asks R2. Kept across a code reload as SOURCES is: the cached loaders keep
# serving what they read, so the note must outlive a reload too (S264 C02-002).
UNREACHED: set[str] = _PERSISTENT.setdefault("app_source.UNREACHED", set())


def unreachable() -> bool:
    return bool(UNREACHED)


def record(label: str, source: str) -> None:
    SOURCES[label] = source
    metrics.note(f"source_{label}", source)


# SOURCES outlives a code reload and the telemetry's facts do not, and a loader whose file or cache is still held
# records nothing again: Production QA's first read after a push had only the four rankings (run 51485245146,
# 24 Dec 2026). Said again when this module is loaded, which a reload does after startup_metrics (S311 F32).
for _label, _source in SOURCES.items():
    metrics.note(f"source_{_label}", _source)


def summary() -> str:
    """'R2', 'release files', or a mix, for the footer."""
    kinds = set(SOURCES.values())
    if not kinds:
        return ""
    if kinds == {"r2"}:
        return "R2"
    if kinds == {"release"}:
        return "release files"
    return ", ".join(f"{k}: {'R2' if v == 'r2' else 'release'}" for k, v in sorted(SOURCES.items()))
