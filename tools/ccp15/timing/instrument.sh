#!/bin/bash
# Run inside a private, already built RC2014 USB emulator source tree.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
for mode in irq gap load; do
 python3 - "$here/$mode.inc" <<'PY'
from pathlib import Path
import sys
s=Path('rc2014.c').read_text()
p='Z80ExecuteTStates(&cpu_z80, tstates);'
assert s.count(p)==1
if sys.argv[1].endswith('load.inc'):
    s=s.replace('#include "serialdevice.h"','').replace('#include "acia.h"', '#include "acia.c"')
Path('observer.c').write_text(s.replace(p,Path(sys.argv[1]).read_text()))
PY
 cc -O2 -c observer.c -o observer.o
 link=$(make -nB rc2014 | tail -1)
 link=${link/rc2014.o/observer.o}
 if [[ $mode == load ]]; then link=${link/ acia.o / }; fi
 ${link% -o rc2014} -o "$mode"
done
