"""S400: what kind of owner a company has, by its own filing (scripts/build_owner_kinds.py), and how the stock page says it. Companies and people here
do not exist. The rules: docs/archive/S359_COMPANIES/rules.md, O10 to O19, each with its opposite."""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from scripts import build_owner_kinds as b
from src.loaders import owner_kinds
from tests.test_s359_words import LAST, NOW, holds, words

ROOT = Path(__file__).resolve().parents[1]
LISTED = {b.plain(n): n.removesuffix(" Limited") for n in ("Alpha Industries Limited", "Bharat Power Corporation Limited", "Velvet Mills Limited")}
TABLE = {"person": "IndividualsOrHUF", "state": "CentralGovernmentOrStateGovernments", "india": "OthersIndianShareholders", "abroad": "OtherForeignShareholders"}


def filing(*who, company="Velvet Mills Limited", psu=False, behind=(), total=None, public=0) -> list[tuple]:
    """who: (table, name, % held[, the file's own word for it]); behind: (person, holder, from India); public: what the largest holder who is no promoter has."""
    out = [("NameOfTheCompany", "", "", "", company), ("WhetherTheListedEntityIsPublicSectorUndertaking", "", "", "", str(psu).lower())]
    for i, (table, name, part, *kind) in enumerate(who):
        at = f"{TABLE[table]}_Context{15 + i}"
        out += [("NameOfTheShareholder", "", "", at, name), ("ShareholdingAsAPercentageOfTotalNumberOfShares", "", "", at, str(part / 100))]
        if kind:
            out.append((f"CategoryOfOther{'Foreign' if table == 'abroad' else 'Indian'}Shareholders", "", "", at, kind[0]))
    for i, (person, holder, indian) in enumerate(behind):
        at = f"DetailsOfSBO{15 + i}"
        out += [("NameOfSignificantBeneficialOwners", "", "", at, person), ("NameOfRegisteredOwner", "", "", at, holder), ("NationalityOfSignificantBeneficialOwners", "", "", at, "India" if indian else "Any other")]
    if public:
        out += [("NameOfTheShareholder", "", "", "InsuranceCompanies_Context16", "Nova Insurance"), ("ShareholdingAsAPercentageOfTotalNumberOfShares", "", "", "InsuranceCompanies_Context16", str(public / 100))]
    all_ = sum(x[2] for x in who) if total is None else total
    return [*out, ("ShareholdingAsAPercentageOfTotalNumberOfShares", "", "", "ShareholdingOfPromoterAndPromoterGroupMember", str(all_ / 100))]


def kind(*who, **k) -> tuple[str, str]:
    r = b.kind_of(b.read(filing(*who, **k)), LISTED)
    return r["kind"], r["name"] or r["through"]


BODY, TRUST = "Bodies Corporate", "Trusts"
ONE, TWO, OTHER = ("person", "RAO RAVI VELU", 20), ("person", "Meena Velu", 15), ("person", "Arun Mathew", 15)


