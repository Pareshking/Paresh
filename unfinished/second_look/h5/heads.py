import json,sys;sys.path.insert(0,'.')
from collections import Counter
from tests.test_s388_backtest_page import WHOLE,own_words
r=own_words(WHOLE,"[...Object.entries(OW.tries).map(([n,t])=>[n,[t[5],t[6],t[7],t[8]],t[9],...verdict({lb:t[5],ob:t[6],ls:t[7],os:t[8],v:t[9]})]),...OW.sets.map(s=>['SET '+s.n,[s.lb,s.ob,s.ls,s.os],s.v,...verdict(s)])]")
print(Counter((x[2],x[3]) for x in r))
for x in r:
    if 'sure' in x[3] or x[0].startswith('SET'): print(x[0],x[1],x[3],x[4][:110])
