set -eu
pids=""
for p in cpmsim romwbw; do
 for k in 62 mms; do
  for c in stock trial; do
    python3 -Bu run.py "$p" "$k" "$c" "$@" > "$p-$k-$c-$1.log" 2>&1 &
    pids="$pids $!"
  done
 done
done
rc=0
for pid in $pids; do wait "$pid" || rc=1; done
exit "$rc"
