#!/usr/bin/env python3
"""cutday.py DAY OUT: the site as it stood on the evening of DAY (S423, PART3.md).

Copies the code of wpast and the data of tonight to OUT, cuts every file at DAY, writes OUT/serve (the published files), OUT/.rehearsal-sandbox and
OUT/cut_report.json (a line a file: how it was treated, rows, newest date). Nothing is made up: what cannot be had for DAY is taken away, or is a
stand-in that the report names. Codes of shares are those of today in every file, because all price files carry them so.
"""
from __future__ import annotations

import json
import re
import shutil
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

S = Path('/tmp/claude-0/s/023438141657/scratchpad')
CODE, DATA, FILES = S / 'wpast', S / 'audit2/site/data', S / 'audit2/files'
DAY, OUT = pd.Timestamp(sys.argv[1]), Path(sys.argv[2]).resolve()
assert str(OUT).startswith(str(S / 'past') + '/'), 'OUT must lie in past/'
LASTDAY = pd.Timestamp('2027-01-01')
T0 = time.time()
REPORT: list[dict] = []
iso = lambda d: f'{pd.Timestamp(d):%Y-%m-%d}'  # noqa: E731


def say(file: str, how: str, **more) -> None:
    REPORT.append({'file': file, 'how': how, **more})
    print(f'{time.time() - T0:5.0f}s  {file}: {how} ' + ' '.join(f'{k}={v}' for k, v in more.items()), flush=True)


# ── the copy ──────────────────────────────────────────────────────────────────
if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir(parents=True)
for name in ('src', 'static', 'scripts', 'r2', '.streamlit', 'nse_index_rebuild', 'cloudflare'):
    shutil.copytree(CODE / name, OUT / name)
for name in ('app.py', 'requirements.txt', 'ruff.toml'):
    shutil.copy2(CODE / name, OUT / name)
(OUT / '.streamlit/secrets.toml').write_text('NEW_LOOK = "on"\nOWNER_KEY = "test-key-local"\n')
shutil.copytree(DATA, OUT / 'data')
(OUT / '.rehearsal-sandbox').write_text(f'S423: the site as of {iso(DAY)}; its data/ is scratch, never committed.\n')
(OUT / 'serve').mkdir()
D, SERVE = OUT / 'data', OUT / 'serve'
sys.path.insert(0, str(OUT))            # the site's own functions, of the copy
sys.dont_write_bytecode = True


def gone(rel: str, why: str) -> None:
    (D / rel).unlink(missing_ok=True)
    say(rel, 'taken away', why=why)


def csv_cut(rel: str, col: str, until=None, **kw) -> pd.DataFrame:
    """Rows with `col` up to `until` (DAY); the text of every other cell stays as it is."""
    d = pd.read_csv(D / rel, dtype=str, keep_default_na=False, **kw)
    keep = d[d[col].str[:10] <= iso(until or DAY)]
    keep.to_csv(D / rel, index=False, lineterminator='\n')
    say(rel, f'cut by {col}', rows=f'{len(d)}->{len(keep)}', newest=keep[col].max() if len(keep) else None)
    return keep


# ── the closes: sessions, codes ───────────────────────────────────────────────
long_close = pd.read_parquet(FILES / 'nse_long_close.parquet')
long_value = pd.read_parquet(FILES / 'nse_long_value.parquet')
long_close.index, long_value.index = pd.DatetimeIndex(long_close.index), pd.DatetimeIndex(long_value.index)
assert DAY in long_close.index, f'{iso(DAY)} was no session'
SESS = long_close.index[long_close.index <= DAY]
before = lambda n: SESS[-1 - n]  # noqa: E731

from src.loaders import nse_identity  # noqa: E402

ch = nse_identity.symbol_changes(CODE / 'data/reference/nse/symbolchange.csv')
later = ch[(ch['date'] > DAY) & (ch['old'] != ch['new'])].sort_values('date', kind='stable')


def today_code(code: str) -> str:
    """The code of today of a share that had `code` on DAY: the exchange's changes after DAY, each only forward in time."""
    at = DAY
    for _ in range(9):
        step = later[(later['old'] == code) & (later['date'] > at)]
        if step.empty:
            return code
        code, at = step['new'].iloc[0], step['date'].iloc[0]
    return code


RENAME = {o: today_code(o) for o in later['old'].unique()}
RENAME = {o: n for o, n in RENAME.items() if o != n}
code_of = lambda s: RENAME.get(s, s)  # noqa: E731

lc, lv = long_close.loc[:DAY], long_value.loc[:DAY]
twice = [o for o, n in RENAME.items() if o in lc.columns and n in lc.columns]       # the long file carries such a share under both codes
lc, lv = (f.drop(columns=[c for c in twice if c in f.columns]).rename(columns=RENAME) for f in (lc, lv))
lc = lc.loc[:, lc.notna().any()]
lv = lv[[c for c in lv.columns if c in lc.columns]]
lc.to_parquet(SERVE / 'nse_long_close.parquet')
lv.to_parquet(SERVE / 'nse_long_value.parquet')
say('serve/nse_long_close.parquet, _value', 'cut', shares=f'{long_close.shape[1]}->{lc.shape[1]}', sessions=len(lc))
r = json.loads((FILES / 'nse_long_report.json').read_text())
r.update(symbols_wanted=lc.shape[1], symbols_priced=lc.shape[1], sessions=len(lc), last_session=iso(DAY))
(SERVE / 'nse_long_report.json').write_text(json.dumps(r, indent=1))
say('serve/nse_long_report.json', 're-dated; its lists of renames and corrections are those of today')
for f in ('nse_early_close.parquet', 'nse_early_value.parquet', 'nse_early_report.json'):
    (SERVE / f).symlink_to(FILES / f)
say('serve/nse_early_*', 'as they are (they end in 2009)')
t = pq.read_table(FILES / 'own_test_tables.parquet')
meta = dict(t.schema.metadata)
t = t.filter(pc.less_equal(t['date'], pa.scalar(DAY.to_pydatetime(), t['date'].type)))
pq.write_table(t.replace_schema_metadata({**meta, b'through': iso(DAY).encode()}), SERVE / 'own_test_tables.parquet')
say('serve/own_test_tables.parquet', 'cut', rows=t.num_rows)

# the exchange's raw rows, for the site's own builders and for the second count; codes of today
pack = pq.read_table(FILES / 'nse_raw_pack.parquet', filters=[('date', '<=', DAY)])
sym = pack['symbol'].combine_chunks().dictionary_encode()
names = pa.array([code_of(x) for x in sym.dictionary.to_pylist()])
pack = pack.set_column(pack.schema.get_field_index('symbol'), 'symbol', pa.DictionaryArray.from_arrays(sym.indices, names).cast(pa.large_string()))
pq.write_table(pack, OUT / 'pack.parquet', compression='zstd', compression_level=1)
say('pack.parquet', 'NSE raw rows to DAY, for the builders; deleted by day.sh', rows=pack.num_rows)

from src.loaders.nse_adjusted import PRICE_SERIES  # noqa: E402

START27 = DAY - pd.DateOffset(months=27)
raw = pack.filter(pc.greater_equal(pack['date'], pa.scalar(START27.to_pydatetime(), pack['date'].type))).to_pandas()
del pack, sym
raw['date'] = pd.to_datetime(raw['date'])
raw = raw[raw['date'].isin(SESS) & raw['series'].isin(PRICE_SERIES)]
# a rename of these months that was made by DAY: the rows from before it stand under the older code
past = ch[(ch['date'] <= DAY) & (ch['date'] > START27) & (ch['old'] != ch['new'])].sort_values('date', kind='stable')
for x in past.itertuples():
    old_rows = (raw['symbol'] == x.old) & (raw['date'] < x.date)
    if old_rows.any():
        raw.loc[old_rows, 'symbol'] = code_of(x.new)
raw['rank'] = raw['series'].map({s: i for i, s in enumerate(PRICE_SERIES)}).astype(int)
raw = raw.sort_values('rank', kind='stable').drop_duplicates(['date', 'symbol'])
wide = {c: raw.pivot(index='date', columns='symbol', values=c).sort_index() for c in ('close', 'volume')}
rc, rvol = wide['close'], wide['volume']        # as printed, a column a share

