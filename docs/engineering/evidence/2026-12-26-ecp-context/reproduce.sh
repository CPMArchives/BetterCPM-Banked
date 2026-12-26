#!/bin/bash
# Pass the policy directory from the completed interface study.
set -eu
: "${ECP_PLATFORM:?Set the platform root as for the coexistence build}"
export BETTERCPM_ASSEMBLER="$(command -v z80asm)" PYTHONDONTWRITEBYTECODE=1
unset PYTHONPATH
here=$(cd "$(dirname "$0")" && pwd)
base=$(cd "$1" && pwd)
lab=$(mktemp -d)
echo "Disposable context trial $lab"
cp -R "$base"/{source,shell,*.mac,build.py,link.py,run.py,quick.py,audit.py} "$lab/"
cp "$here"/{ctx.mac,cases.py,context.py} "$lab/"
ln -s "$base/inputs" "$lab/inputs"
cd "$lab"
python3 context.py
python3 cases.py
python3 - <<'PY'
from pathlib import Path
for name in ['trial.py','audit.py']:
    p=Path(name)
    p.write_text(p.read_text().replace(',30)',',150)').replace(',45)',',200)').replace(',50 if',',180 if').replace('else 20)','else 70)').replace(',60)',',150)'))
PY
run_profiles() {
  for p in cpmsim romwbw; do
    for k in 62 63; do
      python3 build.py "$p" "$k" >"$p$k.log" 2>&1
      python3 trial.py "$p" "$k" >"$p$k.test" 2>&1
      python3 audit.py "$p" "$k"
    done
  done
}
run_profiles
mkdir both
cp -R source shell *.mac *.com *.py "$here/both.py" both/
ln -s ../inputs both/inputs
(cd both && python3 both.py && run_profiles)
python3 "$here/verify.py" "$base" >results.txt
cat results.txt
