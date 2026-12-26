#!/bin/bash
set -eu
: "${ECP_PLATFORM:?Set ECP_PLATFORM as in the hybrid study}"
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONPATH
here=$(cd "$(dirname "$0")" && pwd)
base=$(cd "$1" && pwd)
native=$(cd "$2" && pwd)
prior=$(cd "$3" && pwd)
dri=$(cd "$(dirname "$4")" && pwd)/$(basename "$4")
work=$(mktemp -d)
echo "$work"
cd "$work"
for n in 3 4; do
  mkdir "$n" "control$n"
  (
    cd "$n"
    bash "$here/build.sh" "$base" "$native" "$n"
    python3 "$here/queue.py" "$dri"
    python3 "$here/probes.py"
    (
      cd "../control$n"
      ln -s "$prior/$n/source" .
      ln -s "$prior/$n/cpmsim-63-build" .
      cp ../"$n"/*.com ../"$n"/*.mac ../"$n"/shell.rsx ../"$n"/testqueue.py .
      python3 "$here/control.py"
      python3 old.py cpmsim 63 >cp.log 2>&1
      python3 "$here/probes.py" control
      python3 runops.py cpmsim 63 >ops.log 2>&1
    )
    python3 testqueue.py cpmsim 63 >cp.log 2>&1
    python3 runops.py cpmsim 63 >ops.log 2>&1
    mv cpmsim63.txt queue.txt
    python3 run.py cpmsim 63 >auto.log 2>&1
    mv cpmsim63.txt auto.txt
    python3 "$here/../2026-12-26-ecp-media/fault.py"
    python3 media.py cpmsim 63 >fault.log 2>&1
    mv cpmsim63.txt fault.txt
    mv queue.txt cpmsim63.txt
    python3 testqueue.py romwbw 63 >rc.log 2>&1
    python3 runops.py romwbw 63 >rcops.log 2>&1
  ) &
  if [ "$n" = 3 ];then a=$!;else b=$!;fi
done
wait "$a"
wait "$b"
python3 "$here/check.py" "$base" >results.txt
