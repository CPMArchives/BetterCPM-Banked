#!/bin/bash
# See docs/engineering/2026-12-29-editor-monitor.md for the input trees.
set -eu
: "${R:?}" "${LAB:?}" "${OLD:?}" "${PROVIDER:?}" "${SIM:?}"
export PYTHONPATH=tools
unset KIND TXN LOCAL HIGH ENTRY BIND PYTHONOPTIMIZE REUSE_CONTROL ROUNDTRIP KEYLIMIT
p=tools/studies/ccponly
d="$PROVIDER/docs/engineering/evidence/cpx-provider"
mkdir -p "$R"/{legacy,bounds,raw,optkeys,v2,round,limit,mixed,txn}
python3 -B "$p/integrate.py" "$R/profile" "$R/out"
python3 -B "$p/integrate.py" "$R/profile" "$R/opt" --append
export MEDIA="$R/out" RESULTS="$R/v2" STOCK=0 SPLIT=1
python3 -B "$p/state.py" manifest > "$RESULTS/manifest.json"
python3 -B "$p/keyguards.py" "$MEDIA" "$LAB" > "$R/guard.log"
for m in cp cm cl rp rm rl; do
    python3 -B "$p/keycheck.py" "$m" "$MEDIA" "$LAB" "$R/raw/$m.json" move > "$R/raw/$m.log"
    python3 -B "$p/keycheck.py" "$m" "$R/opt" "$LAB" "$R/optkeys/$m.json" move > "$R/optkeys/$m.log"
    python3 -B "$p/state.py" "$m" "$d" "$RESULTS/manifest.json" > "$RESULTS/$m.log"
    bash "$d/regress.sh" "$m" > "$R/legacy/$m.log"
    python3 -B "$OLD/tools/studies/ccpbank/edge.py" "$m" "$MEDIA" "$LAB" "$R/bounds" > "$R/bounds/$m.log"
    KIND=mixed python3 -B "$p/seven.py" "$m" "$MEDIA" "$LAB" "$R/mixed" > "$R/mixed/$m.log"
    TXN=1 python3 -B "$p/seven.py" "$m" "$MEDIA" "$LAB" "$R/txn" > "$R/txn/$m.log"
    if [[ $m = c* ]]; then
        for variant in out opt; do
            KEYLIMIT=1 python3 -B "$p/keycheck.py" "$m" "$R/$variant" "$LAB" "$R/limit/$variant-$m.json" move > "$R/limit/$variant-$m.log"
        done
        ROUNDTRIP=1 python3 -B "$p/seven.py" "$m" "$MEDIA" "$LAB" "$R/round" > "$R/round/$m.log"
    fi
done
bash "$p/clock.sh"
python3 -B "$p/editor_results.py" "$R" "$LAB" "$SIM" > "$R/editor-monitor.json"
