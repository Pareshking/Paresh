#!/bin/bash
# setup.sh <commit>: a frozen copy of the code and of the published files for the audit
set -e
S=/tmp/claude-0/s/023438141657/scratchpad; A=$S/audit2; C=$1; cd /home/user/paresh
git fetch -q origin "$C" 2>/dev/null || git fetch -q origin '+refs/heads/main:refs/remotes/origin/main'
rm -rf $A/site $A/approved; mkdir -p $A/site $A/approved $A/files $A/out
git archive $C | tar -x -C $A/site --exclude='docs' --exclude='tests' --exclude='.github' --exclude='reports' --exclude='README.md' --exclude='nse_index_rebuild/*.md' --exclude='CLAUDE.md' --exclude='.claude' --exclude='AGENTS.md' --exclude='CHANGELOG.md'
git archive $C docs/THEME.md docs/archive/MOCKUPS.md docs/archive/mockups docs/archive/S354_THEME/sample.html | tar -x -C $A/approved
for p in actions backtest data guide indices market portfolio screener sectors stock watchlist; do git archive $C docs/archive/S353_PAGES/${p}_6 | tar -x -C $A/approved --wildcards '*.html' 2>/dev/null || true; done
git archive $C docs/archive/S350_PANEL_2026-12-28/design_d/dashboard.html | tar -x -C $A/approved
cp $A/frame.html $A/approved/frame.html; printf 'NEW_LOOK = "on"\nOWNER_KEY = "test-key-local"\n' > $A/site/.streamlit/secrets.toml
echo "$C" > $A/commit
gh api "repos/Pareshking/Paresh/releases/372581849/assets?per_page=100" --jq '.[]|"\(.name) \(.digest)"' | sort > $A/assets.txt
sha256sum < $A/assets.txt | cut -c1-64 > $A/fingerprint; echo "fingerprint $(cat $A/fingerprint)"
cd $A/files
for f in $(git -C /home/user/paresh show $C:src/core/config.py | grep -o "zzz" ; cut -d' ' -f1 $A/assets.txt | grep -E '^(screener_prices|rankings.*|nse_closes|nse_long_.*|nse_early_(close|value|report).*|own_test.*|nse_raw_pack|nse_actions_pack)\.?(parquet|json|npz|zip)?'); do
  D=$(grep "^$f " $A/assets.txt | cut -d: -f2); [ -f $f ] && [ "$(sha256sum $f | cut -c1-64)" = "$D" ] && continue
  curl -sSL -m 300 -o $f https://github.com/Pareshking/Paresh/releases/download/data-latest/$f
  [ "$(sha256sum $f | cut -c1-64)" = "$D" ] || echo "DIFFERS $f"
done
ls -la $A/files | awk '{print $5,$9}'
