#!/bin/bash
# From the tagged source tree plus this study, with a fresh output path.
set -euo pipefail
export PYTHONPATH=tools BCPM_DIRECT=1
profiles=$1
lab=$2
rom=$3
out=$4
mkdir "$out"
python3 -B study/ccp151/trial.py "$out/probe"
python3 -B "$out/measured/compose.py" "$profiles" "$out/control" > "$out/control.log"
python3 -B "$out/probe/compose.py" "$profiles" "$out/test" > "$out/test.log"
for machine in cpmsim romwbw; do
    sim=$lab
    if [[ $machine == romwbw ]]; then sim=$rom; fi
    for pair in base-63 base-62 plain-63 tc-63; do
        python3 -Bu "$out/probe/direct.py" "$out/test" "$sim" "${pair%-*}" "$machine" "${pair#*-}" > "$out/$machine-$pair.log"
    done
done
python3 -B tools/ccp15/dual.py "$out/test" "$rom/RC2014/RCZ80_std.rom" "$out/dual"
for k in 62 63; do
    CCP_DUAL=1 python3 -Bu "$out/probe/selector.py" "$out/dual" "$rom" base romwbw "$k" > "$out/dual-$k.log"
done
python3 -B study/ccp151/audit.py "$out" > "$out/evidence.json"
