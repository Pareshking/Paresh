#!/usr/bin/env bash
# S300 (10 Dec 2026): start the workflows a finished run chains to, for a run GitHub's own token started.
#
# GitHub starts no workflow_run for a run that GITHUB_TOKEN started (S271), so when the catch-up
# (screener_catchup.yml) dispatches a writer, nothing chained on it follows: on 10 Dec the Screener sync, the
# NSE indices and the FII/DII runs it started were green and no daily sync or app pack followed, so the site
# kept 8 Dec. Each writer's last step calls this, only for such a run and only on success, with the workflows
# that chain on it (tests/test_s300_catchup_chain.py checks the list against their workflow_run triggers).
#
#   bash scripts/start_successors.sh app_pack.yml nse_long_prices.yml:nightly=yes
#
# An argument is a workflow file, with its workflow_dispatch inputs after a colon (k=v, comma-separated).
# Every one is tried; the step fails at the end if any could not be started.
set -uo pipefail
: "${GITHUB_REPOSITORY:?}"
failed=0
for spec in "$@"; do
  wf="${spec%%:*}"
  args=(-X POST "repos/$GITHUB_REPOSITORY/actions/workflows/$wf/dispatches" -f ref=main)
  if [[ "$spec" == *:* ]]; then
    IFS=',' read -r -a pairs <<< "${spec#*:}"
    for kv in "${pairs[@]}"; do args+=(-f "inputs[${kv%%=*}]=${kv#*=}"); done
  fi
  if gh api "${args[@]}" >/dev/null; then
    echo "Started $wf on main${spec#"$wf"}"
  else
    echo "::error::Could not start $wf; it follows this run on a normal night (S300)"
    failed=1
  fi
done
exit "$failed"
