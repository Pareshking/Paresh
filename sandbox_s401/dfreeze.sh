#!/bin/bash
# dfreeze.sh NAME PORT "UTC clock" TAG: freeze every ledger as the monthly job does
B=/tmp/claude-0/s/737984279691/scratchpad/b19; A=$B/x/arch; L=$B/x/fz_$1; mkdir -p $A $L; : > $L/rc.txt
one(){ n=$1; shift; $B/rin.sh $N $P "$C" python scripts/update_track_record.py --archive-dir $A "$@" > $L/$n.log 2>&1; echo "$n rc $?" >> $L/rc.txt; }
N=$1; P=$2; C=$3
one 750; for s in nano combined 1000; do one $s --system $s; done
one shadow --shadow; for b in high90 breadth_long skip5 loose_exit loose_exit_skip5 mid25 long20 best_mix; do one $b --shadow $b; done; echo DONE >> $L/rc.txt
