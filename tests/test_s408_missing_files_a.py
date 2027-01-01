"""S408: Dashboard, Actions, Screener, the stock page, Portfolio and Watchlist with a file that is missing, a week old or without a row. A page may say
less, never something wrong, and it never stops. Made-up shares and days; what stood on the real pages is named beside each."""
from __future__ import annotations

import json
from types import SimpleNamespace as NS

import pandas as pd
import pytest

from src.loaders import price_limits
from src.newlook.figures import dashboard, watchlist
from src.newlook.lib import changes, everybody, limit_trades, price_to_profit, stock_words
from tests.test_s388_page_faults_b import PLAIN, PUT
from tests.test_s388_second_reader import cut, said

T = pd.Timestamp
DAY = T("2026-12-31")
DAYS = pd.bdate_range("2026-10-01", DAY)


@pytest.fixture
def log(monkeypatch) -> list[str]:
    """The lines of the log: every part that goes without its file says so once."""
    told: list[str] = []
    monkeypatch.setattr(price_to_profit.logger, "warning", lambda text, *a, **k: told.append(text % a if a else text))
    return told


# ── at_limit.csv: the closes at a price limit ─────────────────────────────────

def limits(tmp_path, closes: list[tuple], as_of="2026-12-31", calendar=DAYS, day=DAY) -> price_limits.AtLimit:
    pd.DataFrame([(d, s, "EQ", side, a, "x") for d, s, side, a in closes], columns=price_limits.COLUMNS).to_csv(tmp_path / "at.csv", index=False)
    (tmp_path / "now.json").write_text(json.dumps({"as_of": as_of, "shares": {"AAA": ["BE", 5, 10, "2026-12-20"]}}), encoding="utf-8")
    return price_limits.AtLimit(day, calendar, pd.DataFrame({"old": [], "new": [], "date": pd.to_datetime([])}), recent=tmp_path / "at.csv", history=tmp_path / "none.parquet", now=tmp_path / "now.json")


EACH = [(f"{d:%Y-%m-%d}", "ZZZ", "H", 0) for d in DAYS]


def test_limits_without_their_closes_are_not_none_of_them(tmp_path, log):
    """With price_limits.json here and at_limit.csv not, the Screener said "None of the 750 is stuck at its lowest allowed price on 31 December"."""
    assert limits(tmp_path, EACH).known and not log
    for closes in ([], EACH[:-6], EACH[-3:]):           # no file; a week old; the older part is not here, and days running are counted back
        assert not limits(tmp_path, closes).known
    assert len(log) == 3 and "at.csv" in log[0]
    assert limits(tmp_path, EACH[-3:], calendar=None).known         # asked for the day alone, the day is enough


def test_who_must_deliver_is_not_read_from_an_old_list(tmp_path, log):
    assert limits(tmp_path, EACH).shares and limits(tmp_path, EACH, as_of="2026-12-28").shares
    assert limits(tmp_path, EACH, as_of="2026-12-23").shares == {}


def test_trades_at_a_limit_are_counted_when_every_day_of_them_is_here(tmp_path, monkeypatch, log):
    """at_limit.csv alone missing: Actions said "at 4 of 48 live trades", it is five."""
    trades = [["AAA", "2026-10-30", "2026-11-30"], ["BBB", "2026-11-30", None]]
    monkeypatch.setattr(limit_trades, "periods", lambda y: [])
    y, px = NS(series=NS(equity=pd.Series(1.0, index=DAYS))), pd.DataFrame({"AAA": 1.0, "BBB": 1.0}, index=DAYS)
    made = lambda a: limit_trades.count(y, trades, DAYS[0], a, px)  # noqa: E731
    assert made(limits(tmp_path, EACH, calendar=None))["trades"] == 3
    assert made(limits(tmp_path, [e for e in EACH if e[0] > "2026-11-10"], calendar=None)) is None and len(log) == 1


# ── holidays.csv ──────────────────────────────────────────────────────────────

def test_the_calendar_stands_without_the_list_of_holidays(tmp_path, monkeypatch, log):
    """holidays.csv missing stopped Dashboard, Actions and every page that shows when the next check is."""
    whole = dashboard.calendar(DAY)
    monkeypatch.setattr(dashboard, "ROOT", tmp_path)
    got = dashboard.calendar(DAY)
    assert got["dates"] == whole["dates"] and [d for d, _ in got["shut"]] == [d for d, _ in whole["shut"]] and all(name for _, name in got["shut"])
    assert len(log) == 1 and "holidays.csv" in log[0]


# ── what a company does, and the splits ───────────────────────────────────────

ENDS = pd.date_range("2024-12-31", "2026-09-30", freq="QE")


