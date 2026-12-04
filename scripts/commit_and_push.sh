#!/usr/bin/env bash
# Commit what a data step staged and push it to main, rebasing and retrying when main moved (S264 K01-014).
#
#   git add <the files this step writes>
#   bash scripts/commit_and_push.sh -m MESSAGE --what WHAT [--main PATH]... [--merge-actions-log] PATHSPEC...
#
#   -m MESSAGE           the commit message (end it with [skip ci]).
#   --what WHAT          what is pushed, for the log: "the results calendar".
#   PATHSPEC...          the files this step writes (a file, a directory or a quoted glob). On a rebase conflict
#                        in one of them, this run's copy wins (scripts/resolve_rebase_conflict.sh).
#   --main PATH          a file this step writes but whose copy on main wins a conflict (the daily sync and the
#                        former-member prices the freeze priced its months on: K01-013).
#   --merge-actions-log  on a conflict, merge data/corporate_actions_log.json with main's copy event by event: the
#                        daily sync and the Screener sync both append to it.
#
# A conflict on a file outside the PATHSPECs is not this step's to settle: the rebase is aborted and the step
# fails at once, naming the file. Retrying cannot clear a conflict, so it does not try again.
#
# Before this, fifteen workflows each carried their own copy of this loop, with four conflict policies (abort,
# keep this run's copy, git pull --rebase, keep this run's copy and merge the log), two back-offs and the K01-002
# fault in seven of them.
#
# PUSH_BACKOFF_SECONDS (default 5) sets the wait before attempt n+1 to n times it; the tests set it to 0.
set -uo pipefail

message=""
what="the data"
merge_log=0
main=()
specs=()
while [ $# -gt 0 ]; do
  case "$1" in
    -m) message=$2; shift 2 ;;
    --what) what=$2; shift 2 ;;
    --main) main+=("$2"); shift 2 ;;
    --merge-actions-log) merge_log=1; shift ;;
    --) shift; specs+=("$@"); break ;;
    -*) echo "::error::commit_and_push.sh: unknown option $1"; exit 2 ;;
    *) specs+=("$1"); shift ;;
  esac
done
if [ -z "$message" ] || [ ${#specs[@]} -eq 0 ]; then
  echo "::error::commit_and_push.sh: give -m MESSAGE and the paths this step writes"
  exit 2
fi
backoff=${PUSH_BACKOFF_SECONDS:-5}

# The runner has no identity; a developer's own is kept.
git config user.name >/dev/null || git config user.name 'github-actions[bot]'
git config user.email >/dev/null || git config user.email 'github-actions[bot]@users.noreply.github.com'

if git diff --cached --quiet; then
  echo "Nothing to commit: ${what} unchanged."
  exit 0
fi
git diff --cached --stat
git commit -q -m "$message" || { echo "::error::Could not commit ${what}."; exit 1; }

# The branch the push goes to: main on a schedule, the dispatched branch otherwise (nsdl_fpi's `git pull --rebase`
# did this; the others rebased a dispatched branch onto main, and the push was refused whenever that branch held
# commits main did not).
upstream=$(git rev-parse --abbrev-ref --symbolic-full-name '@{u}' 2>/dev/null || echo origin/main)

resolve_args=()
for m in "${main[@]}"; do resolve_args+=(--main "$m"); done
resolve_args+=("${specs[@]}")

for attempt in 1 2 3 4 5; do
  if [ "$(git rev-list --count "${upstream}..HEAD" 2>/dev/null || echo 1)" = 0 ]; then
    # The rebase dropped this run's commit: main already holds the same files.
    echo "Main already holds ${what}; nothing left to push."
    exit 0
  fi
  if git push; then
    echo "Pushed ${what} on attempt ${attempt}."
    exit 0
  fi
  [ "$attempt" -lt 5 ] || break
  echo "Push rejected on attempt ${attempt}; rebasing onto ${upstream}."
  # Wait first, then fetch: the push follows the rebase at once, so main has the least time to move again.
  sleep $((attempt * backoff))
  git fetch -q "${upstream%%/*}" "${upstream#*/}" || continue
  # --autostash: a tracked file the step changed but did not stage (fii_dii stages data/nse_dii.csv only when its
  # step succeeded) would otherwise stop the rebase before it starts.
  if git rebase --autostash "$upstream"; then
    continue
  fi
  if [ ! -d "$(git rev-parse --git-path rebase-merge)" ] && [ ! -d "$(git rev-parse --git-path rebase-apply)" ]; then
    echo "::error::Could not push ${what}: the rebase onto ${upstream} did not start (git's reason above)."
    exit 1
  fi
  echo "Rebase onto ${upstream} hit a conflict (attempt ${attempt})."
  if ! bash scripts/resolve_rebase_conflict.sh "${resolve_args[@]}"; then
    git rebase --abort
    echo "::error::Could not push ${what}: a rebase conflict on a file this step does not write (named above). Main's copy was not touched."
    exit 1
  fi
  if [ "$merge_log" = 1 ] && [ -f data/corporate_actions_log.json ]; then
    main_log=$(mktemp)
    if git show "${upstream}:data/corporate_actions_log.json" > "$main_log" 2>/dev/null; then
      python scripts/merge_actions_log.py "$main_log" data/corporate_actions_log.json data/corporate_actions_log.json \
        || echo "::warning::Corporate-actions log not merged with main's copy; this run's copy is kept and main's newer events may be lost."
      git add data/corporate_actions_log.json
    fi
    rm -f "$main_log"
  fi
  if ! GIT_EDITOR=true git rebase --continue; then
    if git diff --cached --quiet; then
      # Resolved to main's own copy: this run adds nothing, and the commit is dropped (the check above then stops).
      GIT_EDITOR=true git rebase --skip || git rebase --abort
    else
      git rebase --abort
    fi
  fi
done
echo "::error::Could not push ${what} after 5 attempts."
exit 1
