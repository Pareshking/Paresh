"""unread.py DAY: which file each list lacks on that day (the pages say then that the list cannot be read)"""
import os,sys,logging
d=sys.argv[1]; os.chdir('/tmp/claude-0/s/023438141657/scratchpad/past/'+d); sys.path.insert(0,'.')
import src.newlook.lib.systems as s
from src.engine.extra_universe import SYSTEM_750 as A, SYSTEM_NANO as C
from src.engine.systems import SYSTEM_1000 as B, inception
import pandas as pd
logging.basicConfig(level=logging.WARNING); logging.getLogger('streamlit').setLevel(50)
from src.newlook.lib import night
from scripts import newlook_night as N
site=N._site(); print(type(site)); 
for k in (A,B,C):
    try: y=site.system(k)
    except Exception as e:
        y=None; print(k, repr(e)[:200], [a for a in dir(site) if not a.startswith('_')][:40]); break
    print(k, inception(k), y.as_of, 'unread:', y.unread, 'months', list((y.ledger.get('months') or {}))[:4], 'book', len(y.book))
