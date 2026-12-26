#!/bin/bash
set -eu
: "${ECP_PLATFORM:?Set the absolute platform fixture root}"
export BETTERCPM_ASSEMBLER="$(command -v z80asm)" PYTHONDONTWRITEBYTECODE=1
unset PYTHONPATH
base=$(cd "$1" && pwd)
here=$(cd "$(dirname "$0")" && pwd)
lab=$(mktemp -d)
echo "$lab"
cd "$lab"
for x in explicit auto; do
  mkdir "$x"
  cp -R "$base"/{source,shell,*.py,*.com,*.mac} "$x/"
  ln -s "$base/inputs" "$x/inputs"
  (
    cd "$x"
    python3 "$here/prepare.py" "$x"
    python3 "$here/cases.py" "$x"
    for p in cpmsim romwbw; do
      python3 -B build.py "$p" 63 >"$p"63.log 2>&1
      python3 -B trial.py "$p" 63 >"$p"63.test 2>&1
      python3 -B audit.py "$p" 63 >"$p"63.auditlog 2>&1
      python3 -B "$here/cancel.py" "$x" "$p" >"$p".cancel.log 2>&1
      python3 -B "$here/repair.py" "$x" "$p" >"$p".repair.log 2>&1
    done
  ) &
  jobs_list="${jobs_list:-} $!"
done
for pid in $jobs_list; do wait "$pid"; done
python3 "$here/verify.py" "$base" >results.txt
python3 "$here/check_cancel.py" >cancellation.txt
