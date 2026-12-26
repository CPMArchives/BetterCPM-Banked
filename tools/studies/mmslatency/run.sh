set -eu
export INFO=C TAIL=${TAIL:-128} GUARD=1 HIGHSP=1 FAULT=DW VARIANT=fast SCAN=0 FRAG=0
mkdir -p "$LOGS"
for v in cp rc; do for f in irq off; do
 (N=$1$v$f bash mmslatency/test.sh "$v" "$f" >"$LOGS/$v$f" 2>&1 || tail "$LOGS/$v$f")&
done; done
wait
