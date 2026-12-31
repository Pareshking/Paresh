"""The stock page's sentences, each made by one rule for every share (S388; the list of the drawing's typed sentences: stock_sentences.md of 31
December 2026). What a sentence hangs on is counted in figures/stock.py; here it only gets its words, with the opposite, the tie and "we do not
have it" of each. Nothing here is typed for one company.

A share's name comes from outside and is made safe for HTML; every other word is ours.
"""
from __future__ import annotations

from html import escape
from types import SimpleNamespace

import pandas as pd

from src.ui.formats import ordinal as nth

RS, CR = "\u20b9", "\u00a0Cr"
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
NUMBERS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"]
PAPER = "(on paper, no real money)"
LIST = {"tm": "", "n1000": " for the Nifty 1000", "small": " for the {n} smaller companies"}
LEFT = {"tm": "in the Nifty Total Market", "n1000": "in the Nifty 1000", "small": "one of the smaller companies"}
OF = {"tm": "of all {n}", "n1000": "of the Nifty 1000", "small": "of all {n} smaller companies"}
# a sector's name before "company"; the others stand behind it: "the middle company of everyday goods"
BEFORE = {"Healthcare": "healthcare", "Finance": "financial", "Technology": "technology", "Telecom": "telecom", "Chemicals": "chemicals", "Power": "power",
          "Textiles": "textile", "Media": "media", "Property": "property", "Automobiles": "automobile", "Construction": "construction"}
OTHER = "Profit without other income (interest on deposits, one-off gains, less one-off costs)."
# why no year stands beside today's: figures/stock.py `compare`
CMP = {"parted": "a part of it left the company since", "loss": "it made a loss then", "shares": "over 10% new shares came since", "odd": "a one-off or an odd tax bends one of the two years",
       "quarter": "one quarter made most of a year\u2019s profit", "small": "its profit was too small then", "price": "it had no price then", "missing": "we do not have all of those quarters",
       "owners": "outside owners hold a part of it, and the results of then do not say how much was theirs"}
NOT_YET = "Not here yet"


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
    return f"{abs(v):.{digits}f}%"


def sg(v: float, digits: int = 0) -> str:
    r = round(v, digits)
    return ("+" if r > 0 else "\u2212" if r < 0 else "") + pc(v, digits)


def fine(v: float) -> str:
    return sg(v, 1 if abs(v) < 1 else 0)


def crore(v: float) -> str:
    return rup(v, 1 if v < 10 else 0) + CR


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


def moved(v: float) -> str:
    return "was level" if abs(v) < .05 else ("rose " if v > 0 else "fell ") + pc(v, 1 if abs(v) < 1 else 0)


def beside(a: float, b: float, name: str) -> str:
    """Said after "it rose 8%": the verb again only where the direction differs."""
    same = a * b > 0 and abs(b) >= .05 and abs(a) >= .05
    return f"{name} " + (moved(b).split(" ", 1)[1] if same else moved(b))


def up_down(v: float, since: str = " in a year") -> str:
    return "Level with a year ago" if abs(v) < .5 and since == " in a year" else ("Up " if v > 0 else "Down ") + pc(v) + since


def kind_of_day(larger: int) -> str:
    return "a calm day" if larger < 20 else "an ordinary day" if larger < 80 else "a large move" if larger < 97 else "a very large move"


def middle_of(sector: str, what: str) -> str:
    return f"the middle {BEFORE[sector]} {what}" if sector in BEFORE else f"the middle {what} of {sector.lower()}"


def quarter(end) -> str:
    return {3: "January to March", 6: "April to June", 9: "July to September", 12: "October to December"}[pd.Timestamp(end).month]


# ── the page ──────────────────────────────────────────────────────────────────

def words(f: SimpleNamespace) -> tuple[dict, dict | None]:
    """(W, RULES) of one share. `f`: name, who, d (what is drawn), price, lists, sector, pay, earn, paid, check, fill, decided, day, quarter ... (figures/stock.py)."""
    n = escape(f.name, quote=False)
    w: dict = {"name": f.name, "full": f.full, "on": f.on, "lender": f.earn["lender"] if f.earn else False, "young": False, "fresh": f.new, "stuck": False, "sector": middle_of(f.sector, "share"),
               "sec1": f.sector.lower(), "codes": f.codes, "notes": f.notes, "lasts": "", "back": "", "backhead": "", "divi": "", "small": "", "bank": None, "lend": "", "s3": "",
               "s8b": "", "h8b": "", "roc": "", "rochead": "", "rdhead": "", "cashhead": "", "lendhead": "", "t1": "", "band": "", "h2": "", "s2": "", "h6": "", "s6": ""}
    _price(w, f, n)
    rules = _rule(w, f, n)
    _place(w, f)
    _earns(w, f)
    _paid(w, f, n)
    _not_held(w, f)
    _ages(w, f)
    return w, rules


