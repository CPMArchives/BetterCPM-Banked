set -eu
cd "$(dirname "$0")/.."
v=$1
export N
sed '/^python3 -B run.py/,$d' mms180/test.sh | sed 's|^root=.*|root=$PWD/mms180|' | bash -s "$v" "$2"
cd "integrate-$N-$v-single-fit/$v"
python3 ../../mmssafe/make.py negative
python3 -B run.py "${v}63" study
