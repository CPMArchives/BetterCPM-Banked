set -eu
export PRESERVE=1 PAGES=2
root=$(cd "$(dirname "$0")" && pwd)
v=$1
cd "$root/.."
p="integrate-${N:-0}-$v-single-fit"
sed '/^python3 -B run.py/,$d' mmsintegrate/test.sh | sed 's|^root=.*|root=$PWD/mmsintegrate|' | bash -s "$v" single fit
cd "$p/$v"
ln -sfn "../../fdfbin/${v}plus" "${v}plus"
python3 "$root/../mmsxsub/relocate.py"
python3 "$root/../mmsfdf/build.py" "$v"
python3 "$root/../mmsrows/build.py" "$v" direct
python3 "$root/../mmsids/build.py" "$v"
python3 "$root/../mmsunmap/build.py" "$v" bound full
python3 "$root/../mmspacket/build.py" "$v" "${2:-full}"
python3 "$root/../mmspack/build.py" "$v"
python3 "$root/build.py" "$v" "${2:-full}"
if [ "${2:-full}" = strict ];then python3 "$root/strict.py" "$v";fi
grep -q "PUBLISH:" gen.py
if [ "${SWEEP:-0}" = 1 ];then python3 "$root/sweep.py";fi
python3 -B run.py "${v}63" study
