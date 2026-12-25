"""The Backtest's starting buy and sell rules, set on Configuration (owner, 29 Nov 2026).

"Like in back test we have extra fields, but not in configuration tabs ... use default as per entry and exit rules,
new will be empty unless values added." Configuration holds them; the Backtest form opens on them and a run can
still change them there. Nothing else reads them: the ranks, the model book and the track record keep the
record's own rules (TRACK_RECORD_CONFIG), so a reader's choice here can move no published number.

Each value is read through widget_state's mirror, so it survives Configuration's left-nav and the move to the
Backtest page, where the Configuration widgets no longer exist.
"""
from __future__ import annotations

import math
from typing import Any

import streamlit as st

from src.engine.backtester import ATH_MIN_YEARS_RANGE, run_backtest
from src.engine.track_record import TRACK_RECORD_CONFIG
from src.ui.widget_state import mirror_key, put, resolve

_CFG = TRACK_RECORD_CONFIG
SCORES = ("sharpe", "return")
# The large-company lists a buy can leave out ("" = no rule), as the practice record "Best mix" leaves out the Nifty 100 (S329).
NO_BUY = {"": "No rule", "nifty_50": "Nifty 50", "nifty_100": "Nifty 100"}


def _engine(name: str) -> Any:
    """A run_backtest default: what the record runs on where its config sets nothing (S264 C06-024)."""
    import inspect
    return inspect.signature(run_backtest).parameters[name].default


# How far below a high a buy or keep rule may sit, in %: the Backtest form's limits, typed once (S264 C06-024).
HIGH_OFF_RANGE = (0.5, 95.0)

# key -> (live value, lowest, highest). None = blank: "same as buy" for a keep rule, "no rule" for the
# all-time-high buy rule. Ranges are the Backtest form's own, so a value set here is one the form accepts.
RULES: dict[str, tuple[Any, Any, Any]] = {
    "cfg_r_top_n": (int(_CFG["top_n"]), 1, 100),
    "cfg_r_keep": (int(_CFG["buffer_n"]), 1, 750),
    "cfg_r_ema": (int(_CFG["ema_period"]), 2, 400),
    "cfg_r_exit_ema": (_CFG.get("exit_ema_period", _engine("exit_ema_period")), 2, 400),
    "cfg_r_52w": (round((1 - float(_CFG["high_pct"])) * 100, 1), *HIGH_OFF_RANGE),
    "cfg_r_exit_52w": (None, *HIGH_OFF_RANGE),
    "cfg_r_ath": (None, *HIGH_OFF_RANGE),
    "cfg_r_exit_ath": (None, *HIGH_OFF_RANGE),
    "cfg_r_ath_years": (float(_engine("ath_min_years")), *ATH_MIN_YEARS_RANGE),
    "cfg_r_score": (_engine("score_method"), None, None),
    "cfg_r_skip": (int(_CFG.get("score_skip", _engine("score_skip"))), 0, 63),
    "cfg_r_no_buy": (_CFG.get("no_buy_index") or "", None, None),
}
_CHOICES = {"cfg_r_score": SCORES, "cfg_r_no_buy": tuple(NO_BUY)}
BLANK = ("cfg_r_exit_ema", "cfg_r_exit_52w", "cfg_r_ath", "cfg_r_exit_ath")
_INTS = ("cfg_r_exit_ema",)

# The record's settings that map onto a rule here, and how. A shadow book whose settings differ from the live record
# only in these becomes a one-click set below, so the sets cannot drift from the books being recorded.
_FROM_CONFIG = {
    "top_n": ("cfg_r_top_n", int),
    "buffer_n": ("cfg_r_keep", int),
    "ema_period": ("cfg_r_ema", int),
    "exit_ema_period": ("cfg_r_exit_ema", int),
    "high_pct": ("cfg_r_52w", lambda x: round((1 - float(x)) * 100, 1)),
    "score_skip": ("cfg_r_skip", int),
    "no_buy_index": ("cfg_r_no_buy", str),
}


def _presets() -> dict[str, dict[str, Any]]:
    from src.engine.track_record import SHADOWS

    out: dict[str, dict[str, Any]] = {"Live rules": {}}
    for sh in SHADOWS.values():
        diff = {k: v for k, v in sh.config.items() if _CFG.get(k) != v}
        if sh.breadth_rule or not diff or set(diff) - set(_FROM_CONFIG):
            continue
        out[sh.name.replace(" (shadow)", "")] = {_FROM_CONFIG[k][0]: _FROM_CONFIG[k][1](v) for k, v in diff.items()}
    return out


