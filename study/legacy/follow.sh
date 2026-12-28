set -eu
pids=""
for plat in cpmsim romwbw; do
 for k in 62 mms; do
  python3 -Bu run.py "$plat" "$k" trial next >"$plat-$k-next.log" 2>&1 &
  pids="$pids $!"
 done
done
rc=0
for pid in $pids; do wait "$pid" || rc=1; done
exit "$rc"
