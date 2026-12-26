set -eu
python3 probe.py
(cd runtime/cpmsim/srcsim && make -B -j4 CC=cc INFOPANEL=NO WANT_SDL=NO MODE=RELEASE DEBUG= ROM_QUALIFY=NO SIM=../stage/cpmsim all)
cp runtime/cpmsim/stage/cpmsim cpplus
unset FORCE_ENTRY
for loop in exx fixed; do
 mkdir "$loop"
 cp ../mmsfixed/lab/"$loop"/*.{py,mac} "$loop/"
 (
 cd "$loop";ln -s ../cpplus
 echo "  shutil.copyfile(w/'nmi','events')" >> run.py
 python3 -B run.py cp63 study >normal.txt 2>&1
 mv events normal
 if FORCE_ENTRY=1 python3 -B run.py cp63 study >forced.txt 2>&1;then exit 1;fi
 mv events forced
 python3 - <<'PY'
from pathlib import Path
p=Path('suite.mac')
p.write_text("""        LD A,040H
        OUT (23),A
        LD (0B000H),A
"""+p.read_text())
PY
 if python3 -B run.py cp63 study >protected.txt 2>&1;then exit 1;fi
 mv events protected
 cat normal forced protected
 )
done
python3 report.py > RESULTS.md
