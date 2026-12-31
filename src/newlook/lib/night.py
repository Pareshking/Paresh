"""The figures the nightly job made (scripts/newlook_night.py), taken from R2 instead of being made on the site's server by a visitor (S393).

Two files, each written over by the next night: `pages` (every page but the stock page, and the files their rows lie in, lib/pieces.py) and `stock`
(a finished page for every code the search knows). Each is a zip with night.json inside: under which name each page's figures were made, and the size
and SHA-256 of every part.

Figures are taken only when the name they were made under is the name the site has for them now (lib/version.py: the store, what every file holds, the
code). Anything else, no file, half a file, a damaged part, another evening, other code: None, and the site makes them itself as it did before. R2 is
asked only then, and at most once a minute.

Between new data and the night's file for it the site shows the last evening's figures under their date and makes nothing (`coming`): for up to 45
minutes from the newest data's own time, while a file is there that has the page, and only when the figures were made by today's code. In those
minutes the site's prices and its files are of two evenings, and figures made then would be of both (31 December 2026). The figures travel as JSON, never as pickles: what came over the wire is read, not run.

Read by: lib/kept.py and figures/stock.py. Written by: the job `night` in .github/workflows/app_pack.yml.
"""
from __future__ import annotations

import hashlib
import json
import threading
import time
import zipfile
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from src.core import code_reload, disk_memo
from src.core.logger import logger
from src.newlook.lib import version

KEYS = {"pages": "snapshots/newlook/pages.zip", "stock": "snapshots/newlook/stock.zip"}      # where they lie in R2
LIST = "night.json"
FORM = 1
ASK_S = 60
WAIT_S = 45                 # a second reader waits so long for the first one's download
COMING_S = 45 * 60          # the job took 12 minutes at most when it was measured, and waits for a machine
SKEW_S = 15 * 60            # this machine's clock may be so much behind the one that dated the data
_STATE: dict[str, dict] = code_reload.PERSISTENT.setdefault("newlook_night", {})
_FIRST: dict[str, tuple[str, float]] = code_reload.PERSISTENT.setdefault("newlook_night_first", {})      # page -> (a name it lacked, since when)
_LOCKS: dict[str, threading.Lock] = code_reload.PERSISTENT.setdefault("newlook_night_locks", {w: threading.Lock() for w in KEYS})


class Damaged(ValueError):
    pass


# ── the file ──────────────────────────────────────────────────────────────────

def write(path: Path, pages: dict[str, dict], parts: Iterable[tuple[str, bytes]], **about: Any) -> dict:
    """A file with `parts` (name, bytes) and `pages`: {page: {"key": the name its figures were made under, ...}}. The list goes in last, so half a
    file has none."""
    files: dict[str, list] = {}
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for name, body in parts:
            files[name] = [len(body), hashlib.sha256(body).hexdigest()]
            z.writestr(name, body, zipfile.ZIP_STORED if name.endswith(".bin") else None)
        told = {"form": FORM, **about, "pages": pages, "files": files}
        z.writestr(LIST, json.dumps(told, ensure_ascii=False))
    return told


def _part(s: dict, name: str) -> bytes:
    size, sha = s["list"]["files"][name]
    with zipfile.ZipFile(s["path"]) as z:
        body = z.read(name)
    if len(body) != size or hashlib.sha256(body).hexdigest() != sha:
        raise Damaged(f"{name} is not what the list says")
    return body


def _opened(path: Path) -> dict:
    """{path, etag, list}. `etag`: R2's own mark of a file put there whole, its MD5."""
    with open(path, "rb") as fh:
        sha = hashlib.file_digest(fh, "sha256").hexdigest()
        fh.seek(0)
        etag = hashlib.file_digest(fh, lambda: hashlib.md5(usedforsecurity=False)).hexdigest()
    if path.stem.rsplit("-", 1)[-1] != sha[:32]:
        raise Damaged("its bytes are not those it was named by")
    with zipfile.ZipFile(path) as z:
        told = json.loads(z.read(LIST))
    if told.get("form") != FORM or not isinstance(told.get("pages"), dict) or not isinstance(told.get("files"), dict):
        raise Damaged("its list is of another form")
    return {"path": path, "etag": etag, "list": told}


