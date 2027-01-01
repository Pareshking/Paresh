import pandas as pd
D='/tmp/claude-0/s/023438141657/scratchpad/audit2/site/data/'
b=pd.read_csv(D+'benchmarks.csv',parse_dates=['date']); print(list(b.columns)); s=b.set_index('date').iloc[:,0]
for day in ('2024-06-04','2026-04-08'):
    x=s[:day]; r=x.pct_change(); z=r['2010':]; f=x.pct_change(4)['2010':]
    print(day,'n500',round(r.iloc[-1]*100,2),'falls >=5%',(z<=-.05).sum(),sorted(set(z[z<=-.05].index.year)),'>=3%',(z<=-.03).sum(),'four-day >=7%',(f<=-.07).sum(), 'rises >=3%',(z>=.03).sum())
    print(z[z<=-.05].round(4).to_dict())
