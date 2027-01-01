import pandas as pd
R='../rel0101/'; O='out/'
for s,f,sz in (('750','rankings.parquet',(20,40,90)),('1000','rankings_1000.parquet',(20,40,90)),('nano','rankings_nano.parquet',(20,40,90))):
    p,o,n=[pd.read_parquet(x) for x in (R+f,O+'old__'+f,O+'new__'+f)]
    if s=='750': print([c for c in o.columns if 'ank' in c][:8])
    k='Symbol' if 'Symbol' in o else None
    if k: p,o,n=[x.set_index(k) for x in (p,o,n)]
    c='Rank' if 'Rank' in o else [x for x in o.columns if 'ank' in x][0]
    j=pd.concat([p[c],o[c],n[c]],axis=1,keys=['pub','old','new']); d=(j.pub-j.old).abs(); ch=(j.new-j.old)
    print('\n==',s,len(p),len(o),len(n),'published=old:',int((d==0).sum()),'differ',int((d>0).sum()),'only one side',int(j.pub.isna().ne(j.old.isna()).sum()),'| moved',int((ch!=0).sum()),'more than 3:',int((ch.abs()>3).sum()))
    if (d>0).any(): print(j[d>0].head(8))
    print(j[ch.abs()>3].sort_values('old').to_string())
    for z in sz: a=set(j.index[j.old<=z]); b=set(j.index[j.new<=z]); print('top',z,'in',b-a,'out',a-b)
