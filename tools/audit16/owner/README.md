# Command environment experiment

Run from the repository root with Python assertions enabled. Verify the [stored observations](../../../docs/engineering/evidence/ccp16-owner/observations.zip) without rebuilding.

```bash
set -eu
o=tools/audit16/owner
ref=docs/engineering/evidence/ccp16-owner
t=$(mktemp -d)
unzip -q "$ref/observations.zip" -d "$t"
python3 -B "$o/results.py" "$t/out" "$t/replay.csv"
cmp "$t/replay.csv" "$ref/paired.csv"
cat "$t/out/"*.txt
```

For fresh execution follow the [Phase B prerequisites](../phaseb/README.md). Use absolute paths. CONTROL contains verified 1.5 profiles and composed images. LAB contains RC2014/rc2014-usb, RCZ80_std.rom and Banked-linear/cpmsim for direct.py. Use a clean shell with DENSE, FOCUS and CONTROL absent from the exported environment. CONTROL below is a shell variable. The patch targets the unchanged 1.5 composer. Use disposable images only.

```bash
set -eu
export PYTHONPATH=tools:tools/ccp15
export -n CONTROL
unset DENSE FOCUS
o=tools/audit16/owner
w=$(mktemp -d)
mkdir "$w/out" "$w/suites"
python3 -B "$o/stage.py" "$w/src"
BCPM_DIRECT=1 python3 -B "$w/src/compose.py" "$CONTROL/profiles" "$w/media"
PYTHONPATH="$w/src:tools" python3 -B "$o/layout.py" "$CONTROL" "$w/media" "$w/out/layout.json"
replay() {
  code=$1
  src=$2
  shift 2
  python3 -B "$o/probe_owner.py" "$src" "$w/media" "$@" > "$w/out/trial.$code"
  DENSE=1 python3 -B "$o/probe_owner.py" "$src" "$w/media" "$@" > "$w/out/full.$code"
  DENSE=1 CONTROL=1 python3 -B "$o/probe_owner.py" "$src" "$CONTROL/composed" "$@" > "$w/out/control.$code"
  python3 -B "$o/mutate.py" "$src" "$w/media" "$@" > "$w/out/mutation.$code"
}
replay cp "$CP_SOURCE"
replay rc "$RC_SOURCE" "$ROM"
python3 -B "$o/results.py" "$w/out" "$w/paired.csv"
python3 -B tools/audit16/phaseb/observer.py "$RC_SOURCE" "$w/dev"
cc -O3 -I"$RC_SOURCE/libz80" "$o/validator.c" "$w/dev/libz80.o" -o "$w/check"
for m in cpmsim romwbw; do
  "$w/check" "$CONTROL/composed/base/$m-63/drivers.img" "$w/media/base/$m-63/drivers.img" > "$w/out/$m.txt"
  for suite in BOUNDARY STACKS SESSION INTEGRATION; do
    mode=base
    if [ "$suite" = INTEGRATION ]; then mode=tc; fi
    env "CCP_$suite=1" python3 -Bu tools/ccp15/direct.py "$w/media" "$LAB" "$mode" "$m" 63 > "$w/suites/$m-$suite.log"
  done
done
```

The dense controls are fresh runs. Ordinary controls come from Phase A. Transfer counters depend on the specific linked entry addresses in probe_owner.py. Recheck those addresses before testing another layout.
