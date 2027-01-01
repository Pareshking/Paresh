"""S401: the pages on other days than the evening of 31 December 2026 they were built on: the first days of January, a day with late prices, the evening
of a check, the day of the trades, a file that is missing, old or empty, and a list that almost nothing passes. As in test_s388_second_reader.py the
sentences are cut out of the pages' own scripts and run as they stand there."""
from __future__ import annotations

from tests.test_s388_page_faults_b import PICTURE, PLAIN, _steps
from tests.test_s388_second_reader import cut, said


# ── the first evenings of January 2027 ────────────────────────────────────────

def test_the_first_january_is_told_with_its_year_when_another_has_come():
    """On 4 January 2027 the page asked "What has it made since 1 January?" over the months of 2026."""
    piece = cut("portfolio", "const aged=", "\n") + "\nconst out=[" + ",".join("`" + cut("portfolio", a, b) + "`" for a, b in (
        ("What has it made since ", "</p>"), ("${MNY(M0[0][0])} counts", ", the day"))) + "," + cut("portfolio", "'0% is the highest close", "+' in the left") + "];"
    stub = "const YR4=s=>s.slice(0,4),MN=s=>MON[+s.slice(5,7)-1],MNY=s=>MN(s)+(YR4(s)===YR4(END)?'':' '+YR4(s)),M0=[['2026-01']],F={first:'2026-01-01'};"
    then, now = [[t.replace("\u00a0", " ") for t in g] for g in said(piece, [dict(END="2026-12-31"), dict(END="2027-01-04")], stub)]
    assert then == ["What has it made since 1 January?", "January counts from the close of 1 January", "0% is the highest close so far, counted from 1 January"]
    assert now == ["What has it made since 1 January 2026?", "January 2026 counts from the close of 1 January 2026", "0% is the highest close so far, counted from 1 January 2026"]


def test_whole_percent_are_rounded_not_cut_off():
    """The four years before made 27.7%: the first screen said 27%, the sentence further down 28%."""
    piece = cut("portfolio", "const two=", ",region=") + ";const B={four_years:[27.7,60.6]},IX='';const out=" + cut("portfolio", "two(B.four_years[0]", ":'<p class")
    assert [t in said(piece + ";", [{}], "const pc=(v,p=1)=>v==null?NA:sg(v,p),LI='',MKI='';")[0] for t in (">+28%<", ">+61%<")] == [True, True]


def test_the_new_rules_have_decided_once_their_first_check_is_past():
    piece = "const out=`" + cut("actions", "They ${NOW>=", " ${F.calendar.new_rules[0].slice") + "`;"
    stub = "const F={calendar:{new_rules:['2026-12-30','2026-12-31']}};"
    before, on, after = [t.replace("\u00a0", " ") for t in said(piece, [dict(NOW=d) for d in ("2026-12-29", "2026-12-30", "2027-01-04")], stub)]
    assert before == "They decide for the first time at the check of 30 December"
    assert on == after == "They decided for the first time at the check of 30 December"


def test_a_month_of_loss_is_not_called_usual_by_the_months_of_gain():
    piece = cut("dashboard", "const leaves=", "\n") + "\n" + cut("dashboard", "function steps(v,k,L){", "/* ---------- the 20 as beads") + \
        f";steps({{M:'January',Mo:'January'}},'total_market',L);const out=[T_.stepHead,T_.stepUsual{PLAIN}];"
    stub = PICTURE.replace("D={ages:{}}", "D={asked:{}}") + "const WAY={step_usual:{months:33,best_three_pct:97}},bestThree=()=>'about all of it',LATER='';"
    gain, loss, level = said(piece, [_steps(1.07, 0.68, 0.2, -0.1, -0.4), _steps(0.4, 0.2, 0.1, -0.5, -0.9), _steps(0.9, 0.2, 0.1, -0.3, -0.8)], stub)
    of = " the 33 past months since 2010 with a gain of 2% to 4%, the best three of 20 made about all of it"
    assert "gain" in gain[0] and "It is usual: in" + of in gain[1]
    assert "lost" in loss[0] and "Gains are like that too: in" + of in loss[1] and "usual" not in loss[1]
    assert "cancelled out" in level[0] and ". In" + of in level[1]


def test_nought_points_have_no_minus():
    piece = "const " + cut("market", "lead=v=>", "\n").rstrip().rstrip(";") + ";const out=[-.04,0,.04,-.06,1.23].map(lead);"
    assert said(piece, [{}])[0] == ["0.0", "0.0", "0.0", "\u22120.1", "+1.2"]


def test_a_picture_that_has_no_room_draws_no_bar_narrower_than_nought():
    """The bars of savings are drawn once before their column has its width."""
    piece = "let PIC;const Y=[['a quarter',25],['half',50],['all',100]].map(([t,p])=>({t,p,lost:p/2})),$=()=>0,frame=(b,o)=>{PIC=o},T=()=>'';" + \
        cut("dashboard", "frame($('#c-save')", "\n}\n") + "const out=PIC.draw(106,0).svg;"
    assert 'width="-' not in said(piece, [{}])[0]


# ── the night ─────────────────────────────────────────────────────────────────

def test_every_practice_portfolio_is_in_the_name_of_portfolios_figures():
    """Their files are written when the first month is recorded: five on 1 January 2027, three on 1 February. A file the page reads and does not
    name makes the night leave the whole page out (scripts/newlook_night.py), and the site makes it itself."""
    from src.engine.track_record import SHADOWS
    from src.newlook.figures import portfolio
    assert len(SHADOWS) >= 9 and {s.ledger_path.name for s in SHADOWS.values()} <= set(portfolio.FILES)
