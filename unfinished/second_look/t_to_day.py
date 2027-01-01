import sys,runpy,logging; sys.path.insert(0,'.')
import pandas as pd
from src.newlook.lib import share_past as sp
real=sp.to_day; n=[0]
def probe(f,px,m,day):
    n[0]+=1; cut=f.iloc[:-3]; got=real(cut,px,m,day)
    for c in ('above_200','above_50','hl252_highs','hl252_lows','hl252_total'):
        if c in f: print(n[0],c,'file',[round(float(x),4) for x in f[c].iloc[-3:]],'counted',[round(float(x),4) for x in got[c].iloc[-3:]])
    return real(f,px,m,day)
sp.to_day=probe
sys.argv=['figs','.',sys.argv[1],'market']
sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/join')
exec(open('/tmp/claude-0/s/023438141657/scratchpad/join/figs.py').read())
