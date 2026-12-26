set -eu
cd "$(dirname "$0")/.."
export MODE=fast ROOM=1 FRAME=4 TAIL=256 GUARD=1 INFO=C HIGHSP=1 FAULT=DW QUICK=1
mkdir -p "$SAFE/$1"
for v in cp rc;do
 for k in SPGRID MAPGRID;do
 (export N=$1$k$v
 export "$k=1"
 sed '/^python3 -B run.py/,$d;s|^cd .*dirname.*|:|' mmslatency/test.sh | bash -s "$v" irq
 cd "integrate-$N-$v-single-fit/$v"
 python3 ../../mmsirqstack/guest.py
 python3 -B run.py "${v}63" study) >"$SAFE/$1/$k$v" 2>&1 &
done;done
wait
