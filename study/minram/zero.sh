. ./env
mkdir -p zero/logs
cd zero
ln -sf ../{bin,rom,rc.ide,rc-MMS.ide} .
for k in cbank12 clow c1 r1 rlow rbad;do
 (export FIX=1 CMDS=zero,stub,detect; if [[ $k = ?1 ]];then export CMDS=zero,release,detect,stat\ mem;fi; python3 ../repo/study/minram/run.py "$k" >logs/$k.txt 2>&1) &
done
python3 ../repo/study/minram/memory.py >model.txt 2>&1
wait
