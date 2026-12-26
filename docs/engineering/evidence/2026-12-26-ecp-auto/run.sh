#!/bin/bash
set -eu
: "${ECP_PLATFORM:?Set ECP_PLATFORM as in the hybrid study}"
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONPATH
here=$(cd "$(dirname "$0")" && pwd)
base=$(cd "$1" && pwd)
native=$(cd "$2" && pwd)
work=$(mktemp -d)
echo "$work"
cd "$work"
for depth in 3 4;do
  mkdir "$depth"
  (
    cd "$depth"
    bash "$here/build.sh" "$base" "$native" "$depth"
    python3 "$here/guest.py" "$base" "$depth" >guest.log 2>&1
    python3 run.py cpmsim 63 >cp.log 2>&1
    python3 run.py romwbw 63 >rc.log 2>&1
  ) &
  if [ "$depth" = 3 ];then a=$!;else b=$!;fi
done
wait "$a"
wait "$b"
python3 "$here/check.py" "$base" >results.txt
