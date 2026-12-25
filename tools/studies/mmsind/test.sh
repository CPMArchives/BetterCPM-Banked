set -eu
root=$(cd "$(dirname "$0")" && pwd)
v=$1
p="ind-$v-${2:-test}"
test ! -e "$p"
cp -r "$root/../mmsfast" "$p"
cd "$p"
bash prepare.sh "$v" planes
cd "$v"
python3 "$root/../mmsexit/build.py" "$v"
python3 "$root/../mmsbulkfree/patch.py" "$v" bulk
python3 "$root/build.py" "$v"
variant=${3:-bulk}
if test "$variant" = bulk; then python3 "$root/coalesce.py"; else test "$variant" = plain; fi
python3 -B run.py "${v}63" study
python3 "$root/check.py" "$v" "$variant"
