cd /tmp/claude-0/s/193589310734/scratchpad/onefile; A="/tmp/claude-0/s/193589310734/scratchpad/onefile_work/long_head /tmp/claude-0/s/193589310734/scratchpad/early_vls/out /tmp/claude-0/s/193589310734/scratchpad/onefile_work/new"
python scripts/research/price_history_proof.py runs $A /tmp/claude-0/s/193589310734/scratchpad/onefile_work/q0.csv 0/2 > /tmp/claude-0/s/193589310734/scratchpad/onefile_work/q0.log 2>&1 &
python scripts/research/price_history_proof.py runs $A /tmp/claude-0/s/193589310734/scratchpad/onefile_work/q1.csv 1/2 > /tmp/claude-0/s/193589310734/scratchpad/onefile_work/q1.log 2>&1
wait
