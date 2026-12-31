"""A figure on the new pages is rounded once (S388). Python cuts a figure to so many decimals and the page's script prints it with fewer: Cupid's
\u221232.152% was cut to \u221232.15 and then shown as \u221232.1%, or \u22122.496 cut to \u22122.5 and shown as \u22123%. What is sent must therefore never stand on the border of the
screen's rounding: `number(v, 4)`, `to_show(v, d)` and `shares.shown(v, d)` keep it a hair to its own side."""
import math
import random
from decimal import ROUND_HALF_UP, Decimal

import pytest

from src.newlook.lib.book_figures import number, to_show
from src.newlook.lib.shares import shown


def fixed(v: float, d: int) -> Decimal:
    """What a browser's toFixed prints: the exact value, a half away from nought."""
    return Decimal(v).quantize(Decimal(1).scaleb(-d), ROUND_HALF_UP)


def whole(v: float) -> int:
    """A browser's Math.round: a half goes up."""
    return math.floor(Decimal(v) + Decimal("0.5"))


def values(decimals: int) -> list[float]:
    """Usual figures, and figures close to where a rounding turns, on both sides of it."""
    rng = random.Random(388)
    out = [round(rng.uniform(-1, 1) * 10 ** rng.randint(0, 4), 8) for _ in range(6000)]
    for _ in range(6000):
        turn = (rng.randint(-4000, 4000) + .5) / 10 ** rng.randint(0, decimals)
        out.append(round(turn + rng.choice([-1, 1]) * 10.0 ** -rng.uniform(1, 7), 8))
    return [v for v in out if abs(v * 10 ** decimals * 2 % 1) > 1e-5]        # a figure that stands on the border by itself has no right side


@pytest.mark.parametrize("sent,screen", [(lambda v: number(v, 4), (0, 1, 2, 3)), (to_show, (0, 1)), (lambda v: to_show(v, 1), (0,)), (lambda v: shown(v, 1), (0,)),
                                         (lambda v: shown(v, 2), (0, 1))], ids=["number 4", "to_show 2", "to_show 1", "shown 1", "shown 2"])
def test_what_is_sent_reads_on_the_screen_as_the_figure_itself_does(sent, screen):
    for v in values(max(screen)):
        x = sent(v)
        for d in screen:
            assert fixed(x, d) == fixed(v, d), (v, x, d)
        assert whole(x) == whole(v), (v, x)


def test_whole_crores_are_shown_in_hundreds_and_in_lakh_crores():
    for v in (149.6, 150.4, 249.9, -150.4, -149.6, 12_449.7, 12_450.2, 16_449_999.7):
        x = to_show(v, 0)
        assert whole(x / 100) == whole(v / 100) and fixed(x / 1e5, 2) == fixed(v / 1e5, 2) and fixed(x, 0) == fixed(v, 0)


def test_the_figures_that_read_wrong_on_31_december():
    assert fixed(number(-32.152, 4), 1) == fixed(to_show(-32.152), 1) == Decimal("-32.2")            # Cupid below its high; -32.15 read -32.1
    assert fixed(round(-32.152, 2), 1) == Decimal("-32.1")
    assert whole(round(9.4619, 1)) == 10 and whole(to_show(9.4619, 1)) == 9 and fixed(to_show(9.4619, 1), 1) == Decimal("9.5")                    # the fall of 150 middle-sized companies


def test_no_figure_and_nought():
    for f in (lambda v: number(v, 4), to_show, lambda v: to_show(v, 1), lambda v: to_show(v, 0)):
        assert f(None) is None and f(float("nan")) is None and f(float("inf")) is None
        assert str(f(-0.0000001)) == "0.0" and f(0) == 0


def test_a_figure_off_the_border_is_no_longer_than_before():
    """The pages' data stays small: only one figure in ten ends in a five and takes two signs more."""
    assert [to_show(v) for v in (12.344, 12.338, 7.0, 0.1)] == [12.34, 12.34, 7.0, 0.1] and to_show(12.346) == 12.3499 and to_show(12.354) == 12.3501 and to_show(-3.246, 1) == -3.2
