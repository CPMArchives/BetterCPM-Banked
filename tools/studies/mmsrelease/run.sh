set -eu
mkdir -p "$LOGS"
for v in cp rc; do
 for mode in explicit null implicit; do
  (N=free$v$mode bash mmsrelease/test.sh "$v" "$mode" >"$LOGS/$v$mode" 2>&1 || tail "$LOGS/$v$mode")&
 done
done
wait