# One-click sets: the live rules and every shadow book the rules here can express (owner, 29 Nov 2026).
PRESETS: dict[str, dict[str, Any]] = _presets()


def set_label(name: str) -> str:
    """A set's name as shown. The Backtest opens on the rules up to December 2026 after the live selling rule changed too,
    so from the 30 Dec 2026 check "Live rules" is named for what it is, and the set that is the live rule says so, as the
    Backtest's own list of rules does (backtest_rules.books)."""
    from src.core.market_time import ist_now
    from src.engine.track_record import LATER_FROM, live_config_at

    if live_config_at(ist_now().date()) == TRACK_RECORD_CONFIG:
        return name
    names = {"Live rules": f"Rules to {LATER_FROM - 1:%b %Y}", "Loose exits": "Loose exits (live)",
             "Loose exits + skip 5 days": "Loose exits + skip 5"}   # short: the row of sets fits at 1,400 px
    return names.get(name, name)


def _blank(key: str) -> Any:
    """A blank-able value: the widget's own while it exists (None = cleared), else the mirror."""
    _d, lo, hi = RULES[key]
    cand = st.session_state[key] if key in st.session_state else st.session_state.get(mirror_key(key))
    if cand is None or isinstance(cand, bool):
        return None
    try:
        v = float(cand)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(v) or v < lo or v > hi:
        return None
    return int(v) if key in _INTS else v


def rule(key: str) -> Any:
    """The value in effect for one rule."""
    default, lo, hi = RULES[key]
    if key in BLANK:
        return _blank(key)
    if key in _CHOICES:
        for cand in (st.session_state.get(key), st.session_state.get(mirror_key(key))):
            if cand in _CHOICES[key]:
                return cand
        return default
    return resolve(key, default, lo=lo, hi=hi)


def rules() -> dict[str, Any]:
    return {k: rule(k) for k in RULES}


def live() -> dict[str, Any]:
    return {k: v[0] for k, v in RULES.items()}


def changed() -> list[str]:
    """What differs from the live rules, in words (empty = the live rules)."""
    r, d = rules(), live()
    out = []
    if r["cfg_r_top_n"] != d["cfg_r_top_n"]:
        out.append(f"{r['cfg_r_top_n']} holdings")
    if r["cfg_r_keep"] != d["cfg_r_keep"]:
        out.append(f"keep within the top {r['cfg_r_keep']}")
    if r["cfg_r_ema"] != d["cfg_r_ema"]:
        out.append(f"buy above the {r['cfg_r_ema']}D EMA")
    if r["cfg_r_exit_ema"] is not None:
        out.append(f"sell below the {r['cfg_r_exit_ema']}D EMA")
    if abs(r["cfg_r_52w"] - d["cfg_r_52w"]) > 1e-9:
        out.append(f"buy within {r['cfg_r_52w']:g}% of the 52-week high")
    if r["cfg_r_exit_52w"] is not None:
        out.append(f"sell beyond {r['cfg_r_exit_52w']:g}% below the 52-week high")
    if r["cfg_r_ath"] is not None:
        out.append(f"buy within {r['cfg_r_ath']:g}% of the all-time high")
    if r["cfg_r_exit_ath"] is not None:
        out.append(f"sell beyond {r['cfg_r_exit_ath']:g}% below the all-time high")
    if (r["cfg_r_ath"] is not None or r["cfg_r_exit_ath"] is not None) and r["cfg_r_ath_years"] != d["cfg_r_ath_years"]:
        out.append(f"all-time-high rule after {r['cfg_r_ath_years']:g} years on file")
    if r["cfg_r_no_buy"]:
        out.append(f"buy nothing from the {NO_BUY[r['cfg_r_no_buy']]}")
    if r["cfg_r_score"] != d["cfg_r_score"]:
        out.append("plain-return score")
    if r["cfg_r_skip"]:
        out.append(f"skip {r['cfg_r_skip']} day{'' if r['cfg_r_skip'] == 1 else 's'}")
    return out


def apply(values: dict[str, Any]) -> None:
    """Set every rule to the live value, then the given ones. Call it from a widget's callback (widget_state.put)."""
    for k, v in {**live(), **values}.items():
        put(k, v)


__all__ = ["RULES", "BLANK", "NO_BUY", "PRESETS", "SCORES", "rule", "rules", "live", "changed", "apply", "set_label"]