def results(net: float, other: float, pbt: float, eps: float) -> pd.DataFrame:
    return pd.DataFrame([{"symbol": "AAA", "quarter_end": e, "fetched": DAY, "basis": "consolidated", "sales_label": "Sales", "sales": 1000.0, "operating_profit": 100.0, "pbt": pbt,
                          "other_income": other, "tax_pct": 25.0, "net_profit": net, "eps": eps} for e in ENDS])


def paid(q: pd.DataFrame, shares: float, **more) -> pd.Series:
    x = price_to_profit.Inputs(day=DAY, quarters=q, price=pd.Series({"AAA": 100.0}), shares_now=pd.Series({"AAA": shares}), sector=pd.DataFrame(columns=["Sector", "Industry", "Basic_Industry"]), **more)
    return price_to_profit.table(["AAA"], x).loc["AAA"]


def site(root, checked: str | None = "2026-12-31") -> pd.Series:
    """The files of a site with one share, in `root`."""
    nse = root / "data" / "reference" / "nse"
    nse.mkdir(parents=True)
    (root / "data" / "nse_prices").mkdir()
    (nse / "equity_l.csv").write_text("SYMBOL,DATE OF LISTING\nAAA,01-JAN-2010\n", encoding="utf-8")
    (nse.parent / "nse_classification.csv").write_text("Symbol,Sector,Industry,Basic_Industry\nAAA,Financial Services,Insurance,Life Insurance\n", encoding="utf-8")
    (root / "data" / "nse_market_caps.csv").write_text("Symbol,MarketCap\nAAA,160000000000\n", encoding="utf-8")
    results(400.0, 0.0, 533.0, 2.5).to_csv(nse.parent / "screener_quarters.csv", index=False)
    pd.DataFrame({"symbol": ["AAA"], "kind": ["split"], "ex_date": ["2020-01-01"], "price_factor": [.5]}).to_parquet(root / "data" / "nse_prices" / "actions.parquet")
    (root / "data" / "corporate_actions_log.json").write_text(json.dumps({"announced": {"checked": checked, "rows": []}}), encoding="utf-8")
    return pd.Series({"AAA": 100.0})


@pytest.fixture
def inputs(tmp_path, monkeypatch):
    from src.core import config
    prices = site(tmp_path)
    monkeypatch.setattr(config, "REPO_MCAP_FILE", str(tmp_path / "data" / "nse_market_caps.csv"))
    return lambda: price_to_profit.site_inputs(DAY, prices, None, tmp_path)


def test_without_the_list_of_trades_an_insurer_is_not_told_as_living_on_other_income(tmp_path, inputs, log):
    """reference/nse_classification.csv missing stopped every page; with its heading alone an insurer's other income was taken out of its profit."""
    path = tmp_path / "data" / "reference" / "nse_classification.csv"
    whole = inputs()
    assert whole.sorted and not log
    for how in ("empty", "missing"):
        path.write_text("Symbol,Sector,Industry,Basic_Industry\n", encoding="utf-8") if how == "empty" else path.unlink()
        x = inputs()
        assert not x.sorted and len(log) == 1 and "nse_classification.csv" in log.pop()
    rich = results(400.0, 400.0, 533.0, 2.5)            # most of the profit is other income
    assert paid(rich, 160.0)["why_without"] != (told := paid(rich, 160.0, sorted=False))["why_without"] == f"not clear: {price_to_profit.NO_TRADE}"
    assert told["filed"] == paid(rich, 160.0)["filed"] and told["without"] is None
    usual = results(400.0, 40.0, 533.0, 2.5)
    assert paid(usual, 160.0, sorted=False)["without"] == paid(usual, 160.0)["without"]


def test_a_list_of_actions_without_a_row_is_no_list_without_splits(tmp_path, inputs, log):
    pd.DataFrame({"symbol": [], "kind": [], "ex_date": [], "price_factor": []}).to_parquet(tmp_path / "data" / "nse_prices" / "actions.parquet")
    assert inputs().unknown == "not clear: the list of splits is not here" and len(log) == 1


def test_a_split_of_the_last_days_is_not_told_as_many_new_shares(tmp_path, inputs, log):
    """corporate_actions_log.json missing: the Screener said of Bosch (1 became 20 on 23 December) that "many new shares came within the year"."""
    assert not inputs().unread
    for checked in ("2026-12-28", "2026-12-23", None):          # the check names the days to come too: one a few days old still knows this one
        (tmp_path / "data" / "corporate_actions_log.json").write_text(json.dumps({"announced": {"checked": checked, "rows": []}}), encoding="utf-8")
        assert inputs().unread is (checked != "2026-12-28")
    q = results(400.0, 0.0, 533.0, 2.5)                         # the profit a share of the old shares, the number of the new ones
    new = {"counts": {"AAA": [(T("2020-01-01"), 160.0), (T("2026-12-23"), 3200.0)]}}
    assert paid(q, 160.0, **new)["why_filed"] == f"not clear: {price_to_profit.MANY}"
    assert paid(q, 160.0, unread=True, **new)["why_filed"] == paid(q, 160.0, unread=True, **new)["why_without"] == f"not clear: {price_to_profit.UNREAD}"