# ── the lists of companies on DAY ─────────────────────────────────────────────
from src.engine.index_universe import index_history  # noqa: E402
from src.engine.membership import members_on  # noqa: E402

full = json.loads((DATA / 'membership_history.json').read_text())
alias = {o: a['new_symbol'] for o, a in full['aliases'].items()}
now_code = lambda s: code_of(alias.get(s, s))  # noqa: E731  (the history keeps the old code of a share that left before it was renamed)


def timeline(sub: dict) -> dict:
    """A timeline under today's codes, without the changes after DAY."""
    have = {now_code(s) for s in sub['baseline']['symbols']}
    out, out_changes = {**sub, 'baseline': {'date': sub['baseline']['date'], 'symbols': sorted(have)}}, []
    for c in sub.get('changes') or []:
        if c['date'] > iso(DAY):
            break
        new = (have | {now_code(s) for s in c['added']}) - ({now_code(s) for s in c['removed']} - {now_code(s) for s in c['added']})
        if new != have:
            out_changes.append({'date': c['date'], 'added': sorted(new - have), 'removed': sorted(have - new)})
        have = new
    out['changes'] = out_changes
    return out


for k in ('nifty_50', 'nifty_500', 'nifty_total_market'):
    assert members_on(index_history(k, full), DAY, canonical=True), f'no members of {k} on DAY'
inds = {k: timeline(v) for k, v in full['indices'].items() if v['baseline']['date'] <= iso(DAY)}
for k in inds:
    a, b = {now_code(s) for s in members_on(index_history(k, full), DAY, canonical=True)}, members_on(index_history(k, {**full, 'indices': inds, 'aliases': {}}), DAY)
    assert a == b, (k, sorted(a ^ b)[:10])
MEM = {k: members_on(index_history(k, {**full, 'indices': inds, 'aliases': {}}), DAY) for k in inds}
M750 = MEM['nifty_total_market']
assert all(s in lc.columns and pd.notna(lc.at[DAY, s]) for s in M750), [s for s in M750 if s not in lc.columns or pd.isna(lc.at[DAY, s])]
month_end = SESS[SESS < DAY.to_period('M').start_time][-1]              # the close that signals this month's book

eq = pd.read_csv(DATA / 'reference/nse/equity_l.csv', dtype=str, keep_default_na=False)
eq.columns = [c.strip() for c in eq.columns]
eq['first'] = pd.to_datetime(eq['DATE OF LISTING'].str.strip(), format='mixed', dayfirst=True)
early_row = eq[eq['first'] <= DAY]
known_of = eq.drop_duplicates('SYMBOL').set_index('SYMBOL')
lists = {n: pd.read_csv(DATA / f'indices/ind_{n}.csv', dtype=str, keep_default_na=False) for n in ('niftytotalmarket_list', 'nifty1000_list', 'nanocap_list')}
rows_today = pd.concat([lists['niftytotalmarket_list'], lists['nifty1000_list']]).drop_duplicates('Symbol').set_index('Symbol')
cls = pd.read_csv(DATA / 'reference/nse_classification.csv', dtype=str, keep_default_na=False).set_index('Symbol')
hist_ind = pd.read_csv(DATA / 'reference/historical_industries.csv', dtype=str, keep_default_na=False).drop_duplicates('NSE_SYMBOL').set_index('NSE_SYMBOL')
acts = pd.read_parquet(FILES / 'nse_actions_pack.parquet')
security = acts.sort_values('date').drop_duplicates('symbol', keep='last').set_index('symbol')['security'].astype(str)
no_industry = []


def row_of(s: str) -> dict:
    if s in rows_today.index:
        x = rows_today.loc[s]
        return {'Company Name': x['Company Name'], 'Industry': x['Industry'], 'Symbol': s, 'Series': x['Series'] or 'EQ', 'ISIN Code': x['ISIN Code']}
    old = next((o for o, n in {**alias, **RENAME}.items() if n == s), s)
    name = known_of['NAME OF COMPANY'].get(s) or security.get(s) or security.get(old) or s
    ind = (cls['Sector'].get(s) or hist_ind['SECTOR'].get(s) or '').replace(',', '')
    if not ind:
        no_industry.append(s)
    return {'Company Name': name, 'Industry': ind or 'Diversified', 'Symbol': s, 'Series': 'EQ', 'ISIN Code': known_of['ISIN NUMBER'].get(s, '')}


def put_list(file: str, members) -> None:
    pd.DataFrame([row_of(s) for s in sorted(members)]).to_csv(D / f'indices/{file}.csv', index=False, lineterminator='\n')
    say(f'indices/{file}.csv', 'members of DAY from the membership history', n=len(members))


for file, k in (('ind_nifty50list', 'nifty_50'), ('ind_niftynext50list', 'nifty_next_50'), ('ind_niftymidcap150list', 'nifty_midcap_150'), ('ind_niftysmallcap250list', 'nifty_smallcap_250'),
                ('ind_nifty500list', 'nifty_500'), ('ind_niftymicrocap250_list', 'nifty_microcap_250'), ('ind_niftytotalmarket_list', 'nifty_total_market')):
    put_list(file, MEM[k])
if no_industry:
    say('indices/*', "no industry held for shares that left the exchange: written as 'Diversified'", shares=' '.join(sorted(set(no_industry))))

# ── the store: daily closes for fifteen months, weekly before, as the published one has them ───────────────────────────────────────────
store = pd.read_parquet(FILES / 'screener_prices.parquet')
sc, sv = (store.xs(f, axis=1, level=-1) for f in ('Close', 'Volume'))
sc.index = sv.index = pd.DatetimeIndex(sc.index).normalize()
drop = [o for o, n in RENAME.items() if o in sc.columns and n in sc.columns]
sc, sv = (f.drop(columns=drop).rename(columns=RENAME) for f in (sc, sv))
DAILY = DAY - pd.DateOffset(months=15)
days = SESS[SESS >= DAILY]
index = sc.index[sc.index <= DAY].union(days)
index = index[index.isin(SESS) | (index < DAILY)]
newc, newv = sc.reindex(index), sv.reindex(index)
from src.loaders import nse_bundle  # noqa: E402

