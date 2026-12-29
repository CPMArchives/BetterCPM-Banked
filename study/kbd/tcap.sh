set -e
mkdir -p term
python3 -B -c 'import sys,pathlib; sys.path.insert(0,"../../tools"); import build_banked_tcap as t; t.prepare(pathlib.Path("term/source").resolve())'
sed "s@ROOT=W.parents\[1\]@ROOT=W/'source'@" build.py > term/build.py
cp link.py term/
ln -s ../inputs term/inputs
for p in cpmsim romwbw; do BCPM_SHELLS=1 python3 -B term/build.py $p 63 >term/$p.log 2>&1; done
wait
