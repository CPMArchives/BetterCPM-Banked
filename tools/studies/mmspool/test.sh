set -eu
root=$(cd "$(dirname "$0")" && pwd)
v=$1
p="pooled-$v-${2:-test}"
test ! -e "$p"
cp -r "$root/../mmsfast" "$p"
cd "$p"
bash prepare.sh "$v" planes
cd "$v"
python3 "$root/../mmsexit/build.py" "$v"
python3 "$root/../mmsbulkfree/patch.py" "$v" bulk
variant=${3:-bulk}
python3 "$root/build.py" "$v" "$variant"
python3 -B run.py "${v}63" study
python3 "$root/check.py" "$v" "$variant"