# The pack was stored with day and month exchanged in many rows; the site mends them on reading (nse_bundle.repair_swapped_dates). What its window
# of 120 days cannot tell is told here by the exchange's yearly list (data/nse_prices/actions.parquet), then by the last day the row was still listed.
acts = nse_bundle.repair_swapped_dates(acts)
acts['ex_date'], acts['date'] = pd.to_datetime(acts['ex_date']), pd.to_datetime(acts['date'])
true_days = pd.read_parquet(DATA / 'nse_prices/actions.parquet')
true_days = set(zip(true_days['symbol'], true_days['kind'], pd.to_datetime(true_days['ex_date'])))
odd = acts[(acts['date'] > pd.Timestamp('2023-01-01')) & (acts['ex_date'].dt.day <= 12) & (acts['ex_date'].dt.day != acts['ex_date'].dt.month)]
last_listed = odd.groupby(['symbol', 'purpose', 'ex_date'])['date'].transform('max')
turned = pd.to_datetime({'year': odd['ex_date'].dt.year, 'month': odd['ex_date'].dt.day, 'day': odd['ex_date'].dt.month})
in_list = [(a, k, d) in true_days for a, k, d in zip(odd['symbol'], odd['kind'], odd['ex_date'])]
turned_in_list = [(a, k, d) in true_days for a, k, d in zip(odd['symbol'], odd['kind'], turned)]
fix = ~np.array(in_list) & (np.array(turned_in_list) | ((odd['ex_date'] - last_listed).dt.days > 25).to_numpy() & ((turned - last_listed).dt.days.between(-3, 5)).to_numpy())
acts.loc[odd.index[fix], 'ex_date'] = turned[fix]
say('nse_actions_pack.parquet', 'dates with day and month exchanged, turned back beyond what the site mends itself', rows=int(fix.sum()))
split_days = acts[acts['kind'].isin(['split', 'bonus', 'consolidation', 'demerger', 'rights'])].assign(symbol=lambda a: a['symbol'].map(code_of)).groupby('symbol')['ex_date'].agg(lambda x: sorted(set(pd.to_datetime(x))))
filled = jumps = guess = 0
unfilled = []
window = SESS[SESS >= sc.index[sc.index <= DAILY][-9]]
pos = {d: i for i, d in enumerate(window)}
for s in newc.columns:
    if s not in rc.columns:
        continue
    N = rc[s].reindex(window).to_numpy(float)
    vol = rvol[s].reindex(window).to_numpy(float)
    st = sc[s].dropna()
    st = st[st.index.isin(long_close.index)]
    # the store over the printed close at each day both have: what later splits and free shares have taken out. Constant between two such days.
    after = st[st.index > DAY]
    have = st[(st.index <= DAY) & (st.index >= window[0])]
    have = have[[pd.notna(N[pos[d]]) for d in have.index]]
    k = pd.Series([v / N[pos[d]] for d, v in have.items()], index=have.index)
    k_next = None
    if len(after) and after.index[0] - DAY <= pd.Timedelta(days=12):
        d = after.index[0]
        # the printed close of that later day is read for one thing only: whether a split lies between it and DAY
        p = long_close.at[d, s] if s in long_close.columns else np.nan
        q = long_close.at[DAY, s] if s in long_close.columns else np.nan
        k_next = float(after.iloc[0]) * (q / p) / N[pos[DAY]] if pd.notna(p) and pd.notna(q) and pd.notna(N[pos[DAY]]) else None
    if k.empty and k_next is None:
        if pd.notna(rc.at[DAY, s]):
            unfilled.append(s)
        continue
    K = np.full(len(window), np.nan)
    marks = [(pos[d], v) for d, v in k.items()]
    if k_next is not None:
        marks.append((len(window) - 1, k_next))
    elif marks:
        marks.append((len(window) - 1, marks[-1][1]))
    K[:marks[0][0] + 1] = marks[0][1]
    for (i, a), (j, b) in zip(marks[:-1], marks[1:]):
        if abs(a / b - 1) < .02:
            K[i:j + 1] = a
            K[j] = b
            continue
        jumps += 1
        ex = [d for d in split_days.get(s, []) if window[i] < d <= window[j]]
        if ex:
            at = pos.get(ex[-1]) or int(window.searchsorted(ex[-1]))
        else:                       # no action listed: the day whose printed change is nearest to the step
            guess += 1
            with np.errstate(all='ignore'):
                step = np.abs(np.log(N[i + 1:j + 1] / N[i:j]) - np.log(a / b))
            at = i + 1 + int(np.nanargmin(step)) if np.isfinite(step).any() else j
        K[i:at], K[at:j + 1] = a, b
    add = pd.Series(N * K, index=window).reindex(index)
    addv = pd.Series(vol / K, index=window).reindex(index)
    miss = newc[s].isna() & add.notna() & (index >= DAILY)
    newc.loc[miss, s] = add[miss]
    newv.loc[miss, s] = addv[miss]
    filled += int(miss.sum())
lack = sorted(s for s in M750 if s not in newc.columns or pd.isna(newc.at[DAY, s]))
more_c, more_v = {}, {}
for s in lack:                      # members of DAY the store of today no longer holds: the exchange's long file
    c = lc[s].reindex(index)
    weekly = index[index < DAILY]
    more_c[s] = c
    more_v[s] = (lv[s].reindex(index) * 1e7 / c) if s in lv.columns else c * np.nan
newc = pd.concat([newc.drop(columns=[s for s in lack if s in newc.columns]), pd.DataFrame(more_c, index=index)], axis=1)
newv = pd.concat([newv.drop(columns=[s for s in lack if s in newv.columns]), pd.DataFrame(more_v, index=index)], axis=1)
keep = [s for s in newc.columns if newc[s].notna().any()]
newc, newv = newc[keep], newv[keep]
out = pd.concat({'Close': newc, 'Volume': newv}, axis=1).swaplevel(axis=1)
out = out[[(s, f) for s in keep for f in ('Close', 'Volume')]]
out.columns.names = store.columns.names
out.to_parquet(SERVE / 'screener_prices.parquet')
assert all(pd.notna(newc.at[DAY, s]) for s in M750)
say('serve/screener_prices.parquet', "cut; the days of the fifteen months before DAY that today's store holds weekly are the exchange's printed closes brought to the store's own level (volume: NSE alone)",
    shares=f'{sc.shape[1]}->{len(keep)}', cells_filled=filled, steps=jumps, steps_without_an_action=guess, on_day=int(newc.loc[DAY].notna().sum()),
    members_from_the_long_file=' '.join(lack), left_without=' '.join(unfilled[:20]))
ON_DAY = set(newc.columns[newc.loc[DAY].notna()])

# ── the closes of the exchange the site reads (raw, 27 months) ────────────────
want = ON_DAY | set(lc.columns)
closes = rc[[c for c in rc.columns if c in want]]
if DAY >= pd.Timestamp('2026-01-01'):       # the published file as it is, where it reaches back far enough
    pub = pd.read_parquet(FILES / 'nse_closes.parquet').loc[:DAY]
    pub.index = pd.DatetimeIndex(pub.index)
    both_codes = {n: pub[o] if n not in pub.columns else pub[n].combine_first(pub[o]) for o, n in RENAME.items() if o in pub.columns}
    pub = pub.drop(columns=[c for c in {*both_codes, *RENAME} if c in pub.columns])
    pub = pd.concat([pub, pd.DataFrame(both_codes, index=pub.index)], axis=1)
    pub = pub.loc[:, pub.notna().any()]
    same = pub.columns.intersection(closes.columns)
    gap = ((pub[same] - closes[same].reindex(pub.index)).abs() > .01).sum().sum()
    say('nse_closes check', 'published file beside the one made from the raw rows', cells_apart=int(gap), only_published=' '.join(pub.columns.difference(closes.columns)[:10]))
    closes = pub
closes.astype('float64').to_parquet(D / 'nse_prices/closes.parquet')
say('nse_prices/closes.parquet', 'the exchange closes as printed' + (', the published file cut' if DAY >= pd.Timestamp('2026-01-01') else ', 27 months made from its raw rows as the site makes them'), shares=closes.shape[1], since=iso(closes.index[0]))

# splits, dividends and the like, known by DAY
acts['symbol'] = acts['symbol'].map(code_of)
acts['ex_date'] = pd.to_datetime(acts['ex_date'])
told = acts[(acts['date'] <= DAY) | (acts['ex_date'] <= DAY)]
told = told[(told['ex_date'] >= closes.index[0]) & (told['ex_date'] <= DAY + pd.Timedelta(days=60))]
own = pd.read_parquet(DATA / 'nse_prices/actions.parquet')
own['symbol'], own['ex_date'] = own['symbol'].map(code_of), pd.to_datetime(own['ex_date'])
own = own[(own['ex_date'] <= DAY) & (own['ex_date'] >= pd.Timestamp('2024-10-04'))]
from scripts.sync_nse_prices import keep_actions  # noqa: E402

today_fv = {s: float(v) for s, v in zip(eq['SYMBOL'].str.strip(), pd.to_numeric(eq['FACE VALUE'], errors='coerce')) if v > 0}
new = told if own.empty else told[(told['ex_date'] < pd.Timestamp('2024-10-04')) | (told['ex_date'] > DAY)]
new = keep_actions(new.assign(face_value=np.nan)[new['series'].isin(['EQ', 'BE'])], set(closes.columns), today_fv)
own = pd.concat([own, new], ignore_index=True) if len(own) else new
own = own.drop_duplicates(['symbol', 'kind', 'ex_date', 'purpose']).sort_values(['ex_date', 'symbol'], kind='stable').reset_index(drop=True)
own.to_parquet(D / 'nse_prices/actions.parquet')
say('nse_prices/actions.parquet', "cut; before October 2024 from the exchange's own daily lists", rows=len(own), newest=iso(own['ex_date'].max()))
x = pd.read_parquet(D / 'nse_prices/full_extra.parquet')
x[x['date'] <= DAY].to_parquet(D / 'nse_prices/full_extra.parquet')
n = json.loads((D / 'nse_prices/notes.json').read_text())
n['renames'] = {o: a for o, a in n['renames'].items() if o not in RENAME}
for a in n['renames'].values():
    a['new_symbol'] = code_of(a['new_symbol'])
