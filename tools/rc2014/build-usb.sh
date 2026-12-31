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
case "${3:-}" in
--sio-panel|--driver-faults|--driver-timing)
    (cd "$work" && python3 "$here/../../study/device-io/panel.py") ;;
esac
if [ "${3:-}" = "--driver-faults" ] || [ "${3:-}" = "--driver-timing" ]; then
    (cd "$work" && python3 "$here/../../study/device-io/fault.py")
fi
if [ "${3:-}" = "--driver-timing" ]; then
    (cd "$work" && patch -s acia.c < "$here/../../study/device-io/prompt-gate.diff")
fi
cp "$here/ch375.h" "$work/"
python3 - "$work" <<'PY'
from pathlib import Path
import sys
root = Path(sys.argv[1])
f = root/'ps2event_noui.c'
f.write_text(f.read_text().replace('#include <SDL2/SDL.h>', ''))
# Stock EmulatorKit always identifies SDSC as a 59 MiB card. Encode
# the actual backing length for integral 256 KiB units up to 1 GiB.
f = root/'sdcard.c'
s = '#include <sys/stat.h>\n' + f.read_text()
s = s.replace('memcpy(c->sd_out,sd_csd, 17);', '''{
            struct stat st;
            memcpy(c->sd_out, sd_csd, 17);
            if (fstat(c->sd_fd, &st) == 0 && st.st_size > 0 &&
                st.st_size <= 1073741824 && st.st_size % 262144 == 0) {
                unsigned size = st.st_size / 262144 - 1;
                uint8_t *csd = c->sd_out + 1;
                csd[6] = (csd[6] & 0xfc) | (size >> 10);
                csd[7] = size >> 2;
                csd[8] = (csd[8] & 0x3f) | ((size & 3) << 6);
                csd[9] |= 3;
                csd[10] |= 0x80;
            }
        }''')
f.write_text(s)
f = root/'rc2014.c'
s = f.read_text()
# Preserve Ctrl-J as a distinct key for CCP history. A physical Enter
# already arrives as CR in raw mode. Keep all other input unchanged.
conversion = "\tif (c == 0x0A)\n\t\tc = '\\r';\n"
if s.count(conversion)!=1:
    raise SystemExit('Review next_char input mapping')
s = s.replace(conversion, '')
raw = 'term.c_lflag &= ~(ICANON | ECHO);'
if s.count(raw)!=1:
    raise SystemExit('Review host terminal setup')
s = s.replace(raw, raw+'\n\t\tterm.c_iflag &= ~(ICRNL | INLCR | IGNCR);')
tty = root/'ttycon.c'
text = tty.read_text()
if text.count(conversion)!=1:
    raise SystemExit('Review serial tty input mapping')
tty.write_text(text.replace(conversion,''))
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
