#!/bin/bash
# Pass the completed base directory from the hybrid study.
set -eu
: "${ECP_PLATFORM:?Set the emulator fixture directory}"
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONPATH
base=$(cd "$1" && pwd)
here=$(cd "$(dirname "$0")" && pwd)
work=$(mktemp -d)
echo "$work"
cd "$work"
platforms=("${@:2}")
if [ "${#platforms[@]}" -eq 0 ]; then platforms=(cpmsim romwbw); fi
jobs_list=""
for n in 3 4; do
  (
    for variant in "$n" "final$n"; do
      mkdir "$variant"
      (
        cd "$variant"
        python3 "$here/stage.py" "$base" "$n" >build.log 2>&1
        python3 "$here/testcase.py" "$base" "$n"
        if [ "$variant" = "$n" ]; then
          cp "$here/boundary.py" .
          for platform in "${platforms[@]}"; do
            python3 boundary.py "$platform" 63 >"$platform.control" 2>&1
          done
        else
          python3 "$here/park.py" >>build.log 2>&1
          for platform in "${platforms[@]}"; do
            python3 run.py "$platform" 63 >"$platform.log" 2>&1
          done
        fi
      )
    done
  ) &
  jobs_list="$jobs_list $!"
done
for pid in $jobs_list; do wait "$pid"; done
python3 "$here/verify.py" "${platforms[@]}" >results.txt
