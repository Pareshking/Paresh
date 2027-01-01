import pandas as pd,json
D='/tmp/claude-0/s/023438141657/scratchpad/audit2/site/data/'; F='/tmp/claude-0/s/023438141657/scratchpad/audit2/files/'
b=json.load(open(D+'record_books.json'))
pd.set_option('display.width',250); pd.set_option('display.max_rows',500)
for k in ['750','1000','nano']:
    for m,v in b[k].items():
        d=pd.DataFrame(v['book']); print('##',k,m,len(d)); 
        for s,g in d.groupby('Period Start'):
            print(s,g['Period'].iloc[0],len(g),g['Action'].str[:12].value_counts().to_dict(),'w',round(g['Weight %'].sum(),2),round(g['Weight %'].min(),2),round(g['Weight %'].max(),2))
d=pd.DataFrame(b['750']['2026-12']['book']); print(d[d['Period Start']=='2026-12-31'].to_string()); print(d[d['Period Start']=='2026-12-01'].to_string())
d=pd.DataFrame(b['nano']['2026-12']['book']); print(d.to_string())
