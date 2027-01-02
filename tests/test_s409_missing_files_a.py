"""S409: Dashboard, Actions, Screener, the stock page, Portfolio and Watchlist with a file that is missing, a week old or without a row. A page may say
less, never something wrong, and it never stops. Made-up shares and days; what stood on the real pages is named beside each."""
from __future__ import annotations

import json
from types import SimpleNamespace as NS

import pandas as pd
import pytest

from src.loaders import price_limits
from src.newlook.figures import dashboard, screener, stock, watchlist
from src.newlook.lib import changes, everybody, limit_trades, price_to_profit, stock_words
from tests.test_s388_page_faults_b import PLAIN, PUT
from tests.test_s388_second_reader import cut, said

T = pd.Timestamp
DAY = T("2026-12-31")
DAYS = pd.bdate_range("2026-10-01", DAY)


@pytest.fixture
def log(monkeypatch) -> list[str]:
    """The lines of the log: every part that goes without its file says so once. Not the one of NSE's closes, which a machine without
    R2 and the release writes of its own copy; no test here takes that file away."""
    told: list[str] = []

    def line(text: str, *a, **k) -> None:
        if not text.startswith("NSE closes"):
            told.append(text % a if a else text)
    monkeypatch.setattr(price_to_profit.logger, "warning", line)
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
        assert not x.sorted and log and len(log) <= 2 and all("nse_classification.csv" in x for x in log)
        log.clear()
    rich = results(400.0, 400.0, 533.0, 2.5)            # most of the profit is other income
    assert paid(rich, 160.0)["why_without"] != (told := paid(rich, 160.0, sorted=False))["why_without"] == f"not clear: {price_to_profit.NO_TRADE}"
    assert told["filed"] == paid(rich, 160.0)["filed"] and told["without"] is None
    usual = results(400.0, 40.0, 533.0, 2.5)
    assert paid(usual, 160.0, sorted=False)["without"] == paid(usual, 160.0)["without"]


def test_a_list_of_actions_without_a_row_is_no_list_without_splits(tmp_path, inputs, log):
    pd.DataFrame({"symbol": [], "kind": [], "ex_date": [], "price_factor": []}).to_parquet(tmp_path / "data" / "nse_prices" / "actions.parquet")
    assert inputs().unknown == "not clear: the list of splits is not here" and len(log) == 1


def test_a_split_of_the_last_days_is_not_told_as_many_new_shares(tmp_path, inputs, log, monkeypatch):
    """corporate_actions_log.json missing: the Screener said of Bosch (1 became 20 on 23 December) that "many new shares came within the year"."""
    from src.loaders import nse_prices
    monkeypatch.setattr(nse_prices, "closes_path", lambda: None)        # not this machine's own copy: from 1 January it ends after the day asked for
    assert not inputs().unread
    for checked in ("2026-12-28", "2026-12-23", None):          # the check names the days to come too: one a few days old still knows this one
        (tmp_path / "data" / "corporate_actions_log.json").write_text(json.dumps({"announced": {"checked": checked, "rows": []}} if checked else {}), encoding="utf-8")
        assert inputs().unread is (checked != "2026-12-28")
    q = results(400.0, 0.0, 533.0, 2.5)                         # the profit a share of the old shares, the number of the new ones
    new = {"counts": {"AAA": [(T("2020-01-01"), 160.0), (T("2026-12-23"), 3200.0)]}}
    assert paid(q, 160.0, **new)["why_filed"] == f"not clear: {price_to_profit.MANY}"
    assert paid(q, 160.0, unread=True, **new)["why_filed"] == paid(q, 160.0, unread=True, **new)["why_without"] == f"not clear: {price_to_profit.UNREAD}"


@pytest.fixture
def exchange(tmp_path, monkeypatch):
    """NSE's printed closes to 4 December, and a way to write the nightly check and NSE's own list, each of a day."""
    from src.loaders import nse_prices
    site(tmp_path)
    monkeypatch.setattr(nse_prices, "DIR", tmp_path / "data" / "nse_prices")
    pd.DataFrame({"AAA": 1.0}, index=pd.DatetimeIndex(["2026-12-03", "2026-12-04"])).to_parquet(tmp_path / "closes.parquet")
    monkeypatch.setattr(nse_prices, "closes_path", lambda: tmp_path / "closes.parquet")
    nse = tmp_path / "data" / "reference" / "nse"

    def write(checked: str | None, listed: str | None) -> None:
        (tmp_path / "data" / "corporate_actions_log.json").write_text(json.dumps({"announced": {"checked": checked, "rows": []}} if checked else {}), encoding="utf-8")
        for name, what in (("MANIFEST.json", {"fetched_at_utc": f"{listed}T09:52:34+00:00"}),
                           ("corporate_actions_recent.json", [{"symbol": "BOS", "exDate": "23-Dec-2026", "subject": t} for t in ("Face Value Split (Sub-Division) - From Rs 10/- Per Share To Rs 2/- Per Share", "Bonus 3:1")]
                            + [{"symbol": "STY", "exDate": "08-Jan-2027", "subject": "Bonus 1:1"}, {"symbol": "DIV", "exDate": "08-Jan-2027", "subject": "Dividend - Rs 2 Per Share"}])):
            (nse / name).write_text(json.dumps(what), encoding="utf-8") if listed else (nse / name).unlink(missing_ok=True)
    return write


