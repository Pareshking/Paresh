"""The production probe must be able to SEE the reported config defect.

The bug report was five Lookback Window sliders reading 0.00 beside a pill
claiming "Weight vector: 10% · 30% · 30% · 20% · 10%". The existing probe walks
every tab but only asks whether each one renders without a traceback -- and
that panel renders perfectly, it just shows the wrong numbers. A check that
cannot fail on the defect it is aimed at is not evidence of anything, so these
tests feed `judge_configuration` the exact shapes the live reader can return
and pin what it must call a failure.
"""
import importlib.util
import pathlib

_spec = importlib.util.spec_from_file_location(
    "production_qa",
    pathlib.Path(__file__).resolve().parents[1] / "scripts" / "production_qa.py",
)
production_qa = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(production_qa)

judge = production_qa.judge_configuration

HEALTHY = {
    "sliders": {"1M": 0.10, "3M": 0.30, "6M": 0.30, "9M": 0.20, "12M": 0.10},
    "pill": [10.0, 30.0, 30.0, 20.0, 10.0],
}
ZEROED = {
    "sliders": {"1M": 0.0, "3M": 0.0, "6M": 0.0, "9M": 0.0, "12M": 0.0},
    "pill": [10.0, 30.0, 30.0, 20.0, 10.0],
}


def _ev(initial, after=None):
    ev = {"panel_reached": True, "initial": initial}
    if after is not None:
        ev["after_nav"] = after
    return ev


def test_a_correct_panel_produces_no_failures():
    assert judge("desktop_1280x800", _ev(HEALTHY, HEALTHY)) == []


def test_the_reported_defect_is_a_failure():
    """Exactly the phone screenshot: zeros beside a 10/30/30/20/10 pill."""
    found = judge("mobile_390x844", _ev(ZEROED))
    assert found, "the probe would have passed the screenshot the user sent"
    assert any(f["kind"] == "APPLICATION" for f in found)
    assert any("zeroed weight vector" in f["detail"] for f in found)


def test_zeros_that_appear_only_after_navigating_are_caught():
    """The eviction hypothesis: fine on arrival, zeroed after a round trip."""
    found = judge("mobile_390x844", _ev(HEALTHY, ZEROED))
    assert any("after_nav" in f["detail"] for f in found)


def test_sliders_disagreeing_with_the_pill_is_a_failure():
    """Non-zero but inconsistent is still two numbers contradicting each other."""
    snap = {
        "sliders": {"1M": 0.20, "3M": 0.20, "6M": 0.20, "9M": 0.20, "12M": 0.20},
        "pill": [10.0, 30.0, 30.0, 20.0, 10.0],
    }
    found = judge("desktop_1280x800", _ev(snap))
    assert any("disagrees with itself" in f["detail"] for f in found)


def test_rounding_in_the_pill_is_not_a_failure():
    """The pill prints whole percent; 1/3 of the vector is 33%, not 33.33%."""
    snap = {
        "sliders": {"1M": 0.15, "3M": 0.15, "6M": 0.15, "9M": 0.15, "12M": 0.15},
        "pill": [20.0, 20.0, 20.0, 20.0, 20.0],
    }
    assert judge("desktop_1280x800", _ev(snap)) == []


def test_navigation_that_silently_changes_a_weight_is_a_failure():
    """Not zeroed, but not what the user set either."""
    moved = {
        "sliders": {"1M": 0.10, "3M": 0.30, "6M": 0.30, "9M": 0.20, "12M": 0.05},
        "pill": [10.5, 31.6, 31.6, 21.1, 5.3],
    }
    found = judge("desktop_1280x800", _ev(HEALTHY, moved))
    assert any("navigating away and back changed the sliders" in f["detail"]
               for f in found)


def test_an_unreachable_panel_is_reported_as_a_qa_gap_not_a_pass():
    found = judge("mobile_360x800", {"panel_reached": False, "error": "no nav"})
    assert len(found) == 1 and found[0]["kind"] == "QA"


