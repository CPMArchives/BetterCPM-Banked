set -eu
cp -r "$1" "edge$1"
cd "edge$1"
python3 ../boundary.py "$2"
python3 -B run.py "${1}63" study >x 2>&1
