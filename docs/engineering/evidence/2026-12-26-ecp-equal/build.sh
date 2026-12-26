#!/bin/bash
set -eu
here=$(cd "$(dirname "$0")" && pwd)
auto="$here/../2026-12-26-ecp-auto"
media="$here/../2026-12-26-ecp-media"
python3 "$auto/stage.py" "$1" "$2" "$3"
python3 "$media/integrate.py"
python3 "$here/prepare.py"
for t in cpmsim romwbw;do
  python3 build.py "$t" 63 >"$t.build" 2>&1
done
python3 "$auto/guest.py" "$1" "$3" >guest.log 2>&1
