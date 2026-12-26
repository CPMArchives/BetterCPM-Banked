set -eu
cd "$(dirname "$0")"
python3 probe.py
make -C build/runtime/cpmsim/srcsim clean
make -C build/runtime/cpmsim/srcsim -j4
cp build/runtime/cpmsim/cpmsim build/cpplus
bash build/rc.sh "$KIT" "$PWD/build/rcplus"
