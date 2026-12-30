#!/bin/bash
# Run after recovery.sh has staged the matched test kit and private images.
set -euo pipefail
: "${DRIVER_PRODUCT:?}" "${DRIVER_LAB:?}" "${DRIVER_TIMING_SIM:?}" "${DRIVER_FAULT_SIM:?}"
cd "$DRIVER_PRODUCT/source/study"
mkdir results/timing
for size in 62 mms; do
    for machine in cpmsim romwbw; do
        DRIVER_ACIA_SIM="$DRIVER_TIMING_SIM" RAW_BOUNDARY=1 python3 -Bu integrated/run.py \
            "$machine" "$size" pending prefix >"results/timing/$machine-$size-boundary.txt" 2>&1
    done
    CANCEL_PROBE=1 python3 -Bu device-io/product.py romwbw "$size" stall cancelprefix \
        >"results/timing/$size-cancel.txt" 2>&1
done
python3 -B device-io/check_timing.py results
