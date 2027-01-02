#!/bin/bash
# Every 10 minutes: pull, run alarms3.py and guess_iran.py, push data/alarms.csv and data/coord.csv if they changed.
#   start:  setsid nohup code/update_alarms10min.sh >/dev/null 2>&1 &
#   once:   code/update_alarms10min.sh once
#   stop:   code/update_alarms10min.sh stop
#   log:    tail -f ~/.cache/update_alarms10min.log
# Only those two files are committed. A round is skipped when they have uncommitted edits,
# or when there are local commits that were not pushed.
REPO=/home/yuval/alarms
PY=/home/yuval/.pyenv/versions/3.10.13/bin/python
FILES=(data/alarms.csv data/coord.csv)
EVERY=600
LOG=$HOME/.cache/update_alarms10min.log
PIDFILE=$HOME/.cache/update_alarms10min.pid
export GIT_TERMINAL_PROMPT=0
export GIT_SSH_COMMAND="ssh -o BatchMode=yes -o ConnectTimeout=20"

say() { echo "$(date '+%F %T') $*" | tee -a "$LOG"; }
restore() { git restore --staged --worktree -- "${FILES[@]}"; }

one_round() {
    [ "$(git branch --show-current)" = master ] || { say "SKIP: not on master"; return 1; }
    [ -z "$(git status --porcelain -- "${FILES[@]}")" ] || { say "SKIP: uncommitted edits in ${FILES[*]}"; return 1; }
    # fast-forward only: other uncommitted files are left alone
    timeout 120 git pull -q --ff-only >>"$LOG" 2>&1 || { say "SKIP: pull failed"; return 1; }
    [ "$(git rev-list --count origin/master..HEAD)" = 0 ] || { say "SKIP: there are local commits not pushed"; return 1; }
    if ! timeout 400 "$PY" -W ignore code/alarms3.py >>"$LOG" 2>&1; then
        say "FAILED: alarms3.py, changes dropped"; restore; return 1
    fi
    if ! timeout 120 "$PY" -W ignore code/guess_iran.py >>"$LOG" 2>&1; then
        say "FAILED: guess_iran.py, changes dropped"; restore; return 1
    fi
    if git diff --quiet -- "${FILES[@]}"; then say "no new alarms"; return 0; fi
    local stat; stat=$(git diff --shortstat -- "${FILES[@]}")
    git commit -q -m "10min update" -- "${FILES[@]}" || { say "FAILED: commit"; restore; return 1; }
    if timeout 120 git push -q >>"$LOG" 2>&1; then say "pushed:$stat"; return 0; fi
    # someone pushed meanwhile, or no network: drop our commit, the next try gets the alarms again
    git reset -q --soft HEAD~1 && restore
    say "push failed, commit dropped"; return 2
}

mkdir -p "$(dirname "$LOG")"
if [ "$1" = stop ]; then
    pid=$(cat "$PIDFILE" 2>/dev/null)
    if [ -n "$pid" ] && grep -qa update_alarms10min "/proc/$pid/cmdline" 2>/dev/null; then
        touch "$PIDFILE.stop"; echo "will stop within a few seconds, or after the round in progress"
    else echo "not running"; fi
    exit
fi
cd "$REPO" || exit 1
exec 9>"$PIDFILE.lock"
flock -n 9 || { echo "already running"; exit 1; }
echo $$ >"$PIDFILE"; rm -f "$PIDFILE.stop"
trap 'rm -f "$PIDFILE" "$PIDFILE.stop"' EXIT
while true; do
    start=$SECONDS
    one_round; rc=$?
    [ $rc = 2 ] && { one_round; rc=$?; }
    [ "$1" = once ] && exit $rc
    while [ $((SECONDS - start)) -lt $EVERY ]; do
        [ -e "$PIDFILE.stop" ] && { say "stopped"; exit 0; }
        sleep 5 9>&-
    done
done
