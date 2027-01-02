"""S451 (the user's yes, 2 January 2027): a share NSE has taken into the 750 is not ranked among the smaller companies, on the site as in the night's job."""
import re
from pathlib import Path

import pandas as pd
import pytest

from src.engine.extra_universe import SYSTEM_750, SYSTEM_NANO
from src.newlook.lib import systems

ROOT = Path(__file__).resolve().parents[1]


class Asked(Exception):
    """Carries what the list was asked for."""


@pytest.mark.parametrize("system", [SYSTEM_NANO, SYSTEM_750])
def test_the_new_pages_give_every_list_the_750(monkeypatch, system):
    from src.loaders import extra_universe_loader as extra
    from src.loaders import indices_loader

    def caught(asked, base, added):
        raise Asked(asked, base["Symbol"].tolist())

    monkeypatch.setattr(indices_loader, "fetch_indices_data", lambda names: pd.DataFrame({"Symbol": ["DHOOTTRANS", "TCS"]}))
    monkeypatch.setattr(extra, "extra_members", lambda s: pd.DataFrame({"Symbol": ["DHOOTTRANS", "SMALL"]}))
    monkeypatch.setattr(extra, "system_universe", caught)
    monkeypatch.setattr(systems, "state", lambda: ("now",))
    with pytest.raises(Asked) as got:
        systems.load(system, None)
    assert got.value.args == (system, ["DHOOTTRANS", "TCS"])


def test_a_share_of_the_750_is_taken_out(monkeypatch):
    from src.loaders import extra_universe_loader as extra

    monkeypatch.setattr(extra, "list_rule", lambda: "")
    base = pd.DataFrame({"Symbol": ["DHOOTTRANS", "TCS"], "Indices": ["NTM", "NTM"]})
    listed = pd.DataFrame({"Symbol": ["DHOOTTRANS", "SMALL"], "Indices": ["NANO", "NANO"]})
    assert extra.system_universe(SYSTEM_NANO, base, listed)["Symbol"].tolist() == ["SMALL"]


def test_todays_pages_and_the_comparison_do_the_same():
    app = (ROOT / "app.py").read_text(encoding="utf-8")
    body = app[app.index("def _system_universe("):app.index("def _default_universe(")]
    assert "indices if system != SYSTEM_NANO else list(DEFAULT_INDICES)" in body and "pd.DataFrame(" not in body
    assert not re.search(r"system_universe\([^)]*iloc\[0:0\]", (ROOT / "scripts" / "nse_compare.py").read_text(encoding="utf-8"))
