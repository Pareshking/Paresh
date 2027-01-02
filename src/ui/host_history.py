"""One Back press per step on paresh.streamlit.app (S236 F16).

On Streamlit Community Cloud the app runs in a frame (/~/+/...) inside the paresh.streamlit.app page, the
host. Measured on the live site on 14 Dec 2026 (docs/archive/SITE_AUDIT_2026-11-28.md, F16):

- The host answers every SET_QUERY_PARAM message from the app with history.pushState, even when the
  address does not change. It never listens for Back (popstate), so each of those entries is dead: Back
  lands on it and the page stays as it was.
- Streamlit sends SET_QUERY_PARAM on every st.query_params write and on every page change made inside the
  app (the header links). The frame adds its own entry for the same step, so each step made two entries
  and took two Back presses: a stock link, a header link, a shared stock link opened fresh.
- When a link loads a new page in the frame, the host copies the page name to the address bar but keeps
  the old query. After Back from a stock page the address bar read /?stock=X, and a refresh reopened the
  stock (app.py sends any ?stock= to the Screener).

This bridge has no visible output. Its JavaScript runs in the app's own document (a v2 component has no
frame of its own) and reaches the host page, which is on the same origin. It does three things:

1. It turns the host's pushState for the address the host is already on (same path, so a query-only
   change, which is what SET_QUERY_PARAM makes) into replaceState. The frame's own entries stay, so each
   step makes one entry, and Back works through Streamlit's own handling. A push to another path still
   pushes.
2. It copies the frame's query to the host's address bar with replaceState. It never copies ?owner=,
   and it drops one the host shows (the owner key stays out of the address bar, C08-034).

3. The new pages (static/newlook/frame.js) write their address to the host's bar before the host hears of the
   step. The host then pushed the new query under the page it last knew (/screener?stock=X while the bar read
   /stock?stock=X), so rule 1 took it for another page and let the dead entry through: Back and "← Screener"
   undid that entry alone (S433, 2 Jan 2027). While a new page stands, every push of the host becomes a
   replace with the address that page names.

It does nothing when the app is the top page (a local run, the /~/+/ address) or the host cannot be
reached; the behaviour before S236 F16 then stands. It reports nothing to Python, so it costs no rerun.
"""
from __future__ import annotations

import logging

import streamlit as st

logger = logging.getLogger(__name__)

_WARNED = "_host_hist_warned"

JS = """
export default function() {
  let top;
  try {
    top = window.top;
    if (!top || top === window) return;
    void top.location.pathname;          // throws when the host is on another origin
  } catch (e) { return; }
  // 1. The host's pushes to the address it is on become replaces. The host's own pushState
  //    is kept once on the host page; each new app document installs its own wrapper.
  try {
    const h = top.history;
    if (!top.__ppHostPush) top.__ppHostPush = h.pushState;
    const hostPush = top.__ppHostPush;
    h.pushState = function (state, title, url) {
      try {
        // 3. A new page has written its address there already, and its own entry is the reader's step.
        const own = window.__newlook && window.__newlook.shown && window.__newlook.shown();
        if (own) return h.replaceState(state, title, own);
        if (url !== undefined && url !== null &&
            new top.URL(String(url), top.location.href).pathname === top.location.pathname) {
          return h.replaceState(state, title, url);
        }
      } catch (e) {}
      return hostPush.call(h, state, title, url);
    };
  } catch (e) {}
  // 2. The host's address bar shows the frame's query, never ?owner=.
  const sync = () => {
    try {
      let q = window.location.search;
      if (/[?&]owner=/.test(q)) {
        const p = new URLSearchParams(q);
        p.delete('owner');
        const s = p.toString();
        q = s ? '?' + s : '';
      }
      if (top.location.search !== q) {
        top.history.replaceState(top.history.state, '', top.location.pathname + q + top.location.hash);
      }
    } catch (e) {}
  };
  sync();
  // Again after the host's own page-name update, which can arrive after this runs.
  const t1 = setTimeout(sync, 1000);
  const t2 = setTimeout(sync, 3000);
  return () => { clearTimeout(t1); clearTimeout(t2); };
}
"""

_component = None


def mount() -> None:
    """Mount the bridge once a run, on every page (app.py, before the page runs)."""
    global _component
    try:
        if _component is None:
            _component = st.components.v2.component("host_history", js=JS)
        _component(key="host_hist")   # page.css hides .st-key-host_hist
    except Exception as exc:  # noqa: BLE001 -- without the bridge, Back works as before S236 F16
        if st.runtime.exists() and not st.session_state.get(_WARNED):
            st.session_state[_WARNED] = True
            logger.warning("The host-history bridge failed (%s: %s); Back may need two presses on streamlit.app.",
                           type(exc).__name__, exc)
