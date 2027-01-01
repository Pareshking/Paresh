import sys,os,logging
C='/tmp/claude-0/s/023438141657/scratchpad/p6b'; os.chdir(C); sys.path.insert(0,C); logging.disable(logging.CRITICAL)
from src.newlook.figures import backtest as b
from src.newlook import frame
d=b.figures(None); x=frame.text(d)
open('/tmp/claude-0/s/023438141657/scratchpad/bt_work/page_figs.json','wb').write(x if isinstance(x,bytes) else x.encode())
print(len(x), list(d)[:80])
