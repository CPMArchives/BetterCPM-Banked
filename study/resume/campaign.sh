set -eu
bash build.sh
for phase in trial boundary; do
    pids=''
    for p in cpmsim romwbw; do
        for k in mms 62; do
            python3 -Bu run.py "$p" "$k" "$phase" > "$p-$k-$phase.txt" 2>&1 &
            pids="$pids $!"
        done
    done
    result=0
    for pid in $pids; do wait "$pid" || result=1; done
    test "$result" = 0
done
python3 -B verify.py
