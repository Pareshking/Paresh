"""Two price sources exist and they are not interchangeable.

The app and the nightly precompute must never rank different histories. Every
field of the ranking contract could still match while the two disagreed on
exactly the columns the sources differ in -- a wrong answer served fast, and
nothing downstream able to tell. So the choice is made in one module and the
source is a contract term.

What differs, measured on the live universe rather than assumed:

  * NO INTRADAY HIGH in screener. The 52-week high becomes a high of CLOSES,
    which moves the within-5% gate from 22 names to 50, with 28 crossing.
  * ATR FROM CLOSES is 0.47x true ATR, so a 2xATR stop would sit 53% tighter.
    Dropped rather than approximated: a stop loss silently half its intended
    width is more dangerous than a missing column.
  * CORPORATE ACTIONS are already applied by screener -- 0 events applied to
    its frame against 38 to Yahoo's.
  * REACH. Screener serves about a year, so the 12-month window only just fits.
    A store that cannot cover it must be refused BEFORE it produces a table
    whose 12M column is NaN for every symbol.
"""

import ast
from pathlib import Path

import numpy as np
import pandas as pd

from src.loaders import price_source as ps

ROOT = Path(__file__).resolve().parents[1]


def _store(start="2025-09-18", end="2026-09-18", cols=("AAA", "BBB")):
    idx = pd.bdate_range(start, end)
    return pd.concat(
        {c: pd.DataFrame({"Close": np.linspace(100, 120, len(idx)),
                          "Volume": np.full(len(idx), 1000.0)}, index=idx)
         for c in cols},
        axis=1,
    )


# ── Reach: the guard that stops an empty 12M column shipping ─────────────────

def test_a_year_of_history_covers_the_twelve_month_window():
    idx = _store("2025-09-18", "2026-09-18").index
    assert ps.reaches_longest_lookback(idx)


def test_one_day_short_is_refused():
    """The real case: the store ran 2025-09-18 to 2026-09-17 and 12M needed
    2025-09-17. Off by a single calendar day, and the engine would have
    returned NaN for every symbol's 12M rather than say so."""
    idx = _store("2025-09-18", "2026-09-17").index
    assert not ps.reaches_longest_lookback(idx)


def test_a_store_that_cannot_reach_is_not_used_at_all():
    store = _store("2025-09-18", "2026-09-17")
    assert ps.from_screener(store) is None, (
        "a store too short for the longest lookback was accepted; the table "
        "would ship with an empty 12M column"
    )


def test_one_more_session_is_enough():
    """Why waiting a week was the wrong answer.

    The store's START is frozen -- the merge accumulates and never shortens --
    while the end advances, so the window closes on the very next session.
    """
    assert ps.from_screener(_store("2025-09-18", "2026-09-17")) is None
    got = ps.from_screener(_store("2025-09-18", "2026-09-18"))
    assert got is not None and got.source == "screener"


# ── What the caller is forced to know ────────────────────────────────────────

def test_screener_frames_report_no_intraday_data():
    got = ps.from_screener(_store())
    assert got.intraday is False
    assert got.high is None and got.low is None, (
        "high/low came back as copies of the close, which is the silent "
        "substitution that would move the 52-week gate with nothing to notice"
    )
    assert got.high_basis == "closing prices"


def test_the_limits_are_carried_with_the_frames():
    """A caller that never reads the notes still cannot get a wrong number,
    but the notes are what the UI prints, so they must exist."""
    got = ps.from_screener(_store())
    joined = " ".join(got.notes).lower()
    assert "52-week high" in joined and "closing" in joined
    assert "atr" in joined


def test_a_malformed_store_is_refused_rather_than_guessed_at():
    bad = pd.DataFrame({"AAA": [1.0, 2.0]})       # no (symbol, field) columns
    assert ps.from_screener(bad) is None
    assert ps.from_screener(pd.DataFrame()) is None
    assert ps.from_screener(None) is None


# ── The ATR columns ──────────────────────────────────────────────────────────

def test_every_name_in_the_drop_list_is_a_real_column():
    """The test this replaces compared my list against my own typo.

    It said "Chandelier Exit"; the engine has always produced "Chand Exit". The
    column was therefore never dropped, and production rendered a Chandelier
    Exit of 930 beside a blank ATR -- a stop computed from an ATR measured at
    0.47x its true width, which is worse than showing nothing.

    The truth now comes from the module that PRODUCES the columns, so a rename
    there cannot leave the drop list silently stale.
    """
    from src.engine.momentum import ATR_DERIVED_COLUMNS
    from src.engine.pipeline import _INTRADAY_ONLY_COLUMNS

    assert tuple(_INTRADAY_ONLY_COLUMNS) == tuple(ATR_DERIVED_COLUMNS)
    assert "Chand Exit" in _INTRADAY_ONLY_COLUMNS, (
        "the chandelier column is not in the drop list under its real name"
    )


