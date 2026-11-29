"""S237 Sectors full-page redesign (owner, 29 Nov 2026: "design also looks good, go ahead")."""
from pathlib import Path

import numpy as np
import pandas as pd

from src.engine import sectors_page as sp

SRC = (Path(__file__).resolve().parents[1] / "src" / "ui" / "views" / "sector_view.py").read_text()


def _ld():
    days = pd.bdate_range("2022-01-03", "2026-11-27")
    rng = np.random.default_rng(1)
    px = pd.DataFrame({f"S{i}": 100 * np.cumprod(1 + rng.normal(0.0004, 0.01, len(days))) for i in range(12)}, index=days)
    groups = pd.Series({f"S{i}": ("A" if i < 6 else "B") for i in range(12)})
    return sp.leads(px, groups, None)


def test_lead_history_ends_on_the_lead_now_and_spans_three_years():
    ld = _ld()
    hist = sp.lead_history(ld)
    for r in ld.rows:
        h = hist[r.name]
        assert h.index[-1] == ld.when and abs(h.iloc[-1] - r.lead6) < 1e-9
        assert h.index[0] >= ld.when - pd.DateOffset(years=3)


def test_headings_colour_figures_not_clauses():
    # S237 G2: no heading wraps a clause in a colour span.
    assert '<span class="dh-up">' not in SRC and '<span class="dh-down">' not in SRC and '<span class="{side}">' not in SRC


def test_first_screen_is_a_question_with_a_date_line():
    assert "Which {_plural(noun)} are leading the {uni}?" in SRC and "Sectors · end of day" in SRC


def test_the_750_not_all_ranked_stocks_on_screen():
    # SECTORS_REQUIREMENTS #14: never "all ranked stocks" for the 750.
    assert '"name": f"The {uni}" if ref' in SRC
