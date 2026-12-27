set -eu
pids=""
for p in cpmsim romwbw; do
 for k in mms 62; do
  python3 -Bu run.py "$p" "$k" "$1" >"$1-$p-$k.log" 2>&1 &
  pids="$pids $!"
 done
done
rc=0
for pid in $pids; do wait "$pid" || rc=1; done
exit "$rc"
