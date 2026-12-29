#!/bin/bash
# Use a clean output tree for builds. The per-run media are always recreated.
set -eu
for p in "$@";do
 for job in '62 guard' '63 guard' 'mms guard' 'term guard' '63 guard edges' 'term guard view' '63 preserve boundary' '63 preserve raw' 'term preserve view' 'term preserve';do
   read -r -a args <<< "$job"
   log=$p-${job// /-}.log
   python3 -Bu run.py "$p" "${args[@]}" > "$log" 2>&1 || { tail -c 500 "$log"; exit 1; }
   grep -q '^COMPLETE' "$log"
   echo "$p $job passed"
 done
 python3 -B replay.py "runs/$p-term-preserve-view"
 python3 -B cost.py "runs/$p-63-guard"
 python3 -B cost.py "runs/$p-term-preserve-view"
done
