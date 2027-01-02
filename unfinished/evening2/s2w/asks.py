import sys, shutil, tempfile; S="/tmp/claude-0/s/023438141657/scratchpad/"; sys.path[:0]=[S+"x_onefile"]
from pathlib import Path
import src.engine.pipeline
from src.core import config
from src.loaders import nse_long as nl
import os
asked=[]
class R:
    def __init__(s,ok): s.status_code=206 if ok else 404; s.headers={"ETag":'"e"'} if ok else {}; s.content=b""
    def close(s): pass
def get(url,**k): asked.append(url.rsplit("/",1)[1]); return R("history" not in url)
nl.requests.get=get
d=Path(tempfile.mkdtemp(dir=S+"n500/s2w")); os.symlink(S+"audit2/files_new/nse_long_close.parquet",d/"nse_long_close.parquet"); (d/"nse_long_close.parquet.revision").write_text('release:"e"')
for on in (False,True):
    config.ONE_PRICE_FILE=on; nl._PUBLISHED.clear(); asked.clear(); n=[]
    for s in ("ITC","TCS","INFY"):
        a=len(asked); x=nl.load_columns([s],cache=d,lately=True); n.append(len(asked)-a)
    print("one file on, not there" if on else "off", "questions to the release a share:",n, x.shape)
shutil.rmtree(d)