n['corrections'] = [{**c, 'symbol': code_of(c['symbol'])} for c in n['corrections'] if c['before'] <= iso(DAY)]
n['special_sessions'] = {d: w for d, w in n['special_sessions'].items() if d <= iso(DAY + pd.Timedelta(days=30))}
(D / 'nse_prices/notes.json').write_text(json.dumps(n, indent=1))
say('nse_prices/notes.json, full_extra.parquet', 'cut', corrections=len(n['corrections']), renames=len(n['renames']))

# ── tables with a date ────────────────────────────────────────────────────────
for rel in ('benchmark_indices.csv', 'benchmarks.csv', 'book_exposure.csv', 'breadth_history.csv', 'fear_bonds_cash.csv', 'gold.csv', 'nsdl_fpi_daily.csv', 'nse_total_market.csv',
            'reference/nse/index_total_return.csv', 'nse_tv_classification_changes.csv'):
    csv_cut(rel, 'date')
for rel, col in (('fii_dii_flows.csv', 'date'), ('reference/nse/index_weights.csv', 'date'), ('reference/nse/founders.csv', 'filed'), ('reference/nse/owner_kinds.csv', 'filed'), ('share_changes.csv', 'date'),
                 ('reference/nse_result_parts.csv', 'filed')):
    if csv_cut(rel, col).empty:
        gone(rel, 'begins after DAY')
csv_cut('reference/nse_earnings_review.csv', 'published', f'{DAY:%Y-%m}-99' if False else DAY)
month = f'{DAY:%Y-%m}'
for rel in ('momentum_health.csv', 'momentum_health_750.csv', 'momentum_health_1000.csv', 'momentum_health_nano.csv', 'strong_by_size.csv'):
    d = pd.read_csv(DATA / rel, dtype=str, keep_default_na=False)
    k = d[d['month'] < month]
    if rel == 'momentum_health.csv':
        nxt = d[d['month'] == month]
        q = {'date': nxt['date'].iloc[0], 'qualified': round(float(nxt['qualified'].iloc[0]), 4), 'n': int(float(nxt['n'].iloc[0]))}
        (D / 'momentum_health_latest.json').write_text(json.dumps(q, indent=1) + '\n')
        say('momentum_health_latest.json', "the month's own signal day, from the row of the month", **q)
    k.to_csv(D / rel, index=False, lineterminator='\n')
    say(rel, 'months that ended before the month of DAY', rows=f'{len(d)}->{len(k)}')
    if k.empty:
        gone(rel, 'its months begin later')
d = pd.read_csv(DATA / 'nse_dii.csv', dtype=str, keep_default_na=False)
last_month = f'{(DAY - pd.Timedelta(days=5)).to_period("M") - 1}'
k = d[((d['kind'] == 'month') & (d['period'] <= last_month)) | ((d['kind'] == 'day') & (d['period'] <= iso(before(2))))]
k.to_csv(D / 'nse_dii.csv', index=False, lineterminator='\n')
say('nse_dii.csv', 'months known by then, days to two sessions before DAY', rows=f'{len(d)}->{len(k)}', newest=k['period'].max())

h = pd.read_parquet(DATA / 'nse_indices_history.parquet')
rcnt = pd.read_csv(DATA / 'nse_indices_recent.csv')
h['date'], rcnt['date'] = pd.to_datetime(h['date']), pd.to_datetime(rcnt['date'])
both = pd.concat([h, rcnt[h.columns]], ignore_index=True)
both = both[both['date'] <= DAY]
idays = pd.DatetimeIndex(sorted(both['date'].unique()))
cutoff = idays[-20]
old_part = both[both['date'] < cutoff].copy()
old_part.astype(h.dtypes.to_dict()).to_parquet(D / 'nse_indices_history.parquet', index=False)
both[both['date'] >= cutoff].assign(date=lambda x: x['date'].dt.strftime('%Y-%m-%d')).to_csv(D / 'nse_indices_recent.csv', index=False, lineterminator='\n')
say('nse_indices_history.parquet, nse_indices_recent.csv', 'cut and split again, the last 20 sessions in the second', newest=iso(idays[-1]), second_from=iso(cutoff))

e = pd.read_parquet(DATA / 'at_limit_history.parquet')
rec = pd.read_csv(DATA / 'at_limit.csv', keep_default_na=False).assign(date=lambda x: pd.to_datetime(x['date']))
for c in ('symbol', 'series', 'side', 'by'):
    e[c] = e[c].astype(str)
e = pd.concat([e, rec[e.columns]], ignore_index=True)
e = e[e['date'] <= DAY]
e['symbol'] = e['symbol'].map(code_of)
five = before(4)
e[e['date'] < five].astype({c: 'category' for c in ('symbol', 'series', 'side', 'by')}).to_parquet(D / 'at_limit_history.parquet', index=False, compression='zstd')
e[e['date'] >= five].assign(date=lambda x: x['date'].dt.strftime('%Y-%m-%d')).to_csv(D / 'at_limit.csv', index=False, lineterminator='\n')
say('at_limit_history.parquet, at_limit.csv', 'cut, the last five sessions in the second', on_day=int((e['date'] == DAY).sum()))
(D / 'at_limit_study.json').unlink()       # counted again by build_price_limits.py on the rows to DAY

# ── results: by the day they were told ────────────────────────────────────────
rt = pd.read_csv(DATA / 'results_told.csv', dtype=str, keep_default_na=False)
rf = pd.read_parquet(DATA / 'reference/nse/results_filed.parquet')
rt['symbol'], rf['symbol'] = rt['symbol'].map(code_of), rf['symbol'].astype(str).map(code_of)
when = pd.concat([pd.DataFrame({'s': rt['symbol'], 'q': pd.PeriodIndex(rt['quarter'], freq='M'), 't': pd.to_datetime(rt['told'])}),
                  pd.DataFrame({'s': rf['symbol'], 'q': pd.DatetimeIndex(rf['quarter']).to_period('M'), 't': pd.to_datetime(rf['filed'])})]).groupby(['s', 'q'])['t'].min()
END = DAY + pd.Timedelta(hours=23, minutes=59)
rt[pd.to_datetime(rt['told']) <= END].to_csv(D / 'results_told.csv', index=False, lineterminator='\n')
rf[pd.to_datetime(rf['filed']) <= END].to_parquet(D / 'reference/nse/results_filed.parquet')
say('results_told.csv, reference/nse/results_filed.parquet', 'cut by the day told and filed', rows=int((pd.to_datetime(rt['told']) <= END).sum()))


def known(symbols: pd.Series, ends: pd.Series, lag: int = 60) -> np.ndarray:
    """Was the result of the period that ended then told by DAY? Where no day is held: `lag` days after its end."""
    end = pd.to_datetime(ends)
    at = when.reindex(pd.MultiIndex.from_arrays([symbols.map(code_of), pd.DatetimeIndex(end).to_period('M')])).to_numpy()
    at = np.where(pd.isna(at), (end + pd.Timedelta(days=lag)).to_numpy(), at)
    return at.astype('datetime64[ns]') <= np.datetime64(END)


d = pd.read_csv(DATA / 'reference/screener_quarters.csv', dtype=str, keep_default_na=False)
k = d[known(d['symbol'], d['quarter_end'])].assign(fetched=lambda x: x['fetched'].where(x['fetched'] <= iso(DAY), iso(DAY)))
k.to_csv(D / 'reference/screener_quarters.csv', index=False, lineterminator='\n')
say('reference/screener_quarters.csv', 'cut by the day each result was told', rows=f'{len(d)}->{len(k)}', quarters=k['quarter_end'].nunique(), newest=k['quarter_end'].max())
d = pd.read_csv(DATA / 'reference/screener_companies.csv', dtype=str, keep_default_na=False)
o = d['part'].eq('owners')
ok = np.where(o, pd.to_datetime(d['period_end']) + pd.Timedelta(days=21) <= DAY, known(d['symbol'], d['period_end'])) & ~d['part'].eq('twelve_months')
k = d[ok].assign(read=iso(DAY))
k.to_csv(D / 'reference/screener_companies.csv', index=False, lineterminator='\n')
say('reference/screener_companies.csv', "cut: accounts by the day told, owners 21 days after the quarter; the rows 'twelve months' are of today and go", rows=f'{len(d)}->{len(k)}')
(D / 'reference/screener_companies_read.json').write_text(json.dumps({'day': iso(DAY), 'asked': 0, 'left': 0, 'refused': None, 'nothing': [], 'alone': []}, indent=1))
d = pd.read_csv(DATA / 'reference/screener_earnings.csv', dtype=str, keep_default_na=False)
k = d[pd.to_datetime(d['quarter_end']) + pd.Timedelta(days=60) <= DAY].assign(as_of=iso(DAY))
k.to_csv(D / 'reference/screener_earnings.csv', index=False, lineterminator='\n')
say('reference/screener_earnings.csv', 'quarters that ended 60 days or more before DAY', rows=f'{len(d)}->{len(k)}')

