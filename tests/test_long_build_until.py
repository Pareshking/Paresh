"""S262: the long price file reads up to the last settled IST session, not the runner's UTC yesterday."""
from datetime import date, datetime

from scripts.build_nse_long_prices import default_until
from src.core.market_time import INDIA_TZ


def test_after_the_settle_today_is_read():
    # 1 Dec 2026, 23:22 IST (17:52 UTC): the hand-started build stopped at 30 Nov.
    assert default_until(datetime(2026, 12, 1, 23, 22, tzinfo=INDIA_TZ)) == date(2026, 12, 1)


def test_before_the_settle_and_after_midnight_yesterday_is_read():
    assert default_until(datetime(2026, 12, 1, 18, 0, tzinfo=INDIA_TZ)) == date(2026, 11, 30)
    assert default_until(datetime(2026, 12, 2, 5, 25, tzinfo=INDIA_TZ)) == date(2026, 12, 1)