@pytest.mark.parametrize(("who", "k", "is_"), [
    ((("state", "PRESIDENT OF INDIA", 51),), {"psu": True}, ("government", "India")),
    ((("state", "Governor of Tamil Nadu", 35), ("india", "Tamilnadu Investment Corporation Limited", 5, BODY)), {}, ("government", "Tamil Nadu")),
    ((("india", "BHARAT POWER CORPORATION LIMITED", 55, BODY),), {"psu": True}, ("government", "Bharat Power Corporation")),       # the file says it is a public sector company
    ((("india", "BHARAT POWER CORPORATION LIMITED", 55, BODY),), {}, ("parent", "Bharat Power Corporation")),                       # and here it does not
    ((("state", "INDIAN WIDGETS CORPORATION LIMITED", 52, ), ("abroad", "Two Seas Limited", 15, BODY)), {"psu": True}, ("government", "Indian Widgets Corporation")),
    ((("state", "President of India", 45), ("india", "Zeta Insurance Limited", 49, BODY)), {"psu": True}, ("government", "India")),
    ((("state", "President of India", 0), ("india", "BHARAT POWER CORPORATION LIMITED", 55, BODY)), {"psu": True}, ("government", "India")),
    ((("abroad", "Meturit AG", 51, BODY), ("abroad", "Velvet Inc", 24, BODY)), {"company": "Velvet India Limited"}, ("parent", "Velvet Inc")),                       # the name a reader knows, not that of its holding company
    ((("abroad", "WIDGETS PLC", 50, BODY), ("abroad", "Widgets Overseas BV", 12, BODY)), {}, ("parent", "Widgets")),
    ((("abroad", "VELVET MILLS AG", 75, BODY),), {}, ("parent", "Velvet Mills AG")),                                                        # else it would read like the company itself
    ((("india", "Zeta Sons Private Limited", 72, BODY),), {}, ("parent", "Zeta Sons")),
    ((("india", "Zeta Sons Private Limited", 50, BODY), ONE), {}, ("parent", "Zeta Sons")),                                          # people beside it, a name behind it the file does not have
    ((("india", "Zeta Sons Private Limited", 30, BODY), ONE, OTHER), {}, ("persons", "")),                                           # people hold as much, and it is filed with them
    ((("india", "Zeta Sons Private Limited", 50, BODY),), {"behind": [("Ravi Velu", "ZETA SONS PVT. LTD.", True), ("Meena Velu", "Zeta Sons Private Limited", True)]}, ("family", "")),
    ((("abroad", "Zeta Holdings Ltd", 50, BODY),), {"behind": [("John Doe", "Zeta Holdings Ltd", False)]}, ("parent", "Zeta Holdings")),     # somebody abroad heads a parent abroad
    ((("abroad", "Zeta Holdings Ltd", 50, BODY),), {"behind": [("Ravi Velu", "Zeta Holdings Ltd", True)]}, ("person", "")),
    ((("india", "Alpha Industries Limited", 57, BODY), ("person", "Ravi Velu", 2)), {}, ("parent", "Alpha Industries")),            # listed: by its name, whoever owns it
    ((("india", "PSV FAMILY TRUST", 30, TRUST), ("person", "Ravi Velu", 4)), {}, ("family", "")),
    ((("india", "Zeta Foundation Trust", 30, TRUST),), {}, ("trust", "Zeta Foundation Trust")),
    ((("person", "ZETA TRUST represented by Ravi Velu, Meena Velu, Trustee", 54), ONE), {"behind": [("Ravi Velu", "ZETA TRUST", True), ("Meena Velu", "ZETA TRUST", True)]}, ("family", "")),        # a trust filed among the persons
    ((("person", "ZETA TRUST represented by Ravi Velu, Trustee", 54),), {}, ("trust", "Zeta Trust")),                                # and its trustee is not named on a page
    ((ONE, TWO), {}, ("family", "")),
    ((ONE, TWO), {"company": "Velu Mills Limited"}, ("family", "")),            # its name does not say that they founded it: a family may buy and rename
    ((ONE, OTHER), {}, ("persons", "")), ((ONE,), {}, ("person", "")),
    ((("person", "Jasbir Singh", 20), ("person", "Daljit Singh", 18)), {}, ("persons", "")),                                          # a name of millions is no family
    ((("india", "Velu Seeds Private Limited", 27, BODY), ("india", "Velu Grains Limited", 23, BODY), ("person", "Ravi Velu", 1), ("person", "Meena Velu", 1)), {"company": "Velu Mills Limited"}, ("family", "")),
    ((("abroad", "Two Seas Limited", 39, BODY), ONE, TWO), {}, ("together", "Two Seas; a family")),                                   # two kinds, neither with most of it
    ((("india", "Oil One Limited", 12.5, BODY), ("india", "Gas Two Limited", 12.5, BODY), ("india", "Coal Three Limited", 12.5, BODY)), {}, ("together", "Coal Three; Gas Two; Oil One")),
    ((("abroad", "Two Seas Limited", 30, BODY), ("person", "Ravi Velu", 15), ("person", "Meena Velu", 10)), {}, ("together", "Two Seas; a family")),
    ((("abroad", "Two Seas Limited", 30, BODY), ("abroad", "Three Hills Limited", 20, BODY), ("person", "Ravi Velu", 15), ("person", "Meena Velu", 10)), {}, ("unknown", "")),      # people and two companies
    ((("state", "Tamilnadu Industrial Development Corporation Ltd", 28), ("india", "Zeta Sons Private Limited", 21, BODY), ("india", "Zeta Investment Limited", 3, BODY)), {}, ("together", "the Government of Tamil Nadu; Zeta Sons")),
    ((("abroad", "Nitta Inc", 43, BODY), ("state", "KERALA STATE INDUSTRIAL DEVELOPMENT CORPORATION LTD", 32)), {"company": "Other Limited"}, ("together", "Nitta; the Government of Kerala")),      # over half of it is the company's: the State's third is none of its own
    ((("abroad", "Velu Overseas Limited", 30, BODY), ("person", "Ravi Velu", 15), ("person", "Meena Velu", 10)), {"company": "Velu Mills Limited"}, ("family", "")),
    ((("india", "Alpha Industries Limited", 8, BODY),), {}, ("small", "")), ((("india", "Alpha Industries Limited", 8, BODY),), {"public": 21.9}, ("owner", "Alpha Industries")),      # somebody else has a fifth: a large part is owned
    ((), {}, ("none", "")),
])
def test_the_filing_says_what_kind_the_owner_is(who, k, is_):
    assert kind(*who, **k) == is_