def test_the_day_to_which_the_changes_are_known(tmp_path, exchange):
    def days(*a):
        exchange(*a)
        return [changes.known_to(DAY, tmp_path), changes.checked_to(DAY, tmp_path)]
    assert days("2027-01-01", None) == days("2026-12-29", None) == [DAY, DAY]
    assert days("2026-12-23", None) == [T("2026-12-23")] * 2 and days(None, None) == [T("2026-12-04")] * 2
    assert days(None, "2026-12-31") == [DAY, T("2026-12-04")] and days(None, "2026-12-20") == [T("2026-12-20"), T("2026-12-04")]
    (tmp_path / "data" / "nse_prices" / "actions.parquet").unlink()
    assert days(None, None) == [None, None]


def test_the_exchange_s_own_list_stands_in_for_the_check(tmp_path, exchange, log):
    """corporate_actions_log.json missing: Bosch (1 became 20 on 23 December) earned 285 rupees a share on its page, at a price of 2,855; it is 14.25."""
    exchange("2026-12-31", "2026-12-31")
    assert changes.rows_of(DAY, tmp_path) == [] and price_to_profit.split_steps(DAY, tmp_path) == {"AAA": [(T("2020-01-01"), 2.0)]} and not log
    exchange(None, "2026-12-31")
    rows = {r["symbol"]: r for r in changes.rows_of(DAY, tmp_path)}
    assert set(rows) == {"BOS", "STY"} and rows["BOS"]["factor"] == .05 and rows["BOS"]["status"] == "waiting" and len(log) == 1
    assert price_to_profit.split_steps(DAY, tmp_path)["BOS"] == [(T("2026-12-23"), pytest.approx(20.0))] and not price_to_profit.split_steps(DAY, tmp_path)["STY"]


def test_the_watchlist_says_from_when_on_a_change_may_be_missing():
    """Without the log it said "In twelve months three times one of yours changed"; it is five: SBCL on 24 and Bosch on 23 December were left out."""
    got = said(cut("watchlist", "function splitWords(){", "\n") + f"\nsplitWords();const out=T_.split{PLAIN};", [dict(D=dict(changed=c, acts=1, **to)) for c in ([], [["ABC", "2026-06-10", "split", "1 became 2", "ok", 0]]) for to in ({}, {"acts_to": "2026-12-04"})],
               PUT + "const has=()=>['ABC'],parts=c=>[c],ROWS={ABC:[1]},sh=()=>({name:'Abc'}),list=['ABC'],full=s=>s;")
    assert got[0] == "In twelve months none of yours changed its number of shares." and "Not here" not in got[2]
    assert got[1] == "In the twelve months to 4 December none of yours changed its number of shares. Not here yet: changes after 4 December."
    assert got[3] == got[2] + " Not here yet: changes after 4 December."


def test_a_profit_a_share_of_another_number_of_shares_is_not_shown():
    """Neither the check nor NSE's list here: Bosch earned 285 rupees a share on its page, at a price of 2,855."""
    from src.newlook.figures import stock
    q, new = results(400.0, 0.0, 533.0, 2.5), {"counts": {"AAA": [(T("2020-01-01"), 160.0), (T("2026-12-23"), 3200.0)]}}
    for unread, want in ((False, 2.5), (True, None)):
        x = price_to_profit.Inputs(day=DAY, quarters=q, price=pd.Series({"AAA": 100.0}), shares_now=pd.Series(dtype=float), sector=pd.DataFrame(columns=["Sector", "Industry", "Basic_Industry"]), unread=unread, **new)
        assert {r[k] if r[k] is None else round(r[k], 3) for r in stock.quarters_of(NS(quarters=q, inputs=x), "AAA")[0] for k in ("eps", "ex")} == {want}


