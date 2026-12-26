set -eu
cd "$(dirname "$0")/.."
export MODE=fast ROOM=1 TAIL=256 GUARD=1 INFO=C HIGHSP=1 FAULT=DW VARIANT=fast SCAN=0 FRAG=0
export ARM=bridge; profile=off; unset BRIDGETICK; if [ "$ARM" = bridge ];then profile=irq; export BRIDGETICK=1;fi
mkdir -p "$SAFE/$1"
for v in cp rc; do
 (export N=$1$v
 (unset PAIR; sed '/^python3 -B run.py/,$d;s|^cd .*dirname.*|:|;s|../../widebin/|../../mmscompareirq/build/|' mmslatency/test.sh | bash -s "$v" "$profile")
 cd "integrate-$N-$v-single-fit/$v"
 python3 ../../mmsirqstack/room.py
 python3 ../../mmscompareirq/client.py "$v"
 if [ -z "${FULLTABLE:-}" ];then python3 ../../mmscompactirq/compact.py "$v";fi
 if [ "$v" = rc ] && [ -n "${RCV:-}${PAIR:-}${EARLY:-}" ];then ln -sfn ../../mmscompactirq/build/rcplus rcplus;fi
 python3 -B run.py "${v}63" study) >"$SAFE/$1/$v" 2>&1 &
done
wait
