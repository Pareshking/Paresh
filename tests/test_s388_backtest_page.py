"""S388: the Backtest page of the new look: its figures are its file's, and its sentences stay true when the last day of the test moves,
when the figures turn, and when one is not there yet. The sentences are the page's own (page.js, say()), run without a browser."""
from __future__ import annotations

import copy
import json
import re
import shutil
import subprocess
from pathlib import Path

import pandas as pd
import pytest

from src.engine import early_history
from src.engine.owntest import settings as st
from src.loaders.nse_adjusted import LARGE_DIVIDEND
from src.newlook.figures import backtest
from src.newlook.lib import past_prices

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "static" / "newlook" / "pages" / "backtest"
SCRIPT = (PAGE / "page.js").read_text(encoding="utf-8")
HTML = (PAGE / "page.html").read_text(encoding="utf-8")
THEME = (PAGE.parents[1] / "theme.js").read_text(encoding="utf-8")
WHOLE = json.loads((ROOT / "data" / "backtest_page.json").read_text(encoding="utf-8"))
NODE = shutil.which("node")

STUB = """
const said = {};
const thing = name => ({set innerHTML(h) {said[name] = h}, toggleAttribute(k, on) {if (on) delete said[name]}, closest: () => 1, matches: () => false, append() {}, prepend() {}});
const named = s => (/data-t="([^"]+)/.exec(s) || [0, s])[1];
const $ = s => thing(named(s)), $$ = s => s.startsWith('[data-t=') ? [thing(named(s))] : [];
const document = {}, matchMedia = () => ({matches: false});"""


@pytest.fixture(autouse=True)
def weekly(monkeypatch, tmp_path) -> Path:
    """The Sunday job's counts are not here unless a test writes them."""
    path = tmp_path / "rule_on_past_prices.json"
    monkeypatch.setattr(past_prices, "WEEKLY", path)
    return path


def sentences(whole: dict) -> dict[str, str]:
    """Every sentence of say() by its name, as plain words: the theme's words and the page's script down to its first picture."""
    if NODE is None:
        pytest.skip("node is not here")
    words = re.sub(r"^const \$=.*$", "", THEME[:THEME.index("/* ---------- chart frame")], flags=re.M)
    side = re.search(r"\bside=n=>[^,;]*", SCRIPT)[0]
    figures = {"DATA": backtest.make(whole)["DATA"], "BUYS": whole["buys"], "LISTS": whole["lists"], "NAMES": whole["names"]}
    js = "\n".join((STUB, words, f"const {side}, FIGURES = {json.dumps(figures)};", SCRIPT[:SCRIPT.index("/* THE PICTURES.")],
                    "say(); console.log(JSON.stringify(said))"))
    done = subprocess.run([NODE, "-"], input=js, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-1500:]
    out = json.loads(done.stdout.strip().splitlines()[-1])
    return {k: re.sub(r"<[^>]+>", "", v).replace("\u00a0", " ") for k, v in out.items()}


@pytest.fixture
def whole() -> dict:
    return copy.deepcopy(WHOLE)


def moved(whole: dict, last: str, month: list | None = None, year: list | None = None) -> dict:
    whole["F"]["last"] = last
    if month and whole["months"][-1][0] != month[0]:
        whole["months"].append(month)
    if year:
        whole["years"] = [y for y in whole["years"] if y[0] != year[0]] + [year]
    return whole


# ── the figures ───────────────────────────────────────────────────────────────

def test_the_page_is_handed_the_file_and_nothing_else(monkeypatch, tmp_path):
    from src.newlook import pages
    monkeypatch.setattr(pages, "STATIC", tmp_path)
    got = backtest.make(WHOLE)
    assert got["as_of"] == WHOLE["F"]["last"] and set(got["_with"]) == {"BUYS", "LISTS", "NAMES", "OWN"}
    for key in ("F", "line", "years", "expect"):
        assert got["DATA"][key] == WHOLE[key]
    assert got["DATA"]["J"] == {**WHOLE["J"], "ch": {**WHOLE["J"]["ch"], "two": got["DATA"]["J"]["ch"]["two"]}}      # the page counts these by itself (S448)
    for key in ("R", "chg"):                # their leads as the plain difference of two rates (S447)
        want = backtest.in_points(WHOLE)[key]
        if key == "R":                      # what three years leave open is counted by the page to the point (S448)
            want = {k: {**r, "either": got["DATA"]["R"][k]["either"]} for k, r in want.items()}
        assert got["DATA"][key] == want
    assert not set(backtest.OTHERS) & set(got["DATA"])
    assert got["DATA"]["about"] == {"made": WHOLE["about"]["made"][:10]}
    for line in ("BUYS", "LISTS", "NAMES", "OWN"):
        assert f"FIGURES.{line}" in SCRIPT


