"""The screener store has to GROW, because its window slides.

Screener serves daily bars for about a year and weekly beyond that, and there
is no parameter that changes it (measured: 248 points at days=365, 522 across
ten years, 1121 across twenty). So the only way this source ever has more than
a year of daily history is by keeping what it saw last night. A merge that
replaces instead of accumulating turns the store into a rolling window that
never gets any deeper, and the failure is invisible -- the file looks healthy
at 248 rows forever.

The Yahoo cache already made the neighbouring mistake once, taking whole vendor
rows on a duplicated date and losing 572 closes across 337 symbols. Same shape,
so the same cell-level merge, and these tests hold it there.

Nothing here touches the network.
"""

import json

import pandas as pd
import pytest

from src.loaders import screener_loader as sl


class _Resp:
    def __init__(self, status=200, payload=None, text=""):
        self.status_code = status
        self._payload = payload
        self.text = text

    def json(self):
        if self._payload is None:
            raise ValueError("not json")
        return self._payload


def _chart(dates, closes, volumes=None):
    ds = [{"metric": "Price", "values": [[d, str(c)] for d, c in zip(dates, closes)]}]
    if volumes is not None:
        ds.append({"metric": "Volume", "values": [[d, str(v)] for d, v in zip(dates, volumes)]})
    return {"datasets": ds}


class _Session:
    """Serves a canned page and chart per symbol, and can refuse on demand."""

    def __init__(self, charts, ids=None, refuse_after=None, status=429):
        self.charts, self.ids = charts, ids or {}
        self.refuse_after, self.status = refuse_after, status
        self.calls = 0

    def get(self, url, **_):
        self.calls += 1
        if self.refuse_after is not None and self.calls > self.refuse_after:
            return _Resp(status=self.status)
        if "/company/" in url and "/api/" not in url:
            sym = url.rstrip("/").rsplit("/", 1)[-1]
            cid = self.ids.get(sym)
            return _Resp(text=f'<a href="/api/company/{cid}/add/">' if cid else "<html/>")
        cid = url.split("/api/company/")[1].split("/")[0]
        payload = self.charts.get(cid)
        return _Resp(payload=payload) if payload else _Resp(status=404)


# ── Parsing ──────────────────────────────────────────────────────────────────

def test_a_chart_becomes_close_and_volume():
    s = _Session({"7": _chart(["2026-09-16", "2026-09-17"], [100.0, 101.5], [5000, 6000])})
    close, vol = sl.fetch_series("7", s)
    assert close.tolist() == [100.0, 101.5]
    assert vol.tolist() == [5000.0, 6000.0]
    assert list(close.index) == [pd.Timestamp("2026-09-16"), pd.Timestamp("2026-09-17")]


def test_a_chart_without_volume_still_yields_closes():
    """Volume is a separate dataset and may simply not be there."""
    s = _Session({"7": _chart(["2026-09-17"], [101.5])})
    close, vol = sl.fetch_series("7", s)
    assert close.tolist() == [101.5]
    assert len(vol) == 1 and pd.isna(vol.iloc[0])


def test_the_frame_never_pretends_to_have_a_high():
    """The silent-substitution guard.

    The engine falls back to close when high_df is absent (momentum.py sets
    self.high = self.prices), so a frame that quietly offered a close under the
    name 'High' would change the 52-week-high gate with nothing to notice. On
    the live universe that moves the within-5% gate from 22 names to 50. Asking
    this source for a high must fail loudly instead.
    """
    s = _Session({"7": _chart(["2026-09-17"], [101.5], [10])}, ids={"AAA": "7"})
    frame, _ids, _un = sl.fetch_universe(["AAA"], ids={"AAA": "7"}, delay_s=0, session=s)
    assert set(frame.columns.get_level_values(-1)) == {"Close", "Volume"}
    with pytest.raises(KeyError):
        frame.xs("High", axis=1, level=-1)


# ── Being told to stop ───────────────────────────────────────────────────────

