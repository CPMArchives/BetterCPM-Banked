set -eu
cd "$(dirname "$0")"
mkdir -p build
cp ../mmsirqspace/build/ch375.h build/
sed 's/epoch<3100/epoch<5200/' ../mmsirqspace/build/rc.sh >build/rc.sh
bash build/rc.sh "$KIT" "$PWD/build/rcplus"
