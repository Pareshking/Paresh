from base import *
from src.engine import backtest_page as bp
import collections
cl=pd.read_csv(R+'/data/reference/nse_classification.csv').drop_duplicates('Symbol').set_index('Symbol')['Sector'].to_dict()
def labels(b,kind):
    now,_=bp.industry_map(b.c,bp.index_file_industries()); s=eh.sectors(b.lists,b.c,now) if kind=='time' else {c:cl.get(c,'Unlabelled') for c in b.c}
    t=np.array([str(s.get(c,'Unlabelled')).replace(',','') for c in b.c]); t=np.where(np.char.startswith(t.astype(str),'Unlab'),'',t); return t
def run(b,kind,tag):
    print('=====',tag); lab=labels(b,kind); P,F,M=b.P,b.F,b.M; lr=np.diff(np.log(np.where(b.fresh,F,np.nan)),axis=0,prepend=np.nan); vol=pd.DataFrame(lr).rolling(252,min_periods=200).std().to_numpy(); me=b.ends('1998-08-01'); secs=sorted(set(lab)-{''})
    # 1. one sector crowding the 50 strongest
    rows=[]
    for i in me:
        if i<252: continue
        who=M[i]&b.fresh[i]&b.fresh[i-252]; a,c=F[i]/F[i-126]-1,F[i]/F[i-252]-1; s=np.where(who,a/vol[i],np.nan),np.where(who,c/vol[i],np.nan); z=sum(pd.Series(x).rank().to_numpy() for x in s); z=np.where(np.isfinite(z),z,-1); top=np.argsort(-z,kind='stable')[:50]
        k=collections.Counter(x for x in lab[top] if x); nm,n=k.most_common(1)[0] if k else ('',0); j=i+252; mem=who
        rel=(F[j][top]/F[i][top]-1).mean()-b.ix[j]/b.ix[i]+1 if j<len(F) and np.isfinite(b.ix[i]) else np.nan; rela=(F[j][top]/F[i][top]-1).mean()-np.nanmean(F[j][mem]/F[i][mem]-1) if j<len(F) else np.nan
        rows.append((b.d[i],n,nm,sum(1 for x in lab[top] if x),rel*100,rela*100))
    d=pd.DataFrame(rows,columns=['date','n','sector','labelled','rel','rela']); hit=d[d.n>=20]; sp=spells((d.n>=20).values,6); print('20 of 50 in one sector: month ends',len(hit),'spells',[(str(d.date[q].date()),d.n[q],d.sector[q],round(d.rel[q],1),round(d.rela[q],1)) for q in sp]); print('   most in each spell year:',hit.groupby([hit.date.dt.year,'sector']).n.max().to_dict()); print('   usual most %.0f; labelled of 50 in early 2000: %s'%(d.n.median(),d[(d.date>='2000-01')&(d.date<'2000-04')].labelled.tolist()))
    g=d.rel.notna(); r1=pg('crowded: the 50 less the index, next year',gap((d.n>=20)[g],d.rel[g],d.date[g],24)) if (d.n>=20)[g].sum()>1 else None; g=d.rela.notna(); pg('crowded: the 50 less the average share',gap((d.n>=20)[g],d.rela[g],d.date[g],24)) if (d.n>=20)[g].sum()>1 else None
    # 2. the three healthiest sectors, next six months
    ema=b.px.ewm(span=200,min_periods=200).mean().to_numpy(); out=[]
    for i in me:
        j=i+126
        if j>=len(F) or i<200: continue
        who=M[i]&b.fresh[i]&np.isfinite(ema[i]); r=F[j]/F[i]-1; h={}
        for q in secs:
            k=who&(lab==q)
            if k.sum()>=5: h[q]=((P[i][k]>ema[i][k]).mean() if True else 0, r[k].mean())
        if len(h)<8: continue
        t=sorted(h.values(),key=lambda x:-x[0]); out.append((b.d[i],(np.mean([x[1] for x in t[:3]])-np.mean([x[1] for x in t]))*100))
    o=pd.DataFrame(out,columns=['date','x']); w=o[o.date>='2010-01-01']; x1,x2=w[w.date<'2018-07'],w[w.date>='2018-07']
    print('three healthiest: since 2010 %.0f%% of months, %.1f points; %.1f then %.1f (won %.0f, %.0f)'%((w.x>0).mean()*100,w.x.mean(),x1.x.mean(),x2.x.mean(),(x1.x>0).mean()*100,(x2.x>0).mean()*100)); r2=show('   three healthiest less the average sector, 6 months, since 2010',w.date,w.x,L=12); show('   since 1998',o.date,o.x,L=12); show('   before 2010',o[o.date<'2010'].date,o[o.date<'2010'].x,L=12); show('   since 2018',o[o.date>='2018'].date,o[o.date>='2018'].x,L=12)
    # 3. last year's best and worst sector
    ye=[i for i in me if b.d[i].month==12]; R_={}
    for i,j in zip(ye[:-1],ye[1:]):
        who=M[i]&b.fresh[i]; r=F[j]/F[i]-1; R_[b.d[j].year]={q:r[who&(lab==q)].mean() for q in secs if (who&(lab==q)).sum()>=5}
    ys=sorted(R_); best=again=half=low=0; n=0; per=[]
    for y0,y1 in zip(ys[:-1],ys[1:]):
        c=[q for q in R_[y0] if q in R_[y1]]; a=sorted(c,key=lambda q:-R_[y0][q]); z=sorted(c,key=lambda q:-R_[y1][q]); pb,pw=z.index(a[0]),z.index(a[-1]); n+=1; again+=pb==0; half+=pb<len(z)/2; low+=pw>=len(z)/2; per.append((y1,pb+1,pw+1,len(z)))
    print(f'last year\'s best sector: led again {again} of {n}, better half {half}; last year\'s worst in the lower half {low} of {n}; before 2010 {sum(p[2]>p[3]/2 for p in per if p[0]<2010)} of {sum(p[0]<2010 for p in per)}, 2010-17 {sum(p[2]>p[3]/2 for p in per if 2010<=p[0]<2018)} of 8, since 2018 {sum(p[2]>p[3]/2 for p in per if p[0]>=2018)} of {sum(p[0]>=2018 for p in per)}')
    # the worst sector's return against the average sector the next year
    xs=[]; 
    for y0,y1 in zip(ys[:-1],ys[1:]):
        c=[q for q in R_[y0] if q in R_[y1]]; w0=min(c,key=lambda q:R_[y0][q]); xs.append((R_[y1][w0]-np.mean([R_[y1][q] for q in c]))*100)
    (lo,hi),p=block(xs,L=1); print('   worst sector less the average sector, next year %.1f [%.1f,%.1f] p %.3f'%(np.mean(xs),lo,hi,p),'halves %.1f %.1f since 2018 %.1f'%(np.mean(xs[:len(xs)//2]),np.mean(xs[len(xs)//2:]),np.mean(xs[-9:])))
if __name__=='__main__':
    run(Base('old','traded'),'today','THEN: old prices, most traded 500, today\'s labels'); b=Base('new'); run(b,'time','NOW: corrected, true lists, sectors of the time')