def test_what_the_file_does_not_hold_is_named(whole):
    def none(value, at=""):
        if isinstance(value, dict):
            return [p for k, v in value.items() for p in none(v, f"{at}.{k}" if at else k)]
        return [at] if value is None else []
    missing = none({k: whole[k] for k in ("F", "J", "R")})
    missing = [m for m in missing if not m.endswith("fall.whole") and not m.endswith("deep.whole")]      # a fall that is not made good yet
    # the older rules on the 750 are the Sunday job's to count (older_rules_on_the_750)
    assert set(missing) == {*backtest.NOT_HELD, "R.old.wider"} == set(whole["left_out"])


def test_every_purchase_has_its_signal_its_prices_and_the_price_a_month_later():
    """Four columns of the page until December (owner, 31 Dec 2026: nothing is dropped). What stands under "a month later" is a month, not three."""
    n = 0
    for row in WHOLE["buys"]:
        sold, result, after, (asked, paid, price, later) = row[2], row[3], row[9], row[14:]
        assert asked < row[1] and paid > 0 and (price is None) == (not sold)
        if sold and min(paid, price) > 20:
            assert abs(100 * (price / paid - 1) - result) < .15
            assert (later is None) == (after is None) and (later is None or abs(100 * (later / price - 1) - after) < .15)
            n += 1
    assert n > 1000 and all(f"'{c}'" in SCRIPT for c in ("Decided on", "Bought at", "Sold at", "A month after the sale", "Price a month after the sale"))


def test_a_folder_can_stand_in_for_the_file(monkeypatch, tmp_path, whole):
    whole["F"]["last"] = "2026-12-30"
    (tmp_path / backtest.FILE).write_text(json.dumps(whole))
    monkeypatch.setenv("BACKTEST_PAGE_FILES", str(tmp_path))
    assert backtest.figures()["as_of"] == "2026-12-30" and backtest.kept()[1]
    monkeypatch.setenv("BACKTEST_PAGE_FILES", str(tmp_path / "nothing"))
    assert backtest.figures()["as_of"] == WHOLE["F"]["last"]


def test_what_to_expect_stays_as_it_was_written():
    """docs/archive/S386_ODDS/page_text.md, 31 December 2026: the picture and the sentences read the same file."""
    from tests.test_s434_backtest_finds import page
    x = WHOLE["expect"]
    lines, years, day = page("[$('#exl').outerHTML,SAID['ex-h'],SAID['ex-day']]")
    words = re.sub(r"<[^>]+>", "", lines)
    (a, b), (c, d) = x["middle_year"]
    (e, f), (g, h) = x["down_40_within_ten_years"]
    assert f"A year, in the middle: {a} to {b}% after tax; the index {c} to {d}%." in words
    assert f"{x['loses_in_ten']} in 10 lose money; in {x['ten_behind_in_ten']} of 10 the rule ends more than 10 points behind" in words
    assert f"down 40% in {e} to {f} of 10 cases; the index in {g} to {h} of 10." in words
    assert x["jan"][0] == [60, 60] and years == "six" and x["made"] == "2026-12-31" and day.replace("\u00a0", " ") == "31 December 2026" and "EX=D.expect" in SCRIPT


# ── the sentences ─────────────────────────────────────────────────────────────

def test_no_sentence_prints_a_gap(whole):
    for name, text in sentences(whole).items():
        assert not re.search(r"undefined|null|NaN|\[object", text), (name, text)