def test_the_engine_writes_exactly_the_columns_the_drop_list_names():
    """Derived from the engine's own assignment loop, not from a copy."""
    import inspect
    from src.engine import momentum
    from src.engine.momentum import ATR_DERIVED_COLUMNS

    src = inspect.getsource(momentum.MomentumEngine.compute_atr_and_stops)
    for col in ATR_DERIVED_COLUMNS:
        assert f'"{col}"' in src, (
            f"{col!r} is in the drop list but compute_atr_and_stops never "
            "produces it; the list and the engine have drifted"
        )


def test_dropping_is_driven_by_the_flag_not_the_frame():
    """Passing close-as-high must not be what decides it.

    The engine happily computes ATR from a close standing in for a high and
    returns a number that looks entirely normal. Only the explicit flag can
    tell the difference: the same close-only frames, ranked with each value of
    it, lose the ATR columns only when it says there is no intraday data.
    (S264 T04-014: this read the signature's default, and said the default
    kept Yahoo's behaviour, a source retired on 2 Oct 2026.)
    """
    from src.engine import pipeline
    from src.engine.momentum import ATR_DERIVED_COLUMNS

    idx = pd.bdate_range("2024-01-01", periods=420)
    cols = [f"S{i:02d}" for i in range(30)]
    rng = np.random.default_rng(7)
    close = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0.0005, 0.02, (len(idx), len(cols))), axis=0)),
                         index=idx, columns=cols)
    volume = pd.DataFrame(1e5, index=idx, columns=cols)
    info = pd.DataFrame({"Symbol": cols, "Company Name": cols, "Industry": ["A", "B", "C"] * 10})
    caps = pd.Series(1e4, index=cols)
    ranked = {}
    for flag in (False, True):
        calc = pipeline.build_engine(close, close, close, close, volume, info, caps)
        _, ranked[flag] = pipeline.rank_with_weights(calc, (0.10, 0.30, 0.30, 0.20, 0.10), info, caps,
                                                     close, close, intraday=flag)
        assert len(ranked[flag]) == 30, flag
    assert set(ATR_DERIVED_COLUMNS) <= set(ranked[True].columns), "the close-only frame dropped them on its own"
    assert not set(ATR_DERIVED_COLUMNS) & set(ranked[False].columns)


def _intraday_true_functions_and_calls(read=lambda p: p.read_text(encoding="utf-8")):
    """The functions of app.py, src/ and scripts/ whose ``intraday`` defaults to True, and every call to them."""
    files = [ROOT / "app.py", *sorted((ROOT / "src").rglob("*.py")), *sorted((ROOT / "scripts").rglob("*.py"))]
    trees = {p.relative_to(ROOT).as_posix(): ast.parse(read(p)) for p in files}
    names = set()
    for tree in trees.values():
        for n in ast.walk(tree):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                a = n.args
                positional = a.posonlyargs + a.args
                pairs = list(zip(positional[len(positional) - len(a.defaults):], a.defaults))
                pairs += [(k, d) for k, d in zip(a.kwonlyargs, a.kw_defaults) if d is not None]
                if any(k.arg == "intraday" and isinstance(d, ast.Constant) and d.value is True for k, d in pairs):
                    names.add(n.name)
    calls = []
    for rel, tree in trees.items():
        for n in ast.walk(tree):
            if isinstance(n, ast.Call):
                f = n.func
                name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", None)
                if name in names:
                    calls.append((rel, n.lineno, name, any(k.arg == "intraday" for k in n.keywords)))
    return names, calls


def test_every_call_names_the_intraday_flag():
    """rank_with_weights keeps ATR, Stop Loss and Chand Exit unless told there is no intraday data, and app.py's two
    wrappers default the same way. Every price source is close-only now, so a call that left the flag out would
    publish those columns from closes, 0.47x the true width (the docstring above). Each call outside the tests names
    it (S264 T04-014).

    Suggestion, not done: make ``intraday`` a required keyword in src/engine/pipeline.py and app.py, so a new call
    cannot leave it out. No call does today, so it would change no figure; it is a production change with no fault
    behind it, left for a change that touches the engine."""
    names, calls = _intraday_true_functions_and_calls()
    assert {"rank_with_weights", "_ranked_shared", "run_momentum_pipeline"} <= names, names
    assert len(calls) >= 4, calls
    assert [c[:3] for c in calls if not c[3]] == []


