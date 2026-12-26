#!/bin/bash
# Invoke from the repository root. Build in a fresh scratch directory.
set -eu
: "${ECP_PLATFORM:?Set ECP_PLATFORM to an absolute path to the emulator fixtures}"
export BETTERCPM_ASSEMBLER="$(command -v z80asm)"
export PYTHONDONTWRITEBYTECODE=1
lab=$(mktemp -d)
echo "Evidence directory $lab"
cp "$(dirname "$0")"/*.py "$(dirname "$0")"/*.mac "$lab/"
rev=484e9f8f7fe6810d8748a3552bc3eddbbc6c6865
git worktree add --detach "$lab/base" "$rev"
trap 'git worktree remove "$lab/base"' EXIT
mkdir -p "$lab/source" "$lab/control/source"
git archive "$rev" | tar -xf - -C "$lab/source"
cp -R "$lab/source/." "$lab/control/source/"
(
    cd "$lab/base"
    python3 - <<'PY'
import sys,os
from pathlib import Path
sys.path.insert(0,'tools')
from build_banked_romwbw import bootstrap
bootstrap(Path.cwd().parent,Path(os.environ['BETTERCPM_ASSEMBLER']))
PY
)
(
    cd "$lab"
    cp build.py link.py control/
    ln -s ../inputs control/inputs
    cp ecp-test-*.mac source/src/banked/
    (cd source && python3 ../patch.py)
    for p in cpmsim romwbw; do
        for k in 62 63; do
            (cd control && python3 build.py "$p" "$k") >"control/$p$k.log" 2>&1
            python3 build.py "$p" "$k" >"$p$k.log" 2>&1
            python3 run.py "$p" "$k" >"$p$k.test" 2>&1
            python3 run.py "$p" "$k" history >"$p$k.extra" 2>&1
        done
    done
    python3 compare.py >results.txt
)
