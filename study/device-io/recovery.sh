#!/bin/bash
# Invoke from the driver branch after build.sh. Use a new output root on each run.
set -euo pipefail
cd "$(dirname "$0")/../.."
: "${DRIVER_LAB:?}" "${DRIVER_PRODUCT:?}" "${DRIVER_SIO_SIM:?}" "${DRIVER_FAULT_SIM:?}"
stage="$DRIVER_PRODUCT/source"
kit=$(cd study/drivers/inputs && pwd)
test ! -e "$stage/study"
git archive HEAD study | tar -xf - -C "$stage"
cd "$stage/study"
ln -s "$kit" drivers/inputs
cp coexistence/{*.mac,*.inc,*.py,test.sh} integrated/
mkdir -p integrated/runs
ln -s "$DRIVER_PRODUCT" integrated/runs/protected
for p in cpmsim romwbw; do
    for k in 62 63; do
        python3 -B drivers/build.py "$p" "$k" > "$p-$k.log" 2>&1
    done
done
(cd integrated && python3 -B layout.py runs/protected && ADMISSION_PROBE=1 bash test.sh repaired)
(cd device-io && bash product.sh repaired ../integrated/runs/repaired)
mkdir results
cp -R integrated/runs/repaired results/coexistence
cp -R device-io/runs/repaired results/providers
mkdir results/faults
pids=()
for k in 62 mms; do
    DRIVER_ACIA_SIM="$DRIVER_FAULT_SIM" python3 -Bu integrated/run.py romwbw "$k" recovery traced >"results/faults/$k-recovery.txt" 2>&1 &
    pids+=("$!")
done
for pid in "${pids[@]}"; do wait "$pid"; done
for k in 62 mms; do
    for mode in wrong stall burst; do
        python3 -Bu device-io/product.py romwbw "$k" "$mode" repaired >"results/faults/$k-$mode.txt" 2>&1
    done
    for machine in cpmsim romwbw; do
        QUEUE_PROBE=1 python3 -Bu integrated/run.py "$machine" "$k" pending queue >"results/faults/$machine-$k-queue.txt" 2>&1
    done
    BURST_CTC=1 python3 -Bu device-io/product.py romwbw "$k" burst withctc >"results/faults/$k-burst-ctc.txt" 2>&1
    cp "device-io/runs/romwbw-$k-burst-repaired/ack" "results/faults/$k-ack.txt"
    DRIVER_ACIA_SIM="$DRIVER_FAULT_SIM" python3 -Bu integrated/run.py romwbw "$k" recovery single >"results/faults/$k-single.txt" 2>&1
done
python3 -B device-io/firmware.py firmware >results/faults/firmware.txt
python3 -B device-io/check_recovery.py results
