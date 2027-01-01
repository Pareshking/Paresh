#!/bin/bash
# find.sh "Day" "Page" "stands" "should" "proof" weight : adds a row to findings.md with the next number
F=/tmp/claude-0/s/023438141657/scratchpad/past/findings.md; n=$(($(grep -c '^| [0-9]' $F)+1)); printf '| %s | %s | %s | %s | %s | %s | %s |\n' "$n" "$1" "$2" "$3" "$4" "$5" "$6" >> $F; echo "find $n"