def test_a_dividend_before_an_unchecked_split_is_told_in_shares_of_today():
    """Bosch paid 270 rupees in August and split in December: 13.50 for a share of today, not "9.5% of today's price"."""
    from src.newlook.lib import paid as dividends
    px, sent = pd.Series(100.0, index=pd.bdate_range("2025-11-03", DAY)), pd.DataFrame({"date": [T("2026-08-04")], "rupees": [270.0], "odd": [False]})
    made = lambda *row: dividends.year("BOS", sent, px, pd.DataFrame([row], columns=["date", "kind", "factor", "status"]), px, DAY, False)  # noqa: E731
    assert made(T("2026-12-23"), "split", .05, "ok")[0] == made(T("2026-12-23"), "split", .05, "waiting")[0] == 13.5
    assert made(T("2026-12-23"), "split", None, "waiting")[0] is None and made(T("2026-12-23"), "demerger", None, "waiting")[0] == 270.0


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


def test_the_watchlist_tells_of_which_day_its_calendar_is():
    """With a calendar of 23 December it said "Nothing is announced for your shares" on the 31st, and "as announced so far"."""
    frame = "const has=()=>['ABC'],priced=()=>1,parts=c=>[c],ROWS={ABC:[1]},OTH={},sh=()=>({name:'Abc',next:[],lastq:''}),back=x=>x,frame=()=>0,phone={matches:0},wday=d=>d,$=()=>({}),NOCAL=!D.cal.meet,MARK=0;"
    line = cut("watchlist", "OLD=[D.cal.old", ";")
    cals = [{"meet": "2027-02-14", "list": "2027-01-21"}, {"meet": "2027-02-14", "list": "2027-01-21", "old": "2026-12-23"}, {"meet": "2027-02-14", "list": "2027-01-14", "listed": "2026-12-24"}, {"meet": "2027-02-14"}]
    got = said(f"const {line};" + cut("watchlist", "function dates(){", "  const day0=D.to,N=ago(day0,end)") + f"}}\ndates();const out=[T_.dueh,T_.duen].map(t=>t{PLAIN});", [dict(D=dict(to="2026-12-31", last_year=1, cal=c)) for c in cals], PUT + frame)
    assert [h for h, _ in got] == ["Nothing is announced for your shares.", "Nothing was announced for your shares by 23 December.", "Nothing was announced for your shares by 24 December.", "No meeting is announced for your shares."]
    assert [n for _, n in got] == ["The calendar reaches 14 February for meetings and 21 January for the days on which a dividend, a split or the like takes effect, as announced so far.",
                                   "The calendar reaches 14 February for meetings announced by 23 December and 21 January for the days on which a dividend, a split or the like takes effect, as announced so far.",
                                   "The calendar reaches 14 February for meetings and 14 January for the days on which a dividend, a split or the like takes effect, as announced by 24 December.",
                                   "The calendar reaches 14 February for meetings, as announced so far; the days on which a dividend, a split or the like takes effect are missing today."]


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
    assert all("old_calendar(" in text(m) for m in (dashboard, actions, watchlist, stock)) and all("known_to(" in text(m) for m in (watchlist, price_to_profit)) and "checked_to(" in text(stock)


# ── nse_market_caps.csv: what a company is worth, and on which day ────────────

def test_the_value_of_a_company_is_told_with_its_own_day(tmp_path, monkeypatch, log):
    """A week old, the Screener said of every value "the closing price times all shares, on 31 December", and a share's page "the whole company costs"."""
    from src.newlook.lib import shares, version
    path = tmp_path / "caps.csv"
    monkeypatch.setattr(version, "held", lambda name: path)
    heading = "Symbol,MarketCap,AsOf,Source\n"
    for rows, want in (("AAA,1,2026-12-31,x\nBBB,1,2026-12-31,x\n", {}), ("AAA,1,2026-12-31,x\nBBB,1,2026-12-19,x\n", {"BBB": "2026-12-19"}),
                       ("AAA,1,2026-12-23,x\n", {"AAA": "2026-12-23", "": "2026-12-23"}), ("", None)):
        path.write_text(heading + rows, encoding="utf-8")
        assert shares.worth_on(DAY) == want
    path.unlink()
    assert shares.worth_on(DAY) is None and len(log) == 1
    got = said("const C={" + cut("screener", "  value:{h:'Worth'", "\n") + "};const out=C.value.x().replace(/\\u00a0/g,' ');", [dict(M=dict(asof="2026-12-31", **more)) for more in ({}, {"worth_on": "2026-12-23"}, {"worth_on": 0})],
               "const R$='Rs';")
    assert got == [f"The closing price times all shares, {when}, in Cr of rupees." for when in ("on 31 December", "on 23 December", "as we last had it; the day\u2019s values are not here yet")]


