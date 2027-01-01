"""rank_at.py <copy> <tag> <limit>: rank.py with the large-dividend limit set to <limit> of the price; nothing else changes"""
import sys,os
C,tag,lim=sys.argv[1:4]; os.chdir(C); sys.path.insert(0,C)
from src.loaders import nse_adjusted as n
assert n.LARGE_DIVIDEND==.10; n.LARGE_DIVIDEND=float(lim)
import src.core.config as c; print('payouts out',c.RANKING_TAKES_OUT_PAYOUTS,'demergers',c.RANKING_DEMERGERS_AS_NSE,'limit',n.LARGE_DIVIDEND,flush=True)
sys.argv=['rank.py',C,tag]; exec(compile(open('/tmp/claude-0/s/023438141657/scratchpad/p7_work/rank.py').read(),'rank.py','exec'))
