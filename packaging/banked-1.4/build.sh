#!/bin/bash
# Run from the release checkout. All arguments are absolute paths.
# KIT: extracted 1.0.3 inputs, ROM: stock RCZ80_std, RUNTIME: 1.1 cpmsim ZIP.
set -euo pipefail
cd "$(dirname "$0")/../.."
kit=$1
rom=$2
runtime=$3
work=$4
mkdir "$work"
python3 -B tools/build_banked_13.py "$kit" "$work/factory" "$rom"
mkdir "$work/profiles"
(
    export BCPM_SHELLS=1
    root=$PWD
    cd "$work/profiles"
    python3 -B -c "import sys;sys.path.insert(0,sys.argv[1]);import banked_associations as a;a.stage(a.Path('base').resolve())" "$root/tools"
    python3 -B -c "import sys;sys.path.insert(0,'base/tools');import build_banked_tcap as t;t.prepare(t.Path('tc').resolve())"
    for mode in base tc; do
        mkdir "$mode-out"
        for p in cpmsim-62 cpmsim-63 romwbw-62 romwbw-63; do
            if [[ $p == *62 && $mode == tc ]]; then continue; fi
            python3 -B "$mode/tools/build_banked_drivers.py" "$p" "$kit" "$mode-out/$p"
        done
    done
)
python3 -B packaging/banked-1.4/pack.py "$runtime" "$work/factory" "$work/profiles" "$work/packages" "$(git rev-parse HEAD)"
