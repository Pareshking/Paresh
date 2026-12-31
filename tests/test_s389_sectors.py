"""S389: who moved the market since the quarter's end, by the part of each company its founders do not hold."""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from src.newlook.lib import lifting as l

T = pd.Timestamp
DAYS = pd.bdate_range("2026-01-01", "2027-05-01")
PAGE = Path(__file__).resolve().parents[1] / "static" / "newlook" / "pages" / "sectors"


def test_the_day_it_starts():
    assert l.start(DAYS, T("2026-12-24")) == T("2026-09-30") and l.start(DAYS, T("2027-01-27")) == T("2026-09-30") and l.start(DAYS, T("2027-01-29")) == T("2026-12-31")
    holiday = DAYS[T("2026-12-31") != DAYS]
    assert l.start(holiday, T("2027-02-10")) == T("2026-12-30") and l.start(DAYS[:3], T("2026-01-03")) is None


def test_points_are_weight_times_change():
    then, now = pd.Series({"A": 10., "B": 10., "C": 10.}), pd.Series({"A": 20., "B": 10., "C": 5.})
    worth = pd.Series({"A": 200., "B": 100., "C": 50.})           # 100 each on the first day
    t = l.parts({"A", "B", "C"}, {"A": "Power", "B": "Power", "C": "Realty"}, then, now, worth, pd.Series({"A": 50., "B": 0., "C": 100.}))
    assert t["weight"].round(3).to_dict() == {"A": 32.258, "B": 64.516, "C": 3.226}      # 50, 100 and the least part, 5
    index = pd.Series(range(100, 100 + len(DAYS)), index=DAYS, dtype=float)
    f = l.figures(t, index, T("2026-09-30"), T("2026-12-24"))
    assert f["sum"][0] == pytest.approx(32.258 - 1.613, abs=.001) and f["sectors"]["Power"][3][0][0] == "A" and f["sectors"]["Realty"][1] == pytest.approx(-1.613, abs=.001) and f["from"] == "2026-09-30"
    assert l.figures(t, index[:"2026-12-01"], T("2026-09-30"), T("2026-12-24")) is None and l.figures(None, index, T("2026-09-30"), T("2026-12-24")) is None


def test_too_little_known_is_not_shown():
    then = pd.Series({f"S{i}": 10. for i in range(100)})
    who, sector = set(then.index), {s: "Power" for s in then.index}
    few = then.copy()
    few[:4] = None
    assert l.parts(who, sector, then, then, then, pd.Series(dtype=float)) is None and l.parts(who, sector, few, then, then, then) is None
    assert len(l.parts(who | {"LISTEDTODAY"}, sector, then, then, then, then)) == 100 and l.parts(set(), sector, then, then, then, then) is None


def test_the_page_keeps_the_words_for_a_missing_file():
    html, js = ((PAGE / f).read_text(encoding="utf-8") for f in ("page.html", "page.js"))
    assert 'id="nolift" hidden' in html and "Not here yet:" in html and "$('#nolift').hidden=!!HELD.lift" in js
