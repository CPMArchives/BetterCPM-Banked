# Generate the current MMS study baseline in a disposable sibling copy.
set -eu
cp ../mmsspace/compact.py .
bash ../mmsspace/setup.sh "$1" move
(cd "$1"; python3 ../expand.py "$1")
