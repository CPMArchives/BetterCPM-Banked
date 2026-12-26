set -eu
export INFO=C TAIL=0 VARIANT=fast SCAN=0 FRAG=0
mkdir -p "$LOGS"
for v in cp rc; do for f in irq off; do
 (N=$1$v$f bash mmspreserve/test.sh "$v" "$f" >"$LOGS/$v$f" 2>&1 || tail "$LOGS/$v$f")&
done; done
wait