def test_missing_figures_are_left_out_and_come_back_with_the_figure(whole):
    """"Not here yet" stood four times for figures nobody was to count (2 January 2027): one is said plainly, the others are gone until they are there."""
    said = sentences(whole)
    assert not [n for n, t in said.items() if re.search(r"\byet\b", t) and n not in ("still-h", "deep", "often")]
    assert "The rule’s own dividends are not counted." in said["yard-s"] and "fee" not in said["yard-1"] and "750" not in said["luck-1"] and "worthless" not in said["tries-2"]
    whole["J"]["div"], whole["F"]["fund"] = [[24.8, 12.0], [31.9, 17.1]], [15.5, 15.9, 14.7]
    whole["J"]["vote"]["t5"] = {"sets": 2003, "from": "2010-01", "usual": 16.1, "seldom": 22.9}
    whole["R"]["old"]["wider"] = {"n": 750, "year": [2025, -27.9], "luck": [62, "2021-11"], "luck22": 0.5}
    said = sentences(whole)
    assert "24.8% a year, the index 12.0%" in said["yard-s"] and "best of 2,000 worthless rules" in said["tries-2"] and "beat 62 of 100" in said["luck-1"] and "after its fee" in said["yard-1"]


def test_two_years_keeps_the_year_before_at_a_years_end(whole):
    """The last whole year beside the last twelve months; on 31 December both are 2026, and 2025 must not be gone."""
    y25 = next(y for y in whole["years"] if y[0] == 2025)
    whole["R"]["jan"]["m12"] = [31.4, -1.8]
    y26 = [2026, 12, 31.4, 24.3, -1.8, 0, 33.2, -1.4, 26.1]
    said = sentences(moved(whole, "2026-12-30", ["2026-12", 2.1, 2.4, -3.9], y26))
    assert f"2025: \u2212{-y25[2]:.1f}% against +{y25[4]:.1f}%. The twelve months to 30 December 2026: +31.4%" in said["two-years"]
    assert "of 26 whole years" in said["years-h"]               # the last session of the year is not in yet
    said = sentences(moved(whole, "2026-12-31"))
    assert f"2025: \u2212{-y25[2]:.1f}% against +{y25[4]:.1f}%. 2026: +31.4%" in said["two-years"] and "twelve months" not in said["two-years"]
    assert "of 27 whole years" in said["years-h"]
    said = sentences(moved(whole, "2027-01-29", ["2027-01", 1.0, 1.0, 1.0], [2027, 1, 1.0, 1.0, 1.0, 0, 0, 0, 0]))
    assert "2026: 31.4% against \u22121.8%. The twelve months to January 2027" in said["two-years"] and "of 27 whole years" in said["years-h"]


def test_the_alarm_and_the_bad_starts_turn_with_their_figures(whole):
    r = whole["R"]["jan"]
    r["pairs"][2][0] = 10.0                                   # what the rule made in the last three years: another figure each month (S457)
    r["alarm"] = {"limit": -1.42, "now": 2.61, "runs": [["2025-05", "2026-07"]], "false": 30}
    assert "It was behind by more than 1.6 points a year from May 2025 to July 2026; now it is 2.8 points ahead." in sentences(whole)["alarm"]
    r["alarm"]["now"] = .3
    assert "now it is about level." in sentences(whole)["alarm"]
    r["alarm"]["now"] = -1.2
    assert "now it is 1.3 points behind." in sentences(whole)["alarm"]
    r["alarm"]["now"] = -2.0
    assert ", and is now." in sentences(whole)["alarm"]
    for spells, words in (([6, 0], "six bad spells."), ([5, 1], "five bad spells and one single month."), ([1, 2], "one bad spell and two single months.")):
        r["st"]["spells"] = spells
        assert sentences(whole)["spells"].endswith(words)


def test_the_page_says_from_which_files_it_counts():
    assert HTML.count("Two files of daily closes, joined at the end of 2009") == HTML.count('data-t="made"') == 1 and "run again in January" not in HTML
    assert pd.Timestamp("2010-01-01") == early_history.JOIN