def _price(w: dict, f: SimpleNamespace, n: str) -> None:       # noqa: C901, PLR0912 - one share's price, from the headline to the picture
    p, em = f.price, f'<em class="li">{n}</em>' if f.on else n
    kind = f.who["kind"]
    field = f" NSE files it under {escape(f.field)}." if f.field else ""
    was = f" Until {day(f.was[2], year=True)} its code was {escape(f.was[0])}" + (f" and its name {escape(f.was[1], quote=False)}" if f.was[1] else "") + "; its older prices and results are counted here." if f.was else ""
    worth = f" The whole company costs <b>{rup(f.d['cap'])}{CR}.</b>" if f.d.get("cap") else ""
    if p is None:
        gone = kind == "gone"
        w["h1"] = f"{em}: <span>{'it is no longer listed on the NSE.' if gone else 'we have no price of it.'}</span>"
        w["intro"] = (field + was + (" It is listed on the NSE, but on none of our three lists, and we read the prices of those." if not gone else "")).strip()
        w.update(k1="No price here", l1="We read the prices of the shares on our three lists.", h1a="We have no price of it, so no picture stands here.", s1="", spanall="All", h3="")
        return
    ordinary = f" Half of its days move less than {p['ordinary']:.1f}%." if p["ordinary"] else ""
    today = p["last"] == f.day
    if today:
        m = p["move"]
        say = "unchanged" if m is None or abs(m) < .05 else sg(m, 1) + ("" if p["larger"] is None else f", {kind_of_day(p['larger'])} for it")
        w["h1"] = f"{em} closed at {price(p['close'])}. <span>{cap(say)}.</span>"
        if f.stuck:
            w["stuck"], v, u = True, f.stuck["traded"], f.stuck["usual"]
            w["h1"] = f"{em} is stuck at {price(p['close'])}. <span>{cap(say)}, at one price all day.</span>"
            w["band"] = f"<b>Stuck at its lowest allowed price since {day(f.stuck['since'])}.</b>" + ("" if v is None else f" {crore(v)} changed hands on {day(f.day)}" + (f", against {crore(u)} on a usual day before." if u else "."))
    elif kind == "gone":
        w["h1"] = f"{em} is no longer listed on the NSE. <span>Its last price: {price(p['close'])}, on {day(p['last'], True)}.</span>"
    else:
        w["h1"] = f"We have no price of {em} for {day(f.day)}. <span>Its last: {price(p['close'])}, on {day(p['last'], pd.Timestamp(p['last']).year != pd.Timestamp(f.day).year)}.</span>"
        w["band"] = f"<b>No price on {day(f.day)}.</b> Every price, change and line here is of {day(p['last'])} or before."
        w["asof"] = short_day(p["last"])
    w["intro"] = (field + was + worth + ordinary).strip()
    top, c = p["top"], p["close"]
    dn = (1 - c / top[0]) * 100
    high = dn < .05
    whole = f"Its highest close, {price(top[0])}, was "
    per = {r[0]: r for r in f.d["per"] if r[2] is not None}
    old = p["first"] != p["from"] and pd.Timestamp(p["first"]) < pd.Timestamp(p["last"]) - pd.Timedelta(days=31)
    below = pc(dn, 1 if dn < 1 or dn > 99 else 0)
    begin = f"; our prices begin in {month(p['from'])}" if not f.whole_life else ""
    if 12 in per:
        y = per[12]
        w["k1"] = up_down(y[2])
        w["l1"] = (f"The Nifty Total Market {moved(y[3])}. " if y[3] is not None else "") + (("It never closed higher" + (" since it was listed." if f.whole_life else ".")) if high else f"It stands {below} below its highest close.")
        long_ago = old and not high and pd.Timestamp(p["first"]) < pd.Timestamp(f.day) - pd.DateOffset(years=3)
        w["h1a"] = ("At its highest since it was listed." if f.whole_life else "At its highest close.") if high else f"Its price was first this high in {month(p['first'])}." if long_ago else f"{below} below its highest close."
        w["s1"] = ("" if high else whole + (f"on {day(top[1], True)}" if pd.Timestamp(top[1]) > pd.Timestamp(f.day) - pd.DateOffset(years=1) else f"in {month(top[1])}") + begin + ". ") + \
            (f"It stands {below} under it." if long_ago else f"The price was first this high in {month(p['first'])}." if old and not high else "")
        up, without = f.pay["year"][1:3] if f.pay else (None, None)
        if up is not None and without is not None and up - without >= 2:
            w["s1"] = w["s1"].strip() + f" With {rup(f.pay['year'][0], 0 if float(f.pay['year'][0]).is_integer() else 2)} of dividends the year is about {sg(up, 1)}."
        w["h3"] = f"{up_down(y[2])}." + (f" The market {moved(y[3])}." if y[3] is not None else "")
    else:
        since = "since it was listed" if f.whole_life else f"since {day(p['from'], True)}, the first price we have"
        ls = f.d["ch"]
        w["k1"] = ("Level" if abs(ls) < .5 else ("Up " if ls > 0 else "Down ") + pc(ls)) + (" " + since if f.whole_life else f" since {month(p['from'])}")
        w["l1"] = f"On {day(p['from'], True)}, at {price(f.d['c0'])}." + (f" The market: {fine(f.d['mk'])} in the same time." if f.d["mk"] is not None else "")
        w["h1a"] = w["k1"] + (f" in {month(p['from'])}." if f.whole_life else ".")
        w["s1"] = ("At its highest close." if high else whole + f"on {day(top[1])}.") + (f" The 200-day average begins after 160 sessions; it has {p['sessions']}." if p["sessions"] < 160 else "")
        m = f.d["per"][-1] if f.d["per"] else None
        w["h3"] = "" if m is None or m[2] is None else f"In {'a month' if m[0] == 1 else number(m[0]) + ' months'} it {moved(m[2])}" + (f", {beside(m[2], m[3], 'the market')}." if m[3] is not None else ".")
        w["s3"] = "The longer periods begin once it has traded so long." if m is not None and f.whole_life else ""
    w["s1"] = w["s1"].strip()
    w["spanall"] = "Since listing" if f.whole_life else "All we have" if p["sessions"] < 700 else "All"
    # 20 to 30% below the high of a year: what became of such shares
    fell, back = (1 - c / p["hi"][0]) * 100 if p["hi"] else 0, f.studies.get("back")
    if 20 <= fell < 30 and back and None not in back:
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
    return f" <b>The {sg(now)} {'shrinks' if less else 'grows'} even at the same price:</b> to {sg(a)} by {day(d1)} and {sg(b)} by {day(d2)}, because its own moves of a year ago leave the count."


