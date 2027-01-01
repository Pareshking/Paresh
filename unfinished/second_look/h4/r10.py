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
print(len(every),len(al))
pl=[x for x in al if x[1].lower() in names.PLAIN]; print('PLAIN alone',len(pl)); print('\n'.join(map(str,pl)))
print('-- other single words of the ranked'); print('; '.join(f'{x[1]}={x[2]}' for x in al if x[3] and x[1].lower() not in names.PLAIN))
import json; json.dump({s:[sh[s],every[s],s in g.of] for s in every},open('/tmp/claude-0/s/023438141657/scratchpad/audit2/h4/names_before.json','w'))
