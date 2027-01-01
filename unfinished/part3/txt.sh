#!/bin/bash
# txt.sh DAY PAGE [WIDTH]: the words of a page in few lines, to read
sed '/^\s*$/d' /tmp/claude-0/s/023438141657/scratchpad/past/out_$1/look/$2-${3:-1440}.txt | awk '{printf "%s%s", $0, (length($0)<60?" / ":"\n")}'
