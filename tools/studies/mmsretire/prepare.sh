set -eu
v=$1
cp ../mmstags/{variants.py,wrapper.mac,guard.mac,cases.py} .
cp ../mmsobjects/{setup.sh,expand.py,stress.mac,growth.mac} .
bash setup.sh "$v"
cd "$v"
python3 ../variants.py "$v" B
sed -i '/ # Recycle the owner/,/^call(.INFO.)/{ /^call(.INFO.)/!d; }' ../cases.py
python3 ../cases.py B "$v"
python3 ../retire.py "$v"
