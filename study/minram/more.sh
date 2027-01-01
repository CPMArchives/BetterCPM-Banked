set -e
. ./env
root=$PWD
for d in control bounded;do
 mkdir -p $d/logs
 (cd $d; ln -sf ../{bin,rom,rc.ide,rc-MMS.ide} .
 if [ "$d" = bounded ];then export FIX=1; keys="c1 c2 c3 cfull r1 r2 r3 rfull";export CMDS=exhaust,frag,fallback,mmsfree,big
 else keys="cfull rfull cplain rplain clow rlow cbank12"; export CMDS=exhaust,mmsfree,fallback;fi
 for k in $keys;do
 (if [[ "$k" != *full && "$d" = control ]];then export CMDS=fallback;fi;python3 "$root/repo/study/minram/run.py" "$k" >logs/$k.txt 2>&1) &
 if [[ $(jobs -pr|wc -l) -ge 4 ]];then wait -n;fi
 done;wait)
done
