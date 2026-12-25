set -e
python3 patch.py
sh build-usb.sh "$KIT" "$PWD/rcplus"
cd runtime/cpmsim/srcsim
make -B -j4 CC=cc INFOPANEL=NO WANT_SDL=NO MODE=RELEASE DEBUG= ROM_QUALIFY=NO SIM=../stage/cpmsim all
cp ../stage/cpmsim ../../../cpplus
