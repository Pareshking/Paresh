"""later.py DAY: every day, month or year after the morning after DAY that stands in a figure file (out_DAY/*.json), by page and key.
Allowed and counted apart: days still to come that were known (holidays, results told ahead, ex-dates told ahead) are shown with their key, to be judged by eye."""
import gzip, json, re, sys, pandas as pd
from pathlib import Path
DAY = pd.Timestamp(sys.argv[1]); O = Path('/tmp/claude-0/s/023438141657/scratchpad/past') / f'out_{sys.argv[1]}'; NEXT = DAY + pd.Timedelta(days=1)
M = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(); mon = '(?:' + '|'.join(M) + ')[a-z]*'
pats = [(re.compile(r'(?<!\d)(20[0-3]\d)-([01]\d)-([0-3]\d)(?!\d)'), lambda g: f'{g[0]}-{g[1]}-{g[2]}'), (re.compile(r'(?<![\d.])([0-3]?\d)[ -](' + mon + r')[ ,-]+(20[0-3]\d)'), lambda g: f'{g[2]}-{M.index(g[1][:3]) + 1:02d}-{int(g[0]):02d}'),
        (re.compile(r'(?<!\d )(?<!\d)(' + mon + r') (20[0-3]\d)'), lambda g: f'{g[1]}-{M.index(g[0][:3]) + 1:02d}-01'), (re.compile(r'(?<![\d.,-])(20[0-3]\d)-([01]\d)(?![\d-])'), lambda g: f'{g[0]}-{g[1]}-01'),
        (re.compile(r'(?<![\d.,-])(20[2-3]\d)(?![\d.,-])'), lambda g: f'{g[0]}-01-01')]
ms = re.compile(r'^1[67]\d{11}$')
found = {}
def walk(x, key, page):
    if isinstance(x, dict):
        for k, v in x.items():
            if re.search(r"20[2-3]\d", str(k)): walk(str(k), key, page)
            walk(v, key + '.' + (str(k) if not re.match(r'^[A-Z0-9&-]{2,}$|^20', str(k)) else '*'), page)
    elif isinstance(x, list):
        for v in x: walk(v, key + '[]', page)
    elif isinstance(x, (int, float)) and not isinstance(x, bool):
        if ms.match(str(x)): hit(pd.Timestamp(x, unit='ms'), key, page, x)
    elif isinstance(x, str):
        t = x
        for p, f in pats:
            for g in p.finditer(t):
                try: hit(pd.Timestamp(f(g.groups())), key, page, x)
                except ValueError: pass
            t = p.sub(' ', t)
def hit(d, key, page, x):
    if d > NEXT: found.setdefault((page, key), []).append((d, x))
for p in sorted(O.glob('*.json')): walk(json.loads(p.read_text()), '', p.stem)
made = O.parent / sys.argv[1] / 'static/newlook/made'; (O / 'made.txt').write_text('\n'.join(str(p.relative_to(made)) for p in made.rglob('*')) if made.exists() else '')
for p in sorted(made.rglob('*')) if made.exists() else []:          # the large parts a page fetches for itself
    if p.is_file():
        b = p.read_bytes(); b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
        try: walk(json.loads(b), '', 'made:' + p.parent.name.split('-')[0] + '/' + re.sub('[0-9A-Z&]{2,}', '*', p.stem)[:12])
        except ValueError: walk(b.decode('utf8', 'replace'), '', 'made:' + p.parent.name + '/' + p.name)
for (page, key), v in found.items():
    d = [a for a, _ in v]; s = str(max(v, key=lambda a: a[0])[1]); i = s.find(str(max(d).year)); print(f'{page:18s} {key[:90]:90s} {len(v):4d}  {min(d):%Y-%m-%d}..{max(d):%Y-%m-%d}  {s[max(0, i - 110):i + 60]!r}')
print(f'{len(found)} places in {len(list(O.glob("*.json")))} files hold a day after {NEXT:%Y-%m-%d}')
