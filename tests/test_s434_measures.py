"""S434: what one run was worth beside today's rule and the index, and how sure that is. Planted lines whose answer is known, and every figure once more by
a second way: a plain loop, the statistics module, the page's own file."""
from __future__ import annotations

import json
import statistics
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.engine.owntest import counts, measures
from src.engine.owntest.results import monthly

ROOT = Path(__file__).resolve().parents[1]


def days(first="1999-06-30", last="2026-12-31") -> pd.DatetimeIndex:
    return pd.bdate_range(first, last)


def line(seed: int, drift: float, noise: float = 0.01, first="1999-06-30", last="2026-12-31", base: pd.Series | None = None) -> pd.Series:
    """Daily closes from 1.0: `drift` a day on average, with noise of its own, on top of `base` if there is one."""
    t = days(first, last)
    r = np.random.default_rng(seed).normal(0, noise, len(t))
    r = r - r.mean() + drift + (0 if base is None else np.log(base.reindex(t)).diff().fillna(0).to_numpy())
    r[0] = 0
    return pd.Series(np.exp(np.cumsum(r)), index=t)


def ends(x: pd.Series) -> list[float]:
    """1 at the start, then the last close of each month: what the page draws."""
    return [1.0, *np.exp(np.cumsum(monthly(x).to_numpy())).tolist()]


INDEX = line(1, 0.0004)
LIVE = line(2, 0.0004, 0.004, base=INDEX)
BETTER = line(3, 0.0006, 0.002, base=LIVE)
ALIKE = line(4, 0.00001, 0.004, base=LIVE)


# ── the planted cases ─────────────────────────────────────────────────────────

def test_two_identical_runs_are_said_to_be_the_same():
    assert measures.replays(monthly(LIVE), monthly(LIVE)) == {"same": True}
    got = measures.beside(LIVE, LIVE)
    assert got["all"] == got["before"] == got["since"] == {"same": True} and all(ahead == 0 for _, ahead, _ in got["spans"])


def test_a_clearly_better_run_is_ahead_in_nearly_all():
    got = measures.beside(BETTER, LIVE)
    assert got["all"]["ahead"] >= 99 and got["before"]["ahead"] >= 95 and got["since"]["ahead"] >= 95
    assert 0 < got["all"]["low"] < got["all"]["gap"] < got["all"]["high"] and got["all"]["luck"] < 1
    turned = measures.beside(LIVE, BETTER)["all"]
    assert turned["ahead"] <= 1 and turned["gap"] == pytest.approx(-got["all"]["gap"], abs=1e-4) and turned["luck"] > 99


def test_a_run_like_the_other_is_a_toss():
    got = measures.beside(ALIKE, LIVE)["all"]
    assert 15 < got["ahead"] < 85 and got["low"] < 0 < got["high"] and 15 < got["luck"] < 85


def test_three_years_only_are_too_short_to_be_replayed():
    a, b = (x["2023-11-30":] for x in (BETTER, LIVE))
    got, own = measures.beside(a, b), measures.one(a, INDEX["2023-11-30":])
    assert got["all"] is None and got["before"] is None and got["since"] is None
    assert [r[0] for r in own["spans"]] == [1, 3] and [r[0] for r in got["spans"]] == [1, 3] and own["falls"]


def test_cash_does_not_pass_as_skill():
    """Half of the money in cash: half the swing, and the same Sharpe ratio; so it is never the better one for its cash alone."""
    half = (1 + .5 * LIVE.pct_change().fillna(0)).cumprod()
    a, b = measures.one(half, INDEX), measures.one(LIVE, INDEX)
    assert a["swing"] == pytest.approx(b["swing"] / 2, rel=.03) and a["sharpe"] == pytest.approx(b["sharpe"], abs=.03) and a["beta"] == pytest.approx(b["beta"] / 2, rel=.03)
    told = measures.with_cash(LIVE, .5)
    assert told["y"] == pytest.approx(100 * (half.iloc[-1] ** (365.25 / (half.index[-1] - half.index[0]).days) - 1), abs=1e-3) and told["fall"] == pytest.approx(100 * (half / half.cummax() - 1).min(), abs=1e-3)
    assert measures.with_cash(LIVE, 0)["fall"] == pytest.approx(b["falls"][0][3], abs=1e-3)


