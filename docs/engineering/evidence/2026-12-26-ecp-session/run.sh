#!/bin/bash
set -eu
export PYTHONDONTWRITEBYTECODE=1
here=$(cd "$(dirname "$0")" && pwd)
base=$(cd "$1" && pwd)
session=$(cd "$2" && pwd)
work=$(mktemp -d)
echo "$work"
cd "$work"
pids=""
for n in 3 4; do
  for variant in final control; do
    mkdir "$variant$n"
    (
      cd "$variant$n"
      python3 "$here/prepare.py" "$base" "$session" "$n"
      python3 "$here/interrupt.py"
      if [ "$variant" = final ]; then
        python3 "$here/bind.py"
      else
        python3 "$here/counterexample.py"
      fi
    ) >"$variant$n/build.log" 2>&1
    for target in cpmsim romwbw; do
      (cd "$variant$n" && python3 run.py "$target" 63 >"$target.log" 2>&1) &
      pids="$pids $!"
    done
  done
done
failed=0
for pid in $pids; do wait "$pid" || failed=1; done
test "$failed" = 0
for n in 3 4; do
  (
    cd "final$n"
    python3 "$here/high.py"
    for target in cpmsim romwbw; do
      python3 highrun.py "$target" 63 >"$target.highlog" 2>&1
    done
  ) &
  if [ "$n" = 3 ]; then extra3=$!; else extra4=$!; fi
done
wait "$extra3"
wait "$extra4"
python3 "$here/check.py" >results.txt
