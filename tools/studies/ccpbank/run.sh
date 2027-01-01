#!/bin/bash
set -eu
mkdir -p "$3"
pids=()
for m in cp cl cm rp rl rm; do
    PYTHONPATH=tools python3 -B tools/studies/ccpbank/${4:-probe}.py "$m" "$1" "$2" "$3" >"$3/$m.log" 2>&1 &
    pids+=("$!")
done
status=0
for pid in "${pids[@]}"; do wait "$pid" || status=1; done
exit "$status"
