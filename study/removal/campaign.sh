set -eu
bash build.sh
for platform in cpmsim romwbw; do
    pids=""
    for profile in mms 62; do
        for case in main isolated graph; do
            python3 -Bu run.py "$platform" "$profile" "$case" protected >"safe-$platform-$profile-$case.log" 2>&1 &
            pids="$pids $!"
        done
    done
    for pid in $pids; do wait "$pid"; done
done
python3 validate.py