def test_the_average_of_five_days_is_read_where_it_is_written(whole):
    """A try holds the average of five buying days first and our own day second. The page once printed our own day twice."""
    builder = (ROOT / "scripts/build_backtest_page_figures.py").read_text(encoding="utf-8")
    page = (ROOT / "static/newlook/pages/backtest/page.js").read_text(encoding="utf-8")
    assert '("a_year", "site_day", "fall", ' in builder
    assert "five:full?{y5:t[0],fall5:t[2]}" in page
    five = {r[0]: r[11] for r in whole["chg"]}
    own_day = {r[0]: r[6] for r in whole["chg"]}
    tries = whole["own"]["tries"]
    assert len(tries) == len(five)
    assert all(t[0] == five[k] and t[1] == own_day[k] for k, t in tries.items())


# ── the order inside each list ────────────────────────────────────────────────
# The page reads these lists by number, so a figure moved by one place would be printed under another's name. Each test finds the
# meaning of the places again from other figures of the file.

def near(a, b, within=.11):
    return abs(a - b) <= within


def test_the_order_inside_a_change():
    """[its name, points a year before 2010, since, the verdict, among the ten best, among the twenty worst, a year on our own day, ahead in so many of 100 before
    2010, since, the deepest fall, trades a year, a year on five buying days]; the steps and the own test hold the same figures in orders of their own."""
    chg, own, five = {r[0]: r for r in WHOLE["chg"]}, WHOLE["own"], WHOLE["own"]["base5"]
    assert sum(r[4] for r in chg.values()) == 10 and sum(r[5] for r in chg.values()) == 20
    best = sorted(chg.values(), key=lambda r: -r[1])
    assert min(r[1] for r in chg.values() if r[4]) >= best[9][1] and max(r[1] for r in chg.values() if r[5]) <= best[-20][1]
    assert min(r[9] for r in chg.values()) < -60 and all(r[9] < 0 < r[10] and 0 <= r[7] <= 100 and 0 <= r[8] <= 100 for r in chg.values())
    # the lead over the whole time lies between the leads of its two parts
    assert all(min(r[1], r[2]) - 2 <= r[11] - five <= max(r[1], r[2]) + 2 for r in chg.values())
    assert all((r[1] > 0) == (r[7] > 50) for r in chg.values() if abs(r[1]) > 1.5) and all((r[2] > 0) == (r[8] > 50) for r in chg.values() if abs(r[2]) > 1.5)
    for name, t in own["tries"].items():
        r = chg[name]
        assert [*t[:3], *t[5:]] == [r[11], r[6], r[9], r[1], r[7], r[2], r[8], r[3]] and near(t[4], r[10], .5) and t[3] >= 0
    for kind, before in (("shares", "stocks: "), ("place", "keep to place: "), ("months", "months: ")):
        for s in WHOLE["steps"][kind]:
            r = chg[before + s[0]]
            assert s[1:] == [r[11], r[6], r[9], r[10], r[1], r[7], r[2], r[8], r[3]]


def test_the_order_inside_the_other_lists_of_an_own_test():
    own, r = WHOLE["own"], WHOLE["R"]["jan"]
    zero = next(d for d in own["days"] if d[0] == 0)            # [the day, a year, after tax, the fall, since 2010]: our own day is the page's own run
    assert near(zero[1], r["pairs"][0][0], .003) and zero[2] == r["tax"] and near(-zero[3], r["deep"]["pct"]) and near(zero[4], r["s10"][0], .001)
    assert [min(d[1] for d in own["days"]), max(d[1] for d in own["days"])] == WHOLE["J"]["ruler"]
    for k, v in own["luck"].items():
        assert v == [WHOLE["luck"][k][n] for n in ("middle", "best", "tries")]
    assert own["sets"][0]["n"] == WHOLE["sets"][0]["name"] == "Live rules"
    assert [s for s in WHOLE["sets"] if len(s) == 1] == [{"name": "Best mix (practice)"}]         # the page itself keeps its past result back
    for a, b in ((a, b) for a, b in zip(own["sets"][1:], WHOLE["sets"][1:], strict=True) if "y" in b):
        assert [a[k] for k in ("n", "y", "fall", "lb", "ob", "ls", "os", "v")] == [b[k] for k in ("name", "y", "fall", "lb", "ob", "ls", "os", "v")]


