#!/bin/bash
set -eu
here=$(cd "$(dirname "$0")" && pwd)
python3 "$here/stage.py" "$@"
for t in cpmsim romwbw;do
  python3 build.py "$t" 63 >"$t.build" 2>&1
done