def test_the_number_of_shares_is_a_value_over_the_close_of_its_own_day(tmp_path, inputs):
    """With the values a week old over the closes of today, five of the 32 companies with "over 10% more shares than a year ago" were lost and others stood in."""
    path = tmp_path / "data" / "nse_market_caps.csv"
    made = lambda closes: price_to_profit.site_inputs(DAY, pd.Series({"AAA": 80.0}), closes, tmp_path).shares_now["AAA"]  # noqa: E731
    path.write_text("Symbol,MarketCap,AsOf\nAAA,128000000000,2026-12-31\n", encoding="utf-8")
    assert made(None) == 160.0
    path.write_text("Symbol,MarketCap,AsOf\nAAA,160000000000,2026-12-23\n", encoding="utf-8")         # 100 rupees then, 80 now
    assert made(pd.DataFrame({"AAA": [100.0, 80.0]}, index=pd.DatetimeIndex(["2026-12-23", "2026-12-31"]))) == 160.0
    assert pd.isna(made(None)) and pd.isna(made(pd.DataFrame({"AAA": [80.0]}, index=pd.DatetimeIndex(["2026-12-31"]))))


# ── former_member_prices.parquet: the shares that left the 750 ────────────────

def test_what_each_share_brought_needs_a_price_of_every_one(monkeypatch, log):
    """former_member_prices.parquet missing stopped Portfolio (KeyError: JBCHEPHARM, sold in August and off the index since)."""
    from src.newlook.lib import record
    y = NS(record={"live_meta": {}})
    monkeypatch.setattr(record.bf, "periods", lambda y: [(T("2026-10-01"), pd.Series({"AAA": .5, "GONE": .5})), (T("2026-11-02"), pd.Series({"AAA": 1.0}))])
    px = pd.DataFrame({"AAA": 100.0 + pd.RangeIndex(len(DAYS)), "GONE": 100.0}, index=DAYS)
    points, fee = record.brought(y, px, T("2026-10-01"), DAY)
    assert set(points.columns) == {"AAA", "GONE"} and fee == 0 and not log
    assert record.brought(y, px[["AAA"]], T("2026-10-01"), DAY) is None and len(log) == 1 and "GONE" in log[0]
    assert set(record.brought(y, px[["AAA"]], T("2026-11-02"), DAY)[0].columns) == {"AAA"}          # a later part that never held it stands


def test_without_the_limits_a_share_is_not_simply_told_as_one_that_can_be_sold():
    """Shreeji stood at its lowest allowed price all of 31 December; without the limits its page said "It can be sold: 113 Cr is traded on a usual day"."""
    made = lambda **more: (stock_words._sold(w := {"_who": "", "s12": ""}, NS(d={"use": [113.0, 46.0]}, new=False, stuck=None, day="2026-12-31", young=False, traded=20, limited=False, **more)), w["s12"])[1]  # noqa: E731
    assert "Not here yet" not in made() and made(no_limits=True).endswith("whether it closed at its lowest allowed price on 31 December, where nobody can be sure to sell.")


# ── nse_indices_recent.csv: the market's index ends before the day ────────────

def test_the_market_s_change_is_not_counted_to_an_earlier_close():
    """Without nse_indices_recent.csv the index ended on 7 December. The Screener said "Nifty Total Market: −0.6% · +9.2%" for one and three months, it
    was −3.1% and +6.5%; the stock page "The market rose 2%" of a year in which it fell 0.6%."""
    index = pd.Series(range(100, 100 + len(DAYS)), index=DAYS, dtype=float)
    assert everybody.market_moved(index, DAY, (1,))[1] == pytest.approx((index[DAY] / index["2026-11-30"] - 1) * 100)
    for short in (index[:"2026-12-07"], index[:0]):
        assert all(v != v for v in everybody.market_moved(short, DAY, (1, 2)).values()) and everybody.market_at(short, DAY) != everybody.market_at(short, DAY)
    assert everybody.market_at(index, T("2026-12-20")) == index["2026-12-18"]             # a Sunday: the close before it


def test_the_stock_page_has_no_line_of_a_market_that_ends_on_another_day(monkeypatch):
    index = pd.Series(100.0, index=DAYS)
    p = pd.Series(50.0, index=DAYS)
    g = lambda i: NS(all=NS(day=DAY, index=i), rupees=pd.DataFrame(index=DAYS), highs={})  # noqa: E731
    monkeypatch.setattr(stock, "lines_of", lambda *a: (p, p))
    lines = [{r[4] for r in stock.price(g(i), "AAA", p)["px"]} for i in (index, index[:"2026-12-07"])]
    assert lines == [{100}, {None}]