def test_another_list_begins_later_and_is_set_beside_the_same_months():
    """A list from April 2016 has no month before 2010, and a check on another day begins a month sooner: only the months both have count."""
    late = BETTER["2016-03-31":]
    got = measures.beside(late, LIVE["2016-03-31":])
    assert got["before"] is None and got["since"]["ahead"] == got["all"]["ahead"]
    early = BETTER["1999-06-10":] if BETTER.index[0] < pd.Timestamp("1999-06-10") else pd.concat([pd.Series([1.0], index=[pd.Timestamp("1999-06-15")]), BETTER * 1.01])
    assert len(monthly(early)) == len(monthly(LIVE)) + 1
    assert measures.beside(early, LIVE)["all"]["gap"] == pytest.approx(measures.beside(BETTER, LIVE)["all"]["gap"], abs=.1)


# ── every figure by a second way ──────────────────────────────────────────────

def simple(x: pd.Series) -> list[float]:
    """Changes month by month from the last close of each month, in a plain loop."""
    ends = {}
    for d, v in x.items():
        ends[d.year, d.month] = v
    v = list(ends.values())
    return [b / a - 1 for a, b in zip(v, v[1:], strict=False)]


def test_the_swings_by_the_statistics_module():
    r, x = simple(BETTER), simple(INDEX)
    got = measures.one(BETTER, INDEX)
    swing = statistics.pstdev(r) * 12 ** .5
    down = (sum(min(v, 0) ** 2 for v in r) / len(r)) ** .5 * 12 ** .5
    mean = statistics.fmean(r) * 12
    assert got["swing"] == pytest.approx(100 * swing, abs=1e-3) and got["sharpe"] == pytest.approx(mean / swing, abs=1e-3) and got["sortino"] == pytest.approx(mean / down, abs=1e-3)
    assert got["beta"] == pytest.approx(statistics.covariance(r, x) / statistics.variance(x), abs=1e-3)
    from src.core.config import RISK_FREE_RATE
    assert got["less"] == [pytest.approx((mean - RISK_FREE_RATE) / swing, abs=1e-3), 100 * RISK_FREE_RATE]


def test_the_spans_by_products():
    r, x = simple(BETTER), simple(INDEX)
    for years, n, middle, worst, best, gained, ahead in measures.one(BETTER, INDEX)["spans"]:
        k, prod = 12 * years, lambda v: float(np.prod([1 + q for q in v]))
        a = [prod(r[i:i + k]) for i in range(len(r) - k + 1)]
        b = [prod(x[i:i + k]) for i in range(len(r) - k + 1)]
        y = sorted(100 * (v ** (1 / years) - 1) for v in a)
        assert (n, gained, ahead) == (len(a), sum(v > 1 for v in a), sum(p > q for p, q in zip(a, b, strict=True)))
        assert (middle, worst, best) == (pytest.approx(statistics.median(y), abs=1e-3), pytest.approx(y[0], abs=1e-3), pytest.approx(y[-1], abs=1e-3))


