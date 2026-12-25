set -eu
mkdir lab
cp ../mmsgateway/{bench.py,cp.mac,dispatch.mac,gate.mac,gen.py,pages.mac,run.py,size.py} lab/
cp ../mmscompare/core.mac ../mmsservices/{suite.py,services.mac} ../mmsreside/{hold.mac,checkclient.mac} lab/
cd lab
ln -s ../cpplus
echo "  shutil.copyfile(w/'sptrace',tag+'.sptrace')" >>run.py
python3 suite.py
for v in byte exx counted fixed; do
 mkdir "$v"
 cp *.py *.mac "$v/"
 (
 cd "$v"
 ln -s ../cpplus
 if [ "$v" = exx ]; then
  cp ../../../mmsexx/{cp.mac,prep.mac} .
  python3 ../../../mmsexx/adapt.py
 elif [ "$v" = counted ]; then
  cp ../../counted/{cp.mac,prep.mac} .
  python3 ../../counted/adapt.py
 elif [ "$v" = fixed ]; then
  cp ../../{cp.mac,prep.mac} .
  python3 ../../adapt.py
 fi
 mkdir timing
 cp *.py *.mac timing/
 (cd timing; ln -s ../cpplus; python3 bench.py
 for i in 1 2 3; do
  python3 -B run.py cp63 study >"$i.txt" 2>&1
  cp boot-study-cp63.trace "$i.trace"
 done)
 python3 - <<'PYTHON'
from pathlib import Path
p=Path("pages.mac")
s=p.read_text()
key="        CALL FREEALL"
assert s.count(key)==1
p.write_text(s.replace(key,Path("../../../mmsexx/pattern.mac").read_text()+key))
PYTHON
 for t in study alias;do python3 -B run.py cp63 "$t" >"$t.txt" 2>&1;done
 )
done
python3 ../report.py
