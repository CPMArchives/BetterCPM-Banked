#!/bin/bash
# Run in a checkout with 4dec2c0a. Pass the completed explicit lab from PR 59.
set -eu
: "${ECP_PLATFORM:?Set the original platform fixture path}"
export BETTERCPM_ASSEMBLER="$(command -v z80asm)" PYTHONDONTWRITEBYTECODE=1
unset PYTHONPATH
here=$(cd "$(dirname "$0")" && pwd)
parent=$(cd "$1" && pwd)
work=$(mktemp -d)
echo "$work"
mkdir -p "$work"/{base,control}/source
git archive 4dec2c0acb425d8dfdd559eef104b952f82d4667 | tar -xf - -C "$work/base/source"
cd "$work"
cp -R base/source/{src,tools,metadata,profiles,sdk,third_party} control/source/
(cd base && python3 "$here/hybrid.py" "$parent" && python3 "$here/guest.py" && python3 "$here/regression.py" && cp "$here/missing.py" .)
cp base/{build,link}.py control/
ln -s "$parent/inputs" control/inputs
jobs_list=""
for p in cpmsim romwbw; do
  (
    (cd control && python3 build.py "$p" 63 >"$p.log" 2>&1)
    cd base
    python3 build.py "$p" 63 >"$p.log" 2>&1
    python3 test.py "$p" 63 >"$p.test" 2>&1
    python3 check.py "$p" 63 >"$p.auditlog" 2>&1
    python3 missing.py "$p" 63 >"$p.failtest" 2>&1
  ) &
  jobs_list="$jobs_list $!"
done
for pid in $jobs_list; do wait "$pid"; done
python3 "$here/verify.py" >results.txt
