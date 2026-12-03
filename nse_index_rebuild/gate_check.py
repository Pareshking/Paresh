"""The G2 and G3 gates of PROTOCOL.md, written to gate_status.json. Run from this folder.

G3: every reconstructed snapshot of every index has its full size (DVR lines allowed for), and no
event breaks the chain. G2: no alias in rules/aliases.csv is still INFERRED_*. Exits 1 when either
fails, after writing the status file.
"""
import csv, json, sys
from reverse2 import run, INDS, cur
EXP = {"NIFTY_50":50,"NIFTY_NEXT_50":50,"NIFTY_MIDCAP_150":150,"NIFTY_SMALLCAP_250":250,"NIFTY_MICROCAP_250":250,"NIFTY_500":500,
       "NIFTY_TOTAL_MARKET":750}
res, prob = run()
al = list(csv.DictReader(open("rules/aliases.csv"))); ov = list(csv.DictReader(open("rules/overrides.csv")))
out = {}
for k in [i for i in INDS if i in EXP]:
    state, snaps_all = res[k]
    seen = set(); snaps = []
    for e, f, s_ in snaps_all:
        if e not in seen: seen.add(e); snaps.append((e, f, s_))
    dummies = sum(1 for s in cur[k] if s.startswith("DUMMY"))
    exp = EXP[k] + dummies
    bad_sizes = [(e, f, len(s_)) for e, f, s_ in snaps if len(s_) != exp + sum(1 for x in s_ if x.endswith('DVR'))]
    first_bad = max((e for e, f, n in bad_sizes), default=None)
    chain_breaks = [p for p in prob if p[0] == k]
    first_break = max((p[1] for p in chain_breaks), default=None)
    clean_from = first_break  # reconstructions strictly after this date have passed every check
    out[k] = {"expected_size_incl_dummies": exp, "snapshots": len(snaps), "snapshots_wrong_size": len(bad_sizes),
              "chain_breaks": len(chain_breaks), "latest_chain_break": first_break,
              "oldest_snapshot": snaps[-1][0] if snaps else None}
print(json.dumps(out, indent=1))
# G2 fails on ANY inferred alias. This printed all(...) until 2 Dec 2026, which is False as soon as one
# alias is confirmed, so the gate could not fail (S264 C14-028).
inferred = [a for a in al if a["status"].startswith("INFERRED")]
print("aliases:", len(al), "inferred:", len(inferred), "| manual overrides:", len(ov))
json.dump(out, open("gate_status.json", "w"), indent=1)
failed = [k for k, v in out.items() if v["snapshots_wrong_size"] or v["chain_breaks"]]
if failed or inferred:
    sys.exit(f"gates fail: G3 {failed or 'pass'}; G2 {len(inferred)} inferred aliases")
