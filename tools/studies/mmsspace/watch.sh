# From a new scratch directory, supply a completed move tree and a
# separate directory containing the two rebuilt low/tail monitors.
set -eu
test "$(cat "$1/layout")" = move
cp "$1"/*.mac .
for v in cp rc; do
 mkdir "$v"
 cp "$1/$v/"*.mac "$1/$v/"*.py "$v/"
 ln -s "$2/${v}plus" "$v/"
 (cd "$v"; python3 -B run.py "${v}63" study >study.txt 2>&1)
done
python3 audit.py
