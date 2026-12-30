#!/bin/bash
# Run on fresh output from combined/build.sh and combined/prepare.sh.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
out=$(cd "$1" && pwd)
kit=$(cd "$2" && pwd)
cd "$out"
export BCPM_SHELLS=1 ADMISSION_PROBE=1 DRIVER_ACIA_SIM="$DRIVER_TIMING_SIM"
python3 -B -c "import sys;sys.path.insert(0,'source/tools');import build_banked_tcap as t;t.prepare(t.Path('direct').resolve())"
mkdir direct-out
for p in cpmsim-63 romwbw-63; do
    python3 -B direct/tools/build_banked_drivers.py "$p" "$kit" "direct-out/$p"
done
python3 -B "$here/layout.py" "$out"
for mode in base tc; do
    cd "$out/$mode"
    export DRIVER_PRODUCT="$PWD-out"
    mkdir extra
    cp "$here/recursion.py" study/integrated/
    cp study/integrated/rawcheck.py study/integrated/delayed.py
    patch -s study/integrated/delayed.py < "$here/delayed.diff"
    # Allow for slow emulator startup on shared hosts.
    sed -E '/term.expect/s/,(30|40|60)\)/,360)/g' tools/check_banked_cpx.py > tools/longcpx.py
    for k in 62 mms; do
        if [[ $mode-$k = tc-62 ]];then continue;fi
        size=62
        if [[ $k = mms ]];then size=63;fi
        for machine in cpmsim romwbw; do
            dest="$PWD/extra/$machine-$k"
            opts=("$DRIVER_LAB/Banked-linear/cpmsim")
            if [[ $machine = romwbw ]];then
                opts=("$DRIVER_LAB/RC2014/rc2014-usb" --rom "$DRIVER_LAB/RC2014/RCZ80_std.rom")
                if [[ $size = 63 ]];then opts+=(--mms);fi
                for cas in timer absent;do
                    (cd study/integrated; python3 -Bu rawcheck.py romwbw "$k" "$cas" ext) >"$dest-$cas.txt" 2>&1
                done
                (cd study/integrated; DRIVER_ACIA_SIM="$DRIVER_FAULT_SIM" python3 -Bu rawcheck.py romwbw "$k" recovery traced) >"$dest-traced.txt" 2>&1
                for cas in wrong stall noirq burst burstct;do
                    (cd study/device-io
                     if [[ $cas = burstct ]];then export BURST_CTC=1;fi
                     python3 -Bu product.py romwbw "$k" "${cas%ct}" "ext$cas") >"$dest-$cas.txt" 2>&1
                done
            fi
            (cd study/integrated; python3 -Bu rawcheck.py "$machine" "$k" clock ext) >"$dest-clock.txt" 2>&1
            (cd study/integrated; RAW_BOUNDARY=1 python3 -Bu delayed.py "$machine" "$k" pending delay) >"$dest-delayed.txt" 2>&1
            (cd study/integrated; python3 -Bu recursion.py "$machine" "$k" core recur) >"$dest-recur.txt" 2>&1
            python3 -Bu tools/longcpx.py "$DRIVER_PRODUCT/$machine-$size/complete.img" "${opts[@]}" --tpa "$size" >"extra/$machine-$size-cpx.txt" 2>&1
        done
    done
done
python3 -B "$here/verify.py" "$out"
