set -eu
export TAIL=${TAIL:-128} INFO=C GUARD=1 FAULT=DW QUICK=1 HIGHSP=1
for v in rc cp;do
 (N=$1$v bash mmslatency/test.sh $v irq >$SAFE/$1$v 2>&1 || tail -12 $SAFE/$1$v)&
done
wait