def test_the_falls_by_a_walk_from_day_to_day():
    got = measures.one(LIVE, INDEX)
    high, at, low, low_at, seen = -1.0, None, 9.0, None, []
    for d, v in LIVE.items():
        if v >= high:
            if at is not None and low < high:
                seen.append((low / high - 1, at, low_at, d))
            high, at, low = v, d, v
        elif v < low:
            low, low_at = v, d
    if low < high:
        seen.append((low / high - 1, at, low_at, None))
    seen.sort()
    for row, (pct, a, b, c) in zip(got["falls"], seen, strict=False):
        assert row[:3] == [str(a.date()), str(b.date()), None if c is None else str(c.date())] and row[3] == pytest.approx(100 * pct, abs=1e-3)
        assert row[4:] == [(b - a).days, None if c is None else (c - b).days]
    assert got["many"] == sum(round(100 * p, 1) <= -20 for p, *_ in seen)
    lasted = [((c or LIVE.index[-1]) - a).days for _, a, _, c in seen]
    assert got["long"][2] == max(lasted)
    top, daily, weeks = 0.0, [], {}
    for d, v in LIVE.items():
        top = max(top, v)
        daily.append(100 * (v / top - 1))
        key = (d + pd.Timedelta(days=(4 - d.weekday()) % 7)).date()
        weeks[key] = min(weeks.get(key, 0.0), daily[-1])
    deep, share = list(weeks.values()), lambda v: 100 * sum(v) / len(v)
    assert got["below"] == {"days": pytest.approx(share([v < 0 for v in daily]), abs=1e-3), "deep": pytest.approx(share([round(v, 1) <= -20 for v in deep]), abs=.2),
                            "middle": pytest.approx(statistics.median(deep), abs=1e-3), "average": pytest.approx(statistics.fmean(deep), abs=1e-3)}
    assert min(got["low"]) == pytest.approx(got["falls"][0][3], abs=.06) and len(got["low"]) == len(monthly(LIVE))


def test_the_worst_months_and_the_years():
    got, r, m = measures.one(LIVE, INDEX), simple(LIVE), monthly(LIVE)
    assert got["worst"]["month"] == [str(m.index[r.index(min(r))]), pytest.approx(100 * min(r), abs=1e-3)]
    twelve = [float(np.prod([1 + v for v in r[i:i + 12]])) - 1 for i in range(len(r) - 11)]
    i = twelve.index(min(twelve))
    assert got["worst"]["year"] == [str(m.index[i]), str(m.index[i + 11]), pytest.approx(100 * twelve[i], abs=1e-3)]
    for y, n, pct in got["years"]:
        here = [v for v, p in zip(r, m.index, strict=True) if p.year == y]
        assert n == len(here) and pct == pytest.approx(100 * (float(np.prod([1 + v for v in here])) - 1), abs=1e-3)


def test_the_replays_are_those_of_the_page_and_of_a_plain_loop():
    """The page's own pieces (counts.pieces), month by month instead of by sums; and a loop that knows nothing of either, with a draw of its own."""
    a, b = monthly(ALIKE).to_numpy(), monthly(LIVE).to_numpy()
    got, n = measures.replays(a, b), len(a)
    i = counts.pieces(n, measures.REPLAYS, np.random.default_rng(measures.SEED))
    ga, gb = a[i].mean(1), b[i].mean(1)
    gap = 100 * (np.exp(12 * ga) - np.exp(12 * gb))
    assert got["ahead"] == round(100 * (ga > gb).mean()) and (got["low"], got["high"]) == tuple(pytest.approx(v, abs=1e-3) for v in np.percentile(gap, (5, 95)))
    ratio = lambda r: r[i].mean(1) / r[i].std(1)
    assert got["sharpe"] == round(100 * (ratio(np.expm1(a)) > ratio(np.expm1(b))).mean())
    rng, ahead = np.random.default_rng(99), 0
    for _ in range(3000):
        when = []
        while len(when) < n:
            s = int(rng.integers(0, n))
            when += [(s + j) % n for j in range(12)]
        when = when[:n]
        ahead += sum(a[j] - b[j] for j in when) > 0
    assert got["ahead"] == pytest.approx(100 * ahead / 3000, abs=3)


