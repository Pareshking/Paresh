"""A figure on the new pages is rounded once (S388). Python cuts a figure to so many decimals and the page's script prints it with fewer: Cupid's
\u221232.152% was cut to \u221232.15 and then shown as \u221232.1%, or \u22122.496 cut to \u22122.5 and shown as \u22123%. What is sent must therefore never stand on the border of the
screen's rounding: `number(v, 4)`, `to_show(v, d)` and `shares.shown(v, d)` keep it a hair to its own side."""
import ast
import json
import math
import random
import subprocess
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import pytest

from src.newlook.lib.book_figures import number, to_show
from src.newlook.lib.shares import shown

ROOT = Path(__file__).resolve().parents[1] / "src" / "newlook"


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


def test_a_figure_that_ends_in_a_five_by_itself_goes_away_from_nought():
    """The exchange gives its price to profit with two decimals: 20.65 is 20.7, as on paper (a browser alone says 20.6)."""
    for v in (20.65, 22.25, 13.35, -20.65, -22.25, .05, -.05):
        up = Decimal(repr(v)).quantize(Decimal("0.1"), ROUND_HALF_UP)
        assert fixed(number(v, 4), 1) == fixed(to_show(v), 1) == fixed(to_show(v, 1), 1) == fixed(number(v), 1) == up


def test_no_figure_and_nought():
    for f in (lambda v: number(v, 4), to_show, lambda v: to_show(v, 1), lambda v: to_show(v, 0)):
        assert f(None) is None and f(float("nan")) is None and f(float("inf")) is None
        assert str(f(-0.0000001)) == "0.0" and f(0) == 0


def test_a_figure_off_the_border_is_no_longer_than_before():
    """The pages' data stays small: only one figure in ten ends in a five and takes two signs more."""
    assert [to_show(v) for v in (12.344, 12.338, 7.0, 0.1)] == [12.34, 12.34, 7.0, 0.1] and to_show(12.346) == 12.3499 and to_show(12.354) == 12.3501 and to_show(-3.246, 1) == -3.2


# Figures sent with two or three plain decimals: prices, profit for each share in rupees, and what the page prints as it was sent. Everything else a page shows with
# fewer decimals than it is sent with goes through number(v, 4), to_show() or shown(). A new line here needs a look at the page's script: does it print all the decimals?
AS_SENT = {
    "actions": ["float(p.weights.get(p.buys[0], 0)) * 100", "p", "price.get(x['s']) if pd.notna(price.get(x['s'])) else x['amount'] / x['qty'] if x['amount'] and x['qty'] else None", "x['price']"],
    "dashboard": ["x.corr(z)"],
    "data": ["a.iloc[-1]", "a.iloc[-2]", "again", "before[s]", "cmp_[s]", "r.CMP", "r[1]", "was"],
    "guide": ["swing(s)", "t.at[LOW, 'CMP']", "t['52W High']", "t['CMP']", "v[d]"],
    "indices": ["broad.iloc[-1]", "px.iloc[-1].sum()", "v"],
    "market": ["broad.iloc[-1]"],
    "portfolio": ["a", "b", "then(r)", "correlation(prices, [s for s in members if s in prices])[1]", "float(RECORD_CONFIG['cost_bps']) / 100", "m.loc[a, b]", "mean", "pd.Series(up).mean()", "r['Current Price']", "r['Entry Price']", "r['Price']", "r['Weight %']"],
    "screener": ["p.max()", "high", "rupees[s].get(day)", "t['52W High']", "t['CMP']", "top"],
    "sectors": ["last.sum()", "q['CMP']"],
    "stock": ["b['Entry Price']", "eps", "float(p.iloc[0])", "line.get(d)", "n", "p.iloc[-1]", "p.iloc[0]", "p.max()", "p0", "p1", "r.eps", "r.rupees", "t[c]", "t[f'{m}M Sharpe']", "total('eps')", "year.max()"],
    "book_figures": ["px[d]"],
    "company": ["eps"],
    "data_checks": ["a[s]", "b[s]", "h", "top"],
    "everybody": ["p.iloc[-1]"],
    "index_counts": ["v"],
    "limit_trades": ["px.get(d)", "px[after[0]]"],
    "listed": ["close"],
    "market_figures": ["s.iloc[-1]"],
    "packed": ["hi", "lo"],
    "record": ["r['Entry Price']", "r['Exit Price']"],
    "slices": ["price_now"],
}


def test_a_figure_with_two_plain_decimals_is_a_price_or_is_printed_as_sent():
    for f in sorted([*(ROOT / "figures").glob("*.py"), *(ROOT / "lib").glob("*.py")]):
        found = {ast.unparse(c.args[0]) for c in ast.walk(ast.parse(f.read_text(encoding="utf-8"))) if isinstance(c, ast.Call) and len(c.args) > 1
                 and (getattr(c.func, "id", None) or getattr(c.func, "attr", None)) in ("number", "num", "round") and isinstance(c.args[1], ast.Constant) and c.args[1].value in (2, 3)}
        new = found - set(AS_SENT.get(f.stem, []))
        assert not new, f"{f.name}: {sorted(new)} is sent with two or three decimals: when the page prints fewer it is rounded twice. Send it with number(v, 4) or to_show(v), or add it to AS_SENT"


def test_an_index_close_on_the_border_is_the_whole_figure_and_nothing_else_is_let_through(tmp_path):
    """The Nifty 50 ended 1 January 2027 at 25,275.50. "25,276" is right, yet the check in the browser told it as a figure cut twice."""
    (tmp_path / "ask.mjs").write_text(
        f"import {{ exactHalves }} from {json.dumps((ROOT.parents[1] / 'scripts' / 'newlook_exact.mjs').as_uri())};\n"
        "console.log(JSON.stringify([...exactHalves(process.argv[2])]));\n", encoding="utf-8")
    closes = "date,key,close,pe\n2027-01-01,a,25275.5000,20.6\n2027-01-01,b,123456.2500,\n2027-01-01,c,25275.4900,\n2027-01-01,d,12.3500,\n2027-01-01,e,999.5000,\n2027-01-01,f,,\n"
    said = subprocess.run(["node", str(tmp_path / "ask.mjs"), closes], capture_output=True, text=True, check=True, timeout=60).stdout
    assert json.loads(said) == [["25,276", "25,275"], ["1,23,456.3", "1,23,456.2"]]      # a close under 1,000 could be taken for a per cent: not let through
    check = (ROOT.parents[1] / "scripts" / "newlook_check.mjs").read_text(encoding="utf-8")
    assert "exact.get(f) !== z[j]" in check and "nse_indices_recent.csv" in check