def short_day(d) -> str:
    d = pd.Timestamp(d)
    return f'{d:%a} {d.day} {MONTHS[d.month - 1][:3]}<span class="wide"> {d.year}</span>'


# ── the rule ──────────────────────────────────────────────────────────────────

def _t(one: dict) -> str:
    return f"<b>The rule{LIST[one['k']].format(n=one['of'])}</b> {PAPER} "


def _held(x: dict, day_: str) -> str:
    """Which rule holds it, since when and what it has made of it."""
    gain = x["bought"][1] if x.get("bought") else None
    return _t(x) + f"<b>has held it since {day(x['since'], pd.Timestamp(x['since']).year != pd.Timestamp(day_).year)}</b>" + \
        (f", from {entry(x['bought'][0])}: {'level' if round(gain) == 0 else sg(gain)}. " if gain is not None else ". ")


def _goes(x: dict, f: SimpleNamespace) -> str:
    """When the rule sells a share that is not on its list any more."""
    return f"the rule sells it at the close of {day(f.fill)}" if x["plan"] == "sell" else f"at its check on {day(f.check)} the rule sells it"


def _rule(w: dict, f: SimpleNamespace, n: str) -> dict | None:       # noqa: C901, PLR0912, PLR0915 - one line on the page, each branch a state of the share
    p, check = f.price, day(f.check)
    at_next = f"the rule sells it at the close of {day(f.fill)}" if any(x["plan"] == "sell" for x in [*f.lists, *f.left]) else "the rule sells it at its next check" if f.left else "if it still is at the next check, the rule sells it"
    w["goes"], w["offlist"] = at_next, bool(f.left) and not any(x["held"] for x in f.lists)
    if not f.lists and f.left:
        x = f.left[0]
        w["rule"] = _held(x, f.day) + f"It is no longer {LEFT[x['k']]}: {_goes(x, f)}."
        w["norules"] = f"The rules look only at the shares of our three lists. It is no longer {LEFT[x['k']]}, so {_goes(x, f)}."
        w["rulehead"] = "One: it left its list, so it is sold."
        return None
    if not f.lists and f.unread and f.who["kind"] != "gone":
        w["rule"] = f"<b>Whether the rule holds it is not known just now:</b> {number(len(f.unread))} of our three lists could not be read, and {n} may be on {'it' if len(f.unread) == 1 else 'one of them'}."
        w["norules"] = "The list it may be on could not be read just now, so its rules are not shown."
        w["rulehead"] = "Not known just now."
        return None
    if not f.lists:
        w["rule"] = f"<b>The rule</b> {PAPER} <b>does not hold it, and cannot buy it:</b> it buys only from its three lists, and {n} is on none of them."
        w["norules"], w["rulehead"] = "The rules look only at the shares of our three lists; it is on none.", "None looks at it."
        return None
    one = next((x for x in f.lists if x["held"]), f.lists[0])
    r, c = one["at"], p["close"]
    lines = sorted([("high", r["high"]), ("averages", r["averages"])], key=lambda x: -(x[1] or 0))
    lines = [(k, v) for k, v in lines if v]
    say = {"high": "20% under its one-year high", "averages": "under both its averages, of 200 and 50 days"}
    too_new = p["sessions"] < 126
    at_check = f.decided and one["plan"]
    if one["held"]:
        head = _held(one, f.day)
        crossed = [v for k, v in lines if c < v]
        if at_check == "sell":
            tail = f"At its check on {day(f.day)} it did not pass: the rule sells it at the close of {day(f.fill)}."
        elif crossed and not f.decided:
            tail = f"{price(c)} is below <b>{line(crossed[0])}.</b> If it still is at the check on {check}, the rule sells it."
        else:
            place = f"now {nth(one['among'])}" if one["among"] else "now not among them"
            tail = (f"It stayed at the check of {day(f.day)}. " if f.decided else "") + f"At its check on {check} it sells " + ", ".join(f"below <b>{line(v)}</b> ({say[k]})" for k, v in lines) + \
                f", or past <b>{nth(one['buffer'])}</b> of those that pass; {place}."
        more = [x for x in f.lists if x["held"] and x is not one]
        w["rule"] = head + tail + "".join(f" The rule{LIST[x['k']].format(n=x['of'])} holds it too, since {day(x['since'])}{', and sells it' + (' too' if at_check == 'sell' else f' at the close of {day(f.fill)}') if f.decided and x['plan'] == 'sell' else ''}." for x in more) + \
            "".join(f" The rule{LIST[x['k']].format(n=x['of'])} holds it too; it is no longer {LEFT[x['k']]}, so {_goes(x, f)}." for x in f.left)
    elif f.left:
        x = f.left[0]
        w["rule"] = _held(x, f.day) + f"It is no longer {LEFT[x['k']]}: {_goes(x, f)}. The rule{' for the Nifty Total Market' if one['k'] == 'tm' else LIST[one['k']].format(n=one['of'])} does not hold it" + \
            (f" and buys it at the close of {day(f.fill)}." if at_check == "buy" else ".")
    elif too_new:
        w["rule"] = _t(one) + f"<b>cannot buy it yet.</b> It buys only what has a one-year high of at least 126 sessions. This share has {p['sessions']}: the first check it can pass is at the end of {month(f.first_check)}."
    else:
        fails = f.fails
        l5, l20 = f"<b>{line(r['e50'])}</b>" if r["e50"] else "not known yet", f"<b>{line(r['high'])}</b>" if r["high"] else "not known yet"
        if at_check == "buy":
            tail = f"At its check on {day(f.day)} {n} was among the best that pass: the rule buys it at the close of {day(f.fill)}."
        elif len(fails) == 2:
            tail = f"{n} fails both: the lines are {l5} and {l20}; it closed at {price(c)}."
        elif "high" in fails:
            tail = f"For {n} that high sets a line of {l20}; it closed at {price(c)}."
        elif fails:
            tail = f"For {n} the average is {l5}; it closed at {price(c)}."
        else:
            tail = f"{n} passes, {nth(one['among'])} of {one['pass']}; the next check is on {check}." if one["among"] else f"The next check is on {check}."
        w["rule"] = _t(one) + ("<b>does not hold it yet.</b> " if at_check == "buy" else "<b>does not hold it.</b> " if one["known"] else "<b>could not be read just now,</b> so whether it holds this share is not known. ") + "It buys the 20 best of those above their 50-day average and within 20% of their one-year high. " + tail
    away = lambda v: f"{pc((c / v - 1) * 100, 1 if abs(c / v - 1) < .01 else 0)} {'above' if c > v else 'below'}"  # noqa: E731
    sell = None
    if one["held"]:
        rows = {"high": ["Over 20% under its one-year high", lambda v: f"{pc((1 - v / c) * 100)} below the close" if c >= v else f"crossed: the close is {pc((1 - c / v * .8) * 100)} under the high"],
                "averages": ["Below both averages, of 200 and 50 days", lambda v: f"{pc((1 - v / c) * 100)} below the close" if c >= v else "crossed: the close is below both"]}
        sell = [[rows[k][0], line(v), rows[k][1](v)] for k, v in lines]
        sell.append([f"Past {nth(one['buffer'])} of those that pass", nth(one["buffer"]), "not among them now" if not one["among"] else f"{nth(one['among'])}, {one['buffer'] - one['among']} places away" if one["among"] <= one["buffer"] else f"crossed: it is {nth(one['among'])}"])
    elif f.left:
        sell = [[f"No longer {LEFT[f.left[0]['k']]}", "\u2013", _goes(f.left[0], f)]]
    dh = (1 - c / (r["high"] / .8)) * 100 if r["high"] else None
    buy = [["Above its 50-day average", line(r["e50"]) if r["e50"] else "\u2013", "it has too few sessions" if not r["e50"] else ("passes, " if "average" not in f.fails else "fails, ") + away(r["e50"])],
           ["Within 20% of its one-year high", "\u2013", f"needs 126 sessions, it has {p['sessions']}"] if dh is None or too_new else
           ["Within 20% of its one-year high", line(r["high"]), f"fails: it must rise {pc((r['high'] / c - 1) * 100, 1)}" if "high" in f.fails else "passes, at its high" if dh < .5 else f"passes, {pc(dh)} under it"]]
    if not one["held"] and not f.left:
        w["nobook"] = "It is not held, so none of the three selling rules looks at it." if one["known"] else "The shares the rule holds could not be read just now, so its three selling rules are not shown."
    return {"sell": sell, "buy": buy, "next": check, "pass": one["pass"], "of": one["of"], "small": one["k"] == "small"}