# ── the copy on this machine ──────────────────────────────────────────────────

def _folder() -> Path:
    return disk_memo._dir("newlook_night")


def put_in_place(which: str, path: Path) -> Path:
    """The file under the name its bytes give it, in this machine's folder."""
    with open(path, "rb") as fh:
        sha = hashlib.file_digest(fh, "sha256").hexdigest()
    at = _folder() / f"{which}-{sha[:32]}.zip"
    at.parent.mkdir(parents=True, exist_ok=True)
    path.replace(at)
    return at


def _on_disk(which: str) -> dict | None:
    for path in sorted(_folder().glob(f"{which}-*.zip"), key=disk_memo._mtime, reverse=True):
        try:
            return _opened(path)
        except Exception as exc:  # noqa: BLE001
            logger.warning("New look: the night's file %s cannot be used (%s: %s).", path.name, type(exc).__name__, exc)
            path.unlink(missing_ok=True)
    return None


def _archive() -> Any:
    from src.loaders import app_source
    from src.storage.r2 import R2Archive
    config = app_source.r2_config()
    return None if config is None else R2Archive(config)


def _fetch(which: str, s: dict, archive: Any) -> dict | None:
    """R2's file when it is another than the one held (or refused) here; None when there is nothing new."""
    from botocore.exceptions import ClientError
    try:
        head = archive.head(KEYS[which])
    except ClientError as exc:
        if exc.response.get("ResponseMetadata", {}).get("HTTPStatusCode") == 404:
            return None
        raise
    etag, size = str(head.get("ETag", "")).strip('"'), int(head.get("ContentLength", -1))
    if etag in (s.get("etag"), s.get("refused")):
        return None
    started = time.perf_counter()
    path = archive.get_file(KEYS[which], _folder() / f".{which}.coming")
    try:
        if path.stat().st_size != size:
            raise OSError("only part of it came")       # asked for again in a minute
        s["refused"] = etag                             # a bad file is not: until it has proved itself
        new = _opened(put_in_place(which, path))
        if new["etag"] != etag:
            raise Damaged("its bytes are not those R2 told of")
    finally:
        path.unlink(missing_ok=True)
    logger.info("New look: the night's %s fetched, %.1f MB in %.1f s.", which, size / 1e6, time.perf_counter() - started)
    return new


def _sweep(which: str, *keep: Path | None) -> None:
    """The file before stays: another reader may be in it."""
    for path in _folder().glob(f"{which}-*.zip"):
        if path not in keep:
            path.unlink(missing_ok=True)


def _name(s: dict, page: str) -> str | None:
    return ((s.get("list") or {}).get("pages", {}).get(page) or {}).get("key")


def _file(which: str, page: str, key: str, ask: bool = True, hold: bool = True) -> dict | None:
    """The file here whose figures of `page` are of `key`; R2 is asked when ours are not. `ask` False: only what is on this machine; `hold`
    False: nor is another reader's question waited for."""
    s = _STATE.setdefault(which, {})
    if _name(s, page) == key:
        return s
    if not _LOCKS[which].acquire(timeout=WAIT_S if hold else 0):
        return None
    try:
        s = _STATE[which]
        if _name(s, page) == key:
            return s
        if not s.get("looked"):
            s = _STATE[which] = {**s, **(_on_disk(which) or {}), "looked": True}
        if ask and _name(s, page) != key and (s.get("asked") is None or time.monotonic() - s["asked"] >= ASK_S):
            s["asked"] = time.monotonic()
            archive = _archive()
            new = None if archive is None else _fetch(which, s, archive)
            if new is not None:
                before = s.get("path")
                s = _STATE[which] = {**s, **new, "refused": None}
                _sweep(which, new["path"], before)
        return s if _name(s, page) == key else None
    except Exception as exc:  # noqa: BLE001 - the site makes the figures itself
        logger.warning("New look: the night's %s could not be read (%s: %s).", which, type(exc).__name__, exc)
        return None
    finally:
        _LOCKS[which].release()


