# Reproduce the command environment study

Run from the repository root with assertions enabled. For an offline replay, use the stored observations and the checked-in PR #144 and Phase A controls.

```bash
set -eu
s=tools/audit16/single
ref=docs/engineering/evidence/ccp16-single
t=$(mktemp -d)
unzip -q "$ref/observations.zip" -d "$t"
python3 -B "$s/results.py" "$t/done" "$t/paired.csv"
cmp "$ref/paired.csv" "$t/paired.csv"
cmp "$ref/layout.json" "$t/done/layout.json"
cat "$t/done/"*.txt
tail -n 1 "$t/tests/"*.log
```

For fresh execution use the [previous prerequisites](../owner/README.md) with absolute paths. CONTROL is a shell variable pointing at the verified Phase A release build. Use the released composer in this checkout. Do not apply earlier patches first. The stage operates on disposable files only.

```bash
set -eu
export -n CONTROL
unset FOCUS DENSE
export PYTHONPATH=tools:tools/ccp15
s=tools/audit16/single
o=tools/audit16/owner
w=$(mktemp -d)
mkdir "$w/done" "$w/tests"
python3 -B "$s/stage.py" "$w/src"
BCPM_DIRECT=1 python3 -B "$w/src/compose.py" "$CONTROL/profiles" "$w/media"
PYTHONPATH="$w/src:tools" python3 -B "$s/layout.py" "$CONTROL" "$w/media" "$w/done/layout.json"
PYTHONPATH="$w/src:tools" python3 -B "$s/boundaries.py" "$CONTROL" > "$w/link.log"
grep -E 'rejected|reproduced' "$w/link.log" > "$w/done/boundaries.txt"
python3 -B tools/audit16/phaseb/observer.py "$RC_SOURCE" "$w/dev"
cc -O3 -I"$RC_SOURCE/libz80" "$s/splice.c" "$w/dev/libz80.o" -o "$w/move"
cc -O3 -I"$RC_SOURCE/libz80" "$o/validator.c" "$w/dev/libz80.o" -o "$w/check"
replay_environment() {
  code=$1
  src=$2
  shift 2
  python3 -B "$s/probe.py" "$src" "$w/media" "$@" > "$w/done/trial.$code"
  DENSE=1 python3 -B "$s/probe.py" "$src" "$w/media" "$@" > "$w/done/full.$code"
  python3 -B "$o/mutate.py" "$src" "$w/media" "$@" > "$w/done/mutation.$code"
  python3 -B "$s/guard.py" "$src" "$w/media" "$@" > "$w/done/guard.$code"
}
replay_environment cp "$CP_SOURCE"
replay_environment rc "$RC_SOURCE" "$ROM"
python3 -B "$s/results.py" "$w/done" "$w/paired.csv"
for m in cpmsim romwbw; do
  disk="$w/media/base/$m-63/drivers.img"
  "$w/move" "$disk" > "$w/done/$m.txt"
  "$w/check" "$CONTROL/composed/base/$m-63/drivers.img" "$disk" >> "$w/done/$m.txt"
  for suite in ALL BOUNDARY STACKS SESSION INTEGRATION LOW; do
    mode=base
    k=63
    if [ "$suite" = INTEGRATION ]; then mode=tc; fi
    if [ "$suite" = LOW ]; then k=62; fi
    env "CCP_$suite=1" python3 -Bu tools/ccp15/direct.py "$w/media" "$LAB" "$mode" "$m" "$k" > "$w/tests/$m-$suite.log"
  done
done
```

ALL and LOW run the default direct.py scenario. The dense table timing comparison uses the original PR #144 release control. The separate diagnostic replay before the dense checkpoint is preserved as precheck/full.rc. It used an earlier binary and is excluded from the final totals. Recheck the observer entry addresses and register contracts before reusing these fixtures with any other layout.
