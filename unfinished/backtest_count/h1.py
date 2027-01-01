import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
import mine2 as mm
from mine2 import *
B=dict(maxgap=30,part=True,lab='page',listday='first'); K=np.load(W+'K.npy')
q=pickle.load(open(W+'page_read.pkl','rb')); pc={c:i for i,c in enumerate(q['cols'])}; ix=np.array([pc.get(c,-1) for c in C])
def PSf(i,lag,mem):
    sc,z=scores(i,lag,mem,'sd'); m=ENDS.index(i); s=np.where(ix>=0,q['score'][m][ix],np.nan); return s,z
# the page's own lock table on my grid
L=np.zeros_like(K); pos=D.searchsorted(q['dates']); ok=(pos<len(D))&(D[np.minimum(pos,len(D)-1)]==q['dates']); h=ix>=0
T=np.zeros((len(q['dates']),k),np.int8); T[:,h]=np.sign(q['lock'][:,ix[h]]); L[pos[ok]]=T[ok]
pg=q['line']
def show(nm,r):
    v=r['V']; y=v.resample('YE').last().pct_change(); z=pg.resample('YE').last().pct_change(); d=(np.log1p(y)-np.log1p(z))*100
    print(nm.ljust(34),stats(r),'since 2010',stats(r,'2009-12-31')[0],' years off by >1:',{int(a.year):round(b,1) for a,b in d.items() if abs(b)>1},flush=True)
if __name__=='__main__':
    show('v9',run(**{**B,'lock':K}))
    mm.PLACEALL=True; show('+ place counts second lines',run(**{**B,'lock':K}))
    mm.PS=PSf; show('+ page scores',run(**{**B,'lock':K}))
    r=run(**{**B,'lock':L}); show('+ page locks',r); pickle.dump(r,open(W+'h1.pkl','wb'))
