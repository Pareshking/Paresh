"""S388: the engine of a reader's own test. It is the live engine with waiting off; no share is dealt at a price limit with it on;
the account adds up; every setting does what its sentence says, read again here from the prices by other means."""
from __future__ import annotations

import functools
import gc
import weakref

import numpy as np
import pandas as pd
import pytest

from src.engine import after_tax, backtester as bt
from src.engine import rebalance_calendar as rc
from src.engine.owntest import account as ac
from src.engine.owntest import panel as pn
from src.engine.owntest import settings as st

ROWS, N = 1500, 44
SECTORS = {f"S{i:02d}": f"Sector {i % 5}" for i in range(N)}
FIRST = (pd.Period("2020-03", "M") - st.FIRST_BOOK).n          # the first month there is a year of prices behind
LAST = (pd.Period("2023-08", "M") - st.FIRST_BOOK).n


@functools.lru_cache(maxsize=1)
def prices() -> pd.DataFrame:
    rng = np.random.default_rng(11)
    drift, vol = rng.normal(0.0006, 0.0008, N), rng.uniform(0.008, 0.035, N)
    x = np.exp(np.cumsum(rng.normal(drift, vol, (ROWS, N)), axis=0) + 0.10 * np.sin(np.arange(ROWS)[:, None] / rng.uniform(20, 90, N)))
    x *= rng.uniform(20, 900, N)
    x[rng.random(x.shape) < 0.01] = np.nan
    x[:500, 7] = np.nan                                         # a later listing
    x[1100:, 9] = np.nan                                        # one that stops
    return pd.DataFrame(x, index=pd.bdate_range("2018-01-01", periods=ROWS), columns=list(SECTORS))


@functools.lru_cache(maxsize=1)
def membership() -> dict:
    names = list(SECTORS)
    return {"schema_version": 2, "index": "x", "aliases": {}, "baseline": {"date": "2018-01-01", "symbols": names[:40]},
            "changes": [{"date": "2021-03-31", "added": names[40:], "removed": names[:4]}]}


@functools.lru_cache(maxsize=1)
def index() -> pd.Series:
    rng = np.random.default_rng(3)
    return pd.Series(100 * np.exp(np.cumsum(rng.normal(0.0003, 0.011, ROWS)) + 0.12 * np.sin(np.arange(ROWS) / 70)), index=prices().index)


class Files:
    """What own_test_tables.Tables gives, made up: some days at a limit, one split, all of a day's trading."""

    def __init__(self, seed: int = 5, share: float = 0.06):
        rng = np.random.default_rng(seed)
        self.lock = np.where(rng.random((ROWS, N)) < share, rng.choice([-2, -1, 1, 2], (ROWS, N)), 0).astype(np.int8)
        self.whole = np.ones((ROWS, N))
        self.whole[:900, 3] = 5.0

    def lock_grid(self, dates, columns):
        return self.lock

    def ratio(self, close, dates, columns):
        return self.whole

    def turnover(self):
        return pd.Series(9000.0, index=prices().index)


@functools.lru_cache(maxsize=1)
def value() -> pd.DataFrame:
    rng = np.random.default_rng(8)
    return pd.DataFrame(np.exp(rng.normal(np.linspace(-1, 4, N), 0.4, (ROWS, N))), index=prices().index, columns=prices().columns)


@functools.lru_cache(maxsize=1)
def opens() -> pd.DataFrame:
    """Each day's first price: a little over the close before it, as far as the share traded."""
    return (prices().ffill().shift(1) * 1.004).where(prices().notna())


@functools.lru_cache(maxsize=4)
def panel(locks: bool = True, join: bool = True) -> pn.Panel:
    big = {**membership(), "baseline": {"date": "2018-01-01", "symbols": list(SECTORS)[:12]}, "changes": []}
    caps = prices().ffill() * np.linspace(1, 80, N)
    return pn.Panel(prices(), membership(), SECTORS, levels=lambda name: index(), large=lambda name: big, tables=Files() if locks else None, value=value,
                    caps=lambda p: caps, opens=lambda p: (opens() / prices()).to_numpy("float32"), join_labels=join)


def test(**changes) -> tuple[pn.Panel, st.Rules, ac.Account]:
    r = st.make({"from": str(FIRST), "to": str(LAST + 1), "place": "30", "early": "off", **changes}).rules
    p = panel()
    return p, r, ac.run(p, r, books=True)


test.__test__ = False


# ── the live engine ───────────────────────────────────────────────────────────

LIVE = dict(top_n=20, rebal_freq=21, config_weights=st.LIVE_WEIGHTS, cost_bps=30.0, buffer_n=30, ema_period=50, exit_ema_period=200, high_pct=0.8, stock_cap=0.05,
            sector_cap=0.4, fill_rule_from=rc.THROUGHOUT, members_only_scoring_from=rc.THROUGHOUT, hold_cap=0.15, buy_size=0.05, weight_reset_months=(3, 9))
SAME = {"today": ({}, {}), "until December": ({"place": "25", "keepavg": "50"}, {"buffer_n": 25, "exit_ema_period": 50}),
        "ten shares": ({"shares": "10", "place": "22"}, {"top_n": 10, "buffer_n": 22, "stock_cap": 0.1, "buy_size": 0.1, "hold_cap": 0.25}),
        "a plain rise of a year": ({"months": "12", "divide": "off"}, {"config_weights": (0, 0, 0, 0, 1), "score_method": "return"}),
        "the last week left out": ({"skip": "5"}, {"score_skip": 5}), "one per cent": ({"cost": "1.0"}, {"cost_bps": 100.0}),
        "other distances": ({"buyhigh": "0-10", "keephigh": "30", "buyavg": "100"}, {"high_pct": 0.9, "exit_high_pct": 0.7, "ema_period": 100}),
        "near its highest price ever, two years on file": ({"ever": "8", "everkeep": "16", "everyears": "2"}, {"ath_pct": 0.92, "exit_ath_pct": 0.84, "ath_min_years": 2.0}),
        "near it for buying only": ({"ever": "5"}, {"ath_pct": 0.95, "exit_ath_pct": 1e-9}),
        "only the shares that came later": ({"ever": "8", "everkeep": "8", "everyears": "30"}, {"ath_pct": 0.92, "exit_ath_pct": 0.92, "ath_min_years": 30.0}),
        "averages of three and two days": ({"buyavg": "3", "keepavg": "2"}, {"ema_period": 3, "exit_ema_period": 2}),
        "kept within two and a half per cent": ({"buyhigh": "0-2", "keephigh": "2.5"}, {"high_pct": 0.98, "exit_high_pct": 0.975}),
        "set thirty": ({"place": "35"}, {"top_n": 30, "buffer_n": 35, "ema_period": 200, "exit_ema_period": None}),
        "set nearhigh": ({"place": "25"}, {"buffer_n": 25, "high_pct": 0.9, "exit_ema_period": None}),
        "set week_december": ({"place": "25"}, {"buffer_n": 25, "score_skip": 5, "exit_ema_period": None}), "set week_live": ({}, {"score_skip": 5})}