def _drop(which: str, s: dict, exc: Exception) -> None:
    logger.warning("New look: the night's %s is damaged here and no longer used (%s: %s).", which, type(exc).__name__, exc)
    if isinstance(exc, FileNotFoundError):      # swept or cleared under us; it may be fetched again
        _STATE[which] = {"looked": True, "asked": s.get("asked")}
    else:
        _STATE[which] = {"looked": True, "asked": s.get("asked"), "refused": s.get("etag")}
        s["path"].unlink(missing_ok=True)


# ── what the pages ask ────────────────────────────────────────────────────────

def take(page: str, key: str, ask: bool = True, hold: bool = True) -> dict | None:
    """The page's figures made under exactly this name, with their files put in place; None when there are none. `ask`, `hold`: _file."""
    s = _file("pages", page, key, ask, hold)
    return None if s is None else _taken(s, page)


def _taken(s: dict, page: str) -> dict | None:
    try:
        data = json.loads(_part(s, f"{page}.json"))
        _put(s, page)
    except Exception as exc:  # noqa: BLE001
        _drop("pages", s, exc)
        return None
    logger.info("New look: the figures of %s are the night's.", page)
    return data


def last(page: str, code: str, after: str = "") -> tuple[str, dict] | None:
    """(name, figures) of the evening the file on this machine is of, when today's code made them and they are of a later day than `after`."""
    s = _STATE.get("pages") or {}
    about = ((s.get("list") or {}).get("pages") or {}).get(page) or {}
    if about.get("code") != code or str(about.get("as_of") or "") <= after:
        return None
    data = _taken(s, page)
    return None if data is None else (about["key"], data)


def coming(page: str, key: str) -> bool:
    """Whether the night's figures of `page` for the data the site holds now can still be on their way. Not when there is no file at all or it
    lacks the page, nor 45 minutes after the newest data was published, nor 45 minutes after this name was first missed here, whatever a clock says."""
    if page not in ((_STATE.get("stock" if page == "stock" else "pages") or {}).get("list") or {}).get("pages", {}):
        return False
    first = _FIRST.get(page)
    if first is None or first[0] != key:
        first = _FIRST[page] = (key, time.monotonic())
    if time.monotonic() - first[1] >= COMING_S:
        return False
    newest = version.newest()
    return newest is None or -SKEW_S <= time.time() - newest < COMING_S


def files(page: str, key: str) -> None:
    """The files of a page's rows, put in place again (a new checkout has none)."""
    s = _file("pages", page, key, ask=False)
    if s is not None:
        try:
            _put(s, page)
        except Exception as exc:  # noqa: BLE001
            _drop("pages", s, exc)


def _put(s: dict, page: str) -> None:
    from src.newlook.lib import pieces
    for name, parts in s["list"]["pages"][page].get("made", {}).items():       # the folder is named by what it holds: the name proves the content
        pieces._write(name.rsplit("-", 1)[0], {p: _part(s, f"made/{name}/{p}") for p in parts})


def share(key: str, code: str, ask: bool = True, hold: bool = True) -> dict | None:
    """The finished page of a code ("" for the one a bare address shows). A code no file knows is told as such; None when the site must look itself."""
    s = _file("stock", "stock", key, ask, hold)
    return None if s is None else _share(s, code)


def last_share(made_by: str, code: str) -> dict | None:
    """The same of the evening the file on this machine is of, when today's code made it."""
    s = _STATE.get("stock") or {}
    about = ((s.get("list") or {}).get("pages") or {}).get("stock") or {}
    return _share(s, code) if about.get("code") == made_by else None


def _share(s: dict, code: str) -> dict | None:
    about = s["list"]["pages"]["stock"]
    code = code or about["first"]
    if code in about["left_out"]:       # its page could not be made in the night
        return None
    try:
        if f"{code}.json" not in s["list"]["files"]:
            return {**about["unknown"], "co": code, "typed": code, "code": code}
        return json.loads(_part(s, f"{code}.json"))
    except Exception as exc:  # noqa: BLE001
        _drop("stock", s, exc)
        return None
