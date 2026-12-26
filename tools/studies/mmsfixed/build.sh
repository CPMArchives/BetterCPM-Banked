set -eu
python3 monitor.py
cd runtime/cpmsim/srcsim
make -B -j4 CC=cc INFOPANEL=NO WANT_SDL=NO MODE=RELEASE DEBUG= ROM_QUALIFY=NO SIM=../stage/cpmsim all
cp ../stage/cpmsim ../../../cpplus
