set -eu
stage=$(mktemp -d /tmp/rsxguard.XXXXXX)
trap 'rm -rf "$stage"' EXIT
export PYTHONPATH="$PWD/../../tools"
pids=""
platforms="cpmsim romwbw"
if [ "${1:-}" = aux ]; then platforms=cpmsim; fi
for p in $platforms; do
 for k in 62 63; do
  (
    out="$PWD/runs/${1:-protected}/$p-$k"
    mkdir -p "$out"
    tools="$PWD/../../tools"
    if [ "$k" = 63 ]; then
        name=linear
        if [ "$p" = romwbw ];then name=rc2014;fi
        tools=$(python3 -B -c 'from pathlib import Path; import sys,build_banked_tpa as t; print(t.stage(Path(sys.argv[1]),sys.argv[2],mms=True))' "$stage" "$name")
    fi
    unset PYTHONPATH
    python3 -B link.py "$tools" "$PWD/../drivers/inputs" "$out"
  ) >"final-$p-$k.log" 2>&1 &
  pids="$pids $!"
 done
done
rc=0; for pid in $pids; do wait "$pid" || rc=1; done; exit "$rc"
