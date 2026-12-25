"""The Data page: is what the site shows up to date, and did each corporate action reach the prices? (S325)

Owner, 24 Dec 2026: "we have mixed configuration which acts like setting page with Data health, should be not
seperated?" Configuration keeps the settings; this page only reports. Its parts came from Configuration (Universe's
two date tables and Data health) and nothing was left out: docs/PAGE_INVENTORY.md.

Each section_* function takes its data and returns HTML, or "" when there is nothing to say.
"""
from __future__ import annotations

import html
import os

import pandas as pd
import streamlit as st

from src.core import datasets as _datasets
from src.core.config import MCAPS_FILE, TV_CLASSIFICATION_FILE
from src.core.market_time import ist_today
from src.engine import action_checks as ac
from src.engine.corporate_actions import load_events
from src.loaders.nse_classification import CLASSIFICATION_PATH as NSE_CLASSIFICATION_FILE
from src.ui import formats as _fmt
from src.ui import page_kit as kit
from src.ui.components import age_phrase, freshness_or_unknown, render_data_quality_footer
from src.ui.views import config_view as cv

_SECTIONS = [
    ("data-sources", "Prices and sources", "What every page is drawn from."),
    ("data-actions", "Corporate actions",
     "Splits, bonuses, rights issues and demergers: what is coming, and whether our prices took it in."),
    ("data-files", "Files the pages read", "In the order they arrive."),
    ("data-server", "Copies on this server", "Kept to save a download."),
]
_OK, _WARN, _WAIT = "dt-ok", "dt-warn", "dt-wait"
_GROUPS = {_datasets.DAILY: "Every market day", _datasets.WEEKLY: "Every week", _datasets.MONTHLY: "Every month"}


def _e(x) -> str:
    return html.escape(str(x))


def _state(cls: str, text: str) -> str:
    mark = {_OK: "✓", _WARN: "!"}.get(cls)
    return f'<span class="{cls}">' + (f'<b aria-hidden="true">{mark}</b> ' if mark else "") + f"{_e(text)}</span>"


def _name(main: str, note: str = "") -> str:
    return _e(main) + (f"<small>{_e(note)}</small>" if note else "")


def table(heads: list[tuple[str, str]], groups: list[tuple[str, list[list[str]]]], label: str) -> str:
    """A table in the page's own type. heads: (heading, class: "num" right-aligned, "wide" hidden on a phone).
    groups: (heading row, or "" for none; rows of cells already escaped)."""
    cls = [f' class="{c}"' if c else "" for _h, c in heads]
    out = [f'<div class="dt-box"><table class="dt" aria-label="{_e(label)}"><thead><tr>',
           *(f'<th scope="col"{c}>{_e(h)}</th>' for (h, _), c in zip(heads, cls)), "</tr></thead>"]
    for head, rows in groups:
        if not rows:
            continue
        out.append("<tbody>")
        if head:
            out.append(f'<tr class="dt-g"><th scope="rowgroup" colspan="{len(heads)}">{_e(head)}</th></tr>')
        out += ["<tr>" + "".join(f"<td{c}>{v}</td>" for v, c in zip(r, cls)) + "</tr>" for r in rows]
        out.append("</tbody>")
    return "".join(out) + "</table></div>"


# ── Corporate actions ────────────────────────────────────────────────────────

def _action_state(row: dict, today: pd.Timestamp) -> str:
    ex = pd.Timestamp(row["ex_date"])
    if row["status"] == ac.DUE:
        days = (ex - today).days
        return _state(_WAIT, "Tonight" if days <= 0 else "Tomorrow" if days == 1 else f"In {days} days")
    if row["status"] == ac.OK:
        return _state(_OK, "Adjusted")
    if row["status"] == ac.CHECK:
        return _state(_WARN, "Check")
    return _state(_WAIT, "Not checked")


def actions_heading(rows: list[dict], today: pd.Timestamp) -> str:
    """All 8 checked in the last 45 days are in our prices; 2 are coming up."""
    due = sum(r["status"] == ac.DUE for r in rows)
    done = [r for r in rows if r["status"] in (ac.OK, ac.CHECK)]
    bad = [r["symbol"] for r in done if r["status"] == ac.CHECK]
    if bad:
        said = f"{len(bad)} of {len(done)} did not reach our prices correctly: {', '.join(bad)}"
    elif done:
        said = f"{'All ' if len(done) > 1 else ''}{len(done)} checked in the last {ac.DAYS_BACK} days " \
               f"{'are' if len(done) > 1 else 'is'} in our prices"
    else:
        said = f"None in the last {ac.DAYS_BACK} days"
    missed = sum(r["status"] == ac.WAITING for r in rows)
    more = ([f"{missed} could not be checked"] if missed else []) + (
        [f"{due} {'are' if due > 1 else 'is'} coming up"] if due else [])
    return "; ".join([said, *more]) + "."