@pytest.fixture
def no_dust(monkeypatch):
    """What rounding leaves of a buy there was no cash for (1e-17 of the account) is no holding here (account.NOTHING), and one to run_backtest. Its
    repair there is in the ranking's part of S342, which waits for the user; until then it is made here, so that all the rest is held to eleven places."""
    theirs = bt._fixed_buys
    monkeypatch.setattr(bt, "_fixed_buys", lambda target, standing, *a, **k: theirs(target, standing.where(standing > ac.NOTHING, 0.0), *a, **k))


@pytest.mark.parametrize("name", SAME)
def test_with_waiting_off_it_is_run_backtest(name, no_dust):
    mine, theirs = SAME[name]
    p = panel(locks=False, join=False)
    a = ac.run(p, st.make({"from": str(FIRST), "to": str(LAST + 1), "place": "30", "early": "off", "locked": "any", **mine}, name[4:] if name.startswith("set ") else "live").rules, tax=False)
    fn = bt.run_backtest
    while hasattr(fn, "__wrapped__"):
        fn = fn.__wrapped__
    end = st.FIRST_BOOK + LAST
    frame = prices().loc[:prices().index[prices().index > end.end_time][0]]
    got = fn("x", frame, _benchmark_close=index(), sector_map=SECTORS, _membership=membership(), backtest_months=LAST - FIRST + 1, stateful_history=True,
             history_start=(st.FIRST_BOOK + FIRST).start_time, _actions=[], **{**LIVE, **theirs})
    line = pd.Series(got["equity_curve"]).dropna()
    assert len(line) == len(a.line)
    assert np.abs(line.to_numpy() / a.line.to_numpy() - 1).max() < 1e-11
    trades = pd.DataFrame(got["closed_trades"])
    theirs_sold = {(s, pd.Timestamp(d)) for s, d, z in zip(trades["Symbol"], trades["Exit Date"], trades["Status"], strict=True) if z == "Closed"}
    assert theirs_sold == {(p.cols[x.share], p.dates[x.sold]) for x in a.trades if x.sold is not None}
    assert len(theirs_sold) > 20
    if "ever" in mine or "everkeep" in mine:                    # the rule does something here
        assert (a.line.to_numpy() != test(locked="any")[2].line.to_numpy()).any()


# ── waiting ───────────────────────────────────────────────────────────────────

def _real_units(p: pn.Panel, a: ac.Account) -> list[tuple[int, dict[int, float]]]:
    """What the account holds after every fill, in units of one rupee's account: a book is kept as parts of its own worth."""
    out = []
    for row, units, cash, line, cost in a.books:
        worth = cash + sum(u * p.ff[row, j] for j, u in units.items())
        out.append((row, {j: u * line * (1 - cost) / worth for j, u in units.items()}))
    return out


@pytest.mark.parametrize("changes", [{}, {"locked": "day"}, {"stop": "10"}, {"trail": "15", "shares": "10", "place": "20"}, {"even": "1"}, {"daily": "all"}, {"stop": "10", "next": "on"}])
def test_nothing_is_dealt_at_a_price_limit(changes):
    p, r, a = test(**changes)
    level = 1 if r.locked == "close" else 2
    held: dict[int, float] = {}
    for row, now in _real_units(p, a):
        for j in {*held, *now}:
            move = now.get(j, 0.0) - held.get(j, 0.0)
            size = max(held.get(j, 0.0), now.get(j, 0.0))
            if move < -1e-3 * size:                              # under a thousandth: the cost taken with the first day's gain
                assert p.lock[row, j] > -level, (p.dates[row], p.cols[j], "sold at its lower limit")
            if move > 1e-3 * size:
                assert p.lock[row, j] < level, (p.dates[row], p.cols[j], "bought at its upper limit")
        held = now
    assert [w for w in a.waits if w[0] == "purchase"] and (r.daily or [w for w in a.waits if w[0] == "sale"])


def test_a_sale_waits_for_the_first_close_away_from_the_limit():
    p, r, a = test()
    for kind, j, asked, row, _, _ in a.waits:
        due = asked + 1
        if kind == "sale":
            assert (p.lock[due:row, j] < 0).all() or not p.traded[due:row, j].all()
            assert p.lock[row, j] >= 0
        if kind == "purchase":
            assert p.lock[due, j] > 0 and p.lock[row, j] <= 0


@pytest.mark.parametrize("changes", [{}, {"stop": "10", "next": "on"}, {"shares": "5", "place": "10"}, {"idle": "6"}, {"half": "on"}, {"thin": "on"}, {"fill": "open"}, {"review": "d10"}])
def test_the_account_adds_up(changes):
    """The line is worked out again from the books alone: units, prices and cash."""
    p, r, a = test(**changes)
    ff, first = p.ff, a.books[0][0]
    for (row, units, cash, line, cost), after in zip(a.books, [*[b[0] for b in a.books[1:]], None], strict=True):
        worth = cash + sum(u * ff[row, j] for j, u in units.items())
        assert cash > -0.006, "the account never owes more than a fee"
        nxt = after if after is not None else len(a.line) - 1 + first
        if nxt == row or r.fill == "open" or r.idle:
            continue
        x = cash + sum(u * ff[row + 1, j] for j, u in units.items())
        same_day = [b for b in a.books if b[0] == row + 1]
        if not same_day:
            assert a.line.iloc[row + 1 - first] / line == pytest.approx(x / worth - cost, rel=1e-9)
    assert abs(sum(1 for x in a.trades if x.sold is None) - len(a.books[-1][1])) == 0


