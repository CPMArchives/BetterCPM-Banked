set -eu
cd "$(dirname "$0")/.."
export MODE=fast ROOM=1 TAIL=256 GUARD=1 INFO=C HIGHSP=1 FAULT=DW VARIANT=fast SCAN=0 FRAG=0
mkdir -p "$SAFE/$1"
for v in cp rc; do for f in irq off;do
 (export N=$1$v$f
 sed '/^python3 -B run.py/,$d;s|^cd .*dirname.*|:|' mmslatency/test.sh | bash -s "$v" "$f"
 cd "integrate-$N-$v-single-fit/$v"
 python3 ../../mmsirqstack/room.py
 python3 -B run.py "${v}63" study) >"$SAFE/$1/$v$f" 2>&1 &
done;done
wait
