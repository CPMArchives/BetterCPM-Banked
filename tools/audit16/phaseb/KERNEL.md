# Kernel and loader experiments

Use the toolchain, environment variables and emulators in [the original comparison](README.md). CONTROL points at the verified 1.5 build, including composed. Run from the repository root. Never use study images for installation. The selector test expects exactly this linked RomWBW layout.

To verify the command and device tables without rebuilding, run the following.

```bash
set -eu
d=tools/audit16/phaseb
ref=docs/engineering/evidence/ccp16-kernel
w=$(mktemp -d)
unzip -q "$ref/observations.zip" -d "$w"
python3 -B "$d/kernel_checks.py" results "$w" "$w/out"
for f in paired.csv ctc.json negative-cp.txt negative-rc.txt equiv.txt selectors.txt; do
  cmp "$ref/$f" "$w/out/$f"
done
```

To run again with disposable images and observers, use a short absolute KIT path. The patch is relative to the unmodified 1.5 build tools in this checkout. The stage checks both original and resulting source hashes. It does not need either of the previous trial patches.

```bash
set -eu
export PYTHONPATH=tools:tools/ccp15
d=tools/audit16/phaseb
w=$(mktemp -d)
mkdir "$w/out"
python3 -B "$d/stage.py" kernel "$w/src"
(cd "$w/src" && bash tools/ccp15/build.sh "$KIT" "$w/trial")
python3 -B "$d/kernel_checks.py" images "$w" "$w/out"
python3 -B "$d/observer.py" "$RC_SOURCE" "$w/dev"
python3 -B "$d/observer.py" "$RC_SOURCE" "$w/quick" --quick
python3 -B "$d/kernel_checks.py" equiv "$RC_SOURCE" "$w/dev/libz80.o" "$w" > "$w/equiv.txt"
cc -O3 -I"$RC_SOURCE/libz80" "$d/selectors.c" "$w/dev/libz80.o" -o "$w/compare"
for m in 63 62; do
  echo "RomWBW $m"
  "$w/compare" "$CONTROL/composed/base/romwbw-$m/drivers.img" "$w/trial/composed/base/romwbw-$m/drivers.img"
done > "$w/out/selectors.txt"
python3 -B tools/audit16/probe.py "$CP_SOURCE" "$w/trial/composed" > "$w/trial.cp"
python3 -B "$d/trace.py" "$RC_SOURCE" "$w/trial/composed" "$ROM" > "$w/trial.rc"
python3 -B "$d/kernel_checks.py" faults "$CP_SOURCE" "$w/trial" > "$w/negative.cp"
python3 -B "$d/kernel_checks.py" faults "$RC_SOURCE" "$w/trial" "$ROM" > "$w/negative.rc"
python3 -B "$d/ctc.py" "$w/dev/timer" "$ROM" "$w/trial/composed" "$w/trial" > "$w/trial.timer"
python3 -B "$d/once.py" "$w/dev/timer" "$ROM" "$w/trial/composed" "$w/once" > "$w/once.timer"
python3 -B "$d/ctc.py" "$w/quick/timer" "$ROM" "$w/trial/composed" "$w/quick-trial" --quick > "$w/quick-trial.timer"
python3 -B "$d/kernel_checks.py" results "$w" "$w/out"
python3 -B "$d/kernel_archive.py" "$w" "$w/out"
```

The RomWBW trace adds S records at the first sampled instruction after 300,000 T without eligibility, with mapping, PC, SP and BC in hexadecimal. P records count T-states by Bank 0 page above 100,000 T for long intervals. L retains the original coarse histogram. S is a sample. Use the guest disassembly and mapping to interpret it. The timer fixture separately measures LOAD through successful verification. It does not include the application's subsequent work.