def test_the_watchlist_s_market_does_not_stand_still_because_its_file_is_old():
    """It said "Nifty Total Market 0.0% to 7 Dec" for the week from 24 to 31 December."""
    index, days = pd.Series(range(100, 100 + len(DAYS)), index=DAYS, dtype=float), [T("2026-11-30"), T("2026-12-24"), DAY]
    told = lambda i: [None if v != v else v for v in watchlist.market_closes(i, days, DAYS)]  # noqa: E731
    assert told(index) == [index[d] for d in days]
    assert told(index[:-1]) == [index[days[0]], index[days[1]], index.iloc[-2]]         # a day late: told with its day, as before
    assert told(index[:"2026-12-07"]) == [index[days[0]], None, None]


def test_the_watchlist_says_that_the_market_is_not_here():
    piece = "const END=1,SPAN={visit:{i:0}},own1=()=>0,sh=()=>({});const " + cut("watchlist", "IX=(k,c)=>", ";") + ";const " + \
        cut("watchlist", "MKN='Nifty Total Market'", "/* the index's close") + ";const " + cut("watchlist", "i0=IX('visit')", ",NT=G") + ";const out=nx"
    case = {"D": {"ix": [100, None], "to": "2026-12-31", "ixto": "2026-12-07"}}
    late = {"D": {"ix": [100, 102], "to": "2026-12-31", "ixto": "2026-12-30"}}
    a, b = (x.replace("\u00a0", " ") for x in said(piece, [case, late]))
    assert a == "Not here yet: what the Nifty Total Market did to 31 December."
    assert b == "The Nifty Total Market rose 2.0% to 30 Dec; its close of 31 Dec has not arrived."


def test_the_screener_says_that_the_market_is_not_here():
    piece = "const SP={1:'1M',3:'3M',6:'6M',9:'9M',12:'1Y'},MONTHS={1:'a month',6:'6 months',12:'a year'},O=(k,v,t)=>t,pmp=v=>v+'%',g={" + cut("screener", "t:'Ahead of the market'", "},\n") + "};const out=[g.o().flat(),g.n()]"
    gone, here = said(piece, [{"M": {"ix": {"1": None, "6": None, "12": None}, "asof": "2026-12-31"}}, {"M": {"ix": {"1": 2, "6": 3, "12": 4}, "asof": "2026-12-31"}}])
    assert [gone[0], gone[1].replace("\u00a0", " ")] == [[], "Not here yet: the close of the Nifty Total Market on 31 December."]
    assert len(here[0]) == 3 and here[1].startswith("The market is the Nifty Total Market: 2% in a month")


def test_the_screener_tells_no_floor_it_has_not_read(tmp_path, monkeypatch, log):
    """Without nanocap_membership.json it said "outside the 750, worth ₹2,000 Cr or more": since January 2027 the floor is ₹1,000 Cr."""
    monkeypatch.setattr(screener.version, "held", lambda name: tmp_path / name)
    assert screener.list_made(DAY) == {"on": None, "floor": None, "rule": 0} and len(log) == 1
    (tmp_path / "nanocap_membership.json").write_text(json.dumps({"floor_cr": 2000, "months": {"2026-12-30": {"floor_cr": 1000, "rule": "ultra_nano"}}}), encoding="utf-8")
    assert screener.list_made(DAY) == {"on": "2026-12-30", "floor": 1000, "rule": 1}
    piece = "const R$='₹',nk=v=>v;const out=[" + cut("screener", "(M.small.rule?'outside", "}[k]") + "," + "`" + cut("screener", "A group holds the members", " All others") + "`]"
    a, b = said(piece, [{"M": {"small": {"floor": f, "rule": 0}, "madeon": None}} for f in (None, 1000)])
    assert a[0] == "outside the 750" and "₹" not in a[1] and "how much is not here yet" in a[1]
    assert b[0] == "outside the 750, worth ₹1000 Cr or more when they were chosen" and "companies worth ₹1000 Cr or more when they were chosen." in b[1]


# ── track_record*.json, membership_history.json: whose record it is ───────────

def a_list(monkeypatch, months: dict, members: dict | None, as_of="2026-12-31", system="750", nse=True):
    from src.engine import systems as engine
    from src.engine import track_record
    from src.newlook.lib import systems
    monkeypatch.setattr(track_record, "load_ledger", lambda *a, **k: {"months": months})
    monkeypatch.setattr(engine, "membership_for", lambda s: members)
    if nse:
        monkeypatch.setattr(systems, "without_nse", lambda: False)
    return systems.System(engine.SYSTEM_750 if system == "750" else engine.SYSTEM_1000, pd.DataFrame(), pd.DataFrame({"A": 1.0}, index=pd.bdate_range("2026-10-01", as_of)), None, None)


