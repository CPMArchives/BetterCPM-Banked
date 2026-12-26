set -eu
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
python3 "$root/build.py" "$v"
if [ "${2:-}" = extra ] || [ "${2:-}" = compare ] || [ "${2:-}" = stride ] || [ "${2:-}" = stock ]; then
  python3 "$root/$2.py"
  exec python3 -B run.py "${v}63" study
fi
python3 -B run.py "${v}63" study
python3 "$root/../mmsintegrate/check.py" "$v" single