held = when[(when <= END) & (when > DAY - pd.Timedelta(days=400))].reset_index()
held['day'] = held['t'].dt.strftime('%Y-%m-%d')
rd = held.drop_duplicates(['s', 'day']).sort_values(['s', 'day']).groupby('s')['day'].agg(' '.join)
rd.rename_axis('symbol').rename('days').reset_index().to_csv(D / 'results_days.csv', index=False, lineterminator='\n')
say('results_days.csv', 'made from the days results were told, 400 days to DAY', companies=len(rd))
cal = held[held['t'] > DAY - pd.Timedelta(days=60)].drop_duplicates(['s', 'day'])
cal = pd.DataFrame({'symbol': cal['s'], 'date': cal['day'], 'purpose': 'Financial Results', 'results': 1, 'detail': 'To consider and approve the financial results', 'source': 'held'})
real = pd.read_csv(DATA / 'results_calendar.csv', dtype=str, keep_default_na=False)
real = real[(real['source'] == 'held') & (real['date'] <= iso(DAY))]
cal = pd.concat([real, cal[~cal['symbol'].isin(real['symbol'])].astype(str)]).sort_values(['date', 'symbol'])
cal.to_csv(D / 'results_calendar.csv', index=False, lineterminator='\n')
m = json.loads((DATA / 'results_calendar_meta.json').read_text())
m.update(fetched_on=iso(DAY), rows=len(cal), announced=0, held=len(cal))
(D / 'results_calendar_meta.json').write_text(json.dumps(m, indent=1))
say('results_calendar.csv, _meta.json', 'the results told in the 60 days before; the meetings announced ahead are not held for that time', rows=len(cal))

# ── membership, the two younger lists, market values, highs ───────────────────
COUNTS = OUT / 'nse_index_rebuild/shares/counts.csv'
cn = pd.read_csv(COUNTS, dtype=str, keep_default_na=False)
cn = cn[cn['from'] <= iso(DAY)]
cn.to_csv(COUNTS, index=False, lineterminator='\n')
pr = pd.read_csv(OUT / 'nse_index_rebuild/shares/promoters.csv', dtype=str, keep_default_na=False)
fc = 'filed' if 'filed' in pr.columns else pr.columns[1]
pr[pr[fc] <= iso(DAY)].to_csv(OUT / 'nse_index_rebuild/shares/promoters.csv', index=False, lineterminator='\n')
say('nse_index_rebuild/shares/counts.csv, promoters.csv', f'cut by from and {fc}')
caps = pd.read_csv(DATA / 'nse_market_caps.csv')
caps['Symbol'] = caps['Symbol'].map(code_of)
was, now = newc.loc[DAY], sc.loc[:LASTDAY].ffill().iloc[-1]
stand_in = (caps.set_index('Symbol')['MarketCap'] * (was / now).reindex(caps['Symbol']).to_numpy())
stand_in = stand_in[stand_in.index.isin(ON_DAY)].dropna()
n_shares = pd.to_numeric(cn.sort_values('from', kind='stable').groupby('ticker')['shares'].last()).rename(index=code_of)
n_shares = n_shares[~n_shares.index.duplicated()]
true = (n_shares * rc.loc[DAY].reindex(n_shares.index)).dropna()
true = true[true.index.isin(ON_DAY)]
ratio = (true / stand_in.reindex(true.index))
split_like = ratio.notna() & ((ratio > 2.2) | (ratio < .35))            # a number of shares from the other side of a split
cap = true[~split_like].combine_first(stand_in)
pd.DataFrame({'Symbol': cap.index, 'MarketCap': cap.round(0).to_numpy(), 'AsOf': iso(DAY), 'Source': 'pr_live_zip'}).sort_values('Symbol').to_csv(D / 'nse_market_caps.csv', index=False, lineterminator='\n')
say('nse_market_caps.csv', "number of shares on DAY (the hand-made count) times the printed close; else today's value by the change of price (a stand-in)", shares=len(cap),
    by_count=int((~split_like).sum()), stand_in=int(len(cap) - (~split_like).sum()), count_beside_stand_in_median=round(float(ratio.median()), 3), members_without=' '.join(sorted(M750 - set(cap.index))))

tm = {k: v for k, v in full.items()}
tm['baseline'], tm['changes'] = (timeline({'baseline': full['baseline'], 'changes': full['changes']})[x] for x in ('baseline', 'changes'))
L1000 = lists['nifty1000_list']
if 'nifty_1000' not in inds:
    rest = [code_of(s) for s in L1000['Symbol'] if code_of(s) in ON_DAY and code_of(s) not in M750]
    rest = sorted(rest, key=lambda s: -cap.get(s, 0))
    M1000 = M750 | set(rest[:max(0, 1000 - len(M750))])
    over = rest[max(0, 1000 - len(M750)):]
    inds['nifty_1000'] = {'baseline': {'date': iso(month_end), 'symbols': sorted(M1000)}, 'changes': [], 'note': 'S423 stand-in'}
    say('indices.nifty_1000', f"stand-in: no list before autumn 2026. The 750 of DAY and the largest of today's Nifty 1000 that had a price, from {iso(month_end)}", n=len(M1000), left_for_the_smaller=len(over))
else:
    M1000, over = members_on(index_history('nifty_1000', {**full, 'indices': inds, 'aliases': {}}), DAY), []
tm.update(indices=inds, aliases={}, held_back={})
tm['symbol_changes'] = {**full['symbol_changes'], 'changes': [c for c in full['symbol_changes']['changes'] if (c.get('first_new_date') or '') <= iso(DAY)]}
(D / 'membership_history.json').write_text(json.dumps(tm, indent=2) + '\n')
say('membership_history.json', "changes after DAY taken out, today's codes throughout", last_change=max((c['date'] for c in tm['changes']), default=None))
fz = json.loads((D / 'membership_history.freeze.json').read_text())
if fz['frozen_through'] > iso(DAY):
    gone('membership_history.freeze.json', 'frozen after DAY; read by no page')
put_list('ind_nifty1000_list', M1000)
mn = json.loads((D / 'membership_notices.json').read_text())
mn['notices'] = [x for x in mn['notices'] if max(re.findall(r'20\d\d-\d\d-\d\d', json.dumps(x)) or ['9']) <= iso(DAY)] if isinstance(mn['notices'], list) else {}
for k in ('symbol_aliases',):
    if isinstance(mn.get(k), dict):
        mn[k] = {a: v for a, v in mn[k].items() if v.get('effective', '') <= iso(DAY)}
(D / 'membership_notices.json').write_text(json.dumps(mn, indent=1))
for f in ('nifty1000_notices', 'total_market_notices'):
    p = D / f'reference/nse/{f}.json'
    x = json.loads(p.read_text())
    if isinstance(x['notices'], list):
        x['notices'] = [y for y in x['notices'] if min(re.findall(r'20\d\d-\d\d-\d\d', json.dumps(y)) or ['9']) <= iso(DAY)]
    else:
        x['notices'] = {a: y for a, y in x['notices'].items() if min(re.findall(r'20\d\d-\d\d-\d\d', json.dumps(y)) or ['9']) <= iso(DAY)}
    p.write_text(json.dumps(x, indent=1))
    say(f'reference/nse/{f}.json', 'notices by DAY', n=len(x['notices']))