def test_a_list_without_its_record_or_its_members_is_not_read(monkeypatch, log):
    """Without track_record.json the site begins a new record: "The list is ahead of the market", since 1 December (it is behind since 30 September).
    Without membership_history.json it buys from today's companies: "4 of 50 live trades" (48)."""
    there, of_it = {"baseline": {}}, {"2026-10": {}}
    assert a_list(monkeypatch, of_it, there).unread is None and not log
    assert a_list(monkeypatch, {}, there).unread == "track_record.json"
    assert a_list(monkeypatch, of_it, None).unread and len(log) == 2
    assert a_list(monkeypatch, {}, there, "2026-12-03", "1000").unread is None          # live since November: its first month is not written yet
    assert a_list(monkeypatch, {}, there, "2027-01-20", "1000").unread == "track_record_1000.json"


def test_a_list_without_the_holidays_or_the_industries_is_not_read(monkeypatch, tmp_path, log):
    """Without holidays.csv the engine held the list of 1 December on the evening of the 31st (34 of 40 names of the smaller list were others); without
    nse_tv_classification.csv the Dashboard, Actions, Portfolio and the Watchlist stopped."""
    from src.core import config
    from src.loaders import nse_calendar
    there, of_it = {"baseline": {}}, {"2026-10": {}}
    with monkeypatch.context() as m:
        m.setattr(nse_calendar, "_lists", lambda: ({}, set(), set()))
        assert a_list(m, of_it, there).unread == "holidays.csv" and len(log) == 1
    f = tmp_path / "nse_tv_classification.csv"
    monkeypatch.setattr(config, "TV_CLASSIFICATION_FILE", str(f))
    assert a_list(monkeypatch, of_it, there).unread == f.name                                  # missing
    f.write_text("Symbol,TV_Sector,TV_Industry\n")
    assert a_list(monkeypatch, of_it, there).unread == f.name                                  # empty
    f.write_text("Symbol,TV_Sector,TV_Industry\nAAA,Finance,Regional Banks\n")
    assert a_list(monkeypatch, of_it, there).unread is None


def test_no_page_shows_the_shares_of_a_list_that_is_not_read(monkeypatch):
    class Unread:
        system, unread, ranking, rules = "750", "track_record.json", pd.DataFrame({"Symbol": ["AAA"]}), NS(buffer_n=90, high_pct=.8, exit_ema=50)

        def __getattr__(self, name):
            raise AssertionError(f"{name} of another list")
    y = Unread()
    from src.newlook.lib import book_figures
    assert screener.book_of(y) is None and watchlist.plans({"total_market": y})[0] == {} and book_figures.emptied(y, None) == {}
    monkeypatch.setattr("src.engine.exit_watch.qualified_ranks", lambda ranking, held, rules: {"AAA": 1} if not held else {})
    assert watchlist.among_passing(y) == {"AAA": 1}


def test_without_the_lists_of_members_nothing_is_counted_of_past_months(monkeypatch):
    """The Dashboard, the Screener, Portfolio and the Watchlist stopped; the stock page told places of past weeks among today's companies."""
    from src.newlook.lib import stock_past, usual_counts
    monkeypatch.setattr("src.engine.systems.membership_for", lambda s: None)
    for lib in (usual_counts, stock_past):
        monkeypatch.setattr(lib.disk_memo, "get", lambda name, key, made, **k: made())
    y = NS(system="750", as_of=DAY, prices=pd.DataFrame({"AAA": 1.0}, index=DAYS), deep=None)
    assert usual_counts.asked(y) is None and stock_past.weekly(y) == {"days": [], "of": [], "place": {}}
    assert watchlist.ahead_of_the_market(y, pd.Series(1.0, index=pd.bdate_range("2025-10-01", DAY)), DAY) is None


def test_actions_stands_when_its_list_is_not_read():
    """The page drew "This list could not be read today." and then stopped at the words of its foot."""
    piece = "const " + cut("actions", "OWNIX=()=>", ",IXA=") + ";const out=OWNIX()"
    assert said(piece, [{"L": v} for v in (None, {"none": True}, {"ix": "Nifty Total Market"}, {"ix": "Nifty 1000"})]) == [False, False, False, True]


