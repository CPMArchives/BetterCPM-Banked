set -eu
mkdir -p "$LOGS"
for fault in DR ER BR EW BW; do
 for v in cp rc;do
  (N="$1$fault$v" GUARD=1 QUICK=1 FAULT="$fault" INFO=C TAIL=0 VARIANT=fast SCAN=0 FRAG=0 bash mmspreserve/test.sh "$v" irq >"$LOGS/$fault$v" 2>&1 || tail "$LOGS/$fault$v") &
 done
done
wait
