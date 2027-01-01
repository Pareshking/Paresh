#!/bin/bash
# tryout.sh FOLDER THEME_SRC name=drawing.html ... : a copy of the app with drawn pages in it, served on 8731 with the switch on.
# Full paths, please. FOLDER gets site/ (the copy), draw/ (the drawings, for compare.js), flags/ (a file there is a fault: SLOW holds seconds; FIGURES, NODATA, CRASH;
# BUMP: other figures) and s_new.log. Then: TRY=FOLDER node docs/archive/S388_BUILD/behave.js "" 390
set -e
[ $# -ge 3 ] || { sed -n 2,5p "$0"; exit 2; }
R=$(cd "$(dirname "$0")/../../.." && pwd); T=$(mkdir -p "$1" && cd "$1" && pwd); THEME=$2; shift 2
mkdir -p "$T/draw" "$T/flags"
for x in "$@"; do [ "${x#*=}" -ef "$T/draw/${x%%=*}.html" ] || cp "${x#*=}" "$T/draw/${x%%=*}.html"; done
cd "$R"; python scripts/newlook_from_drawing.py --theme "$THEME" tryout "$T/site" "$@"
python - "$T" "$@" <<'P'
import sys
T, names = sys.argv[1], [a.split("=")[0] for a in sys.argv[2:]]
for n in names:
    p = f"{T}/site/src/newlook/figures/{n}.py"
    t = open(p).read()
    line = '    return json.loads(Path(__file__).with_suffix(".json").read_text(encoding="utf-8"))\n'
    assert line in t, p
    open(p, "w").write(t.replace(line, f'''    F = Path("{T}/flags")
    if (F / "SLOW").exists():
        __import__("time").sleep(float((F / "SLOW").read_text()))
    if (F / "FIGURES").exists():
        raise RuntimeError("no such column: secret_column")
    out = json.loads(Path(__file__).with_suffix(".json").read_text(encoding="utf-8")) | {{"as_of": "2026-12-24"}}
    if (F / "BUMP").exists():
        out["bump"] = (F / "BUMP").read_text()
    return out
'''))
p = f"{T}/site/app.py"
t = open(p).read()
assert "\nif not data:\n" in t
open(p, "w").write(t.replace("\nif not data:\n", f'''
from pathlib import Path as _P
if _P("{T}/flags/NODATA").exists():
    data = None
if _P("{T}/flags/CRASH").exists():
    raise RuntimeError("secret_trace")
if not data:
''', 1))
P
cd "$T/site"; NEW_LOOK=${NEW_LOOK:-on} exec python -m streamlit run app.py --server.port 8731 --server.address 127.0.0.1 --server.fileWatcherType none \
  --browser.gatherUsageStats false > "$T/s_new.log" 2>&1
