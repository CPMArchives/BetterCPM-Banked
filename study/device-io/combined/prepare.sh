#!/bin/bash
# Prepare independent resolver controls and stage only disposable test media.
set -euo pipefail
cd "$(dirname "$0")/../../.."
out=$(cd "${1:?combined build output}" && pwd)
kit=$(cd "${2:?extracted kit}" && pwd)
dri=${3:?stock DRI SUBMIT.COM}
case "$dri" in /*) ;; *) dri=$PWD/$dri;; esac
fixture=study/device-io/combined
export BCPM_SHELLS=1
for m in base tc; do
    d="$out/$m"
    s="$d/study"
    mkdir -p "$s"/{drivers,integrated/runs,device-io/runs} "$d/check/control"
    cp study/integrated/*.{inc,py} "$s/integrated/"
    cp study/coexistence/*.{inc,py} "$s/integrated/"
    cp study/coexistence/run.py "$s/integrated/rawcheck.py"
    cp "$fixture"/{storage,terminal,cache}.py "$s/integrated/"
    cp study/device-io/{private_aux,product}.py "$s/device-io/"
    cp -R study/legacy "$s/"
    cp -R third_party/dri-* "$d/third_party/"
    ln -s "$d-out" "$s/integrated/runs/protected"
    cp "$d"/tools/assoc13/*.{mac,py} "$d/check/"
    cp "$fixture/fault.py" "$d/check/"
    ln -s "$d" "$d/check/source"
    cp "$dri" "$d/check/dri.com"
    cp "$d/sdk/banked/shell/shell.inc" "$d/check/"
    work="$out/$m-controls"
    mkdir "$work"
    cp "$d/tools/assoc13/"{build,link}.py "$work/"
    ln -s "$d" "$work/source"
    ln -s "$kit" "$work/inputs"
    for p in "$d-out"/*; do
        n=${p##*/}
        python3 -B "$work/build.py" "${n%-*}" "${n##*-}" >"$work/$n.log" 2>&1
        ln -s "$work/$n-build" "$s/drivers/$n-build"
        ln -s "$work/$n-build" "$d/check/control/$n-build"
        ln -s "$p" "$d/check/$n-build"
        ln -s complete.img "$p/disk.img"
        ln -s new.json "$p/full-map.json"
    done
done
