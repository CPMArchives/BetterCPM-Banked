#!/bin/bash
set -eu
out=$1
lab=$2
logs=$3
mkdir -p "$logs"
sim=$lab/Banked-linear/cpmsim
rc=$lab/RC2014/rc2014-usb
rom=$lab/RC2014/RCZ80_std.rom
pids=()
for mode in cp cm cl rp rm rl; do
    profile=enabled
    flags=()
    case $mode in
        *p) profile=plain;;
        *l) flags+=(--tpa 62);;
    esac
    case $mode in
        r*) image=$out/$profile/Banked-Boot.img; machine=$rc; flags+=(--rom "$rom" --dual)
            if [ "$mode" = rm ]; then flags+=(--mms); fi;;
        c*) machine=$sim; image=$out/$profile/disks/drivea.dsk
            if [ "$mode" = cl ]; then image=$out/enabled/62/disks/drivea.dsk; fi;;
    esac
    (shasum -a 256 "$machine" "$rom" "$image"; python3 -B tools/check_banked_cpx.py "$image" "$machine" --hide "${flags[@]}") >"$logs/$mode" 2>&1 &
    pids+=("$!")
done
status=0
for pid in "${pids[@]}"; do wait "$pid" || status=1; done
exit "$status"
