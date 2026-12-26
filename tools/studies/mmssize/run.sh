# Run from tools/studies with z80pack z80asm in PATH.
set -eu
export PYTHONPATH="$PWD/..${PYTHONPATH:+:$PYTHONPATH}"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cp -r mms* "$work/"
cd "$work"
cp -r mmsmap mpfit
sed '/^bin=iobin/,$d' mmscoexist/test.sh >mmscoexist/prepare-size.sh
for v in cp rc; do
 (cd mpfit && bash setup.sh "$v") >&2
 bash mmscoexist/prepare-size.sh "$v" single fit >&2
done
python3 mmssize/measure.py