def test_a_missing_pill_is_never_silently_accepted():
    snap = {"sliders": HEALTHY["sliders"], "pill": None}
    found = judge("desktop_1280x800", _ev(snap))
    assert any("pill not found" in f["detail"] for f in found)


def test_a_short_slider_read_is_reported_rather_than_assumed_healthy():
    snap = {"sliders": {"1M": 0.10, "3M": 0.30}, "pill": [10.0, 30.0]}
    found = judge("desktop_1280x800", _ev(snap))
    assert any("expected 5 lookback sliders" in f["detail"] for f in found)


def test_the_reset_phase_is_judged_and_named_for_what_it_proves():
    """Zeros surviving the panel's own unconditional write is a stronger claim.

    "Reset to defaults" writes all five keys as plain floats and reruns. If the
    sliders still read zero after that, the defect is not a stale or evicted
    value -- no write to session state is reaching these widgets at all, and
    the failure text has to say so or the next reader will re-derive it.
    """
    found = judge("desktop_1280x800", {
        "panel_reached": True, "initial": ZEROED, "after_reset": ZEROED,
    })
    reset = [f for f in found if "after_reset" in f["detail"]]
    assert reset, "the reset phase was not judged at all"
    assert "no write to session state is reaching these widgets" in reset[0]["detail"]


def test_a_reset_that_repairs_the_panel_is_not_reported_as_a_failure():
    found = judge("desktop_1280x800", {
        "panel_reached": True, "initial": ZEROED, "after_reset": HEALTHY,
    })
    assert not any("after_reset" in f["detail"] for f in found)
    assert any("initial" in f["detail"] for f in found), (
        "the original defect must still be reported even once reset repairs it"
    )


def test_the_precomputed_weight_subset_is_used_when_present():
    """The reader now hands the judge a filtered `weights` map.

    The full slider map contains every slider in the app's DOM -- st.tabs
    renders all eleven tab bodies -- including the Backtest tab's own
    "1M (21D)" lookback weights. Judging must use the Configuration panel's
    five, not whatever else happens to be on the page.
    """
    snap = {
        "sliders": {"1M (21D)": 0.10, "Holdings (Top N)": 20.0,
                    "1M": 0.0, "3M": 0.0, "6M": 0.0, "9M": 0.0, "12M": 0.0},
        "weights": {"1M": 0.0, "3M": 0.0, "6M": 0.0, "9M": 0.0, "12M": 0.0},
        "pill": [10.0, 30.0, 30.0, 20.0, 10.0],
    }
    found = judge("desktop_1280x800", _ev(snap))
    assert any("zeroed weight vector" in f["detail"] for f in found)


def test_a_menu_read_open_after_choosing_a_page_is_reported_not_failed():
    """The 390x844 capture read the ☰ menu open on every run from 2 Oct while it
    closes in real use (owner, 2026-10-03): a timing artefact, not a failure."""
    ev = _ev(HEALTHY, HEALTHY) | {"menu_open_after_nav": True}
    found = judge("mobile_390x844", ev)
    assert not any("still open" in f["detail"] for f in found)


def test_a_reset_that_could_not_be_clicked_is_not_a_pass():
    """Run 570 printed the click timeout, then reported 'no failures'."""
    ev = _ev(HEALTHY, HEALTHY) | {
        "after_reset_error": "TimeoutError: Locator.click: Timeout 8000ms exceeded.\nCall log: ..."}
    found = judge("desktop_1280x800", ev)
    assert any("Reset to defaults could not be exercised" in f["detail"] for f in found)


# ── Reaching the panel ──────────────────────────────────────────────────────

class _Loc:
    def __init__(self, n):
        self.n = n

    def count(self):
        return self.n

    @property
    def first(self):
        return self

    def filter(self, has_text=None):
        return self

    def locator(self, sel):
        return self


