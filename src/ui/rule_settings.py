"""The Backtest's starting buy and sell rules, set on Configuration (owner, 29 Nov 2026).

"Like in back test we have extra fields, but not in configuration tabs ... use default as per entry and exit rules,
new will be empty unless values added." Configuration holds them; the Backtest form opens on them and a run can
still change them there. They start on the live rules as they stand from the January 2027 book
(backtest_page.DEFAULT_CONFIG, S329). Nothing else reads them: the ranks, the model book and the track record keep the
record's own rules, so a reader's choice here can move no published number.

Each value is read through widget_state's mirror, so it survives Configuration's left-nav and the move to the
Backtest page, where the Configuration widgets no longer exist.
"""
from __future__ import annotations

import math
from typing import Any

import streamlit as st

from src.engine.backtest_page import DEFAULT_CONFIG
from src.engine.backtester import ATH_MIN_YEARS_RANGE, run_backtest
from src.engine.track_record import LATER_FROM, SHADOWS, TRACK_RECORD_CONFIG
from src.ui.widget_state import mirror_key, put, resolve

_CFG = DEFAULT_CONFIG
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

# The record's settings that map onto a rule here, and how. A shadow book whose settings differ from the live rules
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


def _differs(config: dict[str, Any]) -> dict[str, Any] | None:
    """The rules a config sets otherwise than the live ones, as this module's keys; None when one has no box here. A setting
    the live rules have and `config` leaves out is written as blank (None): the rules to December 2026 name no selling
    average, so theirs is the buying one."""
    keys = [k for k in {**_CFG, **config} if _CFG.get(k) != config.get(k)]
    if set(keys) - set(_FROM_CONFIG):
        return None
    return {_FROM_CONFIG[k][0]: None if config.get(k) is None else _FROM_CONFIG[k][1](config[k]) for k in keys}


LIVE_SET = "Live rules"
OLD_SET = f"Rules to {LATER_FROM - 1:%b %Y}"        # sold below the 50-day average or past place 40


def _presets() -> tuple[dict[str, dict[str, Any]], list[str]]:
    """(the one-click sets, the practice records that are the live rules themselves and so have no set of their own)."""
    out: dict[str, dict[str, Any]] = {LIVE_SET: {}, OLD_SET: _differs(TRACK_RECORD_CONFIG)}
    same = []
    for sh in SHADOWS.values():
        name, diff = sh.name.replace(" (shadow)", ""), _differs(sh.config)
        if sh.breadth_rule or diff is None:
            continue
        if diff:
            out[name] = diff
        else:
            same.append(name)
    return out, same


# One-click sets: the live rules, the rules they replaced in January 2027, and every shadow book the rules here can express
# (owner, 29 Nov 2026). Each is written as what it changes in the live rules, so a book that still sells by the rules to
# December 2026 names both of its selling rules.
PRESETS, LIVE_BOOKS = _presets()
OLD_EXIT_SETS = [n for n, v in PRESETS.items() if n != OLD_SET and PRESETS[OLD_SET].items() <= v.items()]


def set_label(name: str) -> str:
    """A set's name as shown: short, so the row of sets fits at 1,400 px."""
    # "Recommendation" is the record's own name for that book; no page presents a rule as one (owner decision F,
    # 21 Nov 2026), and the Backtest calls it "30 holdings" (S351 row 18).
    return {"Loose exits + skip 5 days": "Loose exits + skip 5", "Recommendation": "30 holdings"}.get(name, name)


def sets_help() -> str:
    """What the row of one-click sets holds, with the two things a name does not say: which practice records sell by the
    rules to December 2026, and which one is the live rules and so is not listed."""
    def quoted(names):
        return " and ".join(f"“{set_label(n)}”" for n in names)
    old, same = len(OLD_EXIT_SETS), len(LIVE_BOOKS)
    return ("The live rules, the rules they replaced, or a shadow book's: the books recorded forward on Portfolio. A shadow is "
            "recorded on the live universe; here its rules start the Backtest on whichever universe you pick."
            + (f" {quoted(OLD_EXIT_SETS)} sell{'s' if old == 1 else ''} by the rules to {LATER_FROM - 1:%B %Y}, as "
               f"{'its record does' if old == 1 else 'their records do'}." if old else "")
            + (f" The shadow book{'' if same == 1 else 's'} {quoted(LIVE_BOOKS)} {'is' if same == 1 else 'are'} not listed: "
               f"{'its' if same == 1 else 'their'} rules are the live rules now." if same else ""))


def _blank(key: str) -> Any:
    """A blank-able value: the widget's own while it exists (None = cleared), else the mirror, else the live value. A box the
    reader cleared stays blank; one never touched, or holding a value it cannot, reads as the live rule."""
    default, lo, hi = RULES[key]
    held = key if key in st.session_state else mirror_key(key)
    if held not in st.session_state:
        return default
    cand = st.session_state[held]
    if cand is None:
        return None
    try:
        v = float(cand)
    except (TypeError, ValueError):
        return default
    if isinstance(cand, bool) or not math.isfinite(v) or v < lo or v > hi:
        return default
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
    if r["cfg_r_exit_ema"] != d["cfg_r_exit_ema"]:
        out.append(f"sell below the {r['cfg_r_exit_ema'] or r['cfg_r_ema']}D EMA")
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


__all__ = ["RULES", "BLANK", "NO_BUY", "PRESETS", "LIVE_SET", "OLD_SET", "SCORES", "rule", "rules", "live", "changed", "apply",
           "set_label", "sets_help"]
