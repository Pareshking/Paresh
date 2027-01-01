"""dump_book.py <copy> <tag> <system>: the lock's own script as a dry run on today's files; the gate's December book is kept, full digits. Nothing is written but out/."""
import sys, os, json
C, tag, system = sys.argv[1:4]; os.chdir(C); sys.path.insert(0, C); O = '/tmp/claude-0/s/023438141657/scratchpad/lock/out/'; os.makedirs(O, exist_ok=True)
import scripts.update_track_record as m
from src.engine import freeze_bundle as fb
def keep(result, pinned, added, *, system, archive_dir, prior=None, aliases=None, fetch=None, strict=True):
    b = fb.held_books(result); json.dump({'added': list(added), 'books': b, 'aliases': aliases}, open(O + f'{tag}_{system}.json', 'w'), indent=1, default=str)
    import pickle; pickle.dump(result.get('tradebook'), open(O + f'{tag}_{system}_tb.pkl', 'wb')); print('BOOK', system, {k: len(v) for k, v in b.items()}); return None
m._books_formed_then = keep
sys.argv = ['update_track_record.py', '--system', system, '--dry-run']; print('exit', m.main())