@pytest.mark.parametrize("changes", [{}, {"shares": "5", "place": "10"}, {"half": "on"}])
def test_at_the_next_open_the_old_book_earns_to_the_open_and_the_new_one_from_there(changes):
    """S425. The line of every day, worked out again from the books, the closes and the opens: on the day of the orders the shares sold earn from
    the evening before to the open, the shares bought from the open to the close, and the costs come off that day. The first day counts too."""
    p = panel(locks=False)
    a = ac.run(p, st.make({"from": str(FIRST), "to": str(LAST + 1), "place": "30", "early": "off", "fill": "open", **changes}).rules, books=True)
    close = prices().ffill().to_numpy()
    first = np.where(opens().notna(), opens(), close)                       # a share without a first price that day is dealt in at the close
    worth = lambda book, at: book[1] + sum(u * at[j] for j, u in book[0].items())
    dealt, line, held = {b[0]: (b[1], b[2], b[4]) for b in a.books}, [1.0], ({}, 1.0)
    begin = a.books[0][0] - 1
    assert a.line.index[0] == p.dates[begin] and a.line.iloc[0] == 1.0      # the rupee is counted from the evening before the first purchase
    for d in range(begin + 1, begin + len(a.line)):
        if d in dealt:
            new = dealt[d]
            step = worth(held, first[d]) / worth(held, close[d - 1]) * (worth(new, close[d]) / worth(new, first[d]) - new[2])
            held = new[:2]
        else:
            step = worth(held, close[d]) / worth(held, close[d - 1])
        line.append(line[-1] * step)
    assert len(dealt) > 20 and np.allclose(a.line, line, rtol=1e-6, atol=0)


def test_a_share_at_its_limit_waits_at_the_open_too_and_gets_the_open_of_the_day_it_is_free():
    p, _, a = test(fill="open")
    came = [(j, due, row) for kind, j, asked, row, *_ in a.waits if kind == "purchase" for due in [asked + 2]]
    assert came and all(p.lock[due, j] > 0 and p.lock[row, j] <= 0 and row > due for j, due, row in came)
    assert all(p.lock[x.bought, x.share] <= 0 for x in a.trades) and all(p.lock[x.sold, x.share] >= 0 for x in a.trades if x.sold is not None)
    paid = {(x.share, x.bought): x.paid for x in a.trades if x.waited_for == "limit"}
    got = [(paid[j, row], opens().iloc[row, j]) for j, _, row in came if (j, row) in paid and np.isfinite(opens().iloc[row, j])]
    assert got and all(x == pytest.approx(y, rel=1e-6) for x, y in got)


def test_the_opens_are_read_for_this_choice_alone_and_once():
    asked, part = [], (opens() / prices()).to_numpy("float32")
    made = lambda part: pn.Panel(prices(), membership(), SECTORS, levels=lambda name: index(), opens=lambda p: asked.append(1) or part)
    p, rules = made(part), lambda fill: st.make({"from": str(FIRST), "to": str(LAST + 1), "fill": fill}).rules
    ac.run(p, rules("close")), ac.run(p, rules("next"))
    assert not asked
    ac.run(p, rules("open")), ac.run(p, rules("open"))
    assert len(asked) == 1 and p.open_prices(np.array([700])).part.dtype == np.float32
    with pytest.raises(pn.Missing, match="^opening prices$"):
        ac.run(made(None), rules("open"))
    day = ac.run(p, rules("open")).reviews[3]["fill"]
    short = part.copy()
    short[day] = np.nan                                                     # a night the file was not written: no test at the close under the name of the open
    with pytest.raises(pn.Missing, match=f"^opening prices of {p.dates[day].day} {p.dates[day]:%B %Y}$"):
        ac.run(made(short), rules("open"))
    short[day], short[day - 1] = part[day], np.nan                          # a day without orders is not asked for
    ac.run(made(short), rules("open"))


def test_a_stuck_sale_keeps_its_money_and_the_last_ranked_wait():
    p, r, a = test(shares="10", place="20")
    waited = {(w[1], w[2]) for w in a.waits if w[0] in ("money", "no money")}
    assert waited
    for _m, q in enumerate(a.reviews):
        late = [j for j in q["bought"] if (j, q["at"]) in waited]
        if late:
            assert q["waiting"], "money is only waited for while a sale waits"
            in_time = [x.place for x in a.trades if x.bought == q["fill"]]
            assert max(in_time, default=0) <= max([x.place for x in a.trades if x.asked == q["at"] and x.waited_for == "money"] or [10 ** 6])


def test_a_waiting_purchase_waits_for_its_money_too():
    """The share is free again while the money for it is still in a sale nobody takes: the purchase is made with that money, not dropped."""
    free = Files(share=0.0)
    p = pn.Panel(prices(), membership(), SECTORS, levels=lambda name: index(), large=lambda name: membership(), tables=free, value=value)
    r = st.make({"from": str(FIRST), "to": str(LAST + 1), "shares": "10", "place": "20", "early": "off"}).rules
    q = next(q for q in ac.run(p, r).reviews if len(q["sold"]) == len(q["bought"]) == 1 and q["cash"] < 1e-6)
    due, (out,), (into,) = q["fill"], q["sold"], q["bought"]
    free.lock[due:due + 4, out], free.lock[due, into] = -1, 1
    p.lock = free.lock_grid(None, None)
    a = ac.run(p, r, books=True)
    (sale,), (buy,) = ([w for w in a.waits if w[0] == k] for k in ("sale", "purchase"))
    assert (sale[1], sale[3]) == (out, due + 4) and (buy[1], buy[3]) == (into, due + 4)
    assert buy[5] == pytest.approx(0.1, rel=0.4) and not [w for w in a.waits if w[0] not in ("sale", "purchase")]


def test_a_share_sold_by_a_stop_is_not_bought_again_with_what_waited():
    """Part of a purchase waits for the money of a stuck sale; the share is sold by its stop meanwhile. Then the money comes and stays (NIITLTD, August 2015)."""
    free, px = Files(share=0.0), prices().copy()
    made = lambda: pn.Panel(px, membership(), SECTORS, levels=lambda name: index(), large=lambda name: membership(), tables=free, value=value)
    r = st.make({"from": str(FIRST), "to": str(LAST + 1), "shares": "10", "place": "20", "early": "off", "stop": "10"}).rules
    p = made()
    a = ac.run(p, r, books=True)
    part = lambda row, j: next(u[j] * p.ff[row, j] for at, u, *_ in reversed(a.books) if at < row and j in u)
    q = next(q for q in a.reviews if len(q["sold"]) == len(q["bought"]) == 1 and q["cash"] < 1e-6 and part(q["fill"], q["sold"][0]) < .08)
    due, (out,), (into,) = q["fill"], q["sold"], q["bought"]
    free.lock[due:due + 6, out] = -1
    px.iloc[due + 2:, into] *= .8                               # 20% down on the second day, sold on the third
    p = made()
    a = ac.run(p, r)
    mine = [x for x in a.trades if x.share == into and due <= x.bought <= due + 8]
    assert [(x.bought, x.sold, x.broke) for x in mine] == [(due, due + 3, ("stop",))]
    assert [(w[0], w[3]) for w in a.waits if w[1] == into and w[2] == q["at"]] == [("purchase dropped", due + 3)]
    assert [w[3] for w in a.waits if w[0] == "sale" and w[1] == out and w[2] == q["at"]] == [due + 6]


