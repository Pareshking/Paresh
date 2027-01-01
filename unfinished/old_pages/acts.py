import sys,os,pickle
S='/tmp/claude-0/s/023438141657/scratchpad/'; t=sys.argv[1]; os.chdir(S+t); sys.path.insert(0,S+t); sys.dont_write_bytecode=True; os.environ['UMIYA_DATA_DIR']=S+'oldp/c'+('A' if t=='p7old' else 'B')
import pandas as pd
from src.ui.views import stock_view as v; from src.ui import stock_lines as sl
import inspect
a,frm=v._nse_action_list_read() if hasattr(v,'_nse_action_list_read') else v._nse_action_list()
syms=sorted(pd.read_csv('data/nse_prices/'+'x') if False else set(a.symbol.astype(str)))
kw={'as_of':pd.Timestamp('2026-12-31')} if 'as_of' in inspect.signature(sl.nse_actions).parameters else {}
pickle.dump((str(frm),{s:[repr(x) for x in sl.nse_actions(a,s,**kw)] for s in syms}),open(S+f'oldp/acts_{t}.pkl','wb')); print(t,frm,len(a),len(syms))
