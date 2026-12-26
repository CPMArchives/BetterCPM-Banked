set -eu
root=$(cd "$(dirname "$0")" && pwd)
v=$1
variant=${2:-wide}
case "$variant" in wide|control) ;; *) exit 2 ;; esac
test ! -e "finalwide-$variant-$v"
cp -r "$root/../mmsfast" "finalwide-$variant-$v"
cd "finalwide-$variant-$v"
bash prepare.sh "$v" planes
cd "$v"
python3 "$root/../mmsexit/build.py" "$v"
python3 "$root/../mmsbulkfree/patch.py" "$v" bulk
python3 "$root/wide.py" "$variant"
python3 -B run.py "${v}63" study
python3 "$root/check.py" "$v" "$variant"
