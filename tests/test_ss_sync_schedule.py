"""SS is fetched weekly, Fridays 22:02 IST (owner, 17 Nov 2026: "make it weekly only")."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def test_ss_sync_runs_on_fridays_only():
    wf = yaml.safe_load((ROOT / ".github/workflows/ss_sync.yml").read_text(encoding="utf-8"))
    on = wf.get(True, wf.get("on"))
    assert [s["cron"] for s in on["schedule"]] == ["32 16 * * 5"]   # 16:32 UTC Fri = 22:02 IST
    assert "workflow_dispatch" in on, "a by-hand run must stay possible"


def test_the_screener_sync_and_its_catch_up_by_their_place_in_github_s_queue():
    """Owner, 19 Nov 2026: the previous day's prices on the site by 06:00 IST; S252 (1 Dec): rescheduled by a month of
    GitHub's real start times, which run in cron order hours behind."""
    from datetime import time

    from src.core.market_time import DOWNLOAD_SETTLES
    load = lambda n: yaml.safe_load((ROOT / ".github/workflows" / n).read_text(encoding="utf-8"))  # noqa: E731
    crons = lambda n: [s["cron"] for s in (load(n).get(True) or load(n)["on"])["schedule"]]  # noqa: E731
    assert crons("screener_sync.yml") == ["7 13 * * *"]                  # 13:07 UTC = 18:37 IST
    catch_up = crons("screener_catchup.yml")
    # S252, owner 9 Dec 2026: every 3 hours, plus the 02:07 IST slot that escalates. Whatever GitHub's lag, a slot
    # starts within 3 hours after the close settles (22:30 IST).
    assert catch_up == ["37 2,5,8,11,14,17,23 * * *", "37 20 * * *"]
    minutes = sorted(int(h) * 60 + int(c.split()[0]) for c in catch_up for h in c.split()[1].split(","))
    gaps = [b - a for a, b in zip(minutes, minutes[1:] + [minutes[0] + 24 * 60])]
    assert len(minutes) == 8 and max(gaps) <= 180, gaps
    assert time(22, 30) == DOWNLOAD_SETTLES
    # Started before 22:30 IST, the sync keeps no bar that is not final: the code guards the close, not the clock.
    text = (ROOT / "scripts" / "sync_screener.py").read_text(encoding="utf-8")
    assert "session_is_downloadable" in text and "session_is_complete" not in text
    wf = (ROOT / ".github/workflows/screener_catchup.yml").read_text(encoding="utf-8")
    assert "github.event.schedule == '37 20 * * *'" in wf, "the escalating slot is the 02:07 IST one"