def _place(w: dict, f: SimpleNamespace) -> None:
    if not f.lists and f.unread and f.who["kind"] != "gone":
        w["h5"], w["s5"] = "Its place is not known just now.", "The list it may be on could not be read. Its price here is its own."
        w["notranked"], w["madehead"] = "The list it may be on could not be read just now.", "Not known just now."
        return
    if not f.lists:
        out = " We rank only shares on a list, so it has no score and no rank." + (f" Its price {'and its results here are' if f.d['q'] else 'here is'} its own." if f.price else "")
        w["h5"], w["s5"] = "It has no place: it is on none of our lists.", out.strip()
        w["notranked"], w["madehead"] = "It is on none of our lists, so it has no score and no rank.", "Not ranked."
        return
    one, sec, k = f.lists[0], f.d["sec"], f.lists[0]["k"]
    in_sec = f"{nth(sec[2])} of {sec[1]} in {f.sector.lower()}, where {'none passes' if not sec[3] else '1 passes' if sec[3] == 1 else str(sec[3]) + ' pass'}"
    by_all = f"{nth(one['place'])} {OF[k].format(n=one['of'])}"
    week = f.d["week"]
    if one["among"]:
        out = sum(1 for r in week if r[1] is None or r[1] > one["buffer"])
        w["h5"] = f"{nth(one['among'])} of the {one['pass']} that pass both filters."
        w["s5"] = cap(in_sec) + "." + (f" In {out} of {len(week)} weeks it stood outside {one['buffer']} or did not pass." if out and len(week) > 1 else f" In none of {len(week)} weeks did it stand outside {one['buffer']}." if len(week) > 1 else "")
        if f.still and k != "small":
            w["lasts"] = f"<b>How long a place lasts:</b> of the 100 best, {f.still[0]} are still there a month later, {f.still[1]} a year later."
        return
    if f.price["sessions"] < 126:
        w["h5"] = "It has a place, but cannot pass yet." if one["place"] else "It has no place yet."
        w["s5"] = (f"{by_all} by the score of the {number(len(f.d['per']))} period{'s' if len(f.d['per']) != 1 else ''} it has; {in_sec}. " if one["place"] else "") + f"To pass, a share needs a one-year high of at least 126 sessions; it has {f.price['sessions']}."
        return
    last = next((r for r in reversed(week) if r[1] is not None), None)
    ago = None if last is None else round((pd.Timestamp(f.day) - pd.Timestamp(last[0])).days / 7)
    if last is not None and ago <= 8:
        w["h5"] = f"{nth(last[1])} {'a week' if ago <= 1 else number(ago) + ' weeks'} ago, now not among those that pass."
        w["s5"] = "Those are the smaller companies that pass both filters." if k == "small" else "It does not pass both filters now."
    else:
        w["h5"] = "It has no place: it does not pass both filters."
        w["s5"] = f"On none of {len(week)} weekly closes did it pass both, so there is no place to draw." if last is None and len(week) > 1 else f"It last passed both in {month(last[0])}." if last is not None else ""
    w["lasts"] = f"<b>{by_all}</b> by the same score; {in_sec}." + (f" We have the list only since {MONTHS[pd.Timestamp(week[0][0]).month - 1]}." if k == "small" and week else "")


