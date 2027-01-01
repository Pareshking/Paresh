import sys,time; sys.argv=["x"]+sys.argv[1:]; S="/tmp/claude-0/s/023438141657/scratchpad"; sys.path.insert(0,S+"/w360/scripts/research"); sys.path.insert(0,S+"/w360")
import earnings_momentum as em; from pathlib import Path
g=em.Ground(S+"/s360/ann/nse_announcements.parquet",S+"/rel"); q,m=em.quick(g,S+"/rel",Path(S+"/s360/out"))
t=time.time(); q.run(m["drop"]); print("one run",time.time()-t)
