"""S259: one warm-up for every page's "% above its moving average" reading (breadth.ma_warmup). Market's
per-index list counted a stock with three sessions against its EMA (no warm-up) and asked 50 for its SMA."""
import pathlib
import re

from src.engine.breadth import ma_warmup

ROOT = pathlib.Path(__file__).resolve().parents[1]
PAGES = ["src/engine/breadth.py", "src/engine/market_questions.py", "src/engine/sectors_page.py",
         "src/ui/views/market_view.py"]


def test_the_warmup_is_four_fifths_of_the_period():
    assert (ma_warmup(50), ma_warmup(200), ma_warmup(5)) == (40, 160, 5)


def test_no_page_reading_sets_its_own_moving_average_warmup():
    for p in PAGES:
        src = (ROOT / p).read_text(encoding="utf-8")
        for call in re.findall(r"\.ewm\(span=[^)]*\)", src):
            assert "min_periods=ema_warmup(" in call or "min_periods=mp" in call, f"{p}: {call}"
        body = src.split("def ma_warmup", 1)[-1].split("\n\n\n", 1)[-1] if p.endswith("breadth.py") else src
        assert "* 0.8" not in body, p
