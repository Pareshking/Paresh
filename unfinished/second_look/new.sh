#!/bin/bash
# new.sh: the mended code on tonight's data, in audit2/site2; figures of pages: figs2.sh <page>...
S=/tmp/claude-0/s/023438141657/scratchpad; B=$S/audit2
[ -d $B/site2 ] || cp -r $B/site $B/site2
rm -rf $B/site2/src $B/site2/static $B/site2/scripts; cp -r $S/wm0/src $S/wm0/static $S/wm0/scripts $B/site2/
