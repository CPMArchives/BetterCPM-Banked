#!/bin/bash
set -eu
here=$(cd "$(dirname "$0")" && pwd)
auto="$here/../2026-12-26-ecp-auto"
python3 "$auto/stage.py" "$@"
python3 "$here/integrate.py"
for t in cpmsim romwbw;do
  python3 build.py "$t" 63 >"$t.build" 2>&1
done
python3 "$auto/guest.py" "$1" "$3" >guest.log 2>&1
python3 "$here/fault.py"