def section_actions(rows: list[dict], today: pd.Timestamp) -> str:
    if not rows:
        return ""
    heads = [("Stock", ""), ("Ex-date", "dt-date"), ("NSE printed", "num wide"), ("Our price", "num"), ("Checked", "dt-st")]

    def line(r):
        moved = lambda k: _fmt.pct(r[k]) if r.get(k) is not None else "–"   # noqa: E731
        note = " · ".join(x for x in (ac.label(r), ac.scaling(r)) if x)
        return [_name(r["symbol"], note), _e(_fmt.date(pd.Timestamp(r["ex_date"]))), _e(moved("printed")),
                _e(moved("ours")), _action_state(r, today)]
    ahead = [line(r) for r in sorted((r for r in rows if r["status"] == ac.DUE), key=lambda r: r["ex_date"])]
    past = [line(r) for r in rows if r["status"] != ac.DUE]
    return table(heads, [("Coming up", ahead), (f"Last {ac.DAYS_BACK} days", past)], "Corporate actions")


def record_line(events: list[dict], rule_now: int | None) -> str:
    """The steps our own rule had on record, and how many it still takes out (Data health's three counts)."""
    if not events:
        return "No price step has ever needed our own rule."
    split = sum(e.get("kind") == "split/bonus" for e in events)
    last = max(str(e.get("date") or "") for e in events)
    said = (f"When a price arrives unadjusted, our own rule takes the step out before ranking. It has done so "
            f"{len(events)} times (splits or bonuses {split}, possible demergers {len(events) - split}), "
            f"the last on {_fmt.date(pd.Timestamp(last))}.")
    if rule_now is not None:
        said += (" Every one has since been corrected at the source, so none is needed now." if rule_now == 0 else
                 f" {rule_now} {'is' if rule_now == 1 else 'are'} still needed.")
    return said


# ── Files ────────────────────────────────────────────────────────────────────

def file_lines(session) -> list[tuple[_datasets.Dataset, dict]]:
    """Every file with its dated row, by how often it updates and then in the order the jobs run."""
    rows = cv.file_dates(session)
    page = [d for d in _datasets.DATASETS if d.page]
    return sorted(zip(page, rows), key=lambda x: _datasets.arrival(x[0])) if rows else []


def _late(status: str) -> bool:
    return "behind" in status.lower() or status == "Not checked"


def section_files(lines: list[tuple[_datasets.Dataset, dict]]) -> str:
    if not lines:
        return ""
    heads = [("File", ""), ("Updates", "wide dt-rule"), ("Latest", "dt-date"), ("Status", "dt-st")]
    groups: dict[str, list[list[str]]] = {}
    for d, r in lines:
        allow = (f"Up to {d.lag} session{'s' if d.lag != 1 else ''} late. " if d.kind == _datasets.DAILY and d.lag else
                 f"Up to {d.lag} days old. " if d.kind == _datasets.WEEKLY else "")
        groups.setdefault(d.kind, []).append([
            _name(d.name, d.readers) + f'<small class="narrow">{_e(_datasets.updates(d))}</small>', _name(_datasets.updates(d), f"{allow}{d.why[0].upper()}{d.why[1:]}."),
            _e(r["Latest"]), _state(_WARN if _late(r["Status"]) else _OK, _short(r["Status"]))])
    return table(heads, [(_GROUPS[k], v) for k, v in groups.items()], "Files the pages read")


def _short(status: str) -> str:
    return {"On the session": "Up to date", "Within its rule": "Up to date"}.get(
        status, status.replace(", within its rule", ", as allowed").replace(", behind its rule", ""))


def section_sources(items: list[dict]) -> str:
    if not items:
        return ""
    return table([("Source", ""), ("Latest", ""), ("Age", "wide"), ("Status", "dt-st")],
                 [("", [[_e(i["label"]), _e(str(i["as_of"]) + (f" · {i['coverage']}" if i.get("coverage") else "")),
                         _e(kit.sentence(age_phrase(i).strip(" ·()") or "current")),
                         _state(_WARN if i["stale"] else _OK, "Late" if i["stale"] else "Current")] for i in items])],
                 "Prices and sources")