# ── its results ───────────────────────────────────────────────────────────────

def _earns(w: dict, f: SimpleNamespace) -> None:
    q, d = f.d["q"], f.d
    w["when"] = []
    if not q:
        w.update(k2="No results here", l2="We read the results of the shares on our lists.", h6="We have no results of it.", s6="Sales, profit and what stays of each \u20b9100 stand here once we read them.", res="We do not have it", agwhat="Nothing: we have no results of it")
        return
    b, a = q[-1], next((r for r in q if r["e"] == str(int(q[-1]["e"][:4]) - 1) + q[-1]["e"][4:]), None)
    end = b["e"]
    ttm = month(end)
    h = f.hundred
    if w["lender"]:
        g = None if a is None or not a["eps"] or not b["eps"] or a["eps"] <= 0 else (b["eps"] / a["eps"] - 1) * 100
        said = "from a loss" if a and a["eps"] is not None and a["eps"] <= 0 < (b["eps"] or 0) else "about the same" if g is not None and abs(g) < 2 else "a loss" if (b["eps"] or 0) <= 0 else None
        w["k2"] = (cap(said) if said else f"{pc(g)} {'more' if g > 0 else 'less'}") + (" for each share" if said != "a loss" else " in the last quarter") if g is not None or said else f"{price(b['eps'])} for each share" if b["eps"] else "Not comparable"
        w["l2"] = f"{quarter(end)}" + (" against a year before" if a else "") + f", as filed: {price(b['eps']) if b['eps'] is not None else 'not known'}" + (f" after {inr(a['eps'], 2)}." if a and a["eps"] is not None else ".")
        w["h6"] = f"{quarter(end)}: profit for each share " + ("up " + pc(g) if g is not None and g >= 2 and not said else "down " + pc(g) if g is not None and g <= -2 and not said else said or f"{price(b['eps'])}" if b["eps"] is not None else "is not known") + "."
        w["s6"] = ("On a year before, as filed. " if a else "As filed. ") + "Other income is part of a lender\u2019s business, so it stays in."
    elif h:
        keep = h[0][3]
        w["k2"] = f"Loses {RS}{round(-keep)} on each {RS}100 it sells" if keep <= -.5 else f"Keeps less than {RS}1 of each {RS}100 it sells" if keep < .5 else f"Keeps {RS}{round(keep)} of each {RS}100 it sells"
        w["h2"] = f"In a year its business {'loses' if keep <= -.5 else 'keeps'} {RS + str(round(abs(keep))) if abs(keep) >= .5 else 'less than ' + RS + '1'} {'on' if keep <= -.5 else 'of'} each {RS}100 it sells."
        w["s2"] = f"After all costs and tax, twelve months to {ttm}." + (f" The middle one of the {f.main}, lenders left out, keeps {RS}{f.keeps}." if f.keeps is not None else "")
    else:
        w["k2"] = f"{cap(number(len(q)))} quarter{'s' if len(q) != 1 else ''} of results" if len(q) < 4 else "The last quarter"
    rep, nxt = f.reported, f.next_result
    if rep:
        days = (pd.Timestamp(f.day) - pd.Timestamp(rep)).days
        w["when"].append(["Reported", "today" if days == 0 else f"{day(rep)}, {days} day{'s' if days != 1 else ''} ago"])
    else:
        w["when"].append(["Reported", "we do not have the day"])
    w["when"].append(["Next result", f"{day(nxt)}, announced" if nxt else f"by {day(f.due)}; not announced"])
    for at, what in f.ahead:
        if what != "results":           # the results stand in the line above
            w["when"].append([cap(what) + (" a share" if RS in what else ""), day(at) + (", for those who own it before" if "dividend" in what else "")])
    w["res"] = f"Quarter to {day(end, True)}" + (f", reported {day(rep, True)}" if rep else "; we do not have the day of the report")
    w["agwhat"] = ("The whole group." if d["group"] else "The company alone.") + " \u201c\u2013\u201d: we do not have it; \u201cone-off\u201d: not compared."
    w["rdhead"] = f"{NOT_YET}."
    w["rdnot"] = "It needs the day and the hour each result was filed. We have the day since November 2026 only, and not the hour, so we cannot say which session answered it."
    if not w["lender"]:
        w["rochead"], w["roc"] = f"{NOT_YET}.", "It needs what the company owns and owes at the end of each year. This site does not read those tables yet."


