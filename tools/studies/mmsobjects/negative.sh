# Run only on disposable images in a fresh sibling tree. Intentionally
# admit one overlapping extent. The guest must catch this at check D.
set -eu
cp ../mmsspace/{setup.sh,compact.py} .
unset SLOW_DMA MMS_ALIAS
for v in cp rc;do
 bash setup.sh "$v"
 (
 cd "$v"
 python3 ../expand.py "$v"
 python3 - <<'PY'
from pathlib import Path
p=Path('core.mac')
s=p.read_text()
assert s.count('JR NC,FAIL')==1
p.write_text(s.replace('JR NC,FAIL','NOP\n        NOP'))
PY
 if python3 -B run.py "${v}63" alias >negative.txt 2>&1;then exit 1;fi
 python3 - "$v" <<'PY'
from pathlib import Path
import sys
v=sys.argv[1]
s=Path('boot-alias-'+v+'63.log').read_bytes()
assert s.count(b'MMS PASS')==1 and b'MMS FAILD' in s and b'mmspages' not in s.lower()
print(v,'detected disabled collision guard at D, before the page alias probe')
PY
 )
done