# ── The contract ─────────────────────────────────────────────────────────────

def test_the_source_is_part_of_the_ranking_contract():
    """Otherwise a Yahoo table is served to a screener-configured app.

    They differ in the 52-week high and in whether the ATR columns exist at
    all, while price fingerprint, weights, universe and pipeline version can
    all match.
    """
    from src.loaders.ranking_store import contract

    base = dict(price_fingerprint="abc", symbols_fingerprint="def",
                weights=(0.2,) * 5, pipeline_version="v4", universe=["AAA"])
    a = contract(**base, price_source="screener")
    b = contract(**base, price_source="yahoo")
    assert a["price_source"] == "screener"
    assert a != b, "two sources produced an identical contract"


def test_a_table_from_the_other_source_is_rejected():
    from src.loaders.ranking_store import contract, matches

    base = dict(price_fingerprint="abc", symbols_fingerprint="def",
                weights=(0.2,) * 5, pipeline_version="v4", universe=["AAA"])
    ok, reason = matches(contract(**base, price_source="yahoo"),
                         contract(**base, price_source="screener"))
    assert not ok, "a Yahoo-built ranking was accepted for a screener app"


# ── Falling back ─────────────────────────────────────────────────────────────

def test_preferred_source_is_configurable():
    assert ps.preferred() == "screener"


# ── The served page must not name the vendor ─────────────────────────────────
#
# app.py embeds the startup metrics in a hidden div so a probe can read timings
# out of the served HTML. Hidden is not private -- it is in view-source for
# anyone who opens the page. Which upstream feed the prices came from is the
# operator's business and has no bearing on the timings that div carries.

def test_no_vendor_name_reaches_the_served_page():
    import json
    from src.core import startup_metrics as m

    m.reset_for_tests()
    m.note("price_as_of", "2026-09-18")
    m.note("price_coverage", "750/750")
    m.note("price_source", "screener")
    m.note("screener_store_fetch", "ok")
    m.note("screener_symbols_fetched", 750)
    m.note("price_source_rejected", "screener_too_short")

    served = json.dumps(m.public_snapshot()).lower()
    for word in ("screener", "yahoo", "yfinance"):
        assert word not in served, f"'{word}' leaked into the served page"


def test_redaction_is_prefix_based_so_new_facts_are_safe_by_default():
    """A fact added later must not leak until someone remembers to list it."""
    import json
    from src.core import startup_metrics as m

    m.reset_for_tests()
    m.note("screener_something_invented_tomorrow", "value")
    assert "screener" not in json.dumps(m.public_snapshot()).lower()


def test_redaction_keeps_everything_the_probe_needs():
    """Stripping the timings would make the div pointless."""
    from src.core import startup_metrics as m

    m.reset_for_tests()
    m.note("price_as_of", "2026-09-18")
    m.incr("memo_miss_prices")
    pub = m.public_snapshot()
    assert "uptime_s" in pub and "stages" in pub and "counters" in pub
    assert pub["facts"].get("price_as_of") == "2026-09-18"
    assert pub["counters"].get("memo_miss_prices") == 1


def test_the_app_serves_the_redacted_snapshot():
    src = open("app.py", encoding="utf-8").read()
    assert "metrics.public_snapshot()" in src
    assert "json.dumps(metrics.snapshot())" not in src, (
        "the raw snapshot is being embedded in the page again"
    )


def test_the_ribbon_never_prints_the_source():
    """It is held on the item for internal use, and must stay unrendered."""
    from src.core import startup_metrics as m
    from src.ui.components import age_phrase, data_freshness

    m.reset_for_tests()
    m.note("price_as_of", "2026-09-18"); m.note("price_coverage", "750/750")
    m.note("price_path", "cache_fresh"); m.note("price_source", "screener")
    m.note("price_high_basis", "closing prices"); m.note("price_intraday", "no")

    for item in data_freshness():
        printed = f"{item['label']}: {item['as_of']}"
        printed += f" · {item['coverage']}" if item.get("coverage") else ""
        printed += age_phrase(item)
        assert "screener" not in printed.lower(), f"chip names the vendor: {printed}"
        assert "yahoo" not in printed.lower(), f"chip names the vendor: {printed}"


# ── What the front end calls each source ────────────────────────────────────
#
# The internal ids stay as they are -- they are the contract term, the config
# value and what the logs say -- so the display name cannot change which table
# is accepted or which source gets chosen.

def test_the_display_names():
    assert ps.display_name("screener") == "Personal"
    assert ps.display_name("yahoo") == "Yahoo"


def test_display_is_case_and_whitespace_tolerant():
    assert ps.display_name("  SCREENER ") == "Personal"
    assert ps.display_name("") == ""
    assert ps.display_name(None) == ""


