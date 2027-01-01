"""later_words.py DAY: every date after DAY in the words of the pages (out_DAY/look/*-1440.txt), with the words around it; announced days and the rules' own dates are for the reader to tell apart"""
import glob, re, sys
from datetime import date
P = '/tmp/claude-0/s/023438141657/scratchpad/past/'; day = sys.argv[1]; D = date.fromisoformat(day)
M = {m: i + 1 for i, m in enumerate('January February March April May June July August September October November December'.split())}; M |= {k[:3]: v for k, v in M.items()}
pat = re.compile(r'(?:\b(\d{1,2}) )?\b(' + '|'.join(sorted(M, key=len, reverse=True)) + r')\.? (20\d\d)\b|\b(20[2-4]\d)\b')
seen = {}
for f in sorted(glob.glob(f'{P}out_{day}/look/*-1440.txt')):
    page = f.split('/')[-1][:-9]; x = re.sub(r'\s+', ' ', open(f).read())
    for m in pat.finditer(x):
        if m[4]: late = int(m[4]) > D.year; n = m[4]
        else:
            y, mo, d = int(m[3]), M[m[2]], int(m[1] or 1); late = (y, mo, d) > (D.year, D.month, D.day) if m[1] else (y, mo) > (D.year, D.month); n = m[0]
        if late:
            w = x[max(0, m.start() - 70):m.end() + 40]; seen.setdefault((page, n), []).append(w)
for (p, n), w in seen.items(): print(f'{p:16s} {n:20s} {len(w):3d}  {w[0]}')
print(len(seen), 'later dates in the words')