nano = json.loads((DATA / 'nanocap_membership.json').read_text())
real = {k: v for k, v in nano['months'].items() if k <= iso(DAY)}
if real:
    for v in real.values():
        v['symbols'] = [code_of(s) for s in v['symbols']]
    nano['months'] = real
    small = set(real[max(real)]['symbols'])
    say('nanocap_membership.json', 'months by DAY', n=len(real))
else:
    small = {code_of(s) for s in lists['nanocap_list']['Symbol']} & ON_DAY | set(over)
    small -= M1000
    nano['months'] = {iso(month_end): {**nano['months']['2026-12-30'], 'effective_from': iso(DAY.to_period('M').start_time), 'count': len(small), 'unclassified': 0, 'symbols': sorted(small, key=lambda s: -cap.get(s, 0)), 'tracked': []}}
    say('nanocap_membership.json', f"stand-in: today's smaller companies that had a price on DAY, as if listed on {iso(month_end)}", n=len(small))
(D / 'nanocap_membership.json').write_text(json.dumps(nano, indent=1))
nl = lists['nanocap_list'].assign(Symbol=lambda x: x['Symbol'].map(code_of)).drop_duplicates('Symbol').set_index('Symbol')
tv = pd.read_csv(DATA / 'nse_tv_classification.csv', dtype=str, keep_default_na=False).set_index('Symbol')
rows = []
for s in sorted(small, key=lambda s: -cap.get(s, 0)):
    a = nl.loc[s] if s in nl.index else {'Company Name': row_of(s)['Company Name'], 'Industry': tv['TV_Sector'].get(s, ''), 'Series': 'EQ', 'ISIN Code': known_of['ISIN NUMBER'].get(s, '')}
    rows.append({'Company Name': a['Company Name'], 'Industry': a['Industry'], 'Symbol': s, 'Series': a['Series'], 'ISIN Code': a['ISIN Code'], 'MarketCapCr': round(cap.get(s, 0) / 1e7, 0)})
pd.DataFrame(rows).to_csv(D / 'indices/ind_nanocap_list.csv', index=False, lineterminator='\n')
say('indices/ind_nanocap_list.csv', 'the same list', n=len(rows))
b = pd.read_csv(DATA / 'indices/ind_ultra_nano_band.csv', dtype=str, keep_default_na=False)
b['Symbol'] = b['Symbol'].map(code_of)
b = b[b['Symbol'].isin(ON_DAY) & ~b['Symbol'].isin(M1000)]
b['MarketCapCr'] = [f'{cap.get(s, 0) / 1e7:.2f}' for s in b['Symbol']]
b['AsOf'] = iso(DAY)
b.to_csv(D / 'indices/ind_ultra_nano_band.csv', index=False, lineterminator='\n')
say('indices/ind_ultra_nano_band.csv', "today's, those with a price on DAY", n=len(b))

from src.engine import early_history  # noqa: E402

early = pd.read_parquet(FILES / 'nse_early_close.parquet')
early.index = pd.DatetimeIndex(early.index)
joined, _ = early_history.join_close(early.astype('float64'), lc.astype('float64'))
extra = [s for s in newc.columns if s not in joined.columns]
joined = pd.concat([joined, newc[extra].reindex(joined.index).astype(float)], axis=1)
hc = json.loads((DATA / 'highest_close.json').read_text())['shares']
hc = {code_of(s): v for s, v in hc.items()}
shares, again = {}, 0
for s in joined.columns:
    p = joined[s].dropna()
    if p.empty or pd.isna(joined.at[DAY, s]) and p.index[-1] < DAY - pd.Timedelta(days=400):
        continue
    v = hc.get(s)
    if v and v[2] <= iso(DAY) and v[1] <= iso(DAY) and v[0] >= float(p.max()) * .98:
        high, day, since, whole, sure = v[:5]
    else:
        again += 1
        since = v[2] if v and v[2] <= iso(DAY) else iso(p.index[0])
        whole, sure = (v[3], v[4]) if v and v[2] <= iso(DAY) else (int(p.index[0] > pd.Timestamp('2008-01-10')), 1)
        w = p[p.index >= pd.Timestamp(since)]
        high, day = round(float(w.max()), 2), iso(w.idxmax())
    shares[s] = [high, day, since, whole, sure, round(float(p.iloc[-1]), 2), *([iso(p.index[-1])] if p.index[-1] < DAY else [])]
lines = ',\n'.join(f'{json.dumps(s)}:{json.dumps(v, separators=(",", ":"))}' for s, v in sorted(shares.items()))
(D / 'highest_close.json').write_text(f'{{"to":"{iso(DAY)}",\n"shares":{{\n{lines}\n}}}}\n')
say('highest_close.json', 'the high of today where its day is by DAY, else counted again from the closes to DAY', shares=len(shares), counted_again=again)
pd.DataFrame([{'Symbol': s, 'ATH': shares[s][0], 'ATHDate': shares[s][1], 'AsOf': iso(DAY)} for s in sorted(M750)]).to_csv(D / 'nse_all_time_highs.csv', index=False, lineterminator='\n')
say('nse_all_time_highs.csv', 'the same highs, for the 750')

# former members: those the history names up to DAY that are not in the 750 now
ever = set()
for k in ('nifty_total_market',):
    hh = index_history(k, tm)
    ever |= set(hh['baseline']['symbols']).union(*(c['added'] for c in hh['changes'])) if hh['changes'] else set(hh['baseline']['symbols'])
start = max(pd.Timestamp('2024-09-30'), closes.index[0]) if DAY >= pd.Timestamp('2026-01-01') else closes.index[0]
f_old = pd.read_parquet(DATA / 'former_member_prices.parquet')
f_old.index = pd.DatetimeIndex(f_old.index)
need = sorted(ever - M750)
fdays = SESS[SESS >= start]
cols, source = {}, {}
for s in need:
    a = newc[s].reindex(fdays) if s in newc.columns else pd.Series(np.nan, fdays)
    b = lc[s].reindex(fdays) if s in lc.columns else pd.Series(np.nan, fdays)
    if b.notna().sum() >= 60:
        cols[s], source[s] = b, 'nse'
    elif a.notna().sum() >= 60:
        cols[s], source[s] = a, 'screener'
pd.DataFrame(cols, index=fdays).astype('float32').to_parquet(D / 'former_member_prices.parquet')
m = json.loads((DATA / 'former_member_prices.json').read_text())
m.update(fetched_on=iso(DAY), by_source=pd.Series(source).value_counts().to_dict(), symbols=len(cols), first_session=iso(fdays[0]), last_session=iso(DAY), nse_not_carried=[], nse_tail_kept=sorted(s for s, c in cols.items() if c.last_valid_index() < DAY), unavailable=sorted(set(need) - set(cols)))
(D / 'former_member_prices.json').write_text(json.dumps(m, indent=1))
say('former_member_prices.parquet, .json', "members up to DAY that had left by DAY, from the exchange's long file", n=len(cols), without=' '.join(sorted(set(need) - set(cols))[:12]))

# ── records ───────────────────────────────────────────────────────────────────
for p in sorted(D.glob('track_record*.json')):
    x = json.loads(p.read_text())
    a = len(x['months'])
    x['months'] = {k: {**v, **{f: min(v[f], iso(DAY)) for f in ('finalized_on', 'data_as_of') if isinstance(v.get(f), str)}} for k, v in x['months'].items() if k < month}
    if isinstance(x.get('rebuilds'), list):
        x['rebuilds'] = [y for y in x['rebuilds'] if str(y.get('on', '9')) <= iso(DAY)]
    p.write_text(json.dumps(x, indent=1))
    say(p.name, 'months that ended before the month of DAY', months=f"{a}->{len(x['months'])}")
x = json.loads((D / 'record_books.json').read_text())
x = {k: {mo: b for mo, b in v.items() if mo < month} for k, v in x.items()}
(D / 'record_books.json').write_text(json.dumps(x, indent=1))
say('record_books.json', 'the same', books={k: len(v) for k, v in x.items() if v})

