#!/bin/bash
# Run from a complete Banked checkout containing the three pinned revisions.
set -eu
: "${ECP_PLATFORM:?absolute fixture root as in the initial loader-gap study}"
export SHELL_LAB=$(mktemp -d)
export LAB="$SHELL_LAB" REPO="$SHELL_LAB/source" PYTHONPATH="$SHELL_LAB/source/tools"
export BETTERCPM_ASSEMBLER="$(command -v z80asm)" PYTHONDONTWRITEBYTECODE=1
echo "Disposable lab $LAB"
base=484e9f8f7fe6810d8748a3552bc3eddbbc6c6865
shell=e09fb3187d33f1d9dd9f5048d95809427aa5d89e
mms=1723443666e5771a2b99ebef84ca3bea49115197
mkdir -p "$REPO" "$LAB/control/source" "$LAB/shell" "$LAB/mms"
git archive "$base" | tar -xf - -C "$REPO"
git archive "$shell:docs/engineering/evidence/2026-12-26-one-shell" | tar -xf - -C "$LAB/shell"
git archive "$mms" tools/studies | tar -xf - -C "$LAB/mms"
cp -R "$REPO/." "$LAB/control/source/"
ln -s "$REPO" "$LAB/repo"
ln -s "$ECP_PLATFORM/RC2014/RCZ80_std.rom" "$LAB/RCZ80_std.rom"
cp docs/engineering/evidence/2026-12-26-ecp-loader-gap/*.{py,mac} "$LAB/"
cp docs/engineering/evidence/2.0-bank0/overlap.mac "$LAB/"
cp "$(dirname "$0")"/*.py "$LAB/"
git worktree add --detach "$LAB/base" "$base"
trap 'git worktree remove "$LAB/base"' EXIT
(
 cd "$LAB/base"
 python3 - <<'PY'
from pathlib import Path
import sys,os
sys.path.insert(0,'tools')
from build_banked_romwbw import bootstrap
bootstrap(Path.cwd().parent,Path(os.environ['BETTERCPM_ASSEMBLER']))
PY
)
(
 cd "$LAB"
 cp build.py link.py control/
 ln -s ../inputs control/inputs
 python3 layout.py
 cp ecp-test-*.mac source/src/banked/
 (cd source && python3 ../patch.py)
 python3 join.py
 (cd shell && python3 build.py >shell.log)
 python3 adapt.py
 for platform in cpmsim romwbw; do
  for k in 62 63; do
   n=$platform$k
   (cd control && python3 build.py "$platform" "$k") >"control/$n.log" 2>&1
   python3 build.py "$platform" "$k" >"$n.log" 2>&1
   python3 run.py "$platform" "$k" >"$n.test" 2>&1
   python3 run.py "$platform" "$k" history >"$n.extra" 2>&1
   python3 spans.py "$platform" "$k" >"$n.spanlog" 2>&1
  done
 done
 python3 summarize.py >results.txt
)
if [ -n "${MMS_BIN:-}" ]; then
 (
  cd "$LAB/mms/tools/studies"
  ln -s "$MMS_BIN" watchbin
  for v in cp rc; do
   sed '/^python3 -B run.py/,$d' mmsintegrate/test.sh | sed 's|^root=.*|root=$PWD/mmsintegrate|' | bash -s "$v" single fit
   (cd "integrate-0-$v-single-fit/$v" && python3 ../../mmsxsub/relocate.py)
   python3 "$LAB/combine.py" "$v"
   (cd "integrate-0-$v-single-fit/$v" && python3 verified.py "${v}63" study && python3 ../../mmsintegrate/check.py "$v" single) >"$v.verify" 2>&1
  done
  cd "$LAB"
  python3 summarize.py mms >mms-results.txt
 )
fi