@pytest.mark.parametrize(("name", "own", "is_"), [
    ("TATA SONS PRIVATE LIMITED", "", "Tata Sons"), ("E.I.D.PARRY (INDIA) Limited", "", "E.I.D. Parry (India)"), ("SBFC Holdings PTE.LTD", "", "SBFC Holdings"), ("SKF Vertevo AB (Earstwhile SKF Interim AB)", "SKF India Limited", "SKF Vertevo"),
    ("GULF OIL INTERNATIONAL LIMITED", "", "Gulf Oil International"), ("KUBOTA CORPORATION, Japan", "", "Kubota Corporation"), ("Zeta Welfare Trust (through its trustee Ravi Velu)", "", "Zeta Welfare Trust"), ("Zeta Trust, acting through its trustees A and B", "", "Zeta Trust"), ("Trustee Services Limited", "", "Trustee Services"),
    ("John Cockerill SA (formerly Cockerill Maintenance SA)", "X", "John Cockerill"), ("SRI ABC MEDICAL CARE (INDIA) PVT. LTD.", "", "Sri ABC Medical Care (India)"),
    ("Siemens Aktiengesellschaft", "Siemens Limited", "Siemens AG"), ("Sagility B.V.", "Sagility Limited", "Sagility B.V."), ("CASTROL LIMITED", "Castrol India Limited", "Castrol Limited"), ("COLGATE-PALMOLIVE COMPANY", "", "Colgate-Palmolive Company"), ("UNILEVER PLC", "Hindustan Unilever Limited", "Unilever"), ("velvet mills ltd", "", "Velvet Mills")])
def test_a_name_reads_as_on_a_page(name, own, is_):
    assert b.tidy(name, LISTED, own) == is_


def test_a_file_in_hundredths_and_one_in_per_cent_say_the_same():
    lines = filing(ONE, TWO)
    per_cent = [(a, s, e, m, str(float(v) * 100) if a.startswith("Shareholding") else v) for a, s, e, m, v in lines]
    whole = ("ShareholdingAsAPercentageOfTotalNumberOfShares", "", "", "ShareholdingPatternMember")
    assert b.read([*lines, (*whole, "1")]) == b.read([*per_cent, (*whole, "100")]) and b.read(lines)["all"] == 35


@pytest.mark.parametrize(("holder", "filed"), [("Vama Sundari Investments (Delhi) Pvt. Ltd.", "Vamasundari Investment (Delhi)Private Limited"), ("QRG Holdings Limited", "QRG\nHolding Limited")])
def test_who_stands_behind_a_holder_is_found_under_another_spelling(holder, filed):
    assert kind(("india", holder, 50, BODY), behind=[("Ravi Velu", filed, False)])[0] == "person" and kind(("india", holder, 50, BODY), behind=[("Velu Family Trust", filed, True)])[0] == "family"


