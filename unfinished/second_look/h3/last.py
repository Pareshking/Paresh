import sys;sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/audit2/h3')
from lib import *
q=pd.read_parquet(D+'nse_indices_history.parquet');n=q[(q.key=='nifty_50')&(q.date.astype(str)>='2021-03-26')&(q.date.astype(str)<='2021-04-05')];print(n[['date','close','pe']])
b=json.load(open(D+'record_books.json')) if __import__('os').path.exists(D+'record_books.json') else None
import glob
p=glob.glob(D+'**/record_books.json',recursive=True)[0];b=json.load(open(p));print(type(b),str(b)[:700])
e=glob.glob(D+'**/book_exposure.csv',recursive=True)[0];x=pd.read_csv(e);print(x.head(3));print(x[x.iloc[:,0].astype(str).str.contains('2008-10|2020-03')].tail(12))
