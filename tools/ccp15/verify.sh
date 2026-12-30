#!/bin/bash
# Run serially so timed serial fixtures do not compete for the host.
set -euo pipefail
out=$(cd "${1:?build root required}" && pwd)
lab=$(cd "${2:?release PlatformLab required}" && pwd)
rom=$(cd "${3:?raw Ctrl-J emulator lab required}" && pwd)
export PYTHONPATH=tools DRIVER_LAB="$lab"
mkdir "$out/startup" "$out/history" "$out/boundary" "$out/session" "$out/interrupted" "$out/swap" "$out/integration" "$out/rollback" "$out/stacks" "$out/regress" "$out/full" "$out/limits" "$out/drivers"
for mode in base tc plain; do
 for machine in cpmsim romwbw; do
  sim=$lab
  if [[ $machine == romwbw ]]; then sim=$rom; fi
  for k in 62 63; do
   if [[ $mode != base && $k == 62 ]]; then continue; fi
   name=$mode-$machine-$k
   echo "$name"
   args=( "$out/composed" "$sim" "$mode" "$machine" "$k" )
   if [[ $mode != plain && $k == 63 ]]; then
    CCP_BOUNDARY=1 python3 -Bu tools/ccp15/direct.py "${args[@]}" > "$out/boundary/$name.log"
   fi
   if [[ $mode == base && $k == 63 ]]; then
    CCP_HISTORY=1 python3 -Bu tools/ccp15/direct.py "${args[@]}" > "$out/history/$name.log"
   fi
   CCP_STARTUP=1 python3 -Bu tools/ccp15/direct.py "${args[@]}" > "$out/startup/$name.log"
   CCP_SWAP=1 python3 -Bu tools/ccp15/direct.py "${args[@]}" > "$out/swap/$name.log"
   CCP_INTERRUPTED=1 python3 -Bu tools/ccp15/direct.py "${args[@]}" > "$out/interrupted/$name.log"
   CCP_SESSION=1 python3 -Bu tools/ccp15/direct.py "${args[@]}" > "$out/session/$name.log"
   CCP_ROLLBACK=1 python3 -Bu tools/ccp15/direct.py "${args[@]}" > "$out/rollback/$name.log"
   CCP_INTEGRATION=1 python3 -Bu tools/ccp15/direct.py "${args[@]}" > "$out/integration/$name.log"
   CCP_STACKS=1 python3 -Bu tools/ccp15/direct.py "${args[@]}" > "$out/stacks/$name.log"
   CCP_FAULT=crc python3 -Bu tools/ccp15/direct.py "${args[@]}" > "$out/full/$name.log"
   CCP_FAULT=missing CCP_LIMITS=1 python3 -Bu tools/ccp15/direct.py "${args[@]}" > "$out/limits/$name.log"
   cmd=( "$lab/Banked-linear/cpmsim" )
   if [[ $machine == romwbw ]]; then
    cmd=( "$rom/RC2014/rc2014-usb" --rom "$rom/RC2014/RCZ80_std.rom" )
    if [[ $k == 63 && $mode != plain ]]; then cmd+=(--mms); fi
   fi
   python3 -Bu tools/ccp15/regress.py "$out/composed/$mode/$machine-$k/drivers.img" "${cmd[@]}" --tpa "$k" > "$out/regress/$name.log"
   python3 -Bu tools/ccp15/test_combined.py "$out" "$mode" "$machine" "$k" > "$out/drivers/$name.log"
  done
 done
done
CCP_FAULT=both python3 -Bu tools/ccp15/direct.py "$out/composed" "$lab" base cpmsim 63 > "$out/retry.log"
python3 -Bu tools/ccp15/history_fault.py "$out/profiles" "$lab" > "$out/descriptor.log"
python3 -B tools/ccp15/dual.py "$out/composed" "$rom/RC2014/RCZ80_std.rom" "$out/dual"
for k in 62 63; do
 CCP_DUAL=1 python3 -Bu tools/ccp15/direct.py "$out/dual" "$rom" base romwbw "$k" > "$out/dual/base-$k.log"
done
