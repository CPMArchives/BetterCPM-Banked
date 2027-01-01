# Fresh lab only. See README for inputs.
set -eu
. ./env
mkdir logs fixed
mkdir fixed/logs
(cd fixed; ln -s ../{bin,rom,rc.ide,rc-MMS.ide} .)
lab=$PWD/repo/study/minram
python3 "$lab/regress.py" >baseline-results
for k in cplain clow cbad cbank12 cbank13 cbank14 cbank15 cfull rplain rlow rbad rfull;do
 python3 "$lab/run.py" "$k" >logs/$k.txt
done
for k in c1 c2 c3 c4 cfull r1 r2 r3 r4 rfull;do
 (cd fixed; FIX=1 python3 "$lab/run.py" "$k" >logs/$k.txt)
done
bash "$lab/more.sh"
bash "$lab/zero.sh"
(cd zero; python3 "$lab/negative.py")
python3 "$lab/relink.py"
(cd repair; CP=$PWD PYTHONPATH=$PWD/tools python3 "$lab/regress.py" >results)
python3 "$lab/verify.py"
