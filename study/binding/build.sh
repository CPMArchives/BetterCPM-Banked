set -eu
for p in cpmsim romwbw; do
 for k in 62 63; do
  (
    out="$PWD/runs/$p-$k"
    mkdir -p "$out"
    tools="$PWD/../../tools"
    if [ "$k" = 63 ]; then
        name=linear
        if [ "$p" = romwbw ];then name=rc2014;fi
        tools="$PWD/../drivers/$p-$k-build/$name/tools"
    fi
    python3 -B link.py "$tools" "$PWD/../drivers/inputs" "$out" >"$p-$k.log" 2>&1
  ) &
 done
done
wait
for p in cpmsim romwbw; do
 for k in 62 63; do test -s "runs/$p-$k/complete.img"; done
done
