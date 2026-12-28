set -eu
# Run from a clean study/attention directory after preparing study/drivers.
bash build.sh
for p in cpmsim romwbw; do
    for k in 62 mms; do
        python3 -Bu run.py "$p" "$k" trial > "$p-$k-trial.txt" 2>&1
    done
done
if test "$#" = 1; then
    python3 -B aux-build.py "$1"
    bash build.sh aux
    for k in 62 mms; do
        python3 -Bu run.py cpmsim "$k" aux > "cpmsim-$k-aux.txt" 2>&1
    done
fi
python3 -B verify.py "$#"
