#!/bin/bash
# Run from a scratch copy. Build the mmsaudit instruments first.
set -eu
for v in control cache first both shift;do
 mkdir "$v"
 (
 cd "$v"
 cp ../{core.mac,size.py,run.py,regress.py,fragment.mac} .
 cp ../../mmsbank/test.mac ../../mmsaudit/bench.py .
 ln -s ../../mmsaudit/cpplus
 ln -s ../../mmsaudit/rcplus
 patch test.mac <../regression.diff
 if [[ "$v" = cache || "$v" = control ]];then
  patch core.mac <../no-first.diff
  cp ../../mmsaudit/fragment.mac .
 fi
 if [[ "$v" = first || "$v" = control ]];then patch core.mac <../no-cache.diff;fi
 if [[ "$v" = shift ]];then
  cp ../shift.py bench.py
  sed -e '/^  run(.big/d' -e '/^  run(.admtst frag/d' ../run.py >run.py
 fi
 if [[ -n "${PREPARE_ONLY:-}" ]];then exit;fi
 for m in cp63 rc63;do
  python3 -B run.py "$m" >"$m.txt" 2>&1
  if [[ "$v" != control && "$v" != shift ]];then
   python3 -B regress.py "$m" eight >"boot-eight-$m.txt" 2>&1
  fi
  if [[ "$v" = both ]];then
   python3 -B regress.py "$m" single >"boot-single-$m.txt" 2>&1
  fi
 done
 )
done
if [[ -z "${PREPARE_ONLY:-}" ]];then python3 report.py;fi
