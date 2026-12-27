# Work saved on 27 Dec 2026 (S342, S343): unfinished, not reviewed

Stopped at the user's word ("save everything including agents data"). Leads, not results, unless the [plan](../S342_PLAN_2026-12-27.md) says otherwise. Scripts are kept as `.py.txt`.

| Folder | What | State, and the next step |
|---|---|---|
| `payouts_since_2008/` | `payouts.csv`, `REPORT_2010.md` | 2010 to today closed. Next: causes of the 268 falls since 2008 (`falls_left.csv`, about 255 filings were read into the scratchpad), the write-up of 2008-2009 (IBSEC 2008-08-27 only), IGL 23 Mar 2020 |
| `payouts_2001_2009/` | `auto_2002_2004.csv`: a first automatic reading (`v`) of the 543 company-years without a dividend on record; `single.csv`: the 245 payouts to read again; `fallsv.csv`: falls to 2007 | The automatic readings are **not checked**. Next: check them, close the rest from BSE's scanned annual reports, then the falls |
| `early_reread/` | The check of the 244 payouts before 2010 | Done; figures in the plan |
| `price_file/` | Logs of old against new, `REPORT.md` | **In this branch since 27 Dec, switch off**, built again with the payouts of 2000-2008 and one formula. Next: the eight BSE codes to R2, then the merge after the freeze |
| `engine/` | Brief and first scripts of the Backtest options | `src/engine/backtest_options.py` begun. Next: go on by the brief, with after tax for any settings |

**The code of three local branches** is joined to this branch's history without changing its files. To go on: `git switch -c <name> <commit>`.

| Branch | Commit |
|---|---|
| `s342-one-file`, one price file | 6e0a1956689d29a084e92c1d5883b3d484833cd2 |
| `s343-engine-options`, Backtest options | e2d84683b196b2c5ffd3f399203d4a5cb0851153 |
| `s342-backtest-redesign`, the rejected preview (page on hold) | ccdedcf4d1d4958f696b7ffe09263c71870dd011 |

Not saved in the repo, as this one is public: downloaded reports, tables of other sites and price files. They are in the session's scratchpad (`s342/`, `s343/`, `onefile_work/`) while the container lives and can be downloaded again by the scripts.

**Merging back:** these commits already count as merged here while this branch kept its own files. So a plain merge of a branch that goes on from one of them **drops** its files. To go on: merge this branch into yours, restore your files from your own last commit, commit, then merge back. `s342-one-file` was done so on 27 Dec and is in, whole.
