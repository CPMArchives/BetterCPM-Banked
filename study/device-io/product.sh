set -eu
pids=""
mkdir -p "runs/$1"
for k in mms 62;do
 for m in irq noirq sio;do
  python3 -Bu product.py romwbw "$k" "$m" "$1" >"runs/$1/romwbw-$k-$m.txt" 2>&1 &
  pids="$pids $!"
 done
done
rc=0
wrapper=""
if [ "${PRIVATE_DRIVER_AUX:-0}" = 1 ]; then wrapper=private_aux.py; fi
for k in mms 62;do python3 -Bu $wrapper product.py cpmsim "$k" port "$1" >"runs/$1/cpmsim-$k-port.txt" 2>&1 || rc=1;done
for p in $pids;do wait "$p" || rc=1;done
test "$rc" = 0
python3 -B verify.py "runs/$1" "${2:-../coexistence/evidence}"