def test_without_a_calendar_nobody_knows_what_was_announced():
    """results_calendar.csv missing: Bosch's page said "by 14 February; not announced"; its meeting of 3 February is."""
    say = stock_words._next_result
    assert say(None, "2027-02-14", "2026-12-31", "") == "by 14 February; the day is not here yet"
    assert say("2027-02-03", None, "2026-12-31", "") == "3 February, announced" and say(None, None, "2026-12-31", "") == "we do not have its day"
    assert say(None, "2026-11-14", "2026-12-31", "") == "was due by 14 November; we do not have it"


# ── benchmarks.csv: the closes of the Nifty 500 since 1999 ────────────────────

def test_how_rare_a_fall_is_needs_the_long_closes(log):
    """Without benchmarks.csv the Dashboard stopped."""
    days = pd.bdate_range("2021-10-29", DAY)
    market = pd.Series([100 + (i % 7) * 3.0 for i in range(len(days))], index=days)
    alone, both = dashboard.how_bad(market, market[:0]), dashboard.how_bad(market, market)
    for k in both:
        assert [x["sentence"] for x in alone[k][:2]] == [x["sentence"] for x in both[k][:2]]
        assert all(x["sentence"].endswith("Not here yet: how often the Nifty 500 has fallen as far.") and "2010" not in x["sentence"] for x in alone[k][2:])
    assert alone["one_day"][2]["sentence"].startswith("A rare day. ") and alone["four_days"][3]["sentence"].startswith("An extreme fall. ")


def test_the_index_s_own_change_stands_where_its_companies_are_not_known():
    index, px = pd.Series([100.0, 110.0], index=[DAYS[0], DAY]), pd.DataFrame({"AAA": 1.0}, index=DAYS)
    got = dashboard.three_ways(px, set(), index, DAYS[0], DAY)
    assert got["index_pct"] == 10 and got["middle_share_pct"] is None and got["beat_the_index"] is None


def test_portfolio_does_not_draw_an_index_on_after_its_last_close():
    """The index ended on 7 December: "Thu 31 Dec 2026, live: +2.7% the list, +9.2% Nifty Total Market"; it was +6.5%."""
    piece = "const " + cut("portfolio", "carried=(L,", ";\n/* =") + ";const out=carried(L)"
    rows = [["a", 100, None, 100], ["b", 101, 103, None], ["c", 102, None, 105], ["d", 103, 109, None], ["e", 104, None, None]]
    assert said(piece, [{"L": rows}])[0] == [["a", 100, 100, 100], ["b", 101, 103, 100], ["c", 102, 103, 105], ["d", 103, 109, None], ["e", 104, None, None]]


def test_portfolio_names_the_live_days_it_can_compare():
    piece = "const num=v=>v,LD=s=>s;const out=`" + cut("portfolio", "It was ahead on ${F.last.ahead}", "${Math.abs(F.last.ahead") + "`"
    asked = [{"SO": "since October", "F": {"last": {"ahead": 20, "of": 45, "rows": [["2026-12-31", 1, None, last]]}}} for last in (None, .5)]
    assert said(piece, asked) == ["It was ahead on 20 of the 45 days since October with a close of the index", "It was ahead on 20 of the 45 days since October"]
    fall = cut("portfolio", "const fallsHead=", "\nconst fellOf=") + ";const out=fallsHead().replace(/<[^>]+>/g,'')"
    words = "const flat=v=>Math.abs(v).toFixed(1),pc=v=>(v<0?'\\u2212':'+')+flat(v)+'%',list3=a=>a.join(' and '),cap=t=>t[0].toUpperCase()+t.slice(1),num=n=>['none','one','two','three'][n],SO='since October';"
    assert said(fall, [{"FL": {"a": -9, "b": None}, "FO": None, "B": None}, {"FL": {"a": -9, "b": -1}, "FO": {"a": -12, "b": .5}, "B": None}, {"FL": None, "FO": None, "B": None}], words) == [
        "It fell 9.0%. What the market did is not here yet.", "Two deep falls: 9.0% and 12.0%. The market moved \u22121.0% and +0.5%.", "It has not fallen yet since October."]