def test_the_tax_goes_by_the_day_an_order_was_filled():
    r = st.make({"exempt": "0"}).rules
    day = pd.Timestamp("2020-05-29")
    for held, rate in ((pd.DateOffset(months=12), r.tax_short), (pd.DateOffset(months=12, days=1), r.tax_long)):
        book = ac.Ledger(r)
        book.due(day)
        book.move(0, 10.0, 100.0, day, 0.0)
        book.move(0, 0.0, 200.0, day + held, 0.0)
        assert book.due(pd.Timestamp("2022-05-31")) == pytest.approx(1000 * rate)


def test_the_tax_is_the_sites_own_replay():
    """Without costs the two ledgers are one to the last figures; with them ours takes the costs off the gain."""
    p, r, _ = test()
    a = ac.run(p, r, books=True, times=0.0)
    replay = after_tax.Replay((st.FIRST_BOOK + FIRST).start_time, taxed=True, cost=0.0)
    for row, units, *_ in a.books:
        if any(q["fill"] == row for q in a.reviews):
            px = pd.Series(p.ff[row], index=p.cols)
            replay.rebalance(p.dates[row], px, pd.Series({p.cols[j]: u * p.ff[row, j] for j, u in units.items()}, dtype=float))
    b = ac.run(p, st.replace(r, locked=""), books=True, times=0.0)
    replay = after_tax.Replay((st.FIRST_BOOK + FIRST).start_time, taxed=True, cost=0.0)
    for row, units, *_ in b.books:
        replay.rebalance(p.dates[row], pd.Series(p.ff[row], index=p.cols), pd.Series({p.cols[j]: u * p.ff[row, j] for j, u in units.items()}, dtype=float))
    last = p.dates.get_loc(b.line.index[-1])
    got = replay.finish(b.line.index[-1], pd.Series(p.ff[last], index=p.cols))
    assert b.taxed.iloc[-1] * ac.CAPITAL == pytest.approx(got["after_liquidation"], rel=1e-9)


# ── the settings, one by one ──────────────────────────────────────────────────

def _bought(a):
    return [(x.share, x.asked, x.bought) for x in a.trades]


def _wilder(x: pd.Series, n: int) -> pd.Series:
    d = x.diff()
    up, down = d.clip(lower=0), -d.clip(upper=0)
    return 100 - 100 / (1 + up.ewm(alpha=1 / n, adjust=False, min_periods=n).mean() / down.ewm(alpha=1 / n, adjust=False, min_periods=n).mean())


def _year_high(x: pd.Series, i: int) -> float:
    day = x.index[i]
    return x.iloc[max(x.index.searchsorted(day - pd.DateOffset(years=1), side="right") - 1, 0):i + 1].max()


def on_every_purchase(rule):
    def check(p, r, a):
        px = prices()
        assert len(a.trades) > 15
        for j, i, _ in _bought(a):
            assert rule(px.iloc[:, j], i, j), (p.cols[j], p.dates[i])
    return check


def _young(x: pd.Series, i: int, years: float) -> bool:
    """On file from the first week, and not for so many years: it may have stood higher before."""
    first = x.first_valid_index()
    return x.index.get_loc(first) <= 5 and (x.index[i] - first).days < years * 365.25


def on_every_sale(rule):
    def check(p, r, a):
        px, n = prices(), 0
        for x in a.trades:
            if x.sold is not None:
                n += bool(rule(px.iloc[:, x.share], x))
        assert n, "the rule sold something"
    return check


def fewer_than(k, v=1.0):
    return lambda p, r, a: len(a.trades) < v * len(test(**k)[2].trades)


def below(x, i, part):
    return x.iloc[i] / _year_high(x, i) - 1 >= -part - 1e-9


def check_most(k):
    """A sale that waits keeps its share in the book beside the new ones."""
    def check(p, r, a):
        assert {q["held"] - len(q["waiting"]) for q in a.reviews} <= set(range(k + 1)) and max(q["held"] for q in a.reviews) >= k
    return check


def check_sector(shares=None, part=None):
    def check(p, r, a):
        for row, units, _cash, *_ in a.books:
            if any(q["fill"] == row for q in a.reviews) and not any(p.lock[row, j] < 0 for j in units):
                by = pd.Series({j: u * p.ff[row, j] for j, u in units.items()}).groupby(lambda j: p.sector[j])
                assert shares is None or by.size().max() <= shares
                assert part is None or by.sum().max() <= part + 1e-6
    return check


def check_up_only(p, r, a):
    up = index() > index().ewm(span=r.market_average, min_periods=100).mean()
    assert all(up.iloc[i] for _, i, _ in _bought(a))
    assert a.trades


def check_cash_when_weak(part):
    def check(p, r, a):
        up = index() > index().ewm(span=200, min_periods=100).mean()
        weak = [q["cash"] for q in a.reviews if not up.iloc[q["at"]] and not q["waiting"] and not any(p.lock[q["fill"], j] < 0 for j in _held(a, q))]
        assert weak and min(weak) >= part - 1e-6
    return check


def _held(a, q):
    return next(b[1] for b in a.books if b[0] == q["fill"])


def check_reviews(gap):
    def check(p, r, a):
        months = [p.dates[q["at"]].to_period("M") for q in a.reviews]
        assert all((y - x).n == gap for x, y in zip(months, months[1:]))
    return check


def check_whole(p, r, a):
    whole, odd, seen = Files().whole, 0, 0
    for row, units in _real_units(p, a)[:24]:
        for j, u in units.items():
            n = u * r.amount / whole[row, j]
            seen, odd = seen + 1, odd + (abs(n - round(n)) > 0.02 * max(n, 1))
    assert seen > 100 and odd < 0.02 * seen, "whole shares, the cost's own rounding aside"
    assert np.mean([q["cash"] for q in a.reviews]) > 0


