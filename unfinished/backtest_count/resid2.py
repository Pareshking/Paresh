import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
from mine import *
d=json.load(open(R+'data/backtest_page.json')); codes=d['codes']
pre=json.load(open(W+'sec.json'))['pre']
# which label does the page use: early file's or today's
lab={}
for b in d['buys']:
    c=codes[b[0]]; y=b[1][:4]; lab.setdefault(c,set()).add((b[12],y))
n1=n2=0
for c,v in lab.items():
    if len({x[0] for x in v})>1: print('two labels',c,v)
    for l,y in v:
        if c in pre and y<'2010': n1+=pre[c]==l; n2+=1
print('page label = early file label before 2010:',n1,'of',n2)
for c in ('HOGANAS','CABOTINDIA','CENTAKCHEM','APPAPER','BANARISUG','L&T','TVSELEC'):
    for b in d['buys']:
        if codes[b[0]]==c and b[1]<'2003': print(c,b)