def test_a_block_stops_the_walk_and_keeps_what_arrived(caplog):
    """A partial night is worth keeping; retrying into a block is not."""
    charts = {str(i): _chart(["2026-09-17"], [10.0 + i], [100]) for i in range(1, 6)}
    ids = {f"S{i}": str(i) for i in range(1, 6)}
    s = _Session(charts, ids=ids, refuse_after=2, status=429)

    frame, _ids, _un = sl.fetch_universe(list(ids), ids=ids, delay_s=0, session=s)
    kept = list(frame.columns.get_level_values(0).unique())
    assert kept == ["S1", "S2"], "a 429 threw away the symbols already collected"
    assert s.calls == 3, "the walk continued past the refusal"

    from src.core import startup_metrics as m
    assert str(m.snapshot()["facts"].get("screener_run_complete")) == "no"


def test_a_403_is_treated_the_same_as_a_429():
    charts = {"1": _chart(["2026-09-17"], [10.0], [1])}
    ids = {"S1": "1", "S2": "2"}
    s = _Session(charts, ids=ids, refuse_after=1, status=403)
    frame, _i, _u = sl.fetch_universe(list(ids), ids=ids, delay_s=0, session=s)
    assert list(frame.columns.get_level_values(0).unique()) == ["S1"]
    assert s.calls == 2


def test_an_unknown_symbol_does_not_stop_the_run():
    """A freshly listed name screener has never heard of is ordinary."""
    charts = {"1": _chart(["2026-09-17"], [10.0], [1])}
    s = _Session(charts, ids={"GOOD": "1"})
    frame, _ids, unresolved = sl.fetch_universe(
        ["GOOD", "NEVERHEARDOF"], ids={}, delay_s=0, session=s
    )
    assert "NEVERHEARDOF" in unresolved
    assert "GOOD" in frame.columns.get_level_values(0)


# ── Accumulation, which is the whole point ───────────────────────────────────

def _frame(dates, closes, sym="AAA"):
    idx = pd.to_datetime(dates)
    return pd.concat(
        {sym: pd.DataFrame({"Close": closes, "Volume": [1.0] * len(closes)}, index=idx)},
        axis=1,
    )


def test_the_store_keeps_history_the_window_has_slid_past(tmp_path):
    """The reason this file exists.

    Night one sees Jan and Feb. A year later the window no longer reaches Jan.
    If the merge replaced, January would be gone and the store would sit at one
    year forever, looking perfectly healthy.
    """
    p = str(tmp_path / "s.parquet")
    sl.merge_into_store(_frame(["2026-01-02", "2026-02-02"], [10.0, 11.0]), path=p)
    merged, new_rows, _ = sl.merge_into_store(_frame(["2026-02-02", "2026-03-02"], [11.0, 12.0]), path=p)

    got = sl.closes(merged)["AAA"]
    assert len(got) == 3, "the window slid and took history with it"
    assert got.loc[pd.Timestamp("2026-01-02")] == 10.0
    assert new_rows == 1


def test_a_symbol_missing_tonight_keeps_last_nights_value(tmp_path):
    """Cell level, not row level -- the Yahoo bug, in the new source."""
    p = str(tmp_path / "s.parquet")
    both = pd.concat(
        {"AAA": pd.DataFrame({"Close": [10.0], "Volume": [1.0]}, index=pd.to_datetime(["2026-09-17"])),
         "BBB": pd.DataFrame({"Close": [20.0], "Volume": [2.0]}, index=pd.to_datetime(["2026-09-17"]))},
        axis=1,
    )
    sl.merge_into_store(both, path=p)
    # tonight BBB did not come back at all
    merged, _n, preserved = sl.merge_into_store(_frame(["2026-09-17"], [10.0]), path=p)
    out = sl.closes(merged)
    assert out.loc[pd.Timestamp("2026-09-17"), "BBB"] == 20.0, (
        "a symbol absent for one night erased the value already stored"
    )
    assert preserved >= 1


