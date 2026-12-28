#!/bin/bash
# Inputs must be disposable study outputs. Run from this repository's root.
set -eu
: "${R:?absolute work directory}" "${LAB:?platform lab}" "${OLD:?PR 116 checkout}" "${PROVIDER:?PR 117 checkout}"
export PYTHONPATH=tools
unset KIND TXN LOCAL HIGH ENTRY BIND PYTHONOPTIMIZE REUSE_CONTROL ROUNDTRIP
p=tools/studies/ccponly
d="$PROVIDER/docs/engineering/evidence/cpx-provider"
mkdir -p "$R"/{bulkfinal,v2,legacyfinal,round,verified/bounds}
for build in final life; do
    input=rebuilt
    suite=bulkfinal
    stock=1
    if [ "$build" = life ]; then input=profile; suite=v2; stock=0; fi
    python3 -B "$p/integrate.py" "$R/$input" "$R/$build"
    export MEDIA="$R/$build" RESULTS="$R/$suite" STOCK="$stock"
    python3 -B "$p/state.py" manifest > "$RESULTS/manifest.json"
    for m in cp cm cl rp rm rl; do
        python3 -B "$p/state.py" "$m" "$d" "$RESULTS/manifest.json" > "$RESULTS/$m.log"
    done
done
export SPLIT=1
python3 -B "$p/refusal.py" "$MEDIA" "$LAB" > "$R/negative.log"
for k in mixed large small; do
    KIND="$k" bash "$p/run.sh" "$MEDIA" "$LAB" "$R/verified/$k"
done
TXN=1 bash "$p/run.sh" "$MEDIA" "$LAB" "$R/verified/txn"
for m in cp cm cl rp rm rl; do
    bash "$d/regress.sh" "$m" > "$R/legacyfinal/$m.log"
    python3 -B "$OLD/tools/studies/ccpbank/edge.py" "$m" "$MEDIA" "$LAB" "$R/verified/bounds" > "$R/verified/bounds/$m.log"
    if [[ $m = c* ]]; then
        ROUNDTRIP=1 python3 -B "$p/seven.py" "$m" "$MEDIA" "$LAB" "$R/round" > "$R/round/$m.log"
    fi
done
python3 -B "$p/split_results.py" "$R" "$LAB" > "$R/split-ccp.json"
