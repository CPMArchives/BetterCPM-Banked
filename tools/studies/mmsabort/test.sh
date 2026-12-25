set -eu
root=$(cd "$(dirname "$0")" && pwd)
v=$1
test ! -e "abort-$v"
cp -r "$root/../mmsfast" "abort-$v"
cd "abort-$v"
bash prepare.sh "$v" planes
cd "$v"
python3 "$root/abort.py" "$v"
python3 -B run.py "${v}63" study
python3 "$root/verify.py" "$v"
