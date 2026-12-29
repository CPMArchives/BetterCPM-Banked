set -eu
tag=${1:?Choose a fresh run tag}
mkdir -p "runs/$tag"
pids=""
for k in mms 62; do
 for mode in core recovery pending clock timer absent; do
  python3 -Bu run.py romwbw "$k" "$mode" "$tag" >"runs/$tag/romwbw-$k-$mode.txt" 2>&1 &
  pids="$pids $!"
 done
done
rc=0
for k in mms 62;do
 for mode in core recovery pending clock; do
  wrapper=""
  if [ "${PRIVATE_DRIVER_AUX:-0}" = 1 ] && [ "$mode" = pending ]; then wrapper=../device-io/private_aux.py; fi
  python3 -Bu $wrapper run.py cpmsim "$k" "$mode" "$tag" >"runs/$tag/cpmsim-$k-$mode.txt" 2>&1 || rc=1
 done
done
for pid in $pids;do wait "$pid" || rc=1;done
test "$rc" = 0
python3 -B compare.py "$tag"
python3 -B verify.py "runs/$tag"
