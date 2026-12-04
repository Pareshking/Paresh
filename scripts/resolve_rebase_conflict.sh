#!/usr/bin/env bash
# Resolve a rebase conflict in the files a sync step writes: this run's copy wins (S264 K01-002, K01-013).
#
#   bash scripts/resolve_rebase_conflict.sh [--main PATH]... PATHSPEC...
#
# In a rebase the sides are swapped: --theirs is the commit being replayed (this run's data) and --ours is
# origin/main. Each conflicted path under a PATHSPEC (a file, a directory, or a quoted glob) takes this run's
# copy; a path given with --main keeps origin/main's copy instead. Where the chosen side has no copy (a
# modify/delete conflict: that side deleted the file) the file is removed. Every resolved path is staged.
#
# Before this, each workflow ran `git checkout --theirs -- data/ 2>/dev/null || true` and `git add -A data/`:
# on a modify/delete conflict git refused the whole checkout, the error was hidden, and `git add` marked every
# conflicted file resolved WITH its conflict markers, which the push then landed on main.
#
# Exits 1 when a conflicted path lies outside every PATHSPEC (this step does not write it, so it is not this
# step's to resolve), a checkout, add or rm fails, or a staged file still carries conflict markers; the caller
# then aborts the rebase.
#
# The list of conflicted paths is read to its end before any path is touched, and whether the chosen side
# deleted a file is read from the index's stages (`git ls-files -u`), never inferred from a failed checkout
# (S275, 4 Dec 2026). `git diff` prints the paths and only then takes index.lock to refresh the index; this loop
# used to read the paths as they came, so its first `git checkout` could meet that lock, fail with its error
# hidden, and `git rm` this run's copy of a data file (main's V1 Full Validation 47441658366 lost
# data/both.json that way).
set -uo pipefail

main=()
specs=()
while [ $# -gt 0 ]; do
  case "$1" in
    --main) main+=("$2"); shift 2 ;;
    *) specs+=("$1"); shift ;;
  esac
done
if [ ${#specs[@]} -eq 0 ] && [ ${#main[@]} -eq 0 ]; then
  echo "::error::resolve_rebase_conflict.sh: no paths given"
  exit 2
fi

under() {   # under FILE PATTERN...: FILE is one of the patterns, or inside a directory one names
  local f=$1 s
  shift
  for s in "$@"; do
    # shellcheck disable=SC2254   # the pattern is a glob on purpose
    case "$f" in $s|${s%/}/*) return 0 ;; esac
  done
  return 1
}

status=0
mapfile -t conflicted < <(git diff --name-only --diff-filter=U)
for f in "${conflicted[@]}"; do
  [ -n "$f" ] || continue
  if under "$f" "${main[@]}"; then
    side=--ours; stage=2; who="origin/main's"
  elif under "$f" "${specs[@]}"; then
    side=--theirs; stage=3; who="this run's"
  else
    echo "::warning::Rebase conflict on ${f}, which this step does not write: left unresolved."
    status=1
    continue
  fi
  if git ls-files -u -- "$f" | awk -v s="$stage" '$3 == s { found = 1 } END { exit !found }'; then
    if git checkout "$side" -- "$f" && git add -- "$f"; then
      # A warning (S225 (3)): the green scan puts it on the warning issue, as one side's copy replaced the other's.
      echo "::warning::Rebase conflict on ${f}: kept ${who} copy."
    else
      echo "::error::Rebase conflict on ${f}: could not take ${who} copy; not continuing the rebase."
      status=1
    fi
  elif git rm -q -- "$f" >/dev/null; then
    echo "::warning::Rebase conflict on ${f}: ${who} side deleted it, so it is removed."
  else
    echo "::error::Rebase conflict on ${f}: ${who} side deleted it, but it could not be removed; not continuing the rebase."
    status=1
  fi
done

if git diff --cached | grep -qE '^\+(<<<<<<<|>>>>>>>) '; then
  echo "::error::A staged file still carries conflict markers; not continuing the rebase."
  status=1
fi
exit $status
