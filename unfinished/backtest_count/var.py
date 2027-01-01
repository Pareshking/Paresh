import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
from mine import *
base=dict()
for nm,kw in [('base',{}),('list signal',dict(listday='signal')),('list next',dict(listday='next')),('pull 5/95',dict(pull=(.05,.95))),('no pull',dict(pull=(0,1))),('pull 2/98',dict(pull=(.02,.98))),('lag0 members fill',dict(lag=0)),('seccap 20',dict(seccap=20)),('no half',dict())]:
    if nm=='no half': HALF.clear()
    r=run(**kw); a=stats(r); b=stats(r,'2009-12-31'); print(f'{nm:20s}',a,b[0],len(r['trades']))
