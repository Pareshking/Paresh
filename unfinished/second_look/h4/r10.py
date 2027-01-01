import sys,os,logging
C=os.getcwd(); sys.path.insert(0,C); logging.disable(50)
from scripts import newlook_night as N
from src.newlook.lib import night, names
from src.newlook.figures import stock as M
night._archive=lambda:None
import inspect
g=M._whole_ground(N._site())
every={s:g.all.shares.name(s) for s in [*g.of,*g.all.shares.others]}
sh=names.shorts(every)
al=[(s,sh[s],every[s], s in g.of) for s in every if s not in names.SHORT and ' ' not in sh[s] and ' ' in every[s] and sh[s].lower()==every[s].split()[0].lower()]
pl=[x for x in al if x[1].lower() in names.PLAIN]; print('PLAIN alone',len(pl)); print('\n'.join(map(str,pl)))
import json; old=json.load(open("/tmp/claude-0/s/023438141657/scratchpad/audit2/h4/names_before.json")); print("CHANGED", [(s,old[s][0],sh[s],every[s]) for s in every if old.get(s,[None])[0]!=sh[s]]); from collections import Counter; c=Counter(sh.values()); print("TWICE",[k for k,v in c.items() if v>1][:20])
