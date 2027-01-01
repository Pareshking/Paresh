import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
import mine4 as mm, h1
from mine4 import *
from h1 import B,K,L,PSf,show
for nm,kw in (('January',{}),('December',dict(keep=40,exit200=False))):
    mm.PS=None; show(nm+', own scores+locks, 40% money',run(**{**B,'lock':K,**kw})); mm.PS=PSf
    r=run(**{**B,'lock':L,**kw}); show(nm+', page scores+locks, 40% money',r)
