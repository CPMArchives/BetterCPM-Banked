set -eu
bash prepare.sh "$1" "$2"
cd "$1"
python3 ../guest.py "$2"
python3 -B run.py "${1}63" study >x 2>&1