def test_the_order_inside_the_tables_of_the_trades():
    w, j = WHOLE, WHOLE["J"]
    sold = [b for b in w["buys"] if b[2]]
    for rows in w["groups"].values():                           # [group, sold, of 100 gained, the middle one, ...]
        assert all(30 <= g[1] <= len(sold) and 0 <= g[2] <= 100 and -30 < g[3] < 30 for g in rows)
    by_place = {k: [b for b in sold if b[4] == k] for k in range(1, 25)}
    assert all(p[1:] == [len(by_place[p[0]]), sum(b[3] >= 100 for b in by_place[p[0]])] for p in w["places"])
    assert all(o[1] == o[2] + o[3] for o in w["ord"]) and sum(o[3] for o in w["ord"]) == len(sold) == j["buys"]["n"]
    months = {m[0]: m for m in w["months"]}                     # [month, January's rules, December's, the index]
    assert all(near(o[4], months[o[0]][1]) and near(o[5], months[o[0]][3]) for o in w["ord"] if o[4] is not None)
    for s in w["sell"]:                                         # [years, sales, the share sold, those bought instead, the index, the gap, its two standard errors]
        assert near(s[3] - s[2], s[5], .16) and s[6] > 0
    assert sum(s[1] for s in w["sell"]) <= len(sold)
    for kind, name, bought, gone, waited, result in w["case"]:
        assert kind in ("sale", "purchase") and waited > 0 and any(b[1] == bought and b[2] == (gone or "") and b[3] == result and w["names"][b[0]] == name for b in w["buys"])
    assert all(near(sum(p for _, p in rows) + cash, 100, 1.2) for _, cash, rows in w["lists"])


def test_the_order_inside_the_years_and_the_facts():
    w = WHOLE
    for y in w["years"]:                                        # [year, months, January's rules, December's, the index, ...]
        for at in (1, 2, 3):
            grown = 1.0
            for m in w["months"]:
                grown *= 1 + m[at] / 100 if m[0][:4] == str(y[0]) else 1
            assert near((grown - 1) * 100, y[at + 1], .3), (y, at)
    for d in w["nine"]:                                         # [name, from, to, the rules, the index]
        assert d[1] < d[2] and d[4] < -10
    for k, at in (("jan", 1), ("old", 2)):
        r, n = w["R"][k], len(w["months"])
        assert sum(m[2] for m in r["mk"]) == n == sum(c[1] for c in r["cal"]) and r["mk"][0][1] > r["mk"][1][1] > r["mk"][2][1]
        assert near(r["ahead"][0], sum(m[at] > m[3] for m in w["months"]), 2) and r["ahead"][1] == n and sum(c[4] for c in r["cal"]) == r["ahead"][0]
        assert all(v[0] <= v[2] and v[1] <= v[2] for v in r["loss"]) and r["pairs"][0][0] > r["pairs"][0][1]
        assert all(q[0] < q[4] < q[1] and q[3] < 0 < q[2] for q in r["waits"])
        assert all(f[0] < f[1] and (not f[2] or f[1] < f[2]) and f[3] <= -20 for f in r["own"])