class _LateConfigPage:
    """A Configuration page whose section radio renders after `after_ms`."""

    def __init__(self, after_ms):
        self.after_ms, self.clock = after_ms, 0

    def wait_for_timeout(self, ms):
        self.clock += ms

    def locator(self, sel):
        return _Loc(1 if self.clock >= self.after_ms else 0)

    def get_by_role(self, role, name=None):
        return _Loc(0)


def test_a_panel_still_rendering_is_waited_for_not_reported_missing():
    """Run 580, mobile_390x844: open_page reloads the route, and the radio
    arrived after the single look taken 1.8 s later."""
    page = _LateConfigPage(after_ms=6_000)
    target, how = production_qa._find_section_control(page, page, "Momentum Signal")
    assert target is not None and how == "label"
    assert 6_000 <= page.clock < production_qa.SECTION_CONTROL_WAIT_MS


def test_a_panel_that_never_renders_is_still_reported_missing():
    page = _LateConfigPage(after_ms=10**9)
    target, how = production_qa._find_section_control(page, page, "Momentum Signal")
    assert (target, how) == (None, "none")
    assert page.clock == production_qa.SECTION_CONTROL_WAIT_MS


class _DetachedFrame:
    """An app iframe Community Cloud has replaced: every read raises, as Playwright's does."""

    def locator(self, sel):
        raise RuntimeError("Frame was detached")

    def get_by_role(self, role, name=None):
        raise RuntimeError("Frame was detached")


def test_a_replaced_app_frame_is_found_again_not_read_stale_for_the_whole_wait():
    """Main's run 47808248204 (7 Dec, f0f22a3): desktop read "no control found" and no sliders for 20 s on the
    first run after a deploy; the re-run reached the panel. The lookup asks for the app frame on each look."""
    page, stale = _LateConfigPage(after_ms=0), _DetachedFrame()
    assert production_qa._find_section_control(page, stale, "Momentum Signal") == (None, "none")   # the old way
    page.clock = 0
    target, how = production_qa._find_section_control(page, stale, "Momentum Signal", refind=lambda: page)
    assert target is not None and how == "label" and page.clock == 0
    import inspect
    src = inspect.getsource(production_qa.audit_configuration)
    assert "refind=lambda: app_frame(page)" in src and "nonlocal frame" in src   # goto reads the frame it found


TRACK = ["0.00", "1.00"]


def test_the_slider_fallback_reads_the_value_not_the_range():
    """S264 C12-006: without the thumb's test id the reader took "the second
    line" of the widget text, which is the track's min once Streamlit prints
    the track first: a healthy 0.10 would read 0.00, the symptom under study."""
    read = production_qa.slider_reading
    # (widget text lines, track lines read from stSliderTickBar) -> thumb text
    shapes = [
        (["1M", "0.10", "0.00", "1.00"], TRACK, "0.10"),    # Streamlit 1.67: label, value, min, max
        (["1M", "0.00", "1.00", "0.10"], TRACK, "0.10"),    # track printed first
        (["1M", "0.00", "0.10", "1.00"], TRACK, "0.10"),    # value between min and max
        (["1M", "0.00", "0.00", "1.00"], TRACK, "0.00"),    # value at the min
        (["1M", "0.00", "1.00", "1.00"], TRACK, "1.00"),    # value at the max, track first
        (["1M", "10%", "0%", "100%"], ["0%", "100%"], "10%"),  # a formatted slider
        (["1M", "0.30"], [], "0.30"),                       # no track printed
        (["1M", "0.00", "1.00", "0.10"], [], ""),           # track printed but unread: not guessed
        (["Band", "0.20", "0.80", "0.00", "1.00"], TRACK, ""),  # a range slider's two thumbs
        (["1M"], TRACK, ""),                                # no value printed
    ]
    for lines, track, want in shapes:
        assert read(lines, lines[0], track) == want, lines
    assert read(["1M", "0.00", "1.00", "0.10"], "1M", TRACK) != "0.00"   # what lines[1] gave
    import inspect
    assert "lines[1]" not in inspect.getsource(production_qa.audit_configuration)


