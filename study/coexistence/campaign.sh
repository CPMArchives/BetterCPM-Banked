#!/bin/bash
# Run from study/coexistence with a clean scratch directory and private kit.
set -euo pipefail
: "${DRIVER_LAB:?Set DRIVER_LAB to the directory containing Banked-linear and RC2014}"
lab=$(cd "$DRIVER_LAB" && pwd)
kit=$(cd ../drivers/inputs && pwd)
stage=$(mktemp -d /tmp/banked-coexist.XXXXXX)
echo "Private run directory $stage"
(
    cd ../..
    git archive 6aebccdbff82759a68ac6fe455a910ff11349d4c src tools profiles sdk metadata third_party | tar -xf - -C "$stage"
    git archive HEAD study | tar -xf - -C "$stage"
)
export DRIVER_LAB="$lab"
cd "$stage/study"
ln -s "$kit" drivers/inputs
cp coexistence/{*.mac,*.inc,*.py,test.sh} integrated/
for p in cpmsim romwbw;do
    for size in 62 63;do
        python3 -B drivers/build.py "$p" "$size" >"$p-$size.log" 2>&1
    done
done
cd integrated
bash build.sh
python3 -B layout.py runs/protected
bash test.sh trial
