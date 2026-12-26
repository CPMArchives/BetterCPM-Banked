set -eu
cd "$(dirname "$0")"
mkdir -p build
cp ../mmscompareirq/build/ch375.h build/
python3 - <<'PY'
from pathlib import Path as P
s=P('../mmscompareirq/build/rc.sh').read_text()
key="f = root/'rc2014.c'\ns = f.read_text()"
assert s.count(key)==1
s=s.replace(key,key+'''
needle='Z80INT(&cpu_z80, 0x78);'
assert s.count(needle)==1
s=s.replace(needle, 'Z80INT(&cpu_z80, (cpu_z80.I==0xb0 && active && (getenv("RCV") || (getenv("PAIR") && (count&1)))) ? 0xff : 0x78);')
''')
s=s.replace('dt>=40000+period*count','dt>=(getenv("EARLY") ? 50 : 40000)+period*count')
P('build/rc.sh').write_text(s)
PY
bash build/rc.sh "$KIT" "$PWD/build/rcplus"
