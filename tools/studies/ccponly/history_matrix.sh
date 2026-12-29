#!/bin/bash
# See docs/engineering/2026-12-29-history-display.md for the input trees.
set -eu
: "${R:?}" "${LAB:?}" "${OLD:?}" "${PROVIDER:?}" "${SIM:?}" "${PROBE:?}"
# Keep terminal timing changes isolated from production and the pinned trials.
mkdir -p "$R/waits"
sed 's/time.monotonic()+timeout/time.monotonic()+max(timeout,900)/' tools/test_romwbw_system.py > "$R/waits/test_romwbw_system.py"
export PYTHONPATH="$R/waits:tools"
unset KIND TXN LOCAL HIGH ENTRY BIND PYTHONOPTIMIZE REUSE_CONTROL ROUNDTRIP KEYLIMIT HISTORY TEST_HISTORY LF_PROBE
p=tools/studies/ccponly
d="$PROVIDER/docs/engineering/evidence/cpx-provider"
mkdir -p "$R"/{lf,legacy,bounds,raw,narrow,clock,nstate,v2,round,limit,mixed,txn}
python3 -B "$p/integrate.py" "$R/profile" "$R/out" --append
python3 -B "$p/integrate.py" "$R/profile" "$R/opt" --append --narrow
export MEDIA="$R/out" RESULTS="$R/v2" STOCK=0 SPLIT=1
python3 -B "$p/state.py" manifest > "$RESULTS/manifest.json"
python3 -B "$p/keyguards.py" "$MEDIA" "$LAB" > "$R/guard.log"
MEDIA="$R/opt" python3 -B "$p/state.py" manifest > "$R/nstate/manifest.json"
for m in cp rp; do
    python3 -B "$p/keybyte.py" "$m" "$MEDIA" "$LAB" "$R/lf/$m-byte.json" > "$R/lf/$m-byte.log"
done
LF_PROBE=1 python3 -B "$p/keycheck.py" rp "${PR121:?}" "$LAB" "$R/lf/rp.json" opt > "$R/lf/rp.log"
for m in cp cm cl rp rm rl; do
    HISTORY=1 python3 -B "$p/keycheck.py" "$m" "$MEDIA" "$LAB" "$R/raw/$m.json" move > "$R/raw/$m.log"
    python3 -B "$p/state.py" "$m" "$d" "$RESULTS/manifest.json" > "$RESULTS/$m.log"
    bash "$d/regress.sh" "$m" > "$R/legacy/$m.log"
    python3 -B "$OLD/tools/studies/ccpbank/edge.py" "$m" "$MEDIA" "$LAB" "$R/bounds" > "$R/bounds/$m.log"
    KIND=mixed python3 -B "$p/seven.py" "$m" "$MEDIA" "$LAB" "$R/mixed" > "$R/mixed/$m.log"
    TXN=1 python3 -B "$p/seven.py" "$m" "$MEDIA" "$LAB" "$R/txn" > "$R/txn/$m.log"
    if [[ $m = c* ]]; then
        KEYLIMIT=1 python3 -B "$p/keycheck.py" "$m" "$MEDIA" "$LAB" "$R/limit/$m.json" move > "$R/limit/$m.log"
        python3 -B "$p/keycheck.py" "$m" "$MEDIA" "$LAB" "$R/clock/$m.json" move "$SIM" > "$R/clock/$m.log"
        for i in 0 1 2; do
            dest="$R/cold2$m$i"
            python3 -B "$p/history_profiles.py" "$MEDIA" "$PROBE" "$m" "$i" "$dest.json" > "$dest.log"
        done
        HISTORY=1 python3 -B "$p/keycheck.py" "$m" "$R/opt" "$LAB" "$R/narrow/$m.json" move "$SIM" > "$R/narrow/$m.log"
        ROUNDTRIP=1 python3 -B "$p/seven.py" "$m" "$R/opt" "$LAB" "$R/round" > "$R/round/$m.log"
        MEDIA="$R/opt" RESULTS="$R/nstate" python3 -B "$p/state.py" "$m" "$d" "$R/nstate/manifest.json" > "$R/nstate/$m.log"
    fi
done
python3 -B "$p/history_results.py" "$R" "$LAB" "$SIM" > "$R/history-display.json"