def test_a_store_that_would_shrink_is_refused(tmp_path):
    """Whatever the cause, fewer cells out than in is never an improvement."""
    p = str(tmp_path / "s.parquet")
    sl.merge_into_store(_frame(["2026-09-15", "2026-09-16", "2026-09-17"], [1.0, 2.0, 3.0]), path=p)
    before = sl.load_store(p)
    blank = _frame(["2026-09-15", "2026-09-16", "2026-09-17"], [float("nan")] * 3)
    after, new_rows, _ = sl.merge_into_store(blank, path=p)
    assert len(after) == len(before)
    assert sl.closes(after)["AAA"].tolist() == [1.0, 2.0, 3.0]


def test_an_empty_night_leaves_the_store_alone(tmp_path):
    p = str(tmp_path / "s.parquet")
    sl.merge_into_store(_frame(["2026-09-17"], [10.0]), path=p)
    merged, new_rows, _ = sl.merge_into_store(pd.DataFrame(), path=p)
    assert new_rows == 0 and len(merged) == 1


def test_the_first_night_creates_the_store(tmp_path):
    p = str(tmp_path / "s.parquet")
    merged, new_rows, _ = sl.merge_into_store(_frame(["2026-09-17"], [10.0]), path=p)
    assert new_rows == 1 and len(merged) == 1


# ── The intraday trap ────────────────────────────────────────────────────────

def test_an_open_session_is_never_accumulated(monkeypatch):
    """Screener serves the RUNNING price during market hours.

    Storing it would put an intraday quote into the history as though it were
    a close. It stands until the next night's fetch replaces it (the merge
    prefers tonight's value), so that night's ranks and published store read
    it, and a stock not fetched again (it left the lists, or the site stopped
    the walk) keeps it (S310, audit U04-05).
    """
    from scripts import sync_screener

    monkeypatch.setattr(
        sync_screener, "session_is_downloadable",
        lambda d, **k: d != pd.Timestamp("2026-09-18").date(),
    )
    frame = _frame(["2026-09-17", "2026-09-18"], [10.0, 11.0])
    kept, dropped = sync_screener._drop_unsettled(frame)
    assert dropped == ["2026-09-18"]
    assert list(pd.DatetimeIndex(kept.index).date) == [pd.Timestamp("2026-09-17").date()]


def test_a_close_is_kept_only_once_final_not_at_the_bell():
    """S252: the job may start before 22:30 IST, so today's bar waits for DOWNLOAD_SETTLES, not 15:30 or 16:00."""
    from datetime import datetime

    from scripts import sync_screener
    from src.core.market_time import INDIA_TZ

    frame = _frame(["2026-11-30", "2026-12-01"], [10.0, 11.0])
    at = lambda h, m: datetime(2026, 12, 1, h, m, tzinfo=INDIA_TZ)  # noqa: E731
    for early in (at(11, 28), at(16, 30), at(18, 37), at(22, 29)):    # in session, settled by the bell, not by the vendor
        assert sync_screener._drop_unsettled(frame, now=early)[1] == ["2026-12-01"], early
    assert sync_screener._drop_unsettled(frame, now=at(22, 30))[1] == []
    assert sync_screener._drop_unsettled(frame, now=datetime(2026, 12, 2, 3, 0, tzinfo=INDIA_TZ))[1] == []


# ── The id map ───────────────────────────────────────────────────────────────

def test_ids_round_trip(tmp_path):
    p = str(tmp_path / "ids.json")
    sl.save_ids({"ABB": "27", "AAVAS": "1274569"}, path=p)
    assert sl.load_ids(p) == {"ABB": "27", "AAVAS": "1274569"}
    assert "ids" in json.loads(open(p).read())


def test_an_unreadable_id_map_just_means_re_resolving(tmp_path):
    bad = tmp_path / "ids.json"
    bad.write_text("{not json")
    assert sl.load_ids(str(bad)) == {}


# ── The all-time-high snapshot is read three times per engine build ──────────
#
# ath_series once and ath_date_series twice, at each of the two ATH sites in
# momentum.py, and every call re-parsed the same 750-row CSV. Flagged on the
# first day of this work and left open long enough that a later change added
# the third read.

