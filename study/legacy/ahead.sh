set -eu
pids=""
for plat in cpmsim romwbw; do
  python3 -Bu run.py "$plat" mms trial ahead >"$plat-ahead.log" 2>&1 &
  pids="$pids $!"
done
rc=0
for pid in $pids; do wait "$pid" || rc=1; done
exit "$rc"
