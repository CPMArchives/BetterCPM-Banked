set -eu
cp ../mmsserial/{serial.py,guest.py,boundary.py,edge.sh} .
bash ../mmsserial/prepare.sh "$1" G
cd "$1"
if [ "$2" = fast ]; then python3 ../fast.py; fi
if [ "$2" = planes ]; then python3 ../planes.py "$1"; fi
python3 ../guest.py G
python3 ../checks.py "$2"
