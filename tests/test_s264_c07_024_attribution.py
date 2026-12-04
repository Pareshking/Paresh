"""S264 C07-024: the chart library's licence asks for its attribution notice and a link to tradingview.com on a
page users see (README, read 4 Dec 2026). The charts hide the logo, so the Guide carries the notice."""
from src.ui.lw_chart import LW_VERSION
from src.ui.views import guide_view


def test_the_guide_carries_the_chart_librarys_attribution_and_link():
    body = guide_view._body()
    assert f"TradingView Lightweight Charts™ v{LW_VERSION}" in body
    assert 'href="https://www.tradingview.com/"' in body
