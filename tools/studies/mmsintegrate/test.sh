set -eu
root=$(cd "$(dirname "$0")" && pwd)
v=$1
variant=$2
test "$variant" = single || test "$variant" = regression
p="integrate-${N:-0}-$v-$variant-${3:-test}"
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
if [ "$variant" = regression ]; then parent=repeat; else parent=lean; fi
python3 "$root/../mmsreport/build.py" "$v" "$parent"
python3 "$root/../mmsowners/build.py" "$v" "$variant"
if [ "$variant" = single ];then
python3 "$root/../mmspause/client.py" "$v"
python3 "$root/../mmsirq/enable.py" "$v" "$3"
else
 (echo "from pathlib import Path as P";echo "p=P('gen.py')";echo "cp='$v'=='cp'";sed -n "/^if cp:$/,/^if sys.argv/p" "$root/../mmsirq/enable.py" | head -n -1) | python3
fi
python3 "$root/link.py" "$v" "$variant"
ln -sfn "../../intbin/${v}plus" "${v}plus"
python3 -B run.py "${v}63" study
python3 "$root/check.py" "$v" "$variant"
