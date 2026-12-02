# S264 audit evidence (2 Dec 2026)

The report is [`../CODE_AUDIT_2026-12-02.md`](../CODE_AUDIT_2026-12-02.md).

- `ALL_FINDINGS.tsv`: every finding, one row each. Columns: final severity after phase D, status, report group, category, `file:line`, the defect, the fix, how it was verified, and the verifier's verdict. The status column names the pull request that closed each finding (#757, #761, #763, #764 and the dead-CSS PR, read from their descriptions on 2 Dec 2026); `docs/TODO.md`'s S264 row holds the current state.
- `findings/<batch>.findings.md`: the full text of each finding: quoted code, executed proofs, impact, and what was not checked. `D2` holds the gap hunt; `X00` holds the cross-cutting mechanical findings.
- `coverage/<batch>.coverage_files.tsv`: each file's `lines_read` (1-N, checked against its real line count) and notes.
- `verdicts_lead.tsv`, `D1a.verdicts.tsv`, `D1b.verdicts.tsv`: the phase D verdict on every P0/P1 finding.
- `batches.tsv`: the 17 batches, with their file, line and symbol counts.

The per-symbol checklists, the mechanical passes (AST inventory, reachability, constants census, ruff and
vulture output, coverage) and the tools that produced them are not in `main`. They are in the commits of the
audit's pull request, under `audit_workspace/` at commit `45e664e` (the branch is restarted after the merge; GitHub
keeps the pull request's commits, so `git fetch origin pull/<PR>/head` and `git show 45e664e:audit_workspace/...` reach them).
