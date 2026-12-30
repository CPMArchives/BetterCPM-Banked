#!/bin/bash
# One profile per invocation. Run different profiles concurrently if desired.
set -euo pipefail
: "${DRIVER_LAB:?}" "${DRIVER_TIMING_SIM:?}" "${DRIVER_SIO_SIM:?}" "${DRIVER_FAULT_SIM:?}"
cd "${1:?combined output}/${2:?base or tc}"
mode=$2
machine=${3:?cpmsim or romwbw}
k=${4:?62 or 63}
export DRIVER_PRODUCT="$PWD-out" ECP_PLATFORM="$DRIVER_LAB" ADMISSION_PROBE=1
profile=$k
if [ "$k" = 63 ];then profile=mms;fi
mkdir -p logs
dest="$PWD/logs/$machine-$k"
cases=(core pending recovery queue boundary assoc 3A disk1)
if [ "$machine" = cpmsim ];then cases+=(port 1A 1R 2A 2R 3R);else cases+=(sio cancel irq);fi
if [ "$mode" = tc ];then cases+=(display);fi
if [ "$mode-$k" = base-63 ];then cases+=(cache);fi
for x in "${cases[@]}"; do
    echo "$mode $machine $k $x"
    (
        case "$x" in
        assoc|1A|1R|2A|2R|3A|3R)
            cd check
            if [ "$x" = assoc ];then python3 -Bu cases.py "$machine" "$k"
            else python3 -Bu cases.py "$machine" "$k" "$x";fi ;;
        irq|sio|port|cancel)
            cd study/device-io
            if [ "$x" = port ];then python3 -Bu private_aux.py product.py "$machine" "$profile" port "$x"
            elif [ "$x" = cancel ];then CANCEL_PROBE=1 python3 -Bu product.py "$machine" "$profile" stall "$x"
            else python3 -Bu product.py "$machine" "$profile" "$x" "$x";fi ;;
        *)
            cd study/integrated
            case "$x" in
                cache) python3 -Bu cache.py "$machine" "$profile" core "$x" ;;
                disk1) python3 -Bu storage.py "$machine" "$profile" core "$x" ;;
                display) python3 -Bu terminal.py "$machine" "$profile" core "$x" ;;
                queue) QUEUE_PROBE=1 python3 -Bu run.py "$machine" "$profile" pending "$x" ;;
                boundary) RAW_BOUNDARY=1 DRIVER_ACIA_SIM="$DRIVER_TIMING_SIM" python3 -Bu run.py "$machine" "$profile" pending "$x" ;;
                pending) if [ "$machine" = cpmsim ];then python3 -Bu ../device-io/private_aux.py run.py "$machine" "$profile" pending "$x"
                         else python3 -Bu run.py "$machine" "$profile" pending "$x";fi ;;
                *) python3 -Bu run.py "$machine" "$profile" "$x" "$x" ;;
            esac ;;
        esac
    ) >"$dest-$x.txt" 2>&1
done