def check_day(back=None, day=None):
    def check(p, r, a):
        ends = set(p.month_ends())
        for q in a.reviews:
            if back is not None:
                assert q["at"] + back in ends
            else:
                d = p.dates[q["at"]]
                assert d.day >= day and p.dates[q["at"] - 1].day < day or p.dates[q["at"] - 1].month != d.month
    return check


def check_line(better=None, other=None):
    def check(p, r, a):
        b = test(**(other or {}))[2]
        assert (a.line.iloc[-1] > b.line.iloc[-1]) == better
    return check


def check_taxed(better, other=None):
    def check(p, r, a):
        b = test(**(other or {}))[2]
        assert a.line.iloc[-1] == b.line.iloc[-1] and (a.taxed.iloc[-1] > b.taxed.iloc[-1]) == better
    return check


def check_twice(p, r, a):
    first = a.reviews[0]["at"]
    F = ac.readings(p, r, *(lambda d: (d[0], d[2]))(p.days(r)))
    at = list(p.days(r)[0])
    for x in a.trades:
        if x.asked != first and x.waited_for == "":
            m = at.index(x.asked)
            could = F.may[m - 1] | False
            held = {y.share for y in a.trades if y.bought < x.asked and (y.sold is None or y.sold > at[m - 1])}
            able = could | (np.isin(np.arange(N), list(held)) & (F.keeps[m - 1] | F.passes[m - 1]))
            order = np.argsort(-np.where(able, F.score[m - 1], -np.inf), kind="stable")[: r.shares]
            assert x.share in order


def check_half_sold(p, r, a):
    cut = 0
    for (_r0, u0, *_, l0, c0), (_r1, u1, *_, l1, c1) in zip(a.books, a.books[1:]):
        for j in set(u0) & set(u1):
            if abs(u1[j] * l1 * (1 - c1) / (u0[j] * l0 * (1 - c0)) - 0.5) < 0.03:
                cut += 1
    assert cut, "some holding was cut to half"


def check_wait_after(days):
    def check(p, r, a):
        last: dict[int, int] = {}
        for x in sorted(a.trades, key=lambda x: x.bought):
            if x.share in last:
                assert (p.dates[x.asked] - p.dates[last[x.share]]).days >= days
            if x.sold is not None:
                last[x.share] = x.sold
        assert last
    return check


def check_buybacks(p, r, a):
    stops: dict[int, int] = {}
    for x in sorted(a.trades, key=lambda x: x.bought):
        assert stops.get(x.share, 0) <= r.buybacks
        if x.why == "stop":
            stops[x.share] = stops.get(x.share, 0) + 1
    assert stops


def check_next(p, r, a):
    sold = {x.sold for x in a.trades if x.why == "stop"}
    fills = {q["fill"] for q in a.reviews}
    assert any(x.bought in sold and x.bought not in fills for x in a.trades)


def check_open(p, r, a):
    got = [x for x in a.trades if x.waited_for == "" and np.isfinite(opens().iloc[x.bought, x.share])]
    assert len(got) > 50 and all(x.bought == x.asked + 2 and x.paid == pytest.approx(opens().iloc[x.bought, x.share], rel=1e-6) for x in got)


def check_daily(p, r, a):
    fills = {q["fill"] for q in a.reviews}
    early = [x for x in a.trades if x.sold is not None and x.sold not in fills]
    assert early
    if r.daily == "avg":
        for x in early:
            if x.why == "average":
                line = prices().iloc[:, x.share].ewm(span=200).mean()
                assert p.ff[x.sold - 1, x.share] < line.iloc[x.sold - 1]


def check_even(months):
    def check(p, r, a):
        back = [p.dates[q["at"]].month for q in a.reviews if q["reset"]]
        assert set(back) <= set(months) and (back or not months)
    return check


def check_even_size(p, r, a):
    for q in a.reviews:
        if q["reset"] and not q["waiting"] and not q["asked"]:
            b = next(b for b in a.books if b[0] == q["fill"])
            w = [u * p.ff[b[0], j] for j, u in b[1].items()]
            assert all(x <= r.share_cap + 1e-9 for j, x in zip(b[1], w) if p.lock[b[0], j] >= 0)


def check_grow(p, r, a):
    for q in a.reviews:
        b = next(b for b in a.books if b[0] == q["fill"])
        assert all(u * p.ff[b[0], j] <= r.hold_cap + 1e-9 or p.lock[b[0], j] < 0 for j, u in b[1].items())


def check_parts(p, r, a):
    q = next(q for q in a.reviews if q["reset"] and not q["asked"] and not q["waiting"] and len(q["bought"]) < 20)
    b = next(b for b in a.books if b[0] == q["fill"])
    w = pd.Series({j: u * p.ff[b[0], j] for j, u in b[1].items()})
    assert w.max() <= 0.10 + 1e-9 and w.std() > 1e-4
    if r.parts == "calm":
        swing = pd.Series({j: np.log(prices().iloc[:, j]).diff().iloc[q["at"] - 125:q["at"] + 1].std() for j in w.index})
        assert w.rank().corr(swing.rank()) < -0.8


def check_sectors(p, r, a):
    for j, i, _ in _bought(a):
        x = prices().ffill()
        who = [c for c in x if c in _members(p.dates[i], p, r)]
        rise = (x[who].iloc[i] / x[who].iloc[i - 126] - 1).groupby(SECTORS).agg(["mean", "count"])
        assert SECTORS[p.cols[j]] in set(rise[rise["count"] >= 3]["mean"].nlargest(r.sectors).index)


def _members(day, p, r):
    m = set(membership()["baseline"]["symbols"])
    if pd.Timestamp(rc.member_day(day, rc.THROUGHOUT)) >= pd.Timestamp("2021-03-31"):
        m = (m - set(membership()["changes"][0]["removed"])) | set(membership()["changes"][0]["added"])
    return m


def _part_of_list(frame, i, j, part, high=True):
    """Whether share `j` is outside the top `part` of the list on row i."""
    p = panel()
    who = _members(p.dates[i], p, None)
    x = frame.reindex([c for c in frame.index if c in who]).dropna()
    return frame[p.cols[j]] <= x.quantile(1 - part) + 1e-9


