#!/bin/bash
# Stage the tested maintenance tree for branches predating PR 111.
set -euo pipefail
cd "$(dirname "$0")/../.."
kit=$(cd "${1:?Supply the input kit directory}" && pwd)
out=$(mktemp -d /tmp/banked-devices.XXXXXX)
echo "Output root $out"
mkdir "$out/source"
git archive 6aebccdbff82759a68ac6fe455a910ff11349d4c src tools profiles sdk metadata third_party | tar -xf - -C "$out/source"
cp -R src/banked/drivers "$out/source/src/banked/"
cp tools/{banked_driver_media,build_banked_drivers}.py "$out/source/tools/"
for target in cpmsim-62 cpmsim-63 romwbw-62 romwbw-63; do
    python3 -B "$out/source/tools/build_banked_drivers.py" "$target" "$kit" "$out/$target" >"$out/$target.log" 2>&1
done
