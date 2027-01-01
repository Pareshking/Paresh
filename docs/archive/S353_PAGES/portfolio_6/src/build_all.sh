# the whole build, in order
cd "$(dirname "$0")"; PY=/tmp/claude-0/s/737984279691/scratchpad/venv/bin/python; for f in recount.py past_lines.py weights.py trading.py wait.py data.py.txt join_days.py; do $PY $f > /dev/null || exit 1; done; node build.js
