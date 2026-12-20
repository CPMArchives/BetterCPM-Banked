#!/bin/sh
# Rebuild from clean tracked sources without modifying the EmulatorKit checkout.
set -eu
src=$1
dest=$2
here=$(cd "$(dirname "$0")" && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
git -C "$src" archive b145b9003d94af73f92cca7f73c0ab1c6be6951d > "$work/src.tar"
tar -xf "$work/src.tar" -C "$work"
cp "$here/ch375.h" "$work/"
python3 - "$work" <<'PY'
from pathlib import Path
import sys
root = Path(sys.argv[1])
f = root/'ps2event_noui.c'
f.write_text(f.read_text().replace('#include <SDL2/SDL.h>', ''))
f = root/'rc2014.c'
s = f.read_text()
start = s.index('void io_write(int unused,')
s = s[:start] + '#include "ch375.h"\n' + s[start:]
for name,body in [
    ('void io_write(int unused,', '''if (ch.fd >= 0 && (addr & 0xfe) == 0x3e) {
        if (addr & 1) ch_command(val);
        else ch_data(val);
        return;
    }'''),
    ('uint8_t io_read(int unused,', '''if (ch.fd >= 0 && (addr & 0xfe) == 0x3e) {
        if (addr & 1) return 0;
        return ch.pos < ch.length ? ch.reply[ch.pos++] : 0xff;
    }'''),
    ('int main(int argc,','ch_open();')]:
    pos = s.index('{', s.index(name))+1
    s = s[:pos]+'\n    '+body+s[pos:]
f.write_text(s)
PY
make -C "$work" -j4 rc2014 CFLAGS="-O2 -DSOL_TCP=IPPROTO_TCP -I$work/lib765/include"
install -m 755 "$work/rc2014" "$dest"