def test_a_verdict_names_the_years_it_speaks_of():
    """Owner's side, 31 Dec 2026: "in both parts" did not say which parts."""
    if NODE is None:
        pytest.skip("node is not here")
    words = re.sub(r"^const \$=.*$", "", THEME[:THEME.index("/* ---------- chart frame")], flags=re.M)
    of = SCRIPT[SCRIPT.index("const side=n=>"):SCRIPT.index("/* a change that takes the place of a line of the rule")]
    cases = [dict(lb=lb, ob=ob, ls=ls, os=os, v=v) for lb, ob, ls, os, v in (
        (-1, 15, -.1, 38, "cannot tell"), (-1, 5, -.1, 38, "cannot tell"), (-2, 9, -3, 0, "worse"), (-5, 2, -3, 0, "worse"), (1, 70, 1, 90, "cannot tell"), (0, 50, 0, 50, "cannot tell"),
        (2, 95, 2, 97, "passes"), (2, 90, 2, 97, "passes"), (1, 95, -1, 30, "cannot tell"))]
    js = "\n".join((STUB, words, of, f"console.log(JSON.stringify({json.dumps(cases)}.map(f => verdict(f).join(' '))))"))
    done = subprocess.run([NODE, "-"], input=js, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-800:]
    said = json.loads(done.stdout.strip().splitlines()[-1])
    assert said[0] == "Cannot tell whether it is better: a little behind before 2010 and since. Luck alone often makes a gap like this." and said[1] == "Cannot tell whether it is better: a little behind before 2010 and since. Before 2010 clearly; since 2010 it may be luck."
    assert "Behind before 2010 and since: ahead in 10 or fewer of 100 each, before 2010 only just." in said[2]
    assert said[4] == "Cannot tell whether it is better: a little ahead before 2010 and since. It is just at the line since 2010. Before 2010 it may be luck." and said[5].startswith("Cannot tell whether it is better: about level before 2010 and since.")
    assert all("before 2010" in s and "part" not in s for s in said) and "both parts" not in SCRIPT.split("const RULE", 1)[0].split("function verdict", 1)[-1]


def test_a_figure_is_sent_with_more_decimals_than_the_page_shows():
    """One decimal is shown; sent with two, one figure in twenty was rounded to the wrong one (31 Dec 2026)."""
    w, r, pick = WHOLE, WHOLE["R"]["jan"], lambda rows, *at: [x[i] for x in rows for i in at]
    groups = {"months": pick(w["months"], 1, 2, 3), "years": pick(w["years"], 2, 3, 4, 6), "falls": [v for d in w["depth"] for v in d], "behind the index": [v for d in w["leadb"] for v in d],
              "trades": pick(w["buys"], 3, 6, 7, 9, 10), "parts": [q[1] for x in w["lists"] for q in x[2]], "changes": pick(w["chg"], 1, 2, 9, 11), "a year at a time": r["roll1"], "gap": r["gap"],
              "buying days": pick(w["own"]["days"], 1, 2, 3, 4), "sets": [x[k] for x in w["own"]["sets"] for k in ("y", "t", "fall", "b", "s", "ts")], "waits": pick(r["waits"], 3),
              "costs": [x[k] for x in w["costs"] for k in ("a_year", "after_tax", "since_2010")], "the rule": [*r["pairs"][0], *r["b10"], *r["s10"], r["tax"], r["deep"]["pct"], *w["F"]["ix"]["a_year"]]}
    for name, got in groups.items():
        got = [v for v in got if v]
        assert len(got) > 2 and sum(abs(100 * v - round(100 * v)) > 1e-6 for v in got) >= .8 * len(got), name


def own_words(whole: dict, ask: str, more: str = "") -> list:
    """What the page's own test says, asked in its own script: its settings, sets and sentences, without a browser."""
    if NODE is None:
        pytest.skip("node is not here")
    words = re.sub(r"^const \$=.*$", "", THEME[:THEME.index("/* ---------- chart frame")], flags=re.M)
    cut = lambda a, b: SCRIPT[SCRIPT.index(a):SCRIPT.index(b)]
    whole = backtest.in_points(whole)
    made = backtest.make(whole)
    figures = {"DATA": made["DATA"], "OWN": whole["own"], "BUYS": whole["buys"], "LISTS": whole["lists"], "NAMES": whole["names"]}
    js = "\n".join((STUB, words, f"const FIGURES = {json.dumps(figures)};", SCRIPT[:SCRIPT.index("/* THE PICTURES.")], cut("const LINK={", "const setName="), re.search(r"^const setName=.*$", SCRIPT, flags=re.M)[0],
                    cut("const side=n=>", "/* a change that takes the place of a line of the rule"), cut("const OWN=FIGURES.OWN", "/* ============ 3. KEPT"),
                    "const ST = {d: {set: null, ch: {}}};", cut("/* some of them say something", "function paint()"), cut("function headline(R)", "/* what one run tells beside"), more, f"console.log(JSON.stringify({ask}))"))
    done = subprocess.run([NODE, "-"], input=js, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-1500:]
    return json.loads(done.stdout.strip().splitlines()[-1])


