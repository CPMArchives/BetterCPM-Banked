set -eu
root=$(cd "$(dirname "$0")" && pwd)
v=$1
variant=$2
test "$variant" = single
p="io-$v-$variant-${3:-test}"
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
python3 "$root/../mmspause/client.py" "$v"
python3 "$root/../mmsirq/enable.py" "$v" "$3"
bin=iobin
export BURST=${BURST:-16}
cp edge.mac baseirq.mac
python3 "$root/native.py" "$v" "$3"
ln -sfn "../../$bin/${v}plus" "${v}plus"
python3 -B run.py "${v}63" study
sed "s/105 if/106 if/;s/3014 if/3000 if/" "$root/../mmsowners/check.py" >checkirq.py
if [[ "$3" == exit* ]];then sed -i "s/FCFFh')==4/FCFFh')==6/" checkirq.py;fi
python3 checkirq.py "$v" "$variant"