class _LateResetPage(_LateConfigPage):
    """A Configuration page whose "Reset to defaults" button renders after `after_ms`."""

    def get_by_role(self, role, name=None):
        return _Loc(1 if role == "button" and self.clock >= self.after_ms else 0)


def test_a_reset_button_still_rendering_is_waited_for_not_reported_missing():
    """Main's run 47450246445 (5 Dec, c59be16): one look with no wait read
    "reset button not found" on both viewports; the re-run clicked it."""
    page = _LateResetPage(after_ms=3_000)
    assert production_qa._find_reset_button(page, page) is not None
    assert 3_000 <= page.clock < production_qa.RESET_BUTTON_WAIT_MS


def test_a_reset_button_that_never_renders_is_still_reported_missing():
    page = _LateResetPage(after_ms=10**9)
    assert production_qa._find_reset_button(page, page) is None
    assert page.clock == production_qa.RESET_BUTTON_WAIT_MS


class _OpenFrame:
    def __init__(self, url):
        self.url = url


class _OpenPage:
    """A page whose app frame sits at `urls[i]` after the i-th open of Configuration."""

    def __init__(self, urls, reached):
        self.urls, self.reached, self.opens = list(urls), list(reached), 0

    def wait_for_timeout(self, ms):
        pass


def _patch_opens(monkeypatch, page):
    def open_page(frame, name, pg):
        assert name == "Configuration"
        pg.opens += 1

    def app_frame(pg):
        return _OpenFrame(pg.urls[max(pg.opens - 1, 0)])

    def audit(pg, frame):
        ok = pg.reached[pg.opens - 1]
        return {"panel_reached": ok, "nav_trace": [],
                **({"initial": HEALTHY} if ok else {"error": "lookback sliders not on screen; read []"})}

    monkeypatch.setattr(production_qa, "open_page", open_page)
    monkeypatch.setattr(production_qa, "app_frame", app_frame)
    monkeypatch.setattr(production_qa, "audit_configuration", audit)


APP = "https://paresh.streamlit.app/~/+/"


def test_a_first_open_left_on_another_page_is_recorded_and_opened_once_more(monkeypatch):
    """Main's run 49839975326 (16 Dec, first run after a deploy): desktop found no Momentum Signal control and
    its screenshot was the Dashboard; attempt 2 read the panel. The address is recorded, the page opened again."""
    page = _OpenPage([APP, APP + "configuration"], [False, True])
    _patch_opens(monkeypatch, page)
    ev = production_qa.configuration_evidence(page, _OpenFrame(APP + "guide"))
    assert page.opens == 2 and ev["panel_reached"]
    assert ev["first_open_landed_on"] == APP and "lookback sliders" in ev["first_open_error"]
    assert judge("desktop_1280x800", ev) == []


def test_a_panel_missing_on_configuration_itself_still_fails_at_once(monkeypatch):
    page = _OpenPage([APP + "configuration?x=1"], [False])
    _patch_opens(monkeypatch, page)
    ev = production_qa.configuration_evidence(page, _OpenFrame(APP + "guide"))
    assert page.opens == 1 and "first_open_landed_on" not in ev
    assert judge("desktop_1280x800", ev)[0]["kind"] == "QA"


def test_a_second_open_that_also_misses_the_panel_fails(monkeypatch):
    page = _OpenPage([APP, APP], [False, False])
    _patch_opens(monkeypatch, page)
    ev = production_qa.configuration_evidence(page, _OpenFrame(APP + "guide"))
    assert page.opens == 2 and ev["first_open_landed_on"] == APP
    assert "could not reach the Momentum Signal panel" in judge("desktop_1280x800", ev)[0]["detail"]


def test_a_panel_found_first_time_opens_once(monkeypatch):
    page = _OpenPage([APP + "configuration"], [True])
    _patch_opens(monkeypatch, page)
    ev = production_qa.configuration_evidence(page, _OpenFrame(APP + "guide"))
    assert page.opens == 1 and "first_open_landed_on" not in ev
