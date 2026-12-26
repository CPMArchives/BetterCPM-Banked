set -eu
dir=$PWD/mmspause
mkdir "$1"
cd "$1"
sed '/^sh build-usb/,$d' ../mms8m/expand.sh | bash -e
cp ../mmsreside/watch.c ../mmsaudit/patch.py .
sed -i "s/a<2048||a>=4096/a<256||a>=8192/" watch.c
python3 ../mmspack/guard.py
python3 patch.py
python3 "$dir/build.py"
sed -i "1i#define BANK_CP" runtime/cpmsim/srcsim/simio.c
mkdir -p runtime/cpmsim/stage
tail -n +3 ../mmsaudit/build.sh | bash -e