def _swing(i):
    x = np.log(prices() / prices().shift(1)).iloc[i - 125:i + 1]
    return x.std(ddof=0).where(x.notna().sum() >= 60)


def check_value(p, r, a):
    caps = prices().ffill() * np.linspace(1, 80, N)
    assert a.trades and all(r.value[0] <= caps.iloc[i, j] <= r.value[1] for j, i, _ in _bought(a))


def check_rested(p, r, a):
    x = prices().ffill()
    assert a.trades
    for j, i, _ in _bought(a):
        s = x.iloc[:, j]
        f = max(s.index.searchsorted(s.index[i] - pd.DateOffset(years=1), side="right") - 1, 0)
        year, line = s.iloc[f:i + 1], prices().iloc[:, j].ewm(span=200).mean().iloc[f:i + 1]
        top = np.flatnonzero(year.to_numpy() == year.max())[-1]
        assert len(year) - 1 - top >= 5 * r.base_weeks and (year.iloc[top + 1:] <= line.iloc[top + 1:]).any() and year.iloc[-1] > line.iloc[-1]


def check_rough(p, r, a):
    b = test()[2]
    assert np.mean([q["cash"] for q in a.reviews]) > np.mean([q["cash"] for q in b.reviews]) + 0.02


def check_left(p, r, a):
    b = test(amount="50000")[2]
    assert b.whole["too_dear"] and np.mean([q["held"] for q in a.reviews]) > np.mean([q["held"] for q in b.reviews])
    assert max(q["held"] - len(q["waiting"]) for q in a.reviews) <= r.shares


def check_held_only(months):
    def check(p, r, a):
        for x in a.trades:
            if x.sold is not None and "hold" in x.broke:
                assert x.sale_asked - x.bought >= 21 * months - 5
        assert any("hold" in x.broke for x in a.trades)
        assert max((x.sold or 0) - x.bought for x in a.trades) < 21 * months + 45
    return check


def check_calm(p, r, a):
    x = np.log(prices().ffill()).diff()
    q = a.reviews[0]
    swing = x.iloc[q["at"] - 251:q["at"] + 1].std()
    F = ac.readings(p, r, np.array([q["at"]]), [rc.member_day(p.dates[q["at"]], rc.THROUGHOUT)])
    ok = np.flatnonzero(F.may[0])
    best = set(swing.iloc[ok].nsmallest(3).index)
    assert best <= {p.cols[j] for j in q["bought"]}