def section_server() -> str:
    # What an absent file means: the market caps are rebuilt from the repo's file; the two others ship with it.
    rows = []
    for name, path, absent in (("Market caps", MCAPS_FILE, "Not kept; rebuilt when needed"),
                               ("Sectors", TV_CLASSIFICATION_FILE, "Missing"),
                               ("NSE’s four sector levels", NSE_CLASSIFICATION_FILE, "Missing")):
        held = os.path.exists(path)
        rows.append([_name(name, os.path.basename(path)),
                     f"{os.path.getsize(path) / 1048576:.1f} MB" if held else "–",
                     _state(_OK if held else _WARN if absent == "Missing" else _WAIT, "Present" if held else absent)])
    return table([("Copy", ""), ("Size", "num"), ("Status", "dt-st")], [("", rows)], "Copies on this server")


# ── The page ─────────────────────────────────────────────────────────────────

def title(late: list[str], bad: list[str], checked: bool = True) -> str:
    """The answer: everything in order, or what is not, named. Corporate actions only once they have been checked."""
    if not late and not bad:
        return ("Prices, files and corporate actions are all in order." if checked else
                "Every price and file is up to date.")
    parts = ([f"{len(late)} {'file is' if len(late) == 1 else 'files are'} late"] if late else []) + (
        [f"{len(bad)} corporate {'action needs' if len(bad) == 1 else 'actions need'} a check"] if bad else [])
    return " and ".join(parts) + f": {', '.join(late + bad)}."


def _section(i: int):
    anchor, name, what = _SECTIONS[i]
    box = st.container(key=f"cfgsec_{anchor.replace('-', '_')}")
    left, right = box.columns([1, 2.4], gap="large")
    left.html(f'<div class="cfg-intro" id="{anchor}"><span>{i + 1}</span><h2>{_e(name)}</h2><p>{_e(what)}</p></div>')
    return right


def render_data_view() -> None:
    today = pd.Timestamp(ist_today())
    items = freshness_or_unknown("Data page")
    prices = next((i for i in items if i.get("label") == "Prices"), None)
    lines = file_lines(prices.get("date") if prices else None)
    stored = ac.load_announced()
    rows = stored.get("rows") or []
    # A check older than the prices says nothing about the sessions since (one session's grace: it runs that night).
    old = bool(rows) and prices is not None and cv._sessions_between(
        pd.Timestamp(stored["checked"]), pd.Timestamp(prices["date"])) > 1
    late = [str(i["label"]) for i in items if i.get("stale")] + [d.name for d, r in lines if _late(r["Status"])]
    kit.page_head(title(list(dict.fromkeys(late)), [r["symbol"] for r in rows if r["status"] == ac.CHECK],
                        checked=bool(rows) and not old),
                  "This page only reports; the settings are on Configuration.", kicker="Data")
    st.html('<nav class="cfg-index" aria-label="Sections">' + "".join(
        f'<a href="#{a}">{i + 1} · {_e(t)}</a>' for i, (a, t, _w) in enumerate(_SECTIONS)) + "</nav>")

    with _section(0):
        st.html(section_sources(items))
    with _section(1):
        if rows:
            st.html(f'<p class="dt-lead">{_e(actions_heading(rows, today))}</p>' + section_actions(rows, today))
            if old:
                kit.note(f"Last checked on {_fmt.date(pd.Timestamp(stored['checked']))}.",
                         "Actions since then have not been checked.", kind="late")
            said = ("NSE prints the new price from the ex-date, so the older prices must be scaled to match. ✓ means our "
                    "price moved that day as NSE’s did once the announced ratio is taken out.")
            if any({"demerger", "scheme"} & set(r["kinds"]) for r in rows):
                said += " A demerger has no announced ratio: ✓ there means only that the fall was taken out."
            kit.caption(said)
        else:
            kit.empty("Not checked yet.", "The first check runs with tonight’s prices.")
        kit.caption(record_line(load_events(), stored.get("rule_now")))
        events = cv.event_rows(load_events())
        if events and st.button("Steps our rule took out, by date", type="tertiary", icon=":material/table_rows:",
                                key="dlg_cfg_sessions"):
            cv._spike_sessions_dialog(events)
    with _section(2):
        st.html(section_files(lines))
        kit.caption("Each file is judged against the prices’ session. A page that reads a late file says where its "
                    "figure ends.")
    with _section(3):
        st.html(section_server())
        kit.caption("Prices are read from the published store, not from a copy here.")
        if cv.owner_mode():
            cv._sync_all_row()
    render_data_quality_footer(as_of=prices.get("date") if prices else None)