def test_no_private_name_and_no_lead_to_one_is_kept():
    r = b.row("AAA", "2026-09-30", "2026-10-14 10:00", filing(ONE, TWO), LISTED)
    assert set(r) == set(owner_kinds.COLUMNS) and not any(w in str(r).lower() for w in ("velu", "ravi", "meena"))


# ── the words ─────────────────────────────────────────────────────────────────

def whose(kind, name="", through="", part=50.0, all_=50.0) -> dict:
    return {"kind": kind, "name": name, "through": through, "part": part, "all": all_}


@pytest.mark.parametrize(("w", "founders", "head", "label"), [
    (whose("government", "India"), 51.0, "The Government of India holds 51 of 100 shares, as a year ago.", "Government"),
    (whose("government", "India", "Oil & Gas"), 51.0, "The Government of India, through Oil &amp; Gas, holds 51 of 100 shares", "Government"),
    (whose("government", "India", "Oil One", part=40.0), 51.0, "The Government of India, through Oil One, and others with it hold 51 of 100 shares", "Main owners"),
    (whose("government"), 51.0, "The Government holds 51", "Government"),
    (whose("parent", "Unilever"), 62.0, "Its parent company, Unilever, holds 62 of 100 shares", "Its parent"),
    (whose("parent", "Unilever", part=40.0), 62.0, "Its parent company, Unilever, and others with it hold 62 of 100 shares", "Main owners"),
    (whose("owner", "Zeta Sons"), 43.0, "Its main owner, Zeta Sons, holds 43 of 100 shares", "Main owner"),
    (whose("owner", "Zeta Sons", part=30.0), 43.0, "Its main owner, Zeta Sons, and others with it hold 43", "Main owners"),
    (whose("fund", "Zeta Capital"), 43.0, "A fund of Zeta Capital holds 43", "Main owner"),
    (whose("family"), 43.0, "The family that controls it holds 43", "The family"), (whose("family", part=40.0), 43.0, "The family that controls it, and others with it, hold 43", "Main owners"),
    (whose("family", "founding"), 43.0, "The founding family holds 43", "The family"), (whose("person", "founding", part=40.0), 43.0, "The founding family and others with it hold 43", "Main owners"),
    (whose("persons", "founders"), 43.0, "Its founders hold 43", "Founders"), (whose("persons", "founding families"), 43.0, "The founding families hold 43", "The families"),
    (whose("persons"), 43.0, "The persons who control it hold 43", "Main owners"),
    (whose("person"), 43.0, "The person who controls it holds 43", "Main owner"), (whose("trust", "Zeta Trust"), 43.0, "A trust, Zeta Trust, holds 43", "Main owner"),
    (whose("together", "the Government of Tamil Nadu; Zeta Sons"), 53.0, "The Government of Tamil Nadu and Zeta Sons together hold 53 of 100 shares", "Main owners"),
    (whose("together", "Two Seas; a family"), 53.0, "Two Seas and a family together hold 53", "Main owners"), (whose("together", "A; B & C; D; E"), 50.0, "Four companies together hold 50", "Main owners"),
    (whose("together", "the Velu family; A; B & C"), 53.0, "The Velu family, A and B &amp; C together hold 53", "Main owners"),         # not "three companies"
    (whose("together", "B & C; D"), 50.0, "B &amp; C and D together hold 50", "Main owners"),
    (whose("unknown"), 43.0, "The main owners hold 43", "Main owners"), (None, 43.0, "The main owners hold 43", "Main owners"),
    (whose("parent", "Zeta Sons"), 4.0, "The owners it names in its filings hold 4 of 100", "Named owners"),
])
def test_the_page_names_the_kind_and_else_the_main_owners(w, founders, head, label):
    got = words(holds(LAST, founders=founders), holds(NOW, founders=founders), whose=w)
    assert got["h11"].startswith(head) and got["owners"] == label


