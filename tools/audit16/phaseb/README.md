# Reproduce the Phase B loader comparison

Run from the repository root with Python assertions enabled. To verify the stored results without building disk images, use a new scratch directory outside the checkout.

```bash
set -eu
d=tools/audit16/phaseb
ref=docs/engineering/evidence/ccp16-load
b=$(mktemp -d)
unzip -q "$ref/observations.zip" -d "$b/replay"
python3 -B "$d/results.py" "$b/replay" "$b/check"
for f in paired.csv ctc.json negative-cp.txt negative-rc.txt equiv.txt; do
  cmp "$ref/$f" "$b/check/$f"
done
```

For fresh execution use the [Phase A prerequisites](../../../docs/engineering/2026-12-31-banked16-audit.md) with absolute paths for KIT, CP_SOURCE, RC_SOURCE, ROM and CONTROL. CONTROL is the verified release build directory containing composed. Start with a clean scratch directory. Use the ordinary built RC2014 emulator sources for both observers. Only the quick observer changes device polling. Both operate on disposable media.

```bash
set -eu
export PYTHONPATH=tools:tools/ccp15
d=tools/audit16/phaseb
b=$(mktemp -d)
out="$b/results"
for v in fast unified; do
  python3 -B "$d/stage.py" "$v" "$b/stage-$v"
  (cd "$b/stage-$v" && bash tools/ccp15/build.sh "$KIT" "$b/$v")
  python3 -B tools/audit16/probe.py "$CP_SOURCE" "$b/$v/composed" > "$b/$v.cp"
  python3 -B tools/audit16/probe.py "$RC_SOURCE" "$b/$v/composed" "$ROM" > "$b/$v.rc"
done
(cd "$b/stage-fast" && NO_POLL=1 BCPM_DIRECT=1 PYTHONPATH=tools python3 -B tools/ccp15/compose.py "$b/fast/profiles" "$b/no")
FOCUS=1 python3 -B tools/audit16/probe.py "$RC_SOURCE" "$b/no" "$ROM" > "$b/no.rc"
python3 -B "$d/faults.py" "$CP_SOURCE" "$b/unified" > "$b/negative.cp"
python3 -B "$d/faults.py" "$RC_SOURCE" "$b/unified" "$ROM" > "$b/negative.rc"
python3 -B "$d/observer.py" "$RC_SOURCE" "$b/dev"
python3 -B "$d/observer.py" "$RC_SOURCE" "$b/quick" --quick
for v in control fast unified; do
  media="$b/$v/composed"
  if [ "$v" = control ]; then media="$CONTROL/composed"; fi
  python3 -B "$d/ctc.py" "$b/dev/timer" "$ROM" "$media" "$b/$v" > "$b/$v.timer"
  if [ "$v" != fast ]; then
    python3 -B "$d/ctc.py" "$b/quick/timer" "$ROM" "$media" "$b/quick-$v" --quick > "$b/quick-$v.timer"
  fi
done
cc -O3 -I"$RC_SOURCE/libz80" "$d/equiv.c" "$b/dev/libz80.o" -o "$b/equiv"
for v in fast unified; do
  for m in cpmsim romwbw; do
    echo "$v $m"
    "$b/equiv" "$b/$v/composed/base/$m-63/drivers.img" "$v"
  done
done > "$b/equiv.txt"
python3 -B "$d/results.py" "$b" "$out"
PYTHONPATH=tools python3 -B "$d/images.py" "$b" "$out"
python3 -B "$d/archive.py" "$b" "$out"
```

Review timing differences separately from functional assertions. The archive contains observations. Rebuilding the images is required to recheck their layout.
