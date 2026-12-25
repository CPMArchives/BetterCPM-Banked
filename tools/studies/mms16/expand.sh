set -eu
# Start in an empty scratch directory with the study files.
cp -R "$LAB"/BetterCPM-Banked-1.1-cpmsim/runtime .
cp "$REPO"/tools/rc2014/{build-usb.sh,ch375.h} .
python3 - <<'PY'
from pathlib import Path
f=Path('build-usb.sh')
s=f.read_text().replace("start = s.index('void io_write", """s=s.replace('ramrom[2048 * 1024]', 'ramrom[4096 * 1024]').replace('bankreg[addr & 3] = val & 0x3F;', 'bankreg[addr & 3] = (getenv(\"MMS_LIMIT\") && val >= 160) ? (abort(), 0) : val;')
start = s.index('void io_write""")
f.write_text(s)
d=Path('runtime/cpmsim/srcsim')
f=d/'simmem.h'
f.write_text(f.read_text().replace('MAXSEG 16','MAXSEG 160'))
f=d/'simio.c'
f.write_text(f.read_text().replace('if (data > MAXSEG)', 'data = getenv("MMS_LIMIT") ? 56 : 160;\n if (data > MAXSEG)'))
PY
sh build-usb.sh "$KIT" "$PWD/rcplus"
cd runtime/cpmsim/srcsim
mkdir -p ../stage
make -B -j4 CC=cc INFOPANEL=NO WANT_SDL=NO MODE=RELEASE DEBUG= ROM_QUALIFY=NO SIM=../stage/cpmsim all
cp ../stage/cpmsim ../../../cpplus