def test_where_nobody_has_a_tenth_no_one_owns_a_large_part():
    got = words(holds(LAST, founders=8.0), holds(NOW, founders=8.0), whose=whose("small", part=8.0, all_=8.0))
    assert got["h11"] == "No one owns a large part of it." and got["h11"] in got["l5"] and got["s11"].startswith("The owners it names in its filings hold 8 of 100 shares, as a year ago. ")
    assert words(holds(LAST, founders=8.0), holds(NOW, founders=8.0), whose=whose("owner", "Zeta Sons", part=8.0, all_=8.0))["h11"].startswith("The owners it names in its filings hold 8 of 100")       # somebody else may have a fifth
    assert words(holds(LAST, founders=8.0), holds(NOW, founders=12.0), whose=whose("small", part=8.0, all_=8.0))["h11"].startswith("The main owners hold 12 of 100")                 # the page's own count is the later one


def test_a_public_sector_bank_keeps_its_owner_without_a_filing():
    assert words(holds(LAST), holds(NOW), state=True)["h11"].startswith("The Government holds 50") and words(holds(LAST), holds(NOW), state=True, whose=whose("government", "India"))["h11"].startswith("The Government of India holds 50")


# ── the file ──────────────────────────────────────────────────────────────────

def test_the_file_goes_there_and_back_and_an_old_count_says_nothing(tmp_path):
    out = tmp_path / "kinds.csv"
    rows = [b.row(s, day, "2026-10-14", filing(("india", "Zeta Sons Private Limited", 72, BODY)), LISTED) for s, day in (("AAA", "2026-09-30"), ("NA", "2025-06-30"))]
    b.write(rows, out)
    b.write([b.row("AAA", "2026-12-31", "2027-01-14", filing(ONE, TWO), LISTED)], out)
    b.write([b.row("AAA", "2026-06-30", "2026-07-14", filing(("state", "President of India", 51)), LISTED)], out)          # an older count, read later, does not come back
    got = owner_kinds.rows(out).set_index("ticker")
    assert got.loc["AAA", "kind"] == "family" and got.loc["NA", "name"] == "Zeta Sons"
    assert set(owner_kinds.read(out, pd.Timestamp("2027-01-20"))) == {"AAA"} and not owner_kinds.read(tmp_path / "none.csv", pd.Timestamp("2027-01-20"))


def test_what_a_document_says_counts_while_the_filing_names_the_same_owner(monkeypatch):
    monkeypatch.setattr(owner_kinds, "KNOWN", {"AAA": ("people", "", "founders"), "BBB": ("BCP Topco", "fund", "Zeta Capital"), "DDD": ("unknown", "parent", "Zeta")})
    say = lambda t, k, n: [owner_kinds._known({"ticker": t, "kind": k, "name": n, "part": 1.0, "all": 2.0})[x] for x in ("kind", "name")]  # noqa: E731
    assert say("AAA", "family", "") == ["family", "founders"] and say("AAA", "parent", "Zeta Sons") == ["parent", "Zeta Sons"]
    assert say("BBB", "owner", "BCP Topco") == ["fund", "Zeta Capital"] and say("BBB", "owner", "Other") == ["owner", "Other"] and say("CCC", "person", "") == ["person", ""]
    assert owner_kinds._known({"ticker": "BBB", "kind": "owner", "name": "BCP Topco", "part": 1.0, "all": 2.0})["part"] == 2.0
    monkeypatch.setitem(owner_kinds.KNOWN, "EEE", ("Alpha", "parent+", "Alpha"))
    assert {k: v for k, v in owner_kinds._known({"ticker": "EEE", "kind": "owner", "name": "Alpha", "part": 1.0, "all": 2.0}).items() if k != "ticker"} == {"kind": "parent", "name": "Alpha", "part": 1.0, "all": 2.0}
    monkeypatch.setitem(owner_kinds.KNOWN, "FFF", ("Port One; Port Two", "government", "India<two of its ports"))
    got = owner_kinds._known({"ticker": "FFF", "kind": "together", "name": "Port One; Port Two", "through": "", "part": 1.0, "all": 2.0})
    assert [got[x] for x in ("kind", "name", "through", "part")] == ["government", "India", "two of its ports", 2.0]
    assert say("DDD", "unknown", "") == ["parent", "Zeta"] and say("DDD", "none", "") == ["none", ""]


