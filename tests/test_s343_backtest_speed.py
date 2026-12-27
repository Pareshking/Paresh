"""S343: the Backtest's faster steps give what the slower ones gave, to the last bit."""
import numpy as np
import pandas as pd

from src.engine import backtester as bt
from src.engine import calendar_momentum as cm
from src.engine import portfolio_report as pr
from src.engine.backtest_page import stale_exits

W, WEIGHTS = (1, 3, 6, 9, 12), (0.1, 0.3, 0.3, 0.2, 0.1)


def _prices(rows=700, cols=40, seed=3) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    px = 100 * np.exp(np.cumsum(rng.normal(0.0005, 0.02, (rows, cols)), axis=0))
    px[rng.random(px.shape) < 0.03] = np.nan          # holes
    px[: rows // 2, 5] = np.nan                       # a later listing
    px[rows // 3, -2] = 0.0                           # a zero close: its log return is not finite
    return pd.DataFrame(px, index=pd.bdate_range("2018-01-01", periods=rows), columns=[f"S{i}" for i in range(cols)])


def test_count_and_sd_is_pandas_to_the_last_bit():
    window = cm.daily_log_returns(_prices()).iloc[250:500]
    for frame in (window, window.iloc[:, ::3], window.astype("float32"), window.iloc[:0]):
        want = frame.where(np.isfinite(frame))
        n, sd = cm._count_and_sd(frame)
        assert (n == want.notna().sum().to_numpy()).all()
        assert np.array_equal(sd, want.std(ddof=0).to_numpy(dtype=float), equal_nan=True)


def test_score_reads_only_the_rows_it_needs():
    px = _prices()
    lr, anchor = cm.daily_log_returns(px), cm.anchor_frame(px)
    members = pd.Series([i % 3 != 0 for i in range(px.shape[1])], index=px.columns)
    cols = members[members].index
    for idx in (30, 200, 262, 263, 300, 500, len(px) - 1):          # too short a history, just enough, and the last row
        want = bt._composite_z_score(px[cols], lr[cols], idx, W, WEIGHTS, prices_anchor=anchor[cols]).reindex(px.columns)
        kw = dict(anchor=anchor, metric="sharpe", on=px.index[idx], members_from="2000-01-01")
        for m in (members, members.iloc[::-1]):
            got = bt._signal_scores(px, lr, idx, W, WEIGHTS, members=m, **kw)
            if m is members:
                pd.testing.assert_series_equal(got, want, check_exact=True)
            else:
                assert (got.notna() == want.notna()).all()
        whole = bt._signal_scores(px, lr, idx, W, WEIGHTS, members=None, **kw)
        pd.testing.assert_series_equal(whole, bt._composite_z_score(px, lr, idx, W, WEIGHTS, prices_anchor=anchor), check_exact=True)


def test_gate_row_is_the_reindexed_gate():
    px = _prices(20, 6)
    gate = px.notna()
    day = gate.index[4]
    for g in (gate, gate.iloc[:, ::-1], gate.iloc[:, :4]):
        want = g.reindex(columns=px.columns).loc[day].fillna(False).astype(bool)
        assert (bt._gate_mask(g, "both", px.columns, day, []) == want).all()


def test_stale_exits_counts_the_sessions_since_the_last_close():
    days = pd.bdate_range("2020-01-01", periods=30)
    close = pd.DataFrame({"A": 1.0, "B": 1.0, "C": np.nan}, index=days)
    close.loc[days[10]:, "B"] = np.nan
    trades = pd.DataFrame({"Symbol": ["A", "B", "B", "C", "Z", "B"], "Status": ["Closed"] * 5 + ["Open"],
                           "Exit Date": [f"{days[20]:%d %b %Y}", f"{days[20]:%d %b %Y}", f"{days[12]:%d %b %Y}",
                                         f"{days[20]:%d %b %Y}", f"{days[20]:%d %b %Y}", "Not exited"]})
    assert stale_exits(trades, close) == [{"symbol": "B", "exit": days[20], "last_print": days[9], "sessions": 11}]


def test_dates_read_once_read_the_same():
    for v in ("01 Apr 2010", "Not exited (mark 30 Nov 2026)", "–", None, pd.NaT, pd.Timestamp("2010-04-01 09:15"), float("nan")):
        assert pr._date(v) == pr._date_of(v)