def test_todays_rule_has_one_figure_here_and_on_the_page():
    """From the months the page's file holds of it: the same swing, ratios and move with the index as its own table of measures."""
    made = json.loads((ROOT / "data/backtest_page.json").read_text(encoding="utf-8"))
    own, ix = made["own"]["sets"][0]["me"], made["ixme"]
    when = pd.period_range("1999-07", periods=len(own) - 1, freq="M")
    got = measures.swings(*(pd.Series(np.diff(np.log(v)), index=when) for v in (own, ix)))
    told = [row[0] for row in made["R"]["jan"]["meas"][:4]]
    assert [got["swing"], got["sharpe"], got["sortino"], got["beta"]] == [pytest.approx(v, abs=.011) for v in told]


# ── the run as the site makes it ──────────────────────────────────────────────

@pytest.fixture
def site(monkeypatch):
    """run_one with planted lines in the place of the engine's: what it ran is written down."""
    from types import SimpleNamespace

    from src.engine.owntest import files, parts, results
    from src.newlook import own_test
    lines, ran = {"1": (LIVE, 2.0), "1~shares_25": (BETTER, 14.0), "1~shares_30": (LIVE, 1.0), "1~list_mid150": (BETTER["2016-03-31":], 2.0), "1~from_201": (LIVE["2016-03-31":], 2.0)}, []

    def own_run(p, t, level, **_):
        ran.append(t.text)
        x, cash = lines[t.text]
        none = {k: None for k in ("after_tax", "lakh_after_tax", "sold_a_year", "shares_held", "fewest_held", "won", "days_held", "waits", "idle", "first", "before_2010", "since_2010",
                                  "index_after_tax")}
        ix = INDEX.reindex(x.index)
        return none | dict(a_year=1.0, lakh=1.0, index_a_year=1.0, index_lakh=1.0, fall={"pct": -1.0}, index_fall={"pct": -1.0}, last="2026-12-31", months=330, cash=cash, years=[], month_ends=ends(x),
                           index_month_ends=ends(ix), line=x, index=ix, account=None)
    monkeypatch.setattr(files, "panel", lambda key: SimpleNamespace(lock=True))
    monkeypatch.setattr(files, "level", lambda name: INDEX)
    monkeypatch.setattr(results, "own_run", own_run)
    monkeypatch.setattr(parts, "listed", lambda *_: {})
    monkeypatch.setattr(parts, "lay", lambda *_: {})
    held: dict = {}
    return SimpleNamespace(run=lambda text: own_test.run_one(text, "2026-12-31", lambda part: None, held), ran=ran)


def test_the_live_rules_are_run_beside_every_test_and_only_once(site):
    one = site.run("1~shares_25")
    assert site.ran == ["1~shares_25", "1"] and one["live"]["me"][-1] != one["yours"]["me"][-1] and "ix" not in one["live"]
    assert one["beside"]["all"]["ahead"] >= 99 and one["yours"]["sure"]["all"]["ahead"] >= 99
    assert one["beside"]["cash"] == measures.with_cash(LIVE, .12)
    two = site.run("1~shares_30")
    assert site.ran == ["1~shares_25", "1", "1~shares_30"] and two["beside"]["all"] == {"same": True} and two["beside"]["cash"] is None
    json.dumps([one, two], allow_nan=False)


def test_a_test_of_the_rule_itself_is_set_beside_the_index_only(site):
    got = site.run("1")
    assert site.ran == ["1"] and got["beside"] is None and got["yours"]["sure"]["all"]["ahead"] is not None and got["live"]["y"] == got["yours"]["y"]


def test_another_list_has_the_live_rules_over_its_own_months(site):
    got = site.run("1~list_mid150")
    assert sorted(site.ran) == ["1~from_201", "1~list_mid150"] and got["beside"]["before"] is None and got["beside"]["since"]["ahead"] >= 90
    assert got["yours"]["st"]["from"] == got["live"]["st"]["from"] == "2016-04"


# ── what few months carry of a lead ───────────────────────────────────────────

