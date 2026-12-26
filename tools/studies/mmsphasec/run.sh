set -eu
cd "$(dirname "$0")/.."
export MODE=fast ROOM=1 TAIL=256 GUARD=1 INFO=C HIGHSP=1 FAULT=DW VARIANT=fast SCAN=0 FRAG=0
export ARM=bridge BRIDGETICK=1
export ADVANCE=1
profile=irq
unset PAIR RCV
mkdir -p "$SAFE/$1"
for v in ${TARGETS:-cp rc}; do
 (export N=$1$v
 (sed '/^python3 -B run.py/,$d;s|^cd .*dirname.*|:|;s|../../widebin/|../../mmscompareirq/build/|' mmslatency/test.sh | bash -s "$v" "$profile")
 cd "integrate-$N-$v-single-fit/$v"
 python3 ../../mmsirqstack/room.py
 python3 ../../mmscompareirq/client.py "$v"
 python3 ../../mmsirqfit/fit.py "$v"
 if [ "$v" = rc ];then python3 ../../mmsirqresident/resident.py;fi
 python3 ../../mmsirqjump/jump.py "$v"
 python3 ../../mmsirqjump/actual.py
 if [ "$v" = rc ];then ln -sfn ../../mmsirqdirect/build/rcplus rcplus; python3 ../../mmsirqentry/entry.py;fi
 if [ "$v" = rc ] && [ -z "${BADREQ:-}${PADDED:-}" ];then python3 ../../mmsirqentry/guard.py;fi
 if [ "$v" = rc ];then python3 ../../mmsirqswitch/switch.py;fi
 python3 ../../mmsirqgap/apply.py "$v"
 if [ "$v" = rc ];then python3 ../../mmsirqready/ready.py;fi
 if [ "$v" = rc ];then python3 ../../mmsirqonce/once.py;fi
 if [ "$v" = rc ];then python3 ../../mmsirqdirect/direct.py;fi
 python3 ../../mmsphaseb/build.py
 if [ "${ORIGINAL:-0}" != 1 ];then python3 ../../mmsphasec/correct.py;fi
 python3 ../../mmsphasec/prepare.py
 ln -sfn "../../mmsphasec/build/${v}plus" "${v}plus"
 python3 -B run.py "${v}63" study) >"$SAFE/$1/$v" 2>&1 &
done
wait
for v in ${TARGETS:-cp rc}; do grep "PASS ABI" "$SAFE/$1/$v"; test "$(grep -c "QC PASS" "$SAFE/$1/$v")" = 6; grep "PRES OK" "$SAFE/$1/$v"; done
