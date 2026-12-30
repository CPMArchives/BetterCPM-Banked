#!/bin/bash
# Fresh output directory. Run from a Git checkout with the pinned base available.
set -euo pipefail
cd "$(dirname "$0")/../../.."
kit=$(cd "${1:?1.0.3 input kit}" && pwd)
mkdir "${2:?new output directory}"
out=$(cd "$2" && pwd)
base=f4a66c59be1e3c811e97d641c0565509961434fb
mkdir "$out/source"
git archive "$base" src tools profiles sdk metadata third_party docs/user specifications | tar -xf - -C "$out/source"
cp -R src/banked/drivers "$out/source/src/banked/"
cp tools/{banked_driver_media,build_banked_drivers}.py "$out/source/tools/"
cd "$out"
export BCPM_SHELLS=1
python3 -B -c "import sys;sys.path.insert(0,'source/tools');import banked_associations as a;a.stage(a.Path('base').resolve())"
python3 -B -c "import sys;sys.path.insert(0,'base/tools');import build_banked_tcap as t;t.prepare(t.Path('tc').resolve())" >prep.log 2>&1
for mode in base tc; do
    mkdir "$mode-out"
    for p in cpmsim-62 cpmsim-63 romwbw-62 romwbw-63; do
        if [[ $p == *62 && $mode == tc ]]; then continue; fi
        python3 -B "$mode/tools/build_banked_drivers.py" "$p" "$kit" "$mode-out/$p" >"$mode-$p.log" 2>&1
        echo "$mode $p built"
    done
done