def loops(a: pd.Series, b: pd.Series, out: list[str]) -> float:
    """Points a year of a over b by plain products of simple changes, a taking b's change in the months `out`."""
    x = y = 1.0
    for m, p, q in zip(a.index, np.expm1(a), np.expm1(b), strict=True):
        x, y = x * (1 + (q if str(m) in out else p)), y * (1 + q)
    return 100 * (x ** (12 / len(a)) - y ** (12 / len(a)))


def test_five_months_by_a_second_way():
    a, b = monthly(ALIKE), monthly(INDEX)
    got = measures.few(a, b)
    ranked = sorted(((np.expm1(p) - np.expm1(q), str(m)) for m, p, q in zip(a.index, a, b, strict=True)), reverse=True)
    best, worst = [m for _, m in ranked[:5]], [m for _, m in ranked[::-1][:5]]
    assert [r[0] for r in got["best"]] == best and [r[0] for r in got["worst"]] == worst
    assert [r[1] - r[2] for r in got["best"]] == pytest.approx([100 * v for v, _ in ranked[:5]], abs=1e-3)
    assert got["gap"] == pytest.approx(loops(a, b, []), abs=1e-3) and got["less"] == pytest.approx([loops(a, b, best), loops(a, b, worst)], abs=1e-3)
    assert got["less"][0] < got["gap"] < got["less"][1]
    own = measures.one(ALIKE, INDEX)["alone"]
    still = monthly(ALIKE).sort_values()
    grown = lambda v: 100 * (float(np.prod(1 + np.expm1(v))) ** (12 / len(still)) - 1)
    assert own == pytest.approx([grown(still), grown(still[:-5]), grown(still[5:])], abs=1e-3)


def test_how_usual_it_is_by_a_loop_with_another_draw():
    a, b = monthly(BETTER), monthly(LIVE)
    lead = (a - b).to_numpy() - (a - b).mean() + .0004          # a lead its five best months can carry
    got = measures.few(b + lead, b)
    rng, n, there, gone = np.random.default_rng(99), len(lead), 0, 0
    for _ in range(3000):
        past = [lead[(s + k) % n] for s in rng.integers(0, n, n // 12 + 1) for k in range(12)][:n]
        if sum(past) > 0:
            there += 1
            gone += sum(sorted(past)[:-5]) <= 0
    assert 2 < got["turned"] < 98 and got["turned"] == pytest.approx(100 * gone / there, abs=3)


def test_a_lead_made_in_five_months_is_gone_without_them_and_an_even_one_stays():
    b = monthly(LIVE)
    bump = b.copy() * 0
    bump.iloc[[20, 80, 140, 200, 260]] = .08
    got = measures.few(b + bump, b)
    assert got["gap"] > 1 and got["less"][0] == pytest.approx(0, abs=1e-6) and got["worst"] == [] and got["less"][1] == got["gap"]
    assert sorted(r[0] for r in got["best"]) == [str(b.index[i]) for i in (20, 80, 140, 200, 260)]
    even = measures.few(b + .002, b)
    assert even["less"][0] == pytest.approx(even["gap"] * (len(b) - 5) / len(b), rel=.01) and even["turned"] == 0


def test_a_run_that_was_behind_is_told_by_its_worst_months():
    a, b = monthly(ALIKE), monthly(LIVE)
    one, turned = measures.few(a, b), measures.few(b, a)
    assert [r[0] for r in one["best"]] == [r[0] for r in turned["worst"]] and one["turned"] == turned["turned"]


def test_a_handful_of_months_and_two_identical_runs_have_no_five():
    a, b = monthly(BETTER), monthly(LIVE)
    assert measures.few(a[-20:], b[-20:]) is None and measures.few(a, a) == {"same": True} and measures.alone(a[-20:]) is None
    assert measures.few(a[-30:], b[-30:])["turned"] is None and measures.beside(BETTER, LIVE)["few"]["turned"] is not None