def test_the_settings_of_a_test_say_what_the_engine_runs(whole):
    """Every ready set, alone and with a setting changed beside it: the number of shares, the place, the most of a winner and an equal part are the ones of the reader's own mix."""
    mixes = [(s, c) for s in st.PRESETS for c in ({}, {"shares": "10"}, {"shares": "40"}, {"list": "mid150"}, {"shares": "p2"})]
    got = own_words(whole, json.dumps([{"set": s, "ch": c} for s, c in mixes]) + ".map(d => [heldN(d), val(d,'place'), soldAt(d), shown(SB.maxshare,d), shown(SB.grow,d), val(d,'review'), LIVEWORDS.parts(d)])")
    g = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")
    for (s, c), (held, place, usual, equal, grow, every, parts) in zip(mixes, got, strict=True):
        r = st.make(c, s).rules
        assert held == r.shares, (s, c)
        assert place == "=" and r.place == 45 or (usual if place == "auto" else int(place)) == r.place, (s, c)
        assert equal == (f"an equal part: {g(100 * r.buy_size)}% at {r.shares} share{'' if r.shares == 1 else 's'}{'; where fewer pass, up to 5% each' if r.share_cap > r.buy_size else ''}" if not r.buys else "5% at each purchase"), (s, c)
        assert grow == f"{g(100 * min(r.hold_cap, 1))}% of the money" and (every == str(r.every) or r.every == 1), (s, c)
        assert parts.startswith(f"At {r.shares} share") and f"at most {g(100 * r.share_cap)}% in one" in parts and ("nearly the same" in parts) == (r.share_cap <= r.part + 5e-4), (s, c)


def test_the_twelve_ready_sets_are_the_same_on_the_page_and_in_the_engine(whole):
    page = {i: (n, {k: v for k, v in o.items() if v != "="}) for i, n, o in own_words(whole, "RS.map(r => [r.id, r.n, r.o])")}
    assert {i: n for i, (n, _) in page.items()} == st.PRESET_NAMES and len(page) == 12
    assert {i: o for i, (_, o) in page.items() if i != "likeindex"} == {i: o for i, o in st.PRESETS.items() if i != "likeindex"} and page["likeindex"][1] == {"shares": "30", "review": "6"}
    settings = own_words(whole, "SX.map(s => [s.id, s.id==='to'?'':s.d, (s.own||[]).filter(o => !o.w5).map(o => [o.lo, o.hi])])")
    assert {i: d for i, d, _ in settings} == {s.id: s.default for s in st.SETTINGS.values()}
    limits = {s.id: [[list(f[1]), list(f[2])] if f[0] == "pair" else [f[1], f[2]] for f in s.own if f[0] not in ("month", "weights")] for s in st.SETTINGS.values()}
    assert {i: o for i, _, o in settings} == limits


def test_over_months_of_the_readers_own_the_headline_speaks_of_those(whole):
    """A tried change over other months: his figures first, and the whole time named as such."""
    odds = dict(lb=-1, ob=30, ls=-2, os=5, v="cannot tell")
    you, live = dict(y=20.2, t=16.0), dict(y=24.5, t=20.0)
    title, why = own_words(whole, f"headline({json.dumps(dict(kind='set', key='x', full=False, odds=odds, you=you, live=live))})")
    assert title == "Lower, on paper." and why == "20.2% a year instead of 24.5% over these months. Our own test since July 1999, on five buying days: cannot tell whether it is better, behind before 2010 and since. Since 2010 clearly; before 2010 it may be luck."
    assert own_words(whole, f"headline({json.dumps(dict(kind='set', key='x', full=True, odds=odds, you=you, live=live))})")[0] == "Cannot tell whether it is better: behind before 2010 and since."      # S415: "Cannot tell." over a test behind both times, once clearly, read as "may be just as good"


