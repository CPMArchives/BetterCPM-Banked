#!/bin/bash
set -eu
: "${ECP_PLATFORM:?Set ECP_PLATFORM as in the hybrid study}"
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONPATH
here=$(cd "$(dirname "$0")" && pwd)
base=$(cd "$1" && pwd)
native=$(cd "$2" && pwd)
prior=$(cd "$3" && pwd)
work=$(mktemp -d)
echo "$work"
cd "$work"
for n in 3 4;do
  mkdir "$n" "control$n"
  (
    cd "$n"
    bash "$here/build.sh" "$base" "$native" "$n"
    python3 media.py cpmsim 63 >cp.log 2>&1
    (
      cd "../control$n"
      ln -s "$prior/$n/source" .
      ln -s "$prior/$n/cpmsim-63-build" .
      cp ../"$n"/*.com ../"$n"/*.mac ../"$n"/shell.rsx ../"$n"/media.py .
      python3 "$here/control.py"
      python3 controlrun.py cpmsim 63 >cp.log 2>&1
    )
    python3 media.py romwbw 63 >rc.log 2>&1
  ) &
  if [ "$n" = 3 ];then a=$!;else b=$!;fi
done
wait "$a"
wait "$b"
python3 "$here/check.py" "$base" >results.txt