def test_an_unknown_source_still_renders_something():
    """A third source added later must not render as a blank chip."""
    assert ps.display_name("some_new_feed") == "Some New Feed"


def test_renaming_does_not_touch_the_contract():
    """Display is presentation; the contract keeps the id it always had."""
    from src.loaders.ranking_store import contract

    terms = contract(price_fingerprint="a", symbols_fingerprint="b",
                     weights=(0.2,) * 5, pipeline_version="v4",
                     universe=["AAA"], price_source="screener")
    assert terms["price_source"] == "screener", (
        "the display name leaked into the contract; a table written under one "
        "spelling would stop matching one written under the other"
    )


def test_the_source_is_always_shown_now():
    """No token, no query parameter -- every viewer sees it."""
    from src.core import startup_metrics as m
    from src.ui.components import age_phrase, data_freshness

    m.reset_for_tests()
    for k, v in (("price_as_of", "2026-09-18"), ("price_coverage", "750/750"),
                 ("price_path", "cache_fresh"), ("price_source", "screener"),
                 ("price_high_basis", "closing prices"), ("price_intraday", "no")):
        m.note(k, v)
    printed = " | ".join(
        f"{i['label']}: {i['as_of']}{age_phrase(i)}" for i in data_freshness()
    )
    assert "Ranked from: Personal" in printed
    assert "screener" not in printed.lower(), "the raw source id reached the page"


def test_yahoo_shows_under_its_own_name():
    from src.core import startup_metrics as m
    from src.ui.components import data_freshness

    m.reset_for_tests()
    m.note("price_as_of", "2026-09-18"); m.note("price_path", "cache_fresh")
    m.note("price_source", "yahoo"); m.note("price_intraday", "yes")
    chip = next(i for i in data_freshness() if i["label"] == "Ranked from")
    assert chip["as_of"] == "Yahoo"


def test_the_raw_id_still_never_reaches_the_served_html():
    """The hidden metrics div is unchanged by the rename.

    The chip says "Personal"; the div must not say "screener" beside it.
    """
    import json
    from src.core import startup_metrics as m

    m.reset_for_tests()
    m.note("price_source", "screener")
    m.note("screener_store_fetch", "ok")
    m.note("price_as_of", "2026-09-18")
    served = json.dumps(m.public_snapshot()).lower()
    assert "screener" not in served
    assert m.public_snapshot()["facts"].get("price_as_of") == "2026-09-18"


# ── Dropping the ATR columns must not break the pages that read them ─────────
#
# Stop Loss is ATR-derived, so it vanishes whenever the ranking came from a
# source with no intraday high. Three places read it and only two degraded
# gracefully: the Portfolio page indexed it directly and took the whole page
# down with a KeyError, and the footer stated "Stop Loss: CMP - 2xATR" for a
# column that was no longer anywhere on screen.

def test_the_portfolio_page_survives_a_missing_stop_loss():
    """The crash. rank_df["Stop Loss"] raises when the column is dropped."""
    import inspect
    from src.ui.views import portfolio_view

    src = inspect.getsource(portfolio_view)
    assert 'rank_df.set_index("Symbol")["Stop Loss"]' not in src or \
           '"Stop Loss" in rank_df.columns' in src, (
        "Stop Loss is read without checking it exists; the Portfolio page "
        "raises KeyError whenever the ranking came from a close-only source"
    )


def test_no_stop_loss_anywhere_in_portfolio_or_footer():
    """Owner, 2026-09-27: the app has no stops; neither page mentions one."""
    import inspect
    from src.ui import components
    from src.ui.views import portfolio_view

    assert "Stop Loss" not in inspect.getsource(portfolio_view)
    assert "ATR" not in inspect.getsource(components).split("def render_data_quality_footer")[1]



# ── The ribbon must describe the frame that was actually ranked ─────────────
#
# price_as_of was computed straight after extract_ohlcv -- before the source
# was chosen -- so it described the YAHOO frame while the table came from
# screener. Production showed "Prices: 16 Sep - 2 trading days behind" over a
# ranking dated 18 Sep, because Yahoo's 17th and 18th were too thin to rank
# while screener had both at 100%.

def test_the_as_of_metric_is_recorded_after_the_source_is_chosen():
    src = open("app.py", encoding="utf-8").read()
    resolve_at = src.index("_src, _deep_adj_close = _resolve_price_source(")
    as_of_at = src.index('metrics.note("price_as_of"')
    assert as_of_at > resolve_at, (
        "price_as_of is recorded before the source is resolved, so the ribbon "
        "describes a frame the engine may never have scored"
    )