def test_the_fall_since_1999_of_the_other_pages_is_this_pages(whole):
    """Guide and Dashboard read it from this page's file (lib/past_prices.py)."""
    got, deep = past_prices.tested_since_1999(), whole["R"]["jan"]["deep"]
    assert got["pct"] == whole["own"]["sets"][0]["fall"] == -deep["pct"] and got["at_once"] == whole["locked"][0]["worst_fall"] > got["pct"]
    assert (got["from"], got["low"], got["back"], got["since"], got["to"]) == (deep["from"], deep["low"], deep["whole"], "1999-06-30", whole["F"]["last"])


def test_the_page_says_why_the_fall_is_deeper_than_without_the_waiting(whole):
    said, (anyway, waits, _) = sentences(whole), whole["locked"]
    r = lambda v: f"{round(abs(v))}%"
    assert f"would be {r(anyway['worst_fall'])}, not {r(waits['worst_fall'])}." in said["guide37"] and "The Guide’s 37% belongs to the portfolio and a shorter time" in said["guide37"]
    assert "Six sales due on 31 March 2000 could be made only by 7 April, 8% to 28% lower." in said["lock-2"]
    whole["J"]["stuck"], whole["on_past_prices"] = None, None
    said = sentences(whole)
    assert "sales due" not in said["lock-2"] and "The Guide" not in said["guide37"]


def test_what_locked_means_is_said_with_its_figures(whole):
    """Account B's second count (1 Jan 2027): on most first days of waiting the share also traded at other prices; it is the close at which nobody could sell."""
    said, (other, of) = sentences(whole), whole["J"]["dealt"]
    assert 0 < other < of == sum(whole["J"]["ord"]["wait"])
    assert f"on the first day of {other} of these {of} waits the share also traded at other prices" in said["lock-3"]
    assert "however much was dealt in before" in HTML and "only touched its limit is free" in HTML


def test_the_lead_of_the_last_years_is_the_days_own(whole):
    """"Nothing since July 2024" held until November 2026; the sentence follows the figures."""
    for since, words in ({"2022": 8.2, "2024-07": -.1}, "8.2 points a year since 2022 and nothing since July 2024"), \
                        ({"2022": 8.7, "2024-07": 1.5}, "8.7 points a year since 2022 and only 1.5 points a year since July 2024"), \
                        ({"2022": 7.0, "2024-07": -2.0}, "7.0 points a year since 2022 and 2.0 points a year behind since July 2024"):
        whole["J"]["since"] = since
        assert sentences(whole)["why-half"] == words
    assert "nothing since July 2024" not in HTML


def test_a_large_dividend_in_the_rules_prices_is_named():
    assert f"of {LARGE_DIVIDEND:.0%} of the price or more" in HTML


def test_what_the_750_made_comes_from_the_sunday_job(whole, weekly):
    weekly.write_text(json.dumps({"prices_to": "2026-12-31", "record_rule": {"years": [["2022", -8.1, 1.0], ["2024", 15.1, 15.8], ["2025", -27.8781, 6.0]], "four_years": [27.8, 60.6], "all_months": 61.4, "months": [["2021-11", 3.7, -2.9, 6.6]]}}), encoding="utf-8")
    said = sentences(whole)
    assert "the same ranking, but sold sooner, beat 61 of 100. See Portfolio." in said["luck-1"] and "not here yet" not in said["luck-1"]
    assert "2025 alone −27.9%" in said["deep"] and "750" not in said["years-1"]


def test_the_bars_of_the_lead_by_start_year_fit_their_picture():
    """A year begins with one start of twelve months: 30.6 points for 2026, above the 18 the picture was drawn for (1 Jan 2027)."""
    assert max(v for _, v in WHOLE["R"]["jan"]["by_start"]) > 18
    assert "Y=lin(Math.max(18,...B.map(b=>b[1]))," in SCRIPT


def test_no_two_functions_of_the_script_share_a_name():
    """The page loads it as a module, where the function of a block stays in its block. Read as an ordinary script the later of two with one
    name takes the place of the first: `result` was there twice, and the page stopped (1 January 2027)."""
    names = re.findall(r"\bfunction\*?\s+([A-Za-z_$][\w$]*)", SCRIPT)
    assert len(names) > 50 and not {n for n in names if names.count(n) > 1}
