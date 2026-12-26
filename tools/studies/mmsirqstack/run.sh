set -eu
cd "$(dirname "$0")/.."
export MODE=fast TAIL=256 GUARD=1 INFO=C HIGHSP=1 FAULT=DW VARIANT=fast SCAN=0 FRAG=0
prefix=$1
export FRAME=$2
mkdir -p "$SAFE/$prefix"
for v in cp rc;do
 for f in ${PROFILES:-irq};do
 (export N=$prefix$v$f
 sed '/^python3 -B run.py/,$d;s|^cd .*dirname.*|:|;s|../../widebin/|../../mmsirqstack/build/|' mmslatency/test.sh | bash -s "$v" "$f"
 cd "integrate-$N-$v-single-fit/$v"
 python3 ../../mmsirqstack/guest.py
 python3 -B run.py "${v}63" study) >"$SAFE/$prefix/$v$f" 2>&1 &
done;done
wait
