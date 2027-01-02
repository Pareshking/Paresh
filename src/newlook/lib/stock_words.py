"""The stock page's sentences, each made by one rule for every share (S388; the list of the drawing's typed sentences: stock_sentences.md of 31
December 2026). What a sentence hangs on is counted in figures/stock.py; here it only gets its words, with the opposite, the tie and "we do not
have it" of each. Nothing here is typed for one company.

A share's name comes from outside and is made safe for HTML; every other word is ours.
"""
from __future__ import annotations

import re
from html import escape
from types import SimpleNamespace

import pandas as pd

from src.newlook.lib import past_prices, rule_numbers
from src.newlook.lib.company import COSTLY
from src.newlook.lib.shares import TELL
from src.ui.formats import ordinal as nth

RS, CR = "\u20b9", "\u00a0Cr"
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
NUMBERS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"]
IN = {"tm": "the paper portfolio", "n1000": "the Nifty 1000 paper portfolio", "small": "the paper portfolio of smaller companies", "n500": "the Nifty 500 paper portfolio"}        # the one a sentence begins with
ITS = {"tm": "The Total Market portfolio", "n1000": "The Nifty 1000 portfolio", "small": "The portfolio of smaller companies", "n500": "The Nifty 500 portfolio"}      # another one beside it
LEFT = {"tm": "in the Nifty Total Market", "n1000": "in the Nifty 1000", "small": "one of the smaller companies", "n500": "in the Nifty 500"}
OF = {"tm": "of all {n}", "n1000": "of the Nifty 1000", "small": "of all {n} smaller companies", "n500": "of the Nifty 500"}
# the exchange's own size indices in plain words, as on Actions
SIZE = {"Midcap 150": "Middle-sized (Midcap 150)", "Smallcap 250": "Small (Smallcap 250)", "Microcap 250": "Micro (Microcap 250)"}
# a sector's name before "company"; the others stand behind it: "the middle company of everyday goods"
BEFORE = {"Healthcare": "healthcare", "Finance": "financial", "Technology": "technology", "Telecom": "telecom", "Chemicals": "chemicals", "Power": "power",
          "Textiles": "textile", "Media": "media", "Property": "property", "Automobiles": "automobile", "Construction": "construction"}
OTHER = "Profit without other income (interest on deposits, one-off gains, less one-off costs)."
# why no year stands beside today's: figures/stock.py `compare`
CMP = {"parted": "a part of it left the company since", "loss": "it made a loss then", "shares": "over 10% new shares came since", "odd": "a one-off or an odd tax bends one of the two years",
       "quarter": "one quarter made most of a year\u2019s profit", "small": "its profit was too small then", "price": "it had no price then", "missing": "we do not have all of those quarters",
       "owners": "outside owners hold a part of it, and the results of then do not say how much was theirs",
       "anew": "the company has counted the year to last March anew since, the one before it not"}
NOT_YET = "Not here yet"
LARGE = 80              # a move larger than those of so many of 100 days is called a large one
FEW = 60                # fewer closes of a share that is older than they are say nothing of it: no change, no highest close
# the files we read give the owners' profit over all shares; the company's own figure counts the shares it had on average (Dixon: 67.44 for our 56.18); page.js says the same
OURS = "A share\u2019s profit as filed is our count, the owners\u2019 profit over all its shares; the company\u2019s own figure can be another."


# ── figures in words ──────────────────────────────────────────────────────────

def inr(n: float, digits: int = 0) -> str:
    """12,34,567.80, without a sign."""
    whole, _, rest = f"{abs(n):.{digits}f}".partition(".")
    head, tail = whole[:-3], whole[-3:]
    while head:
        head, tail = head[:-2], head[-2:] + "," + tail
    return tail + ("." + rest if rest else "")


def rup(v: float, digits: int = 0) -> str:
    return ("\u2212" if v < 0 else "") + RS + inr(v, digits)


def price(v: float) -> str:
    """A price as an order needs it, whole rupees without their paise."""
    return rup(v, 0 if v == int(v) else 2)


def entry(v: float) -> str:
    """What a holding was bought at: a price under \u20b91,000 with its paise."""
    return rup(v, 0 if v >= 1000 or v == int(v) else 2)


def line(v: float) -> str:
    return rup(v, 2 if v < 20 else 0)


def pc(v: float, digits: int = 0) -> str:
    return f"{abs(v):,.{digits}f}%"


def sg(v: float, digits: int = 0) -> str:
    r = round(v, digits)
    return ("+" if r > 0 else "\u2212" if r < 0 else "") + pc(v, digits)


def fine(v: float) -> str:
    return sg(v, 1 if abs(v) < 1 else 0)


def lakhs(v: float) -> str:
    """Crores from a lakh of them up as "1.22 lakh", else "98,000", the owner's way (PAGE_DESIGN 3a, rule 2); without a sign and without the "Cr"."""
    v = abs(v)
    return inr(v) if round(v) < 1e5 else f"{v / 1e5:.{1 if v >= 999_500 else 2}f}\u00a0lakh"


def crore(v: float) -> str:
    """Under ten lakh rupees it is said in lakh, as on the Dashboard: "0.0 Cr" would say nothing at all."""
    if 0 < v < .1:
        return f"{RS}{max(1, round(v * 100))}\u00a0lakh"
    return (rup(v, 1) if v < 10 else RS + lakhs(v)) + CR


def day(d, year: bool = False) -> str:
    d = pd.Timestamp(d)
    return f"{d.day} {MONTHS[d.month - 1]}" + (f" {d.year}" if year else "")


def month(d) -> str:
    d = pd.Timestamp(d)
    return f"{MONTHS[d.month - 1]} {d.year}"


def cap(s: str) -> str:
    return s[:1].upper() + s[1:]


def number(n: int) -> str:
    return NUMBERS[n] if 0 <= n < len(NUMBERS) else str(n)


def times(v: float) -> str:
    """How many times a year's profit; near one, and under it, with a decimal."""
    return "less than 0.1 times" if v < .05 else f"{v:.1f} times" if v < 1.5 else f"{round(v)} times"


def moved(v: float) -> str:
    return "was level" if abs(v) < .05 else ("rose " if v > 0 else "fell ") + pc(v, 1 if abs(v) < 1 else 0)


def beside(a: float, b: float, name: str) -> str:
    """Said after "it rose 8%": the verb again only where the direction differs."""
    same = a * b > 0 and abs(b) >= .05 and abs(a) >= .05
    return f"{name} " + (moved(b).split(" ", 1)[1] if same else moved(b))


def up_down(v: float, since: str = " in a year") -> str:
    return "Level with a year ago" if abs(v) <= .5 and since == " in a year" else ("Up " if v > 0 else "Down ") + pc(v) + since


def and_(a: list[str]) -> str:
    return " and ".join(x for x in (", ".join(a[:-1]), a[-1]) if x) if a else ""


def days(a: list[str]) -> str:
    """"30 and 31 December and 1 January", of days that follow one another."""
    by: dict[int, list] = {}
    for d in map(pd.Timestamp, a):
        by.setdefault(d.month, []).append(str(d.day))
    return and_([f"{and_(v)} {MONTHS[m - 1]}" for m, v in by.items()])


def kind_of_day(larger: int) -> str:
    return "a calm day" if larger < 20 else "nothing unusual" if larger < LARGE else "a large move" if larger < 97 else "a very large move"


def market_day(p: dict) -> str:
    """" The market fell 6.8%.", said after the share's own move on a day on which the market's was a large one by the same count (`kind_of_day`): on
    4 June 2024 it was a large or a very large one for 637 of 749 shares, and a reader took the market's day for one of his share."""
    m, larger = p.get("market") or (None, None)
    return "" if not m or larger < LARGE else f" The market {'rose' if m > 0 else 'fell'} {pc(m, 1)}."


def middle_of(sector: str | None, what: str) -> str:
    if not sector:
        return f"the middle {what} of its sector"
    return f"the middle {BEFORE[sector]} {what}" if sector in BEFORE else f"the middle {what} of {sector.lower()}"


def quarter(end) -> str:
    return {3: "January to March", 6: "April to June", 9: "July to September", 12: "October to December"}[pd.Timestamp(end).month]


# ── the page ──────────────────────────────────────────────────────────────────

def words(f: SimpleNamespace) -> tuple[dict, dict | None]:
    """(W, RULES) of one share. `f`: name, who, d (what is drawn), price, lists, sector, pay, earn, paid, check, fill, decided, day, quarter ... (figures/stock.py)."""
    n = escape(f.name, quote=False)
    w: dict = {"name": f.name, "full": f.full, "on": f.on, "inplan": f.decided and any(x.get("plan") == "buy" for x in f.lists), "lender": f.earn["lender"] if f.earn else False, "young": False, "fresh": f.new, "few": _few(f), "stuck": False, "sector": middle_of(f.sector, "share"),
               "sec1": f.sector.lower() if f.sector else None, "codes": f.codes, "notes": f.notes, "lasts": "", "back": "", "backhead": "", "divi": "", "small": "", "bank": None, "lend": "", "s3": "",
               "s8b": "", "h8b": "", "roc": "", "rochead": "", "rdhead": "", "cashhead": "", "lendhead": "", "t1": "", "band": "", "h2": "", "s2": "", "h6": "", "s6": ""}
    _price(w, f, n)
    w["intro"] = f"{w['intro']} No advice: shares can lose you money.".strip()
    rules = _rule(w, f, n)
    _place(w, f)
    _earns(w, f)
    _paid(w, f, n)
    _whose(w, f)
    _money(w, f)
    _owners(w, f)
    _sold(w, f)
    _ages(w, f)
    return w, rules


def came_over(whole_life: bool, p: dict) -> bool:
    """Whether a share whose line begins on its first day on the NSE was traded on another exchange before (EFC: since 2008, here since August 2025)."""
    ever = p.get("ever") or ""
    return bool(whole_life and ever[:1].isdigit() and ever[:7] < p["from"][:7])


def _few(f: SimpleNamespace) -> bool:
    """Whether all we have of a share with years behind it is a handful of closes."""
    p = f.price
    return p is not None and not f.whole_life and p["sessions"] < FEW and (p.get("ever") or "")[:7] == p["from"][:7]