# ── one day's pictures ────────────────────────────────────────────────────────
win = SESS[SESS > DAY - pd.DateOffset(months=12)]
tdj = json.loads((DATA / 'nse_trading_days.json').read_text())
week = pd.bdate_range(win[0], DAY)
tdj['trading_days'] = [iso(d) for d in win]
tdj['closed_days'] = [iso(d) for d in week if d not in SESS]
tdj['closed_days_source'] = {d: 'no session in the exchange files' for d in tdj['closed_days']}
(D / 'nse_trading_days.json').write_text(json.dumps(tdj, indent=1) + '\n')
say('nse_trading_days.json', 'the sessions of the year to DAY, from the long file', n=len(win))
NAMES = {'2023-01-26': 'Republic Day', '2023-03-07': 'Holi', '2023-03-30': 'Ram Navami', '2023-04-04': 'Mahavir Jayanti', '2023-04-07': 'Good Friday', '2023-04-14': 'Dr. Baba Saheb Ambedkar Jayanti',
         '2023-05-01': 'Maharashtra Day', '2023-06-29': 'Bakri Id', '2023-08-15': 'Independence Day', '2023-09-19': 'Ganesh Chaturthi', '2023-10-02': 'Mahatma Gandhi Jayanti', '2023-10-24': 'Dussehra',
         '2023-11-14': 'Diwali-Balipratipada', '2023-11-27': 'Gurunanak Jayanti', '2023-12-25': 'Christmas',
         '2024-01-22': 'Special Holiday', '2024-01-26': 'Republic Day', '2024-03-08': 'Mahashivratri', '2024-03-25': 'Holi', '2024-03-29': 'Good Friday', '2024-04-11': 'Id-Ul-Fitr (Ramadan Eid)',
         '2024-04-17': 'Shri Ram Navami', '2024-05-01': 'Maharashtra Day', '2024-05-20': 'General Parliamentary Elections', '2024-06-17': 'Bakri Id', '2024-07-17': 'Moharram', '2024-08-15': 'Independence Day',
         '2024-10-02': 'Mahatma Gandhi Jayanti', '2024-11-01': 'Diwali Laxmi Pujan', '2024-11-15': 'Gurunanak Jayanti', '2024-11-20': 'Assembly General Elections - Maharashtra', '2024-12-25': 'Christmas'}
TOLD = {'2024-01-22': '2024-01-19', '2024-05-20': '2024-04-08', '2024-11-20': '2024-11-08', '2026-01-15': '2026-01-12'}        # holidays told late: unknown before that day
hol = pd.read_csv(DATA / 'reference/nse/holidays.csv', dtype=str, keep_default_na=False)
made = [{'date': iso(d), 'description': NAMES.get(iso(d), 'Trading holiday'), 'special_session': '', 'source': 'S423: a weekday of the year without a session in the exchange files'}
        for d in pd.bdate_range('2023-01-01', '2024-12-31') if d not in long_close.index]
made += [{'date': '2023-11-12', 'description': 'Diwali Laxmi Pujan', 'special_session': 'muhurat', 'source': 'S423'}, {'date': '2024-11-01', 'description': 'Diwali Laxmi Pujan', 'special_session': 'muhurat', 'source': 'S423'}]
hol = pd.concat([pd.DataFrame(made), hol]).drop_duplicates('date', keep='last').sort_values('date')
next_year_told = DAY >= pd.Timestamp(DAY.year, 12, 13)
hol = hol[(hol['date'].str[:4].astype(int) <= DAY.year + int(next_year_told)) & (hol['date'].map(lambda d: TOLD.get(d, '0')) <= iso(DAY))]
hol.to_csv(D / 'reference/nse/holidays.csv', index=False, lineterminator='\n')
say('reference/nse/holidays.csv', "the years up to DAY's; 2023 and 2024 (not held) are the weekdays without a session", rows=len(hol), last=hol['date'].max())
csv_cut('reference/nse/special_sessions.csv', 'date', DAY + pd.Timedelta(days=30))
pl = json.loads((DATA / 'price_limits.json').read_text())
moved = rc.pct_change(fill_method=None).iloc[-20:].abs().max() * 100
widened = 0
state = {}
for s, v in pl['shares'].items():
    s, v = code_of(s), list(v)
    if v[1] is not None and s in moved.index and moved[s] > v[1] + .6:          # it moved further than today's limit allows: the next one that fits
        fits = [x for x in (5, 10, 20) if x + .6 >= moved[s]]
        v[1], widened = (fits[0] if fits else None), widened + 1
    ns = n_shares.get(s)
    v[2] = int(ns) if ns == ns and ns else v[2]
    state[s] = v
(D / 'price_limits.json').write_text('{"as_of": "' + iso(before(1)) + '",\n"shares": {\n' + ',\n'.join(f'{json.dumps(s)}: {json.dumps(v)}' for s, v in sorted(state.items())) + '\n}}\n')
say('price_limits.json', "today's limits re-dated (a picture of today), wider where a share moved further in the twenty sessions to DAY; series and delivery since are worked out from the rows to DAY", widened=widened)
fo = json.loads((D / 'nse_fo_symbols.json').read_text())
fo['as_of'], fo['symbols'] = iso(DAY), sorted({code_of(s) for s in fo['symbols']} & ON_DAY)
(D / 'nse_fo_symbols.json').write_text(json.dumps(fo, indent=1))
say('nse_fo_symbols.json', "today's list re-dated (a picture of today), those with a price on DAY", n=len(fo['symbols']))
ims = json.loads((D / 'indices_sync_meta.json').read_text())
stamp = f'{iso(DAY)}T17:10:35.000000+00:00'
ims.update(last_synced=f'{DAY:%d %b %Y}, 17:10', timestamp=stamp, last_attempt=f'{DAY:%d %b %Y}, 17:10', last_attempt_timestamp=stamp, total_stocks=len(M750))
for k, v in ims['indices'].items():
    v['time'] = stamp
    v['count'] = len(MEM.get(k.lower().replace(' ', '_'), [])) or v['count']
(D / 'indices_sync_meta.json').write_text(re.sub(r'2027-01-01T', f'{iso(DAY)}T', json.dumps(ims, indent=1)))
say('indices_sync_meta.json', 're-dated')
import importlib.util  # noqa: E402

spec = importlib.util.spec_from_file_location('bif', OUT / 'scripts/build_index_funds.py')
bif = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bif)
funds = json.loads((DATA / 'index_funds.json').read_text())
crore, to = bif.usual_day(OUT / 'pack.parquet', [code_of(f[0]) for v in funds['funds'].values() for f in v])
kf = {k: sorted(([code_of(f[0]), round(float(crore[code_of(f[0])]), 4)] for f in v if crore[code_of(f[0])] > 0), key=lambda x: -x[1]) for k, v in funds['funds'].items()}
kf = {k: v for k, v in kf.items() if v}
body = ',\n'.join(f'{json.dumps(k)}:{json.dumps(v, separators=(",", ":"))}' for k, v in kf.items())
(D / 'index_funds.json').write_text(f'{{"to":"{iso(to)}",\n"funds":{{\n{body}\n}},\n"unknown":[]}}\n')
say('index_funds.json', "today's list of funds, those traded in the 21 sessions to DAY with what was traded then", funds=sum(map(len, kf.values())), indices=len(kf))

# ── NSE's reference files ─────────────────────────────────────────────────────
early_row.drop(columns='first').rename(columns={c: f' {c}' for c in eq.columns if c not in ('SYMBOL', 'NAME OF COMPANY', 'first')}).to_csv(D / 'reference/nse/equity_l.csv', index=False, lineterminator='\n')
say('reference/nse/equity_l.csv', "today's list, those listed by DAY (shares that left since are missing)", rows=f'{len(eq)}->{len(early_row)}')
p = D / 'reference/nse/symbolchange.csv'
sl = pd.read_csv(p, header=None, encoding='latin1', dtype=str, keep_default_na=False)
dt = pd.to_datetime(sl[3].str.strip(), format='%d-%b-%Y', errors='coerce')
sl = sl[dt.isna() | (dt <= DAY)]
sl[2] = [n if o.strip().upper() == 'OLD SYMBOL' else code_of(n.strip().upper()) for o, n in zip(sl[1], sl[2])]
sl.to_csv(p, index=False, header=False, encoding='latin1', lineterminator='\n')
p = D / 'reference/nse/namechange.csv'
nc = pd.read_csv(p, dtype=str, keep_default_na=False, encoding='latin1')
dt = pd.to_datetime(nc.iloc[:, 3].str.strip(), format='%d-%b-%Y', errors='coerce')
nc = nc[dt.isna() | (dt <= DAY)]
nc.to_csv(p, index=False, encoding='latin1', lineterminator='\n')
say('reference/nse/symbolchange.csv, namechange.csv', 'cut by the day of the change', rows=(len(sl), len(nc)))
p = D / 'reference/nse/isin_history.csv'
ih = pd.read_csv(p, dtype=str, keep_default_na=False)
ih = ih[~ih['symbol'].isin(RENAME)]
ih.to_csv(p, index=False, lineterminator='\n')
for f in ('CHANGES.json', 'MANIFEST.json'):
    p = D / f'reference/nse/{f}'
    x = json.loads(p.read_text())
    x['fetched_at_utc'] = f'{iso(DAY)}T14:24:29+00:00'
    p.write_text(json.dumps(x, indent=1))
