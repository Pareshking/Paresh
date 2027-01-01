import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
from mine import *
for nm,kw in [('gap30',dict(maxgap=30)),('gap30 pull5',dict(maxgap=30,pull=(.05,.95))),('gap30 pull2',dict(maxgap=30,pull=(.02,.98))),('gap30 nopull',dict(maxgap=30,pull=(0,1))),('gap30 next',dict(maxgap=30,listday='next')),('gap30 dec',dict(maxgap=30,keep=40,exit200=False))]:
    r=run(**kw); a=stats(r); b=stats(r,'2009-12-31'); print(f'{nm:20s}',a,b[0],len(r['trades']))
