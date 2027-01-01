import sys,os,logging
C=os.getcwd(); sys.path.insert(0,C); logging.disable(50)
from scripts import newlook_night as N
from src.newlook.lib import night
from src.newlook.figures import stock as M
import pandas as pd
night._archive=lambda:None
g=M._whole_ground(N._site()); P=set(g.all.printed.columns)
r=set(g.all.ranked.columns); b=set(g.all.beside.columns)
print('ranked',len(r),'not printed',len(r-P), sorted(r-P)[:60]); print('beside',len(b),'not printed',len(b-P-r), sorted(b-P-r)[:30])
ch=g.all.changed; x=ch[(ch.status=='ok')&(ch.date>'2026-01-01')&(ch.kind!='dividend')&~ch.code.isin(P)]; print(x.to_string())
