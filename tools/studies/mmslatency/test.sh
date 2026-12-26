set -eu
cd "$(dirname "$0")/.."
v=$1
export N
sed '/^python3 -B run.py/,$d' mmssig/test.sh | sed 's|^cd .*dirname.*|:|' | bash -s "$v" strict normal restore
cd "integrate-$N-$v-single-fit/$v"
ln -sfn "../../widebin/${v}plus" "${v}plus"
sdk=$REPO/sdk/banked
z80asm -fb -ocounter.bin "$sdk/counter.mac"
python3 "$sdk/leaf.py" pack COUNTER TICK counter.bin counter.rsx --fixup 1
z80asm -fb -ocount.bin "$sdk/client.mac"
python3 ../../mmsabi/build.py "$v" B
python3 ../../mmsrelease/build.py explicit
python3 ../../mmsinfo/format.py D
python3 ../../mmsdirect/build.py direct
python3 ../../mmsdirect/guards.py
python3 ../../mmscounts/build.py "$2"
python3 ../../mmsbulkio/build.py "${VARIANT:-fast}"
if [ "${FRAG:-0}" = 1 ]; then python3 ../../mmsbulkio/fragment.py; fi
sed "s/129,1025/129,256,384,1025/" ../../mmsautosize/build.py > autos.py
python3 autos.py "$v"
python3 ../../mmsinfo/build.py "$v"
python3 ../../mmspreserve/build.py "$v"
python3 ../../mmsstack/build.py "$v"
python3 ../../mmslatency/change.py "$v"
python3 -B run.py "${v}63" study
