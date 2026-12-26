set -eu
root=$(cd "$(dirname "$0")" && pwd)
v=$1
cd "$root/.."
p="integrate-${N:-0}-$v-single-fit"
sed '/^python3 -B run.py/,$d' mmsintegrate/test.sh | sed 's|^root=.*|root=$PWD/mmsintegrate|' | bash -s "$v" single fit
cd "$p/$v"
ln -sfn "../../packguard/${v}plus" "${v}plus"
python3 "$root/../mmsxsub/relocate.py"
python3 "$root/../mmsfdf/build.py" "$v"
python3 "$root/../mmsrows/build.py" "$v" direct
python3 "$root/../mmsids/build.py" "$v"
python3 "$root/../mmsunmap/build.py" "$v" bound full
python3 "$root/../mmspacket/build.py" "$v" "${2:-full}"
python3 "$root/build.py" "$v"
if [ "${2:-full}" = irq ];then ln -sfn "../../burstirq/${v}plus" "${v}plus";fi
case "${2:-full}" in aligned|probe|irq|sweep|short) python3 "$root/../mmspacket/probe.py" "$v" "$2";; esac
python3 -B run.py "${v}63" study
if [ "${2:-full}" = full ];then sed "s/0x13b8 if cp else 0x1400/(0x13b8 if cp else 0x1400)+256*$PAGES/g" "$root/../mmsintegrate/check.py" >checkpack.py;python3 checkpack.py "$v" single;fi
