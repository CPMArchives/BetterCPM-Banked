#!/bin/bash
set -eu
for p in cpmsim romwbw; do
 for k in 62 63 '63 plain'; do
   python3 -B build.py "$p" $k > "$p$k.log" 2>&1 || { tail -8 "$p$k.log"; exit 1; }
 done
done