CHECKS = {
    "list": ({}, lambda p, r, a: st.make({"list": "n50"}).rules.shares == 5 and st.make({"list": "n750"}).rules.shares == 30),
    "from": ({"from": str(FIRST + 6)}, lambda p, r, a: p.dates[a.reviews[0]["fill"]].to_period("M") == st.FIRST_BOOK + FIRST + 5),
    "to": ({"to": str(LAST - 5)}, lambda p, r, a: a.line.index[-1].to_period("M") == st.FIRST_BOOK + LAST - 6),
    "shares": ({"shares": "10", "place": "20"}, check_most(10)),
    "months": ({"months": "calm"}, check_calm),
    "buyhigh": ({"buyhigh": "5-20"}, on_every_purchase(lambda x, i, j: below(x, i, .20) and x.iloc[i] <= .95 * _year_high(x, i) + 1e-9)),
    "buyavg": ({"buyavg": "100"}, on_every_purchase(lambda x, i, j: x.iloc[i] > x.ewm(span=100).mean().iloc[i])),
    "place": ({"place": "22"}, on_every_sale(lambda x, t: "place" in t.broke and t.sold_place > 22)),
    "keephigh": ({"keephigh": "15"}, on_every_sale(lambda x, t: "high" in t.broke and x.iloc[t.sale_asked] < .85 * _year_high(x, t.sale_asked))),
    "keepavg": ({"keepavg": "100"}, on_every_sale(lambda x, t: "average" in t.broke and x.iloc[t.sale_asked] < x.ewm(span=100).mean().iloc[t.sale_asked])),
    "review": ({"review": "3"}, check_reviews(3)),
    "sector": ({"sector": "s2"}, check_sector(shares=2)),
    "cost": ({"cost": "1.0"}, check_line(False)),
    "locked": ({"locked": "any"}, lambda p, r, a: not a.waits),
    "rsi": ({"rsi": "50-70"}, on_every_purchase(lambda x, i, j: 50 <= _wilder(x, 14).iloc[i] <= 70)),
    "rsidays": ({"rsi": "50-100", "rsidays": "30"}, on_every_purchase(lambda x, i, j: _wilder(x, 30).iloc[i] >= 50)),
    "cross": ({"cross": "20-100"}, on_every_purchase(lambda x, i, j: x.ewm(span=20).mean().iloc[i] > x.ewm(span=100).mean().iloc[i])),
    "rise": ({"rise": "10-3"}, on_every_purchase(lambda x, i, j: x.ffill().iloc[i] / x.ffill().iloc[i - 63] - 1 >= .10 - 1e-12)),
    "twice": ({"twice": "on"}, check_twice),
    "ever": ({"ever": "5"}, on_every_purchase(lambda x, i, j: _young(x, i, 3) or x.iloc[i] >= .95 * x.iloc[:i + 1].max() - 1e-9)),
    "everyears": ({"ever": "5", "everyears": "0"}, on_every_purchase(lambda x, i, j: x.iloc[i] >= .95 * x.iloc[:i + 1].max() - 1e-9)),
    "everkeep": ({"everkeep": "15"}, on_every_sale(lambda x, t: "ever" in t.broke and not _young(x, t.sale_asked, 3) and x.iloc[t.sale_asked] < .85 * x.iloc[:t.sale_asked + 1].max())),
    "base": ({"base": "4", "buyhigh": "off", "keephigh": "off"}, check_rested),
    "half": ({"half": "on"}, lambda p, r, a: np.mean([q["cash"] for q in a.reviews]) > np.mean([q["cash"] for q in test()[2].reviews])),
    "wild": ({"wild": "30"}, on_every_purchase(lambda x, i, j: _part_of_list(_swing(i), i, j, .30))),
    "dayjump": ({"dayjump": "4"}, on_every_purchase(lambda x, i, j: np.log(x.ffill()).diff().iloc[i - 20:i + 1].abs().max() <= np.log1p(.04) + 1e-12)),
    "monthjump": ({"monthjump": "10"}, on_every_purchase(lambda x, i, j: x.ffill().iloc[i] / x.ffill().iloc[i - 21] - 1 <= .10 + 1e-12)),
    "stretch": ({"stretch": "15"}, on_every_purchase(lambda x, i, j: x.iloc[i] <= 1.15 * x.ewm(span=200).mean().iloc[i] + 1e-9)),
    "traded": ({"traded": "40"}, on_every_purchase(lambda x, i, j: _part_of_list(value().iloc[i - 59:i + 1].median(), i, j, .40))),
    "sectors": ({"sectors": "2"}, check_sectors),
    "large": ({"large": "n100"}, on_every_purchase(lambda x, i, j: j >= 12)),
    "value": ({"value": "500-30000"}, check_value),
    "mintrade": ({"mintrade": "3"}, on_every_purchase(lambda x, i, j: value().iloc[i - 19:i + 1, j].mean() >= 3 - 1e-9)),
    "skip": ({"skip": "21"}, lambda p, r, a: a.line.iloc[-1] != test()[2].line.iloc[-1]),
    "divide": ({"divide": "off"}, lambda p, r, a: a.line.iloc[-1] != test()[2].line.iloc[-1]),
    "stop": ({"stop": "10"}, on_every_sale(lambda x, t: t.why == "stop" and x.ffill().iloc[t.sold - 1] <= .9 * t.paid + 1e-9)),
    "trail": ({"trail": "12"}, on_every_sale(lambda x, t: t.why == "trail" and x.ffill().iloc[t.sold - 1] <= .88 * x.iloc[t.bought:t.sold].max() + 1e-9)),
    "buybacks": ({"stop": "5", "buybacks": "1"}, check_buybacks),
    "nogain": ({"nogain": "3", "place": "44"}, on_every_sale(lambda x, t: "no_gain" in t.broke and x.iloc[t.sale_asked] <= t.paid and t.sale_asked - t.bought >= 63)),
    "hold": ({"hold": "6"}, check_held_only(6)),
    "dbl": ({"dbl": "on", "even": "off", "grow": "off", "place": "44", "keepavg": "off", "keephigh": "off"}, check_half_sold),
    "rsikeep": ({"rsikeep": "45"}, on_every_sale(lambda x, t: "rsi" in t.broke and _wilder(x, 14).iloc[t.sale_asked] < 45)),
    "halves": ({"halves": "on"}, check_half_sold),
    "wait": ({"wait": "90"}, check_wait_after(90)),
    "day": ({"day": "5"}, check_day(back=5)),
    "start": ({"review": "6", "start": "2"}, lambda p, r, a: {p.dates[q["at"]].month for q in a.reviews[1:]} == {2, 8}),
    "daily": ({"daily": "avg"}, check_daily),
    "next": ({"stop": "8", "next": "on"}, check_next),
    "filter": ({"filter": "buy"}, check_up_only),
    "fidx": ({"filter": "buy", "fidx": "n50"}, check_up_only),
    "favg": ({"filter": "buy", "favg": "60"}, lambda p, r, a: r.market_average == 60 and a.line.iloc[-1] != test(filter="buy")[2].line.iloc[-1]),
    "rough": ({"rough": "5"}, check_rough),
    "parts": ({"parts": "calm", "maxshare": "10"}, check_parts),
    "even": ({"even": "12"}, check_even({3})),
    "maxshare": ({"maxshare": "3"}, check_even_size),
    "grow": ({"grow": "7"}, check_grow),
    "amount": ({"amount": "50000"}, check_whole),
    "left": ({"amount": "50000", "left": "on"}, check_left),
    "idle": ({"idle": "8"}, check_line(True)),
    "taxs": ({"taxs": "10"}, check_taxed(True)),
    "taxl": ({"taxl": "30"}, check_taxed(False)),
    "exempt": ({"exempt": "10"}, check_taxed(True)),
    "charges": ({"charges": "b0.5"}, lambda p, r, a: r.cost == pytest.approx(.0122) and check_line(False)(p, r, a) is None),
    "thin": ({"thin": "on"}, check_line(False)),
    "early": ({"early": "off"}, lambda p, r, a: (ac.costs(p, r) == .003).all()),
    "fail": ({"fail": "0"}, lambda p, r, a: r.failed == 0.0),
    "fill": ({"fill": "open"}, check_open),
}


def test_a_holding_far_under_its_highest_price_ever_goes_unless_it_is_young():
    """Whatever else it passes; and the rule read day by day says the same as the one read at a review."""
    p, at = panel(), np.arange(520, 1400, 40)
    for more in ({}, {"ever": "4"}, {"ever": "20"}):
        r = st.make({"everkeep": "8", "buyhigh": "off", "keephigh": "off", "keepavg": "off", **more}).rules
        F = ac.readings(p, r, at, list(p.dates[at]))
        near = np.array([[_young(prices().iloc[:, j], i, 3) or prices().iloc[i, j] >= .92 * prices().iloc[:i + 1, j].max() for j in range(N)] for i in at])
        assert (F.stays == (F.good & near)).all() and (F.good & F.passes & ~near).sum() > 50 and (F.stays & ~F.passes).sum() > 50
        for q, i in enumerate(at):
            assert (ac.daily_readings(p, r, i, i + 3)[1][0] == F.stays[q]).all()


def test_every_setting_is_tried():
    assert set(CHECKS) == set(st.SETTINGS) and len(CHECKS) == 67


@pytest.mark.parametrize("name", CHECKS)
def test_setting(name):
    changes, check = CHECKS[name]
    p, r, a = test(**changes)
    assert check(p, r, a) in (None, True)


@pytest.mark.parametrize("changes", [{"daily": "all"}, {"filter": "all"}, {"filter": "c30"}, {"parts": "score", "maxshare": "10"}, {"day": "c10"}, {"mintrade": "m2000"}, {"trail": "v2"},
                                     {"fill": "next"}, {"even": "off"}, {"even": "1"}, {"sector": "off"}, {"sector": "25"}, {"charges": "f20", "amount": "50000"}, {"rsi": "L55"},
                                     {"months": "w0.0.50.0.50"}, {"stop": "8", "daily": "all", "next": "on", "wait": "30"}])
