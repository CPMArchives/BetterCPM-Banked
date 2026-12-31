#!/bin/bash
# From the repository root. Never boot intermediate profile images.
set -euo pipefail
kit=$(cd "${1:?input kit required}" && pwd)
root=$PWD
mkdir "${2:?new output directory required}"
cd "$2"
out=$PWD
mkdir profiles
cd profiles
export BCPM_DIRECT=1
pids=()
export BCPM_SHELLS=1 BCPM_CCP15=1
python3 -B -c "import sys;sys.path.insert(0,sys.argv[1]);import banked_associations as a;a.stage(a.Path('base').resolve())" "$root/tools"
python3 -B -c "import sys;sys.path.insert(0,'base/tools');import build_banked_tcap as t;t.prepare(t.Path('tc').resolve())"
unset BCPM_CCP15_PLAIN
for mode in base tc plain;do
 tree=$mode
 if [[ $mode == plain ]]; then tree=base; export BCPM_CCP15_PLAIN=1; fi
 mkdir "$mode-out"
 for p in cpmsim-62 cpmsim-63 romwbw-62 romwbw-63;do
 if [[ $p == *62 && $mode != base ]];then continue;fi
 python3 -B "$tree/tools/build_banked_drivers.py" "$p" "$kit" "$PWD/$mode-out/$p" >"$mode-$p.log" 2>&1 &
 pids+=("$!")
 done
done
status=0
for pid in "${pids[@]}"; do wait "$pid" || status=1; done
if ((status)); then echo "Check profile logs in $PWD" >&2; exit 1; fi
cd "$root"
PYTHONPATH=tools python3 -B tools/ccp15/compose.py "$out/profiles" "$out/composed"