def _price(w: dict, f: SimpleNamespace, n: str) -> None:       # noqa: C901, PLR0912 - one share's price, from the headline to the picture
    p, em = f.price, f'<em class="li">{n}</em>' if f.on else n
    kind = f.who["kind"]
    field = f" NSE files it under {escape(f.field)}." if f.field else ""
    was = f" Until {day(f.was[2], year=True)} its code was {escape(f.was[0])}" + (f" and its name {escape(f.was[1], quote=False)}" if f.was[1] else "") + "; its older prices and results are counted here." if f.was else ""
    then = getattr(f, "worth_on", None)
    worth = f" The whole company cost{'' if then else 's'} <b>{crore(f.d['cap'])}</b>{f' on {day(then)}' if then else ''}.".replace("</b>.", ".</b>") if f.d.get("cap") else ""
    if p is None:
        gone = kind == "gone"
        w["h1"] = f"{em}: <span>{'it is no longer listed on the NSE.' if gone else 'we have no price of it.'}</span>"
        w["intro"] = (field + was + (" It is listed on the NSE, but in none of our four groups of companies, and we read the prices of those." if not gone else "")).strip()
        w.update(k1="No price here", l1="We read the prices of our four groups of companies.", h1a="We have no price of it, so no picture stands here.", s1="", spanall="All", h3="")
        return
    ordinary = f" In the last year half of its days moved less than {p['ordinary']:.1f}%." if p["ordinary"] else ""
    today = p["last"] == f.day
    if today:
        m = p["move"]
        most = {"L": ", at its lowest allowed price", "H": ", at its highest allowed price"}.get((getattr(f, "at_limit", None) or {}).get("now"))
        say = "unchanged" if m is None or abs(m) < .05 else sg(m, 1) + (most or ("" if p["larger"] is None else f", {kind_of_day(p['larger'])} for it" + (f", larger than on {p['larger']} of 100 days of the last year" if p["larger"] >= LARGE else "")))
        w["h1"] = f"{em} closed at {price(p['close'])}. <span>{cap(say)}.{market_day(p)}</span>"
        if f.stuck:
            w["stuck"], v, u = True, f.stuck["traded"], f.stuck["usual"]
            w["h1"] = f"{em} is stuck at {price(p['close'])}. <span>{cap(say)}{' all day' if most else ', at one price all day'}.{market_day(p)}</span>"
            w["band"] = f"<b>Stuck at its lowest allowed price since {day(f.stuck['since'])}.</b>" + ("" if v is None else f" {crore(v)} changed hands on {day(f.day)}" + (f", against {crore(u)} on a usual day before." if u else "."))
    elif kind == "gone":
        w["h1"] = f"{em} is no longer listed on the NSE. <span>Its last price: {price(p['close'])}, on {day(p['last'], True)}.</span>"
    else:
        w["h1"] = f"We have no price of {em} for {day(f.day)}. <span>Its last: {price(p['close'])}, on {day(p['last'], pd.Timestamp(p['last']).year != pd.Timestamp(f.day).year)}.</span>"
        w["band"] = f"<b>No price on {day(f.day)}.</b> Every price, change and line here is of {day(p['last'])} or before."
        w["asof"] = short_day(p["last"])
    w["intro"] = (worth + ordinary + field + was).strip()
    # `ever`, as the Screener has it: None, the highest close ever is certain; "2008-01", our closes of it begin then; "step", it rests on our own measure
    # of an action after it; "day", our records do not agree on it
    ever, c = p.get("ever"), p["close"]
    doubt, step = ever == "day", ever == "step"
    ever = None if step else ever
    top, name = (p["hi"], "one-year high") if doubt and p.get("hi") else (p["top"], "highest close")
    life = f.whole_life and not ever
    came = came_over(f.whole_life, p)
    here = "since it came to the NSE" if came else "since it was listed"
    dn = (1 - c / top[0]) * 100
    high = dn < .05
    whole = f"Its {name}, {price(top[0])}, was "
    per = {r[0]: r for r in f.d["per"] if r[2] is not None}
    old = not doubt and p["first"] != p["from"] and pd.Timestamp(p["first"]) < pd.Timestamp(p["last"]) - pd.Timedelta(days=31)
    below = pc(dn, 1 if dn < 1 or dn > 99 else 0)
    begin = (f", before it came to the NSE in {month(p['from'])}" if pd.Timestamp(top[1]) < pd.Timestamp(p["from"]) else f"; we know its closes since {month(ever)}") if came else f"; our prices begin in {month(ever)}" if ever and not doubt else ""
    since_ = "" if doubt else " since it was listed" if life else f" since {month(ever)}" if ever else ""
    late = since_ if ever and not doubt and not life and pd.Timestamp(ever) > pd.Timestamp(f.day) - pd.DateOffset(years=5) else ""        # years are missing before it: the high may have been then (Automobile Corporation of Goa)
    if late:
        whole = f"Its {name}{late}, {price(top[0])}, was "
    best = name + (late or ("" if doubt or ever else " ever"))      # beside the one-year high of the Screener and the lists: this one is of all its years
    now_ = "Today\u2019s" if today else "Its last"
    unsure = " Its highest close ever is not certain, as our records do not agree on it." if doubt else \
        " Older prices are lowered by our own estimate for a part split off, new shares offered or a large payout since." if step and not high else ""
    # a part that left the company since: older closes are lowered by what the price fell that day, which is our measure of it and not the exchange's
    left = [pd.Timestamp(d) for d in getattr(f, "parted", None) or [] if pd.Timestamp(d) > pd.Timestamp(p["from"])]
    far, yearly = bool(left) and not high and left[-1] > pd.Timestamp(top[1]), bool(left) and 12 in per and left[-1] > pd.Timestamp(per[12][1])
    if far or yearly:
        unsure = (unsure if doubt else "") + f" A part of it became a company of its own in {month(left[-1])}. Older prices are lowered for that by our own estimate, so " + \
            ("neither the change of the year nor the distance from that high is" if far and yearly else "the change of the year is not" if yearly else "the distance from that high is not") + " exact."
    if 12 in per:
        y = per[12]
        w["k1"] = up_down(y[2])
        deep = y[2] > 0 and dn >= 30                            # both halves of it in the large letters: the fall alone would stand in small ones (Ratnaveer, Cupid)
        if deep:
            w["k1"] += f", {below} below its {'one-year high' if doubt else 'high' if late or ever else 'highest ever'}"
        # "it" would be the index named just before; and the year of a share that missed its days begins earlier than the one every other page tells
        whose, then = n if y[3] is not None else "It", pd.Timestamp(y[1])
        early = len(f.d["per"]) > 0 and (pd.Timestamp(p["last"]) - pd.DateOffset(years=1) - then).days > 1 and getattr(f, "missed", False)
        w["l1"] = (f"{f'Since {day(then, True)}, its nearest price of a year ago, the' if early else 'The'} Nifty Total Market {moved(y[3])}. " if y[3] is not None else "") + ("" if deep else (f"{whose} never closed higher{' in a year' if doubt else since_}.") if high else f"{whose} stands {below} below its {best}.")
        long_ago = old and not high and pd.Timestamp(p["first"]) < pd.Timestamp(f.day) - pd.DateOffset(years=3)
        w["l1"] = w["l1"].strip()
        w["h1a"] = ("At its highest since it was listed." if life else f"At its {name}{since_}.") if high else f"No higher now than in {month(p['first'])}; {number((pd.Timestamp(f.day) - pd.Timestamp(p['first'])).days // 365)} years of dividends are not counted." if long_ago else f"{below} below its {best}."
        w["s1"] = ("" if high else whole + (f"on {day(top[1], True)}" if pd.Timestamp(top[1]) > pd.Timestamp(f.day) - pd.DateOffset(years=1) else f"in {month(top[1])}") + begin + ". ") + \
            (f"It stands {below} under it." if long_ago else f"{now_} price was first reached in {month(p['first'])}." if old and not high else "")
        w["s1"] = (w["s1"].strip() + unsure).strip() if unsure else w["s1"]
        up, without = f.pay["year"][1:3] if f.pay else (None, None)
        if up is not None and without is not None and up - without >= 2:
            w["s1"] = w["s1"].strip() + f" With {rup(f.pay['year'][0], 0 if float(f.pay['year'][0]).is_integer() else 2)} of dividends the year is about {sg(up, 1)}."
            if up - without >= 10:          # the first answer alone would mislead by that much
                w["l1"] += f" With its dividends the year is about {sg(up, 1)}."
        w["h3"] = f"{up_down(y[2])}." + (f" The market {moved(y[3])}." if y[3] is not None else "")
    elif w["few"]:                  # a handful of closes of a share with years behind it: neither a change nor a highest close of its own can be told from them (Globe International Carriers, 31% under its close of February)
        k, at = p["sessions"], getattr(f, "traded_since", None)
        w["k1"] = f"We have {number(k)} close{'s' if k != 1 else ''} of it"
        w["l1"] = f"They begin on {day(p['from'], True)}. How it did before, and in a year, we cannot say."
        w["h1a"] = f"We have only its last {number(k)} closes." if k != 1 else "We have only its last close."
        w["s1"] = (f"The highest of them, {price(p['hi'][0] if p['hi'] else top[0])}, is of {day(p['hi'][1] if p['hi'] else top[1])}. " if k != 1 else "") + (f"It has been on the NSE since {month(at)}, so it may have stood much higher before." if at is not None else "It may have stood much higher before.")
        w["h3"] = ""
    else:
        since = here if f.whole_life else f"since {day(p['from'], True)}, the first price we have"
        ls = f.d["ch"]
        w["k1"] = ("Level" if abs(ls) < .5 else ("Up " if ls > 0 else "Down ") + pc(ls)) + (" " + since if f.whole_life else f" since {month(p['from'])}")
        w["l1"] = f"On {day(p['from'], True)}, at {price(f.d['c0'])}." + (f" The market: {fine(f.d['mk'])} in the same time." if f.d["mk"] is not None else "")
        w["h1a"] = w["k1"] + (f" in {month(p['from'])}." if f.whole_life else ".")
        w["s1"] = (f"At its {name}{'' if f.whole_life else since_}." if high else whole + f"on {day(top[1])}{begin if ever else ''}.") + unsure + (" " + late_average(rule_of(f)) if p["sessions"] < past_prices.DRAWN else "")
        m = f.d["per"][-1] if f.d["per"] else None
        w["h3"] = "" if m is None or m[2] is None else f"In {'a month' if m[0] == 1 else number(m[0]) + ' months'} it {moved(m[2])}" + (f", {beside(m[2], m[3], 'the market')}." if m[3] is not None else ".")
        w["s3"] = "The longer periods begin once it has traded so long." if m is not None and f.whole_life else ""
    w["s1"] = w["s1"].strip()
    w["spanall"] = "All we have" if came else "Since listing" if f.whole_life else "All we have" if p["sessions"] < 700 else "All"
    # 20 to 30% below the high of a year: what became of such shares
    fell, back = (1 - c / p["hi"][0]) * 100 if p["hi"] else 0, f.studies.get("back")
    if 20 <= fell < 30 and back and None not in back and kind != "gone":          # what is not listed any more has no year before it (Hindware)
        a, b, three = (round(v) for v in back)
        w["backhead"] = f"{a} in 100 were back within a year; of all shares, {b} rose as much."
        w["back"] = f"Of Nifty 500 shares 20 to 30% below their one-year high, {a} in 100 were back at it within a year and {three} within three." + \
            (" That is no gain of the fall:" if a <= b else "") + f" of all shares, {b} in 100 rose as much within the year. Month ends since January {f.studies['since']}. {n} stands {pc(fell)} below."
        w["back"] = w["back"].replace("three. of all", "three. Of all") + _leaves(f, per)


def _leaves(f: SimpleNamespace, per: dict) -> str:
    """The change of a year in two and four weeks if the price stood still: what leaves the count."""
    if 12 not in per or not f.stands:
        return ""
    now, (d1, a), (d2, b) = per[12][2], *f.stands
    if abs(b - now) < 5:
        return ""
    less = abs(b) < abs(now)
    turns = round(now) * round(a) <= 0 or round(now) * round(b) <= 0 or (round(abs(a)) > round(abs(now)) if less else round(abs(a)) < round(abs(now)))          # first the one way, then the other (Concord Biotech), or from a gain to a loss (Hindalco)
    return f" <b>The {sg(now)} {'changes' if turns else 'shrinks' if less else 'grows'} even at the same price:</b> to {sg(a)} by {day(d1)} and {sg(b)} by {day(d2)}, because its own moves of a year ago leave the count."


def short_day(d) -> str:
    d = pd.Timestamp(d)
    return f'{d:%a} {d.day} {MONTHS[d.month - 1][:3]}<span class="wide"> {d.year}</span>'


# ── the rule ──────────────────────────────────────────────────────────────────

def _since(x: dict, day_: str) -> str:
    return day(x["since"], pd.Timestamp(x["since"]).year != pd.Timestamp(day_).year)


