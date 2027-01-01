"""The lock's script as it would run again: real closes, the gate itself, and in place of November's bundle (on R2, not reachable here) the book it formed, rebuilt with the old price (equal to the log in all ten names)."""
import sys, os, json
C, system, decided = sys.argv[1:4]; os.chdir(C); sys.path.insert(0, C); O='/tmp/claude-0/s/023438141657/scratchpad/lock/out/'
import scripts.update_track_record as m
from src.engine import freeze_bundle as fb, parity_audit as pa
import pathlib, tempfile
j=json.loads(pa.ACCEPTED_DRIFT_PATH.read_text()); [j['systems'][s]['books']['2026-12'].update(decided=decided) for s in ('nano','combined')]
p=pathlib.Path(tempfile.mkdtemp())/'a.json'; p.write_text(json.dumps(j)); pa.ACCEPTED_DRIFT_PATH=p
m._bundle_bytes=lambda s,mo,d: (s,mo); res={'strategy':0.0,'benchmark':0.0}
fb.read=lambda data: {'meta':{'results':res}}; fb.replay=lambda b: {**res,'books':json.load(open(O+f'old_{system}.json'))['books']}
sys.argv=['u','--system',system,'--dry-run']; print('exit',m.main())
