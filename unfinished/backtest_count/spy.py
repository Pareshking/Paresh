import sys,time,os,threading,traceback,collections,resource
S='/tmp/claude-0/s/023438141657/scratchpad/'
sys.path.insert(0,S+(sys.argv[3] if len(sys.argv)>3 else 'p6b')); sys.dont_write_bytecode=True; os.environ['BACKTEST_PAGE_FILES']=S+'bt_work/files'
from src.engine.owntest import files,settings,account as ac
p=files.panel('nifty_500'); ac.run(p,settings.read('1').rules)
main=threading.main_thread().ident; C=collections.Counter(); t0=time.time(); stop=[0]; B=[]
def spy():
    while not stop[0]:
        time.sleep(.2)
        f=sys._current_frames()[main]; s=[x for x in traceback.extract_stack(f) if 'owntest' in x.filename]
        C[' > '.join(f'{x.name}:{x.lineno}' for x in s[-4:])]+=1
        if time.time()-t0>LIM: print('STOP at',round(time.time()-t0),'s; beats',B[-3:],'peak MB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024); [print(n,k) for k,n in C.most_common(10)]; sys.stdout.flush(); os._exit(0)
LIM=float(sys.argv[2]); threading.Thread(target=spy,daemon=True).start()
ac.run(p,settings.read(sys.argv[1]).rules,beat=lambda x:B.append((round(x,3),round(time.time()-t0,1)))); stop[0]=1
print('done in',round(time.time()-t0,1),'peak MB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024)
