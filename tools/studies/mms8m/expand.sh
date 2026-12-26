set -eu
cp -R "$LAB"/BetterCPM-Banked-1.1-cpmsim/runtime .
cp "$REPO"/tools/rc2014/{build-usb.sh,ch375.h} .
python3 - <<'PY'
from pathlib import Path
f=Path('build-usb.sh')
s=f.read_text().replace("start = s.index('void io_write", """s=s.replace('ramrom[2048 * 1024]', 'ramrom[12288 * 1024]').replace('bankreg[addr & 3] = val & 0x3F;', 'bankreg[addr & 3] = val;')
start = s.index('void io_write""")
s=s.replace("'''if (ch.fd >= 0 && (addr & 0xfe) == 0x3e) {\n        if (addr & 1) ch_command", """'''if (bank512 && (addr & 0xfe) == 118) {
        bankreg[0] = 256 + val + ((addr & 1) && !getenv("MMS_ALIAS") ? 256 : 0);
        return;
    }
    if (ch.fd >= 0 && (addr & 0xfe) == 0x3e) {
        if (addr & 1) ch_command""")
assert '256 + val' in s
f.write_text(s)
d=Path('runtime/cpmsim/srcsim')
f=d/'simmem.h'
f.write_text(f.read_text().replace('MAXSEG 16','MAXSEG 512'))
f=d/'simio.c'
s=f.read_text().replace('static void mmui_out(BYTE data),','static void upper_out(BYTE data) { selbnk=256+(getenv("MMS_ALIAS") ? data & 127 : data); }\nstatic void mmui_out(BYTE data),')
s=s.replace('[ 23] = mmup_out,','[ 23] = mmup_out,\n        [ 24] = upper_out,')
s=s.replace('i < data; i++) {\n\t\tif ((memory[i]', 'i < MAXSEG; i++) {\n\t\tif ((memory[i]')
assert 'i < MAXSEG; i++) {\n\t\tif ((memory[i]' in s
f.write_text(s.replace('maxbnk = data;', 'maxbnk = 255;'))
PY
sh build-usb.sh "$KIT" "$PWD/rcplus"
cd runtime/cpmsim/srcsim
mkdir -p ../stage
make -B -j4 CC=cc INFOPANEL=NO WANT_SDL=NO MODE=RELEASE DEBUG= ROM_QUALIFY=NO SIM=../stage/cpmsim all
cp ../stage/cpmsim ../../../cpplus
