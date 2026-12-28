set -eu
export PYTHONPATH=tools:standard/tools
unset PYTHONOPTIMIZE
pids=()
for i in flat rom cp cm cl rp rm rl; do
    python3 -B trial.py "$i" >"$i.run" 2>&1 &
    pids+=("$!")
done
status=0
for pid in "${pids[@]}"; do wait "$pid" || status=1; done
if [ "$status" != 0 ]; then exit 1; fi
python3 verify.py > observed.json
