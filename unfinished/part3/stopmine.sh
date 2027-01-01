#!/bin/bash
# stopmine.sh: stops the runs of past/day.sh and what they started, nothing else
kids() { local k; for k in $(ps -o pid= --ppid $1); do kids $k; done; echo $1; }
for p in $(pgrep -f "day.sh 20"); do [[ "$(tr '\0' ' ' < /proc/$p/cmdline)" == "/bin/bash ./day.sh "* ]] && kill $(kids $p) 2>/dev/null && echo "stopped $p"; done