# ── what is paid ──────────────────────────────────────────────────────────────

def _paid(w: dict, f: SimpleNamespace, n: str) -> None:
    e, x = f.earn, f.paid
    mid = f.d.get("mid")
    about = f"{cap(middle_of(f.sector, 'company'))}: {round(mid)}." if mid else ""
    if f.pay and f.pay["year"][0] and f.price and f.price["close"]:
        paid, part = float(f.pay["year"][0]), float(f.pay["year"][0]) / f.price["close"] * 100
        if part >= 2:
            w["divi"] = f"<b>It paid {rup(paid, 0 if paid.is_integer() else 2)} a share in twelve months,</b> {part:.1f}% of today\u2019s price."
    if not e or not f.price:
        w.update(k3="Cannot be said", l3="It needs a price and a year\u2019s profit." if not f.price else "We have no results of it.", h8="What is paid for it cannot be said.", s8="It needs a price and a year\u2019s profit; " + ("we have no price of it." if not f.price else "we have no results of it."))
        return
    if f.who["kind"] == "gone":
        w.update(k3="Not counted", l3="It is no longer listed.", h8="What is paid for it is not counted any more.", s8="It is no longer listed, so there is no price of today to set against its profit.")
        return
    lender = w["lender"] or e["times_kind"] is not None
    t = e["times"] if lender else e["timesx"]
    filed = e["times"]
    if t is not None:
        w["k3"] = f"{round(t)} times a year\u2019s profit"
        if x.get("t"):
            gp, ge, gt = x["g"]
            two = x["when"] != "a year"
            w["l3"] = f"{cap(x['ago'])} {x['t'][0]}. {about}".strip()
            # "the rest" of the price's move only where the price went the profit's way and further
            rest = f", and yet the price {moved(gp)}." if ge * gp < 0 and abs(ge) >= 1 else f". The rest is a {'higher' if gt > 0 else 'lower'} price for that profit." if abs(ge) >= 1 and abs(gp) - abs(ge) > 3 else f", and the price {moved(gp)}."
            w["h8"] = f"Over {x['when']} it earns " + ("about the same" if abs(ge) < 1 else f"{pc(ge)} {'more' if ge > 0 else 'less'}") + rest
            w["s8"] = f"For each share{', as filed' if lender else ''}, four quarters to {MONTHS[pd.Timestamp(f.d['q'][-1]['e']).month - 1]} against the four " + (f"of two years before. One year cannot be compared: {CMP[x['why1']]}." if two else "before.")
        else:
            why = CMP[x["why"]]
            w["l3"] = (("" if lender else "Without other income. ") + (about or f"Not compared with a year ago: {why}.")).strip()
            w["h8"], w["s8"] = f"It costs {round(t)} times a year\u2019s profit.", f"Not compared with a year ago: {why}."
        w["h8b"] = f"{cap(middle_of(f.sector, 'company'))} costs {round(mid)} times." if mid else f"Now {round(t)} times."
        w["small"] = "Other income is a lender\u2019s or a holding company\u2019s business: the profit is as filed, and the times are the same as on the Screener." if lender else \
            OTHER + (f" With it, {n} costs {round(filed)} times, as on the Screener." if filed is not None else "")
        return
    why = e["times_wo"] if e["times_wo"] and not lender else str(e["times_why"] or "")
    if e["times_wo"] and not lender:
        w.update(k3="Not clear", l3=f"Without other income: {why}." + (f" As filed: {round(filed)} times." if filed else ""), h8="What is paid for its business is not clear.",
                 s8=f"Without other income its profit cannot be counted: {why}." + (f" As filed, with everything in it, the share costs {round(filed)} times a year\u2019s profit." if filed else ""), small=OTHER)
    elif why.startswith("not clear"):
        w.update(k3="Not clear", l3=f"{cap(why[11:])}.", h8="What is paid for it is not clear.", s8=f"{cap(why[11:])}, so a year\u2019s profit for each share cannot be told.")
    elif why == "loss" or e["loss_without_other"]:
        only = e["loss_without_other"] and why != "loss"
        w.update(k3="No times of profit", l3=("Without other income it made a loss." if only else "It made a loss over four quarters.") + (f" As filed: {round(filed)} times." if only and filed else ""),
                 h8="It made a loss: there are no times of profit.", s8=("The loss is of the business, without other income." if only else "The last four quarters together were a loss.") + (f" As filed, the share costs {round(filed)} times a year\u2019s profit." if only and filed else ""))
    elif "split off" in why:
        w.update(k3="Not shown", l3="A part of it left the company within the year.", h8="Not shown: a part of it left the company within the year.",
                 s8="Today\u2019s price is that of the smaller company; the profit of the last four quarters counts the part that left too. The times of a year\u2019s profit stand here once four quarters without it are filed.")
    elif why in ("fewer than four quarters", "a quarter is missing", "no results in our file"):
        row = f.d["row"]
        w.update(k3="Cannot be said yet", l3=f"We have {number(row)} quarter{'s' if row != 1 else ''} in a row. Four make a year\u2019s profit.", h8="Too early to say what is paid for it.",
                 s8=f"We have {number(row)} quarter{'s' if row != 1 else ''} in a row. Once there are four, the times of a year\u2019s profit stand here.")
    else:
        w.update(k3="Not shown", l3=f"{cap(why or 'we do not have it')}.", h8="What is paid for it cannot be said.", s8=f"{cap(why or 'we do not have it')}.")


