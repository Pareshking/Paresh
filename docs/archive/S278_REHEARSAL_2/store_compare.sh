#!/bin/bash
# S185 store comparison (owner, 18 Dec 2026; TODO S278): did any December book move?
# The December books (and the months before them) are formed again by main's freeze code on today's published
# Screener store, cut at 1 Dec 2026, and compared with the books formed on 18 Dec (december_books_18dec.json).
# Done when it prints "no December book moved"; a moved name goes to the owner before 1 Jan.
#
# Usage: store_compare.sh WORKDIR [MAIN_CHECKOUT]
#   WORKDIR        a new, empty directory for the downloads and results
#   MAIN_CHECKOUT  the code to run (default: the checkout this script is in); its data/ ledgers are read
# Env: PYTHON (default python), PORT (default 8790). Needs gh (REST only) and network to GitHub.
# Nothing is published: --dry-run, R2 and AWS variables unset, prices served from WORKDIR on 127.0.0.1.
set -euo pipefail
KIT=$(cd "$(dirname "$0")" && pwd)
W=${1:?usage: store_compare.sh WORKDIR [MAIN_CHECKOUT]}
CODE=${2:-$(git -C "$KIT" rev-parse --show-toplevel)}
PY=${PYTHON:-python}
PORT=${PORT:-8790}
mkdir -p "$W"
W=$(cd "$W" && pwd)
mkdir -p "$W/download" "$W/serve"

echo "== release assets (data-latest)"
gh api repos/Pareshking/Paresh/releases/tags/data-latest \
  --jq '.assets[] | select(.name|test("^(screener_prices.parquet|nse_closes.parquet|nse_long_close.parquet|nse_long_report.json)$")) | [.id,.name,.updated_at] | @tsv' \
  > "$W/assets.tsv"
cat "$W/assets.tsv"
while IFS=$'\t' read -r id name _; do
  gh api -H "Accept: application/octet-stream" "repos/Pareshking/Paresh/releases/assets/$id" > "$W/download/$name"
done < "$W/assets.tsv"
[ "$(wc -l < "$W/assets.tsv")" -eq 4 ] || { echo "expected 4 assets"; exit 2; }

echo "== Screener store cut at 2026-12-01"
"$PY" -I -c '
import sys
import pandas as pd
f = pd.read_parquet(sys.argv[1])
print("store", f.shape, f.index.min().date(), "to", f.index.max().date())
c = f.loc[:"2026-12-01"]
print("cut", c.shape, "last", c.index.max().date())
c.to_parquet(sys.argv[2])
' "$W/download/screener_prices.parquet" "$W/serve/screener_prices.parquet"
cp "$W/download/nse_closes.parquet" "$W/download/nse_long_close.parquet" "$W/download/nse_long_report.json" "$W/serve/"

"$PY" -I -m http.server "$PORT" --bind 127.0.0.1 --directory "$W/serve" > "$W/serve.log" 2>&1 &
SERVER=$!
trap 'kill $SERVER 2>/dev/null || true' EXIT
sleep 2

echo "== books on $(git -C "$CODE" rev-parse --short HEAD)"
cd "$CODE"
for pair in 750:track_record.json nano:track_record_nano.json combined:track_record_combined.json 1000:track_record_1000.json; do
  sys=${pair%%:*}; led=${pair#*:}; out=$W/$sys
  mkdir -p "$out" "$W/cache_$sys"
  cp "data/$led" "$out/$led"
  set +e
  env -u AWS_ACCESS_KEY_ID -u AWS_SECRET_ACCESS_KEY -u R2_ACCOUNT_ID -u R2_ACCESS_KEY_ID -u R2_SECRET_ACCESS_KEY \
    -u R2_BUCKET -u R2_ENDPOINT PYTHONPATH=. UMIYA_DATA_DIR="$W/cache_$sys" \
    UMIYA_SCREENER_URL="http://127.0.0.1:$PORT/screener_prices.parquet" UMIYA_NSE_LONG_URL="http://127.0.0.1:$PORT" \
    "$PY" "$KIT/drs_books.py" "$out/books.json" "$out/$led" "$sys" > "$out/log.txt" 2>&1
  rc=$?
  set -e
  echo "$sys rc $rc"
done

echo "== against the 18 Dec books"
"$PY" -I -c '
import json
import sys
from pathlib import Path
base = json.loads(Path(sys.argv[1]).read_text())
work = Path(sys.argv[2])
moved = False
for system, months in base.items():
    path = work / system / "books.json"
    if not path.exists():
        print(f"{system}: no books (see {path.parent}/log.txt)")
        moved = True
        continue
    now = json.loads(path.read_text())
    for month, held in sorted(months.items()):
        got = now.get(month)
        if got is None:
            print(f"{system} {month}: missing today")
            moved = True
            continue
        out_, in_ = sorted(set(held) - set(got)), sorted(set(got) - set(held))
        dw = max((abs(held[s] - got[s]) for s in set(held) & set(got)), default=0.0)
        if out_ or in_ or dw > 1e-9:
            moved = True
            print(f"{system} {month}: out {out_} in {in_} max weight change {dw:.6f}")
    print(f"{system}: {len(months)} months compared")
print("A DECEMBER BOOK MOVED: bring it to the owner before 1 Jan" if moved else "no December book moved")
sys.exit(1 if moved else 0)
' "$KIT/december_books_18dec.json" "$W"