def test_the_coverage_metric_is_recorded_after_the_source_is_chosen():
    src = open("app.py", encoding="utf-8").read()
    resolve_at = src.index("_src, _deep_adj_close = _resolve_price_source(")
    cov_at = src.index('metrics.note("price_coverage"')
    assert cov_at > resolve_at


def test_the_ribbon_date_matches_the_frame_the_engine_ranked():
    """End to end on the two real frames, which disagree by two sessions."""
    import numpy as np
    import pandas as pd
    from src.engine import pipeline

    idx = pd.bdate_range("2025-09-18", "2026-09-18")
    cols = [f"S{i}" for i in range(100)]

    # Yahoo's shape on 2026-09-18: the last two sessions thin/empty
    yahoo = pd.DataFrame(100.0, index=idx, columns=cols)
    yahoo.iloc[-1, :] = np.nan                  # 09-18 at 0%
    yahoo.iloc[-2, 40:] = np.nan                # 09-17 at ~40%
    # screener's shape: complete throughout
    screener = pd.DataFrame(100.0, index=idx, columns=cols)

    assert pipeline.ranking_as_of(yahoo) != pipeline.ranking_as_of(screener), (
        "fixture is wrong: the two sources must disagree for this to mean "
        "anything"
    )
    assert pipeline.ranking_as_of(screener) == str(idx[-1].date())


# ── A ranking wants freshness; a backtest wants depth ───────────────────────
#
# Pointing the ranking at screener silently emptied the Backtest and Track
# Record pages. Both read the same adj_close the engine ranks on, and screener
# serves about 12 months against the ~18 a 12-month formation window plus a
# 6-month reported period needs. The screener went on working; two whole pages
# stopped, with only a warning that read like a data outage.

def test_the_app_keeps_a_deep_frame_separate_from_the_ranking_frame():
    src = open("app.py", encoding="utf-8").read()
    assert '"deep_adj_close"' in src, (
        "the app exposes only the ranking frame, so any page needing more "
        "history than a ranking does is silently starved"
    )


def test_the_backtest_reads_no_ranking_frame():
    """S174 (owner, 21 Nov 2026): the Backtest runs on NSE's long file only, from 2010, so
    it cannot be starved by a ranking frame a year shorter than its study."""
    src = open("app.py", encoding="utf-8").read()
    start = src.index("def _page_backtest(")
    body = src[start:src.index("\ndef ", start + 10)]
    assert "adj_close" not in body


def test_the_deep_frame_falls_back_rather_than_vanishing():
    """If it is ever absent, the pages must degrade, not raise."""
    src = open("app.py", encoding="utf-8").read()
    assert 'data.get("deep_adj_close")' in src
    assert "deep_adj_close = adj_close" in src, (
        "no fallback: a missing deep frame would take the pages down instead "
        "of leaving them where they were"
    )


def test_eighteen_months_is_what_the_backtest_actually_needs():
    """Pin the arithmetic the split is based on: 12 formation + 6 reported."""
    from src.engine.backtester import DEFAULT_BACKTEST_MONTHS

    assert DEFAULT_BACKTEST_MONTHS == 6
    assert 12 + DEFAULT_BACKTEST_MONTHS == 18


# ── Open must travel with close ──────────────────────────────────────────────
#
# open_p is extracted once from the Yahoo frame and was never reassigned, so a
# screener-ranked app drew candlesticks with a Yahoo open against a screener
# close: different lengths, and different corporate-action bases. On a demerged
# name that body is fiction -- HEG sits at 728 in one and 267 in the other on
# the same session.

def test_open_prices_are_dropped_when_the_source_has_none():
    src = open("app.py", encoding="utf-8").read()
    start = src.index("_src, _deep_adj_close = _resolve_price_source(")
    window = src[start:start + 1600]
    # Both sources (Screener, NSE) are close-only since Yahoo was retired
    # (2026-10-02), so open is dropped unconditionally.
    assert "open_p = None" in window, (
        "open survives the source switch while close is replaced, so the "
        "candlestick mixes two price series"
    )


def test_every_atr_tile_reads_defensively():
    """The ATR columns are absent on a close-only source; the tiles must not
    index them directly the way portfolio_view once did."""
    import re

    src = open("src/ui/views/stock_view.py", encoding="utf-8").read()
    for col in ("ATR", "Stop Loss", "Chand Exit"):
        direct = re.search(rf'row\[\s*["\']{re.escape(col)}["\']\s*\]', src)
        assert direct is None, (
            f"stock_view indexes {col!r} directly; it raises whenever the "
            "ranking came from a source with no intraday high"
        )
