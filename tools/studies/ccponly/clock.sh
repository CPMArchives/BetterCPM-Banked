#!/bin/bash
# R contains stock, profile, life, out and opt trees. SIM is instrumented cpmsim.
set -eu
export PYTHONPATH=tools
mkdir -p "$R/clock"
for m in cp cl cm; do
  for k in stock profile life move opt; do
    disk=$k
    if [ "$k" = move ]; then disk=out; fi
    python3 -B tools/studies/ccponly/keycheck.py "$m" "$R/$disk" "$LAB" "$R/clock/$m-$k.json" "$k" "$SIM" > "$R/clock/$m-$k.log"
  done
done