ac = D / 'reference/nse/anchor_checks.jsonl'
al = [x for x in ac.read_text().splitlines() if max(re.findall(r'20\d\d-\d\d-\d\d', x) or ['9']) <= iso(DAY)]
ac.write_text('\n'.join(al) + '\n' if al else '')
say('reference/nse/CHANGES.json, MANIFEST.json, anchor_checks.jsonl, isin_history.csv', 're-dated or cut')
c = pd.read_csv(D / 'reference/nse_classification.csv', dtype=str, keep_default_na=False)
c['Checked'] = c['Checked'].where(c['Checked'] <= iso(DAY), iso(DAY))
c.to_csv(D / 'reference/nse_classification.csv', index=False, lineterminator='\n')
say('nse_tv_classification.csv, reference/nse_classification.csv', "today's sectors and industries (a picture of today)")
csv_cut('reference/tejhq_actions.csv', 'ex_date')
for f in ('weekly_fill_extra', 'weekly_fill_nano'):
    p = D / f'reference/{f}.parquet'
    x = pd.read_parquet(p)
    x.index = pd.DatetimeIndex(x.index)
    x = x.loc[:DAY].rename(columns=RENAME)
    x = x.loc[:, ~x.columns.duplicated()]
    x = x.loc[:, x.notna().any()] if len(x) else x
    if x.empty:
        gone(f'reference/{f}.parquet', 'begins after DAY; the closes of the exchange made here hold every share')
    else:
        x.to_parquet(p)
        say(f'reference/{f}.parquet', 'cut', rows=len(x))

# the exchange's list of announced actions, 45 days back and as far ahead as it had told by DAY
a = acts[(acts['date'] <= DAY) & (acts['date'] > DAY - pd.Timedelta(days=12)) & (acts['ex_date'] >= DAY - pd.Timedelta(days=45)) & (acts['ex_date'] <= DAY + pd.Timedelta(days=21))
         | (acts['ex_date'] <= DAY) & (acts['ex_date'] >= DAY - pd.Timedelta(days=45))]
a = a[a['series'].isin(['EQ', 'BE', 'SM', 'ST', 'BZ']) & a['kind'].isin(['split', 'bonus', 'rights', 'demerger', 'consolidation', 'dividend', 'buyback', 'bonus_preference'])]
a = a.sort_values('date').drop_duplicates(['symbol', 'kind', 'ex_date'], keep='last').sort_values(['ex_date', 'symbol'])
ds = lambda d: '-' if pd.isna(d) else f'{d:%d-%b-%Y}'  # noqa: E731
recent = [{'bcEndDate': ds(x.bc_end), 'bcStartDate': ds(x.bc_start), 'caBroadcastDate': None, 'comp': known_of['NAME OF COMPANY'].get(x.symbol, x.security), 'exDate': ds(x.ex_date), 'faceVal': known_of['FACE VALUE'].get(x.symbol, '-'),
           'ind': '-', 'isin': known_of['ISIN NUMBER'].get(x.symbol, ''), 'ndEndDate': ds(x.nd_end), 'ndStartDate': ds(x.nd_start), 'recDate': ds(x.record_date), 'series': x.series, 'subject': str(x.purpose), 'symbol': x.symbol} for x in a.itertuples()]
(D / 'reference/nse/corporate_actions_recent.json').write_text(json.dumps(recent, indent=1))
say('reference/nse/corporate_actions_recent.json', "made from the exchange's daily lists: 45 days back, 21 ahead as told by DAY", rows=len(recent), ahead=sum(pd.Timestamp(x['exDate']) > DAY for x in recent if x['exDate'] != '-'))
lg = json.loads((D / 'corporate_actions_log.json').read_text())
ev = {}
for k, v in lg['events'].items():
    if v['date'] <= iso(DAY):
        v = {**v, 'symbol': code_of(v['symbol']), 'first_seen': min(v.get('first_seen', iso(DAY)), iso(DAY))}
        ev[f"{v['date']}:{v['symbol']}"] = v
lg.update(events=ev, last_checked=iso(DAY))
(D / 'corporate_actions_log.json').write_text(json.dumps(lg, indent=1))
from src.engine import action_checks, corporate_actions  # noqa: E402

al = action_checks.announced_list(D / 'reference/nse/corporate_actions_recent.json')
chk = action_checks.announced_checks(pd.concat([own.drop(columns='face_value'), al], ignore_index=True), newc, closes, corporate_actions.load_events(D / 'corporate_actions_log.json', set(fo['symbols'])), DAY)
lg['announced'] = {'checked': iso(DAY), 'rule_now': lg.get('announced', {}).get('rule_now', 0), 'rows': chk}
(D / 'corporate_actions_log.json').write_text(json.dumps(lg, indent=1))
say('corporate_actions_log.json', "events by DAY; the announced ones judged by the site's own function", events=len(ev), announced=len(chk), to_check=sum(x['status'] == 'check' for x in chk))
say('backtest_page.json, rule_on_past_prices.json, backtest_reference.json, results_day_study.json', 'left as they are: they know what came later')
say('signal_tests.json, qualified_now.json, breadth_history.csv', "made anew by the night's writers")

# ── what is later than DAY in any file ────────────────────────────────────────
LEFT = {'backtest_page.json', 'rule_on_past_prices.json', 'backtest_reference.json', 'results_day_study.json', 'signal_tests.json', 'qualified_now.json'}
late = {}
for p in sorted(D.rglob('*')):
    if not p.is_file() or p.name in LEFT:
        continue
    if p.suffix == '.parquet':
        x = pd.read_parquet(p)
        ds_ = [x.index.max()] if isinstance(x.index, pd.DatetimeIndex) and len(x) else []
        ds_ += [x[c].max() for c in x.columns if str(x[c].dtype).startswith('datetime') and x[c].notna().any()]
        newest = [iso(v) for v in ds_ if v > DAY]
    else:
        newest = [v for v in set(re.findall(r'20[0-9]{2}-[01][0-9]-[0-3][0-9]', p.read_text(encoding='latin1'))) if v > iso(DAY)]
    if newest:
        late[str(p.relative_to(D))] = f'{len(newest)} days, to {max(newest)}'
say('CHECK', 'files of data/ with a day after DAY', late=late)
# the 750's timeline is made from the git history of its list: one commit of the evening of DAY
import os, subprocess  # noqa: E402, E401

env = {**os.environ, 'GIT_AUTHOR_DATE': f'{iso(DAY)}T17:30:00+05:30', 'GIT_COMMITTER_DATE': f'{iso(DAY)}T17:30:00+05:30', 'GIT_CONFIG_GLOBAL': '/dev/null'}
for cmd in (['init', '-q', '-b', 'main'], ['add', 'data/indices', 'data/membership_history.json'], ['-c', 'user.name=past', '-c', 'user.email=past', 'commit', '-q', '-m', f'the lists of {iso(DAY)}']):
    subprocess.run(['git', *cmd], cwd=OUT, env=env, check=True)
(OUT / 'cut_report.json').write_text(json.dumps({'day': iso(DAY), 'seconds': round(time.time() - T0), 'renamed_since': len(RENAME), 'files': REPORT}, indent=1, default=str))
print(f'done in {time.time() - T0:.0f} s')
