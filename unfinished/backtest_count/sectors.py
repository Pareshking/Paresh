import pandas as pd, json, glob, os
S='/tmp/claude-0/s/023438141657/scratchpad/'; R=S+'p6b/'; W=S+'bt_work/'
P=pd.read_pickle(W+'P.pkl'); d=json.load(open(W+'sec.json')); pre=d['pre']
ref=pd.read_csv(R+'data/reference/nse_classification.csv').set_index('Symbol')['Sector'].dropna().to_dict()
tv=pd.read_csv(R+'data/nse_tv_classification.csv').set_index('Symbol')['TV_Industry'].dropna().to_dict()
lists={}
for f in ['ind_niftytotalmarket_list.csv','ind_nifty500list.csv','ind_nifty1000_list.csv']:
    p=R+'data/indices/'+f
    if os.path.exists(p):
        q=pd.read_csv(p)
        for s,i in zip(q['Symbol'],q['Industry']): lists.setdefault(s,i)
    else: print('no',f,os.listdir(R+'data/indices')[:30])
nse=set(ref.values())
good={**ref,**lists}
m=pd.DataFrame({'tv':pd.Series(tv),'n':pd.Series(good)}).dropna()
maj=m.groupby('tv')['n'].agg(lambda x:x.value_counts().index[0]).to_dict()
hand={'8KMILES':'Information Technology','DHFL':'Financial Services','EQUITAS':'Financial Services','GRUH':'Financial Services','ISEC':'Financial Services','SBBJ':'Financial Services','SBT':'Financial Services','MYSOREBANK':'Financial Services','UNITEDBNK':'Financial Services','SHRIRAMCIT':'Financial Services','UJJIVAN':'Financial Services','BHARATFIN':'Financial Services','SFCL':'Construction Materials','OCL':'Construction Materials','BINANICEM':'Construction Materials','TATAMTRDVR':'Automobile and Auto Components','SPICEJET':'Services','TIDEWATER':'Oil, Gas & Consumable Fuels','TINPLATE':'Metals & Mining','JSLHISAR':'Metals & Mining','OPTOCIRCUI':'Healthcare','GEODESIC':'Information Technology','COREEDUTEC':'Consumer Services','FRETAIL':'Consumer Services','FLFL':'Consumer Services','TECHNO':'Construction','ICSA':'Capital Goods','MANPASAND':'Fast Moving Consumer Goods','KWALITY':'Fast Moving Consumer Goods','TREEHOUSE':'Consumer Services','SUNCLAYLTD':'Automobile and Auto Components','EROSMEDIA':'Media, Entertainment & Publication','SITINET':'Media, Entertainment & Publication','RELMEDIA':'Media, Entertainment & Publication','ORBITCORP':'Realty','INFINITE':'Information Technology','MANGCHEFER':'Chemicals','EXCELCROP':'Chemicals','TCNSBRANDS':'Consumer Durables'}
out={}; src={}
for c in P.columns:
    for n,v in (('list',lists.get(c)),('ref',ref.get(c)),('pre',pre.get(c)),('tv',maj.get(tv.get(c))),('hand',hand.get(c))):
        if isinstance(v,str): out[c]=v; src[c]=n; break
    else: out[c]='?'+c; src[c]='none'
print(pd.Series(src).value_counts()); print(sorted(set(v for v in out.values() if v[0]!='?')))
json.dump(out,open(W+'sector.json','w'))
