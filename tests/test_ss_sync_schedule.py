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
    assert catch_up == ["37 17 * * *", "37 20 * * *"]                     # 23:07 and 02:07 IST
    ist = lambda c: time((int(c.split()[1]) * 60 + int(c.split()[0]) + 330) // 60 % 24,  # noqa: E731
                         (int(c.split()[0]) + 30) % 60)
    # Its slots come after the Screener sync and the daily sync's own slot in the queue, and none before the close
    # is final, so a punctual night is right too.
    utc = lambda c: int(c.split()[1]) * 60 + int(c.split()[0])  # noqa: E731
    assert all(utc(c) > utc("7 13 * * *") and utc(c) > utc("30 17 * * 1-5") for c in catch_up)
    assert all(ist(c) >= DOWNLOAD_SETTLES or ist(c) < time(9, 0) for c in catch_up)
    # Started before 22:30 IST, the sync keeps no bar that is not final: the code guards the close, not the clock.
    text = (ROOT / "scripts" / "sync_screener.py").read_text(encoding="utf-8")
    assert "session_is_downloadable" in text and "session_is_complete" not in text
    wf = (ROOT / ".github/workflows/screener_catchup.yml").read_text(encoding="utf-8")
    assert "github.event.schedule == '37 20 * * *'" in wf, "the escalating slot is the 02:07 IST one"
