"""A list kept in the reader's own browser: the bridge the watchlist and the holdings share.

The public deployment is shared, so a list saved on the server would be every visitor's list. The list
lives in the reader's localStorage instead, private to them and to that device, and Python keeps the
working copy in session state, so a page never waits on the browser to know the list.

The bridge is a tiny st.components.v2 component with no visible output. Its JavaScript reads
localStorage once and reports the value to Python, writes whatever Python hands it, and, when Python
sends a `merge` text (the watchlist's shared ?wl= link), adds those entries to what the browser saved.
It reports only when the browser holds something Python has not heard yet, so a reader with nothing
saved costs no extra rerun, and a known value costs none.

One copy since S264 C06-017/C07-016: the watchlist and the holdings kept two copies of this, which had
already drifted (only one could merge), and both hid every component failure.
"""
from __future__ import annotations

import logging
from collections.abc import Callable

import streamlit as st

logger = logging.getLogger(__name__)

_JS = """
export default function(component) {
  const { data, setStateValue } = component;
  const KEY = %s;
  let stored = '';
  try { stored = window.localStorage.getItem(KEY) || ''; } catch (e) { stored = ''; }
  let write = (data && typeof data.write === 'string') ? data.write : null;
  // A shared ?wl= link adds to what this browser already saved. Only the
  // browser knows that list on a fresh visit, so the union is taken here.
  const merge = (data && typeof data.merge === 'string') ? data.merge : '';
  if (merge) {
    const all = [];
    for (const s of (stored + ',' + merge).split(',')) {
      const t = s.trim().toUpperCase();
      if (t && !all.includes(t)) all.push(t);
    }
    write = all.join(',');
  }
  if (write !== null && write !== stored) {
    try { window.localStorage.setItem(KEY, write); stored = write; } catch (e) {}
  }
  const seen = (data && typeof data.seen === 'string') ? data.seen : '';
  if (stored !== seen) setStateValue('stored', stored);
}
"""


class BrowserStore:
    """One list in localStorage under `storage_key`, mounted under the widget key `key` ("wl_store": Streamlit names
    the bridge's element `.st-key-wl_store`, which page.css hides) and worked on in session state under keys named
    by its prefix ("wl").

    `clean` turns any stored or typed text into the list's own text, so what the browser reports and what a
    page saves are read the same way.
    """

    def __init__(self, name: str, storage_key: str, clean: Callable[[str], str], *, key: str):
        prefix = key.removesuffix("_store")
        self.name = name                        # the component's name
        self.storage_key = storage_key
        self.widget_key = key
        self.text_key = f"{prefix}_text"        # the working copy
        self.pending_key = f"_{prefix}_write"   # a value Python wants written to the browser
        self.seen_key = f"_{prefix}_seen"       # the last value the browser reported
        self.expect_key = f"_{prefix}_expect"   # a value written but not yet reported back
        self.warned_key = f"_{prefix}_warned"   # the bridge's failure is logged once a session
        self.clean = clean
        self.js = _JS % repr(storage_key)
        self._component = None

    def bridge(self):
        if self._component is None:
            self._component = st.components.v2.component(self.name, js=self.js)
        return self._component

    def text(self) -> str:
        return st.session_state.get(self.text_key, "")

    def sync(self, merge: str | None = None) -> None:
        """Mount the bridge; call once a run, before a page reads the list. `merge` goes to the browser."""
        ss = st.session_state
        pending = ss.pop(self.pending_key, None)
        data = {"write": pending, **({} if merge is None else {"merge": merge}), "seen": ss.get(self.seen_key, "")}
        try:
            result = self.bridge()(
                key=self.widget_key,
                data=data,
                default={"stored": None},
                on_stored_change=lambda: None,
            )
            stored = getattr(result, "stored", None)
        except Exception as exc:  # noqa: BLE001 -- any failure leaves the session copy as the list
            # No browser (tests, bare mode): the session copy is the list. In a served app the same
            # fall-back means the list will not outlive the visit, so say so in the log, once a session.
            stored = None
            if st.runtime.exists() and not ss.get(self.warned_key):
                ss[self.warned_key] = True
                logger.warning("The %s browser bridge failed (%s: %s); the list is kept for this session only.",
                               self.name, type(exc).__name__, exc)
        if pending is not None:
            # Until the browser reports this value back, anything it reports is
            # the list from before the save and must not overwrite the new one.
            ss[self.expect_key] = pending
        if isinstance(stored, str):
            ss[self.seen_key] = stored
            expect = ss.get(self.expect_key)
            if expect is not None:
                if stored == expect:
                    ss.pop(self.expect_key, None)
            else:
                # The browser is the source of truth for what was saved.
                ss[self.text_key] = self.clean(stored)

    def save_text(self, text: str) -> None:
        """Replace the list with `text` (already clean); the next run writes it to the browser."""
        st.session_state[self.text_key] = text
        # Nothing to write when the browser already holds exactly this; waiting
        # for it to report a value it has no reason to send would stall reads.
        if text != st.session_state.get(self.seen_key, ""):
            st.session_state[self.pending_key] = text
