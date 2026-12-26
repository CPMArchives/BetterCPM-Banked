set -eu
root=$(cd "$(dirname "$0")" && pwd)
v=$1
variant=$2
test "$variant" = single
p="pause-$v-$variant-${3:-test}"
test ! -e "$p"
cp -r "$root/../mmsfast" "$p"
cd "$p"
bash prepare.sh "$v" planes
cd "$v"
python3 "$root/../mmsexit/build.py" "$v"
python3 "$root/../mmsbulkfree/patch.py" "$v" bulk
python3 "$root/../mmsseven/prepare.py" "$v" tuned
python3 "$root/../mmsaccount/build.py" "$v" count
python3 "$root/../mmsmax/build.py" "$v" tail
python3 "$root/../mmsscarce/build.py" "$v" quick
if [ "$variant" = regression ] || [ "$variant" = batreg ]; then parent=repeat; else parent=lean; fi
python3 "$root/../mmsreport/build.py" "$v" "$parent"
python3 "$root/../mmsowners/build.py" "$v" "$variant"
python3 "$root/client.py" "$v"
ln -sfn "../../pausebin4/${v}plus" "${v}plus"
python3 -B run.py "${v}63" study
python3 "$root/../mmsowners/check.py" "$v" "$variant"