# ── what this site does not hold ──────────────────────────────────────────────

def _not_held(w: dict, f: SimpleNamespace) -> None:
    if w["lender"]:
        w.update(k4="Not asked of a lender", l4="Money lent out is its trade. Loans that go bad: we do not have that figure yet.", h9="Of a lender this is another question.",
                 s9="Money lent out is its trade, so money in and out says nothing. How many of its loans go bad: we do not have that figure yet.", agcash="Not for a lender")
    else:
        w.update(k4=NOT_YET, l4="What came in and what went into buildings and machines: this site does not read it yet.", h9="Its money in and out is not here yet.",
                 s9="What came in, what went into buildings and machines, its loans and its money in the bank: the company files them twice a year, and this site does not read them yet.", agcash=NOT_YET)
    use, before = f.d["use"]
    use_ = f"{crore(use)} is traded on a usual day" if use is not None else ""
    w["k5"] = f"{crore(use)} a day" if use is not None else NOT_YET
    w["l5"] = ("is traded. " if use is not None else "What is traded on a day: we have it for the shares of our lists. ") + "Who holds it is not here yet."
    w["h11"] = "Who holds it is not here yet."
    w["s11"] = "Founders, foreign holders and Indian funds: the company files their shares every quarter, and this site does not read them yet."
    w["agown"] = NOT_YET
    if use is None:
        w["h12"], w["s12"] = "Whether it can be sold cannot be said.", "What is traded on a day: we have it for the shares of our three lists."
    else:
        head = "Hardly: " if use < 1 else "Only slowly: " if use < 5 else "It can be sold: "
        fresh = f.new and before is not None and before > 2 * use
        w["h12"] = head + use_ + (f", a year ago {inr(before, 0 if before >= 10 else 1)}." if before is not None and not f.new else f", in its first month {inr(before, 0 if before >= 10 else 1)}." if fresh else ".")
        w["s12"] = "Trading is heaviest in the first days after a listing, and then falls." if fresh else "The middle of the last 20 sessions."
        if before is not None and not f.new and use >= 4 * before:
            w["s12"] = f"That can go back: its trading grew {number(round(use / before)) + 'fold' if round(use / before) <= 12 else 'more than twelvefold'} in a year."
    if f.stuck:
        v, u = f.stuck["traded"], f.stuck["usual"]
        w["h12"] = "Hardly: it is stuck." if v is None else f"Hardly: {crore(v)} was traded on {day(f.day)}" + (f", against {crore(u)} on a usual day before." if u else ".")
        w["s12"] = "It changed hands at one price all day, the lowest allowed." + (f" After such a day {f.stuck['free']} of 100 shares were free the next day." if f.stuck["free"] else "")
    if f.limited:
        w["s12"] += " <b>The exchange has limited its trading:</b> every trade must be delivered, so it cannot be bought and sold on the same day."


def _ages(w: dict, f: SimpleNamespace) -> None:
    p, q = f.price, f.d["q"]
    w["agesum"] = (f"Prices {'of' if p['last'] == f.day else 'to'} {day(p['last'])}" if p else "No prices") + (f", profit to {MONTHS[pd.Timestamp(q[-1]['e']).month - 1]}." if q else ", no results.")
    w["agpx"] = f"Close of {day(p['last'], True)}" if p else "We have no price of it"
    if p is None:
        w["asof"] = None
        w["checks"] = "No prices to check"
        return
    miss, since = f.missing, pd.Timestamp(p["from"]) > pd.Timestamp(f.day) - pd.DateOffset(years=1)
    w["amiss"] = miss > 0        # the page opens the fold
    w["checks"] = (f"{p['sessions']} sessions" if since else "A close on every session of twelve months" if not miss else "Twelve months") + (f"; {miss} session{'s' if miss != 1 else ''} without a price" if miss else ", none missing" if since else "") + \
        (f"; {f.taken} taken into account" if f.taken else "; no split or new shares to adjust for")