def _held(x: dict, day_: str) -> str:
    """Which portfolio it is in, since when, its price then and what has come of it; on the evening of its purchase, that it was bought. The period is named by
    its date alone (S453: a share bought before October 2026 said too that the month "was worked out afterwards"; that stands once, on Portfolio and in the Guide)."""
    price_, gain = x.get("bought") or (None, None)
    if x["since"] == day_:
        return f"<b>Bought for {IN[x['k']]} at the close of {day(day_)}</b>" + (f", at {entry(price_)}. " if price_ is not None else ". ")
    if price_ is None:
        return f"<b>In {IN[x['k']]} since {_since(x, day_)}.</b> "
    return f"<b>In {IN[x['k']]} since {_since(x, day_)}:</b> bought at {entry(price_)}" + ("" if gain is None else ", now level" if round(gain) == 0 else f", now <b>{sg(gain)}.</b> ") + \
        (". " if gain is None or round(gain) == 0 else "")


def rule_of(f: SimpleNamespace) -> dict:
    return getattr(f, "rn", None) or rule_numbers.rule_figures(pd.Timestamp(f.day))


def late_average(R: dict) -> str:
    """Said wherever the long average of a share is not drawn yet, in the same words: the rule reads it earlier than the picture shows it (S448)."""
    return f"The {R['keep']}-day average is drawn from the {nth(past_prices.DRAWN)} trading day on; the rule counts with it from the {nth(R['first'])}."


def average_line(r: dict, c: float, R: dict) -> tuple[int, str]:
    """Which of the two averages a share of the portfolio is sold below, and the rule's one exception in words, only where it holds: below the long average,
    above the short one, it is kept (S438)."""
    short = bool(r["e50"] and r["e200"] and r["e50"] < r["e200"])
    return R["buy"] if short else R["keep"], f", which keeps it while it is below its {R['keep']}-day one" if short and r["e50"] <= c < r["e200"] else ""


def _too(x: dict, day_: str, one: dict) -> str:
    """What another portfolio does with a share the first one holds."""
    if x["since"] != day_:
        return f" {ITS[x['k']]} holds it too"
    return f" {ITS[x['k']]} " + ("bought it too, at the same close" if one["since"] == day_ else f"bought it at the close of {day(day_)}")


def _unsure(f: SimpleNamespace, one: dict) -> list[str]:
    """The portfolios whose shares are not known just now and which may hold this one: of a share of the Nifty Total Market, that of the Nifty 1000 and that of the
    Nifty 500. The page said "Not in the paper portfolio" of a share the Nifty 500 held, when that list could not be read (S446)."""
    if all(x["k"] != "tm" for x in f.lists):
        return []
    read = {x["k"]: x["known"] for x in f.lists}
    return [k for k in ("n1000", "n500") if k != one["k"] and not read.get(k, k not in getattr(f, "amiss", ()))]


def in_short(why: str) -> str:
    """The record's reason for a sale below the averages by the one that decides (S438), as on Portfolio."""
    return re.sub(r"both its averages, of (\d+) and \d+ days|its (\d+)-day average and not above its \d+-day one", lambda m: f"its {m[1] or m[2]}-day average", why)


def _sold_now(sold: list[dict], day_: str, held: bool = False) -> str:
    """That a portfolio sold it at this very close, and by which of its three rules, or because it had left the list. `why`: record.because's words;
    `held`: another portfolio holds it, and that was said first."""
    out, before = "", None
    for x in sold:
        why = f"it is no longer {LEFT[x['k']]}" if x["why"].startswith("left ") else f"at the check it was {in_short(x['why'])}"
        out += f"<b>Sold from {IN[x['k']]} at the close of {day(day_)}:</b> {why}. " if not out and not held else \
            f"{ITS[x['k']]} sold it{' too' if out else f' at the close of {day(day_)}'}{', for the same reason' if why == before else ': ' + why}. "
        before = why
    return out


def _goes(x: dict, f: SimpleNamespace) -> str:
    """When a share is sold that is not on the list of its portfolio any more."""
    return f"it is sold at the close of {day(f.fill)}" if x["plan"] == "sell" else f"it is sold at the next check, on {day(f.check)}"


def _mute(f: SimpleNamespace) -> bool:
    """A listed share without a close of the day: it has no place that day, whatever its last price says, and on a check day it is sold for that."""
    return f.price["last"] != f.day and f.who["kind"] != "gone"


def _rule(w: dict, f: SimpleNamespace, n: str) -> dict | None:       # noqa: C901, PLR0912, PLR0915 - one line on the page, each branch a state of the share
    p, check, sold = f.price, day(f.check), _sold_now(f.sold, f.day)
    at_next = f"it is sold at the close of {day(f.fill)}" if any(x["plan"] == "sell" for x in [*f.lists, *f.left]) else "it is sold at the next check" if f.left else "if it still is at the next check, it is sold"
    w["goes"], w["offlist"] = at_next, bool(f.left) and not any(x["held"] for x in f.lists)
    if not f.lists and f.left:
        x = f.left[0]
        w["rule"] = _held(x, f.day) + f"It is no longer {LEFT[x['k']]}, so {_goes(x, f)}."
        w["norules"] = f"The rules look only at our four groups of companies. It is no longer {LEFT[x['k']]}, so {_goes(x, f)}."
        w["rulehead"] = "One: it is no longer in its index, so it is sold."
        return None
    if not f.lists and f.unread and f.who["kind"] != "gone":
        w["rule"] = f"<b>Whether a paper portfolio holds it is not known just now:</b> {number(len(f.unread))} of our four could not be read, and {n} may be in {'it' if len(f.unread) == 1 else 'one of them'}."
        w["norules"] = "The portfolio it may be in could not be read just now, so its rules are not shown."
        w["rulehead"] = "Not known just now."
        return None
    if not f.lists and f.young:
        w["rule"] = f"<b>Not in the paper portfolio, and it cannot be bought yet:</b> {_young(f.young)}"
        w["norules"], w["rulehead"] = "The rules look only at shares with a place; it has none yet.", "None looks at it yet."
        return None
    if not f.lists:
        w["rule"] = (sold + "It cannot be bought again:" if sold else "<b>Not in the paper portfolio, and it cannot be bought:</b>") + (" it is no longer traded on the NSE." if f.who["kind"] == "gone" else f" {n} is in none of our four groups of companies.")
        w["norules"], w["rulehead"] = "The rules look only at our four groups of companies; it is in none.", "None looks at it."
        return None
    one = next((x for x in f.lists if x["held"]), f.lists[0])
    r, c, R = one["at"], p["close"], rule_of(f)
    lost = [ITS[k].replace("The ", "the ", 1) for k in _unsure(f, one)]
    its = "the paper portfolio of the Total Market" if lost and one["k"] == "tm" else IN[one["k"]]
    ave, keeps = average_line(r, c, R)
    lines = sorted([("high", r["high"]), ("averages", r["averages"])], key=lambda x: -(x[1] or 0))
    lines = [(k, v) for k, v in lines if v]
    too_new = p["sessions"] < R["minhigh"]
    at_check = f.decided and one["plan"]
    if one["held"]:
        head = _held(one, f.day)
        crossed = [v for k, v in lines if c < v]
        if at_check == "sell":
            tail = f"{'It had no close on ' + day(f.day) + ', the day of the check,' if _mute(f) else 'It did not pass the check of ' + day(f.day)} and is sold at the close of {day(f.fill)}."
        elif crossed and not f.decided:
            tail = f"At {price(c)} it is below its selling limit of <b>{line(crossed[0])}.</b> If it still is at the next check, on {check}, it is sold."
        else:
            # below the nearer of the two selling prices it is below one of them: that one alone is said here, both stand in the fold "The rules for it" (S453)
            place = f"it is {nth(one['among'])} now" if one["among"] else f"it has no place now, as we have no price of {day(f.day)}. A share without a close on the day of the check is sold" if _mute(f) else "it is not among the shares counted now"
            stays, near, sells = "It stayed at the check of " + day(f.day) + ". " if f.decided else "", f"below <b>{line(lines[0][1])}</b>" if lines else "", ranked(one) > one["buffer"]
            tail = stays + (f"It is sold if it is {near} at the next check, on {check}, or past {nth(one['buffer'])} place; {place}." if near and sells else
                            f"It is sold if it is past {nth(one['buffer'])} place at the next check, on {check}; {place}." if sells else
                            (f"It is sold if it is {near} at the next check, on {check}. " if near else "") + f"Past {nth(one['buffer'])} place it is sold too, but only {ranked(one)} shares are counted now, so that limit sells none; {place}.")
        more = [x for x in f.lists if x["held"] and x is not one]
        w["rule"] = head + tail + "".join(f"{_too(x, f.day, one)}{', and sells it' + (' too' if at_check == 'sell' else f' at the close of {day(f.fill)}') if f.decided and x['plan'] == 'sell' else ''}." for x in more) + \
            "".join(f" {ITS[x['k']]} holds it too; it is no longer {LEFT[x['k']]}, so {_goes(x, f)}." for x in f.left) + (" " + _sold_now(f.sold, f.day, True)).rstrip()
    elif f.left:
        x = f.left[0]
        w["rule"] = _held(x, f.day) + f"It is no longer {LEFT[x['k']]}, so {_goes(x, f)}. {ITS[one['k']]} does not hold it" + \
            (f" and buys it at the close of {day(f.fill)}." if at_check == "buy" else ".")
    elif too_new:
        w["rule"] = sold + f"<b>{'It' if sold else f'Not in {its}, and it'} cannot be bought yet:</b> that takes a one-year high of at least {R['minhigh']} trading days, and this share has {p['sessions']}. The first check it can pass is at the end of {month(f.first_check)}."
    else:
        fails = f.fails
        l5, l20 = f"<b>{line(r['e50'])}</b>" if r["e50"] else "not known yet", f"<b>{line(r['high'])}</b>" if r["high"] else "not known yet"
        if at_check == "buy":
            tail = f"At the check of {day(f.day)} {n} was among the best that pass: it is bought at the close of {day(f.fill)}."
        elif len(fails) == 2:
            tail = f"{n} fails both: its average is {l5}, {R['high']}% under its high is {l20}; it closed at {price(c)}."
        elif "high" in fails:
            tail = f"For {n} that high sets a line of {l20}; it closed at {price(c)}."
        elif fails:
            tail = f"For {n} the average is {l5}; it closed at {price(c)}."
        else:
            tail = f"{n} passes and is {nth(one['among'])} of the {ranked(one)} shares counted; the next check is on {check}." if one["among"] else f"The next check is on {check}."
        if not sold:
            sold = f"<b>Not in {its}{' yet' if at_check == 'buy' else ''}.</b> " if one["known"] else f"<b>{cap(IN[one['k']])} could not be read just now,</b> so whether it holds this share is not known. "
        elif one["known"] and all(x["k"] != one["k"] for x in f.sold):
            sold += f"{ITS[one['k']]} does not hold it. "
        w["rule"] = sold + f"Free places go to the strongest shares above their {R['buy']}-day average and within {R['high']}% of their one-year high, at most {R['n'] * R['sector'] // 100} of the {R['n']} in one sector. " + tail
    if lost:
        w["rule"] = w["rule"].rstrip() + f" Whether {' or '.join(lost)} holds it{' too' if one['held'] or f.left else ''} is not known just now: {'it' if len(lost) == 1 else 'they'} could not be read."
    away = lambda v: f"{pc((c / v - 1) * 100, 1 if abs(c / v - 1) < .01 else 0)} {'above' if c > v else 'below'}"  # noqa: E731
    sell = None
    if one["held"]:
        rows = {"high": [f"Over {R['high']}% under its one-year high", lambda v: f"{pc((1 - v / c) * 100)} below the close" if c >= v else f"crossed: the close is {pc((1 - c / v * .8) * 100)} under the high"],
                "averages": [f"Below its {ave}-day average{keeps}", lambda v: f"{pc((1 - v / c) * 100)} below the close" if c >= v else "crossed: the close is below it"]}
        sell = [[rows[k][0], line(v), rows[k][1](v)] for k, v in lines]
        sell.append([f"Past {nth(one['buffer'])} of those the rule counts", nth(one["buffer"]), (f"no place: no price of {day(f.day)}" if _mute(f) else "not among them now") if not one["among"] else f"{nth(one['among'])} of only {ranked(one)}: it sells none now" if ranked(one) <= one["buffer"] else f"{nth(one['among'])}, {one['buffer'] - one['among']} places away" if one["among"] <= one["buffer"] else f"crossed: it is {nth(one['among'])}"])
    elif f.left:
        sell = [[f"No longer {LEFT[f.left[0]['k']]}", "\u2013", _goes(f.left[0], f)]]
    dh = (1 - c / (r["high"] / .8)) * 100 if r["high"] else None
    buy = [[f"Above its {R['buy']}-day average", line(r["e50"]) if r["e50"] else "\u2013", "it has too few trading days" if not r["e50"] else ("passes, " if "average" not in f.fails else "fails, ") + away(r["e50"])],
           [f"Within {R['high']}% of its one-year high", "\u2013", f"needs {R['minhigh']} trading days, it has {p['sessions']}"] if dh is None or too_new else
           [f"Within {R['high']}% of its one-year high", line(r["high"]), f"fails: it must rise {pc((r['high'] / c - 1) * 100, 1)}" if "high" in f.fails else "passes, at its high" if dh < .5 else f"passes, {pc(dh)} under it"]]
    if not one["held"] and not f.left:
        w["nobook"] = "It was sold at this close, so none of the three selling limits counts for it any more." if f.sold else "It is not held, so none of the three selling limits counts for it." if one["known"] and not lost else "The shares the rule holds could not be read just now, so its three selling limits are not shown."
    return {"sell": sell, "buy": buy, "next": check, "pass": one["pass"], "of": one["of"], "small": one["k"] == "small"}


