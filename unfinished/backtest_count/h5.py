import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
from h1 import *
import h1
mm.PLACEALL=True; mm.PS=PSf
r=run(**{**B,'lock':L,'keep':40,'exit200':False}); print('December with page scores+locks',*map(str,stats(r)),'since 2010',stats(r,'2009-12-31')[0]); pickle.dump(r,open(W+'h5dec.pkl','wb'))
# due days of the 60 waits: one price or traded
qq=q['lock']; n2=[(w[0],w[1],abs(int(qq[w[2]+1,pc[w[1]]]))) for w in q['waits'] if w[0] in('sale','purchase')]
import collections; print(collections.Counter((a,c) for a,b,c in n2))