def test_each_known_owner_has_its_sentence_in_the_record():
    text = (ROOT / "docs" / "archive" / "S359_COMPANIES" / "known_owners.md").read_text(encoding="utf-8")
    assert all(f"| {t} |" in text for t in owner_kinds.KNOWN)
    assert all(kind.rstrip("+") in ("", *owner_kinds.KINDS, "fund") and (seen != "people" or name in (owner_kinds.FOUNDERS, owner_kinds.FAMILY, owner_kinds.FAMILIES)) for seen, kind, name in owner_kinds.KNOWN.values())


def test_only_what_says_something_new_is_opened():
    held = pd.DataFrame([{"ticker": s, "all": a, "day": d} for s, a, d in (("SAME", 50.0, "2026-09-30"), ("SOLD", 50.0, "2026-09-30"), ("OLD", 50.0, "2025-12-31"), ("LATER", 50.0, "2027-01-05"))])
    filed = [{"symbol": s, "date": "31-DEC-2026", "broadcastDate": "14-JAN-2027 10:00:00", "xbrl": f"https://n/{s}.xml", "pr_and_prgrp": p} for s, p in (("SAME", "50.04"), ("SOLD", "41"), ("OLD", "50"), ("LATER", "30"), ("NEW", "60"), ("NOT_OURS", "60"))]
    assert [r["symbol"] for r in b.due(filed, held, ["SAME", "SOLD", "OLD", "LATER", "NEW"], pd.Timestamp("2027-01-15"))] == ["NEW", "SOLD", "OLD"]


def test_a_night_reads_the_changed_filing_and_keeps_the_rest(tmp_path, monkeypatch):
    from scripts import collect_owner_files as files
    from src.core import nse_web
    out = tmp_path / "kinds.csv"
    b.write([b.row(s, "2026-09-30", "2026-10-14", filing(ONE, TWO), LISTED) for s in ("AAA", "BBB")], out)
    lines = filing(("state", "President of India", 51))
    contexts = {x[3] for x in lines}
    xml = '<x xmlns:i="i">' + "".join(f'<context id="c{i}"><period><startDate>2026-10-01</startDate><endDate>2026-12-31</endDate></period>' + (f"<scenario><i:explicitMember>i:{at}</i:explicitMember></scenario>" if at else "") + "</context>" for i, at in enumerate(sorted(contexts)))
    xml += "".join(f'<i:{x[0]} contextRef="c{sorted(contexts).index(x[3])}">{x[4]}</i:{x[0]}>' for x in lines) + "</x>"

    class Site:
        def get(self, url, **_):
            listed = [{"symbol": s, "date": "31-DEC-2026", "broadcastDate": "14-JAN-2027 10:00:00", "xbrl": f"https://n/{s}.xml", "pr_and_prgrp": p} for s, p in (("AAA", "51"), ("BBB", "35"))]
            return type("R", (), {"status_code": 200, "content": xml.encode(), "json": lambda _: listed})()
    monkeypatch.setattr(nse_web, "session_for", lambda _: (Site(), "https://n"))
    monkeypatch.setattr(files.files, "companies", lambda: ["AAA", "BBB"])
    monkeypatch.setattr(files.files, "PAUSE", 0)
    monkeypatch.setattr(files, "read_bse", lambda *_: pytest.fail("NSE has both"))
    monkeypatch.setattr("src.core.market_time.ist_today", lambda: pd.Timestamp("2027-01-15").date())
    assert b.renew(out, 60) == 0
    got = owner_kinds.rows(out).set_index("ticker")
    assert got.loc["AAA", ["kind", "name", "day", "filed"]].tolist() == ["government", "India", "2026-12-31", "2027-01-14"] and got.loc["BBB", "kind"] == "family"