def after_results(rd: list, ordinary: float | None, hours: bool) -> tuple[str, str]:
    """(the line of the closed fold, the sentence in it) of "What did the price do after each result?". `rd`: figures/stock.told_of; `hours`: the
    file with the hours is here."""
    if not hours:
        return f"{NOT_YET}.", "It needs the hour each result became known. The file with those hours is not here, so we cannot say which trading day answered it."
    if not rd:
        return "We do not have it.", "We found no announcement of its results with an hour, or no price for the trading day after it."
    n, moves = len(rd), sorted(abs(r[3]) for r in rd)
    up = sum(r[3] > 0 for r in rd)
    if n < 3:
        return f"{cap(number(n))} result{'s' if n != 1 else ''} so far.", f"Each bar is the trading day that could answer a result: the same day when it came before 15:30, else the next one. {cap(number(n))} say{'s' if n == 1 else ''} nothing of a habit."
    middle = moves[n // 2] if n % 2 else (moves[n // 2 - 1] + moves[n // 2]) / 2
    rose = "Each time the price rose." if up == n else "The price never rose." if not up else f"The price rose {number(up)} time{'s' if up != 1 else ''} in {number(n)}."
    return (f"The middle move is {pc(middle, 1)}" + (f", on an ordinary day {pc(ordinary, 1)}." if ordinary else "."),
            f"Each bar is the trading day that could answer a result: the same day when it came before 15:30, else the next one. {rose} {cap(number(n))} results are few, and other news came on those days too.")


def _next_result(told, due, today, asked=None) -> str:
    """When the next result comes: the day the company named, the last day the rules leave it, or that this day has passed. `due` is None where the rules
    named a day before the company was listed; `asked` is the day of a calendar of meetings that is not of these days, "" where there is none: then nobody knows what was announced."""
    if not told and due is not None and asked == "" and pd.Timestamp(due) >= pd.Timestamp(today):
        return f"by {day(due)}; the day is not here yet"
    return f"{day(told)}, announced" if told else "we do not have its day" if due is None else f"by {day(due)}; not announced{f' by {day(asked)}' if asked else ''}" if pd.Timestamp(due) >= pd.Timestamp(today) else f"was due by {day(due)}; we do not have it"


def _sum(v: float) -> str:
    return ("a profit of " if v >= 0 else "a loss of ") + crore(abs(v))


def _as_filed(x: dict) -> str:
    """The profit of its newest quarter in its own filings, and that of a year before."""
    now, was = x["net"], x["net0"]
    return f"{quarter(x['e'])} {x['e'][:4]}: {_sum(now)}" + ("" if was is None else f" after {crore(was) if min(now, was) >= 0 else 'one of ' + crore(-was) if max(now, was) < 0 else _sum(was)} a year before{', of ' + x['then'] + ' then' if x.get('then') else ''}") + "."


def _on_sales(x: dict, group: bool) -> str:
    return f"As filed{'' if x['group'] or not group else ', for the company alone'}, on sales of {crore(x['sales'])}" + (f" after {crore(x['sales0'])}." if x["sales0"] else ".")


def _when(w: dict, f: SimpleNamespace, rep: str | None) -> None:
    """The days of its results: the last ones, the next, and what else is announced."""
    if rep:
        days = (pd.Timestamp(f.day) - pd.Timestamp(rep)).days
        w["when"].append(["Reported", f"{day(rep)}, the day of these prices" if days == 0 else f"{day(rep, rep[:4] != f.day[:4])}, {days} day{'s' if days != 1 else ''} ago"])
    else:
        w["when"].append(["Reported", "we do not have the day"])
    if f.later:         # it has reported since; the hole is in our file, not with the company
        w["when"][0][1] = f"{day(f.later[1], f.later[1][:4] != f.day[:4])}, the quarter to {month(f.later[0])}; " + ("of its figures we have profit and sales alone" if getattr(f, "filed", None) else "we do not have its figures")
    if f.who["kind"] != "gone":
        w["when"].append(["Next result", _next_result(f.next_result, f.due, f.day, getattr(f, "asked", None))])
    for at, what in f.ahead:
        if what != "results":           # the results stand in the line above
            w["when"].append([cap(what) + (" a share" if RS in what else ""), day(at) + (", for those who own it before" if "dividend" in what else "")])


def _no_quarters(w: dict, f: SimpleNamespace) -> None:
    """Of a company without one quarter here: its yearly accounts may be, and being on a list of ours does not mean that we have its quarters. Its newest
    quarter may stand in its own filing all the same."""
    y, on, x = f.d["y"], f.lists or f.young, getattr(f, "filed", None)
    if f.later or f.next_result:
        _when(w, f, None)
    w.update(k2="No results here", l2="We have none of it yet." if on else "We do not have any of it." if f.unread else "We read the results of our four groups of companies.",
             h6="We have no results of it.", s6="Sales, profit and what stays of each \u20b9100 stand here once we read them.", res="We do not have it", agwhat="Nothing: we have no results of it")
    if y:
        w.update(k2="No quarters here", l2="We have its yearly accounts, not its quarters.", h6="We have its years, not its quarters.", s6="What stays of each \u20b9100 it sells stands here once we have its last four quarters.",
                 res=f"Years to {y[-1]['e']}; we do not have its quarters", agwhat="Its yearly accounts, of " + ("the whole group." if f.d["group"] else "the company alone."))
        last, was = y[-1], y[-2].get("net") if len(y) > 1 and int(y[-1]["e"][4:]) - int(y[-2]["e"][4:]) == 1 else None
        if last.get("net") is not None:         # its years are here: they answer, and stand as a picture under it (page.js, pairs)
            made = lambda v: f"{'a loss of ' if v < 0 else ''}{crore(abs(v))}"  # noqa: E731
            w.update(k2=f"{'A loss' if last['net'] < 0 else 'A profit'} of {crore(abs(last['net']))} in its last year",
                     l2=f"To {month(pd.Timestamp('1 ' + last['e']))}" + (f", after {made(was)} the year before" if was is not None else "") + ". We have its years, not its quarters.")
    if x:
        w.update(k2=f"{'A profit of' if x['net'] >= 0 else 'A loss of'} {crore(abs(x['net']))} in the last quarter", l2=_as_filed(x) + (" We have its years, not its other quarters." if y else ""), h6=_as_filed(x),
                 s6=_on_sales(x, f.d["group"]) + f" Its other quarters are not counted here, so what stays of each {RS}100 it sells and its price to profit are missing.",
                 res=f"Quarter to {day(x['e'], True)}, reported {day(x['at'], True)}, as filed: profit and sales alone")


def _young(y: list) -> str:
    """[the list, the closes so far, the day it gets a place where that is known]: a member of a list too young to be ranked in it."""
    from src.engine.momentum import MIN_OBSERVATIONS
    k, n, on = y
    have = f"has {n} close{'' if n == 1 else 's'}; a place needs {MIN_OBSERVATIONS}" + (f", on {day(on, True)}" if on else "") if n else "we have no price of it yet"
    return f"it is {LEFT[k]}, but {have}."


def ranked(x: dict) -> int:
    """How many shares the rule counts in the order its line at the 90th place belongs to: those that pass both filters, and those of the portfolio that are
    past no other selling limit (exit_watch.qualified_ranks). The Screener's first column counts all of them instead (S448: "38th" here, "36th" there)."""
    return x.get("ranked") or max(x["pass"], x["among"] or 0)


def _counted_since(begun: list | None, first: str) -> str:
    """Since when the smaller companies' weeks count this share: its own beginning where it came later than the list (stock_past.since)."""
    how, day_ = begun or ["", first]
    return {"joined": " It is in this group only since ", "young": " It has enough prices for a place only since "}.get(how, " We have this group only since ") + f"{MONTHS[pd.Timestamp(day_).month - 1]}."


def _place(w: dict, f: SimpleNamespace) -> None:
    if not f.lists and f.unread and f.who["kind"] != "gone":
        w["h5"], w["s5"] = "Its place is not known just now.", "The group of companies it may be in could not be read. Its price here is its own."
        w["notranked"], w["madehead"] = "The group of companies it may be in could not be read just now.", "Not known just now."
        return
    if not f.lists and f.young:
        w["h5"], w["s5"] = "It has no place yet: it is too young for one.", cap(_young(f.young))
        w["notranked"], w["madehead"] = f"It has no score and no rank yet: {_young(f.young)}", "Not ranked yet."
        return
    if not f.lists:
        out = " We rank only the companies of our four groups, so it has no score and no rank." + (f" Its price {'and its results here are' if f.d['q'] else 'here is'} its own." if f.price else "")
        w["h5"], w["s5"] = "It has no place: it is in none of our four groups of companies.", out.strip()
        w["notranked"], w["madehead"] = "It is in none of our four groups of companies, so it has no score and no rank.", "Not ranked."
        return
    one, sec, k = f.lists[0], f.d["sec"], f.lists[0]["k"]
    in_sec = f"{nth(sec[2])} of {sec[1]} in {f.sector.lower()}, where {'none passes' if not sec[3] else '1 passes' if sec[3] == 1 else str(sec[3]) + ' pass'}" if f.sector else "we do not have its sector"
    by_all = f"{nth(one['place'])} {OF[k].format(n=format(one['of'], ','))}"
    week = f.d["week"]
    if one["among"]:
        out = sum(1 for r in week if r[1] is None or r[1] > one["buffer"])
        w["h5"] = f"{nth(one['among'])} of the {ranked(one)} shares the rule counts." if ranked(one) > 1 else "The only share the rule counts."
        more, all_ = ranked(one) - one["pass"], f"among all {one['of']:,} it is {nth(one['place'])}"
        w["s5"] = f"It counts the {one['pass']} that pass both filters" + (f", and {number(more)} more that the portfolio holds" + (": this share is one of them." if f.fails and more > 1 else ": this share." if f.fails else ".") if more > 0 else ".") + \
            (f" The selling limit at {nth(one['buffer'])} is a place among these; {all_}." if ranked(one) > one["buffer"] else f" The selling limit at {nth(one['buffer'])} is a place among these, so it sells none now; {all_}.") + f" {cap(in_sec)}." + (f" In {'all' if out == len(week) else f'{out} of'} {len(week)} weeks it stood past {nth(one['buffer'])} place or did not pass." if out and len(week) > 1 else f" In none of {len(week)} weeks did it stand past {nth(one['buffer'])} place." if len(week) > 1 else "")
        holds = next((x for x in f.lists if x["held"]), None)
        if holds and holds is not one and holds["among"] and k != "small":       # two places stood on one page, and no word said whose: 61st here, 49th in the table of the selling limits
            w["h5"] = w["h5"].replace(" the rule counts.", f" the rule counts {LEFT[k]}.")
            w["s5"] += f" <b>{ITS[holds['k']]} holds it:</b> there it is {nth(holds['among'])} of {ranked(holds)}, and its selling limit is a place among those."
        if f.still and k != "small":
            w["lasts"] = f"<b>How long a place lasts:</b> of the 100 best, {f.still[0]} are still there a month later, {f.still[1]} a year later."
        return
    if f.price["sessions"] < rule_of(f)["minhigh"]:
        w["h5"] = "It has a place, but cannot pass yet." if one["place"] else "It has no place yet."
        w["s5"] = (f"{by_all} by the score of the {number(len(f.d['per']))} period{'s' if len(f.d['per']) != 1 else ''} it has; {in_sec}. " if one["place"] else "") + f"To pass, a share needs a one-year high of at least {rule_of(f)['minhigh']} trading days; it has {f.price['sessions']}."
        return
    last = next((r for r in reversed(week) if r[1] is not None), None)
    ago = None if last is None else round((pd.Timestamp(f.day) - pd.Timestamp(last[0])).days / 7)
    if last is not None and ago <= 8:
        since = f"{nth(last[1])} {'a week' if ago <= 1 else number(ago) + ' weeks'} ago, "
        w["h5"] = since + (f"now without a place: we have no price of {day(f.day)}." if _mute(f) else "now past its selling limit." if one["held"] else "now not among those that pass.")
        w["s5"] = ("At its last price it passed both filters." if not f.fails else "At its last price it did not pass both filters.") if _mute(f) else "Those are the smaller companies that pass both filters." if k == "small" else "It does not pass both filters now."
    else:
        w["h5"] = f"It has no place: we have no price of {day(f.day)}." if _mute(f) else "The rule does not count it: it is past its selling limit." if one["held"] else "The rule does not count it: it does not pass both filters."
        w["s5"] = f"On none of {len(week)} weekly closes did it pass both, so there is no place to draw." if last is None and len(week) > 1 else f"It last passed both in {month(last[0])}." if last is not None else ""
    w["lasts"] = f"<b>{by_all}</b> by the same score; {in_sec}." + (_counted_since(f.d.get("begun"), week[0][0]) if k == "small" and week else "")


# ── its results ───────────────────────────────────────────────────────────────

def line_by_line(q: list[dict], lender: bool) -> str:
    """For which quarters its own filings are counted line by line (S398); nothing of a lender, or once it is all of them."""
    since = [r for r in q if r["e"] >= "2025-03-31"]
    n = sum(bool(r.get("told")) for r in since)
    if lender or n == len(since):
        return ""
    return f" Line by line from its own filings: {n or 'none'} of its {len(since)} quarter{'s' if len(since) != 1 else ''} since January 2025; in the others, one-off gains and costs and the profit of part-owned companies count as other income and are left out with it."


def _earns(w: dict, f: SimpleNamespace) -> None:
    q, d = f.d["q"], f.d
    w["when"] = []
    if not q:
        _no_quarters(w, f)
        return
    b, a = q[-1], next((r for r in q if r["e"] == str(int(q[-1]["e"][:4]) - 1) + q[-1]["e"][4:]), None)
    end = b["e"]
    ttm, its = month(end), quarter(end) + (f" {end[:4]}" if f.later else "")
    h = f.hundred
    if w["lender"]:
        g = None if a is None or not a["eps"] or not b["eps"] or a["eps"] <= 0 else (b["eps"] / a["eps"] - 1) * 100
        said = "from a loss" if a and a["eps"] is not None and a["eps"] <= 0 < (b["eps"] or 0) else "about the same" if g is not None and abs(g) < 2 else "a loss" if (b["eps"] or 0) <= 0 else None
        w["k2"] = (cap(said) if said else f"{pc(g)} {'more' if g > 0 else 'less'}") + (" for each share" if said != "a loss" else " in the last quarter") if g is not None or said else f"{price(b['eps'])} for each share" if b["eps"] else "Not comparable"
        w["l2"] = its + (" against a year before" if a else "") + f", as filed: {price(b['eps']) if b['eps'] is not None else 'not known'}" + (f" after {'' if a['eps'] >= 0 else chr(0x2212)}{inr(a['eps'], 2)}." if a and a["eps"] is not None else ".")
        w["h6"] = f"{its}: profit for each share " + ("up " + pc(g) if g is not None and g >= 2 and not said else "down " + pc(g) if g is not None and g <= -2 and not said else said or f"{price(b['eps'])}" if b["eps"] is not None else "is not known") + "."
        w["s6"] = ("On a year before, as filed. " if a else "As filed. ") + "Other income is part of a lender\u2019s business, so it stays in. " + OURS
    elif h:
        keep = h[0][3]
        w["k2"] = f"Loses {RS}{round(-keep)} on each {RS}100 it sells" if keep <= -.5 else f"Loses less than {RS}1 on each {RS}100 it sells" if keep < 0 else f"Keeps less than {RS}1 of each {RS}100 it sells" if keep < .5 else f"Keeps {RS}{round(keep)} of each {RS}100 it sells"
        w["h2"] = f"In a year its business {'loses' if keep < 0 else 'keeps'} {RS + str(round(abs(keep))) if abs(keep) >= .5 else 'less than ' + RS + '1'} {'on' if keep < 0 else 'of'} each {RS}100 it sells."
        if keep >= .5 and h[0][0] >= 100:       # its running costs alone are more than its sales (Reliance Infrastructure)
            w["k2"] = "A profit, but not from its sales"
            w["h2"] = f"In a year it keeps {RS}{round(keep)} of each {RS}100 it sells, but not from what it sells: its running costs alone took {RS}{round(h[0][0])}."
        w["s2"] = f"After all costs and tax, twelve months to {ttm}." + (f" The middle one of the {f.main}, lenders left out, keeps {RS}{f.keeps}." if f.keeps is not None else "")
        odd = sum(r["asfiled"] == "tax" and not r.get("odd") for r in q[-4:])
        if odd:         # what the one profit rule did with them (profits.py)
            filed = h[0][3] + h[1]
            w["taxed"] = f"In {number(odd)} of these four quarters its tax was under 0 or over 60 of 100; we count 25 of 100 there. As filed, with other income, it {'keeps' if filed >= 0 else 'loses'} " + \
                (f"{RS}{round(abs(filed))}" if abs(filed) >= .5 else f"less than {RS}1") + f" {'of' if filed >= 0 else 'on'} each {RS}100."
    else:
        w["k2"] = f"{cap(number(len(q)))} quarter{'s' if len(q) != 1 else ''} of results" if len(q) < 4 else "The last quarter"
    rep = f.reported
    _when(w, f, rep)
    w["older"] = bool(f.later)          # the page names the year of the quarter, and says what is filed since
    if f.later:
        x = getattr(f, "filed", None)
        w["l2x"] = f"Newer results are filed. {_as_filed(x)}" if x else f"Newer results are filed, to {month(f.later[0])}; we do not have them."
        w["s6x"] = f"<b>Newer results are filed.</b> {_as_filed(x)} {_on_sales(x, d['group'])} All else here counts to {ttm}." if x else f"<b>Newer results are filed, to {month(f.later[0])}.</b> We do not have them: all here counts to {ttm}."
        if w["lender"]:
            w["l2"], w["s6"] = w["l2"] + " " + w.pop("l2x"), w["s6"] + " " + w.pop("s6x")
    w["res"] = f"Quarter to {day(end, True)}" + (f", reported {day(rep, True)}" if rep else "; we do not have the day of the report")
    w["agwhat"] = ("The whole group." if d["group"] else "The company alone." + (" The whole group\u2019s accounts of that quarter are filed too; we do not count them here." if getattr(f, "group_too", False) else "")) + " \u201c\u2013\u201d: we do not have it; \u201cone-off\u201d: not compared." + line_by_line(q, w["lender"])
    w["rdhead"], w["rdnot"] = after_results(d["rd"], d["ordinary"][0] if d["ordinary"] else None, f.hours)
    w["q8"] = f.earn.get("q8") if f.earn else None
    if not w["lender"]:
        w["rochead"], w["roc"] = f"{NOT_YET}.", "It needs what the company owns and owes at the end of each year. This site does not read those tables yet."


# ── what is paid ──────────────────────────────────────────────────────────────

def other_part(e: dict) -> str:
    """How much of the year's profit is other income, from a quarter up, and what most of it was where the filings tell (S363): the Screener's card says it
    from the same line on."""
    if (e.get("other") or 0) < TELL:
        return ""
    return f"; {e['other']}% of that profit is other income" + (f", {e['other_was']}" if e.get("other_was") else "")


def two_counts(f: SimpleNamespace, t: float | None) -> str:
    """The one sentence of a share whose times of today's price (`t`, by price_to_profit: each quarter's part in `f.each`) and whose profit a share in the charts of this page
    come to two figures. What the whole group made is one count in both (S459); what part them are the outside owners' part and the number of shares (HCG: 181 and 203).
    "" where both read the same."""
    q, each = f.d["q"][-4:], getattr(f, "each", None) or {}
    if t is None or len(q) < 4 or any(r["ex"] is None or r["e"] not in each for r in q):
        return ""
    close, year = f.price["close"], sum(r["ex"] for r in q)
    by_chart = times(close / year) if year > 0 else ""
    if by_chart == times(t) or year > 0 and abs(close / year / t - 1) <= .01:
        return ""
    return f" By the charts of its profit {f'it would be {by_chart}' if by_chart else 'these four quarters made a loss'}: the two count the outside owners\u2019 part and the number of shares in slightly different ways."


def counted_anew(f: SimpleNamespace, said: bool = False) -> str:
    """The sentence of a company that counted two of these four quarters anew since (`f.anew`: where they end; loaders/results_restated.py). `said`: that it did
    stands before it already."""
    if not getattr(f, "anew", None):
        return ""
    return (" The" if said else f" It has since counted the half year to {month(f.anew)} anew: the") + " price to profit goes by the new figures, the charts by the ones filed first."


def _paid(w: dict, f: SimpleNamespace, n: str) -> None:
    e, x = f.earn, f.paid
    mid = f.d.get("mid")
    about = f"{cap(middle_of(f.sector, 'company'))}: {round(mid)}." if mid else ""
    if f.pay and f.pay["year"][0] and f.price and f.price["close"]:
        paid, left = float(f.pay["year"][0]), f.pay.get("today")
        part, some = (left[0] if left else paid) / f.price["close"] * 100, lambda v: rup(v, 0 if abs(v - round(v)) < .005 else 2)
        if part >= 2:
            w["divi"] = f"<b>It paid {some(paid)} a share in twelve months,</b> " + (f"{part:.1f}% of today\u2019s price." if not left else
                f"{'all' if abs(left[1] - paid) < .005 else some(left[1])} of it before a part of the company left. Lowered for that as the older prices are, it is {some(left[0])}, {part:.1f}% of today\u2019s price.")
    if not e and f.price and f.d["y"]:
        w.update(k3="Cannot be said", l3="We do not have its quarters.", h8="What is paid for it cannot be said.", s8="It needs the profit of its last four quarters; we have only its years.")
        return
    if not e or not f.price:
        w.update(k3="Cannot be said", l3="It needs a price and a year\u2019s profit." if not f.price else "We have no results of it.", h8="What is paid for it cannot be said.", s8="It needs a price and a year\u2019s profit; " + ("we have no price of it." if not f.price else "we have no results of it."))
        return
    if f.who["kind"] == "gone":
        w.update(k3="Not counted", l3="It is no longer listed.", h8="What is paid for it is not counted any more.", s8="It is no longer listed, so there is no price of today to set against its profit.")
        return
    lender = w["lender"] or e["times_kind"] is not None
    t = e["times"] if lender else e["timesx"]
    filed = e["times"]
    apart = not lender and filed is not None and times(filed) != times(t) if t is not None else False      # the Screener's figure is another one
    if t is not None:
        w["k3"], w["n3"] = f"{times(t)} a year\u2019s profit", round(t, 1)
        if x.get("t"):
            gp, ge, gt = x["g"]
            two = x["when"] != "a year"
            w["l3"] = (f"Without other income; as filed {times(filed)}. " if apart else "") + f"{cap(x['ago'])} {x['t'][0]}. {about}".strip()
            # "the rest" of the price's move only where the price went the profit's way and further
            rest = f", and yet the price {moved(gp)}." if ge * gp < 0 and abs(ge) >= 1 else f". The rest is a {'higher' if gt > 0 else 'lower'} price for that profit." if abs(ge) >= 1 and abs(gp) - abs(ge) > 3 else f", and the price {moved(gp)}."
            w["h8"] = f"Over {x['when']} it earns " + ("about the same" if abs(ge) < 1 else f"{pc(ge)} {'more' if ge > 0 else 'less'}") + rest
            w["s8"] = f"For each share{', as filed' if lender else ''}, four quarters to {MONTHS[pd.Timestamp(f.d['q'][-1]['e']).month - 1]} against the four " + (f"of two years before. One year cannot be compared: {CMP[x['why1']]}." if two else "before.")
        else:
            anew = bool(getattr(f, "anew", None)) and x["why"] == "owners"
            why = CMP["anew" if anew else x["why"]]
            w["l3"] = (("" if lender else "Without other income. ") + (about or f"Not compared with a year ago: {why}.")).strip()
            w["h8"], w["s8"] = f"It costs {times(t)} a year\u2019s profit{', as filed' if lender else ', without other income'}.", f"Not compared with a year ago: {why}."
        w["s8"] += counted_anew(f, CMP["anew"] in w["s8"]) or ("" if lender else two_counts(f, t))
        kind = ", as filed" if lender else ", without other income"         # two counts stand on this site: each place says which (S448)
        w["h8b"] = f"{cap(middle_of(f.sector, 'company'))} costs {times(mid)}{'' if 'Financ' in (f.sector or '') else kind}." if mid else f"Now {times(t)}{kind}."      # a lender in a sector counts as filed
        w["small"] = "Other income is a lender\u2019s or a holding company\u2019s business: the profit is as filed, and its price to profit is the same as on the Screener." if lender else \
            OTHER + (f" With it, {n} costs {'' if apart else 'about the same, '}{times(filed)}, its price to profit on the Screener{other_part(e)}." if filed is not None else "")
        return
    why = e["times_wo"] if e["times_wo"] and not lender else str(e["times_why"] or "")
    if e["times_wo"] and not lender:
        w.update(k3="Not clear", l3=f"Without other income: {why}." + (f" As filed: {times(filed)}." if filed else ""), h8="What is paid for its business is not clear.",
                 s8=f"Without other income its profit cannot be counted: {why}." + (f" As filed, with everything in it, the share costs {times(filed)} a year\u2019s profit." if filed else ""), small=OTHER)
    elif why.startswith("not clear"):
        w.update(k3="Not clear", l3=f"{cap(why[11:])}.", h8="What is paid for it is not clear.", s8=f"{cap(why[11:])}, so a year\u2019s profit for each share cannot be told.")
    elif why == "loss" or e["loss_without_other"]:
        only = e["loss_without_other"] and why != "loss"
        w.update(k3="No profit to compare", l3=("Without other income it made a loss." if only else "It made a loss over four quarters.") + (f" As filed: {times(filed)}." if only and filed else ""),
                 h8="It made a loss, so there is no profit to set its price against.", s8=("The loss is of the business, without other income." if only else "The last four quarters together were a loss.") + (f" As filed, the share costs {times(filed)} a year\u2019s profit." if only and filed else ""))
    elif "split off" in why:
        w.update(k3="Not shown", l3="A part of it left the company within the year.", h8="Not shown: a part of it left the company within the year.",
                 s8="Today\u2019s price is that of the smaller company; the profit of the last four quarters counts the part that left too. Its price to profit stands here once four quarters without it are filed.")
    elif why in ("fewer than four quarters", "a quarter is missing", "no results in our file"):
        row = f.d["row"]
        w.update(k3="Cannot be said yet", l3=f"We have {number(row)} quarter{'s' if row != 1 else ''} in a row. Four make a year\u2019s profit.", h8="Too early to say what is paid for it.",
                 s8=f"We have {number(row)} quarter{'s' if row != 1 else ''} in a row. Once there are four, its price to profit stands here.")
    else:
        w.update(k3="Not shown", l3=f"{cap(why or 'we do not have it')}.", h8="What is paid for it cannot be said.", s8=f"{cap(why or 'we do not have it')}.")


def _whose(w: dict, f: SimpleNamespace) -> None:
    """Our quarters are of the company alone and its group files accounts too (Foseco: 55 times a year's profit, 38 by the group's as filed): said under the
    first figure of its profit, and in fewer words under its price to profit (S461). Until then only the table at the page's foot said it (`agwhat`)."""
    if not getattr(f, "group_too", False):
        return
    w["alone"] = "Of the company alone, without its group."
    if w.get("n3") or w["k3"] == "No profit to compare" or "As filed: " in w["l3"]:
        w["l3"] = "Of the company alone" + (", w" + w["l3"][1:] if w["l3"].startswith("Without other income") else ". " + w["l3"])


# ── money in and out, loans ───────────────────────────────────────────────────

# whose money is not asked about: (the short answer, the line under it, the heading, the words under that)
TRADE = {
    "a lender": ("Not asked of a lender", "Money lent out is its trade.", "Of a lender this is another question.", "Money lent out is its trade, so money in and out says nothing."),
    "an insurer": ("Not asked of an insurer", "Its customers\u2019 premiums pass through its accounts.", "Of an insurer this is another question.",
                   "Its customers\u2019 premiums come in and wait there for their claims, so money in and out says nothing of its own."),
    "a holding company": ("Not asked of a holding company", "It lives on what it owns of other companies.", "Of a holding company this is another question.",
                          "It lives on what it owns of other companies; buying and selling that is its trade, so money in and out says little."),
    "passes": ("Not asked of it", "Its customers\u2019 money passes through its accounts.", "Of this company it is another question.",
               "Its customers\u2019 money passes through its accounts, so money in and out says nothing of its own."),
}
BAD = " Loans that go bad: we do not have that figure yet."
PARTS = [(1 / 10, "a tenth"), (1 / 8, "an eighth"), (1 / 7, "a seventh"), (1 / 6, "a sixth"), (1 / 5, "a fifth"), (1 / 4, "a quarter"), (1 / 3, "a third"), (2 / 5, "two fifths"),
         (1 / 2, "half"), (3 / 5, "three fifths"), (2 / 3, "two thirds"), (3 / 4, "three quarters"), (4 / 5, "four fifths"), (9 / 10, "nine tenths")]
LEVEL = .05         # a change of loans under this part is "about as much"


def cr(v: float) -> str:
    """Crores of a yearly table, which has them whole; without a sign."""
    return f"{RS}{lakhs(v)}{CR}"


def bare(v: float, beside: float) -> str:
    """Said after `beside`, which has its "Cr": the figure alone, unless one of the two counts in lakhs of crores."""
    return inr(v) if max(round(abs(v)), round(abs(beside))) < 1e5 else cr(v)


def period(m: dict) -> str:
    if m["months"] != 12:
        return f"{m['months']} months to {month(m['to'])}"
    return f"{'The year' if m['n'] == 1 else cap(number(m['n'])) + ' years'} to {month(m['to'])}"


def part_of(v: float) -> str:
    return min(PARTS, key=lambda p: abs(p[0] - v))[1]


def _no_money(w: dict, f: SimpleNamespace) -> None:
    """The company is on no page we read, or its page has no such table."""
    if f.stored:
        w.update(k4="We do not have it", l4="Its money in and out does not stand among the accounts we read.", h9="We do not have its money in and out.",
                 s9="What came in and what went into buildings and machines: it does not stand among the accounts we read of it.", agcash="We do not have it")
    else:
        w.update(k4=NOT_YET, l4="What came in and what went into buildings and machines: this site does not read it yet.", h9="Its money in and out is not here yet.",
                 s9="What came in, what went into buildings and machines, its loans and its money in the bank: the company files them twice a year, and this site does not read them yet.", agcash=NOT_YET)


def _money(w: dict, f: SimpleNamespace) -> None:       # noqa: C901, PLR0912 - one company's money, from the answer to the folds
    c, m = f.company, f.company["money"] if f.company else None
    if f.trade:
        k, l_, h, s = TRADE[f.trade]
        bad = BAD if f.trade == "a lender" else ""
        w.update(k4=k, l4=l_ + bad, h9=h, s9=s + (" How many of its loans go bad: we do not have that figure yet." if bad else ""), agcash="Not asked of it")
        if c is not None:
            _on_100(w, c)
        return
    if m is None:
        _no_money(w, f)
    else:
        _came(w, f, m)
    if c is not None:
        _lenders(w, f, c)
        _bank(w, f, c)
        _on_100(w, c)
    elif f.stored and w["roc"]:
        w["rochead"], w["roc"] = "We do not have it.", "What it owns and owes does not stand among the accounts we read."


def _bank(w: dict, f: SimpleNamespace, c: dict) -> None:
    on = c["loans"]
    if on:
        w["bank"] = [[f"Loans and leases, {day(on['on'])}" + (f" {on['on'].year}" if on["on"].year != pd.Timestamp(f.day).year else ""), cr(on["now"]) if on["now"] >= .5 else "none"],
                     ["In the bank", "not in our data"]] + ([["In investments", cr(on["investments"])]] if on["investments"] else [])


def _on_100(w: dict, c: dict) -> None:
    """What each \u20b9100 in the business earned: not said of a lender, an insurer or a holding company (their `roc` is empty)."""
    e = c["earned"] if w["roc"] else None
    if e:
        at = f"in {'the year' if e['months'] == 12 else str(e['months']) + ' months'} to {month(e['to'])}"
        v = f"{RS}{int(abs(e['of']) + .5)}"
        b = e["all_in"]
        odd = "" if b is None else f"one-off {'gains' if b > 0 else 'costs'} left out"      # the same year, a few lines up, with them: a loss beside an earning
        tail, short = (f", {odd}; with them it {'earned' if b > 0 else 'lost'} {cr(b)}.", f", {odd}.") if odd else (".", ".")
        if e["of"] <= -.5:
            w["roc"], w["rochead"] = f"<b>It lost {v} on each {RS}100 {at},</b> before interest and tax{tail}", f"It lost {v} {at}{short}"
        else:
            v = v if e["of"] >= .5 else "Nothing"
            w["roc"] = f"<b>{v} {at},</b> before interest and tax{tail}" + (" New money lowers it until it works." if e["raised"] else "")
            w["rochead"] = f"{v} {at}{short}"
    elif w["roc"]:
        w["rochead"], w["roc"] = "We do not have it.", "What it owns and owes does not stand among the accounts we read of it for a whole year."


def _came(w: dict, f: SimpleNamespace, m: dict) -> None:       # noqa: C901, PLR0912 - every side of one comparison
    came, spent, brought, when = m["came"], m["spent"], m["brought"], period(m)
    over = {1: "over the year" if m["months"] == 12 else f"over {m['months']} months"}.get(m["n"], f"over {number(m['n'])} years")
    used = came < .5
    first = f"{cr(came)} came in" if not used else f"Its business used up {cr(came)}" if came <= -.5 else "Nothing came in"
    if spent is None:
        w["k4"], w["l4"] = f"{cr(came)} came in" if not used else "More goes out than in", f"{first} {over}. What went into buildings and machines: we do not have it."
        w["h9"], w["s9"] = f"{first}.", f"{when}. What went into buildings and machines: we do not have it."
    else:
        bought = f"{cr(spent) + ' more' if used else bare(spent, came)} went into buildings and machines" if spent >= .5 else "it sold more buildings and machines than it bought" if spent <= -.5 else "nothing went into buildings and machines"
        costly = not used and spent < came and m["interest"] is not None and m["interest"] >= COSTLY * came
        w["l4"] = f"{first} {over}{';' if used else ','} {bought}{f'; its interest was {bare(m['interest'], came)}' if costly else ''}."
        w["h9"] = f"{first}. {cap(bought)}."
        rest, need = came - spent, (spent + (m["interest"] if costly else 0)) / came if not used else None
        takes = "Buildings, machines and interest take" if costly else "Buildings and machines take"
        w["k4"] = "Its business used money up" if used and came <= -.5 and spent <= -.5 else "More goes out than in" if used or spent >= 2 * came else "It spent more than came in" if spent > 1.02 * came else "Too little came in for its interest" if costly and need > 1.02 else \
            f"{takes} all of it" if need > .95 else f"{takes} nothing" if spent < .5 and not costly else f"{takes} very little" if need < .075 else f"{takes} {part_of(need)}"
        say = []
        if not used and 1.02 * came < spent < 2 * came:
            say.append("It spent more than came in; a company that is building can.")
        if used and spent <= -.5:
            say.append(f"Selling them brought {cr(spent)}.")
        if brought is not None:
            if used or rest <= .02 * came:
                say.append(f"Lenders and new shares brought {cr(brought)}." if brought >= .5 else f"{cr(brought)} went to owners and lenders." if used and rest > -brought else
                           "The difference came out of what it had." if used or rest < -.02 * came else "")
            elif brought >= .5:
                say.append(f"The rest, and {cr(brought)} from lenders and new shares, it kept, or put into investments and other companies." if m["show_brought"]
                           else "The rest it kept, or put into investments and other companies.")
            elif -brought > 1.05 * rest:
                say.append(f"All the rest, and {cr(-brought - rest)} more, went to owners and lenders.")
            elif -brought >= .95 * rest:
                say.append("The rest went to owners and lenders.")
            elif -brought < .02 * rest:
                say.append("The rest it kept, or put into investments and other companies.")
            else:
                say.append(f"Of the rest, {cr(brought)} went to owners and lenders; {cr(rest + brought)} it kept, or put into investments and other companies.")
        if not used and m["last"] <= -.5 and m["n"] > 1:
            say.append(f"In the last of these years the business itself used up {cr(m['last'])}.")
        w["s9"] = " ".join(x for x in [f"{when}.", *say] if x)
    left = [d for d in f.parted if d > m["from"]]
    if left:
        w["s9"] += f" The part that left in {month(left[-1])} is counted in until then."
    n = len(m["each"])
    w["cashhead"] = f"{cap(number(n))} {'years' if n > 1 else 'year'}, to {month(m['to'])}." if all(r[0].startswith("year") for r in m["each"]) else f"To {month(m['to'])}; not every year has twelve months."
    w["agcash"] = f"{'Years' if m['months'] == 12 else 'Accounts'} to {month(m['to'])}; we do not have the half year after"


def _lenders(w: dict, f: SimpleNamespace, c: dict) -> None:
    """What its lenders took, and how its loans went."""
    t, on = c["took"], c["loans"]
    say = []
    if t:
        at = f"in the {'twelve months' if t['twelve'] else 'year'} to {month(t['to'])}"
        cost = cr(t["interest"])
        if t["interest"] < .5 and on and on["now"] < .5:
            say.append("<b>It has no loans,</b> and nothing is owed on leases.")
            w["lendhead"] = "It has no loans."
        elif t["interest"] < .5:
            say.append(f"<b>Its lenders took less than {RS}1{CR}</b> {at}.")
            w["lendhead"] = f"Less than {RS}1{CR} {at}."
        elif t["alone"] and (t["of"] is None or t["of"] >= 100):
            say.append(f"<b>Without its other income it did not earn its interest</b> of {cost}, {at}.")
            w["lendhead"] = "Its business did not earn its interest."
        elif t["of"] is None:
            say.append(f"<b>It did not earn its interest:</b> {at} it lost {cr(t['base'])} before interest and tax, and its interest was {cost}." if t["base"] <= -.5 else
                       f"<b>It did not earn its interest:</b> {at} it earned nothing before interest and tax, and its interest was {cost}.")
            w["lendhead"] = "It did not earn its interest."
        elif t["of"] >= 100:
            say.append(f"<b>Its interest was more than it earned</b> {at}: {cost}, against {cr(t['base'])} before interest and tax.")
            w["lendhead"] = "Its interest was more than it earned."
        else:
            v, small = int(t["of"] + .5), t["of"] < 1
            say.append(f"<b>Of each {RS}100 {'its business' if t['alone'] else 'it'} earned</b> before interest and tax{', without other income' if t['alone'] else ''}, {'less than 1' if small else v} went to its lenders.")
            w["lendhead"] = f"{'Less than ' + RS + '1' if small else RS + str(v)} {at}."
    if on and w["lendhead"] != "It has no loans.":
        now, was = on["now"], on["was"]
        ago = None if was is None else "six months" if on["months"] <= 7 else "a year" if on["months"] >= 11 else f"{number(on['months'])} months"
        if now < .5:
            say.append("It has no loans." if not was or was < .5 else f"It has no loans; {ago} before {cr(was)}.")
        elif was is None:
            say.append(f"Loans, with leases: {cr(now)}.")
        elif was < .5:
            say.append(f"Loans, with leases: {cr(now)}; {ago} before it had none.")
        elif abs(now / was - 1) < LEVEL or abs(now - was) < 1.5:
            say.append(f"Loans, with leases: {cr(now)}, about as much as {ago} before.")
        else:
            say.append(f"Loans, with leases, {'rose' if now > was else 'fell'} from {f"{RS}{inr(was)} to {inr(now)}{CR}" if max(round(was), round(now)) < 1e5 else f"{cr(was)} to {cr(now)}"} in {ago}.")
        if was is not None and any(on["was_on"] < d <= on["on"] for d in f.parted):
            say.append("A part of it left the company in between.")
    w["lend"] = " ".join(say)


# ── who holds it ──────────────────────────────────────────────────────────────

def _of100(v: float, other: float | None = None) -> str:
    """Of 100 shares, whole; with a decimal where two unlike parts would read the same. A half goes up, as in the picture."""
    same = other is not None and int(v + .5) == int(other + .5) and abs(v - other) >= .5
    return f"{v:.1f}" if same else f"{int(v + .5)}" if v >= .5 or v == 0 else "less than 1"


def _went(who: str, now: float, was: float) -> str:
    return f"{who} from {_of100(was, now)} to {_of100(now, was)}"


def _have(foreign: float, funds: float) -> str:
    if foreign == funds == 0:
        return "Foreign holders and Indian funds have none"
    if foreign == 0:
        return f"Foreign holders have none, Indian funds and insurers {_of100(funds)} of 100 shares"
    return f"Foreign holders have {_of100(foreign)} of 100 shares, Indian funds and insurers {_of100(funds) if funds else 'none'}"


def _size(v: float, was: float) -> tuple[str, str]:
    """A part against the one of before: said of the first owner, and of the second behind him."""
    return ("as large a part as", "as large a one") if abs(v - was) < 1 else ("a larger part than", "a larger one") if v > was else ("a smaller part than", "a smaller one")


# Those the company files as "promoters". What they are, a family, a parent company or the State, its own filing says (loaders/owner_kinds.py, S400;
# docs/archive/S359_COMPANIES/rules.md, O1 and O10 to O19). Where it does not, a word that is true of them all.
OWNERS = "main owners"
SMALL = 10              # under so many of 100 they are no main owners: Axis Bank's, Zee's
ALONE = .95             # the named one holds so much of what all promoters hold: the others are not worth a word
# the kind, or what else is known of it -> (who, whether it is one, those beside it, the picture's word: a narrow screen has room for "Foreign holders")
PEOPLE = {"founders": ("Its founders", False, " and others with them", "Founders"), "founding": ("The founding family", True, " and others with it", "The family"),
          "founding families": ("The founding families", False, " and others with them", "The families"), "family": ("The family that controls it", True, ", and others with it,", "The family"),
          "persons": ("The persons who control it", False, ", and others with them,", "Main owners"), "person": ("The person who controls it", True, ", and others with them,", "Main owner")}
COMPANIES = {"parent": ("Its parent company", "Its parent"), "owner": ("Its main owner", "Main owner"), "fund": ("A fund of", "Main owner"), "trust": ("A trust", "Main owner")}


def _main(f: SimpleNamespace, part: float) -> tuple[str, bool, str]:
    """(who, whether it is one, the picture's word): as the filing names them. The owner of a public sector bank is known without it, it is the State."""
    o = getattr(f, "whose", None) or {}
    kind, name = o.get("kind"), escape(o.get("name") or "", quote=False)
    alone = (o.get("part") or 0) >= ALONE * (o.get("all") or 100)
    if kind == "government":
        through = f", through {escape(o['through'], quote=False)}," if o.get("through") else ""
        return "The Government" + (f" of {name}" if name else "") + through + ("" if alone else " and others with it"), alone, "Government" if alone else cap(OWNERS)
    if f.state:
        return "The Government", True, "Government"
    if part < SMALL:
        return "The owners it names in its filings", False, "Named owners"
    if kind in COMPANIES and name:
        what, label = COMPANIES[kind]
        who = f"{what} {name}" if kind == "fund" else f"{what}, {name},"
        return who + ("" if alone else " and others with it"), alone, label if alone else cap(OWNERS)
    if kind == "together" and name:
        each = [escape(n, quote=False) for n in o["name"].split("; ")]          # before the "&amp;", which has the same mark
        by_name = len(each) == 2 or any(n.startswith(("the ", "a ")) for n in each)         # three, and one of them a family: they are no "three companies"
        who = f"{cap(', '.join(each[:-1]))} and {each[-1]}" if by_name else f"{('Three', 'Four', 'Five')[len(each) - 3]} companies"
        return f"{who} together", False, cap(OWNERS)
    if (known := PEOPLE.get(name if name in PEOPLE else kind)) is None:
        return f"The {OWNERS}", False, cap(OWNERS)
    who, one, others, label = known
    return who + ("" if alone else others), one and alone, label if alone else cap(OWNERS)


def _owners(w: dict, f: SimpleNamespace) -> None:       # noqa: C901, PLR0912 - with founders and without, with the number of shares and without
    x = f.company["owners"] if f.company else None
    if x is None:
        w["h11"], w["agown"] = ("We do not have who holds it.", "We do not have it") if f.stored else ("Who holds it is not here yet.", NOT_YET)
        w["s11"] = "Its owners do not stand among the tables we read of it." if f.stored else "Main owners, foreign holders and Indian funds: the company files their shares every quarter, and this site does not read them yet."
        w["_who"] = "Who holds it: we do not have it." if f.stored else "Who holds it is not here yet."
        return
    (p1, fo1, in1, _), on = x["now"]["of"], x["now"]["on"]
    p0, fo0, in0 = x["was"]["of"][:3] if x["was"] else (None, None, None)
    ago = "a year ago" if x["year"] else f"in {month(x['was']['on'])}" if x["was"] else None
    say, many = [], f.many
    who, one, w["owners"] = _main(f, p1 or 0)
    if p1:
        whom = "" if who.startswith(("The Government", f"The {OWNERS}", "The owners it")) else who.rstrip(",")
        who += " holds" if one else " hold"
        head = f"{who} {_of100(p1, p0)} of 100 shares"
        if p0 is None:
            head += "."
            say.append(f"This is the first count we have, of {day(on)}.")
        elif abs(p1 - p0) < .5:
            head += f", as {ago}."
        else:
            head += f", {ago} {_of100(p0, p1)}." if p0 else f", {ago} none."
        w["_who"], theirs = head, head
        # the one who owns it today may have bought it within the year: those who held it then were others (JSW Dulux, Evonik); so the change is told of "its main owners"
        today = f"Today {'that is' if one else 'those are'} {whom[:1].lower() + whom[1:]}".removesuffix(".") + "."          # "John Cockerill S.A."
        if many and p0:
            n1, n0 = many[-1] * p1 / 100, many[x["each"].index(x["was"])] * p0 / 100
            less = p1 - p0 <= -.5
            level = max(.01, .02 / p0)      # a part is filed to a hundredth of a per cent: of a small one that is more than a hundredth
            if abs(n1 / n0 - 1) < level:
                head = f"{who} as many shares as {ago}" + (", but a smaller part." if less else ".")
            elif n1 > n0:
                head = f"{who} more shares than {ago}" + (", but a smaller part." if less else ".")
                if whom and (getattr(f, "whose", None) or {}).get("kind") in COMPANIES:
                    head = f"Its {OWNERS} hold more shares than {ago}" + (", but a smaller part." if less else ".")
                    say.append(today)
            else:
                head = f"{who} fewer shares than {ago}."
                if whom:
                    head = f"Its {OWNERS} hold fewer shares than {ago}."
                    say.append(today)
            w["_who"] = head
            k = 2 if many[-1] <= 100 else 0
            two = lambda v: inr(int(v * 10 ** k + .5 + 1e-9) / 10 ** k, k)  # noqa: E731 - a half goes up, as in the picture beside it
            say.append(f"{two(n1)} crore shares" + (f", {ago} {two(n0)}" if abs(n1 / n0 - 1) >= level else "") + (f"; their part went from {_of100(p0, p1)} to {_of100(p1, p0)} of 100." if abs(p1 - p0) >= .5 else "."))
        elif p0 and p1 - p0 <= -.5:
            say.append("That alone is no sign of a sale: new shares make their part smaller too.")
        if p1 < SMALL and (getattr(f, "whose", None) or {}).get("kind") == "small":
            head = w["_who"] = "No one owns a large part of it."
            say.insert(0, theirs)
    elif None not in (fo0, in0, fo1, in1):
        a, b = _size(fo1, fo0), _size(in1, in0)
        head = f"Foreign holders and Indian funds each own {a[0]} {ago}." if a == b else f"Foreign holders own {a[0]} {ago}, Indian funds {b[1]}."
        w["_who"] = "No founder controls it."
    else:
        head, w["_who"] = "No founder controls it.", "No founder controls it."
    if None not in (fo1, in1):
        if None in (fo0, in0):
            say.append(f"{_have(fo1, in1)}.")
        elif abs(fo1 - fo0) < 1 and abs(in1 - in0) < 1:
            say.append(f"{_have(fo1, in1)}, much as {ago}.")
        elif abs(in1 - in0) < 1:
            say.append(f"Foreign holders went from {_of100(fo0, fo1)} to {_of100(fo1, fo0)} of 100 shares; Indian funds and insurers have {_of100(in1)}, much as {ago}.")
        elif abs(fo1 - fo0) < 1:
            say.append(f"Indian funds and insurers went from {_of100(in0, in1)} to {_of100(in1, in0)} of 100 shares; foreign holders have {_of100(fo1)}, much as {ago}.")
        else:
            say.append(f"Of 100 shares, {_went('foreign holders went', fo1, fo0)}, {_went('Indian funds and insurers', in1, in0)}.")
    state = x["now"]["government"]
    if state is not None and state >= 5:
        say.append(f"The Government holds {_of100(state)} of 100, counted here with all others.")
    if not p1 and head != "No founder controls it.":
        say.append("No founder controls it.")
    w["h11"], w["s11"] = head, " ".join(say)
    on_loans = f.company["loans"]["on"] if f.company["loans"] and not f.trade else None
    w["agown"] = day(on, True) if on_loans == on else f"Owners: {day(on, True)}" + (f"; loans: {day(on_loans, True)}" if on_loans is not None else "")


def _no_usual_day(f: SimpleNamespace) -> str:
    """Why nothing is said of a usual day: that is the middle of the last 20 trading days, and needs ten in which it was traded (lib/shares.usual_day)."""
    if f.traded is None:
        return "What is traded on a day: we do not have it." if f.lists or f.young or f.unread else "What is traded on a day: we have it for our four groups of companies."
    n = "no trading day" if not f.traded else f"{number(f.traded)} trading day{'s' if f.traded != 1 else ''}"
    return f"What is traded on a usual day needs ten trading days with a trade; it has had {n}{'' if f.young else ' in the last twenty'}."


def _at_limit(x: dict, side: str) -> str:
    """The days of its last ten on which it closed as low (as high) as the exchange lets it, and what that means for who wants to sell (to buy)."""
    a = x[side]
    if not a:
        return ""
    when = f"On each of its {len(a)} trading days from {day(a[0][0]).removesuffix(' ' + day(a[-1][0]).split()[1])} to {day(a[-1][0])}" if x["run"][side] else f"On {days([d for d, _ in a])}"
    one = [d for d, all_day in a if all_day]
    how = "" if not one else ", at one price all day" if len(one) == len(a) else f", on {number(len(one))} of them at one price all day"
    what, who = ("lowest", "Who wanted to sell may have found no buyer.") if side == "L" else ("highest", "Who wanted to buy may have found no seller.")
    return f" <b>{when} it closed at its {what} allowed price{how}.</b> {who}"


def _sold(w: dict, f: SimpleNamespace) -> None:
    use, before = f.d["use"]
    limit = getattr(f, "at_limit", None)
    low, unknown = bool(limit and limit["L"]), getattr(f, "no_limits", False) and (limit is None or limit["now"] is None)
    use_ = f"{crore(use)} is traded on a usual day" if use is not None else ""
    w["k5"] = f"{crore(use)} a day" if use is not None else NOT_YET
    none = _no_usual_day(f)
    w["l5"] = ("Traded on a usual day. " if use is not None else none + " ") + ("" if not low or f.stuck else f"On {len(limit['L'])} of its last {limit['of']} trading days it closed at its lowest allowed price. ") + w.pop("_who")
    if use is None:
        w["h12"], w["s12"] = "Whether it can be sold cannot be said.", none
    else:
        # a share at its lowest allowed price may find no buyer, whatever a usual day brings: of such a one, and while nobody knows it, nothing is promised
        head = "Hardly: " if use < 1 else "Only slowly: " if use < 5 else "Not on every day: " if low else "" if unknown else "A small holding can be sold in a day: "
        fresh = f.new and before is not None and before > 2 * use
        w["h12"] = head + use_ + (f", a year ago {crore(before) if min(use, before) < .1 else inr(before, 0 if before >= 10 else 1)}." if before is not None and not f.new else f", in its first month {inr(before, 0 if before >= 10 else 1)}." if fresh else ".")
        w["s12"] = "Trading is heaviest in the first days after a listing, and then falls." if fresh else f"The middle of its {n} trading days so far." if (n := (getattr(f, "price", None) or {}).get("sessions", 20)) < 20 else "The middle of the last 20 trading days."
        if before is not None and not f.new and use >= 4 * before:
            w["s12"] = f"That can go back: its trading grew {number(round(use / before)) + 'fold' if round(use / before) <= 12 else 'more than twelvefold'} in a year."
        if unknown:
            w["s12"] += f" <b>Not here yet:</b> whether it closed at its lowest allowed price on {day(f.day)}, where nobody can be sure to sell."
    if limit:
        w["s12"] = (w["s12"] + _at_limit(limit, "L") + _at_limit(limit, "H")).strip()
    if f.stuck:
        v, u = f.stuck["traded"], f.stuck["usual"]
        w["h12"] = "Hardly: it is stuck." if v is None else f"Hardly: {crore(v)} was traded on {day(f.day)}" + (f", against {crore(u)} on a usual day before." if u else ".")
        w["s12"] = "It changed hands at one price all day, the lowest allowed." + (f" After {f.stuck['free']} of 100 such days a share was free the next day." if f.stuck["free"] else "")
    if f.limited:
        w["s12"] += " <b>The exchange has limited its trading:</b> every trade must be delivered, so it cannot be bought and sold on the same day."


def _ages(w: dict, f: SimpleNamespace) -> None:
    p, q = f.price, f.d["q"]
    w["agesum"] = (f"Prices {'of' if p['last'] == f.day else 'to'} {day(p['last'])}" if p else "No prices") + (f", profit to {MONTHS[pd.Timestamp(q[-1]['e']).month - 1]}." if q else ", no quarters." if f.d["y"] else ", no results.")
    w["agpx"] = f"Close of {day(p['last'], True)}" if p else "We have no price of it"
    if p is None:
        w["asof"] = None
        w["checks"] = "No prices to check"
        return
    miss, since = f.missing, pd.Timestamp(p["from"]) > pd.Timestamp(f.day) - pd.DateOffset(years=1)
    w["amiss"] = miss > 0        # the page opens the fold
    w["checks"] = (f"{p['sessions']} trading days" if since else "A close on every trading day of twelve months" if not miss else "Twelve months") + (f"; {miss} trading day{'s' if miss != 1 else ''} without a price" if miss else ", none missing" if since else "") + \
        (f"; {f.taken} taken into account" if f.taken else "; the list of splits is not here" if f.taken is None else "; not checked for splits and new shares, which our list does not have for it" if getattr(f, "unlisted", False) else "; no split or new shares to adjust for") + \
        (f"; splits after {day(f.splits_to, True)} are not checked yet" if getattr(f, "splits_to", None) else "")