def test_the_snapshot_is_read_from_disk_once(tmp_path, monkeypatch):
    import pandas as pd
    from src.loaders import ath_loader as al

    path = str(tmp_path / "ath.csv")
    pd.DataFrame({"Symbol": ["A", "B"], "ATH": [1.0, 2.0],
                  "ATHDate": ["2026-01-01"] * 2, "AsOf": ["2026-01-01"] * 2}).to_csv(path, index=False)
    al.clear_snapshot_cache()

    reads = []
    real = pd.read_csv
    monkeypatch.setattr(pd, "read_csv", lambda *a, **k: reads.append(1) or real(*a, **k))

    for _ in range(3):
        al.load_ath_snapshot(path)
    assert len(reads) == 1, f"parsed the file {len(reads)} times for three calls"


def test_each_caller_gets_its_own_frame(tmp_path):
    """Callers set_index on the result; handing out the cached object would let
    one caller reshape what every later caller receives."""
    import pandas as pd
    from src.loaders import ath_loader as al

    path = str(tmp_path / "ath.csv")
    pd.DataFrame({"Symbol": ["A"], "ATH": [1.0],
                  "ATHDate": ["2026-01-01"], "AsOf": ["2026-01-01"]}).to_csv(path, index=False)
    al.clear_snapshot_cache()

    first = al.load_ath_snapshot(path)
    first.set_index("Symbol", inplace=True)
    second = al.load_ath_snapshot(path)
    assert "Symbol" in second.columns, "a caller's set_index reshaped the cache"


def test_a_rewritten_snapshot_is_picked_up(tmp_path):
    """The daily sync rewrites this file. Serving yesterday's highs for the
    life of the process would be worse than re-reading it."""
    import time
    import pandas as pd
    from src.loaders import ath_loader as al

    path = str(tmp_path / "ath.csv")
    pd.DataFrame({"Symbol": ["A"], "ATH": [1.0],
                  "ATHDate": ["2026-01-01"], "AsOf": ["2026-01-01"]}).to_csv(path, index=False)
    al.clear_snapshot_cache()
    assert len(al.load_ath_snapshot(path)) == 1

    time.sleep(0.01)
    pd.DataFrame({"Symbol": ["A", "B"], "ATH": [1.0, 2.0],
                  "ATHDate": ["2026-01-01"] * 2, "AsOf": ["2026-01-02"] * 2}).to_csv(path, index=False)
    assert len(al.load_ath_snapshot(path)) == 2, "served a stale snapshot after a rewrite"


def test_stale_generations_do_not_accumulate(tmp_path):
    """A long-running process rewriting the file must not grow the cache."""
    import time
    import pandas as pd
    from src.loaders import ath_loader as al

    path = str(tmp_path / "ath.csv")
    al.clear_snapshot_cache()
    for i in range(4):
        pd.DataFrame({"Symbol": [f"S{i}"], "ATH": [float(i)],
                      "ATHDate": ["2026-01-01"], "AsOf": ["2026-01-01"]}).to_csv(path, index=False)
        al.load_ath_snapshot(path)
        time.sleep(0.01)
    entries = [k for k in al._SNAPSHOT_CACHE if k[0] == path]
    assert len(entries) == 1, f"{len(entries)} generations retained for one path"


def test_a_missing_snapshot_is_not_cached_as_a_success(tmp_path):
    """Absence must not be memoised past the file appearing."""
    import pandas as pd
    from src.loaders import ath_loader as al

    path = str(tmp_path / "later.csv")
    al.clear_snapshot_cache()
    assert al.load_ath_snapshot(path).empty

    pd.DataFrame({"Symbol": ["A"], "ATH": [1.0],
                  "ATHDate": ["2026-01-01"], "AsOf": ["2026-01-01"]}).to_csv(path, index=False)
    assert len(al.load_ath_snapshot(path)) == 1, (
        "the absent-file result was served after the file appeared"
    )


# -- the deep check's weekly volumes (F74) ----------------------------------------------------------------------

def _store_frame(days, close, volume, sym="AAA"):
    return pd.DataFrame({(sym, "Close"): close, (sym, "Volume"): volume}, index=pd.DatetimeIndex(days)).rename_axis("Date")


def _merged(tmp_path, stored, fresh, **kw):
    path = str(tmp_path / "store.parquet")
    stored.to_parquet(path)
    return sl.merge_into_store(fresh, path=path, **kw)[0]


