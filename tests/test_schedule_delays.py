"""S252: the delay report maps GitHub's runs onto cron slots correctly."""
import importlib.util
from datetime import datetime, timedelta, UTC
from pathlib import Path

spec = importlib.util.spec_from_file_location("sd", Path(__file__).resolve().parents[1] / "scripts" / "schedule_delays.py")
sd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sd)


def test_cron_fields_and_days():
    assert sd.expand("*/4", 0, 23) == {0, 4, 8, 12, 16, 20}
    assert sd.expand("1,9,17", 0, 23) == {1, 9, 17}
    week = sd.fires("47 14 * * 1-5", datetime(2026, 11, 23, tzinfo=UTC), datetime(2026, 11, 29, 23, 59, tzinfo=UTC))
    assert [t.day for t in week] == [23, 24, 25, 26, 27]                      # Mon-Fri, not the weekend
    month = sd.fires("23 6 2-6 * *", datetime(2026, 11, 1, tzinfo=UTC), datetime(2026, 11, 30, tzinfo=UTC))
    assert [t.day for t in month] == [2, 3, 4, 5, 6]
    sunday = sd.fires("17 5 * * 0", datetime(2026, 11, 23, tzinfo=UTC), datetime(2026, 11, 30, tzinfo=UTC))
    assert [t.day for t in sunday] == [29]


def test_runs_take_slots_in_order_and_an_unclaimed_slot_never_ran():
    d = lambda day, h, m=0: datetime(2026, 11, day, h, m, tzinfo=UTC)  # noqa: E731
    slots = [(d(27, 14, 47), "a"), (d(27, 17, 47), "b"), (d(28, 14, 47), "a")]
    # 27 Nov: both evening slots ran, hours late and in order; 28 Nov's never ran.
    got = sd.assign(slots, [d(27, 22, 57), d(28, 0, 42)])
    assert [(c, r) for _, c, r in got] == [("a", d(27, 22, 57)), ("b", d(28, 0, 42)), ("a", None)]
    assert (got[0][2] - got[0][0]) == timedelta(hours=8, minutes=10)


def test_a_dropped_slot_does_not_shift_the_matches_after_it():
    d = lambda day, h, m=0: datetime(2026, 11, day, h, m, tzinfo=UTC)  # noqa: E731
    slots = [(d(26, 12, 41), "x"), (d(27, 12, 41), "x")]
    got = sd.assign(slots, [d(27, 21, 36)])            # 26 Nov's never ran; 27 Nov's ran 8.9 h late
    assert [(t.day, r) for t, _, r in got] == [(26, None), (27, d(27, 21, 36))]
