#!/bin/sh
set -eu
cd "$(dirname "$0")"
key=${1-800}
case "$key" in
  160|180|250.25|320|360|720|800|1200|1440) ;;
  *) echo 'Choose 160, 180, 250.25, 320, 360, 720, 800, 1200 or 1440 KiB.' >&2; exit 2 ;;
esac
unset CFLAGS CPPFLAGS LDFLAGS MAKEFLAGS CPMSIM_ROM_START CPMSIM_STACK_TRACE
sim="$PWD/runtime/cpmsim/cpmsim"
if [ ! -x "$sim" ]; then
  mkdir -p runtime/cpmsim/stage
  (cd runtime/cpmsim/srcsim && make -j4 CC=cc INFOPANEL=NO WANT_SDL=NO MODE=RELEASE DEBUG= ROM_QUALIFY=NO SIM=../stage/cpmsim all)
  if [ "$(uname)" = Darwin ]; then codesign --force --sign - runtime/cpmsim/stage/cpmsim; fi
  mv runtime/cpmsim/stage/cpmsim "$sim"
fi
python3 - "$key" <<'PY'
from pathlib import Path
import hashlib, json, os, sys, tempfile
src = Path('disks')/sys.argv[1]
work = Path('state')/sys.argv[1]
work.mkdir(exist_ok=True, parents=True)
dst = work/'disks'
if not dst.exists():
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        new = Path(tmp)/'disks'
        new.mkdir()
        for row in json.loads((src/'inventory.json').read_text())['disks']:
            name = 'drive'+row['area'][0].lower()+'.dsk'
            data = (src/name).read_bytes()
            if hashlib.sha256(data).hexdigest()!=row['sha256']:
                sys.exit('Factory image failed verification: '+name)
            (new/name).write_bytes(data)
        for drive in 'bcdefghijklmnop':
            path = new/f'drive{drive}.dsk'
            if not path.exists():
                path.write_bytes(b'\xe5'*(327680 if drive=='o' else 368640))
        new.rename(dst)
for drive in 'abcdefghijklmnop':
    name = f'drive{drive}.dsk'
    path = dst/name
    expected = (src/name).stat().st_size if (src/name).exists() else (327680 if drive=='o' else 368640)
    if path.is_symlink() or not path.is_file() or path.stat().st_size!=expected:
        sys.exit('Check the working disk before restarting: '+str(path))
PY
cd "state/$key"
echo "BetterCP/M Banked 1.0.3 RC2 | $key KiB | Press Return to boot or R for recovery."
exec "$sim" -z -m 00 -d disks