def test_the_deep_check_does_not_put_a_weeks_volume_on_its_last_session(tmp_path):
    """24 Dec 2026: every stock's volume on each week's last session was the week's total until the next night (F74)."""
    days = pd.bdate_range("2026-12-14", "2026-12-23")                       # a full week, then Monday to Wednesday
    stored = _store_frame(days, 100.0, [10.0, 11, 12, 13, 14, 20, 21, 22])
    fresh = _store_frame(["2026-12-18", "2026-12-24"], [100.0, 105.0], [60.0, 93.0])     # the weeks' totals; tonight is the 24th
    out = _merged(tmp_path, stored, fresh, weekly=True)
    vol = out[("AAA", "Volume")]
    assert vol["2026-12-18"] == 14, "a session the store holds keeps its own volume"
    assert vol["2026-12-24"] == 93 - 63, "tonight's is the week's total less the days already held"
    assert out[("AAA", "Close")]["2026-12-24"] == 105
    ordinary = _merged(tmp_path, stored, fresh)
    assert ordinary[("AAA", "Volume")]["2026-12-18"] == 60, "an ordinary night still takes what it was served"


def test_a_week_the_store_has_no_days_of_keeps_its_total(tmp_path):
    """The weekly years before the daily one, and a Monday, whose week is that one day."""
    stored = _store_frame(pd.bdate_range("2026-12-14", "2026-12-18"), 100.0, 10.0)
    fresh = _store_frame(["2019-05-03", "2026-12-18", "2026-12-21"], 100.0, [500.0, 50.0, 7.0])
    vol = _merged(tmp_path, stored, fresh, weekly=True)[("AAA", "Volume")]
    assert (vol["2019-05-03"], vol["2026-12-18"], vol["2026-12-21"]) == (500, 10, 7)


def test_a_total_below_the_days_held_leaves_the_volume_blank_and_a_newcomer_is_untouched(tmp_path):
    stored = _store_frame(pd.bdate_range("2026-12-21", "2026-12-23"), 100.0, 10.0)
    fresh = pd.concat([_store_frame(["2026-12-24"], 100.0, 25.0), _store_frame(["2026-12-23", "2026-12-24"], 50.0, [4.0, 5.0], "NEW")], axis=1, sort=True)
    out = _merged(tmp_path, stored, fresh, weekly=True)
    assert pd.isna(out[("AAA", "Volume")]["2026-12-24"]) and out[("AAA", "Close")]["2026-12-24"] == 100
    assert out[("NEW", "Volume")]["2026-12-24"] == 5


def test_a_young_stock_served_by_day_on_the_deep_night_is_left_as_served(tmp_path):
    """Screener answers a ten-year request by day when the whole history is short."""
    days = pd.bdate_range("2026-12-14", "2026-12-24")
    stored = _store_frame(days[:-1], 100.0, 10.0)
    fresh = _store_frame(days, 100.0, 12.0)
    vol = _merged(tmp_path, stored, fresh, weekly=True)[("AAA", "Volume")]
    assert (vol == 12).all()


def test_a_stock_restated_on_the_deep_night_takes_the_weeks_volume_on_the_new_basis(tmp_path):
    """Its stored volumes on the dates served tonight are on the old basis; the next night's daily year puts the days back."""
    days = pd.bdate_range("2026-11-02", "2026-12-23")
    stored = _store_frame(days, 100.0, 10.0)
    fridays = [d for d in days if d.weekday() == 4]
    fresh = _store_frame([*fridays, pd.Timestamp("2026-12-24")], 50.0, 100.0)              # a 1:2 split: half the price, twice the shares
    seen: dict = {}
    out = _merged(tmp_path, stored, fresh, weekly=True, rebased=seen)
    assert "AAA" in seen
    assert out[("AAA", "Volume")][fridays[1]] == 100


def test_the_sync_says_when_the_answer_is_weekly():
    text = open("scripts/sync_screener.py", encoding="utf-8").read()
    assert "merge_into_store(frame, rebased=rebased, weekly=deep)" in text