def test_the_day_to_which_the_changes_are_known(tmp_path, monkeypatch):
    from src.loaders import nse_prices
    monkeypatch.setattr(nse_prices, "DIR", tmp_path)
    pd.DataFrame({"AAA": 1.0}, index=pd.DatetimeIndex(["2026-12-03", "2026-12-04"])).to_parquet(tmp_path / "closes.parquet")
    pd.DataFrame({"symbol": ["AAA"]}).to_parquet(tmp_path / "actions.parquet")
    monkeypatch.setattr(nse_prices, "closes_path", lambda: tmp_path / "closes.parquet")
    at = tmp_path / "log.json"

    def known(checked):
        at.write_text(json.dumps({"announced": {"checked": checked, "rows": []}}), encoding="utf-8")
        return changes.known_to(DAY, at)
    assert [known(c) for c in ("2027-01-01", "2026-12-29", "2026-12-23", None)] == [DAY, DAY, T("2026-12-23"), T("2026-12-04")]
    at.unlink()
    (tmp_path / "actions.parquet").unlink()
    assert changes.known_to(DAY, at) is None


def test_the_watchlist_says_from_when_on_a_change_may_be_missing():
    """Without the log it said "In twelve months three times one of yours changed"; it is five: SBCL on 24 and Bosch on 23 December were left out."""
    got = said(cut("watchlist", "function splitWords(){", "\n") + f"\nsplitWords();const out=T_.split{PLAIN};", [dict(D=dict(changed=c, acts=1, **to)) for c in ([], [["ABC", "2026-06-10", "split", "1 became 2", "ok", 0]]) for to in ({}, {"acts_to": "2026-12-04"})],
               PUT + "const has=()=>['ABC'],parts=c=>[c],ROWS={ABC:[1]},sh=()=>({name:'Abc'}),list=['ABC'],full=s=>s;")
    assert got[0] == "In twelve months none of yours changed its number of shares." and "Not here" not in got[2]
    assert got[1] == "In the twelve months to 4 December none of yours changed its number of shares. Not here yet: changes after 4 December."
    assert got[3] == got[2] + " Not here yet: changes after 4 December."


# ── results_calendar.csv a week old ───────────────────────────────────────────

def test_an_old_calendar_is_told_by_its_day(monkeypatch, log):
    from src.engine import results_calendar
    for on, old in (("2027-01-01", None), ("2026-12-28", None), ("2026-12-23", "2026-12-23"), (None, None)):
        monkeypatch.setattr(results_calendar, "fetched_on", lambda on=on: None if on is None else T(on))
        assert changes.old_calendar(DAY) == old
    assert len(log) == 1 and "results_calendar.csv" in log[0]
    assert stock_words._next_result(None, "2027-02-14", "2026-12-31") == "by 14 February; not announced"
    assert stock_words._next_result(None, "2027-02-14", "2026-12-31", "2026-12-23") == "by 14 February; not announced by 23 December"


def test_a_calendar_that_cannot_be_read_is_not_here(tmp_path, log):
    from src.engine import results_calendar
    (tmp_path / "c.csv").write_text("", encoding="utf-8")       # an empty file stopped every page that reads it
    assert results_calendar.load(tmp_path / "c.csv") is None and len(log) == 1


# ── the index's file: the trading days ────────────────────────────────────────

def test_the_trading_days_of_a_late_or_short_file_of_the_index(monkeypatch, log):
    """nse_indices_recent.csv a week old: a share stuck for seven days running was told as stuck for one, and the week began elsewhere."""
    from src.loaders import benchmark_store
    days = pd.bdate_range("2022-01-03", DAY)
    monkeypatch.setattr(benchmark_store, "read", lambda: pd.DataFrame({"nifty50": 1.0}, index=pd.bdate_range("2020-01-01", DAY)))
    assert everybody.trading_days(days, days, DAY).equals(days) and not log
    assert everybody.trading_days(days[:-6], days, DAY).equals(days) and len(log) == 1
    short = everybody.trading_days(days[-20:], days, DAY)
    assert short[0] == T("2020-01-01") and short[-1] == DAY and short.is_unique and len(log) == 2
    assert everybody.trading_days(days[:0], days[-300:], DAY)[-300:].equals(days[-300:])


def test_the_pages_hand_on_what_is_old():
    """Each page asks for the day of its calendar and of its list of splits."""
    text = lambda m: open(m.__file__, encoding="utf-8").read()  # noqa: E731
    from src.newlook.figures import actions, stock
    assert all("old_calendar(" in text(m) for m in (dashboard, actions, watchlist, stock)) and all("known_to(" in text(m) for m in (watchlist, stock, price_to_profit))
