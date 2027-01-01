"""figs.py <copy> <out> <page>...: the figures of each page as the site makes them, one fork a page"""
import sys,time,os,logging,json,traceback,signal
C,OUT=sys.argv[1],sys.argv[2]; os.chdir(C); sys.path.insert(0,C); sys.dont_write_bytecode=True; logging.disable(logging.CRITICAL)
from scripts import newlook_night as N
from src.newlook.lib import night
from src.newlook import frame
night._archive=lambda:None
for job in sys.argv[3:]:
    page,_,share=job.partition(':'); pid=os.fork()
    if pid==0:
        t=time.time(); signal.alarm(170)
        try:
            m=N._module(page)
            if page=='stock': m._asked=lambda: share
            b=frame.text(m.figures(N._site())); open(f'{OUT}/{page}{"_"+share if share else ""}.json','wb').write(b); r=['ok',len(b)]
        except BaseException as e:
            r=['FAIL',type(e).__name__,str(e)[:160],[f"{x.filename.split('/src/')[-1]}:{x.lineno}" for x in traceback.extract_tb(e.__traceback__)[-14:]]]
        print(json.dumps([job,*r,round(time.time()-t,1)]),flush=True); os._exit(0)
    os.waitpid(pid,0)
