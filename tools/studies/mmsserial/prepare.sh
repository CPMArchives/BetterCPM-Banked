set -eu
v=$1
cp ../mmstags/{variants.py,wrapper.mac,guard.mac} .
cp ../mmsobjects/{setup.sh,expand.py,stress.mac,growth.mac} .
bash setup.sh "$v"
cd "$v"
python3 ../variants.py "$v" E
python3 ../serial.py "$v" "$2"