def test_the_other_values(changes):
    p, r, a = test(**changes)
    if "daily" in changes:
        check_daily(p, r, a)
    if changes.get("filter") == "all":
        check_cash_when_weak(1.0)(p, r, a)
    if changes.get("filter") == "c30":
        check_cash_when_weak(0.3)(p, r, a)
    if changes.get("day"):
        check_day(day=10)(p, r, a)
    if changes.get("even") == "off":
        assert not any(q["reset"] for q in a.reviews) and np.mean([q["cash"] for q in a.reviews[12:]]) < 0.3
    if changes.get("even") == "1":
        assert all(q["reset"] for q in a.reviews)
    if changes.get("fill") == "next":
        assert all(q["fill"] == q["at"] + 2 for q in a.reviews)
    if changes.get("sector") == "25":
        check_sector(part=0.25)(p, r, a)
    assert np.isfinite(a.line).all() and np.isfinite(a.taxed).all() and len(a.trades) > 5


def test_nothing_after_the_evening_of_a_review_is_read():
    """Every later price changed, every earlier decision the same."""
    p, r, a = test()
    cut = a.reviews[20]["fill"]
    x = prices().copy()
    x.iloc[cut + 1:] *= np.exp(np.random.default_rng(1).normal(0, .3, (ROWS - cut - 1, N)))
    q = pn.Panel(x, membership(), SECTORS, levels=lambda name: index(), tables=Files(), value=value)
    b = ac.run(q, r)
    assert [(v["bought"], v["sold"]) for v in a.reviews[:21]] == [(v["bought"], v["sold"]) for v in b.reviews[:21]]
    assert np.array_equal(a.line.loc[:p.dates[cut]], b.line.loc[:p.dates[cut]])


def test_a_second_run_scores_nothing_again():
    p, r, _ = test()
    seen = dict(p._kept)
    test(cost="0.5")
    assert all(p._kept[k] is v for k, v in seen.items() if k in p._kept)


def test_the_two_spellings_of_a_sector_are_one():
    s = {**SECTORS, "S00": "Oil Gas & Consumable Fuels", "S01": "Oil, Gas & Consumable Fuels", "S02": "Media Entertainment & Publication", "S03": "Media, Entertainment & Publication"}
    p = pn.Panel(prices().iloc[:300], membership(), s)
    assert p.sector[0] == p.sector[1] and p.sector[2] == p.sector[3] and p.sector[0] != p.sector[2]
    q = pn.Panel(prices().iloc[:300], membership(), s, join_labels=False)
    assert q.sector[0] != q.sector[1]


def test_the_securities_tax_does_not_lower_a_gain():
    """`net="law"`: of a deal's cost all but the securities transaction tax counts; before October 2004 there was none, so all of it does."""
    rules = st.read("1").rules
    def gain(net, bought, sold, side):
        book = ac.Ledger(rules, net)
        book.move(0, 1.0, 100.0, pd.Timestamp(bought), side)
        book.move(0, 0.0, 150.0, pd.Timestamp(sold), side)
        return book.gain["st"] + book.gain["lt"]
    assert gain(False, "2015-01-05", "2015-06-05", .0015) == pytest.approx(50)
    assert gain(True, "2015-01-05", "2015-06-05", .0015) == pytest.approx(150 * .9985 - 100 * 1.0015)
    assert gain("law", "2015-01-05", "2015-06-05", .0015) == pytest.approx(150 * .9995 - 100 * 1.0005)
    assert gain("law", "2002-01-07", "2002-06-07", .006) == gain(True, "2002-01-07", "2002-06-07", .006)
    assert gain("law", "2015-01-05", "2015-06-05", .0005) == pytest.approx(50)         # a cost smaller than the tax alone
    assert [ac.securities_tax(pd.Timestamp(d)) for d in ("2004-09-30", "2004-10-01", "2010-01-04", "2026-12-30")] == [0, .00075, .00125, .001]


@pytest.mark.parametrize("name, days", [("average", 50), ("average", 200), ("rsi", 14), ("rested", 2), ("company_value", None)])
def test_a_line_asked_for_one_evening_is_the_whole_tables(name, days):
    """S385: a sale's money put to work the next day asks for one evening after another; each used to cost the whole table."""
    px = prices().copy()
    px.iloc[300:420, 5] = np.nan                                # a share not dealt in for months
    px.iloc[600:640, 6] = 50.0                                  # one whose price stands still
    p = pn.Panel(px, membership(), SECTORS, caps=lambda q: pd.DataFrame(q.px * 3, index=q.dates, columns=q.cols).astype("float32"))
    at = np.array([0, 1, 13, 14, 29, 30, 299, 310, 421, 499, 500, 501, 620, 1099, 1100, 1499, 700, 30])      # the last two go back
    read = functools.partial(getattr(p, name), *([] if days is None else [days]))
    whole = read(at)
    assert name != "rested" or whole.any()
    for q in range(len(at)):
        np.testing.assert_array_equal(read(at[q:q + 1])[0], whole[q])


def test_a_panel_let_go_is_gone_at_once():
    """Nothing it keeps may hold it: a list's prices are 450 MB, and the site needs them back when a page is made (1 Jan 2027)."""
    px = prices().copy()
    p = pn.Panel(px, membership(), SECTORS, levels=lambda name: index(), large=lambda name: membership(), tables=Files(), value=value, caps=lambda q: pd.DataFrame(q.px, index=q.dates, columns=q.cols))
    for more in ({}, {"rsi": "0-70"}, {"base": "2"}, {"value": "1-2000000"}, {"daily": "all"}):
        ac.run(p, st.make({"from": str(FIRST), "to": str(LAST + 1), "place": "30", "early": "off", "stop": "5", "next": "on", **more}).rules)
    gone = weakref.ref(p)
    gc.disable()
    try:
        del p
        assert gone() is None
    finally:
        gc.enable()


@pytest.mark.parametrize("more", [{}, {"rsi": "0-70"}, {"base": "2"}, {"value": "1-2000000"}])
def test_the_next_share_does_not_read_the_whole_table_each_evening(monkeypatch, more):
    whole, seen, p = pd.DataFrame.ewm, [], panel()
    p._kept.clear(), p._long.clear()
    monkeypatch.setattr(pd.DataFrame, "ewm", lambda self, *a, **k: seen.append(len(self)) or whole(self, *a, **k))
    made = p._caps
    monkeypatch.setattr(p, "_caps", lambda q: seen.append(0) or made(q))
    _, _, a = test(stop="5", next="on", **more)
    assert sum(t.why == "stop" for t in a.trades) > 10
    assert len(seen) <= 6
