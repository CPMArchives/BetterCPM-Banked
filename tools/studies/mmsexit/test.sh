set -eu
root=$(cd "$(dirname "$0")" && pwd)
v=$1
test ! -e "vect-$v"
cp -r "$root/../mmsfast" "vect-$v"
cd "vect-$v"
bash prepare.sh "$v" planes
cd "$v"
python3 "$root/build.py" "$v"
python3 -B run.py "${v}63" study
python3 "$root/verify.py" "$v"
