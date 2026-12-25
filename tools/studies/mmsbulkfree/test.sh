set -eu
root=$(cd "$(dirname "$0")" && pwd)
v=$1
test ! -e "batch-$2-$v"
cp -r "$root/../mmsfast" "batch-$2-$v"
cd "batch-$2-$v"
bash prepare.sh "$v" planes
cd "$v"
python3 "$root/../mmsexit/build.py" "$v"
python3 "$root/patch.py" "$v" "$2"
python3 -B run.py "${v}63" study
python3 "$root/verify.py" "$v" "$2"