def test_a_list_without_nses_closes_or_the_splits_beside_them_is_not_read(monkeypatch, tmp_path):
    """Without them 25 of the trades of January to September were of other shares: Portfolio said "the 22 it has sold" (21) and "41 of the 76 helped" (37 of 75)."""
    from src.loaders import nse_prices
    monkeypatch.setattr(nse_prices, "DIR", tmp_path)
    monkeypatch.setattr(nse_prices, "closes_path", lambda *a: tmp_path / "closes.parquet")
    asked = lambda: a_list(monkeypatch, {"2026-10": {}}, {"baseline": {}}, nse=False).unread  # noqa: E731
    table = pd.DataFrame({"symbol": ["AAA"]})
    (tmp_path / "notes.json").write_text("{}")
    table.to_parquet(tmp_path / "closes.parquet")
    assert "splits" in asked()                                          # actions.parquet missing
    table.to_parquet(tmp_path / "actions.parquet")
    assert asked() is None
    table[:0].to_parquet(tmp_path / "actions.parquet")
    assert "splits" in asked()                                          # empty
    table.to_parquet(tmp_path / "actions.parquet")
    monkeypatch.setattr(nse_prices, "closes_path", lambda *a: None)
    assert "closes" in asked()


# ── screener_quarters.csv: the results of the companies ───────────────────────────────────────────

def test_the_screener_and_the_dashboard_stand_without_the_results(tmp_path):
    """Without reference/screener_quarters.csv the Screener stopped (no quarter to count to) and the Dashboard drew nothing below its prices. "No result yet"
    would be told of companies that have reported."""
    from src.newlook.lib import profits, shares
    q = profits.read(tmp_path)
    assert not len(q) and profits.quarter_of(q, DAY) is None
    x = price_to_profit.Inputs(day=DAY, quarters=q, price=pd.Series({"AAA": 100.0}), shares_now=pd.Series(dtype=float), sector=pd.DataFrame(columns=["Sector", "Industry", "Basic_Industry"]))
    got = shares.earned(["AAA"], q, None, x, set())["AAA"]
    assert got["profit"] is None and got["profit_why"] == "not here yet" and got["q8"] is None and got["one_quarter"] is False
    piece = ("const LATER='Not here yet: ',$=()=>({}),sure=put;" + cut("dashboard", "function back(k,L){", "  put('backHead',`") + "}\nback('total_market',"
             "{h:[{}],back:{},dear:{},no_results:1,of:1});const out=[T_.backHead,T_.backOne,T_.sure5];")
    head, one, sure = said(piece, [{"D": {"ages": {"quarter": None}}}], PUT)[0]
    assert head == "What these companies earned is not here yet." and "0 of" not in head + one and not sure
    row = "const y=s=>s.slice(0,4),A=D.ages,out=" + cut("dashboard", "['Company profits',", ",['Results dates'") + "[1];"
    assert said(row, [{"D": {"ages": {"quarter": q}}} for q in (None, "2026-09-30")]) == ["Not here just now", "Quarter to 2026"]


# ── nse_indices_history.parquet, nse_indices_recent.csv: the closes of the indices ───────────────

def test_the_closes_of_the_indices_our_lists_stand_beside_come_from_their_own_files(monkeypatch, log):
    """nse_indices_history.parquet missing: 18 days of closes were left, and the Dashboard, Actions and Portfolio stopped."""
    from src.engine.indices_page import Frames
    from src.loaders import benchmark_indices, benchmark_store, total_market
    from src.ui import indices_data
    days = pd.bdate_range("2021-10-14", DAY)
    line = lambda k: pd.Series(range(1, len(days) + 1), index=days, dtype=float) * k  # noqa: E731
    whole = pd.DataFrame({"nifty_total_market": line(1), "nifty_microcap_250": line(2), "nifty_100": line(3)})
    a_frame = lambda c: Frames(c, c / 100, c / 100, c / 100)  # noqa: E731
    monkeypatch.setattr(benchmark_indices, "series", lambda k, *a, **b: {"nifty_total_market": line(1), "microcap250": line(2)}.get(k, pd.Series(dtype=float)))
    monkeypatch.setattr(total_market, "total_market", lambda: line(1))
    monkeypatch.setattr(benchmark_store, "read", lambda *a, **k: pd.DataFrame())
    of = lambda c: (monkeypatch.setattr(indices_data, "frames", lambda: None if c is None else a_frame(c)), everybody.indices(DAY))[1]  # noqa: E731
    got = of(whole)
    assert got.close.equals(whole) and len(got.pe) == len(days) and not log                     # whole files: as they are
    got = of(whole[-18:])
    assert got.close["nifty_total_market"].equals(line(1)) and got.close["nifty_100"].count() == 18 and len(log) == 1
    assert not len(got.pe)                                                                      # what is usual is not counted on 18 days
    got = of(whole[:-18])
    assert got.close["nifty_microcap_250"].equals(line(2)) and got.close["nifty_100"].last_valid_index() == days[-19] and len(got.pe) == len(days) - 18
    got = of(None)
    assert got.close["nifty_total_market"].equals(line(1)) and "nifty_100" not in got.close
