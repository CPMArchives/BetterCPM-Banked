# Run one isolated guest at a time. Execute in the source export root.
set -eu
d=docs/engineering/evidence/cpx-provider
export PYTHONPATH=tools
unset PYTHONOPTIMIZE REUSE_CONTROL
mkdir -p "$OUT/stock" "$OUT/v2" "$OUT/legacy"
mkdir -p "$OUT/negative"
MEDIA="$PROFILE" STOCK=0 REUSE_CONTROL=1 RESULTS="$OUT/negative" python3 -B "$d/trial.py" cp >"$OUT/negative/cp.log" 2>&1
for m in cp cm cl rp rm rl; do
    MEDIA="$CONTROL" STOCK=1 RESULTS="$OUT/stock" python3 -B "$d/trial.py" "$m" >"$OUT/stock/$m.log" 2>&1
    MEDIA="$PROFILE" STOCK=0 RESULTS="$OUT/v2" python3 -B "$d/trial.py" "$m" >"$OUT/v2/$m.log" 2>&1
    MEDIA="$PROFILE" bash "$d/regress.sh" "$m" >"$OUT/legacy/$m.log" 2>&1
done
python3 -B "$d/check.py" "$OUT" > "$OUT/results.json"
